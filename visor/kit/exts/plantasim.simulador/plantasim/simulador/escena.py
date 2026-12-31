"""Escena USD de la planta. Recibe de `espejo.mjs` las mallas y lo que cambia en cada instante.

Los nodos, su color y si se ven van en la capa USD. El movimiento se escribe en Fabric, la copia que dibuja Omniverse,
porque pasar cada matriz por USD deja la reproducción a la mitad de imágenes por segundo.
"""

import importlib.util
import re
import unicodedata
from pathlib import Path

import carb.settings
import numpy as np
import usdrt
from pxr import Gf, Sdf, Tf, UsdGeom, UsdLux, Vt

from .exterior import Exterior
from .gemelo import RAIZ, RECURSOS
from .logistica import Logistica
from .personajes import PREFIJO, Personajes, cuaterniones

BASE = Sdf.Path("/PlantaSim")
FORMAS = BASE.AppendChild("Formas")
MATERIALES = BASE.AppendChild("Materiales")
CAMARA = BASE.AppendChild("Camara")
PLANTA = BASE.AppendChild("_Planta")
F = Sdf.ValueTypeNames
UNIFORMES = {
    "subdivisionScheme",
    "xformOpOrder",
    "info:id",
    "info:implementationSource",
    "info:mdl:sourceAsset",
    "info:mdl:sourceAsset:subIdentifier",
}
ACABADOS = RAIZ / "visor/kit/exts/plantasim.simulador/data/planta.mdl"
TEXTURAS = RECURSOS / "logistica/texturas"
TEXTURA_DE = {"Nave": ("textura", "hormigon.png"), "Pintado": ("relieve", "pintura_relieve.png")}
DESNUDO = 0.5  # metal a partir del cual una superficie se ve sin pintar
BRILLO = 0.75  # el trazado de rayos pide algo menos de rugosidad que el navegador para dar el mismo aspecto


def nombre_usd(texto):
    """Identificador válido en USD. El nombre con tildes queda en `displayName`."""
    llano = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode()
    return "_" + re.sub(r"[^A-Za-z0-9]+", "_", llano)


def atributo(prim, nombre, tipo, valor, interpolacion=None):
    spec = prim.attributes.get(nombre)
    if spec is None:
        fijo = Sdf.VariabilityUniform if nombre in UNIFORMES else Sdf.VariabilityVarying
        spec = Sdf.AttributeSpec(prim, nombre, tipo, fijo)
    if valor is not None:
        spec.default = valor
    if interpolacion:
        spec.SetInfo("interpolation", interpolacion)
    return spec


class _MatricesPython:
    def __init__(self, fabric):
        self.fabric = fabric
        self.vivas = {}

    def vincular(self, i, ruta):
        matriz = self.fabric.GetPrimAtPath(ruta).GetAttribute("omni:fabric:localMatrix")
        if not matriz.IsValid():
            return False
        self.vivas[i] = matriz
        return True

    def aplicar(self, ids, filas):
        for i, fila in zip(ids.tolist(), filas.tolist(), strict=True):
            self.vivas[i].Set(usdrt.Gf.Matrix4d(*fila))


class Escena:
    def __init__(self, etapa, etapa_id):
        self.etapa = etapa
        self.fabric = usdrt.Usd.Stage.Attach(etapa_id)
        ruta = carb.settings.get_settings().get("/plantasim/matrices")
        convertir = cuaterniones
        if ruta:
            spec = importlib.util.spec_from_file_location("_matrices", ruta)
            modulo = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo)
            self.lote = modulo.Matrices(etapa_id)
            convertir = getattr(modulo, "cuaterniones", cuaterniones)
        else:
            self.lote = _MatricesPython(self.fabric)
        self.capa = etapa.GetRootLayer()
        UsdGeom.SetStageUpAxis(etapa, UsdGeom.Tokens.y)
        UsdGeom.SetStageMetersPerUnit(etapa, 1)
        etapa.SetDefaultPrim(UsdGeom.Xform.Define(etapa, BASE).GetPrim())
        UsdGeom.Scope.Define(etapa, MATERIALES)
        UsdGeom.Imageable(UsdGeom.Scope.Define(etapa, FORMAS)).MakeInvisible()
        cielo = UsdLux.DomeLight.Define(etapa, BASE.AppendPath("Luces/Cielo"))
        sol = UsdLux.DistantLight.Define(etapa, BASE.AppendPath("Luces/Sol"))
        sol.CreateAngleAttr(1.5)
        self.geometrias = {}
        self.mallas = {}
        self.de_modelo = {}  # número de instancia: ruta de lo que se carga de un archivo
        self.instancias = {}  # número de instancia: su prim
        self.matrices = {}  # número de instancia: el atributo con su matriz
        self.por_vincular = []
        self.ultimas = np.empty((0, 16))
        self.movidas = np.empty(0, bool)  # matrices que aún no están en la capa USD
        self.vistas = {}  # número de instancia: el atributo con su visibilidad
        self.escondidas = np.empty(0, bool)
        self.materiales = {}
        self.raices = {}
        UsdGeom.Xform.Define(etapa, PLANTA)
        # Encima de la capa raíz, porque esconde nodos que esa capa muestra.
        self.sin_estados = Sdf.Layer.CreateAnonymous("sin_estados.usda")
        self.ocultos = []
        etapa.GetSessionLayer().subLayerPaths.append(self.sin_estados.identifier)
        self.logistica = Logistica(etapa, BASE, PLANTA)
        self.personajes = Personajes(etapa, self.fabric, BASE, convertir)
        self.exterior = Exterior(self.logistica, sol, cielo, mirar)

        self.apliques = []
        for i in range(3):
            luz = UsdLux.SphereLight.Define(etapa, BASE.AppendChild(f"Escalera{i}"))
            luz.CreateRadiusAttr(0.16)
            self.apliques.append((luz.CreateIntensityAttr(0), luz.AddTranslateOp()))

    def iluminar_escalera(self, tramo):
        for i, (intensidad, posicion) in enumerate(self.apliques):
            intensidad.Set(18000 if tramo else 0)
            if tramo:
                pie, fin = (Gf.Vec3d(*p) for p in tramo)
                posicion.Set(pie + (fin - pie) * (i / 2) + Gf.Vec3d(0, 2.65, 0))

    def colorear(self, puestos, visible):
        """Muestra o esconde la peana y la baliza con el estado de cada puesto. Son sobreescrituras en su propia capa."""
        self.ocultos = [
            ruta.AppendChild(nombre_usd(parte))
            for ruta in (() if visible else puestos)
            for parte in ("Suelo", "Baliza")
        ]
        with Sdf.ChangeBlock():
            self.sin_estados.Clear()
            self._esconder(self.sin_estados)

    def _esconder(self, capa):
        for ruta in self.ocultos:
            atributo(Sdf.CreatePrimInLayer(capa, ruta), "visibility", F.Token, "invisible")

    def _vincular(self):
        """Fabric recibe un nodo nuevo al dibujar el cuadro siguiente a su alta."""
        self.por_vincular = [
            i for i in self.por_vincular if not self.lote.vincular(i, str(self.instancias[i].path))
        ]

    def exportar(self, ruta):
        """Guarda la escena en el instante que se ve, con cada capa en un archivo al lado del principal."""
        ruta = Path(ruta)
        with Sdf.ChangeBlock():
            for i in np.flatnonzero(self.movidas):
                self.matrices[i].default = Gf.Matrix4d(*self.ultimas[i].tolist())
            self.personajes.guardar()
        self.movidas.fill(False)
        principal = Sdf.Layer.CreateAnonymous()
        principal.TransferContent(self.capa)
        self._esconder(principal)
        capas = {f"{ruta.stem}-{k}.usdc": c for k, c in self.logistica.capas.items()}
        principal.subLayerPaths = [f"./{nombre}" for nombre in reversed(capas)]
        try:
            guardada = principal.Export(str(ruta)) and all(
                c.Export(str(ruta.with_name(nombre))) for nombre, c in capas.items()
            )
        except Tf.ErrorException:
            guardada = False
        if not guardada:
            raise ValueError("No se ha podido guardar la escena")

    def aplicar(self, cuadro, maniobra):
        if self.por_vincular:
            self._vincular()
        nuevas = cuadro["nuevas"]
        for g in nuevas["geometrias"]:
            self.geometrias[g["id"]] = g
        modelos = [
            (
                m,
                self.personajes.cuerpo(m)
                if m["modelo"].startswith(PREFIJO)
                else self.logistica.modelo(m["modelo"], m.get("visita")),
            )
            for m in nuevas["modelos"]
        ]
        self.logistica.llenar(cuadro["huecos"])
        self.exterior.actualizar(
            cuadro["civil_s"] if cuadro["raices"]["Planta"] else None, maniobra
        )
        self.logistica.senalar(*(cuadro["senal"] or (None, None)))
        if cuadro["marcas"] is not None:
            self.logistica.marcar(cuadro["marcas"])
        # Un solo aviso de cambio por cuadro, también para miles de instancias.
        with Sdf.ChangeBlock():
            aspectos = {a["id"]: a for a in cuadro["aspectos"]}
            for m in nuevas["mallas"]:
                self._alta(m, aspectos.pop(m["id"]))
            for m, modelo in modelos:
                self._alta_modelo(m, modelo)
            for a in aspectos.values():
                self._pintar(self.mallas[a["id"]], a)
            for k, visible in cuadro["raices"].items():
                if self.raices.get(k) != visible and self.capa.GetPrimAtPath(
                    BASE.AppendChild(nombre_usd(k))
                ):
                    self.raices[k] = visible
                    self._ver(self.capa.GetPrimAtPath(BASE.AppendChild(nombre_usd(k))), visible)
            self._mover(cuadro["ids"], cuadro["matrices"], cuadro["ocultas"])
            for i, *rgb in cuadro["tintes"]:
                self._tenir(i, rgb)
            for k, desde, n in cuadro["tramos"]:
                self._recortar(self.mallas[k], desde, n)
            for k, n in cuadro["cuentas"]:
                m = self.mallas[k]
                m["puntos"].default = Vt.Vec3fArray.FromNumpy(m["nube"][:n])
                m["prototipos"].default = Vt.IntArray(n)

    def _mover(self, ids, datos, ocultas):
        # espejo.mts asigna índices consecutivos al dar de alta cada grupo.
        n = len(self.instancias)
        if n > len(self.movidas):
            antes = len(self.movidas)
            self.ultimas.resize((n, 16))
            self.movidas.resize(n)
            self.escondidas.resize(n)
            self.escondidas[antes:] = True
        self.escondidas[ocultas] = True
        for i in ocultas.tolist():
            self.vistas[i].default = "invisible"
        self.personajes.ocultar(ocultas)
        matrices = datos.reshape(-1, 16).astype(float)
        self.personajes.mover(ids, matrices.reshape(-1, 4, 4))
        self.ultimas[ids] = matrices
        self.movidas[ids] = True
        # Hasta que Fabric reciba el alta solo se escribe en USD.
        activos, filas = ids, matrices
        mostrar = self.escondidas[ids]
        if self.por_vincular:
            pendientes = np.isin(ids, self.por_vincular)
            mostrar |= pendientes
            activos, filas = ids[~pendientes], matrices[~pendientes]
        self.lote.aplicar(activos, filas)
        # Al volver a verse, Omniverse relee el nodo de la capa.
        altas = ids[mostrar]
        for i in altas.tolist():
            self.matrices[i].default = Gf.Matrix4d(*self.ultimas[i].tolist())
            self.vistas[i].default = "inherited"
        self.escondidas[altas] = False
        self.movidas[altas] = False

    def _prim(self, ruta, tipo):
        prim = Sdf.CreatePrimInLayer(self.capa, ruta)
        prim.specifier = Sdf.SpecifierDef
        prim.typeName = tipo
        return prim

    def _nodo(self, ruta):
        """Nodo de una ruta de nombres, con los que le faltan por encima."""
        camino = BASE
        for x in ruta:
            camino = camino.AppendChild(nombre_usd(x))
            if not self.capa.GetPrimAtPath(camino):
                self._prim(camino, "Xform").SetInfo("displayName", x)
        return self.capa.GetPrimAtPath(camino)

    def _ver(self, prim, visible):
        return atributo(prim, "visibility", F.Token, "inherited" if visible else "invisible")

    def _colocar(self, prim):
        atributo(prim, "xformOpOrder", F.TokenArray, ["xformOp:transform"])
        return atributo(prim, "xformOp:transform", F.Matrix4d, Gf.Matrix4d(1))

    def _alta(self, m, aspecto):
        g = self.geometrias[m["geometria"]]
        cuerpo = FORMAS.AppendChild(f"_{m['id']}")
        # RTX conserva la topología inicial de las instancias al cambiar el corte.
        ruta = m["rutas"][0]
        directa = len(m["rutas"]) == 1 and (
            ruta[0] == "Pieza" or ruta[:2] == ["Planta", "DetallePieza"]
        )
        if directa or m["nube"] is not None:
            # Sin referencias compartidas, la forma se guarda en el propio nodo.
            cuerpo = self._nodo(m["rutas"][0]).path.AppendChild("Forma")
        forma = self._prim(cuerpo, "Xform")
        malla = self._prim(cuerpo.AppendChild("Malla"), "Mesh")
        malla.SetInfo("apiSchemas", Sdf.TokenListOp.Create(prependedItems=["MaterialBindingAPI"]))
        atributo(
            malla, "points", F.Point3fArray, Vt.Vec3fArray.FromNumpy(g["puntos"].reshape(-1, 3))
        )
        atributo(
            malla,
            "normals",
            F.Normal3fArray,
            Vt.Vec3fArray.FromNumpy(g["normales"].reshape(-1, 3)),
            "vertex",
        )
        atributo(malla, "subdivisionScheme", F.Token, "none")
        atributo(malla, "doubleSided", F.Bool, True)
        datos = {**m, "g": g, "malla": malla}
        self.mallas[m["id"]] = datos
        self._recortar(datos, 0, len(g["indices"]))
        self._pintar(datos, aspecto)
        for k, ruta in enumerate(m["rutas"]):
            i = m["primero"] + k
            prim = self._nodo(ruta)
            if m["nube"] is not None:
                prim.typeName = "PointInstancer"
                matrices = m["nube"].reshape(-1, 16)
                datos["nube"] = matrices[:, 12:15].copy()
                # Todas las instancias de una nube tienen el mismo tamaño y ninguna gira.
                self._colocar(forma).default = Gf.Matrix4d().SetScale(
                    Gf.Vec3d(*matrices[0, [0, 5, 10]].tolist())
                )
                Sdf.RelationshipSpec(prim, "prototypes", False).targetPathList.explicitItems = [
                    cuerpo
                ]
                datos["puntos"] = atributo(prim, "positions", F.Point3fArray, Vt.Vec3fArray())
                datos["prototipos"] = atributo(prim, "protoIndices", F.IntArray, Vt.IntArray())
            elif not directa:
                prim.referenceList.prependedItems = [Sdf.Reference("", cuerpo)]
                prim.instanceable = not m["tenida"]
            self._registrar(i, prim)

    def _registrar(self, i, prim):
        self.instancias[i] = prim
        self.matrices[i] = self._colocar(prim)
        self.vistas[i] = self._ver(prim, False)
        self.por_vincular.append(i)

    def _alta_modelo(self, m, modelo):
        """Nodo de un modelo que se carga de su archivo, o uno por cada parte del cuerpo de una persona."""
        for k, ruta in enumerate(m["rutas"]):
            i = m["primero"] + k
            prim = self._nodo(ruta)
            if modelo and not m["modelo"].startswith(PREFIJO):
                dentro = self._prim(prim.path.AppendChild("Modelo"), "Xform")
                dentro.referenceList.prependedItems = [Sdf.Reference("", modelo)]
                dentro.instanceable = True
            self._registrar(i, prim)
            self.de_modelo[i] = ruta
        if m["modelo"].startswith(PREFIJO):
            self.personajes.alta(m, self._nodo(m["rutas"][0][:-1]), modelo)

    def _recortar(self, m, desde, n):
        indices = m["g"]["indices"][desde : desde + n].astype(np.int32)
        atributo(m["malla"], "faceVertexIndices", F.IntArray, Vt.IntArray.FromNumpy(indices))
        atributo(m["malla"], "faceVertexCounts", F.IntArray, Vt.IntArray(len(indices) // 3, 3))

    def _pintar(self, m, aspecto):
        g = m["g"]
        color = np.asarray(aspecto["color"], np.float32)
        if aspecto["porVertice"]:
            colores = g["colores"].reshape(-1, g["canales"])
            m["color"] = colores[:, :3] * color
            if g["canales"] == 4:
                opacidad = colores[:, 3] * aspecto["opacidad"]
                atributo(
                    m["malla"],
                    "primvars:displayOpacity",
                    F.FloatArray,
                    Vt.FloatArray.FromNumpy(opacidad),
                    "vertex",
                )
        else:
            m["color"] = color[None]
        self._color(m["malla"], m["color"])
        if aspecto["transparente"] and not aspecto["porVertice"]:
            # Con sombra, lo que hay detrás de una superficie transparente queda a oscuras.
            atributo(m["malla"], "primvars:doNotCastShadows", F.Bool, True)
        clave = (
            aspecto["metal"],
            aspecto["rugosidad"],
            aspecto["transparente"],
            aspecto["opacidad"],
            aspecto["plano"],
            g["canales"] if aspecto["porVertice"] else 0,
        )
        enlace = m["malla"].relationships.get("material:binding") or Sdf.RelationshipSpec(
            m["malla"], "material:binding", False
        )
        enlace.targetPathList.explicitItems = [self._material(clave)]

    def _color(self, malla, colores):
        valor = Vt.Vec3fArray.FromNumpy(np.ascontiguousarray(colores, np.float32))
        atributo(
            malla,
            "primvars:displayColor",
            F.Color3fArray,
            valor,
            "vertex" if len(colores) > 1 else "constant",
        )

    def _tenir(self, i, rgb):
        m = next(x for x in self.mallas.values() if 0 <= i - x["primero"] < len(x["rutas"]))
        encima = Sdf.CreatePrimInLayer(self.capa, self.instancias[i].path.AppendChild("Malla"))
        self._color(encima, m["color"] * np.asarray(rgb, np.float32))

    def _material(self, clave):
        if clave in self.materiales:
            return self.materiales[clave]
        metal, rugosidad, transparente, opacidad, plano, canales = clave
        ruta = self.materiales[clave] = MATERIALES.AppendChild(f"_{len(self.materiales) + 1}")
        self._prim(ruta, "Material")
        if not transparente and not plano:
            self._acabado(ruta, "Pintado" if metal else "Nave", metal, rugosidad)
            return ruta
        salida = atributo(self.capa.GetPrimAtPath(ruta), "outputs:surface", F.Token, None)
        sombreado = self._prim(ruta.AppendChild("Sombreado"), "Shader")
        atributo(sombreado, "info:id", F.Token, "UsdPreviewSurface")
        Sdf.AttributeSpec(sombreado, "outputs:surface", F.Token)
        salida.connectionPathList.explicitItems = [sombreado.path.AppendProperty("outputs:surface")]
        atributo(sombreado, "inputs:metallic", F.Float, metal)
        atributo(sombreado, "inputs:roughness", F.Float, rugosidad)

        def leer(primvar, tipo, valor, entrada):
            lector = self._prim(ruta.AppendChild(primvar), "Shader")
            atributo(lector, "info:id", F.Token, f"UsdPrimvarReader_{tipo}")
            atributo(lector, "inputs:varname", F.String, primvar)
            Sdf.AttributeSpec(lector, "outputs:result", valor)
            atributo(
                sombreado, f"inputs:{entrada}", F.Color3f if valor == F.Float3 else valor, None
            ).connectionPathList.explicitItems = [lector.path.AppendProperty("outputs:result")]

        leer("displayColor", "float3", F.Float3, "emissiveColor" if plano else "diffuseColor")
        if plano:
            atributo(sombreado, "inputs:diffuseColor", F.Color3f, Gf.Vec3f(0))
        if transparente and canales == 4:
            leer("displayOpacity", "float", F.Float, "opacity")
        elif transparente:
            atributo(sombreado, "inputs:opacity", F.Float, opacidad)
        return ruta

    def _acabado(self, ruta, nombre, metal, rugosidad):
        """Material con textura de `planta.mdl`, que toma el color de la malla."""
        sombreado = self._prim(ruta.AppendChild("Sombreado"), "Shader")
        atributo(sombreado, "info:implementationSource", F.Token, "sourceAsset")
        atributo(sombreado, "info:mdl:sourceAsset", F.Asset, Sdf.AssetPath(ACABADOS.as_posix()))
        atributo(sombreado, "info:mdl:sourceAsset:subIdentifier", F.Token, nombre)
        salida = Sdf.AttributeSpec(sombreado, "outputs:out", F.Token)
        if metal:
            atributo(sombreado, "inputs:metal", F.Float, metal)
        # El acero y el aluminio vistos no llevan el relieve de la pintura.
        if metal < DESNUDO:
            entrada, archivo = TEXTURA_DE[nombre]
            textura = Sdf.AssetPath((TEXTURAS / archivo).as_posix())
            atributo(sombreado, f"inputs:{entrada}", F.Asset, textura)
        atributo(sombreado, "inputs:rugosidad", F.Float, rugosidad * BRILLO)
        atributo(
            self.capa.GetPrimAtPath(ruta), "outputs:mdl:surface", F.Token, None
        ).connectionPathList.explicitItems = [salida.path]


def mirar(ojo, objetivo):
    """Matriz de una cámara o una luz en `ojo` que apunta a `objetivo`."""
    return Gf.Matrix4d().SetLookAt(ojo, objetivo, Gf.Vec3d(0, 1, 0)).GetInverse()
