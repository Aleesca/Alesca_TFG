"""Almacenes, muelles y patio. Los modelos se cargan de su archivo y de Node solo llegan poses y contenidos.

Cada fila de estantería y cada zona de suelo es un `PointInstancer` con todos sus huecos en su sitio. Un hueco cambia de
contenido sin mover a los demás.
"""

import json
import random
from collections import defaultdict

import carb
import carb.settings
import numpy as np
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, Vt

from .gemelo import RAIZ, RECURSOS
from .superficies import pintar, tono

VEHICULOS = RAIZ / "visor/modelos-locales/vehiculos.usdc"
DE_VEHICULOS = ("Tractora", "Semirremolque", "Link", "Dolly", "Turismo")
BANDEJAS_M = (0.2, 0.6, 1.0)
# Centros de las cuatro piezas de una bandeja. El cigüeñal es el más largo y va en paralelo.
EN_BANDEJA_M = [(x, y) for x in (-0.235, 0.235) for y in (-0.285, 0.285)]
EN_BANDEJA_CIG_M = [(x, 0) for x in (-0.3, -0.1, 0.1, 0.3)]
PASO_COLUMNA_M = 1.1
CAMPANA_M = 9.6
# Una campana cada 12 × 12 m. La distribución y el flujo son de aspecto.
CAMPANAS_CADA_M = 12
VACIO = 0
# Marco que rodea la base de un bastidor de 1,0 × 1,2 m. Se ve desde los dos lados del hueco.
MARCA_M = (1.06, 1.26, 0.07)
SENAL_M = {"bastidor": 0.13, "camion": 0.6}  # radio del cono que señala lo elegido


def _yaw(grados):
    a = np.radians(np.asarray(grados, float)) / 2
    return Vt.QuathArray(
        [Gf.Quath(float(c), 0, 0, float(s)) for c, s in zip(np.cos(a), np.sin(a), strict=True)]
    )


# Cada parte de la escena se escribe en su capa. Van de la más débil a la más fuerte.
CAPAS = ("edificio", "patio", "estanterias", "vehiculos", "iluminacion", "senalizacion")


class Logistica:
    def __init__(self, etapa, base, planta):
        self.etapa = etapa
        self.capas = {nombre: Sdf.Layer.CreateAnonymous(f"{nombre}.usda") for nombre in CAPAS}
        etapa.GetRootLayer().subLayerPaths = [c.identifier for c in reversed(self.capas.values())]
        self.geo = json.loads((RECURSOS / "logistica.json").read_text("utf-8"))
        self.sitios = list(self.geo["sitios"].items())
        self.biblioteca = base.AppendChild("Modelos")
        self.cargas = base.AppendChild("Cargas")
        carpeta = RECURSOS / "logistica"
        texturas = carpeta / "texturas"
        UsdGeom.Imageable(UsdGeom.Scope.Define(etapa, self.cargas)).MakeInvisible()
        with self.capa("estanterias"):
            self._cargar(self.biblioteca, carpeta / "modelos.usdc", oculto=True)
            pintar(etapa, self.biblioteca.AppendChild("_materials"), texturas)
        self.vehiculos = None
        self._visitas = {}
        self._ems = {}
        self._variantes = {p: [] for p in DE_VEHICULOS}
        if VEHICULOS.exists():
            self.vehiculos = base.AppendChild("Vehiculos")
            with self.capa("vehiculos"):
                self._cargar(self.vehiculos, VEHICULOS, oculto=True)
            for hijo in self.etapa.GetPrimAtPath(self.vehiculos).GetChildren():
                nombre = hijo.GetName()
                # Los nombres TurismoNNN cambian al regenerar el catálogo local.
                if nombre.startswith("Turismo") and any(
                    "buggy" in m.GetName().lower() for m in Usd.PrimRange(hijo)
                ):
                    continue
                if nombre.startswith("Semirremolque"):
                    # Solo cajas con hojas traseras a la altura de la plataforma del muelle.
                    puerta = hijo.GetChild("PuertaI")
                    if not puerta:
                        continue
                    x, _, z = (
                        UsdGeom.Xformable(puerta).GetLocalTransformation().ExtractTranslation()
                    )
                    if x > -11.9 or z > 1.5:
                        continue
                for prefijo in DE_VEHICULOS:
                    if nombre.startswith(prefijo):
                        self._variantes[prefijo].append(nombre)
                        break
            for tipo, lista in self._variantes.items():
                lista.sort()
                if tipo != "Turismo":
                    random.Random(tipo).shuffle(lista)
        else:
            carb.log_warn(f"Sin camiones ni turismos: falta {VEHICULOS}")
        self.raiz = planta.AppendChild("Recinto")
        # Dentro de este nodo valen las cotas de la nave, con Z hacia arriba.
        largo, ancho = self.geo["nave_m"]
        nave = UsdGeom.Xform.Define(etapa, self.raiz)
        nave.AddTranslateOp().Set(Gf.Vec3d(-largo / 2, 0, ancho / 2))
        nave.AddRotateXOp().Set(-90)
        for nombre in ("edificio", "patio"):
            ruta = base.AppendChild(nombre.capitalize())
            with self.capa(nombre):
                self._cargar(ruta, carpeta / f"{nombre}.usdc")
                x = UsdGeom.Xformable(etapa.GetPrimAtPath(ruta))
                x.ClearXformOpOrder()
                x.AddTranslateOp(opSuffix="nave").Set(Gf.Vec3d(-largo / 2, 0, ancho / 2))
                x.AddRotateXOp(opSuffix="nave").Set(-90)
                pintar(etapa, ruta.AppendChild("_materials"), texturas)
        self.edificio = etapa.GetPrimAtPath(base.AppendChild("Edificio"))
        self.patio = etapa.GetPrimAtPath(base.AppendChild("Patio"))
        with self.capa("estanterias"):
            self._estanterias()
            self._huecos()
        with self.capa("iluminacion"):
            self._luces()
        self.marcos = None
        with self.capa("senalizacion"):
            self._senal()
        self.ver(None, False)

    def capa(self, nombre):
        """Mientras dura, lo que se escribe en la escena va a esa capa."""
        return Usd.EditContext(self.etapa, self.capas[nombre])

    def _cargar(self, ruta, archivo, oculto=False):
        prim = self.etapa.DefinePrim(ruta, "Xform")
        prim.GetReferences().AddReference(archivo.as_posix())
        if oculto:
            UsdGeom.Imageable(prim).MakeInvisible()

    def variantes(self, prefijo):
        """Rutas de todas las variantes locales disponibles para ``prefijo`` (p. ej. Turismo)."""
        if self.vehiculos is None:
            return []
        return [self.vehiculos.AppendChild(n) for n in self._variantes.get(prefijo, ())]

    def modelo(self, nombre, visita=None):
        """Ruta de un modelo o de una de sus partes, o `None` si falta su archivo."""
        cabeza, _, parte = nombre.partition("/")
        if cabeza == "Cargas":
            return self.carga(parte)
        propio = cabeza.startswith(DE_VEHICULOS)
        if propio and self.vehiculos is None:
            return None
        if propio and cabeza in ("Tractora", "Semirremolque", "Link", "Dolly"):
            lista = self._variantes.get(cabeza, ())
            if not lista:
                return None
            if visita in self._ems and cabeza in ("Link", "Semirremolque"):
                cabeza += self._ems[visita]
            elif len(lista) > 1 and visita:
                cabeza = lista[self._visitas[visita] % len(lista)]
            else:
                cabeza = lista[0]
        base_ruta = (self.vehiculos if propio else self.biblioteca).AppendChild(cabeza)
        if not parte:
            return base_ruta
        # Blender añade un número a los nombres repetidos entre modelos.
        return next(
            h.GetPath()
            for h in self.etapa.GetPrimAtPath(base_ruta).GetChildren()
            if h.GetName() == parte or h.GetName().rpartition("_")[0] == parte
        )

    def ejes(self, visitas):
        """Centros de giro en la variante que lleva cada camión."""
        centros = {}
        # En el catálogo local, el sufijo identifica el mismo acabado en ambas cajas.
        # El dúo ya comparte una única variante de Semirremolque por visita.
        parejas = [
            nombre.removeprefix("Link")
            for nombre in self._variantes["Link"]
            if nombre.replace("Link", "Semirremolque") in self._variantes["Semirremolque"]
        ]
        for visita, ems in visitas:
            if ems and parejas:
                self._ems.setdefault(visita, parejas[len(self._ems) % len(parejas)])
            # Una vuelta al catálogo antes de repetir. Al reabrir, los nodos ya
            # creados para la misma visita conservan sus referencias USD.
            self._visitas.setdefault(visita, len(self._visitas))
            for tipo in ("Tractora", "Semirremolque", "Link", "Dolly"):
                ruta = self.modelo(tipo, visita)
                if ruta is None:
                    continue
                ejes = {}
                for hijo in self.etapa.GetPrimAtPath(ruta).GetChildren():
                    nombre = hijo.GetName().split("_")[0]
                    if nombre.startswith(("Eje", "Rueda", "Puerta")):
                        matriz = UsdGeom.Xformable(hijo).GetLocalTransformation()
                        ejes[nombre] = list(matriz.ExtractTranslation())
                centros.setdefault(visita, {})[tipo] = ejes
        return centros

    def carga(self, clase):
        """Bastidor con sus piezas. Las clases que se repiten comparten el mismo prim."""
        ruta = self.cargas.AppendChild("_" + clase.replace("-", "_"))
        if self.etapa.GetPrimAtPath(ruta):
            return ruta
        circuito, familia, piezas = clase.split("-")
        UsdGeom.Xform.Define(self.etapa, ruta)

        def poner(nombre, modelo, lugar=None):
            prim = self.etapa.DefinePrim(ruta.AppendChild(nombre), "Xform")
            prim.GetReferences().AddInternalReference(self.biblioteca.AppendChild(modelo))
            if lugar:
                prim.SetInstanceable(True)
                UsdGeom.Xformable(prim).ClearXformOpOrder()
                UsdGeom.Xformable(prim).AddTranslateOp(opSuffix="sitio").Set(Gf.Vec3d(*lugar))

        poner("Bastidor", "Bastidor" + circuito.capitalize())
        centros = EN_BANDEJA_CIG_M if familia == "CIG" else EN_BANDEJA_M
        modelo = ("Preforma" if circuito == "preforma" else "Pieza") + familia
        for k in range(int(piezas)):
            bandeja, i = divmod(k, len(centros))
            poner(f"Pieza{k + 1}", modelo, (*centros[i], BANDEJAS_M[bandeja]))
        return ruta

    def instancias(self, nombre, modelos, indices, posiciones, giros):
        p = UsdGeom.PointInstancer.Define(self.etapa, self.raiz.AppendPath(nombre))
        for k, modelo in enumerate(modelos):
            self._prototipo(p, k, modelo)
        p.CreateProtoIndicesAttr(Vt.IntArray(list(indices)))
        p.CreatePositionsAttr(Vt.Vec3fArray([Gf.Vec3f(*map(float, x)) for x in posiciones]))
        p.CreateOrientationsAttr(_yaw(giros))
        return p

    def _prototipo(self, instancias, k, modelo):
        ruta = instancias.GetPath().AppendPath(f"Modelos/_{k}")
        prim = self.etapa.DefinePrim(ruta, "Xform")
        if modelo is not None:
            prim.GetReferences().AddInternalReference(modelo)
        else:
            # Hydra omite el Xform vacío al numerar los prototipos de los huecos.
            UsdGeom.Cube.Define(self.etapa, ruta.AppendChild("Vacio")).MakeInvisible()
        instancias.GetPrototypesRel().AddTarget(ruta)

    def _estanterias(self):
        tramos, cierres, giros, travesanos = [], [], [], []
        filas = defaultdict(list)
        for ruta, (x, y, z, _) in self.sitios:
            zona, *resto = ruta.split("/")
            if zona in self.geo["almacenes"] and not z:
                filas[zona, resto[0], resto[1]].append((x, y))
        for (zona, *_), puntos in filas.items():
            y = puntos[0][1]
            x0 = min(x for x, _ in puntos) - PASO_COLUMNA_M / 2
            # Donde hay un pilar falta un hueco, pero la estantería sigue.
            columnas = self.geo["almacenes"][zona]["columnas"]
            for k in range(0, columnas, 2):
                tramos.append((x0 + k * PASO_COLUMNA_M, y, 0))
            x1 = x0 + columnas * PASO_COLUMNA_M
            cierres.append((x1, y, 0))
            giros += [(x0, y, 0, 0), (x1, y, 0, 180)]
            travesanos += [(x, y, 0) for x, y in puntos]
        self.instancias(
            "Estanterias",
            [self.modelo(m) for m in ("Tramo", "Cierre", "Proteccion", "Travesanos")],
            [0] * len(tramos) + [1] * len(cierres) + [2] * len(giros) + [3] * len(travesanos),
            tramos + cierres + [g[:3] for g in giros] + travesanos,
            [0] * (len(tramos) + len(cierres)) + [g[3] for g in giros] + [0] * len(travesanos),
        )

    def _huecos(self):
        """Todos los sitios, repartidos por fila de estantería o por zona de suelo."""
        grupos = defaultdict(list)
        for i, (ruta, _) in enumerate(self.sitios):
            trozos = ruta.split("/")
            zona = "_".join(trozos[: 3 if trozos[0] in self.geo["almacenes"] else 1])
            grupos[zona.replace("-", "_")].append(i)
        self.grupo_de = {}
        self.grupos = []
        for nombre, suyos in grupos.items():
            lugares = [self.sitios[i][1] for i in suyos]
            instancias = self.instancias(
                "Existencias/" + nombre,
                [None],
                [VACIO] * len(suyos),
                [p[:3] for p in lugares],
                [p[3] for p in lugares],
            )
            grupo = {
                "instancias": instancias,
                "indices": np.zeros(len(suyos), np.int32),
                "clases": {"": VACIO},
            }
            self.grupos.append(grupo)
            for k, i in enumerate(suyos):
                self.grupo_de[i] = (grupo, k)

    def llenar(self, huecos):
        """Contenido nuevo de algunos huecos."""
        tocados = {}
        for i, clase in huecos:
            grupo, k = self.grupo_de[i]
            clases = grupo["clases"]
            if clase not in clases:
                clases[clase] = len(clases)
                with self.capa("estanterias"):
                    self._prototipo(grupo["instancias"], clases[clase], self.carga(clase))
            grupo["indices"][k] = clases[clase]
            tocados[id(grupo)] = grupo
        with self.capa("estanterias"):
            for grupo in tocados.values():
                indices = Vt.IntArray.FromNumpy(grupo["indices"])
                grupo["instancias"].GetProtoIndicesAttr().Set(indices)

    def contenido(self):
        """Clase de bastidor que se dibuja en cada hueco ocupado, leída de la escena."""
        lleno = {}
        for i, (grupo, k) in self.grupo_de.items():
            clase = grupo["instancias"].GetProtoIndicesAttr().Get()[k]
            if clase != VACIO:
                lleno[self.sitios[i][0]] = list(grupo["clases"])[clase]
        return lleno

    def posiciones(self):
        """Posición de cada hueco en la escena, en metros."""
        al_mundo = UsdGeom.XformCache().GetLocalToWorldTransform(
            self.etapa.GetPrimAtPath(self.raiz)
        )
        lugares = {id(g): g["instancias"].GetPositionsAttr().Get() for g in self.grupos}
        return {
            self.sitios[i][0]: list(al_mundo.Transform(Gf.Vec3d(lugares[id(g)][k])))
            for i, (g, k) in self.grupo_de.items()
        }

    def _luminoso(self, nombre, rgb):
        """Color que se distingue también con poca luz, para señales que no son de la planta."""
        material = UsdShade.Material.Define(
            self.etapa, self.senales.AppendPath("Colores/" + nombre)
        )
        sombreado = UsdShade.Shader.Define(self.etapa, material.GetPath().AppendChild("Sombreado"))
        sombreado.CreateIdAttr("UsdPreviewSurface")
        sombreado.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(tono(rgb))
        sombreado.CreateInput("emissiveColor", Sdf.ValueTypeNames.Color3f).Set(tono(rgb) * 0.08)
        material.CreateSurfaceOutput().ConnectToSource(sombreado.ConnectableAPI(), "surface")
        return material

    def _senal(self):
        """Cono sobre lo elegido. Se mueve en la capa USD porque es un solo elemento."""
        self.senales = self.raiz.AppendChild("Senales")
        UsdGeom.Scope.Define(self.etapa, self.senales)
        cono = UsdGeom.Cone.Define(self.etapa, self.senales.AppendChild("Elegido"))
        cono.CreateRadiusAttr(1)
        cono.CreateHeightAttr(2)
        cono.CreateAxisAttr("Z")
        self.cono, self.sitio_cono = cono, cono.AddTranslateOp()
        cono.AddRotateXOp().Set(180)
        self.tamano_cono = cono.AddScaleOp()
        UsdShade.MaterialBindingAPI.Apply(cono.GetPrim()).Bind(self._luminoso("Elegido", 0xD6246E))

    def senalar(self, objeto, punto):
        """``punto`` llega en ejes de la escena y el recinto usa los de la nave."""
        with self.capa("senalizacion"):
            self.cono.CreateVisibilityAttr().Set("inherited" if punto else "invisible")
            if punto:
                largo, ancho = self.geo["nave_m"]
                x, y, z = punto
                radio = SENAL_M[objeto[0]]
                self.tamano_cono.Set(Gf.Vec3f(radio))
                self.sitio_cono.Set(Gf.Vec3d(x + largo / 2, ancho / 2 - z, y + radio))

    def preparar_marcas(self, modos):
        """Un marco de cada color para todos los huecos. Solo se dibujan los marcados."""
        if self.marcos:
            return
        with self.capa("senalizacion"):
            self._marcos(modos)
        self.marcar([])

    def _marcos(self, modos):
        self.marcos = UsdGeom.PointInstancer.Define(self.etapa, self.senales.AppendChild("Marcas"))
        self.clases = {}
        for clase, _, rgb in (c for m in modos.values() for c in m["clases"]):
            k = self.clases[clase] = len(self.clases)
            caja = UsdGeom.Cube.Define(
                self.etapa, self.marcos.GetPath().AppendPath(f"Modelos/_{k}")
            )
            caja.CreateSizeAttr(1)
            caja.AddTranslateOp().Set(Gf.Vec3d(0, 0, MARCA_M[2] / 2))
            caja.AddScaleOp().Set(Gf.Vec3f(*MARCA_M))
            UsdShade.MaterialBindingAPI.Apply(caja.GetPrim()).Bind(self._luminoso(clase, rgb))
            self.marcos.GetPrototypesRel().AddTarget(caja.GetPath())

    def marcar(self, marcas):
        lugares = [self.sitios[i][1] for i, _ in marcas]
        with self.capa("senalizacion"), Sdf.ChangeBlock():
            self.marcos.CreateProtoIndicesAttr().Set(
                Vt.IntArray([self.clases[c] for _, c in marcas])
            )
            self.marcos.CreatePositionsAttr().Set(
                Vt.Vec3fArray([Gf.Vec3f(*map(float, p[:3])) for p in lugares])
            )
            self.marcos.CreateOrientationsAttr().Set(
                _yaw([p[3] for p in lugares]) if lugares else Vt.QuathArray()
            )

    def _luces(self):
        """Campanas en la nave, con una luz cada una."""
        largo, ancho = self.geo["nave_m"]
        n, m = round(largo / CAMPANAS_CADA_M), round(ancho / CAMPANAS_CADA_M)
        campanas = [
            ((i + 0.5) * largo / n, (j + 0.5) * ancho / m, CAMPANA_M)
            for i in range(n)
            for j in range(m)
        ]
        self.instancias(
            "Campanas", [self.modelo("Campana")], [0] * len(campanas), campanas, [0] * len(campanas)
        )
        for k, (x, y, z) in enumerate(campanas):
            luz = UsdLux.DiskLight.Define(self.etapa, self.raiz.AppendPath(f"Luces/Campana{k + 1}"))
            luz.CreateRadiusAttr(0.2)
            luz.CreateIntensityAttr(600000)
            luz.CreateColorAttr(tono(0xFFF6E8))
            luz.AddTranslateOp().Set(Gf.Vec3d(x, y, z - 0.05))
        self.luces = UsdGeom.Imageable(self.etapa.GetPrimAtPath(self.raiz.AppendChild("Luces")))
        self.campanas = UsdGeom.Imageable(
            self.etapa.GetPrimAtPath(self.raiz.AppendChild("Campanas"))
        )

    def ver(self, jornada, dentro):
        """El turno corto también admite la envolvente y sus luces, sin almacenes ni patio."""
        raiz = self.etapa.GetPrimAtPath(self.raiz)
        almacenes = [p for p in raiz.GetChildren() if p.GetName() not in ("Luces", "Campanas")]
        cierre = [p for p in self.edificio.GetChildren() if p.GetName() != "Pilares"]
        for prim, visible in (
            (raiz, jornada or dentro),
            *((prim, jornada) for prim in almacenes),
            (self.patio, jornada),
            (self.edificio, jornada or dentro),
            *((prim, dentro) for prim in cierre),
        ):
            UsdGeom.Imageable(prim).CreateVisibilityAttr().Set(
                "inherited" if visible else "invisible"
            )
        self.campanas.CreateVisibilityAttr().Set("inherited" if dentro else "invisible")
        # El interior recibe mucha menos luz que el patio. La exposición se adapta en un segundo.
        ajustes = carb.settings.get_settings()
        ajustes.set("/rtx/post/histogram/enabled", bool(jornada or dentro))
        ajustes.set("/rtx/post/histogram/tau", 1.0)
