"""Luz según la hora y coches del aparcamiento. Es ambientación: el motor no registra ninguna de las dos cosas."""

from datetime import UTC, datetime

import numpy as np
from pxr import Gf, UsdGeom, UsdLux, Vt

from .jardines import plantar
from .superficies import tono

# Tarancón. El norte geográfico está a 131,5° del norte de proyecto, en sentido horario.
LATITUD, LONGITUD, NORTE = 40.01, -3.01, 131.5
HUSO_H = 1  # las jornadas exportadas son de invierno
CADA_S = 60  # la luz no se recalcula más a menudo
SOL_DIA, CIELO_DIA, CIELO_NOCHE = 3500, 1000, 12
FAROLAS_X_M, FAROLAS_Y_M = np.arange(16, 185, 24), -28.0  # entre las dos filas centrales de plazas
FAROLAS_PORTERIA_M = ((60.0, -103.0), (60.0, -117.0))  # vuelan hacia el carril de entrada
FAROLA_M = (1.42, 8.1)  # vuelo y altura de su luz
PROYECTORES_Y_M, PROYECTOR_M = (57.0, 65.4, 73.9, 82.4, 90.5), (0.45, 7.6)
TURNO_S = 8 * 3600
PRIMERO_S = -2 * 3600  # el primer turno empieza a las 22 h del día anterior
ADELANTO_S, SALIDA_S = (300, 1500), (240, 1200)  # antes de entrar y después de salir
DIURNOS_S = (8 * 3600, 17 * 3600)


def altura_y_rumbo(civil_s):
    """Altura del sol y rumbo desde el norte geográfico, en grados."""
    fecha = datetime.fromtimestamp(civil_s, UTC)
    dia = fecha.timetuple().tm_yday
    b = np.radians(360 / 365 * (dia - 81))
    ecuacion_h = (9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)) / 60
    hora = civil_s % 86400 / 3600 - HUSO_H + LONGITUD / 15 + ecuacion_h
    declinacion, angulo = np.radians(23.45 * np.sin(b)), np.radians(15 * (hora - 12))
    latitud = np.radians(LATITUD)
    seno = np.sin(latitud) * np.sin(declinacion) + np.cos(latitud) * np.cos(declinacion) * np.cos(
        angulo
    )
    rumbo = np.arctan2(
        -np.cos(declinacion) * np.sin(angulo),
        np.sin(declinacion) * np.cos(latitud)
        - np.cos(declinacion) * np.cos(angulo) * np.sin(latitud),
    )
    return np.degrees(np.arcsin(seno)), np.degrees(rumbo) % 360


def _paso(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return float(u * u * (3 - 2 * u))


def _mezcla(a, b, u):
    return Gf.Vec3f(*(x + (y - x) * u for x, y in zip(tono(a), tono(b), strict=True)))


class Exterior:
    """``recinto`` es el almacén, los muelles y el patio, de donde salen los modelos y las cotas."""

    def __init__(self, recinto, sol, cielo, mirar):
        self.recinto, self.mirar = recinto, mirar
        self.sol, self.giro_sol, self.cielo = sol, sol.AddTransformOp(), cielo
        self.calculado = -1
        self.presentes = None
        with recinto.capa("iluminacion"):
            self._focos()
        with recinto.capa("patio"):
            self._cierre()
            plantar(recinto)
        with recinto.capa("vehiculos"):
            self._coches()

    def _cierre(self):
        r, cierre = self.recinto, self.recinto.geo["cierre"]
        z = r.geo["patio_z_m"]
        machones = [(x, y, 0, 1) for x, y in cierre["machones"]]
        for modelo, sitios in (
            ("CierreFrente", cierre["frente"]),
            ("CierreLindero", cierre["lindero"]),
            ("Machon", machones),
        ):
            panos = r.instancias(
                modelo,
                [r.modelo(modelo)],
                [0] * len(sitios),
                [(x, y, z) for x, y, *_ in sitios],
                [giro for _, _, giro, _ in sitios],
            )
            panos.CreateScalesAttr(Vt.Vec3fArray([Gf.Vec3f(p[3], 1, 1) for p in sitios]))

    def _focos(self):
        r = self.recinto
        z = r.geo["patio_z_m"]
        farolas = [(x, FAROLAS_Y_M, z) for x in FAROLAS_X_M]
        # Dos brazos por poste, uno a cada fila.
        dobles, giros = farolas * 2, [90] * len(farolas) + [-90] * len(farolas)
        porteria = [(x, y, z) for x, y in FAROLAS_PORTERIA_M]
        dobles, giros = dobles + porteria, giros + [180] * len(porteria)
        r.instancias("Farolas", [r.modelo("Farola")], [0] * len(dobles), dobles, giros)
        proyectores = [(0, y, PROYECTOR_M[1]) for y in PROYECTORES_Y_M]
        r.instancias(
            "Proyectores", [r.modelo("Proyector")], [0] * len(proyectores), proyectores, [180] * 5
        )
        luces = r.raiz.AppendChild("LucesExteriores")
        self.focos = UsdGeom.Imageable(UsdGeom.Xform.Define(r.etapa, luces))
        lugares = [
            (x, y + s * FAROLA_M[0], z + FAROLA_M[1] - 0.05) for x, y, _ in farolas for s in (1, -1)
        ]
        lugares += [(x - FAROLA_M[0], y, z + FAROLA_M[1] - 0.05) for x, y, _ in porteria]
        lugares += [(-PROYECTOR_M[0], y, zp - 0.05) for _, y, zp in proyectores]
        for k, lugar in enumerate(lugares):
            luz = UsdLux.DiskLight.Define(r.etapa, luces.AppendChild(f"Foco{k + 1}"))
            luz.CreateRadiusAttr(0.2)
            proyector = k >= len(dobles)
            luz.CreateIntensityAttr(350000 if proyector else 5000000)
            luz.CreateColorAttr(tono(0xFFE9C8))
            luz.AddTranslateOp().Set(Gf.Vec3d(*map(float, lugar)))
            if proyector:
                # El proyector mira al patio con la vertical a 35°.
                luz.AddRotateYOp().Set(35)

    def _coches(self):
        """Un sitio por plaza. Los de cada turno ocupan un bloque y el siguiente llega antes de que se vayan."""
        r, geo = self.recinto, self.recinto.geo
        cuantos = geo["coches"]
        libres = np.random.default_rng(45).permutation(
            np.arange(cuantos["accesibles"], len(geo["aparcamiento"]))
        )
        n = cuantos["turno"]
        self.bloques = libres[:n], libres[n : 2 * n]
        self.diurnos = libres[2 * n : 2 * n + cuantos["diurnos"]]
        # Algunos archivos reúnen varios coches en una sola malla. La envolvente
        # local (X longitudinal, Z vertical) debe caber centrada en una plaza.
        cache = UsdGeom.BBoxCache(0, [UsdGeom.Tokens.default_])
        modelos = []
        ancho = min(p[2] for p in geo["aparcamiento"])
        for ruta in r.variantes("Turismo"):
            caja = cache.ComputeLocalBound(r.etapa.GetPrimAtPath(ruta)).ComputeAlignedRange()
            if not caja.IsEmpty() and all(
                abs(p[0]) <= 2.5 and abs(p[1]) <= ancho / 2 for p in (caja.GetMin(), caja.GetMax())
            ):
                modelos.append(ruta)
        if not modelos:
            self.coches = None
            return
        self.n_turismos = len(modelos)
        plazas = geo["aparcamiento"]
        self.coches = r.instancias(
            "Aparcamiento",
            [None, *modelos],
            [0] * len(plazas),
            [(x, y, geo["patio_z_m"]) for x, y, *_ in plazas],
            [p[3] for p in plazas],
        )

    def aparcados(self, civil_s):
        """Modelo de coche de cada plaza en ese instante, con 0 en las vacías."""
        plazas = np.zeros(len(self.recinto.geo["aparcamiento"]), np.int32)

        def poner(suyas, semilla, entra, sale):
            azar = np.random.default_rng(semilla)
            llega = entra - azar.uniform(*ADELANTO_S, len(suyas))
            va = sale + azar.uniform(*SALIDA_S, len(suyas))
            modelo = azar.integers(1, self.n_turismos + 1, len(suyas))
            estan = (llega <= civil_s) & (civil_s < va)
            plazas[suyas[estan]] = modelo[estan]

        k = int((civil_s - PRIMERO_S) // TURNO_S)
        for turno in (k - 1, k, k + 1):
            entra = PRIMERO_S + turno * TURNO_S
            poner(self.bloques[turno % 2], turno, entra, entra + TURNO_S)
        dia = int(civil_s // 86400)
        poner(self.diurnos, dia, *(dia * 86400 + s for s in DIURNOS_S))
        return plazas

    def actualizar(self, civil_s, maniobra):
        """Sin fecha, como en un turno suelto, deja la luz de día fija."""
        cuando = (civil_s and civil_s // CADA_S, maniobra)
        if cuando == self.calculado:
            return
        self.calculado = cuando
        altura, rumbo = altura_y_rumbo(civil_s) if civil_s else (42.0, None)
        dia, claridad = _paso(altura, -1, 12), _paso(altura, -8, 10)
        with self.recinto.capa("iluminacion"):
            self.sol.CreateIntensityAttr().Set(SOL_DIA * dia)
            self.sol.CreateColorAttr().Set(_mezcla(0xFFB070, 0xFFFAF0, _paso(altura, 0, 25)))
            # Luz de apoyo para distinguir el dolly en la vista de maniobras nocturnas.
            if maniobra:
                claridad = 1.0
            self.cielo.CreateIntensityAttr().Set(CIELO_NOCHE + (CIELO_DIA - CIELO_NOCHE) * claridad)
            self.cielo.CreateColorAttr().Set(_mezcla(0x9AB4E8, 0xF6FAFF, claridad))
            if rumbo is None:
                desde = Gf.Vec3d(-80, 165, 65)
            else:
                a, h = np.radians(rumbo + NORTE), np.radians(max(altura, 2))
                desde = Gf.Vec3d(
                    *(200 * v for v in (np.sin(a) * np.cos(h), np.sin(h), -np.cos(a) * np.cos(h)))
                )
            self.giro_sol.Set(self.mirar(desde, Gf.Vec3d(0)))
            self.focos.CreateVisibilityAttr().Set("inherited" if altura < 4 else "invisible")
        if self.coches and civil_s:
            plazas = self.aparcados(civil_s)
            if not np.array_equal(plazas, self.presentes):
                self.presentes = plazas
                with self.recinto.capa("vehiculos"):
                    self.coches.GetProtoIndicesAttr().Set(Vt.IntArray.FromNumpy(plazas))
