"""Estado de la aplicación: el instante, la vista y el puesto elegido. Pide cada cuadro a Node y lo lleva a la escena."""

import asyncio
import math
import subprocess
import time
from collections import deque

import omni.kit.app
import omni.usd
from omni.kit.viewport.utility import get_active_viewport
from pxr import Gf, Sdf, UsdGeom

from .contactos import PASO_S, TRAMO_S, Revision
from .escena import BASE, CAMARA, Escena, mirar, nombre_usd
from .gemelo import RAIZ, RECURSOS, Gemelo

EN_VUELO = 2  # cuadros que se calculan mientras se dibujan los anteriores
DESDE_CONTACTO_M = (6, 9, 8)
FOCAL = 32.11  # con apertura de 20,25 mm da los 35° de altura de la vista «Puesto»


class Simulador:
    def __init__(self):
        self.gemelo = Gemelo()
        self.escena = None
        self.turno = self.cuadro = self.vista = self.archivo = None
        self.t = 0.0
        self.modo, self.seleccion = "planta", 0
        self.muelle = None
        self.abierta = False
        self.paseo = None
        self.objeto = None  # bastidor o camión elegido, en lugar de una máquina
        self.marcas = ""
        self.estados = True  # peana y baliza con el color del estado de cada máquina
        self.interior = False  # en «Puesto», se oculta la carcasa de la máquina elegida
        self.pausa, self.velocidad = True, 60
        self.ocupado = False  # al abrir un turno o grabar un vídeo no cambian la vista ni la hora
        self.al_cambiar = {"turno": [], "vista": [], "objeto": [], "cuadro": [], "error": []}
        self._por_ver = self._por_dibujar = True
        self._ancla = (0.0, 0.0)
        self.detalle_completo = False
        self._campo = None
        self._pendientes = deque()  # cuadros pedidos que aún no se han mostrado
        # Abrir un archivo y cambiar de vista esperan a los cuadros en marcha.
        self._turno = asyncio.Lock()

    def _avisar(self, que, *args):
        for f in self.al_cambiar[que]:
            f(*args)

    # Órdenes de la interfaz
    async def abrir(self, archivo):
        self.reproducir(False)
        self.ocupado = True
        try:
            async with self._turno:
                await self._mostrar_pendientes()
                self.turno = await self.gemelo.pedir("turno", archivo=str(archivo))
                await self._preparar(archivo)
        finally:
            self.ocupado = False
        self.ver("planta")

    async def _preparar(self, archivo):
        self.archivo = archivo
        if self.escena is None:
            contexto = omni.usd.get_context()
            await contexto.new_stage_async()
            self.escena = Escena(contexto.get_stage(), contexto.get_stage_id())
            # Mantener fija la proyección de cada cámara al alternar las vistas en RTX.
            self.camaras = {}
            for orto, ruta in ((False, CAMARA), (True, BASE.AppendChild("Ortografica"))):
                camara = UsdGeom.Camera.Define(self.escena.etapa, ruta)
                camara.CreateProjectionAttr("orthographic" if orto else "perspective")
                camara.CreateClippingRangeAttr(Gf.Vec2f(0.1, 1000))
                self.camaras[orto] = camara, camara.AddTransformOp()
            rutas = (
                BASE.AppendPath("_Planta/_Puestos").AppendChild(nombre_usd(p["nombre"]))
                for p in self.turno["puestos"]
            )
            self.puesto_de = {r: i for i, r in enumerate(rutas)}
        self.t, self.seleccion, self.objeto = self.turno["t"], self.turno["i"], None
        if not self.turno["jornada"]:
            self.marcas = ""
        if self.turno["jornada"]:
            centros = self.escena.logistica.ejes(self.turno["visitas"])
            await self.gemelo.pedir("ejes", centros=centros)
        self.escena.logistica.preparar_marcas(self.turno["marcas"])
        self._avisar("turno")

    def ver(self, modo, muelle=None):
        if self.ocupado:
            return
        cambia_velocidad = (
            self._por_ver == "velocidad"
            or self.vista is None
            or (modo == "pieza") != (self.modo == "pieza")
        )
        self.paseo = None
        self.modo = modo
        self.muelle = muelle
        self._por_ver = "velocidad" if cambia_velocidad else True

    def escaleras(self, sentido):
        pisos = list(self.turno["pisos"])
        if self.ocupado or self._por_ver or self.paseo or self.modo not in pisos:
            return
        origen = pisos.index(self.modo)
        destino = origen + sentido
        if 0 <= destino < len(pisos):
            # Mientras se recorre el tramo se necesitan los dos pisos.
            self.ver(pisos[max(origen, destino)])
            self.paseo = (sentido, pisos[destino], None)

    def _caminar(self):
        sentido, destino, inicio = self.paseo
        ahora = time.perf_counter()
        if inicio is None:
            inicio = ahora
            self.paseo = (sentido, destino, inicio)
        t = min(1.0, (ahora - inicio) / 5)
        pie, fin = self.vista["camara"]["escalera"]
        u = t if sentido > 0 else 1 - t
        # El ojo entra y sale por el rellano, a altura constante sobre los peldaños.
        avance = u * 1.3 - 0.15
        y = pie[1] + (fin[1] - pie[1]) * max(0, min(1, avance))
        ojo = [pie[0], y + 1.58, pie[2] + (fin[2] - pie[2]) * avance]
        pendiente = min(1, u * 10, (1 - u) * 10)
        desde = [0, 0.16 - 0.58 * sentido * pendiente, sentido]
        objetivo = [a - b for a, b in zip(ojo, desde, strict=True)]
        self.encuadrar({"orto": False, "objetivo": objetivo, "desde": desde})
        if t == 1:
            self.ver(destino)

    def elegir(self, i):
        if self.ocupado:
            return
        self.seleccion, self.objeto = i, None
        dentro = self.modo == "foco" or self.modo in self.turno["pisos"]
        self.ver("foco" if dentro else self.modo)

    def elegir_objeto(self, objeto):
        """Elige un bastidor o un camión de la jornada."""
        if self.ocupado:
            return
        self.objeto = objeto
        self._avisar("objeto")
        self._por_dibujar = True

    async def elegir_punto(self, ruta, punto):
        """Elige la máquina a la que pertenece un elemento de la escena o el bastidor o camión que hay en ese punto."""
        for prefijo in Sdf.Path(ruta).GetPrefixes():
            if prefijo in self.puesto_de:
                self.elegir(self.puesto_de[prefijo])
                return
        if self.modo == "pieza":
            return
        turno = self.turno
        objeto = (await self.gemelo.pedir("tocar", punto=list(punto), t=self.cuadro["t"]))["objeto"]
        if objeto and turno is self.turno:
            self.elegir_objeto(objeto)

    async def _al_recinto(self):
        """La vista Pieza esconde la planta. Antes de mirar algo del recinto se vuelve a ella."""
        if self.modo == "pieza":
            self.ver("planta")
            async with self._turno:
                await self._mostrar_pendientes()
                await self.actualizar_vista()

    async def acercar(self):
        """Lleva la cámara al bastidor o al camión elegido, si está en el recinto."""
        if self.ocupado or not self.objeto:
            return
        turno = self.turno
        await self._al_recinto()
        camara = (await self.gemelo.pedir("acercar", objeto=self.objeto))["camara"]
        if camara and turno is self.turno:
            self.encuadrar(camara)
            self.escena.logistica.ver(True, True)

    def colorear(self, visible):
        self.estados = visible
        self.escena.colorear(self.puesto_de, visible)

    async def revisar_contactos(self, desde, al_avanzar=lambda parte: None):
        """Contactos entre equipos, cargas y estructura en los dos minutos que siguen. No cambian la jornada."""
        hasta = min(self.turno["fin_s"], desde + TRAMO_S)
        volumenes = await self.gemelo.pedir("volumenes", desde=desde, hasta=hasta, paso=PASO_S)
        revision = Revision(volumenes, desde)
        try:
            return await revision.revisar(al_avanzar)
        finally:
            revision.cerrar()

    async def ir_a_contacto(self, contacto):
        await self._al_recinto()
        self.saltar(contacto["t"])
        largo, ancho = self.escena.logistica.geo["nave_m"]
        x, y, z = contacto["donde"]
        self.encuadrar(
            {
                "orto": False,
                "dentro": True,
                "objetivo": [x - largo / 2, z + 1, ancho / 2 - y],
                "desde": DESDE_CONTACTO_M,
            }
        )
        self.escena.logistica.ver(True, True)

    @property
    def aerea(self):
        return self.modo in ("planta", "plano") and not self.muelle

    def alternar_cubierta(self):
        if self.ocupado or not self.aerea:
            return
        self.abierta = not self.abierta
        self._fachada = not self.abierta
        self.escena.logistica.ver(self.turno["jornada"], self._fachada)
        self._por_dibujar = True
        self._avisar("vista")

    def ver_interior(self, activo):
        self.interior, self._por_dibujar = activo, True

    def marcar(self, modo):
        self.marcas, self._por_dibujar = modo, True

    def mover(self, t):
        if self.ocupado:
            return
        self.t = min(max(t, self.turno["inicio_s"]), self.turno["fin_s"])
        self._ancla = (time.perf_counter(), self.t)
        self._por_dibujar = True

    def saltar(self, t):
        self.reproducir(False)
        self.mover(t)

    def acelerar(self, velocidad):
        self.velocidad = velocidad
        self.mover(self.t)

    def reproducir(self, activo):
        self.pausa = not activo
        if self.turno:
            self.mover(
                self.turno["inicio_s"] if activo and self.t >= self.turno["fin_s"] else self.t
            )

    # Dibujo
    async def actualizar_vista(self):
        velocidad, self._por_ver = self._por_ver == "velocidad", False
        self.vista = await self.gemelo.pedir("vista", modo=self.modo, seleccion=self.seleccion)
        self.escena.iluminar_escalera(self.vista["camara"].get("escalera") if self.paseo else None)
        if self.aerea:
            self.vista["camara"]["dentro"] = not self.abierta
        velocidades = self.vista["velocidades"]
        if velocidad or self.velocidad not in velocidades["valores"]:
            self.velocidad = velocidades["inicial"]
        if self.muelle:
            geo = self.escena.logistica.geo
            largo, ancho = geo["nave_m"]
            y = geo["puertas"][self.muelle]
            self.velocidad = 1
            self.vista["camara"].update(
                objetivo=[-24 - largo / 2, 0, ancho / 2 - (y - 20)], escala=33, ancho=31
            )
        if self.paseo:
            self._caminar()
        elif self.modo != "pieza":
            self.encuadrar(self.vista["camara"])
        cuadro = await self.pedir_cuadro()
        if self.modo == "pieza":
            self.encuadrar(self.vista["camara"])
        recinto = self.turno["jornada"] and self.modo != "pieza"
        self.escena.logistica.ver(recinto, self.vista["camara"].get("dentro", False))
        self.mover(self.t)
        self._avisar("vista")
        self.mostrar(cuadro)

    def encuadrar(self, c):
        self.camara, self.pose = self.camaras[c["orto"]]
        self._fachada = c.get("dentro", False)
        objetivo, desde = Gf.Vec3d(*c["objetivo"]), Gf.Vec3d(*c["desde"])
        self.pose.Set(mirar(objetivo + desde, objetivo))
        alto = 20.25
        ancho_px, alto_px = get_active_viewport().resolution
        proporcion = ancho_px / alto_px if ancho_px and alto_px else 1
        if c["orto"]:
            # La apertura de una cámara ortográfica se mide en décimas de metro.
            alto = 20 * max(c["escala"], c["ancho"] / proporcion)
        self.apertura_inicial = alto
        self.camara.CreateVerticalApertureAttr(alto)
        self.camara.CreateHorizontalApertureAttr(alto * proporcion)
        self.camara.CreateFocalLengthAttr(FOCAL)
        # Alrededor de este punto gira la cámara con el ratón.
        centro = self.camara.GetPrim().CreateAttribute(
            "omni:kit:centerOfInterest", Sdf.ValueTypeNames.Vector3d, True
        )
        centro.Set(Gf.Vec3d(0, 0, -desde.GetLength()))
        visor = get_active_viewport()
        if str(visor.camera_path) != str(self.camara.GetPath()):
            visor.camera_path = str(self.camara.GetPath())

    def zoom(self, pasos):
        """Mantener la pose y la proporción incluso al acumular muchos pasos de rueda."""
        if not pasos or self._por_ver or self.ocupado or self.paseo:
            return
        vertical = self.camara.GetVerticalApertureAttr()
        horizontal = self.camara.GetHorizontalApertureAttr()
        alto = vertical.Get()
        factor = math.exp(-0.1 * max(-10, min(10, pasos)))
        minimo = 0.005 if self.aerea else 0.05
        escala = max(minimo, min(3, alto * factor / self.apertura_inicial))
        nuevo = self.apertura_inicial * escala
        horizontal.Set(horizontal.Get() * nuevo / alto)
        vertical.Set(nuevo)

    def girar(self, dx, dy):
        # Kit solo permite desplazar y acercar las cámaras ortográficas.
        if self.modo not in ("planta", "plano") or self._por_ver or self.ocupado:
            return
        if self.camara.GetProjectionAttr().Get() != "orthographic":
            return
        matriz = self.camara.GetLocalTransformation()
        centro = self.camara.GetPrim().GetAttribute("omni:kit:centerOfInterest").Get()
        objetivo = matriz.Transform(centro)
        # El eje derecho conserva el rumbo incluso cuando miramos casi en vertical.
        rumbo = math.atan2(-matriz[0][2], matriz[0][0]) - dx
        altura = math.asin(max(-1, min(1, matriz[2][1]))) + dy
        # Evitar el suelo y la vertical exacta, donde mirar() pierde el rumbo.
        altura = max(math.radians(3), min(math.radians(89.9999), altura))
        radio = centro.GetLength()
        horizontal = radio * math.cos(altura)
        desde = Gf.Vec3d(
            horizontal * math.sin(rumbo), radio * math.sin(altura), horizontal * math.cos(rumbo)
        )
        self.pose.Set(mirar(objetivo + desde, objetivo))

    def campo(self):
        if self.detalle_completo or self.modo == "pieza":
            return None
        camara = self.camara.GetCamera(0)
        ancho, alto = get_active_viewport().resolution
        if alto:
            camara.horizontalAperture = camara.verticalAperture * ancho / alto
        f = camara.frustum
        matriz = f.ComputeViewMatrix() * f.ComputeProjectionMatrix()
        return {
            "matriz": [v for fila in matriz for v in fila],
            "ojo": list(f.position),
            "alto": f.window.GetSize()[1],
            "orto": camara.projection == Gf.Camera.Orthographic,
            "fachada": self._fachada,
        }

    def pedir_cuadro(self):
        self._campo = self.campo()
        return self.gemelo.pedir(
            "cuadro",
            campo=self._campo,
            t=self.t,
            modo=self.modo,
            seleccion=self.seleccion,
            zancada=self.pausa or self.velocidad < self.turno["sin_zancada"],
            objeto=self.objeto,
            marcas=self.marcas,
            # El USD que se exporta lleva las carcasas opacas.
            interior=self.interior and not self.detalle_completo,
        )

    def mostrar(self, cuadro):
        self.escena.aplicar(cuadro, self.muelle is not None)
        self.cuadro = cuadro
        self._avisar("cuadro")

    def leyenda(self):
        """Con marcas en los huecos, su leyenda ocupa el sitio de la de los puestos."""
        marcas = self.turno["marcas"][self.marcas]["clases"] if self.modo != "pieza" else []
        return [{"texto": m[1], "tono": m[2]} for m in marcas] or self.vista["leyenda"]

    async def _mostrar_pendientes(self):
        while self._pendientes:
            self.mostrar(await self._pendientes.popleft())

    async def vaciar(self):
        """Muestra los cuadros ya pedidos, para que los siguientes no se les adelanten."""
        async with self._turno:
            await self._mostrar_pendientes()

    async def exportar(self, ruta):
        """El USD conserva la escena completa aunque la cámara solo vea una parte."""
        async with self._turno:
            await self._mostrar_pendientes()
            self.detalle_completo = True
            try:
                self.mostrar(await self.pedir_cuadro())
                self.escena.exportar(ruta)
            finally:
                self.detalle_completo = False
                self._por_dibujar = True

    async def dibujar(self, t):
        """Un instante completo, para grabar y medir."""
        if self._por_ver:
            await self.actualizar_vista()
        self.t = t
        self.mostrar(await self.pedir_cuadro())

    async def bucle(self):
        """Reloj de la aplicación. Los cuadros se muestran todos y en orden, porque cada uno solo trae lo que cambia."""
        while True:
            await omni.kit.app.get_app().next_update_async()
            try:
                async with self._turno:
                    await self._avanzar()
            except ValueError as error:
                self.pausa, self._por_dibujar = True, False
                self._avisar("error", str(error))

    async def _avanzar(self):
        while self._pendientes and (self._pendientes[0].done() or self._por_ver):
            self.mostrar(await self._pendientes.popleft())
        if self.ocupado:
            return
        if self._por_ver:
            await self.actualizar_vista()
        elif self.paseo:
            self._caminar()
        if len(self._pendientes) == EN_VUELO:
            return
        if self.pausa and not self._por_dibujar and self.campo() == self._campo:
            return
        self._por_dibujar = False
        if not self.pausa:
            ahora, desde = self._ancla
            self.t = min(
                self.turno["fin_s"], desde + (time.perf_counter() - ahora) * self.velocidad
            )
            if self.t == self.turno["fin_s"]:
                self.reproducir(False)
        self._pendientes.append(asyncio.ensure_future(self.pedir_cuadro()))

    async def simular(self, *fallo):
        """Vuelve a calcular el turno o la jornada con el motor. `fallo` es el centro, la hora en segundos y la reparación."""
        orden = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(RAIZ / "scripts/uv.ps1"),
        ]
        orden += ["run", "--locked", "--group", "geometria", "python"]
        orden += ["scripts/simulacion/exportar_turno.py"]
        jornada = self.turno["jornada"]
        if jornada:
            orden.append("--jornada")
        if fallo:
            orden += ["--fallo", *map(str, fallo)]

        def calcular():
            return subprocess.run(
                orden,
                cwd=RAIZ,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

        resultado = await asyncio.get_event_loop().run_in_executor(None, calcular)
        if resultado.returncode:
            raise ValueError("Error al simular. " + resultado.stderr[-350:])
        nombre = ("turno", "averia"), ("jornada", "jornada-averia")
        await self.abrir(RECURSOS / f"{nombre[jornada][bool(fallo)]}.jsonl.gz")

    def cerrar(self):
        self.gemelo.cerrar()
