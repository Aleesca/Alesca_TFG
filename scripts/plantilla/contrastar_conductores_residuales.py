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

DESTINO = "data/fabricacion/resultados/conductores-residuales-u45.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"

CONDUCTORES = (2, 3)
MUELLES_POR_FLUJO = 2
# Carga a demanda por encima de la bolsa: cuarentenas e incidencias sin frecuencia
# conocida. Sensibilidad en minutos por jornada, sin valor adoptado.
EXTRA_MIN_DIA = (180.0, 360.0)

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
        "con_bolsa_1500_h": con_bolsa,
    } | {f"con_bolsa_y_{extra:g}_min_extra": con_bolsa + extra for extra in EXTRA_MIN_DIA}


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
        carga_s01_por_camion_min=carga["s01_min_por_lote_camion_out"],
        carga_s02_por_camion_min=carga["s02_min_por_lote_camion_in"],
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
    camiones = muelles.generar_camiones_campana(
        esc,
        dias_warmup + dias_medicion,
        np.random.default_rng(s_lleg),
        np.random.default_rng(s_serv),
        np.random.default_rng(s_man),
    )
    salida = {}
    for variante, aux_min in cargas_auxiliares(carga).items():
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
    procesos: int = 4,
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
            for variante in cargas_auxiliares(carga)
        }

    tercero = datos.load(COSTES_LABORAL)["sensibilidades"][
        "7_intralogistica_residual_3_conductores"
    ]
    s4_base = escenarios["S4_estres_combinado"]["con_bolsa_1500_h"]
    s4_360 = escenarios["S4_estres_combinado"]["con_bolsa_y_360_min_extra"]
    criterio_decision = {
        "dotacion_base_adoptada_turno": 2,
        "parametro_alternativo_sensibilidad_turno": 3,
        "coste_adicional_central_eur_ano": tercero["delta_central_eur_ano"],
        "delta_personas_nomina_base": tercero["delta_central_personas"],
        "delta_personas_nomina_con_absentismo_7_71pct": 4,
        "comparativa_s4_con_bolsa_1500_h": {
            "2_conductores": {
                "uso_pct": s4_base["2_conductores"]["utilizacion_operarios_con_pausas_pct"],
                "camion_p95_min": s4_base["2_conductores"]["espera_elegible_p95_min"],
                "desviados_externo_pct": s4_base["2_conductores"]["pct_camiones_desviados_externo"],
                "auxiliar_p95_min": s4_base["2_conductores"]["espera_auxiliar_p95_min"],
            },
            "3_conductores": {
                "uso_pct": s4_base["3_conductores"]["utilizacion_operarios_con_pausas_pct"],
                "camion_p95_min": s4_base["3_conductores"]["espera_elegible_p95_min"],
                "desviados_externo_pct": s4_base["3_conductores"]["pct_camiones_desviados_externo"],
                "auxiliar_p95_min": s4_base["3_conductores"]["espera_auxiliar_p95_min"],
            },
        },
        "comparativa_s4_con_360_min_cuarentena": {
            "2_conductores": {
                "uso_pct": s4_360["2_conductores"]["utilizacion_operarios_con_pausas_pct"],
                "auxiliar_p95_min": s4_360["2_conductores"]["espera_auxiliar_p95_min"],
            },
            "3_conductores": {
                "uso_pct": s4_360["3_conductores"]["utilizacion_operarios_con_pausas_pct"],
                "auxiliar_p95_min": s4_360["3_conductores"]["espera_auxiliar_p95_min"],
            },
        },
        "regla_parametrizada_cierre": (
            "Mantener 2 conductores/turno mientras los muelles no desvíen camiones (0 %) y la "
            "respuesta auxiliar en estrés (p95 = 42,97 min) sea admisible. Activar el parámetro "
            "manutencion=3 (+87.992,10 €/año; 292 o 313 personas totales) si el cierre de simulación "
            "o la frecuencia real de cuarentenas exige respuesta auxiliar p95 < 10 min o eleva la "
            "ocupación por encima del 80 %."
        ),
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
        "criterio_decision": criterio_decision,
        "alcance": (
            "Muelles 2 IN + 2 OUT, vacíos S-01/S-02, residuos y bolsa de consumibles e incidencias en "
            "24 lotes diarios, con pausas. Las cuarentenas no tienen frecuencia: la carga extra es una "
            "sensibilidad. No simula recorridos, cruces ni equipos."
        ),
    }


def main() -> None:
    """Publica la comparación en SQLite y resume el escenario combinado."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    for variante, por_n in res["escenarios"]["S4_estres_combinado"].items():
        for n, m in por_n.items():
            print(
                f"S4 {variante} {n}: uso {m['utilizacion_operarios_con_pausas_pct']}% | "
                f"camión espera operario {m['espera_operario_media_min']} min | "
                f"auxiliar p95 {m['espera_auxiliar_p95_min']} min"
            )


if __name__ == "__main__":
    main()
