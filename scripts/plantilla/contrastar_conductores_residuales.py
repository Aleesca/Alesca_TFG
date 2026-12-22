"""Compara dos y tres conductores residuales por turno sobre la jornada de muelles.

Reutiliza el DES de `dimensionar_muelles_des_u45.py` (camiones, playa, muelles,
pausas y servicios auxiliares) y añade la espera de cada servicio auxiliar.
Publica `data/fabricacion/resultados/conductores-residuales-u45.json`.
"""

from __future__ import annotations

from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import almacen_datos as datos
import dimensionar_muelles_des_u45 as muelles
import ensayar_personal_ciguenal_u45 as personal

DESTINO = "data/fabricacion/resultados/conductores-residuales-u45.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"

CONDUCTORES = (2, 3)
MUELLES_POR_FLUJO = 2
# Carga a demanda por encima de la bolsa: cuarentenas e incidencias sin frecuencia
# conocida. Sensibilidad en minutos por jornada, sin valor adoptado.
EXTRA_MIN_DIA = (180.0, 360.0)

ESTRES = muelles.ESCENARIOS[-1].id
UMBRAL_USO_PCT = 80.0
CARGA_BASE = "con_bolsa_1500_h"
CITA_BASE = "intercambio_1a1"
# Sensibilidades de la cita: inspección orientativa de cada vacío y camión lleno en una recuperación.
INSPECCION_S_BASTIDOR = 15.0
BASTIDORES_RECUPERACION = 26

METRICAS_CAMION = (
    "espera_operario_media_min",
    "espera_elegible_media_min",
    "espera_elegible_p95_min",
    "pct_camiones_desviados_externo",
    "utilizacion_operarios_con_pausas_pct",
)


class _ColaMedida(deque):
    """Cola de servicios auxiliares que anota lo que espera cada uno."""

    def __init__(self, sim) -> None:
        super().__init__()
        self.sim = sim
        self.llegadas: deque[float] = deque()
        self.esperas_min: list[float] = []

    def append(self, duracion_min: float) -> None:
        super().append(duracion_min)
        self.llegadas.append(self.sim.ultimo_t)

    def popleft(self) -> float:
        llegada = self.llegadas.popleft()
        if llegada >= self.sim.t_inicio_med:
            self.esperas_min.append(self.sim.ultimo_t - llegada)
        return super().popleft()


def cargas_auxiliares(carga: dict) -> dict[str, float]:
    """Minutos por jornada de servicios sin camión en cada variante."""
    residuos = carga["residuos_cuantificados_min_por_jornada"]
    con_bolsa = carga["carga_auxiliar_planta_min_por_jornada"]
    return {
        "medida_sin_bolsa": residuos,
        CARGA_BASE: con_bolsa,
    } | {f"con_bolsa_y_{extra:g}_min_extra": con_bolsa + extra for extra in EXTRA_MIN_DIA}


def citas_min() -> dict[str, dict[str, float]]:
    """Minutos de manipulación por cita, además de los adoptados en el DES de muelles."""
    base = muelles.MANIP_MIN
    en_rampa = (
        muelles.BASTIDORES_CITA * (muelles.DESCARGA_S_BASTIDOR + muelles.CARGA_S_BASTIDOR) / 60.0
    )
    inspeccion = muelles.BASTIDORES_CITA * INSPECCION_S_BASTIDOR / 60.0
    return {
        CITA_BASE: base,
        "supuesta_55_45_min": muelles.MANIP_CITA_SUPUESTA_MIN,
        "acopio_en_la_rampa": dict.fromkeys(base, en_rampa),
        "con_inspeccion": base | {"IN": base["IN"] + inspeccion},
        "recuperacion_26_bastidores": base
        | {"IN": base["IN"] * BASTIDORES_RECUPERACION / muelles.BASTIDORES_CITA},
    }


def variantes(carga: dict) -> dict[str, tuple[dict[str, float], float]]:
    """Cita y minutos auxiliares de cada variante: cambia una de las dos cosas respecto a la base."""
    auxiliares = cargas_auxiliares(carga)
    citas = citas_min()
    return {k: (v, auxiliares[CARGA_BASE]) for k, v in citas.items()} | {
        k: (citas[CITA_BASE], v) for k, v in auxiliares.items() if k != CARGA_BASE
    }


def simular(
    camiones: list,
    conductores: int,
    carga: dict,
    aux_min_dia: float,
    *,
    dias_warmup: int,
    dias_medicion: int,
    averia: dict | None = None,
) -> dict:
    """Una réplica: métricas de camión y esperas de los servicios auxiliares."""
    sim = muelles._SimuladorMuelles(
        [muelles.Camion(**c.__dict__) for c in camiones],
        n_in=MUELLES_POR_FLUJO,
        n_out=MUELLES_POR_FLUJO,
        n_operarios=conductores,
        carga_out_por_camion_min=carga["s01_s02_min_por_lote_camion_out"],
        carga_aux_planta_dia_min=aux_min_dia,
        lotes_aux_dia=carga["lotes_auxiliares_planta_por_jornada"],
        carga_almacen_min=0.0,
        plazas_espera=muelles.PLAZAS_ESPERA_SENS,
        reintento_externo_min=muelles.REINTENTO_EXTERNO_MIN,
        dias_warmup=dias_warmup,
        dias_medicion=dias_medicion,
        averia_puntual=None,
        incluir_pausas=True,
        **(averia or {"mttf_muelle_min": None, "mttr_muelle_min": 0.0, "cv_mttr": 0.0, "rng_averia": None}),
    )
    cola = _ColaMedida(sim)
    sim.cola_almacen = cola
    res = sim.ejecutar()
    esperas = np.array(cola.esperas_min or [0.0])
    return {k: res[k] for k in METRICAS_CAMION} | {
        "servicios_auxiliares": len(cola.esperas_min),
        "espera_auxiliar_media_min": float(esperas.mean()),
        "espera_auxiliar_p95_min": float(np.percentile(esperas, 95)),
        "espera_auxiliar_max_min": float(esperas.max()),
    }


def _replica(tarea: tuple) -> tuple[str, dict]:
    """Ejecuta todas las variantes con los mismos camiones y averías."""
    esc, semilla, carga, dias_warmup, dias_medicion = tarea
    s_lleg, s_serv, s_man, s_av = semilla.spawn(4)
    salida = {}
    for variante, (cita, aux_min) in variantes(carga).items():
        camiones = muelles.generar_camiones_campana(
            esc,
            dias_warmup + dias_medicion,
            np.random.default_rng(s_lleg),
            np.random.default_rng(s_serv),
            np.random.default_rng(s_man),
            cita,
        )
        for n in CONDUCTORES:
            salida[variante, n] = simular(
                camiones,
                n,
                carga,
                aux_min,
                dias_warmup=dias_warmup,
                dias_medicion=dias_medicion,
                averia={
                    "mttf_muelle_min": esc.mttf_muelle_min,
                    "mttr_muelle_min": esc.mttr_muelle_min,
                    "cv_mttr": esc.cv_mttr,
                    "rng_averia": np.random.default_rng(s_av),
                },
            )
    return esc.id, salida


def _agregar(filas: list[dict]) -> dict:
    """Media de las réplicas; para los máximos, el peor de todas."""
    return {
        clave: round(
            max(f[clave] for f in filas)
            if clave.endswith("_max_min")
            else sum(f[clave] for f in filas) / len(filas),
            2,
        )
        for clave in filas[0]
    }


def calcular(
    replicas: int = muelles.REPLICAS_BASE,
    dias_warmup: int = muelles.DIAS_WARMUP,
    dias_medicion: int = muelles.DIAS_MEDICION,
    procesos: int = 8,
) -> dict:
    """Contrasta 2 y 3 conductores en los cuatro escenarios de muelle."""
    carga = muelles.leer_entradas_repositorio()["carga_residual_agv"]
    hijos = np.random.SeedSequence(muelles.SEMILLA).spawn(len(muelles.ESCENARIOS))
    tareas = [
        (esc, semilla, carga, dias_warmup, dias_medicion)
        for esc, hijo in zip(muelles.ESCENARIOS, hijos, strict=True)
        for semilla in hijo.spawn(replicas)
    ]
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        salidas = list(pool.map(_replica, tareas))

    escenarios = {}
    for esc in muelles.ESCENARIOS:
        filas = [s for eid, s in salidas if eid == esc.id]
        escenarios[esc.id] = {
            variante: {
                f"{n}_conductores": _agregar([f[variante, n] for f in filas])
                for n in CONDUCTORES
            }
            for variante in variantes(carga)
        }

    tercero = datos.load(COSTES_LABORAL)["sensibilidades"][
        "7_intralogistica_residual_3_conductores"
    ]
    uso_s4 = {
        cita: {n: escenarios[ESTRES][cita][n]["utilizacion_operarios_con_pausas_pct"] for n in escenarios[ESTRES][cita]}
        for cita in citas_min()
    }
    return {
        "horizonte": {"replicas": replicas, "dias_warmup": dias_warmup, "dias_medicion": dias_medicion},
        "carga_auxiliar_min_dia": {k: round(v, 2) for k, v in cargas_auxiliares(carga).items()},
        "bolsa_consumibles_incidencias_h_anuales": carga[
            "reserva_w03b_consumibles_incidencias_horas_anuales"
        ],
        "escenarios": escenarios,
        "tercer_conductor": {
            "delta_personas_nomina": tercero["delta_central_personas"],
            "delta_eur_ano": tercero["delta_central_eur_ano"],
        },
        "citas_manipulacion_min": {k: {f: round(m, 2) for f, m in v.items()} for k, v in citas_min().items()},
        "decision": {
            "umbral_uso_pct": UMBRAL_USO_PCT,
            "uso_s4_pct": uso_s4,
            "conductores_turno": next(
                n for n in CONDUCTORES if uso_s4[CITA_BASE][f"{n}_conductores"] <= UMBRAL_USO_PCT
            ),
        },
        "alcance": (
            "Muelles 2 IN + 2 OUT con intercambio 1:1, S-01/S-02 en OUT, residuos y bolsa de consumibles e incidencias en "
            "24 lotes diarios, con pausas. Las cuarentenas no tienen frecuencia: la carga extra es una "
            "sensibilidad. No simula recorridos, cruces ni equipos."
        ),
    }


def main() -> None:
    """Publica la comparación en SQLite y resume el escenario combinado."""
    personal._fijar_nucleos()
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    for variante, por_n in res["escenarios"][ESTRES].items():
        for n, m in por_n.items():
            print(
                f"S4 {variante} {n}: uso {m['utilizacion_operarios_con_pausas_pct']}% | "
                f"camión p95 {m['espera_elegible_p95_min']} min, desvíos {m['pct_camiones_desviados_externo']} % | "
                f"auxiliar p95 {m['espera_auxiliar_p95_min']} min"
            )


if __name__ == "__main__":
    main()
