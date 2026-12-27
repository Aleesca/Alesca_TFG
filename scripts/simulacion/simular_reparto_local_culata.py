"""Simulación determinista del reparto local de culata en CUL-01 (I-45 y U-45).

Extiende el contraste entre esperas ``ESP-*`` de ``contrastar_flujo_culata``
incorporando los recorridos reales sobre el grafo de pasillos entre módulos
``8×8 m`` y esperas ``ESP-*``, soportes locales finitos, 26 operarios directos
en grupo común según ``fases-atencion.json``, medios locales finitos y retorno
cerrado de cunas vacías para parques de 44 (8+18+18) y 45 (8+19+18) centros
sobre el reloj nominal de 66,9081 s/entrada (sin descuento 0,85 en máquina).

Alcance del ensayo aislado: serie de 9.000 llegadas a ``CUL-BRUTO`` hasta
la salida de ``CUL-CIERRES`` con descarga libre. La referencia no incluye
averías ni la sensibilidad ``+10 s`` en ``CUL-A``.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from functools import cache, partial
from heapq import heappop, heappush
from itertools import count, pairwise, permutations
from math import ceil, inf, isfinite
from pathlib import Path
from typing import NamedTuple

import almacen_datos as ad
import contrastar_flujo_culata as cfc
from _encaje_iu_grafo import (
    _aisle_centerline,
    _build_aisle_crossings,
    _build_graph_and_check_leaves,
    _dijkstra_from_ports,
    _port_on_adjacent_aisle,
    _r2,
)
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from simulacion_determinista import simulacion_determinista as det

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/distribucion-planta/resultados/reparto-local-culata.json"
ENCAJE_PATH = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
FASES_PATH = "data/fabricacion/resultados/fases-atencion.json"
PERSONAL_ESTOCASTICO_PATH = (
    "data/fabricacion/resultados/contraste-personal-estocastico.json"
)
RUTA_CULATA_PATH = "data/fabricacion/tiempos-ruta-estudio.json"
RECUENTO_PATH = "data/fabricacion/resultados/recuento-puestos.json"

PIEZAS_SERIE = 9_000
VENTANA_DEFECTO = (1_000, 8_000)
SERIE_LARGA = {"piezas": 36_000, "ventana": (2_000, 34_000)}
PIEZAS_CUNA = cfc.PIEZAS_CUNA
VELOCIDAD_REF_M_S = 1.5
T_PIEZA_LOCAL_S = 15.0
CAP_SOPORTE_LOCAL = 2
OPERARIOS_COMUNES_CUL01 = 26
MEDIOS_LOCALES_BASE = (1, 1, 1, 1)
PLAZAS_EXTREMO = 3
PLAZAS_VACIAS_EXTREMO = 1
CAP_EXTREMO = PLAZAS_EXTREMO + PLAZAS_VACIAS_EXTREMO
CUNAS_POR_ENLACE = 8

MANIOBRAS_ESP_S = {
    "recogida_llena": 15.0,
    "entrega_llena": 15.0,
    "recogida_vacia": 10.0,
    "deposito_vacia": 10.0,
}

SUBCONJUNTO_44 = {
    "I-45": ("CUL-A-D2_0_0",),
    "U-45": ("CUL-A-S_4_0",),
}

GRUPOS_CUL01 = ("CUL-BRUTO", "CUL-A", "CUL-CIERRES")
ENLACES = ("L1_BRUTO_A", "L2_A_CIERRES")
BASE = "BASE-MAN-CUL"
ESPERAS_POR_GRUPO = {
    "CUL-01-BRUTO": ("ESP-CUL-B-OUT",),
    "CUL-01-A": ("ESP-CUL-A-IN", "ESP-CUL-A-OUT"),
    "CUL-01-CIERRES": ("ESP-CUL-C-IN",),
}
GRUPOS_CANONICOS = tuple(ESPERAS_POR_GRUPO)
STAGING_IDS = (BASE, *(e for esperas in ESPERAS_POR_GRUPO.values() for e in esperas))
# Tramo local entre cada espera y las máquinas de su grupo.
TRAMOS_LOCALES = {
    "CUL-BRUTO_a_ESP-CUL-B-OUT": ("CUL-01-BRUTO", "ESP-CUL-B-OUT"),
    "ESP-CUL-A-IN_a_CUL-A": ("CUL-01-A", "ESP-CUL-A-IN"),
    "CUL-A_a_ESP-CUL-A-OUT": ("CUL-01-A", "ESP-CUL-A-OUT"),
    "ESP-CUL-C-IN_a_CUL-CIERRES": ("CUL-01-CIERRES", "ESP-CUL-C-IN"),
}


def _r3(val: float) -> float:
    """Redondea un flotante a 3 decimales para métricas temporales."""
    return round(float(val), 3)


def _stats_lista(valores: list[float]) -> dict:
    """Resume una lista numérica con recuento, media y máximo."""
    if not valores:
        return {"n": 0, "media": 0.0, "max": 0.0}
    return {
        "n": len(valores),
        "media": round(sum(valores) / len(valores), 3),
        "max": round(max(valores), 3),
    }


def _media(valores: list[float]) -> float:
    """Devuelve la media con dos decimales, o cero sin observaciones."""
    return _r2(sum(valores) / len(valores)) if valores else 0.0


def _puertos(bloque: dict, lineas: list[tuple]) -> list[tuple]:
    """Calcula pasillo, punto de acceso y ancho en cada pasillo adyacente a un bloque."""
    puertos = [
        (aid, punto, min(pasillo["ancho_m"], pasillo["alto_m"]))
        for aid, eje, pasillo in lineas
        if (punto := _port_on_adjacent_aisle(bloque, (aid, eje, pasillo)))
    ]
    if not puertos:
        raise ValueError(f"Sin pasillo vehicular adyacente: {bloque['id']}")
    return puertos


def _modulos_grupo(
    elementos: list[dict], cid: str, lineas: list[tuple], drop: set[str]
) -> list[tuple]:
    """Divide un grupo canónico en módulos 8×8 m, ordenados por pasillo y posición."""
    modulos = []
    for e in elementos:
        if e["canonical_id"] != cid:
            continue
        nx, ny = round(e["ancho_m"] / 8.0), round(e["alto_m"] / 8.0)
        if nx * ny != e["unidades_subbloque"]:
            raise ValueError(f"Sub-bloque incompatible con módulos 8×8 m: {e['id']}")
        for ix in range(nx):
            for iy in range(ny):
                sid = f"{e['id']}_{ix}_{iy}"
                if sid in drop:
                    continue
                x, y = round(e["x_m"] + ix * 8.0, 3), round(e["y_m"] + iy * 8.0, 3)
                puertos = _puertos(
                    {"id": sid, "x_m": x, "y_m": y, "ancho_m": 8.0, "alto_m": 8.0},
                    lineas,
                )
                primario = min(puertos, key=lambda p: not p[0].startswith("BR-"))[0]
                modulos.append((primario, x, y, sid, puertos))
    return sorted(modulos, key=lambda m: m[:4])


def _calcular_distancias(
    puerto: dict[str, tuple], graph: dict, layout_id: str
) -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], float]]:
    """Calcula distancias borde a borde y por el eje entre todos los puntos de servicio."""
    dist_borde: dict[tuple[str, str], float] = {}
    dist_eje: dict[tuple[str, str], float] = {}
    for src, (_, pt_s, w_s) in puerto.items():
        desde = _dijkstra_from_ports(graph, [pt_s])
        for dst, (_, pt_d, w_d) in puerto.items():
            eje = desde[pt_d]
            dist_eje[src, dst] = _r2(eje)
            dist_borde[src, dst] = (
                0.0 if src == dst else _r2(eje + w_s / 2.0 + w_d / 2.0)
            )
    for (u, v), val in dist_borde.items():
        if abs(val - dist_borde[v, u]) > 1e-9:
            raise AssertionError(f"Distancia asimétrica en {layout_id}: {u} <-> {v}")
    return dist_borde, dist_eje


def _validar_distancias_traspaso(
    dist_traspaso: dict, dist_borde: dict, dist_eje: dict
) -> None:
    """Contrasta las distancias calculadas con las publicadas en encaje-espacial-iu."""
    for enlace in ENLACES:
        publicado = dist_traspaso[enlace]
        orig, dst = publicado["origen"], publicado["destino"]
        for dist, clave in ((dist_borde, "borde_a_borde_m"), (dist_eje, "eje_m")):
            for tramo, par in {
                "acceso": (BASE, orig),
                "ida": (orig, dst),
                "retorno_base": (dst, BASE),
                "retorno_vacia": (dst, orig),
            }.items():
                assert dist[par] == publicado[clave][tramo], (enlace, clave, tramo)


def extraer_geometria_local(
    layout_id: str,
    parque_49: bool = False,
    encaje: dict | None = None,
    drop_override: tuple[str, ...] | None = None,
) -> dict:
    """Extrae módulos 8×8 m, puerto frontal único por módulo y distancias eje/borde."""
    if layout_id not in SUBCONJUNTO_44:
        raise ValueError(f"Implantación no admitida: {layout_id}")
    if encaje is None:
        encaje = ad.load(ROOT / ENCAJE_PATH)
    sol = encaje["solucion_cul01_dedicado_45"]
    elementos = sol["layouts"][layout_id]["elementos"]
    if drop_override is None:
        drop_override = SUBCONJUNTO_44[layout_id] if parque_49 else ()
    drop = set(drop_override)

    lineas = [
        (a["id"], _aisle_centerline(a), a)
        for a in elementos
        if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19
    ]
    puertos_esp = {
        e["id"]: _puertos(e, lineas) for e in elementos if e["id"] in STAGING_IDS
    }
    modulos = {
        cid: _modulos_grupo(elementos, cid, lineas, drop) for cid in GRUPOS_CANONICOS
    }
    puntos = {aid: set() for aid, _, _ in lineas}
    cruces = _build_aisle_crossings(lineas, puntos)
    for puertos in (
        *puertos_esp.values(),
        *(m[4] for grupo in modulos.values() for m in grupo),
    ):
        for aid, punto, _ in puertos:
            puntos[aid].add(punto)
    graph, _ = _build_graph_and_check_leaves(lineas, puntos, cruces, layout_id)

    # Cada módulo opera siempre por el puerto más próximo a su(s) espera(s).
    puerto = {eid: puertos_esp[eid][0] for eid in STAGING_IDS}
    desde_espera = {
        eid: _dijkstra_from_ports(graph, [puerto[eid][1]]) for eid in STAGING_IDS
    }
    slots_meta: dict[str, list[dict]] = {}
    for cid, grupo in modulos.items():
        slots_meta[cid] = []
        for primario, x, y, sid, puertos in grupo:
            aid, punto, ancho = min(
                puertos,
                key=lambda p, esperas=ESPERAS_POR_GRUPO[cid]: (
                    round(
                        sum(
                            desde_espera[eid][p[1]] + p[2] / 2.0 + puerto[eid][2] / 2.0
                            for eid in esperas
                        ),
                        6,
                    ),
                    not p[0].startswith("BR-"),
                    p[0],
                ),
            )
            puerto[sid] = (aid, punto, ancho)
            slots_meta[cid].append(
                {
                    "slot_id": sid,
                    "x_m": x,
                    "y_m": y,
                    "pasillo_primario": primario,
                    "puerto_frente_pasillo": aid,
                    "puerto_frente_xy": list(punto),
                    "pasillos_adyacentes": [p[0] for p in puertos],
                }
            )
    slots = {cid: [m["slot_id"] for m in metas] for cid, metas in slots_meta.items()}
    dist_borde, dist_eje = _calcular_distancias(puerto, graph, layout_id)
    dist_traspaso = sol["analisis"][layout_id]["distancias_traspaso"]
    _validar_distancias_traspaso(dist_traspaso, dist_borde, dist_eje)

    resumen = {}
    for etiqueta, (cid, esp) in TRAMOS_LOCALES.items():
        resumen[etiqueta] = {"n_maquinas": len(slots[cid])}
        for nombre, dist in (("eje", dist_eje), ("borde", dist_borde)):
            tramos = [dist[sid, esp] for sid in slots[cid]]
            resumen[etiqueta] |= {
                f"{nombre}_min_m": _r2(min(tramos)),
                f"{nombre}_media_m": _media(tramos),
                f"{nombre}_max_m": _r2(max(tramos)),
            }
    return {
        "layout_id": layout_id,
        "parque_49": parque_49,
        "parque_total": sum(len(v) for v in slots.values()),
        "centros": tuple(len(v) for v in slots.values()),
        "slots_retirados_49": sorted(drop),
        "slots_comunes_cul_a": list(slots["CUL-01-A"]),
        "slots": slots,
        "slots_meta": slots_meta,
        "dist_borde": dist_borde,
        "dist_eje": dist_eje,
        "distancias_traspaso": dist_traspaso,
        "resumen_distancias_locales_m": resumen,
    }


def tour_optimo(
    dist_borde: dict[tuple[str, str], float],
    dist_eje: dict[tuple[str, str], float],
    inicio: str,
    fin: str,
    paradas: tuple[str, ...],
) -> tuple[float, float, tuple[str, ...]]:
    """Devuelve la ruta de menor distancia borde-a-borde sobre hasta 4 paradas."""

    def longitud(dist: dict, orden: tuple[str, ...]) -> float:
        """Suma los tramos del recorrido completo en el orden indicado."""
        total = 0.0
        for tramo in pairwise((inicio, *orden, fin)):
            total += dist[tramo]
        return total

    mejor, mejor_orden = inf, paradas
    for orden in permutations(paradas):
        total = longitud(dist_borde, orden)
        if total < mejor - 1e-9:
            mejor, mejor_orden = total, orden
    return _r2(mejor), _r2(longitud(dist_eje, mejor_orden)), mejor_orden


def _tiempos_enlace_desde_distancias(
    distancias_traspaso: dict, velocidad_m_s: float = VELOCIDAD_REF_M_S
) -> tuple[tuple[tuple[float, float], ...], tuple[tuple[float, ...], ...]]:
    """Calcula los tiempos de misiones llenas y vacías entre ESP-* a velocidad dada."""
    tiempos_full = []
    tiempos_vacia = []
    for key in ENLACES:
        b = distancias_traspaso[key]["borde_a_borde_m"]
        t_toma = round(
            b["acceso"] / velocidad_m_s + MANIOBRAS_ESP_S["recogida_llena"], 2
        )
        t_ent = round(
            t_toma + b["ida"] / velocidad_m_s + MANIOBRAS_ESP_S["entrega_llena"], 2
        )
        tiempos_full.append((t_toma, t_ent))
        tiempos_vacia.append(
            (
                MANIOBRAS_ESP_S["recogida_vacia"],
                b["retorno_vacia"] / velocidad_m_s,
                MANIOBRAS_ESP_S["deposito_vacia"],
                b["acceso"] / velocidad_m_s,
                b["retorno_base"] / velocidad_m_s,
            )
        )
    return tuple(tiempos_full), tuple(tiempos_vacia)


def recuperar_referencia_entre_esperas(encaje: dict | None = None) -> dict:
    """Reproduce y verifica los 4 casos de referencia entre esperas con cunas cerradas."""
    if encaje is None:
        encaje = ad.load(ROOT / ENCAJE_PATH)
    analisis = encaje["solucion_cul01_dedicado_45"]["analisis"]
    ref = det.construir_referencia()
    objetivo = VENTANA_DEFECTO[1] - VENTANA_DEFECTO[0]
    casos = {}
    for layout_id in ("I-45", "U-45"):
        for centros in ((8, 19, 18), (8, 18, 18)):
            r = cfc.simular_cunas_cerradas(
                ref,
                centros,
                PIEZAS_SERIE,
                PLAZAS_EXTREMO,
                CUNAS_POR_ENLACE,
                *_tiempos_enlace_desde_distancias(
                    analisis[layout_id]["distancias_traspaso"]
                ),
                plazas_vacias_extremo=PLAZAS_VACIAS_EXTREMO,
                compartido=False,
                ventana=VENTANA_DEFECTO,
                comprobar=True,
            )
            publicado = next(
                row
                for row in analisis[layout_id]["verificacion_cunas_cerradas_des"]
                if row["velocidad_m_s"] == VELOCIDAD_REF_M_S
                and row["parque"] == sum(centros)
                and row["cunas_por_enlace"] == CUNAS_POR_ENLACE
                and not row["compartido"]
            )

            caso = {
                "layout_id": layout_id,
                "parque": sum(centros),
                "centros": list(centros),
                "entradas": r["entradas"],
                "salidas": r["salidas"],
                "deficit": max(0, r["entradas"] - r["salidas"]),
                "variacion_wip": r["variacion_wip"],
                "terminadas": r["terminadas"],
                "vaciado_s": _r3(r["vaciado_s"]),
                "bloqueo_s_por_entrada": [_r3(x / objetivo) for x in r["bloqueo_s"]],
                "hambre_s_por_entrada": [_r3(x / objetivo) for x in r["hambre_s"]],
            }
            for clave in (
                "viajes_llenas",
                "viajes_vacia_acoplado",
                "viajes_vacia_independiente",
                "viajes_vacia_independiente_ventana",
                "viajes_reserva_base",
                "pico_orig_plazas",
                "pico_orig_total",
                "pico_dest_plazas",
                "pico_dest_total",
                "pico_dest_vacias",
                "pico_base_vacias",
            ):
                caso[clave] = list(r[clave])
            # El bloqueo por entrada se publica allí con menos decimales.
            distintos = {
                k
                for k in caso.keys() & publicado.keys() - {"bloqueo_s_por_entrada"}
                if caso[k] != publicado[k]
            }
            assert not distintos, (layout_id, centros, distintos)
            casos[f"{layout_id}_{sum(centros)}"] = caso
    return casos


LIBRE, PREPARACION, PROCESO, ESPERA_PERSONAL, BLOQUEADA, PARADA = range(6)

RETORNOS = (
    "acoplados",
    "independientes",
    "reserva_base_inter",
    "acopio_desde_base",
    "desvio_reparto_a_base",
    "retenciones_0_piezas_dest_reservas",
    "retenciones_0_piezas_dest_efectivas",
)
DEMORAS = {
    "soporte_salida": (
        "espera_formacion_lote_s",
        "espera_despacho_s",
        "espera_viaje_recogida_s",
        "estancia_total_soporte_s",
    ),
    "esp_out": ("espera_hasta_despacho_s", "espera_hasta_recogida_s"),
    "esp_in": ("espera_hasta_despacho_reparto_s",),
    "soporte_entrada": ("espera_tras_entrega_cnc_s",),
}
DESPACHOS_DIFERIDOS = (
    "acopio_vehiculo_ocupado",
    "acopio_esp_out_lleno",
    "acopio_sin_cuna_vacia",
    "inter_vehiculo_ocupado",
    "inter_esp_in_lleno",
    "reparto_vehiculo_ocupado",
    "reparto_sin_hueco_soporte",
)


@dataclass(frozen=True)
class ParadaCULA:
    """Interrupción de una fase automática en un centro de CUL-A."""

    slot_id: str
    inicio_s: float
    duracion_s: float


@dataclass(eq=False, slots=True)
class _CNC:
    """Representa una máquina individual de CUL-01 con sus soportes locales."""

    idx: int
    slot_id: str
    grupo: int
    estado: int = LIBRE
    entrada_ts: deque = field(default_factory=deque)  # Llegada de cada pieza.
    entrada_res: int = 0
    salida: int = 0  # Piezas en el soporte, incluidas las ya asignadas a un acopio.
    salida_ts: deque = field(default_factory=deque)  # Solo las no asignadas.
    fases: deque = field(default_factory=deque)
    fase: tuple[float, bool, int] | None = None  # Duración, manual y estado.
    fin_fase_s: float | None = None
    fin_est_s: float = 0.0
    libre_desde: float = 0.0


class _Ocupacion(NamedTuple):
    """Cunas en cada espera y piezas en los soportes de un enlace en un instante."""

    orig_llenas_fisicas: int
    orig_llenas: int  # Con las reservadas.
    orig_vacias: int
    orig_total: int
    dest_llenas_fisicas: int
    dest_llenas: int
    dest_vacias: int
    dest_total: int
    base_vacias: int
    soporte_salida: int
    soporte_entrada: int

    def maximo(self, otra: _Ocupacion) -> _Ocupacion:
        """Devuelve el máximo de cada magnitud."""
        return _Ocupacion(*map(max, self, otra, strict=True))

    def cabe(self) -> bool:
        """Indica si se respetan las plazas físicas de las dos esperas."""
        return (
            max(self.orig_llenas, self.dest_llenas) <= PLAZAS_EXTREMO
            and self.dest_vacias <= PLAZAS_VACIAS_EXTREMO
            and max(self.orig_total, self.dest_total) <= CAP_EXTREMO
        )


SIN_OCUPACION = _Ocupacion(*[0] * len(_Ocupacion._fields))


@dataclass(eq=False, slots=True)
class _Enlace:
    """Inventario cerrado de cunas, medios y métricas entre dos grupos de CNC."""

    g: int  # Grupo de origen; el de destino es el siguiente.
    esp_out: str
    esp_in: str
    libres: dict[str, int]
    t_llena: tuple[float, ...]
    t_vacia: tuple[float, ...]
    # Las cunas llenas se guardan como (piezas, instante de llegada).
    orig_cunas: deque = field(default_factory=deque)
    orig_vacias: int = CAP_EXTREMO
    res_orig: int = 0
    viaje_llena: int = 0  # Piezas de la cuna llena en viaje entre esperas.
    dest_cunas: deque = field(default_factory=deque)
    dest_en_toma: int = 0  # Asignadas a un reparto, aún sin retirar.
    dest_cero: int = 0  # Vacías retenidas en una plaza de llena.
    dest_vacias: int = 0
    res_dest: int = 0
    res_dest_cero: int = 0
    res_dest_vacia: int = 0
    base_vacias: int = CUNAS_POR_ENLACE - CAP_EXTREMO
    cunas_en_ruta: int = 0  # En reparto o en retorno vacío.
    piezas_en_ruta: int = 0  # En acopio o en reparto.
    soporte_salida: int = 0
    por_recoger: int = 0  # Las de ``soporte_salida`` aún sin asignar a un acopio.
    soporte_entrada: int = 0
    serie: Counter = field(default_factory=Counter)
    ventana: Counter = field(default_factory=Counter)
    muestras: defaultdict = field(default_factory=lambda: defaultdict(list))
    ocupado_s: Counter = field(default_factory=Counter)
    motivo_diferido: dict = field(default_factory=dict)
    ocupacion: _Ocupacion = SIN_OCUPACION
    area_s: list = field(default_factory=lambda: [0.0] * len(SIN_OCUPACION))
    picos: _Ocupacion = SIN_OCUPACION
    picos_ventana: _Ocupacion = SIN_OCUPACION
    min_base_vacias: int = CUNAS_POR_ENLACE
    pico_cnc_salida: int = 0
    pico_cnc_entrada: int = 0

    def llenas_dest(self) -> int:
        """Cuenta las plazas de llena ocupadas o reservadas en ESP-IN."""
        return (
            len(self.dest_cunas)
            + self.dest_en_toma
            + self.dest_cero
            + self.res_dest
            + self.res_dest_cero
        )

    def medir(self, midiendo: bool) -> None:
        """Actualiza la ocupación vigente y sus picos."""
        orig_fisicas = len(self.orig_cunas)
        orig_llenas = orig_fisicas + self.res_orig
        dest_llenas = self.llenas_dest()
        dest_vacias = self.dest_vacias + self.res_dest_vacia
        ocupacion = (
            orig_fisicas,
            orig_llenas,
            self.orig_vacias,
            orig_llenas + self.orig_vacias,
            len(self.dest_cunas) + self.dest_en_toma,
            dest_llenas,
            dest_vacias,
            dest_llenas + dest_vacias,
            self.base_vacias,
            self.soporte_salida,
            self.soporte_entrada,
        )
        if ocupacion == self.ocupacion:
            return
        self.ocupacion = ocupacion = _Ocupacion(*ocupacion)
        self.picos = ocupacion.maximo(self.picos)
        if midiendo:
            self.picos_ventana = ocupacion.maximo(self.picos_ventana)
        self.min_base_vacias = min(self.min_base_vacias, self.base_vacias)

    def total_cunas(self) -> int:
        """Devuelve el inventario físico total de cunas en este enlace."""
        return (
            len(self.orig_cunas)
            + self.orig_vacias
            + self.res_orig  # Con el medio de acopio hasta su depósito.
            + (self.viaje_llena > 0)
            + len(self.dest_cunas)
            + self.dest_en_toma
            + self.dest_cero
            + self.dest_vacias
            + self.cunas_en_ruta
            + self.base_vacias
        )

    def total_piezas(self) -> int:
        """Devuelve las piezas en soportes, esperas o tránsito dentro del enlace."""
        total = (
            self.soporte_salida
            + self.soporte_entrada
            + self.viaje_llena
            + self.piezas_en_ruta
        )
        for cunas in (self.orig_cunas, self.dest_cunas):
            for piezas, _ in cunas:
                total += piezas
        return total

    def promover_vacias(self) -> None:
        """Pasa cunas vacías retenidas a la plaza de intercambio si queda libre."""
        while (
            self.dest_cero
            and self.dest_vacias + self.res_dest_vacia < PLAZAS_VACIAS_EXTREMO
        ):
            self.dest_cero -= 1
            self.dest_vacias += 1


class _SimuladorRepartoLocal:
    """Motor DES acoplado para CUL-01 con reparto local, soportes y atención finita.

    Cada enlace encadena tres misiones: ``acopio`` (CNC → ESP-OUT), ``inter``
    (ESP-OUT → ESP-IN y retorno de vacías) y ``reparto`` (ESP-IN → CNC).
    """

    def __init__(
        self,
        geometria: dict,
        referencia: dict,
        fases_cul01: dict,
        *,
        piezas: int = PIEZAS_SERIE,
        ventana: tuple[int, int] = VENTANA_DEFECTO,
        cap_soporte_local: int = CAP_SOPORTE_LOCAL,
        n_medios_local: tuple[int, int, int, int] = MEDIOS_LOCALES_BASE,
        n_operarios: int | None = OPERARIOS_COMUNES_CUL01,
        velocidad_m_s: float = VELOCIDAD_REF_M_S,
        t_pieza_local_s: float = T_PIEZA_LOCAL_S,
        comprobar: bool = True,
        parada: ParadaCULA | None = None,
        registrar_salidas: bool = False,
    ) -> None:
        """Inicializa máquinas, enlaces, personal, calendarios de corte y cola de eventos."""
        if piezas < 1 or cap_soporte_local < 1 or min(n_medios_local) < 1:
            raise ValueError(
                "Se requieren piezas, capacidad local y medios locales positivos"
            )
        if n_operarios is not None and n_operarios < 1:
            raise ValueError("La dotación de operarios debe ser positiva o None")
        if velocidad_m_s <= 0 or t_pieza_local_s < 0:
            raise ValueError(
                "Velocidad positiva y tiempo por pieza no negativo obligatorios"
            )

        self.geometria = geometria
        self.dist_borde = geometria["dist_borde"]
        self.dist_eje = geometria["dist_eje"]
        self.tour = cache(partial(tour_optimo, self.dist_borde, self.dist_eje))
        self.intervalo = referencia["intervalo_s"]
        self.piezas = piezas
        self.ventana = ventana
        self.cap_local = cap_soporte_local
        self.n_medios_local = n_medios_local
        self.n_operarios = n_operarios
        self.velocidad = velocidad_m_s
        self.t_pieza = t_pieza_local_s
        self.comprobar = comprobar
        self.parada = parada
        self.registrar_salidas = registrar_salidas

        self.inicio_med, self.fin_med = (k * self.intervalo for k in ventana)
        self.dur_win = self.fin_med - self.inicio_med
        self.cul_subs = tuple(
            paso.suboperaciones[0] for paso in referencia["rutas"]["CUL"][1:4]
        )
        self.fases_grupo = [
            [(f.duracion_s, f.manual and f.duracion_s > 0, PROCESO) for f in fases]
            for fases in (fases_cul01[sub.id] for sub in self.cul_subs)
        ]
        self.cncs = [
            [_CNC(idx, sid, g) for idx, sid in enumerate(geometria["slots"][cid])]
            for g, cid in enumerate(GRUPOS_CANONICOS)
        ]
        tiempos = _tiempos_enlace_desde_distancias(
            geometria["distancias_traspaso"], velocidad_m_s
        )
        self.enlaces = [
            _Enlace(
                g,
                *esperas,
                {
                    "acopio": n_medios_local[2 * g],
                    "inter": 1,
                    "reparto": n_medios_local[2 * g + 1],
                },
                t_llena,
                t_vacia,
            )
            for g, (esperas, t_llena, t_vacia) in enumerate(
                zip((STAGING_IDS[1:3], STAGING_IDS[3:5]), *tiempos, strict=True)
            )
        ]

        self.pers_total = n_operarios if n_operarios is not None else 10**9
        self.pers_libres = self.pers_total
        self.pers_cola: deque[tuple[float, _CNC]] = deque()
        self.pers_area_s = 0.0
        self.pers_pico = self.pers_pico_ventana = 0
        self.pers_demoras = 0
        self.pers_espera_s = 0.0
        self.pers_espera_grupo_s = [0.0, 0.0, 0.0]

        self.iniciadas = [0, 0, 0]
        self.procesadas = [0, 0, 0]
        self.admitidas = 0
        self.entradas_med = 0
        self.instantes_salida: list[float] = []
        self.cola_entrada = 0
        self.cola_area_s = 0.0
        self.cola_pico = self.cola_pico_ventana = 0
        self.wip_area_s = 0.0
        self.wip_min = inf
        self.wip_max = 0
        # Los cortes incluyen siempre los dos extremos de la ventana.
        self.cortes = deque([*range(*ventana, 1000), ventana[1]])
        self.wip_cortes: dict[int, int] = {}
        self.cola_cortes: dict[int, int] = {}
        self.estado_cnt = [[len(grupo), 0, 0, 0, 0, 0] for grupo in self.cncs]
        self.estado_s = [[0.0] * 6 for _ in self.cncs]

        self.eventos: list = []
        self.secuencia = count()
        self.ahora = 0.0
        self.midiendo = self._en_ventana(0.0)

    def _prog(self, t: float, fn, *args) -> None:
        """Encola un evento con orden FIFO para empates exactos de reloj."""
        heappush(self.eventos, (t, next(self.secuencia), fn, args))

    def _en_ventana(self, t: float) -> bool:
        """Indica si el instante ``t`` pertenece al tramo semiabierto de medida."""
        return self.inicio_med <= t < self.fin_med

    def _solape(self, t0: float, t1: float) -> float:
        """Devuelve la duración de ``[t0, t1)`` contenida en la ventana."""
        return max(0.0, min(t1, self.fin_med) - max(t0, self.inicio_med))

    def _contar(self, lk: _Enlace, clave: str) -> None:
        """Suma una ocurrencia a la serie y, si procede, a la ventana."""
        lk.serie[clave] += 1
        if self.midiendo:
            lk.ventana[clave] += 1

    def _diferir(self, lk: _Enlace, medio: str, motivo: str | None) -> None:
        """Cuenta en ventana cada cambio del motivo que retiene un despacho."""
        if motivo is None:
            lk.motivo_diferido[medio] = None
        elif self.midiendo and lk.motivo_diferido.get(medio) != motivo:
            lk.motivo_diferido[medio] = motivo
            lk.ventana[motivo] += 1

    # Máquinas y personal

    def _fijar_estado(self, m: _CNC, estado: int) -> None:
        """Actualiza el estado de la máquina y el recuento de su grupo."""
        self.estado_cnt[m.grupo][m.estado] -= 1
        self.estado_cnt[m.grupo][estado] += 1
        m.estado = estado

    def _liberar_cnc(self, m: _CNC) -> None:
        """Deja la máquina disponible desde el instante actual."""
        self._fijar_estado(m, LIBRE)
        m.libre_desde = self.ahora

    def _entrada(self) -> None:
        """Admite una nueva culata en la cola de entrada de CUL-BRUTO."""
        self.admitidas += 1
        self.cola_entrada += 1
        self.entradas_med += self.midiendo
        if self.admitidas < self.piezas:
            self._prog(self.admitidas * self.intervalo, self._entrada)

    def _despachar_personal(self) -> None:
        """Asigna operarios FCFS a las máquinas que esperan fase manual o reglaje."""
        while self.pers_libres > 0 and self.pers_cola:
            t_req, m = self.pers_cola.popleft()
            self.pers_libres -= 1
            ocupados = self.pers_total - self.pers_libres
            self.pers_pico = max(self.pers_pico, ocupados)
            if self.midiendo:
                self.pers_pico_ventana = max(self.pers_pico_ventana, ocupados)
            espera = self._solape(t_req, self.ahora)
            if espera > 1e-12:
                self.pers_espera_s += espera
                self.pers_espera_grupo_s[m.grupo] += espera
                self.pers_demoras += 1
            self._ejecutar_fase(m)

    def _ejecutar_fase(self, m: _CNC) -> None:
        """Pone en marcha la fase vigente y programa su final."""
        duracion_s, _, estado = m.fase
        self._fijar_estado(m, estado)
        self._programar_fin_fase(m, duracion_s)

    def _programar_fin_fase(self, m: _CNC, duracion_s: float) -> None:
        """Programa el evento de finalización de la fase activa en ``m``."""
        m.fin_fase_s = self.ahora + duracion_s
        self._prog(m.fin_fase_s, self._fin_fase, m)

    def _fin_fase(self, m: _CNC) -> None:
        """Cierra la fase activa, libera al operario si procede y avanza."""
        if m.fin_fase_s != self.ahora:  # Una parada aplazó este final.
            return
        m.fin_fase_s = None
        if m.fase[1]:
            self.pers_libres += 1
            self._despachar_personal()
        self._avanzar_fase(m)

    def _avanzar_fase(self, m: _CNC) -> None:
        """Avanza a la fase siguiente de la máquina o entrega la pieza terminada."""
        if m.fases:
            m.fase = m.fases.popleft()
            if m.fase[1]:
                self._fijar_estado(m, ESPERA_PERSONAL)
                self.pers_cola.append((self.ahora, m))
                self._despachar_personal()
            else:
                self._ejecutar_fase(m)
            return
        self.procesadas[m.grupo] += 1
        if m.grupo == 2:
            self.instantes_salida.append(self.ahora)
            self._liberar_cnc(m)
        elif m.salida < self.cap_local:
            self._descargar_cnc(m)
        else:
            self._fijar_estado(m, BLOQUEADA)

    def _descargar_cnc(self, m: _CNC) -> None:
        """Pasa la pieza terminada al soporte de salida y libera la máquina."""
        lk = self.enlaces[m.grupo]
        m.salida += 1
        m.salida_ts.append(self.ahora)
        lk.soporte_salida += 1
        lk.por_recoger += 1
        lk.pico_cnc_salida = max(lk.pico_cnc_salida, m.salida)
        self._liberar_cnc(m)

    def _iniciar_cnc(self, m: _CNC) -> None:
        """Arranca una pieza en ``m`` con reglaje de grupo cada 20 entradas."""
        g = m.grupo
        sub = self.cul_subs[g]
        toca_reglaje = self.iniciadas[g] % sub.lote_preparacion == 0
        prep = sub.preparacion_s if toca_reglaje else 0.0
        m.fases = deque(self.fases_grupo[g])
        if prep > 0:
            m.fases.appendleft((prep, True, PREPARACION))
        self.iniciadas[g] += 1
        m.fin_est_s = self.ahora + prep + sub.proceso_s
        self._avanzar_fase(m)

    def _arrancar_cncs(self) -> None:
        """Alimenta centros libres desde la cola de entrada o desde su soporte local."""
        while self.cola_entrada > 0:
            libres = [m for m in self.cncs[0] if m.estado == LIBRE]
            if not libres:
                break
            self.cola_entrada -= 1
            self._iniciar_cnc(min(libres, key=lambda m: m.libre_desde))
        self.cola_pico = max(self.cola_pico, self.cola_entrada)
        if self.midiendo:
            self.cola_pico_ventana = max(self.cola_pico_ventana, self.cola_entrada)

        for lk in self.enlaces:
            if not lk.soporte_entrada or not self.estado_cnt[lk.g + 1][LIBRE]:
                continue
            for m in self.cncs[lk.g + 1]:
                if m.estado == LIBRE and m.entrada_ts:
                    lk.soporte_entrada -= 1
                    llegada = m.entrada_ts.popleft()
                    if self.midiendo:
                        lk.muestras["espera_tras_entrega_cnc_s"].append(
                            self.ahora - llegada
                        )
                    self._iniciar_cnc(m)

    def _parar_cul_a(self, m: _CNC, duracion_s: float) -> None:
        """Conserva la pieza y el trabajo automático pendiente durante la parada."""
        if m.estado != PROCESO or m.fase[1] or m.fin_fase_s <= self.ahora:
            raise ValueError(
                f"La parada requiere una fase automática activa en {m.slot_id}"
            )
        restante_s = m.fin_fase_s - self.ahora
        m.fin_fase_s = None
        m.fin_est_s += duracion_s
        self._fijar_estado(m, PARADA)
        self._prog(self.ahora + duracion_s, self._reanudar_cul_a, m, restante_s)

    def _reanudar_cul_a(self, m: _CNC, restante_s: float) -> None:
        """Reanuda la fase automática suspendida en CUL-A tras finalizar la parada."""
        self._fijar_estado(m, PROCESO)
        self._programar_fin_fase(m, restante_s)

    # Misiones de manutención

    def _liberar_medio(self, lk: _Enlace, medio: str, t_ini: float) -> None:
        """Devuelve el medio y registra su ocupación y la duración de la misión."""
        lk.libres[medio] += 1
        lk.ocupado_s[medio] += self._solape(t_ini, self.ahora)
        if self._en_ventana(t_ini):
            lk.muestras[medio, "duracion"].append(self.ahora - t_ini)

    def _recorrer(
        self, t: float, inicio: str, fin: str, paradas: dict, accion, maniobra_s: float
    ) -> tuple[float, float, float]:
        """Programa ``accion`` en cada parada del recorrido óptimo.

        ``paradas`` asocia a cada módulo sus piezas y los argumentos de la acción.
        Devuelve el instante final tras la maniobra y las distancias borde y eje.
        """
        dist_borde, dist_eje, orden = self.tour(inicio, fin, tuple(paradas))
        previo = inicio
        for sid in orden:
            piezas, args = paradas[sid]
            t += self.dist_borde[previo, sid] / self.velocidad + piezas * self.t_pieza
            self._prog(t, accion, *args)
            previo = sid
        t += self.dist_borde[previo, fin] / self.velocidad + maniobra_s
        return t, dist_borde, dist_eje

    def _despachar_acopio(self) -> None:
        """Despacha recolectores de CNC a ESP-OUT al reunir 4 piezas o cerrar serie."""
        for lk in self.enlaces:
            minimo = 1 if self.procesadas[lk.g] == self.piezas else PIEZAS_CUNA
            while lk.por_recoger >= minimo:
                if not lk.libres["acopio"]:
                    motivo = "acopio_vehiculo_ocupado"
                elif len(lk.orig_cunas) + lk.res_orig >= PLAZAS_EXTREMO:
                    motivo = "acopio_esp_out_lleno"
                elif not lk.orig_vacias and not lk.base_vacias:
                    motivo = "acopio_sin_cuna_vacia"
                else:
                    motivo = None
                self._diferir(lk, "acopio", motivo)
                if motivo:
                    break
                self._programar_acopio(lk)
            else:
                self._diferir(lk, "acopio", None)

    def _programar_acopio(self, lk: _Enlace) -> None:
        """Reserva piezas y programa el tour óptimo de recogida hasta ESP-OUT."""
        # Primero la pieza que bloquea una CNC y luego las que llevan más tiempo.
        en_soporte = sorted(
            (k > 0 or m.estado != BLOQUEADA, llegada, m.idx)
            for m in self.cncs[lk.g]
            for k, llegada in enumerate(m.salida_ts)
        )
        if len(en_soporte) != lk.por_recoger:
            raise AssertionError(f"Descuadre de piezas por recoger en grupo {lk.g}")
        lote = en_soporte[:PIEZAS_CUNA]
        lk.por_recoger -= len(lote)
        t_ini = self.ahora
        paradas: dict[str, tuple[_CNC, list[float]]] = {}
        for _, llegada, idx in lote:
            m = self.cncs[lk.g][idx]
            m.salida_ts.popleft()
            paradas.setdefault(m.slot_id, (m, []))[1].append(llegada)

        lk.libres["acopio"] -= 1
        lk.res_orig += 1
        self._contar(lk, "acopio")
        if lk.orig_vacias:
            inicio = lk.esp_out
            lk.orig_vacias -= 1
        else:
            inicio = BASE
            lk.base_vacias -= 1
            self._contar(lk, "acopio_desde_base")
        acceso = lk.esp_out, inicio
        t, dist_borde, dist_eje = self._recorrer(
            t_ini
            + (
                self.dist_borde[acceso] / self.velocidad
                + MANIOBRAS_ESP_S["recogida_vacia"]
            ),
            inicio,
            lk.esp_out,
            {
                sid: (len(llegadas), (lk, m, llegadas, t_ini))
                for sid, (m, llegadas) in paradas.items()
            },
            self._recoger_en_cnc,
            MANIOBRAS_ESP_S["entrega_llena"],
        )
        self._prog(t, self._depositar_llena, lk, len(lote), t_ini)

        if self.midiendo:
            completo = max(llegada for _, llegada, _ in lote)
            for _, llegada, _ in lote:
                lk.muestras["espera_formacion_lote_s"].append(completo - llegada)
                lk.muestras["espera_despacho_s"].append(t_ini - completo)
            lk.muestras["acopio", "paradas"].append(len(paradas))
            lk.muestras["acopio", "piezas"].append(len(lote))
            self._anotar_distancia(
                lk,
                "acopio",
                self.dist_borde[acceso] + dist_borde,
                self.dist_eje[acceso] + dist_eje,
            )

    def _anotar_distancia(
        self, lk: _Enlace, medio: str, dist_borde: float, dist_eje: float
    ) -> None:
        """Guarda las distancias recorridas en una misión local."""
        lk.muestras[medio, "borde"].append(_r2(dist_borde))
        lk.muestras[medio, "eje"].append(_r2(dist_eje))

    def _recoger_en_cnc(
        self, lk: _Enlace, m: _CNC, llegadas: list[float], t_ini: float
    ) -> None:
        """Retira piezas del soporte de salida y desbloquea la CNC si procede."""
        m.salida -= len(llegadas)
        lk.soporte_salida -= len(llegadas)
        lk.piezas_en_ruta += len(llegadas)
        if self._en_ventana(t_ini):
            for llegada in llegadas:
                lk.muestras["espera_viaje_recogida_s"].append(self.ahora - t_ini)
                lk.muestras["estancia_total_soporte_s"].append(self.ahora - llegada)
        if m.estado == BLOQUEADA:
            self._descargar_cnc(m)

    def _depositar_llena(self, lk: _Enlace, piezas: int, t_ini: float) -> None:
        """Deposita la cuna llena en ESP-OUT y libera el medio de acopio."""
        lk.res_orig -= 1
        lk.piezas_en_ruta -= piezas
        lk.orig_cunas.append((piezas, self.ahora))
        self._liberar_medio(lk, "acopio", t_ini)

    def _despachar_inter(self) -> None:
        """Despacha los pares dedicados entre esperas con retorno y rescate de bloqueo."""
        for lk in self.enlaces:
            if not lk.libres["inter"]:
                # Se descuenta la cuna que el viaje en curso aún no ha recogido.
                pendientes = len(lk.orig_cunas) - (lk.res_dest - (lk.viaje_llena > 0))
                self._diferir(
                    lk, "inter", "inter_vehiculo_ocupado" if pendientes > 0 else None
                )
            elif lk.orig_cunas and lk.llenas_dest() < PLAZAS_EXTREMO:
                self._diferir(lk, "inter", None)
                self._programar_inter_llena(lk)
            else:
                self._diferir(
                    lk, "inter", "inter_esp_in_lleno" if lk.orig_cunas else None
                )
                self._programar_retorno_independiente(lk)

    def _programar_inter_llena(self, lk: _Enlace) -> None:
        """Programa una cuna llena entre esperas y lleva una vacía de base si falta."""
        lk.libres["inter"] -= 1
        lk.res_dest += 1
        self._contar(lk, "inter")
        if self.midiendo:
            lk.muestras["espera_hasta_despacho_s"].append(
                self.ahora - lk.orig_cunas[0][1]
            )
        lleva_vacia = not lk.orig_vacias and lk.base_vacias > 0
        t_extra = 0.0
        if lleva_vacia:
            lk.base_vacias -= 1
            lk.cunas_en_ruta += 1
            self._contar(lk, "reserva_base_inter")
            t_extra = lk.t_vacia[0] + lk.t_vacia[2]
        t_toma, t_entrega = lk.t_llena
        self._prog(
            self.ahora + t_toma + t_extra,
            self._recoger_llena,
            lk,
            lleva_vacia,
            self.ahora,
        )
        self._prog(
            self.ahora + t_entrega + t_extra, self._entregar_llena, lk, self.ahora
        )

    def _recoger_llena(self, lk: _Enlace, lleva_vacia: bool, t_ini: float) -> None:
        """Toma la cuna llena de ESP-OUT y deposita allí la vacía de base si la traía."""
        lk.viaje_llena, llegada = lk.orig_cunas.popleft()
        if self._en_ventana(t_ini):
            lk.muestras["espera_hasta_recogida_s"].append(self.ahora - llegada)
        if lleva_vacia:
            self._depositar_vacia_origen(lk)

    def _entregar_llena(self, lk: _Enlace, t_ini: float) -> None:
        """Entrega la cuna llena en ESP-IN y acopla el retorno de vacía si hay disponible."""
        lk.res_dest -= 1
        lk.dest_cunas.append((lk.viaje_llena, self.ahora))
        lk.viaje_llena = 0
        if lk.dest_vacias > 0:
            self._contar(lk, "acoplados")
            t_toma, t_ida, t_deposito, _, _ = lk.t_vacia
            self._retornar_vacia(lk, t_toma + t_ida + t_deposito, t_ini)
        else:
            self._prog(
                self.ahora + lk.t_vacia[4], self._liberar_medio, lk, "inter", t_ini
            )

    def _programar_retorno_independiente(self, lk: _Enlace) -> None:
        """Programa un viaje de vacía si falta en origen o si bloquea el destino."""
        if not lk.dest_vacias:
            return
        if lk.orig_vacias:
            vaciado_final = self.procesadas[lk.g] == self.piezas and not (
                lk.orig_cunas or lk.res_orig or lk.viaje_llena
            )
            if not lk.dest_cero or (
                lk.llenas_dest() < PLAZAS_EXTREMO and not vaciado_final
            ):
                return
        self._diferir(lk, "inter", None)
        lk.libres["inter"] -= 1
        self._contar(lk, "inter")
        self._contar(lk, "independientes")
        t_toma, t_ida, t_deposito, _, t_acceso = lk.t_vacia
        self._prog(
            self.ahora + t_acceso + t_toma,
            self._retornar_vacia,
            lk,
            t_ida + t_deposito,
            self.ahora,
        )

    def _retornar_vacia(self, lk: _Enlace, t_deposito: float, t_ini: float) -> None:
        """Retira una vacía de ESP-IN, la lleva al origen y termina la misión en base."""
        lk.dest_vacias -= 1
        lk.promover_vacias()
        lk.cunas_en_ruta += 1
        self._prog(self.ahora + t_deposito, self._depositar_vacia_origen, lk)
        self._prog(
            self.ahora + t_deposito + lk.t_vacia[3],
            self._liberar_medio,
            lk,
            "inter",
            t_ini,
        )

    def _depositar_vacia_origen(self, lk: _Enlace) -> None:
        """Deposita la cuna vacía en ESP-OUT o, si no cabe, la lleva hasta la base."""
        if len(lk.orig_cunas) + lk.res_orig + lk.orig_vacias < CAP_EXTREMO:
            lk.cunas_en_ruta -= 1
            lk.orig_vacias += 1
        else:
            self._prog(self.ahora + lk.t_vacia[3], self._depositar_vacia_base, lk)

    def _depositar_vacia_base(self, lk: _Enlace) -> None:
        """Deja una cuna vacía en BASE-MAN-CUL."""
        lk.cunas_en_ruta -= 1
        lk.base_vacias += 1

    def _despachar_reparto(self) -> None:
        """Despacha repartidores de ESP-IN hacia las entradas de CUL-A y CUL-CIERRES."""
        for lk in self.enlaces:
            while lk.dest_cunas:
                if not lk.libres["reparto"]:
                    self._diferir(lk, "reparto", "reparto_vehiculo_ocupado")
                    break
                huecos = self._huecos_entrada(lk.g + 1)
                if sum(libres for _, _, libres in huecos) < lk.dest_cunas[0][0]:
                    self._diferir(lk, "reparto", "reparto_sin_hueco_soporte")
                    break
                self._diferir(lk, "reparto", None)
                self._programar_reparto(lk, huecos)
            else:
                self._diferir(lk, "reparto", None)

    def _huecos_entrada(self, g: int) -> list[tuple[tuple, _CNC, int]]:
        """Ordena por prioridad las CNC con huecos en su soporte de entrada."""
        huecos = []
        for m in self.cncs[g]:
            carga = len(m.entrada_ts) + m.entrada_res
            if m.estado == PARADA or carga >= self.cap_local:
                continue
            if m.estado == LIBRE and carga == 0:
                prioridad = 0, m.libre_desde, m.idx
            else:
                prioridad = 1 + carga, m.fin_est_s, m.idx
            huecos.append((prioridad, m, self.cap_local - carga))
        return sorted(huecos)

    def _programar_reparto(
        self, lk: _Enlace, huecos: list[tuple[tuple, _CNC, int]]
    ) -> None:
        """Reserva huecos y programa el tour óptimo de reparto desde ESP-IN."""
        t_ini = self.ahora
        piezas, llegada = lk.dest_cunas.popleft()
        lk.dest_en_toma += 1
        lk.piezas_en_ruta += piezas
        lk.libres["reparto"] -= 1
        self._contar(lk, "reparto")

        # Una pieza por máquina antes de completar huecos por el mismo orden.
        huecos = huecos[:piezas]
        resto = piezas - len(huecos)
        paradas = {}
        for _, m, libres in huecos:
            extra = min(resto, libres - 1)
            resto -= extra
            m.entrada_res += 1 + extra
            paradas[m.slot_id] = (1 + extra, (lk, m, 1 + extra))

        t = t_ini + MANIOBRAS_ESP_S["recogida_llena"]
        self._prog(t, self._retirar_llena, lk)
        t, dist_borde, dist_eje = self._recorrer(
            t, lk.esp_in, lk.esp_in, paradas, self._entregar_en_cnc, 0.0
        )
        self._prog(t, self._volver_con_vacia, lk, t_ini, dist_borde, dist_eje)
        if self.midiendo:
            lk.muestras["espera_hasta_despacho_reparto_s"].append(t_ini - llegada)
            lk.muestras["reparto", "paradas"].append(len(paradas))
            lk.muestras["reparto", "piezas"].append(piezas)

    def _retirar_llena(self, lk: _Enlace) -> None:
        """Libera la plaza de ESP-IN de la cuna ya cargada por el repartidor."""
        lk.dest_en_toma -= 1
        lk.cunas_en_ruta += 1

    def _entregar_en_cnc(self, lk: _Enlace, m: _CNC, piezas: int) -> None:
        """Deposita piezas en el soporte de entrada de la CNC destino."""
        m.entrada_res -= piezas
        m.entrada_ts.extend([self.ahora] * piezas)
        lk.piezas_en_ruta -= piezas
        lk.soporte_entrada += piezas
        lk.pico_cnc_entrada = max(lk.pico_cnc_entrada, len(m.entrada_ts))

    def _volver_con_vacia(
        self, lk: _Enlace, t_ini: float, dist_borde: float, dist_eje: float
    ) -> None:
        """Reserva plaza en ESP-IN para la cuna vacía o la desvía a BASE-MAN-CUL."""
        t = self.ahora + MANIOBRAS_ESP_S["deposito_vacia"]
        if lk.dest_vacias + lk.res_dest_vacia < PLAZAS_VACIAS_EXTREMO:
            lk.res_dest_vacia += 1
            self._prog(t, self._depositar_vacia_destino, lk, True, t_ini)
        elif lk.llenas_dest() < PLAZAS_EXTREMO:
            lk.res_dest_cero += 1
            self._contar(lk, "retenciones_0_piezas_dest_reservas")
            self._prog(t, self._depositar_vacia_destino, lk, False, t_ini)
        else:
            self._contar(lk, "desvio_reparto_a_base")
            desvio = lk.esp_in, BASE
            t_viaje = self.dist_borde[desvio] / self.velocidad
            t = self.ahora + t_viaje + MANIOBRAS_ESP_S["deposito_vacia"]
            self._prog(t, self._depositar_vacia_base, lk)
            self._prog(t + t_viaje, self._liberar_medio, lk, "reparto", t_ini)
            dist_borde += 2.0 * self.dist_borde[desvio]
            dist_eje += 2.0 * self.dist_eje[desvio]
        if self._en_ventana(t_ini):
            self._anotar_distancia(lk, "reparto", dist_borde, dist_eje)

    def _depositar_vacia_destino(
        self, lk: _Enlace, en_intercambio: bool, t_ini: float
    ) -> None:
        """Deposita la cuna vacía en la plaza reservada de ESP-IN y libera el medio."""
        lk.cunas_en_ruta -= 1
        if en_intercambio:
            lk.res_dest_vacia -= 1
            lk.dest_vacias += 1
        else:
            retenidas = lk.dest_cero
            lk.res_dest_cero -= 1
            lk.dest_cero += 1
            lk.promover_vacias()
            if lk.dest_cero > retenidas:
                self._contar(lk, "retenciones_0_piezas_dest_efectivas")
        self._liberar_medio(lk, "reparto", t_ini)

    # Medida y comprobaciones

    def _comprobar_invariantes(self) -> None:
        """Verifica plazas, estados de máquinas y conservación de cunas y piezas."""
        cap = self.cap_local
        total = self.procesadas[2] + self.cola_entrada
        for lk in self.enlaces:
            total += lk.total_piezas()
            if lk.total_cunas() != CUNAS_POR_ENLACE:
                raise AssertionError(f"No se conservan las cunas en enlace {lk.g}")
            if not lk.ocupacion.cabe():
                raise AssertionError(f"Rebasadas las plazas de {lk.g}: {lk.ocupacion}")
        for g, maquinas in enumerate(self.cncs):
            estados = [0] * len(self.estado_cnt[g])
            salida = entrada = 0
            for m in maquinas:
                estados[m.estado] += 1
                en_salida, en_entrada = m.salida, len(m.entrada_ts)
                salida += en_salida
                entrada += en_entrada
                if en_salida > cap or en_entrada + m.entrada_res > cap:
                    raise AssertionError(f"Rebasado soporte local en {m.slot_id}")
            if estados != self.estado_cnt[g]:
                raise AssertionError(f"Descuadre de contadores de estado en grupo {g}")
            total += len(maquinas) - estados[LIBRE]
            if g < 2 and salida != self.enlaces[g].soporte_salida:
                raise AssertionError(f"Descuadre de soportes de salida en grupo {g}")
            if g > 0 and entrada != self.enlaces[g - 1].soporte_entrada:
                raise AssertionError(f"Descuadre de soportes de entrada en grupo {g}")
        if total != self.admitidas:
            raise AssertionError(
                f"No se conservan las piezas: {total} != {self.admitidas}"
            )

    def _registrar_cortes(self, t: float) -> None:
        """Anota WIP y cola en los cortes de la ventana alcanzados hasta ``t``."""
        while self.cortes and self.cortes[0] * self.intervalo <= t:
            k = self.cortes.popleft()
            self.wip_cortes[k] = self.admitidas - self.procesadas[2]
            self.cola_cortes[k] = self.cola_entrada
            if k == self.ventana[0]:
                # El estado anterior al primer evento de la ventana también cuenta.
                self.pers_pico_ventana = self.pers_total - self.pers_libres
                self.cola_pico_ventana = self.cola_entrada
                for lk in self.enlaces:
                    lk.picos_ventana = lk.ocupacion

    def _integrar_ventana(self, dt: float) -> None:
        """Acumula durante ``dt`` el estado vigente de piezas, personas y enlaces."""
        wip = self.admitidas - self.procesadas[2]
        self.wip_area_s += wip * dt
        self.wip_min = min(self.wip_min, wip)
        self.wip_max = max(self.wip_max, wip)
        self.cola_area_s += self.cola_entrada * dt
        self.pers_area_s += (self.pers_total - self.pers_libres) * dt
        for g, cnt in enumerate(self.estado_cnt):
            self.estado_s[g] = [
                s + n * dt for s, n in zip(self.estado_s[g], cnt, strict=True)
            ]
        for lk in self.enlaces:
            lk.area_s = [
                a + n * dt for a, n in zip(lk.area_s, lk.ocupacion, strict=True)
            ]

    def _programar_parada(self, parada: ParadaCULA) -> None:
        """Valida y programa la parada de una máquina de CUL-A."""
        m = next((cnc for cnc in self.cncs[1] if cnc.slot_id == parada.slot_id), None)
        if m is None:
            raise ValueError(f"El puesto {parada.slot_id} no pertenece a CUL-A")
        fin_s = parada.inicio_s + parada.duracion_s
        if not (
            isfinite(parada.duracion_s)
            and self.inicio_med < parada.inicio_s < fin_s < self.fin_med
        ):
            raise ValueError(
                "La parada debe empezar y terminar dentro de la ventana de medida"
            )
        self._prog(parada.inicio_s, self._parar_cul_a, m, parada.duracion_s)

    def _verificar_vaciado_final(self) -> None:
        """Comprueba vaciado completo de máquinas, colas y cunas al finalizar la serie."""
        if self.procesadas[2] != self.piezas or self.cola_entrada:
            raise RuntimeError("El flujo no vació todas las piezas admitidas")
        for m in (m for grupo in self.cncs for m in grupo):
            if m.estado != LIBRE or m.entrada_ts or m.salida:
                raise RuntimeError(f"Quedan piezas o bloqueo al vaciado en {m.slot_id}")
        for lk in self.enlaces:
            vacias = lk.orig_vacias + lk.dest_vacias + lk.base_vacias
            if lk.orig_cunas or lk.dest_cunas or vacias != CUNAS_POR_ENLACE:
                raise RuntimeError(f"Balance final de cunas inconsistente en {lk.g}")

    def correr(self) -> dict:
        """Ejecuta el DES completo hasta el vaciado y devuelve todas las métricas."""
        if self.parada:
            self._programar_parada(self.parada)
        self._prog(0.0, self._entrada)
        while self.eventos:
            t = self.eventos[0][0]
            self._registrar_cortes(t)
            if dt := self._solape(self.ahora, t):
                self._integrar_ventana(dt)
            self.ahora = t
            self.midiendo = self._en_ventana(t)
            while self.eventos and self.eventos[0][0] == t:
                _, _, fn, args = heappop(self.eventos)
                fn(*args)
            self._arrancar_cncs()
            self._despachar_acopio()
            self._despachar_inter()
            self._despachar_reparto()
            for lk in self.enlaces:
                lk.medir(self.midiendo)
            if self.comprobar:
                self._comprobar_invariantes()
        self._registrar_cortes(inf)
        self._verificar_vaciado_final()
        return self._resumir()

    # Resumen

    def _resumir_grupos_cnc(self, n_win: int) -> dict:
        """Verifica identidades temporales y resume los tres grupos de CUL-01."""
        grupos = {}
        for g, nombre in enumerate(GRUPOS_CUL01):
            hambre, prep, proceso, espera, bloqueo, parada = self.estado_s[g]
            suma = prep + proceso + espera + bloqueo + hambre + parada
            esperado = len(self.cncs[g]) * self.dur_win
            if abs(suma - esperado) > 1e-4:
                raise AssertionError(
                    f"Identidad temporal rota en {nombre}: {suma} != {esperado}"
                )
            if abs(espera - self.pers_espera_grupo_s[g]) > 1e-4:
                raise AssertionError(f"Descuadre de espera personal en {nombre}")
            sub = self.cul_subs[g]
            carga = sub.proceso_s + sub.preparacion_s / sub.lote_preparacion
            grupos[nombre] = {
                "centros": len(self.cncs[g]),
                "proceso_s_por_entrada": _r3(proceso / n_win),
                "preparacion_s_por_entrada": _r3(prep / n_win),
                "espera_personal_s_por_entrada": _r3(espera / n_win),
                "bloqueo_s_por_entrada": _r3(bloqueo / n_win),
                "hambre_s_por_entrada": _r3(hambre / n_win),
                "suma_estados_s_por_entrada": _r3(suma / n_win),
                "margen_estatico_s_por_entrada": _r3(
                    len(self.cncs[g]) * self.intervalo - carga
                ),
                "utilizacion_activa_pct": _r2(100.0 * (prep + proceso) / esperado),
            }
            if g == 1 and self.parada:
                if abs(parada - self.parada.duracion_s) > 1e-7:
                    raise AssertionError(
                        "La parada de CUL-A no se registró íntegramente"
                    )
                grupos[nombre]["parada_s"] = _r3(parada)
        return grupos

    def _resumir_atencion(self, n_win: int) -> dict:
        """Resume la carga y esperas del grupo común de operarios directos."""
        n = self.n_operarios
        return {
            "dotacion": "ilimitado" if n is None else n,
            "pico_simultaneo_serie": self.pers_pico,
            "pico_simultaneo_ventana": self.pers_pico_ventana,
            "utilizacion_ventana_pct": (
                None
                if n is None
                else _r2(100.0 * self.pers_area_s / (n * self.dur_win))
            ),
            "horas_persona_equivalentes_ventana": _r3(self.pers_area_s / 3600.0),
            "peticiones_demoradas_ventana": self.pers_demoras,
            "espera_total_ventana_s": _r3(self.pers_espera_s),
            "espera_media_peticion_demorada_s": _r3(
                self.pers_espera_s / max(1, self.pers_demoras)
            ),
            "espera_por_grupo_s_entrada": {
                nombre: _r3(espera / n_win)
                for nombre, espera in zip(
                    GRUPOS_CUL01, self.pers_espera_grupo_s, strict=True
                )
            },
        }

    def _resumir_espera(self, lk: _Enlace, lado: str) -> dict:
        """Resume picos y medias de cunas en una espera (``orig`` o ``dest``)."""
        media = _Ocupacion(*(area / self.dur_win for area in lk.area_s))._asdict()
        pico = lk.picos._asdict()
        pico_ventana = lk.picos_ventana._asdict()
        return {
            "capacidad_llenas_plazas": PLAZAS_EXTREMO,
            "capacidad_vacias_intercambio": PLAZAS_VACIAS_EXTREMO,
            "capacidad_total_cunas": CAP_EXTREMO,
            "pico_llenas_fisicas_ventana": pico_ventana[f"{lado}_llenas_fisicas"],
            "pico_llenas_fisicas_serie": pico[f"{lado}_llenas_fisicas"],
            "pico_llenas_o_reservadas": pico[f"{lado}_llenas"],
            "pico_vacias_ventana": pico_ventana[f"{lado}_vacias"],
            "pico_vacias_serie": pico[f"{lado}_vacias"],
            "pico_total_ventana": pico_ventana[f"{lado}_total"],
            "pico_total": pico[f"{lado}_total"],
            "media_llenas_fisicas_ventana": _r3(media[f"{lado}_llenas_fisicas"]),
            "media_llenas_ventana": _r3(media[f"{lado}_llenas"]),
            "media_total_ventana": _r3(media[f"{lado}_total"]),
        }

    def _resumir_soporte(self, lk: _Enlace, lado: str) -> dict:
        """Resume picos y medias de piezas en los soportes de ``salida`` o ``entrada``."""
        i = _Ocupacion._fields.index(f"soporte_{lado}")
        return {
            "capacidad_por_cnc": self.cap_local,
            "pico_por_cnc": getattr(lk, f"pico_cnc_{lado}"),
            "pico_piezas_total_ventana": lk.picos_ventana[i],
            "pico_piezas_total_serie": lk.picos[i],
            "media_piezas_total_ventana": _r3(lk.area_s[i] / self.dur_win),
        }

    def _resumir_medio(self, lk: _Enlace, medio: str, dotacion: int = 1) -> dict:
        """Resume misiones, ocupación y, en los medios locales, recorridos."""
        recorrido = {}
        if medio != "inter":
            borde = lk.muestras[medio, "borde"]
            recorrido = {
                "piezas_media_mision": _media(lk.muestras[medio, "piezas"]),
                "paradas_media_mision": _media(lk.muestras[medio, "paradas"]),
                "distancia_eje_media_m": _media(lk.muestras[medio, "eje"]),
                "distancia_borde_media_m": _media(borde),
                "distancia_borde_min_m": _r2(min(borde, default=0.0)),
                "distancia_borde_max_m": _r2(max(borde, default=0.0)),
            }
        duraciones = lk.muestras[medio, "duracion"]
        return {
            "dotacion": dotacion,
            "utilizacion_ventana_pct": _r2(
                100.0 * lk.ocupado_s[medio] / (dotacion * self.dur_win)
            ),
            "misiones_serie": lk.serie[medio],
            "misiones_ventana": lk.ventana[medio],
            **recorrido,
            "duracion_media_s": _media(duraciones),
            "duracion_max_s": _r2(max(duraciones, default=0.0)),
        }

    def _resumir(self) -> dict:
        """Construye el diccionario estructurado de métricas del ensayo."""
        inicio, cierre = self.ventana
        n_win = cierre - inicio
        salidas = [t for t in self.instantes_salida if self._en_ventana(t)]
        bloques = [0] * max(1, ceil(n_win / 1000))
        for t in salidas:
            bloque = int((t - self.inicio_med) // (1000 * self.intervalo))
            bloques[min(bloque, len(bloques) - 1)] += 1
        variacion_wip = self.entradas_med - len(salidas)
        if self.wip_cortes[cierre] - self.wip_cortes[inicio] != variacion_wip:
            raise AssertionError(
                "Descuadre entre cortes WIP y entradas-salidas de ventana"
            )

        esperas, soportes, demoras, inter, locales, retornos, cunas = (
            {} for _ in range(7)
        )
        tramos = iter(TRAMOS_LOCALES)
        for lk, enlace in zip(self.enlaces, ENLACES, strict=True):
            tramo_out, tramo_in = next(tramos), next(tramos)
            esperas[lk.esp_out] = self._resumir_espera(lk, "orig")
            esperas[lk.esp_in] = self._resumir_espera(lk, "dest")
            i_base = _Ocupacion._fields.index("base_vacias")
            esperas[f"{BASE}:{enlace}"] = {
                "pico_vacias": lk.picos.base_vacias,
                "min_vacias": lk.min_base_vacias,
                "media_vacias_ventana": _r3(lk.area_s[i_base] / self.dur_win),
            }
            soportes[tramo_out] = self._resumir_soporte(lk, "salida")
            soportes[tramo_in] = self._resumir_soporte(lk, "entrada")
            demoras[enlace] = {
                lugar: {clave: _stats_lista(lk.muestras[clave]) for clave in claves}
                for lugar, claves in DEMORAS.items()
            } | {
                "despachos_diferidos_ventana": {
                    motivo: lk.ventana[motivo] for motivo in DESPACHOS_DIFERIDOS
                }
            }
            inter[enlace] = self._resumir_medio(lk, "inter")
            for tramo, medio, n in zip(
                (tramo_out, tramo_in),
                ("acopio", "reparto"),
                self.n_medios_local[2 * lk.g : 2 * lk.g + 2],
                strict=True,
            ):
                locales[tramo] = self._resumir_medio(lk, medio, n)
            retornos[enlace] = {
                f"{clave}_{ambito}": getattr(lk, ambito)[clave]
                for clave in RETORNOS
                for ambito in ("serie", "ventana")
            }
            cunas[enlace] = {
                "orig_vacias": lk.orig_vacias,
                "dest_vacias": lk.dest_vacias,
                "base_vacias": lk.base_vacias,
                "total": lk.orig_vacias + lk.dest_vacias + lk.base_vacias,
            }

        resultado = {
            "configuracion": {
                "layout_id": self.geometria["layout_id"],
                "parque": self.geometria["parque_total"],
                "centros": list(self.geometria["centros"]),
                "piezas_serie": self.piezas,
                "ventana": list(self.ventana),
                "cap_soporte_local": self.cap_local,
                "medios_locales": list(self.n_medios_local),
                "medios_inter_esperas": [1, 1],
                "operarios_directos": self.n_operarios,
                "velocidad_m_s": self.velocidad,
                "t_pieza_local_s": self.t_pieza,
            },
            "caudal_y_wip": {
                "entradas": self.entradas_med,
                "salidas": len(salidas),
                "deficit": max(0, variacion_wip),
                "variacion_wip": variacion_wip,
                "salidas_por_bloque_1000": bloques,
                "wip_cortes_1000": {str(k): v for k, v in self.wip_cortes.items()},
                "wip_medio": _r3(self.wip_area_s / self.dur_win),
                "wip_min": int(self.wip_min),
                "wip_max": int(self.wip_max),
                "cola_entrada": {
                    "inicio_ventana": self.cola_cortes[inicio],
                    "fin_ventana": self.cola_cortes[cierre],
                    "media_ventana": _r3(self.cola_area_s / self.dur_win),
                    "pico_ventana": self.cola_pico_ventana,
                    "pico_serie": self.cola_pico,
                },
                "vaciado_s": _r3(self.ahora),
            },
            "grupos_cnc": self._resumir_grupos_cnc(n_win),
            "atencion_directa": self._resumir_atencion(n_win),
            "demoras_manutencion": demoras,
            "ocupacion_esperas_y_soportes": {
                "esperas": esperas,
                "soportes_locales": soportes,
            },
            "medios_manutencion": {"inter_esperas": inter, "reparto_local": locales},
            "retornos_vacias": retornos,
            "balance_vaciado": {
                "piezas_admitidas": self.admitidas,
                "piezas_terminadas": self.procesadas[2],
                "piezas_remanentes": self.admitidas - self.procesadas[2],
                "cunas_por_enlace_final": cunas,
                "limites_plazas_respetados": all(
                    lk.picos.cabe()
                    and max(lk.pico_cnc_salida, lk.pico_cnc_entrada) <= self.cap_local
                    for lk in self.enlaces
                ),
            },
        }
        if self.registrar_salidas:
            resultado["instantes_salida_s"] = self.instantes_salida
        return resultado


def simular_reparto_local(
    geometria: dict, referencia: dict, fases_cul01: dict, **opciones
) -> dict:
    """Ejecuta una corrida completa del reparto local en CUL-01 y resume sus métricas."""
    return _SimuladorRepartoLocal(
        geometria, referencia, fases_cul01, **opciones
    ).correr()


def _cargar_fases_cul01(referencia: dict) -> dict:
    """Extrae y valida desde SQLite las fases ordenadas activas de CUL-01."""
    fases = adaptar_fases(leer_catalogo(), referencia["rutas"])
    ids = [paso.suboperaciones[0].id for paso in referencia["rutas"]["CUL"][1:4]]
    return {sid: fases[sid] for sid in ids}


def _especificacion_parametros() -> dict:
    """Documenta el origen, clasificación y reglas operativas del reparto local."""
    return {
        "datos_y_referencias_vigentes": {
            "ciclos_y_reglajes_cul01": {
                "clase": "dato_registrado_y_hipotesis_diseno_heredada",
                "fuente": f"{RUTA_CULATA_PATH}#/operaciones/1..6 + {RECUENTO_PATH}#/preparaciones_culata_hipotesis",
                "detalle": "Mecanizado (dato_registrado) y tramos/reglajes (hipotesis_diseno): CUL-BRUTO 410,708 s + prep 900 s/20; CUL-A 1090,726 s + prep 900 s/20; CUL-CIERRES 1033,440 s + prep 1200 s/20; contador de lote por grupo de amarre heredado de simulacion_determinista.py.",
            },
            "fases_atencion_directa": {
                "clase": "hipotesis_diseno_y_catalogo_vigente",
                "fuente": f"{FASES_PATH}#/operaciones/1..6",
                "detalle": "Carga y amarre 45 s, controles reservados íntegros por operación (90 s en CUL-BRUTO, 270 s en CUL-A, 360 s en CUL-CIERRES) y desamarre/descarga 45 s al final del amarre; tramos automáticos liberan operario.",
            },
            "dotacion_comun_cul01": {
                "clase": "referencia_verificada",
                "fuente": f"{PERSONAL_ESTOCASTICO_PATH}#/perfiles/dedicado_96 + docs/dimensionado-plantilla.md",
                "detalle": "26 operarios directos en grupo común habilitado en los tres amarres con desplazamiento nulo al operar contra soporte local.",
            },
            "geometria_enlaces_esp_y_base": {
                "clase": "referencia_verificada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45",
                "detalle": "I-45 y U-45 con los mismos pasillos, 4 esperas ESP-CUL-* de 3+1 plazas (4 cunas máx.), BASE-MAN-CUL, 8 cunas/enlace (16 totales) de 4 piezas y 2 pares dedicados inter-esperas a 1,5 m/s. Sensibilidad de 44 en CUL-A: CUL-A-D2_0_0 en I-45 y extremo este CUL-A-S_4_0 en U-45 (con sensibilidad de extremo oeste CUL-A-S_0_0).",
            },
            "criterio_soporte_local_8x8": {
                "clase": "referencia_verificada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45/frontera_atencion_operario_y_acopio_local",
                "detalle": "Cuna/soporte local en cada módulo 8×8 m (<= 1 m del puesto frente a 8–86 m por pasillo; INSST Guía MMC 2024 y RD 487/1997 para 14,2–15,6 kg/culata).",
            },
            "maniobras_cuna_en_suelo": {
                "clase": "referencia_verificada_y_hipotesis_conservada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45/decisiones_operativas_cerradas",
                "detalle": "15 s recogida llena / 15 s entrega llena (REF-FREE-LOGISTICS en suelo); 10 s recogida vacía / 10 s depósito vacía (hipótesis conservada de encaje-espacial-iu.json); +20 s en reposición desde base; velocidad 1,5 m/s bajo techo INSST NTP 714 <= 10 km/h.",
            },
        },
        "hipotesis_de_estudio_reparto_local": {
            "capacidad_soporte_local": {
                "clase": "hipotesis_de_estudio",
                "valor": CAP_SOPORTE_LOCAL,
                "unidad": "piezas_por_soporte",
                "justificacion": "2 piezas por soporte (~0,7×0,6 m = 0,42 m² dentro de la banda frontal de 2,0 m del módulo 8×8 m): soporte de salida en CUL-BRUTO, soportes de entrada y salida en CUL-A, soporte de entrada en CUL-CIERRES. Contraste de sensibilidad con capacidad 1.",
            },
            "dotacion_medios_locales": {
                "clase": "hipotesis_de_estudio",
                "valor": list(MEDIOS_LOCALES_BASE),
                "unidad": "pares_medio_conductor_por_interfaz",
                "justificacion": "4 pares dedicados locales (1 por interfaz: B->ESP-B-OUT, ESP-A-IN->A, A->ESP-A-OUT, ESP-C-IN->C), que junto a los 2 pares inter-esperas suman 6 pares en CUL-01. Sensibilidades (1, 2, 2, 1) en CUL-A y (1, 1, 1, 2) en CUL-CIERRES incluidas.",
            },
            "tiempo_transferencia_pieza_local": {
                "clase": "hipotesis_de_estudio",
                "valor": T_PIEZA_LOCAL_S,
                "unidad": "s_por_pieza",
                "justificacion": "15 s de manipulación asistida pieza a pieza entre carro/cuna de 4 piezas y soporte local frente al módulo 8×8 m (alineado con 15 s por maniobra en suelo; una cuna de 4 piezas suma 60 s en paradas frente a 45 s de carga/descarga de CNC).",
            },
            "metrica_distancia_e_itinerario": {
                "clase": "hipotesis_de_estudio",
                "valor": "puerto_fijo_por_modulo_y_tsp_exacto",
                "justificacion": "Cada módulo 8×8 m y cada espera opera a través de un único puerto frontal fijo sobre su pasillo vehicular óptimo hacia su espera de servicio (peso semiancho_pasillo hasta el borde), evitando cruzar módulos de esquina entre caras; recorrido multiparada exacto (TSP <= 4 paradas) minimizando distancia borde-a-borde y conservando el orden de prioridad del despacho en empates exactos.",
            },
        },
        "reglas_operativas": {
            "entrada_cul_bruto": "Asignación a la CNC libre con mayor tiempo ocioso (desempate por índice espacial).",
            "inicio_cnc_aguas_abajo": "Al quedar libre con in_buf > 0, la CNC toma 1 pieza de su soporte de entrada (liberando esa plaza inmediatamente para admitir la pieza en la máquina antes de reglaje o espera de operario) y solicita operario FCFS.",
            "liberacion_maquina": "Al finalizar desamarre_y_descarga, CUL-CIERRES descarga libre; CUL-BRUTO y CUL-A transfieren al soporte de salida si out_buf < cap_soporte_local, o quedan BLOQUEADA reteniendo máquina hasta que el recolector retire una pieza.",
            "acopio_local": "Despacho con >= 4 piezas no reservadas (o remanente al vaciado incluso con CNC BLOQUEADA), hueco en ESP-OUT (< 3) y cuna vacía en ESP-OUT o en BASE-MAN-CUL. Prioridad pieza a pieza: CNC BLOQUEADA en cabecera primero y FIFO global estricto por instante de disponibilidad; espera_despacho_s mide desde t_4 = max(ts lote) hasta el despacho.",
            "enlace_entre_esperas": "Misma política cerrada 3+1 de simular_cunas_cerradas (retorno independiente solo si orig_vacias == 0, más rescate de emergencia si una cuna de 0 piezas retenida bloquea ESP-IN lleno a 3 o al vaciado final); cuando ESP-OUT está lleno, la cuna vacía pasa a BASE-MAN-CUL tras recorrer el retorno hasta base (+t_ret_o).",
            "reparto_local": "Despacho con cuna llena en ESP-IN y >= qty huecos en soportes de entrada. Prioridad: CNC LIBRE vacía primero, luego menor ocupación y menor fin estimado al arranque, 1 pieza por máquina antes de segunda pasada. La cuna ocupa plaza en ESP-IN durante los 15 s de toma; al volver vacía, reserva y deposita en 10 s si ESP-IN < 4 o desvía directo a BASE-MAN-CUL.",
        },
    }


def calcular() -> dict:
    """Ejecuta referencia entre esperas, 4 casos principales y sensibilidades de reparto local."""
    encaje = ad.load(ROOT / ENCAJE_PATH)
    referencia = det.construir_referencia()
    fases_cul01 = _cargar_fases_cul01(referencia)
    geometrias = {
        f"{lid}_{44 if p44 else 45}": extraer_geometria_local(
            lid, parque_49=p44, encaje=encaje
        )
        for lid in ("I-45", "U-45")
        for p44 in (False, True)
    }
    casos = tuple(geometrias)
    geometrias["U-45_44_oeste"] = extraer_geometria_local(
        "U-45", parque_49=True, encaje=encaje, drop_override=("CUL-A-S_0_0",)
    )

    def simular(claves=casos, *, comprobar: bool = False, **opciones) -> dict:
        """Simula cada geometría indicada con las mismas opciones."""
        return {
            clave: simular_reparto_local(
                geometrias[clave],
                referencia,
                fases_cul01,
                comprobar=comprobar,
                **opciones,
            )
            for clave in claves
        }

    return {
        "estado": "contraste_reparto_local_culata_sin_averias_verificado",
        "alcance": (
            "Ensayo aislado determinista de CUL-01 (CUL-BRUTO -> CUL-A -> CUL-CIERRES con descarga libre), "
            f"9.000 llegadas al takt nominal de {referencia['intervalo_s']:.6f} s y medida en [1.000, 8.000), comparando 44 (8+18+18) "
            "y 45 (8+19+18) centros en I-45 y U-45 con reparto local, soportes finitos, 26 operarios en grupo común "
            "y retorno cerrado de cunas vacías. Excluye averías, sensibilidad +10 s en CUL-A, resto de la planta y nómina."
        ),
        "programa_ensayo": {
            "intervalo_nominal_s": referencia["intervalo_s"],
            "cadencia_objetivo_piezas_h_nominal": round(
                3600.0 / referencia["intervalo_s"], 6
            ),
            "piezas_serie": PIEZAS_SERIE,
            "ventana_medida": list(VENTANA_DEFECTO),
            "objetivo_salidas_ventana": VENTANA_DEFECTO[1] - VENTANA_DEFECTO[0],
        },
        "especificacion_reparto_local": _especificacion_parametros(),
        "geometria_modulos_y_distancias": {
            clave: {
                "layout_id": geom["layout_id"],
                "parque": geom["parque_total"],
                "centros": list(geom["centros"]),
                "slots_retirados_49": geom["slots_retirados_49"],
                "slots_comunes_cul_a": geom["slots_comunes_cul_a"],
                "resumen_distancias_locales_m": geom["resumen_distancias_locales_m"],
            }
            for clave, geom in geometrias.items()
        },
        "referencia_entre_esperas": recuperar_referencia_entre_esperas(encaje),
        "casos_reparto_local": simular(comprobar=True),
        "sensibilidades_diagnosticas": {
            "personal_ilimitado": simular(n_operarios=None),
            "soporte_local_1_pieza": simular(cap_soporte_local=1),
            "dotacion_local_cul_a_2_pares": simular(n_medios_local=(1, 2, 2, 1)),
            "dotacion_local_cul_cierres_2_pares": simular(n_medios_local=(1, 1, 1, 2)),
            "poda_u45_44_extremo_oeste": simular(("U-45_44_oeste",)),
            "estabilidad_36000_entradas": simular(**SERIE_LARGA),
            "estabilidad_36000_u45_cul_cierres_2_pares": simular(
                ("U-45_45", "U-45_44"), n_medios_local=(1, 1, 1, 2), **SERIE_LARGA
            ),
        },
        "limites_abiertos": [
            "No incluye averías ni medición de retorno de ritmo / absorción de atraso tras fallo (corrida de referencia previa a esa fase).",
            "No ejecuta la sensibilidad de +10 s/entrada en CUL-A con reparto local ni el caso de 1 par compartido inter-esperas en I-45.",
            "El reglaje sigue el contador por grupo de simulacion_determinista.py.",
            "La capacidad de soporte local (2 piezas), 15 s/pieza en parada de reparto/acopio, 4 pares locales dedicados y el acceso frontal único por módulo 8×8 m son hipótesis de estudio sujetas a detalle de útil y oferta OEM.",
            "No sustituye la nómina oficial de dimensionado-plantilla.md; no edita TFG_Memoria/*.tex.",
        ],
    }


def main() -> None:
    """Ejecuta la simulación de reparto local, guarda el resultado en SQLite e imprime resumen."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=ROOT / DESTINO)
    args = parser.parse_args()

    resultado = calcular()
    ad.save(
        args.salida,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )

    print("Referencia entre esperas (v=1,5 m/s, 8 cunas/enlace, 3+1 plazas):")
    for clave, r in resultado["referencia_entre_esperas"].items():
        print(
            f"  {clave}: salidas={r['salidas']} dWIP={r['variacion_wip']:+d} "
            f"bloq={r['bloqueo_s_por_entrada']} vac_ind={r['viajes_vacia_independiente_ventana']}"
        )

    print(
        "\nCuatro casos con reparto local (cap=2, medios loc=(1,1,1,1), 26 operarios):"
    )
    for clave, r in resultado["casos_reparto_local"].items():
        cw = r["caudal_y_wip"]
        bloq, hamb, pers = (
            [grupo[f"{causa}_s_por_entrada"] for grupo in r["grupos_cnc"].values()]
            for causa in ("bloqueo", "hambre", "espera_personal")
        )
        u_int, u_loc = (
            [m["utilizacion_ventana_pct"] for m in medios.values()]
            for medios in r["medios_manutencion"].values()
        )
        print(
            f"  {clave:8s} | sal={cw['salidas']} dWIP={cw['variacion_wip']:+d} colaPk={cw['cola_entrada']['pico_ventana']} "
            f"| bloq={bloq} hamb={hamb} pers={pers} | u_int={u_int} u_loc={u_loc}"
        )


if __name__ == "__main__":
    main()
