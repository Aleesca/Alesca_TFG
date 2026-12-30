"""Personajes de la planta. De Node llega una matriz por parte del cuerpo y aquí se completan las demás juntas:
clavículas, torsión de los brazos, cuello, dedos y punteras.

Las matrices van por filas, como en USD. `visor/personajes.py` guarda el esqueleto con los ejes de las partes, así que
la pose de una junta es la matriz de la parte que sigue con el desplazamiento que tenía en reposo.
"""

import numpy as np
import usdrt
from pxr import Sdf, UsdGeom, UsdSkel, Vt

from .gemelo import RECURSOS

ARCHIVO = RECURSOS / "personas/personas.usdc"
PREFIJO = "Personas/"
TRONCO = {"pelvis": "Pelvis", "abdomen": "Spine", "torso": "Spine1", "cabeza": "Neck"}
MIEMBROS = {
    "brazo": "UpperArm",
    "antebrazo": "Forearm",
    "mano": "Hand",
    "muslo": "Thigh",
    "pierna": "Calf",
    "pie": "Foot",
}
# Van por el eje del cuerpo, sin la profundidad de su junta. La cabeza ya trae la suya.
EN_EJE = ("pelvis", "abdomen", "torso")
LADOS = {"_i": "L_", "_d": "R_"}
SIGNO = np.array([1.0, -1.0])
DEDOS = [[f"Finger{d}{f}" for f in ("", 1, 2)] for d in range(5)]
# Junta de cada parte y, para las que no son de ninguna, la parte a la que van unidas.
JUNTA_DE = TRONCO | {p + fin: lado + j for fin, lado in LADOS.items() for p, j in MIEMBROS.items()}
SIGUE_A = {j: p for p, j in JUNTA_DE.items()} | {"Spine2": "torso", "Head": "cabeza"}
for _fin, _lado in LADOS.items():
    SIGUE_A |= {_lado + "Clavicle": "torso", _lado + "UpperArmSwing": "brazo" + _fin}
    SIGUE_A |= {_lado + "ForearmTwist": "antebrazo" + _fin, _lado + "Toe0": "pie" + _fin}
    SIGUE_A |= {_lado + j: "mano" + _fin for dedo in DEDOS for j in dedo}
# La última falange se dobla menos que la anterior.
PUNTA = 0.6
# Con la mano cerrada, en radianes: lo que gira el pulgar hacia la palma, lo que se acerca a los dedos y lo que se dobla.
OPONE, JUNTA, PULGAR = 0.8, 0.45, (0.15, 0.5, 0.65)
# El pulgar solo depende de lo cerrada que está la mano. Sus poses se calculan una vez, cada tantos radianes.
PASO, CIERRE_MAXIMO = 0.02, 1.6
ARRIBA = np.array([0.0, 1.0, 0.0])


def _cruz(a, b):
    """Producto vectorial. El de NumPy tarda varias veces más con pocos vectores."""
    a0, a1, a2 = a[..., 0], a[..., 1], a[..., 2]
    b0, b1, b2 = b[..., 0], b[..., 1], b[..., 2]
    return np.stack([a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0], -1)


def _por(a, b):
    return np.einsum("...i,...i", a, b)


def _unidad(v):
    return v / np.sqrt(np.maximum(_por(v, v), 1e-18))[..., None]


def _girar(eje, seno, coseno):
    """Giro alrededor de un eje unitario, dado por su seno y su coseno."""
    x, y, z = eje[..., 0], eje[..., 1], eje[..., 2]
    o = np.zeros_like(x)
    cruz = np.stack([o, z, -y, -z, o, x, y, -x, o], -1).reshape(*x.shape, 3, 3)
    fuera = eje[..., :, None] * eje[..., None, :]
    c = coseno[..., None, None]
    return c * np.eye(3) + seno[..., None, None] * cruz + (1 - c) * fuera


def _angular(eje, angulo):
    return _girar(np.broadcast_to(eje, (*np.shape(angulo), 3)), np.sin(angulo), np.cos(angulo))


def _llevar(a, b):
    """Giro más corto entre dos direcciones unitarias."""
    eje = _cruz(a, b)
    seno = np.sqrt(_por(eje, eje))
    return _girar(eje / np.maximum(seno, 1e-9)[..., None], seno, _por(a, b))


def _entre(a, b, u):
    """Orientación intermedia entre dos."""
    y = _unidad((1 - u) * a[..., 1, :] + u * b[..., 1, :])
    z = (1 - u) * a[..., 2, :] + u * b[..., 2, :]
    z = _unidad(z - _por(z, y)[..., None] * y)
    return np.stack([_cruz(y, z), y, z], -2)


def cuaterniones(r):
    """Cuaterniones (x, y, z, w) de giros por filas. Se despejan de su mayor componente."""
    x, y, z = np.diagonal(r, axis1=-2, axis2=-1).transpose(-1, *range(r.ndim - 2))
    suma = {(i, k): r[..., i, k] + r[..., k, i] for i, k in ((0, 1), (0, 2), (1, 2))}
    resta = {(i, k): r[..., i, k] - r[..., k, i] for i, k in ((1, 2), (2, 0), (0, 1))}
    tabla = np.stack(
        [
            np.stack([1 + x - y - z, suma[0, 1], suma[0, 2], resta[1, 2]], -1),
            np.stack([suma[0, 1], 1 - x + y - z, suma[1, 2], resta[2, 0]], -1),
            np.stack([suma[0, 2], suma[1, 2], 1 - x - y + z, resta[0, 1]], -1),
            np.stack([resta[1, 2], resta[2, 0], resta[0, 1], 1 + x + y + z], -1),
        ],
        -2,
    )
    mayor = np.diagonal(tabla, axis1=-2, axis2=-1).argmax(-1)
    return _unidad(np.take_along_axis(tabla, mayor[..., None, None], -2)[..., 0, :]).astype(
        np.float32
    )


def _pulgar(puntos, signo):
    """Giros y posiciones de las tres juntas del pulgar en la mano, para cada cierre."""
    cierre = np.arange(0, CIERRE_MAXIMO, PASO)
    hacia = _unidad(puntos[2] - puntos[0])
    eje = _unidad(_cruz(hacia, np.array([-signo, 0, 0])))
    base, medio, punta = (_angular(eje, v * cierre) for v in PULGAR)
    # Se acerca a las yemas y se pone delante de la palma.
    acerca = _angular(_unidad(_cruz(hacia, -ARRIBA)), JUNTA * cierre)
    uno = base @ acerca @ _angular(ARRIBA, -signo * OPONE * cierre)
    dos = medio @ uno
    sitios = [np.broadcast_to(puntos[0], (len(cierre), 3))]
    sitios.append(sitios[0] + (puntos[1] - puntos[0]) @ uno)
    sitios.append(sitios[1] + (puntos[2] - puntos[1]) @ dos)
    return np.stack([uno, dos, punta @ dos], 1), np.stack(sitios, 1)


class Cuerpo:
    """Un esqueleto en reposo: cada junta vista desde la parte que sigue."""

    def __init__(self, juntas, reposo):
        j = {nombre: k for k, nombre in enumerate(juntas)}
        partes = {p: reposo[j[k]].copy() for p, k in JUNTA_DE.items()}
        for p in EN_EJE:
            partes[p][3, :2] = 0
        inversa = {p: np.linalg.inv(m) for p, m in partes.items()}
        self.local = np.stack(
            [m @ inversa[SIGUE_A[n]] for n, m in zip(juntas, reposo, strict=True)]
        )
        # El brazo caído visto desde el tronco y la mano recta vista desde el antebrazo.
        self.caido = np.stack(
            [reposo[j[lado + "UpperArm"]] @ inversa["torso"] for lado in LADOS.values()]
        )
        self.recta = np.stack(
            [reposo[j[lado + "Hand"]] @ inversa["antebrazo" + fin] for fin, lado in LADOS.items()]
        )[..., :3, :3]
        pulgares = [
            _pulgar(self.local[[j[lado + n] for n in DEDOS[0]], 3, :3], signo)
            for lado, signo in zip(LADOS.values(), SIGNO, strict=True)
        ]
        self.pulgar = [np.stack(x) for x in zip(*pulgares, strict=True)]


class Esqueletos:
    """Completa las juntas de muchas personas a la vez. Los ejes de las matrices son persona, lado y junta."""

    def __init__(self, juntas, partes):
        j = {nombre: k for k, nombre in enumerate(juntas)}
        p = {nombre: k for k, nombre in enumerate(partes)}
        self.juntas = juntas
        self.sigue = [p[SIGUE_A[n]] for n in juntas]
        self.j = {
            n: [j[lado + n] for lado in LADOS.values()]
            for n in ("Clavicle", "UpperArm", "UpperArmSwing", "ForearmTwist", "Toe0")
        }
        self.p = {
            n: [p[n + fin] for fin in LADOS]
            for n in (*MIEMBROS, "indice", "yema", "dedos", "falanges")
        }
        self.torso, self.cabeza, self.cuello = p["torso"], p["cabeza"], j["Neck"]
        self.dedos = np.array(
            [[[j[lado + n] for n in dedo] for dedo in DEDOS] for lado in LADOS.values()]
        )
        # Los dedos se encadenan desde la muñeca en _cerrar.
        self.restantes = np.setdiff1d(np.arange(len(juntas)), self.dedos)
        self.origen = np.asarray(self.sigue)[self.restantes]
        self.cuerpos = {}
        self.tablas = None

    def cuerpo(self, reposo):
        """Número del cuerpo con esas medidas. Los personajes que las comparten usan el mismo."""
        clave = reposo.round(4).tobytes()
        if clave not in self.cuerpos:
            self.cuerpos[clave] = len(self.cuerpos), Cuerpo(self.juntas, reposo)
            todos = [c for _, c in self.cuerpos.values()]
            self.tablas = {
                n: np.stack([getattr(c, n) for c in todos]) for n in ("local", "caido", "recta")
            }
            self.tablas["pulgar"] = [np.stack([c.pulgar[k] for c in todos]) for k in (0, 1)]
            local = self.tablas["local"]
            puntos = local[:, self.dedos[:, 1:], 3, :3]
            self.tablas["nudillos"] = puntos[..., :1, :]
            self.tablas["tramos"] = np.diff(puntos, axis=-2)
            self.tablas["local"] = local[:, self.restantes, :, :3]
        return self.cuerpos[clave][0]

    def posar(self, cual, partes):
        """Giros y posiciones de las juntas. `cual` da el cuerpo de cada persona y `partes`, sus matrices."""
        r, t = partes[..., :3, :3], partes[..., 3, :3]
        giro = np.empty((len(cual), len(self.juntas), 3, 3))
        sitio = np.empty(giro.shape[:-1])
        pose = self.tablas["local"][cual] @ r[:, self.origen]
        giro[:, self.restantes] = pose[..., :3, :]
        sitio[:, self.restantes] = pose[..., 3, :] + t[:, self.origen]
        giro[:, self.cuello] = _entre(r[:, self.torso], r[:, self.cabeza], 0.5)
        brazo, antebrazo, mano, pie = (
            r[:, self.p[n]] for n in ("brazo", "antebrazo", "mano", "pie")
        )
        # La clavícula apunta al hombro, que sube y se adelanta con el brazo.
        caido = self.tablas["caido"][cual]
        torso = r[:, self.torso, None]
        hombro = (caido[..., 3:, :3] @ torso)[..., 0, :] + t[:, self.torso, None]
        desde = sitio[:, self.j["Clavicle"]]
        gira = _llevar(_unidad(hombro - desde), _unidad(sitio[:, self.j["UpperArm"]] - desde))
        giro[:, self.j["Clavicle"]] = giro[:, self.j["Clavicle"]] @ gira
        # La manga reparte la torsión: nada en el hombro y toda la de la mano en la muñeca.
        colgado = caido[..., :3, :3] @ torso
        giro[:, self.j["UpperArmSwing"]] = colgado @ _llevar(colgado[..., 1, :], brazo[..., 1, :])
        recta = self.tablas["recta"][cual] @ antebrazo
        ancho = (recta[..., 0:1, :] @ _llevar(recta[..., 1, :], mano[..., 1, :]))[..., 0, :]
        seno, coseno = (
            _por(_cruz(ancho, mano[..., 0, :]), mano[..., 1, :]),
            _por(ancho, mano[..., 0, :]),
        )
        giro[:, self.j["ForearmTwist"]] = antebrazo @ _girar(antebrazo[..., 1, :], seno, coseno)
        # Al levantar el talón, la puntera se queda más cerca del suelo.
        frente = _unidad(pie[..., 2, :] * (1, 0, 1))
        arriba = np.broadcast_to(ARRIBA, frente.shape)
        plano = np.stack([_cruz(arriba, frente), arriba, frente], -2)
        giro[:, self.j["Toe0"]] = _entre(pie, plano, 0.6)
        self._cerrar(cual, r, mano, t[:, self.p["mano"]], giro, sitio)
        return giro, sitio

    def _cerrar(self, cual, r, mano, muneca, giro, sitio):
        """Dedos encadenados desde el nudillo, con lo que se doblan el índice y los otros tres."""
        normal = mano[..., 2, :]

        def dobla(a, b):
            a, b = a[..., 0, :], b[..., 0, :]
            return np.arctan2(_por(_cruz(a, b), normal), _por(a, b))

        indice, yema, dedos, falanges = (
            r[:, self.p[n]] for n in ("indice", "yema", "dedos", "falanges")
        )
        cierre = dobla(mano, dedos)
        uno = np.stack([dobla(mano, indice), *[cierre] * 3], -1)
        dos = np.stack([dobla(indice, yema), *[dobla(dedos, falanges)] * 3], -1)
        total = np.stack([uno, uno + dos, uno + (1 + PUNTA) * dos], -1)
        s, c = np.sin(total), np.cos(total)
        o, i = np.zeros_like(s), np.ones_like(s)
        giros = np.stack([c, s, o, -s, c, o, o, o, i], -1).reshape(*s.shape, 3, 3)
        nudillos = self.tablas["nudillos"][cual]
        pasos = (self.tablas["tramos"][cual][..., None, :] @ giros[..., :2, :, :])[..., 0, :]
        sitios = np.concatenate([nudillos, nudillos + np.cumsum(pasos, -2)], -2)
        k = np.minimum(np.abs(cierre) / PASO + 0.5, self.tablas["pulgar"][0].shape[2] - 1).astype(
            int
        )
        en = cual[:, None], np.arange(2), k
        giros = np.concatenate([self.tablas["pulgar"][0][en][:, :, None], giros], 2)
        sitios = np.concatenate([self.tablas["pulgar"][1][en][:, :, None], sitios], 2)
        giro[:, self.dedos] = giros @ mano[:, :, None, None]
        sitio[:, self.dedos] = sitios @ mano[:, :, None] + muneca[:, :, None, None]


class Personajes:
    def __init__(self, etapa, fabric, base, convertir):
        self.convertir = convertir
        self.etapa, self.fabric = etapa, fabric
        self.biblioteca = base.AppendChild("Personajes")
        prim = etapa.DefinePrim(self.biblioteca, "Xform")
        prim.GetReferences().AddReference(ARCHIVO.as_posix())
        UsdGeom.Imageable(prim).MakeInvisible()
        self.esqueletos = None
        self.gente = []
        self.de = np.full((0, 2), -1)  # persona y parte de cada número de instancia
        self.matrices = np.zeros((0, 0, 4, 4))
        self.cual = np.zeros(0, int)

    def cuerpo(self, m):
        """Medidas del personaje de una persona nueva. Se piden fuera del bloque de cambios, que no deja leer la escena."""
        ruta = self.biblioteca.AppendPath(m["modelo"].removeprefix(PREFIJO) + "/Esqueleto")
        esqueleto = UsdSkel.Skeleton(self.etapa.GetPrimAtPath(ruta))
        if self.esqueletos is None:
            self.esqueletos = Esqueletos(
                list(esqueleto.GetJointsAttr().Get()), [r[-1] for r in m["rutas"]]
            )
        return self.esqueletos.cuerpo(np.array(esqueleto.GetBindTransformsAttr().Get()))

    def alta(self, m, prim, cuerpo):
        """Viste con su personaje a la persona que lleva las partes de `m` por debajo de `prim`."""
        ruta = prim.path.AppendChild("Personaje")
        figura = Sdf.CreatePrimInLayer(prim.layer, ruta)
        figura.specifier = Sdf.SpecifierDef
        figura.referenceList.prependedItems = [
            Sdf.Reference("", self.biblioteca.AppendChild(m["modelo"].removeprefix(PREFIJO)))
        ]
        ver = Sdf.AttributeSpec(figura, "visibility", Sdf.ValueTypeNames.Token)
        ver.default = "invisible"
        pose = Sdf.CreatePrimInLayer(prim.layer, ruta.AppendPath("Esqueleto/Pose"))
        n, primero = len(m["rutas"]), m["primero"]
        falta = primero + n - len(self.de)
        self.de = np.concatenate([self.de, np.full((max(falta, 0), 2), -1)])
        self.de[primero : primero + n] = np.column_stack(
            [np.full(n, len(self.gente)), np.arange(n)]
        )
        self.matrices = np.concatenate([self.matrices.reshape(-1, n, 4, 4), np.zeros((1, n, 4, 4))])
        self.cual = np.append(self.cual, cuerpo)
        self.gente.append(
            {
                "ver": ver,
                "se_ve": False,
                "giros": Sdf.AttributeSpec(pose, "rotations", Sdf.ValueTypeNames.QuatfArray),
                "sitios": Sdf.AttributeSpec(pose, "translations", Sdf.ValueTypeNames.Float3Array),
                "ruta": str(pose.path),
                "vivas": None,
            }
        )

    def _de(self, ids):
        """Persona y parte de las instancias que son de alguna persona, y cuáles son."""
        suyas = np.flatnonzero(ids < len(self.de))
        suyas = suyas[self.de[ids[suyas], 0] >= 0]
        return (*self.de[ids[suyas]].T, suyas)

    def ocultar(self, ids):
        for k in np.unique(self._de(ids)[0]):
            self.gente[k]["ver"].default = "invisible"
            self.gente[k]["se_ve"] = False

    def mover(self, ids, matrices):
        """Coloca a las personas que tienen alguna parte entre las matrices nuevas."""
        persona, parte, suyas = self._de(ids)
        if not len(persona):
            return
        self.matrices[persona, parte] = matrices[suyas]
        tocadas = np.unique(persona)
        giros, sitios = self.esqueletos.posar(self.cual[tocadas], self.matrices[tocadas])
        giros, sitios = self.convertir(giros), sitios.astype(np.float32)
        for k, q, s in zip(tocadas, giros, sitios, strict=True):
            self._poner(self.gente[k], q, s)

    def _poner(self, p, q, s):
        p["pose"] = (q, s)
        if not p["se_ve"]:
            p["ver"].default = "inherited"
            p["se_ve"], p["vivas"] = True, None
        elif p["vivas"] is None:
            # Fabric recibe a la persona al dibujar el cuadro siguiente a su alta.
            prim = self.fabric.GetPrimAtPath(p["ruta"])
            vivas = [prim.GetAttribute(a) for a in ("rotations", "translations")] if prim else []
            if vivas and all(a.IsValid() for a in vivas):
                p["vivas"] = vivas
        if p["vivas"]:
            p["vivas"][0].Set(usdrt.Vt.QuatfArray(q))
            p["vivas"][1].Set(usdrt.Vt.Vec3fArray(s))
        else:
            self._guardar(p)

    def _guardar(self, p):
        q, s = p["pose"]
        p["giros"].default = Vt.QuatfArray.FromNumpy(q)
        p["sitios"].default = Vt.Vec3fArray.FromNumpy(s)

    def separacion(self):
        """Lo que se aparta como mucho una junta del cuello o de los miembros de su parte, en metros."""
        suyas = {p: j for p, j in JUNTA_DE.items() if p not in EN_EJE}
        juntas = [self.esqueletos.juntas.index(j) for j in suyas.values()]
        partes = [self.esqueletos.sigue[k] for k in juntas]
        vistas = [k for k, p in enumerate(self.gente) if p["se_ve"]]
        if self.convertir is not cuaterniones and vistas:
            giros, _ = self.esqueletos.posar(self.cual[vistas], self.matrices[vistas])
            guardados = np.stack([self.gente[k]["pose"][0] for k in vistas])
            np.testing.assert_allclose(guardados, cuaterniones(giros), atol=1e-6, equal_nan=False)
        sitios = np.stack([self.gente[k]["pose"][1] for k in vistas])[:, juntas]
        return float(np.linalg.norm(sitios - self.matrices[vistas][:, partes, 3, :3], axis=2).max())

    def guardar(self):
        """Lleva a la capa USD la última pose, para exportar la escena."""
        for p in self.gente:
            if "pose" in p:
                self._guardar(p)
