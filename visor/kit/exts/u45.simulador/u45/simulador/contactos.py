"""Contactos entre volúmenes simplificados en un tramo de la jornada, con las consultas de PhysX.

Los cuerpos son cinemáticos y siguen las trayectorias ya calculadas, así que un contacto avisa y no cambia nada. Cada
revisión construye su propia escena desde el primer instante del tramo. No acredita seguridad ni holguras reales.
"""

import time
from collections import defaultdict

import carb
import numpy as np
import omni.kit.app
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics, UsdUtils

TRAMO_S = 120
PASO_S = 0.1
HOLGURA_M = 0.01  # lo que se encoge cada volumen para no contar un apoyo como contacto
BARRIDO_M = 0.02  # con menos avance basta el solape
GIRANDO_M = 0.05  # lo que se deja mover la esquina de una caja que gira entre dos comprobaciones
LEJOS_M = -500.0  # donde esperan los cuerpos que aún no han entrado
CADA_CUADRO_S = 0.03  # tiempo que se toma la revisión antes de dejar dibujar


def _caja(etapa, ruta, caja):
    x0, x1, y0, y1, z0, z1 = caja
    cubo = UsdGeom.Cube.Define(etapa, ruta)
    cubo.CreateSizeAttr(1)
    cubo.AddTranslateOp().Set(Gf.Vec3d((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    cubo.AddScaleOp().Set(
        Gf.Vec3f(*(b - a - 2 * HOLGURA_M for a, b in ((x0, x1), (y0, y1), (z0, z1))))
    )
    UsdPhysics.CollisionAPI.Apply(cubo.GetPrim())


class Revision:
    def __init__(self, volumenes, desde):
        gestor = omni.kit.app.get_app().get_extension_manager()
        gestor.set_extension_enabled_immediate("omni.physx", True)
        from omni.physx import get_physx_scene_query_interface, get_physx_simulation_interface

        self.fisica, self.consulta = (
            get_physx_simulation_interface(),
            get_physx_scene_query_interface(),
        )
        self.pasos, self.desde = volumenes["pasos"], desde
        self.moviles = volumenes["moviles"]
        self.poses = np.stack([m["poses"].reshape(-1, 4) for m in self.moviles], axis=1)
        self.lleva = defaultdict(list)
        for equipo, bastidor, desde_s, hasta_s in volumenes["lleva"]:
            self.lleva[equipo, bastidor].append((desde_s, hasta_s))
        self.contactos = {}
        self.dura_s = 0.0
        self._escena(volumenes["fijos"])

    def _escena(self, fijos):
        self.etapa = etapa = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageUpAxis(etapa, UsdGeom.Tokens.z)
        UsdGeom.SetStageMetersPerUnit(etapa, 1)
        UsdPhysics.Scene.Define(etapa, "/Fisica").CreateGravityMagnitudeAttr(0)
        self.quien = {}  # ruta de cada volumen: nombre, equipo y número de cuerpo
        with Sdf.ChangeBlock():
            capa = etapa.GetRootLayer()
            for k in range(len(self.moviles)):
                Sdf.CreatePrimInLayer(capa, f"/M{k}").specifier = Sdf.SpecifierDef
        for k, f in enumerate(fijos):
            _caja(etapa, f"/F{k}", f["caja"])
            self.quien[f"/F{k}"] = f["nombre"], f["nombre"], None
        self.sitios = []
        for k, m in enumerate(self.moviles):
            cuerpo = UsdGeom.Xform.Define(etapa, f"/M{k}")
            self.sitios.append(
                (
                    cuerpo.AddTranslateOp(),
                    cuerpo.AddRotateZOp(precision=UsdGeom.XformOp.PrecisionDouble),
                )
            )
            UsdPhysics.RigidBodyAPI.Apply(cuerpo.GetPrim()).CreateKinematicEnabledAttr(True)
            for i, caja in enumerate(m["cajas"]):
                _caja(etapa, f"/M{k}/C{i}", caja)
                self.quien[f"/M{k}/C{i}"] = m["nombre"], m["equipo"], k
        self._colocar(0)
        cache = UsdUtils.StageCache.Get()
        self.id = cache.Insert(etapa)
        self.fisica.attach_stage(self.id.ToLongInt())

    def cerrar(self):
        self.fisica.detach_stage()
        UsdUtils.StageCache.Get().Erase(self.id)

    def _colocar(self, paso):
        ahora = self.poses[paso]
        antes = self.poses[paso - 1] if paso else np.full_like(ahora, np.nan)
        cambian = np.flatnonzero(
            ~np.all((ahora == antes) | (np.isnan(ahora) & np.isnan(antes)), axis=1)
        )
        with Sdf.ChangeBlock():
            for k in range(len(ahora)) if not paso else cambian:
                x, y, z, giro = (
                    ahora[k].tolist() if not np.isnan(ahora[k, 0]) else (10.0 * k, LEJOS_M, 0, 0)
                )
                self.sitios[k][0].Set(Gf.Vec3d(x, y, z))
                self.sitios[k][1].Set(giro)
        return cambian

    def _lo_lleva(self, equipo, bastidor, t):
        return any(a <= t <= b for a, b in self.lleva.get((equipo, bastidor), ()))

    def _anotar(self, k, ruta, t):
        otro, equipo, i = self.quien[ruta]
        yo = self.moviles[k]
        if (
            equipo == yo["equipo"]
            or self._lo_lleva(equipo, yo["nombre"], t)
            or self._lo_lleva(yo["equipo"], otro, t)
        ):
            return
        # Dos cuerpos que se mueven se encuentran uno al otro: se queda una sola pareja.
        pareja = (yo["equipo"], equipo) if i is None or k < i else (equipo, yo["equipo"])
        punto = self.poses[round((t - self.desde) / PASO_S), k, :3].tolist()
        self.contactos.setdefault(pareja, [t, t, punto])[1] = t

    def _consultar(self, paso, k, t):
        cajas = self.moviles[k]["cajas"]
        pose = self.poses[paso, k]
        cambio = pose - self.poses[paso - 1, k] if paso else np.zeros(4)
        if np.isnan(cambio[0]):
            cambio = np.zeros(4)  # acaba de entrar
        cambio[3] = (cambio[3] + 180) % 360 - 180
        largo = float(np.linalg.norm(cambio[:3]))
        alcance = max(np.hypot(max(-c[0], c[1]), max(-c[2], c[3])) for c in cajas)
        arco = float(np.radians(abs(cambio[3])) * alcance)

        def visto(choque):
            self._anotar(k, choque.collision, t)
            return True

        # Un barrido no gira. Quien gira se comprueba en poses intermedias.
        partes = int(np.ceil((largo + arco) / GIRANDO_M)) if arco > BARRIDO_M else 1
        for i in range(partes):
            x, y, z, giro = (pose - cambio * i / partes).tolist()
            a = np.radians(giro)
            c, s = float(np.cos(a)), float(np.sin(a))
            rot = carb.Float4(0, 0, float(np.sin(a / 2)), float(np.cos(a / 2)))
            for x0, x1, y0, y1, z0, z1 in cajas:
                medio = carb.Float3(
                    *((b - a) / 2 - HOLGURA_M for a, b in ((x0, x1), (y0, y1), (z0, z1)))
                )
                u, v = (x0 + x1) / 2, (y0 + y1) / 2
                centro = np.array([x + c * u - s * v, y + s * u + c * v, z + (z0 + z1) / 2])
                self.consulta.overlap_box(medio, carb.Float3(*centro.tolist()), rot, visto, False)
                if partes == 1 and largo > BARRIDO_M:
                    origen, rumbo = (centro - cambio[:3]).tolist(), (cambio[:3] / largo).tolist()
                    self.consulta.sweep_box_all(
                        medio, carb.Float3(*origen), rot, carb.Float3(*rumbo), largo, visto
                    )

    async def revisar(self, al_avanzar=lambda parte: None):
        """Devuelve las parejas que se tocan con su primer y su último instante."""
        inicio = time.perf_counter()
        for paso in range(self.pasos):
            t = self.desde + paso * PASO_S
            a = time.perf_counter()
            cambian = self._colocar(paso)
            self.fisica.simulate(PASO_S, paso * PASO_S)
            self.fisica.fetch_results()
            for k in cambian:
                if not np.isnan(self.poses[paso, k, 0]):
                    self._consultar(paso, k, t)
            self.dura_s += time.perf_counter() - a
            if time.perf_counter() - inicio > CADA_CUADRO_S:
                al_avanzar(paso / self.pasos)
                await omni.kit.app.get_app().next_update_async()
                inicio = time.perf_counter()
        return [
            {"t": a, "hasta": b, "que": pareja, "donde": punto}
            for pareja, (a, b, punto) in sorted(self.contactos.items(), key=lambda x: x[1])
        ]
