"""Dimensionado DES estocástico de muelles, playa, cola y dotación en U-45-COM.

Reutiliza las entradas canónicas del almacén SQLite (V300000, calendarios
235/249 días, bastidores de 12 piezas, frentes Oeste de U-45-COM, distancias O-D
y cobertura de 2 operarios/turno de muelles/almacenes) y el generador de citas
de ``comprobar_jornada_muelles_u45.py``.

Precedentes metodológicos (sin transferir parámetros ni tasas numéricas):
- Gattuso y Cassone (2012), doi:10.1016/j.sbspro.2012.09.773: medición y ajuste
  empírico de llegadas, esperas y servicio en plataforma de carga real.
- Neagoe et al. (2021), Mod. Supply Chain Impact of Digital Terminal Appointment
  Systems: puntualidad de citas, citas fallidas, llegadas sin cita y acoplamiento
  con rampa y zona de espera finitas.

Ejecución:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/dimensionar_muelles_des_u45.py
"""

from __future__ import annotations

import argparse
import heapq
import math
import os
import sys
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _sub in ("scripts/infra", "scripts/distribucion_planta", "scripts/simulacion"):
    _ruta = str(ROOT / _sub)
    if _ruta not in sys.path:
        sys.path.insert(0, _ruta)

import almacen_datos as datos  # noqa: E402
from comprobar_jornada_muelles_u45 import JORNADA_MIN, citas_dia  # noqa: E402
from comprobar_maniobras_u45 import (  # noqa: E402
    salidas as maniobras_u45_salidas,
)
from comprobar_maniobras_u45 import (  # noqa: E402
    salidas_cuatro_muelles as maniobras_u45_salidas_cuatro,
)
from simulacion_estocastica.muestreo import duracion  # noqa: E402
from simulacion_estocastica.resultados import estimar  # noqa: E402

DESTINO = ROOT / "data/distribucion-planta/resultados/dimensionado-muelles-des-u45.json"

SEMILLA = 20261209
REPLICAS_BASE = 24
DIAS_WARMUP = 5
DIAS_MEDICION = 235

# Desglose operativo base alineado con comprobar_jornada_muelles_u45.py (55 min IN / 45 min OUT)
SETUP_MUELLE_MIN = 8.0
CIERRE_MUELLE_MIN = 8.0
MANIP_IN_MIN = 39.0
MANIP_OUT_MIN = 29.0
MANIOBRA_PLAYA_MIN = 8.0
VENTANA_ANTICIPADA_MIN = 15.0
REINTENTO_EXTERNO_MIN = 10.0

# Turnos y pausas coherentes con U-45 (3 turnos x 8 h, 1 pausa de 20 min por persona y turno)
TURNO_MIN = 480.0
PAUSA_MIN = 20.0
INICIO_PAUSA_TURNO_MIN = 140.0
SEPARACION_PAUSAS_MIN = 25.0

# Carga auxiliar tripulada residual (lotes periódicos de residuos/consumibles/apoyo)
LOTES_AUXILIARES_PLANTA_DIA = 24

# Geometría física U-45-COM y bastidores
CAPACIDAD_PLAYA_MANIOBRAS = 1
PLAZAS_ESPERA_BASE = 2
PLAZAS_ESPERA_SENS = 4
MODULO_PUERTA_M = 4.0
MARGEN_EXTREMO_3_PUERTAS_M = 2.0
SEPARACION_EJES_CENTRADOS_M = 6.0
MARGEN_EXTREMO_CENTRADO_M = 3.0
M2_BRUTOS_POR_BASTIDOR_PLAYA = 2.2

CONFIGURACIONES_MUELLES = (
    {
        "id": "1IN_1OUT",
        "n_in": 1,
        "n_out": 1,
        "etiqueta": "2 muelles (1 IN + 1 OUT, base previa)",
    },
    {
        "id": "2IN_1OUT",
        "n_in": 2,
        "n_out": 1,
        "etiqueta": "3 muelles (2 IN + 1 OUT, asimétrica)",
    },
    {
        "id": "2IN_2OUT",
        "n_in": 2,
        "n_out": 2,
        "etiqueta": "4 muelles (2 IN + 2 OUT, máx. en fachada 12 m)",
    },
    {
        "id": "3IN_3OUT",
        "n_in": 3,
        "n_out": 3,
        "etiqueta": "6 muelles (3 IN + 3 OUT, requiere 16 m/flujo)",
    },
    {
        "id": "1IN_2OUT",
        "n_in": 1,
        "n_out": 2,
        "etiqueta": "3 muelles (1 IN + 2 OUT, asimétrica)",
    },
)


@dataclass(frozen=True)
class EscenarioDES:
    """Parámetros explícitos de llegadas, servicio, playa, averías y operarios."""

    id: str
    descripcion: str
    sigma_cita_min: float
    prob_retraso_grave: float
    retraso_grave_min: tuple[float, float]
    tasa_sin_cita_dia: float
    cv_servicio: float
    factor_servicio: float
    maniobra_media_min: float
    cv_maniobra: float
    mttf_muelle_min: float | None
    mttr_muelle_min: float
    cv_mttr: float
    n_operarios: int = 2
    dias_expedicion_ano: int = 235
    ventana_anticipada_min: float = VENTANA_ANTICIPADA_MIN


ESCENARIOS = (
    EscenarioDES(
        id="S1_normal",
        descripcion=(
            "Operación normal estocástica con citas programadas (15 IN + 15 OUT/día), "
            "dispersión moderada de llegada y servicio, pausas de turno y microfallos de equipo (A=99,5 %)."
        ),
        sigma_cita_min=12.0,
        prob_retraso_grave=0.0,
        retraso_grave_min=(0.0, 0.0),
        tasa_sin_cita_dia=0.0,
        cv_servicio=0.15,
        factor_servicio=1.0,
        maniobra_media_min=8.0,
        cv_maniobra=0.15,
        mttf_muelle_min=5970.0,
        mttr_muelle_min=30.0,
        cv_mttr=0.25,
    ),
    EscenarioDES(
        id="S2_incidencias_trafico",
        descripcion=(
            "Incidencia operativa de tráfico y llegadas sin cita (precedente Neagoe et al.): "
            "25 % de citas con demora de 30–90 min (racimos), +1,5 camiones/día sin cita y CV servicio=0,25."
        ),
        sigma_cita_min=12.0,
        prob_retraso_grave=0.25,
        retraso_grave_min=(30.0, 90.0),
        tasa_sin_cita_dia=1.5,
        cv_servicio=0.25,
        factor_servicio=1.0,
        maniobra_media_min=8.5,
        cv_maniobra=0.20,
        mttf_muelle_min=5970.0,
        mttr_muelle_min=30.0,
        cv_mttr=0.25,
    ),
    EscenarioDES(
        id="S3_averia_muelle",
        descripcion=(
            "Incidencia técnica en rampa/puerta: tráfico normal (S1) con averías prolongadas "
            "(MTTR=4 h cada 30 días por muelle; A=99,45 %)."
        ),
        sigma_cita_min=12.0,
        prob_retraso_grave=0.0,
        retraso_grave_min=(0.0, 0.0),
        tasa_sin_cita_dia=0.0,
        cv_servicio=0.15,
        factor_servicio=1.0,
        maniobra_media_min=8.0,
        cv_maniobra=0.15,
        mttf_muelle_min=43200.0,
        mttr_muelle_min=240.0,
        cv_mttr=0.30,
    ),
    EscenarioDES(
        id="S4_estres_combinado",
        descripcion=(
            "Estrés combinado: tráfico con retrasos y sin cita (S2), servicio prolongado (+15 %, CV=0,25), "
            "maniobra de 10 min y disponibilidad técnica reducida de muelle (A=98,0 %, MTTR=3 h)."
        ),
        sigma_cita_min=12.0,
        prob_retraso_grave=0.25,
        retraso_grave_min=(30.0, 90.0),
        tasa_sin_cita_dia=1.5,
        cv_servicio=0.25,
        factor_servicio=1.15,
        maniobra_media_min=10.0,
        cv_maniobra=0.20,
        mttf_muelle_min=8820.0,
        mttr_muelle_min=180.0,
        cv_mttr=0.30,
    ),
)


@dataclass
class Camion:
    """Entidad camión con su ciclo completo puerta-cola-playa-muelle-salida."""

    vid: int
    flujo: str
    familia: str
    cita_min: float
    llegada_min: float
    elegible_min: float
    bastidores: int
    es_sin_cita: bool
    t_setup: float
    t_manip: float
    t_cierre: float
    t_man_in: float
    t_man_out: float
    inicio_espera_min: float = 0.0
    entrada_playa_min: float = 0.0
    atraque_min: float = 0.0
    fin_setup_min: float = 0.0
    inicio_manip_min: float = 0.0
    listo_salida_min: float = 0.0
    salida_min: float = 0.0
    muelle_idx: int = -1
    fue_desviado_externo: bool = False
    reintentos_externos: int = 0
    primer_desvio_min: float | None = None
    fin_retencion_externa_min: float | None = None


def leer_entradas_repositorio() -> dict:
    """Lee las entradas canónicas del repositorio desde SQLite."""
    rend = datos.load(ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json")[
        "modelo_estadistico"
    ]
    reserva = datos.load(ROOT / "data/emplazamiento/resultados/reserva-cierre.json")
    alm = datos.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")[
        "politica_entrada_y_retornables"
    ]
    enc = datos.load(ROOT / "data/distribucion-planta/resultados/encaje-comercial.json")
    cob = datos.load(ROOT / "data/fabricacion/resultados/cobertura-turno-u45.json")
    intra = datos.load(
        ROOT / "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
    )

    esc_inter = next(
        e for e in reserva["escenarios"] if e["escenario"] == "ENTREGAS_INTERRUMPIDAS"
    )
    esc_cont = next(
        e for e in reserva["escenarios"] if e["escenario"] == "ENTREGAS_CONTINUADAS"
    )
    u45 = enc["layouts"]["U-45"]
    elems = {e["id"]: e for e in u45["layout"]["elementos"]}
    op_in = elems["SUP-01-07-OP-IN"]
    op_out = elems["SUP-01-07-OP-OUT"]
    fachada = u45["validacion_geometrica"]["fachada_muelles"]

    entradas_fam = int(rend["entradas_planificadas_por_familia"])
    buenas_fam = int(rend["buenas_por_familia"])
    familias = int(rend["familias"])
    pz_bast_in = int(alm["piezas_por_bastidor_preformas"])
    pz_bast_out = int(alm["piezas_por_bastidor_final"])
    bast_in_fam_ano = math.ceil(entradas_fam / pz_bast_in)
    bast_out_fam_ano = math.ceil(buenas_fam / pz_bast_out)
    dias_base = int(esc_inter["jornadas_entrega"])
    dias_cont = int(esc_cont["jornadas_entrega"])

    citas_base = citas_dia()
    citas_dia_in = sum(1 for v in citas_base if v.flujo == "IN")
    citas_dia_out = sum(1 for v in citas_base if v.flujo == "OUT")

    # Carga tripulada residual alineada con intralogistica-automatizada-u45.json:
    # incluye S-01 (ALM-PT -> OP-OUT), S-02 (OP-IN -> ALM-ENT), residuos cuantificados
    # W-01/W-02/W-03A y reserva acotada para W-03B/consumibles/incidencias AGV.
    # Excluye expresamente L-01, L-03A y ciclos 5N ya asignados a flota AGV/AMR.
    flujos_intra = {
        r["id"]: r for r in intra["desglose_cargas_y_flujos_u45"]["flujos_od_medidos"]
    }
    res_out = intra["operacion_tripulada_residual"]["desglose_puestos_base"][
        "conductor_muelle_out_residuos_consumibles_incidencias"
    ]
    s01_h_ano = float(flujos_intra["S-01"]["horas_anuales"])
    s02_h_ano = float(flujos_intra["S-02"]["horas_anuales"])
    w_cuant_h_ano = float(res_out["horas_residuos_cuantificados_w01_w02_w03a"])
    w_cuant_viajes_ano = int(res_out["viajes_residuos_cuantificados"])
    apoyo_est_h_ano = float(res_out["horas_estimadas_w03b_consumibles_incidencias"])

    s01_min_jornada = (s01_h_ano * 60.0) / dias_base
    s02_min_jornada = (s02_h_ano * 60.0) / dias_base
    s01_por_camion_out_min = s01_min_jornada / citas_dia_out
    s02_por_camion_in_min = s02_min_jornada / citas_dia_in
    residuos_cuant_min_jornada = (w_cuant_h_ano * 60.0) / dias_base
    reserva_apoyo_min_jornada = (apoyo_est_h_ano * 60.0) / dias_base
    carga_aux_planta_min_jornada = (
        residuos_cuant_min_jornada + reserva_apoyo_min_jornada
    )
    carga_aux_planta_min_lote = (
        carga_aux_planta_min_jornada / LOTES_AUXILIARES_PLANTA_DIA
    )
    carga_aux_total_min_jornada = (
        s01_min_jornada + s02_min_jornada + carga_aux_planta_min_jornada
    )

    maniobras_sal = maniobras_u45_salidas()
    maniobras_4 = maniobras_u45_salidas_cuatro(hacia_sur=True)
    intralogistica = cob["intralogistica_conciliada"]
    if "servicios_tripulados_residuales" in intralogistica:
        operarios_muelle = intralogistica["servicios_tripulados_residuales"][
            "conductores_residuales_base"
        ]
    else:
        operarios_muelle = intralogistica["servicios_muelles_almacenes_residuos"][
            "muelles_y_almacenes_MP_PT"
        ]

    return {
        "familias": familias,
        "entradas_anuales_por_familia": entradas_fam,
        "buenas_anuales_por_familia": buenas_fam,
        "bastidores_in_por_familia_ano": bast_in_fam_ano,
        "bastidores_out_por_familia_ano": bast_out_fam_ano,
        "dias_base_235": dias_base,
        "dias_sensibilidad_249": dias_cont,
        "bastidores_in_dia_total": familias * math.ceil(bast_in_fam_ano / dias_base),
        "bastidores_out_dia_total": familias * math.ceil(bast_out_fam_ano / dias_base),
        "citas_dia_in": citas_dia_in,
        "citas_dia_out": citas_dia_out,
        "carga_residual_agv": {
            "flujos_excluidos_automatizados": ["L-01", "L-03A", "ciclos_5N"],
            "s01_horas_anuales": round(s01_h_ano, 2),
            "s02_horas_anuales": round(s02_h_ano, 2),
            "s01_min_por_jornada": round(s01_min_jornada, 3),
            "s02_min_por_jornada": round(s02_min_jornada, 3),
            "s01_min_por_lote_camion_out": round(s01_por_camion_out_min, 3),
            "s02_min_por_lote_camion_in": round(s02_por_camion_in_min, 3),
            "residuos_cuantificados_w01_w02_w03a_horas_anuales": round(
                w_cuant_h_ano, 2
            ),
            "residuos_cuantificados_viajes_anuales": w_cuant_viajes_ano,
            "residuos_cuantificados_min_por_jornada": round(
                residuos_cuant_min_jornada, 3
            ),
            "reserva_w03b_consumibles_incidencias_horas_anuales": round(
                apoyo_est_h_ano, 2
            ),
            "reserva_w03b_consumibles_incidencias_min_por_jornada": round(
                reserva_apoyo_min_jornada, 3
            ),
            "carga_auxiliar_planta_min_por_jornada": round(
                carga_aux_planta_min_jornada, 3
            ),
            "lotes_auxiliares_planta_por_jornada": LOTES_AUXILIARES_PLANTA_DIA,
            "carga_auxiliar_planta_min_por_lote": round(
                carga_aux_planta_min_lote, 3
            ),
            "carga_auxiliar_total_min_por_jornada": round(
                carga_aux_total_min_jornada, 3
            ),
        },
        "operarios_muelle_almacen_u45": int(operarios_muelle),
        "total_intralogistica_u45": int(
            cob["intralogistica_conciliada"]["total_conductores_turno_base"]
        ),
        "total_taller_turno_u45": int(
            cob["resumen_plantilla_turno"]["perfil_operativo_recomendado"][
                "total_taller_por_turno"
            ]
        ),
        "capacidad_sup08_turno": 108,
        "op_in_m2": float(op_in["superficie_m2"]),
        "op_out_m2": float(op_out["superficie_m2"]),
        "fachada_op_in_m": float(fachada["OP_IN_fachada_m"]["Oeste"]),
        "fachada_op_out_m": float(fachada["OP_OUT_fachada_m"]["Oeste"]),
        "separacion_trunk_div_w_m": float(elems["TRUNK-DIV-W"]["alto_m"]),
        "fondo_playa_base_m": float(
            u45["contraste_parcela"]["rectangulo_cribado_base"]["banda_oeste_m"]
        )
        - 10.0,
        "fondo_playa_sens_m": float(
            u45["contraste_parcela"]["rectangulo_cribado_sensibilidad_35m_334pl"][
                "banda_oeste_m"
            ]
        )
        - 10.0,
        "profundidad_barrido_salida_m": max(
            v["profundidad_maxima_m"] for v in maniobras_sal.values()
        ),
        "cribado_salidas_cuatro_muelles": {
            "ejes_centrados_separacion_m": SEPARACION_EJES_CENTRADOS_M,
            "margen_extremo_m": MARGEN_EXTREMO_CENTRADO_M,
            "esperas_incluidas_en_cribado": PLAZAS_ESPERA_BASE,
            "profundidad_maxima_m": max(
                v["profundidad_maxima_m"] for v in maniobras_4.values()
            ),
            "area_fuera_patio_max_m2": max(
                v["area_fuera_patio_m2"] for v in maniobras_4.values()
            ),
            "holgura_atracados_min_m": min(
                v["holgura_atracados_min_m"] for v in maniobras_4.values()
            ),
            "holgura_esperas_min_m": min(
                v["holgura_esperas_min_m"] for v in maniobras_4.values()
            ),
            "por_puerta": maniobras_4,
        },
        "capacidad_alm_ent_huecos": int(
            enc["programa_comercial"]["alm_ent"]["capacidad_bastidores"]
        ),
        "capacidad_alm_pt_huecos_totales": int(
            enc["programa_comercial"]["alm_pt"]["capacidad_bastidores"]
        ),
        "sha256_fuentes": {
            p: datos.digest(ROOT / p)
            for p in (
                "data/fabricacion/fuentes/rendimiento-produccion.json",
                "data/emplazamiento/resultados/reserva-cierre.json",
                "data/emplazamiento/almacenamiento-preliminar.json",
                "data/distribucion-planta/resultados/encaje-comercial.json",
                "data/fabricacion/resultados/cobertura-turno-u45.json",
                "data/fabricacion/resultados/intralogistica-automatizada-u45.json",
            )
        },
    }


def generar_camiones_campana(
    esc: EscenarioDES,
    dias_totales: int,
    rng_lleg,
    rng_serv,
    rng_man,
) -> list[Camion]:
    """Genera el flujo continuo de camiones con citas, variabilidad y sin-cita."""
    citas_plantilla = citas_dia()
    patron_in = (21, 22, 22, 22, 21)
    patron_out = (21, 21, 22, 22, 21)

    camiones: list[Camion] = []
    vid = 0
    for dia in range(dias_totales):
        base_dia = dia * float(JORNADA_MIN)
        conteo_ola = {"IN": {}, "OUT": {}}
        for viaje in citas_plantilla:
            idx_ola = conteo_ola[viaje.flujo].get(viaje.familia, 0)
            conteo_ola[viaje.flujo][viaje.familia] = idx_ola + 1
            bast = (patron_in if viaje.flujo == "IN" else patron_out)[idx_ola % 5]
            cita_abs = base_dia + float(viaje.cita)

            if esc.prob_retraso_grave > 0.0 and rng_lleg.random() < esc.prob_retraso_grave:
                desv = float(rng_lleg.uniform(*esc.retraso_grave_min))
            elif esc.sigma_cita_min > 0.0:
                desv = float(
                    np.clip(rng_lleg.normal(0.0, esc.sigma_cita_min), -30.0, 45.0)
                )
            else:
                desv = 0.0

            llegada = max(0.0, cita_abs + desv)
            elegible = max(llegada, cita_abs - esc.ventana_anticipada_min)
            t_manip_nom = (
                MANIP_IN_MIN if viaje.flujo == "IN" else MANIP_OUT_MIN
            ) * esc.factor_servicio
            t_setup_nom = SETUP_MUELLE_MIN * esc.factor_servicio
            t_cierre_nom = CIERRE_MUELLE_MIN * esc.factor_servicio

            camiones.append(
                Camion(
                    vid=vid,
                    flujo=viaje.flujo,
                    familia=viaje.familia,
                    cita_min=cita_abs,
                    llegada_min=llegada,
                    elegible_min=elegible,
                    bastidores=bast,
                    es_sin_cita=False,
                    t_setup=duracion(rng_serv, t_setup_nom, esc.cv_servicio),
                    t_manip=duracion(rng_serv, t_manip_nom, esc.cv_servicio),
                    t_cierre=duracion(rng_serv, t_cierre_nom, esc.cv_servicio),
                    t_man_in=max(
                        4.0, duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra)
                    )
                    if esc.cv_maniobra > 0
                    else esc.maniobra_media_min,
                    t_man_out=max(
                        4.0, duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra)
                    )
                    if esc.cv_maniobra > 0
                    else esc.maniobra_media_min,
                )
            )
            vid += 1

        if esc.tasa_sin_cita_dia > 0.0:
            n_extra = int(rng_lleg.poisson(esc.tasa_sin_cita_dia))
            for _ in range(n_extra):
                flujo = "IN" if rng_lleg.random() < 0.5 else "OUT"
                llegada = base_dia + float(rng_lleg.uniform(360.0, 1320.0))
                t_manip_nom = (18.0 if flujo == "IN" else 15.0) * esc.factor_servicio
                camiones.append(
                    Camion(
                        vid=vid,
                        flujo=flujo,
                        familia="AUX",
                        cita_min=llegada,
                        llegada_min=llegada,
                        elegible_min=llegada,
                        bastidores=8,
                        es_sin_cita=True,
                        t_setup=duracion(
                            rng_serv, 6.0 * esc.factor_servicio, esc.cv_servicio
                        ),
                        t_manip=duracion(rng_serv, t_manip_nom, esc.cv_servicio),
                        t_cierre=duracion(
                            rng_serv, 6.0 * esc.factor_servicio, esc.cv_servicio
                        ),
                        t_man_in=max(
                            4.0,
                            duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra),
                        ),
                        t_man_out=max(
                            4.0,
                            duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra),
                        ),
                    )
                )
                vid += 1

    camiones.sort(key=lambda c: (c.llegada_min, c.cita_min, c.vid))
    return camiones


def simular_muelles(
    camiones: list[Camion],
    *,
    n_in: int,
    n_out: int,
    n_operarios: int,
    carga_s01_por_camion_min: float = 0.0,
    carga_s02_por_camion_min: float = 0.0,
    carga_aux_planta_dia_min: float = 0.0,
    lotes_aux_dia: int = LOTES_AUXILIARES_PLANTA_DIA,
    carga_almacen_min: float = 0.0,
    plazas_espera: int | None = PLAZAS_ESPERA_BASE,
    reintento_externo_min: float = REINTENTO_EXTERNO_MIN,
    dias_warmup: int,
    dias_medicion: int,
    mttf_muelle_min: float | None = None,
    mttr_muelle_min: float = 0.0,
    cv_mttr: float = 0.25,
    rng_averia=None,
    averia_puntual: tuple[str, int, float, float] | None = None,
    incluir_pausas: bool = True,
) -> dict:
    """Ejecuta el DES continuo de playa, espera física/externa, muelles y operarios."""
    t_inicio_med = dias_warmup * float(JORNADA_MIN)
    t_fin_med = (dias_warmup + dias_medicion) * float(JORNADA_MIN)

    total_muelles = n_in + n_out
    estado_muelle = ["libre"] * total_muelles
    tiempo_ocupado_muelle = [0.0] * total_muelles
    tiempo_averiado_muelle = [0.0] * total_muelles
    tiempo_cierre_entradas_muelle = [0.0] * total_muelles
    tiempo_bloq_salida_muelle = [0.0] * total_muelles
    averia_pendiente_dur: list[float | None] = [None] * total_muelles
    averia_pendiente_reprogramar: list[bool] = [False] * total_muelles
    ocupacion_muelle_camion: list[Camion | None] = [None] * total_muelles
    averias_diferidas = 0

    detalle_averia_puntual: dict | None = None
    if averia_puntual is not None:
        fl_av, idx_rel, t_av_ini, dur_av = averia_puntual
        m_abs_av = idx_rel if fl_av == "IN" else n_in + idx_rel
        detalle_averia_puntual = {
            "flujo": fl_av,
            "muelle_idx": m_abs_av,
            "t_averia_solicitada_min": t_av_ini,
            "duracion_parada_efectiva_min": dur_av,
            "inicio_cierre_entradas_min": t_av_ini,
            "inicio_parada_efectiva_min": None,
            "fin_parada_efectiva_min": None,
            "duracion_cierre_entradas_min": None,
            "fue_diferida_por_camion_ocupado": False,
        }

    oc_in = 0
    oc_out = 0
    bast_in_act = 0
    bast_out_act = 0

    playa_ocupada = False
    tiempo_playa_ocupada = 0.0

    op_ocupados_muelle = 0
    op_ocupados_s01_s02 = 0
    op_ocupados_aux_planta = 0
    op_en_pausa = 0
    op_pausa_pendiente = 0
    max_op_en_pausa_sim = 0
    tiempo_op_muelle = 0.0
    tiempo_op_s01_s02 = 0.0
    tiempo_op_aux_planta = 0.0
    tiempo_op_pausa = 0.0

    cola_puerta_ids: set[int] = set()
    cola_puerta_in = 0
    cola_puerta_out = 0
    cola_espera: list[Camion] = []
    cola_espera_in = 0
    cola_espera_out = 0
    cola_externa: dict[int, Camion] = {}
    cola_externa_in = 0
    cola_externa_out = 0
    cola_salidas: deque[Camion] = deque()
    cola_ops_muelle: deque[Camion] = deque()
    cola_almacen_tareas: deque[tuple[str, float]] = deque()

    ultimo_t = 0.0
    area_cola_espera = 0.0
    area_cola_fisica = 0.0
    area_demanda_externa = 0.0
    area_cola_elegible = 0.0
    area_cola_in = 0.0
    area_cola_out = 0.0
    hist_cola_elegible: Counter[int] = Counter()
    hist_cola_total: Counter[int] = Counter()
    tiempo_overflow_2 = 0.0
    tiempo_overflow_4 = 0.0
    tiempo_espera_llena = 0.0
    tiempo_demanda_externa = 0.0
    tiempo_espera_in_gt1 = 0.0
    tiempo_espera_out_gt1 = 0.0
    max_cola_total = 0
    max_cola_fisica = 0
    max_demanda_externa = 0
    max_cola_elegible = 0
    max_cola_in = 0
    max_cola_out = 0
    max_muelles_in_sim = 0
    max_muelles_out_sim = 0
    max_bastidores_op_in = 0
    max_bastidores_op_out = 0

    muestras_cola_dia: dict[int, int] = {}
    muestras_cola_elegible_dia: dict[int, int] = {}
    dias_con_desvio_externo: set[int] = set()
    muestras_fin_dia: dict[int, float] = {}
    cola_elegible_0000: dict[int, int] = {}
    cola_fisica_0000: dict[int, int] = {}
    cola_externa_0000: dict[int, int] = {}
    cortes_2300: dict[int, int] = {}

    eventos: list[tuple[float, int, int, str, object]] = []
    seq = 0

    def push(t: float, prio: int, tipo: str, data: object = None) -> None:
        nonlocal seq
        heapq.heappush(eventos, (t, prio, seq, tipo, data))
        seq += 1

    for cam in camiones:
        push(cam.llegada_min, 5, "llegada", cam)

    dias_totales = dias_warmup + dias_medicion
    for d in range(dias_warmup, dias_totales):
        push((d + 1) * float(JORNADA_MIN) - 60.0, 6, "corte_2300", d)
        push((d + 1) * float(JORNADA_MIN), 6, "corte_0000", d)

    if carga_aux_planta_dia_min > 0.0 and lotes_aux_dia > 0:
        dur_lote_aux = carga_aux_planta_dia_min / lotes_aux_dia
        paso_lote = float(JORNADA_MIN) / lotes_aux_dia
        for d in range(dias_totales):
            base_d = d * float(JORNADA_MIN)
            for k in range(lotes_aux_dia):
                t_lote = base_d + (k + 0.5) * paso_lote
                push(t_lote, 3, "lote_auxiliar", dur_lote_aux)

    if incluir_pausas:
        n_turnos = dias_totales * 3 + 2
        for turno in range(n_turnos):
            t_turno = turno * TURNO_MIN
            for op_i in range(n_operarios):
                t_p = t_turno + INICIO_PAUSA_TURNO_MIN + op_i * SEPARACION_PAUSAS_MIN
                if t_p < (dias_totales + 2) * JORNADA_MIN:
                    push(t_p, 3, "inicio_pausa", None)

    if mttf_muelle_min is not None and mttf_muelle_min > 0.0 and rng_averia is not None:
        for m_idx in range(total_muelles):
            t_f = float(rng_averia.exponential(mttf_muelle_min))
            if t_f < (dias_totales + 2) * JORNADA_MIN:
                push(t_f, 3, "fallo_muelle", m_idx)

    if averia_puntual is not None:
        fl_av, idx_rel, t_av_ini, dur_av = averia_puntual
        m_abs = idx_rel if fl_av == "IN" else n_in + idx_rel
        push(t_av_ini, 3, "fallo_muelle_puntual", (m_abs, dur_av))

    def acumular_hasta(t_nuevo: float) -> None:
        nonlocal ultimo_t, area_cola_espera, area_cola_fisica
        nonlocal area_demanda_externa, area_cola_elegible
        nonlocal area_cola_in, area_cola_out
        nonlocal tiempo_overflow_2, tiempo_overflow_4
        nonlocal tiempo_espera_llena, tiempo_demanda_externa
        nonlocal tiempo_espera_in_gt1, tiempo_espera_out_gt1
        nonlocal tiempo_playa_ocupada
        nonlocal tiempo_op_muelle, tiempo_op_s01_s02, tiempo_op_aux_planta, tiempo_op_pausa
        nonlocal max_cola_total, max_cola_fisica, max_demanda_externa
        nonlocal max_cola_elegible, max_cola_in, max_cola_out
        nonlocal max_muelles_in_sim, max_muelles_out_sim
        nonlocal max_bastidores_op_in, max_bastidores_op_out
        nonlocal max_op_en_pausa_sim

        a = max(ultimo_t, t_inicio_med)
        b = min(t_nuevo, t_fin_med)
        if b > a:
            dt = b - a
            n_fis = cola_espera_in + cola_espera_out
            n_ext = cola_externa_in + cola_externa_out
            n_eleg = n_fis + n_ext
            n_esp_in = cola_espera_in + cola_externa_in + cola_puerta_in
            n_esp_out = cola_espera_out + cola_externa_out + cola_puerta_out
            n_esp = n_esp_in + n_esp_out

            area_cola_espera += dt * n_esp
            area_cola_fisica += dt * n_fis
            area_demanda_externa += dt * n_ext
            area_cola_elegible += dt * n_eleg
            area_cola_in += dt * n_esp_in
            area_cola_out += dt * n_esp_out
            hist_cola_elegible[n_eleg] += dt
            hist_cola_total[n_esp] += dt

            if n_esp > PLAZAS_ESPERA_BASE:
                tiempo_overflow_2 += dt
            if n_esp > PLAZAS_ESPERA_SENS:
                tiempo_overflow_4 += dt
            if plazas_espera is not None and n_fis >= plazas_espera:
                tiempo_espera_llena += dt
            if n_ext > 0:
                tiempo_demanda_externa += dt
            if n_esp_in > 1:
                tiempo_espera_in_gt1 += dt
            if n_esp_out > 1:
                tiempo_espera_out_gt1 += dt

            max_cola_total = max(max_cola_total, n_esp)
            max_cola_fisica = max(max_cola_fisica, n_fis)
            max_demanda_externa = max(max_demanda_externa, n_ext)
            max_cola_elegible = max(max_cola_elegible, n_eleg)
            max_cola_in = max(max_cola_in, n_esp_in)
            max_cola_out = max(max_cola_out, n_esp_out)

            if playa_ocupada:
                tiempo_playa_ocupada += dt
            tiempo_op_muelle += dt * op_ocupados_muelle
            tiempo_op_s01_s02 += dt * op_ocupados_s01_s02
            tiempo_op_aux_planta += dt * op_ocupados_aux_planta
            tiempo_op_pausa += dt * op_en_pausa
            max_op_en_pausa_sim = max(max_op_en_pausa_sim, op_en_pausa)

            for m_idx in range(total_muelles):
                st = estado_muelle[m_idx]
                if st == "ocupado":
                    tiempo_ocupado_muelle[m_idx] += dt
                elif st == "averiado":
                    tiempo_averiado_muelle[m_idx] += dt
                if st == "averiado" or averia_pendiente_dur[m_idx] is not None:
                    tiempo_cierre_entradas_muelle[m_idx] += dt

            max_muelles_in_sim = max(max_muelles_in_sim, oc_in)
            max_muelles_out_sim = max(max_muelles_out_sim, oc_out)
            max_bastidores_op_in = max(max_bastidores_op_in, bast_in_act)
            max_bastidores_op_out = max(max_bastidores_op_out, bast_out_act)

            d_act = int(a // JORNADA_MIN)
            if n_esp > muestras_cola_dia.get(d_act, 0):
                muestras_cola_dia[d_act] = n_esp
            if n_eleg > muestras_cola_elegible_dia.get(d_act, 0):
                muestras_cola_elegible_dia[d_act] = n_eleg

        ultimo_t = t_nuevo

    def despachar_operarios(t: float) -> None:
        nonlocal op_ocupados_muelle, op_ocupados_s01_s02, op_ocupados_aux_planta
        nonlocal op_en_pausa, op_pausa_pendiente, max_op_en_pausa_sim
        max_pausas_simultaneas = 1
        while (
            op_ocupados_muelle
            + op_ocupados_s01_s02
            + op_ocupados_aux_planta
            + op_en_pausa
            < n_operarios
        ):
            if cola_ops_muelle:
                cam = cola_ops_muelle.popleft()
                op_ocupados_muelle += 1
                cam.inicio_manip_min = t
                push(t + cam.t_manip, 1, "fin_manip", cam)
            elif op_pausa_pendiente > 0 and op_en_pausa < max_pausas_simultaneas:
                op_pausa_pendiente -= 1
                op_en_pausa += 1
                if t_inicio_med <= t < t_fin_med:
                    max_op_en_pausa_sim = max(max_op_en_pausa_sim, op_en_pausa)
                push(t + PAUSA_MIN, 1, "fin_pausa", None)
            elif cola_almacen_tareas:
                tipo_aux, dur_alm = cola_almacen_tareas.popleft()
                if tipo_aux == "s01_s02":
                    op_ocupados_s01_s02 += 1
                else:
                    op_ocupados_aux_planta += 1
                push(t + dur_alm, 2, "fin_almacen", tipo_aux)
            else:
                break

    def muelle_libre_para(flujo: str) -> int | None:
        rango = range(n_in) if flujo == "IN" else range(n_in, total_muelles)
        for m_idx in rango:
            if estado_muelle[m_idx] == "libre":
                return m_idx
        return None

    def _ocupar_muelle(cam: Camion, m_idx: int, t: float) -> None:
        nonlocal playa_ocupada, oc_in, oc_out, bast_in_act, bast_out_act
        if cam.flujo == "IN":
            oc_in += 1
            bast_in_act += cam.bastidores * 2
        else:
            oc_out += 1
            bast_out_act += cam.bastidores * 2
        playa_ocupada = True
        estado_muelle[m_idx] = "ocupado"
        cam.muelle_idx = m_idx
        cam.entrada_playa_min = t
        ocupacion_muelle_camion[m_idx] = cam
        push(t + cam.t_man_in, 1, "fin_entrada_playa", cam)

    def despachar_playa(t: float) -> None:
        nonlocal playa_ocupada, cola_espera_in, cola_espera_out
        if playa_ocupada:
            return
        if cola_salidas:
            cam = cola_salidas.popleft()
            playa_ocupada = True
            if t_inicio_med <= cam.listo_salida_min < t_fin_med:
                tiempo_bloq_salida_muelle[cam.muelle_idx] += max(
                    0.0, t - cam.listo_salida_min
                )
            push(t + cam.t_man_out, 0, "fin_salida_playa", cam)
            return

        candidato: tuple[int, Camion, int] | None = None
        for idx, cam in enumerate(cola_espera):
            m_idx = muelle_libre_para(cam.flujo)
            if m_idx is not None and (
                candidato is None
                or (cam.elegible_min, cam.vid)
                < (candidato[1].elegible_min, candidato[1].vid)
            ):
                candidato = (idx, cam, m_idx)

        if candidato is not None:
            idx, cam, m_idx = candidato
            del cola_espera[idx]
            if cam.flujo == "IN":
                cola_espera_in -= 1
            else:
                cola_espera_out -= 1
            _ocupar_muelle(cam, m_idx, t)

    def _intentar_admitir(cam: Camion, t: float, *, desde_reintento: bool) -> None:
        nonlocal cola_espera_in, cola_espera_out, cola_externa_in, cola_externa_out

        # Paso directo a playa/muelle libre sin pasar por plaza de espera si está libre
        # el muelle de su flujo, la playa y no hay espera interna/externa previa de su flujo.
        m_directo = muelle_libre_para(cam.flujo)
        if (
            not playa_ocupada
            and not cola_salidas
            and m_directo is not None
            and not any(muelle_libre_para(c.flujo) is not None for c in cola_espera)
            and (
                desde_reintento
                or not any(c.flujo == cam.flujo for c in cola_externa.values())
            )
        ):
            if cam.fue_desviado_externo and cam.fin_retencion_externa_min is None:
                cam.fin_retencion_externa_min = t
            _ocupar_muelle(cam, m_directo, t)
            return

        if plazas_espera is None or len(cola_espera) < plazas_espera:
            if cam.fue_desviado_externo and cam.fin_retencion_externa_min is None:
                cam.fin_retencion_externa_min = t
            cola_espera.append(cam)
            if cam.flujo == "IN":
                cola_espera_in += 1
            else:
                cola_espera_out += 1
            despachar_playa(t)
            return

        # Espera física llena: retención y reintento externo explícito como demanda pendiente
        if not cam.fue_desviado_externo:
            cam.fue_desviado_externo = True
            cam.primer_desvio_min = t
        cam.reintentos_externos += 1
        if t_inicio_med <= t < t_fin_med:
            dias_con_desvio_externo.add(int(t // JORNADA_MIN))
        cola_externa[cam.vid] = cam
        if cam.flujo == "IN":
            cola_externa_in += 1
        else:
            cola_externa_out += 1
        push(t + reintento_externo_min, 4, "reintento_externo", cam)

    def _procesar_evento(t: float, tipo: str, data: object) -> None:
        nonlocal playa_ocupada, oc_in, oc_out, bast_in_act, bast_out_act
        nonlocal op_ocupados_muelle, op_ocupados_s01_s02, op_ocupados_aux_planta
        nonlocal op_en_pausa, op_pausa_pendiente
        nonlocal cola_puerta_in, cola_puerta_out, cola_externa_in, cola_externa_out
        nonlocal pendientes_fin, averias_diferidas

        if tipo == "llegada":
            cam: Camion = data
            cam.inicio_espera_min = t
            if cam.elegible_min > t + 1e-9:
                cola_puerta_ids.add(cam.vid)
                if cam.flujo == "IN":
                    cola_puerta_in += 1
                else:
                    cola_puerta_out += 1
                push(cam.elegible_min, 4, "elegible_cita", cam)
            else:
                _intentar_admitir(cam, t, desde_reintento=False)

        elif tipo == "elegible_cita":
            cam = data
            if cam.vid in cola_puerta_ids:
                cola_puerta_ids.remove(cam.vid)
                if cam.flujo == "IN":
                    cola_puerta_in -= 1
                else:
                    cola_puerta_out -= 1
            _intentar_admitir(cam, t, desde_reintento=False)

        elif tipo == "reintento_externo":
            cam = data
            if cam.vid in cola_externa:
                del cola_externa[cam.vid]
                if cam.flujo == "IN":
                    cola_externa_in -= 1
                else:
                    cola_externa_out -= 1
            _intentar_admitir(cam, t, desde_reintento=True)

        elif tipo == "fin_entrada_playa":
            cam = data
            playa_ocupada = False
            cam.atraque_min = t
            push(t + cam.t_setup, 2, "fin_setup", cam)

        elif tipo == "fin_setup":
            cam = data
            cam.fin_setup_min = t
            cola_ops_muelle.append(cam)

        elif tipo == "fin_manip":
            cam = data
            op_ocupados_muelle -= 1
            if cam.flujo == "IN" and carga_s02_por_camion_min > 0.0:
                cola_almacen_tareas.append(("s01_s02", carga_s02_por_camion_min))
            elif cam.flujo == "OUT" and carga_s01_por_camion_min > 0.0:
                cola_almacen_tareas.append(("s01_s02", carga_s01_por_camion_min))
            if carga_almacen_min > 0.0:
                cola_almacen_tareas.append(("aux_planta", carga_almacen_min))
            push(t + cam.t_cierre, 0, "fin_cierre", cam)

        elif tipo == "fin_cierre":
            cam = data
            cam.listo_salida_min = t
            cola_salidas.append(cam)

        elif tipo == "fin_salida_playa":
            cam = data
            playa_ocupada = False
            cam.salida_min = t
            m_idx = cam.muelle_idx
            ocupacion_muelle_camion[m_idx] = None
            if cam.flujo == "IN":
                oc_in -= 1
                bast_in_act -= cam.bastidores * 2
            else:
                oc_out -= 1
                bast_out_act -= cam.bastidores * 2

            dur_pend = averia_pendiente_dur[m_idx]
            if dur_pend is not None:
                reprog = averia_pendiente_reprogramar[m_idx]
                averia_pendiente_dur[m_idx] = None
                averia_pendiente_reprogramar[m_idx] = False
                estado_muelle[m_idx] = "averiado"
                if (
                    detalle_averia_puntual is not None
                    and m_idx == detalle_averia_puntual["muelle_idx"]
                    and not reprog
                    and detalle_averia_puntual["inicio_parada_efectiva_min"] is None
                ):
                    detalle_averia_puntual["inicio_parada_efectiva_min"] = t
                    detalle_averia_puntual["fin_parada_efectiva_min"] = t + dur_pend
                    detalle_averia_puntual["duracion_cierre_entradas_min"] = (
                        t + dur_pend - detalle_averia_puntual["inicio_cierre_entradas_min"]
                    )
                push(t + dur_pend, 2, "fin_reparacion_muelle", (m_idx, reprog))
            else:
                estado_muelle[m_idx] = "libre"
            pendientes_fin -= 1
            dia_cita = int(cam.cita_min // JORNADA_MIN)
            muestras_fin_dia[dia_cita] = max(
                muestras_fin_dia.get(dia_cita, 0.0), t - dia_cita * JORNADA_MIN
            )

        elif tipo == "inicio_pausa":
            op_pausa_pendiente += 1

        elif tipo == "fin_pausa":
            op_en_pausa -= 1

        elif tipo == "lote_auxiliar":
            cola_almacen_tareas.append(("aux_planta", float(data)))

        elif tipo == "fin_almacen":
            if data == "s01_s02":
                op_ocupados_s01_s02 -= 1
            else:
                op_ocupados_aux_planta -= 1

        elif tipo == "fallo_muelle":
            m_idx = int(data)
            dur_rep = (
                max(10.0, duracion(rng_averia, mttr_muelle_min, cv_mttr))
                if cv_mttr > 0
                else mttr_muelle_min
            )
            if estado_muelle[m_idx] == "libre":
                estado_muelle[m_idx] = "averiado"
                push(t + dur_rep, 2, "fin_reparacion_muelle", (m_idx, True))
            elif estado_muelle[m_idx] == "ocupado" and averia_pendiente_dur[m_idx] is None:
                averia_pendiente_dur[m_idx] = dur_rep
                averia_pendiente_reprogramar[m_idx] = True
                if t_inicio_med <= t < t_fin_med:
                    averias_diferidas += 1
            elif mttf_muelle_min is not None and rng_averia is not None:
                sig_f = t + float(rng_averia.exponential(mttf_muelle_min))
                if sig_f < (dias_totales + 2) * JORNADA_MIN:
                    push(sig_f, 3, "fallo_muelle", m_idx)

        elif tipo == "fin_reparacion_muelle":
            m_idx, reprogramar = data
            estado_muelle[m_idx] = "libre"
            if reprogramar and mttf_muelle_min is not None and rng_averia is not None:
                sig_f = t + float(rng_averia.exponential(mttf_muelle_min))
                if sig_f < (dias_totales + 2) * JORNADA_MIN:
                    push(sig_f, 3, "fallo_muelle", m_idx)

        elif tipo == "fallo_muelle_puntual":
            m_abs, dur_av = data
            if estado_muelle[m_abs] == "libre":
                estado_muelle[m_abs] = "averiado"
                if detalle_averia_puntual is not None:
                    detalle_averia_puntual["inicio_parada_efectiva_min"] = t
                    detalle_averia_puntual["fin_parada_efectiva_min"] = t + dur_av
                    detalle_averia_puntual["duracion_cierre_entradas_min"] = dur_av
                    detalle_averia_puntual["fue_diferida_por_camion_ocupado"] = False
                push(t + dur_av, 2, "fin_reparacion_muelle", (m_abs, False))
            elif estado_muelle[m_abs] == "ocupado":
                averia_pendiente_dur[m_abs] = dur_av
                averia_pendiente_reprogramar[m_abs] = False
                if t_inicio_med <= t < t_fin_med:
                    averias_diferidas += 1
                if detalle_averia_puntual is not None:
                    detalle_averia_puntual["fue_diferida_por_camion_ocupado"] = True

        elif tipo == "corte_2300":
            cortes_2300[int(data)] = (
                cola_espera_in + cola_espera_out + cola_externa_in + cola_externa_out
            )

        elif tipo == "corte_0000":
            d_c = int(data)
            cola_fisica_0000[d_c] = cola_espera_in + cola_espera_out
            cola_externa_0000[d_c] = cola_externa_in + cola_externa_out
            cola_elegible_0000[d_c] = cola_fisica_0000[d_c] + cola_externa_0000[d_c]

    pendientes_fin = len(camiones)

    while eventos:
        t = eventos[0][0]
        if t > ultimo_t:
            acumular_hasta(t)

        # Fase 1: todas las finalizaciones, averías, pausas y lotes auxiliares en t
        hubo_fase_1 = False
        while eventos and abs(eventos[0][0] - t) <= 1e-12 and eventos[0][1] <= 3:
            _, _prio, _seq, tipo, data = heapq.heappop(eventos)
            _procesar_evento(t, tipo, data)
            hubo_fase_1 = True
        if hubo_fase_1:
            despachar_operarios(t)
            despachar_playa(t)

        # Fase 2: reintentos externos, ventanas de cita y nuevas llegadas en t
        while eventos and abs(eventos[0][0] - t) <= 1e-12 and eventos[0][1] <= 5:
            _, _prio, _seq, tipo, data = heapq.heappop(eventos)
            _procesar_evento(t, tipo, data)
            despachar_playa(t)
            despachar_operarios(t)

        # Fase 3: cortes horarios al cierre del instante t
        while eventos and abs(eventos[0][0] - t) <= 1e-12:
            _, _prio, _seq, tipo, data = heapq.heappop(eventos)
            _procesar_evento(t, tipo, data)

    medidos = [c for c in camiones if t_inicio_med <= c.cita_min < t_fin_med]
    esperas_entrada = [c.entrada_playa_min - c.llegada_min for c in medidos]
    esperas_elegibles = [c.entrada_playa_min - c.elegible_min for c in medidos]
    esperas_op = [c.inicio_manip_min - c.fin_setup_min for c in medidos]
    esperas_salida = [
        c.salida_min - c.t_man_out - c.listo_salida_min for c in medidos
    ]
    estancias = [c.salida_min - c.llegada_min for c in medidos]
    camiones_desviados = sum(1 for c in medidos if c.fue_desviado_externo)
    reintentos_externos_tot = sum(c.reintentos_externos for c in medidos)

    # Todas las visitas de cita del día aún sin salir a las 00:00 (llegada tardía incluida)
    visitas_cita_sin_salir_0000: dict[int, int] = {}
    visitas_totales_sin_salir_0000: dict[int, int] = {}
    for d_c in range(dias_warmup, dias_totales):
        t_c = (d_c + 1) * float(JORNADA_MIN)
        visitas_cita_sin_salir_0000[d_c] = sum(
            1
            for c in camiones
            if (not c.es_sin_cita) and c.cita_min < t_c and c.salida_min > t_c + 1e-9
        )
        visitas_totales_sin_salir_0000[d_c] = sum(
            1 for c in camiones if c.cita_min < t_c and c.salida_min > t_c + 1e-9
        )

    dur_med_min = dias_medicion * float(JORNADA_MIN)
    dias_desbordados_24h = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if muestras_fin_dia.get(d, 0.0) > JORNADA_MIN
    )
    dias_cola_2300 = sum(
        1 for d in range(dias_warmup, dias_totales) if cortes_2300.get(d, 0) > 0
    )
    dias_cola_elegible_0000 = sum(
        1 for d in range(dias_warmup, dias_totales) if cola_elegible_0000.get(d, 0) > 0
    )
    dias_visitas_cita_sin_salir_0000 = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if visitas_cita_sin_salir_0000.get(d, 0) > 0
    )
    dias_cola_gt_2 = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if muestras_cola_dia.get(d, 0) > PLAZAS_ESPERA_BASE
    )
    dias_cola_gt_4 = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if muestras_cola_dia.get(d, 0) > PLAZAS_ESPERA_SENS
    )
    dias_cola_elegible_gt_2 = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if muestras_cola_elegible_dia.get(d, 0) > PLAZAS_ESPERA_BASE
    )
    dias_cola_elegible_gt_4 = sum(
        1
        for d in range(dias_warmup, dias_totales)
        if muestras_cola_elegible_dia.get(d, 0) > PLAZAS_ESPERA_SENS
    )

    def _cuantil_hist(hist: Counter[int], q: float, fallback_max: int) -> float:
        objetivo = q * dur_med_min
        acum = 0.0
        for nivel in sorted(hist):
            acum += hist[nivel]
            if acum >= objetivo:
                return float(nivel)
        return float(fallback_max)

    arr_esp = np.array(esperas_elegibles, dtype=float)
    arr_tot = np.array(esperas_entrada, dtype=float)
    arr_est = np.array(estancias, dtype=float)
    arr_sal = np.array(esperas_salida, dtype=float)
    arr_op = np.array(esperas_op, dtype=float)

    util_in = (
        100.0 * sum(tiempo_ocupado_muelle[:n_in]) / (n_in * dur_med_min)
        if n_in > 0
        else 0.0
    )
    util_out = (
        100.0 * sum(tiempo_ocupado_muelle[n_in:]) / (n_out * dur_med_min)
        if n_out > 0
        else 0.0
    )
    tiempo_op_aux = tiempo_op_s01_s02 + tiempo_op_aux_planta

    return {
        "camiones_medidos": len(medidos),
        "pendientes_fin_campana": pendientes_fin,
        "plazas_espera_fisicas": plazas_espera,
        "espera_elegible_media_min": float(np.mean(arr_esp)),
        "espera_elegible_p95_min": float(np.percentile(arr_esp, 95)),
        "espera_elegible_max_min": float(np.max(arr_esp)),
        "espera_total_media_min": float(np.mean(arr_tot)),
        "espera_total_p95_min": float(np.percentile(arr_tot, 95)),
        "pct_camiones_espera_gt_15_min": float(100.0 * np.mean(arr_esp > 15.0)),
        "pct_camiones_espera_gt_30_min": float(100.0 * np.mean(arr_esp > 30.0)),
        "espera_salida_apron_media_min": float(np.mean(arr_sal)),
        "espera_salida_apron_p95_min": float(np.percentile(arr_sal, 95)),
        "espera_operario_media_min": float(np.mean(arr_op)),
        "espera_operario_p95_min": float(np.percentile(arr_op, 95)),
        "estancia_total_media_min": float(np.mean(arr_est)),
        "estancia_total_p95_min": float(np.percentile(arr_est, 95)),
        "cola_media_veh": area_cola_espera / dur_med_min,
        "cola_fisica_media_veh": area_cola_fisica / dur_med_min,
        "demanda_pendiente_externa_media_veh": area_demanda_externa / dur_med_min,
        "cola_elegible_media_veh": area_cola_elegible / dur_med_min,
        "cola_p95_veh": _cuantil_hist(hist_cola_total, 0.95, max_cola_total),
        "cola_p99_veh": _cuantil_hist(hist_cola_total, 0.99, max_cola_total),
        "cola_elegible_p95_veh": _cuantil_hist(
            hist_cola_elegible, 0.95, max_cola_elegible
        ),
        "cola_max_veh": max_cola_total,
        "cola_fisica_max_veh": max_cola_fisica,
        "demanda_pendiente_externa_max_veh": max_demanda_externa,
        "cola_elegible_max_veh": max_cola_elegible,
        "cola_in_max_veh": max_cola_in,
        "cola_out_max_veh": max_cola_out,
        "camiones_desviados_externo": camiones_desviados,
        "pct_camiones_desviados_externo": (
            100.0 * camiones_desviados / len(medidos) if medidos else 0.0
        ),
        "reintentos_externos_totales": reintentos_externos_tot,
        "pct_tiempo_espera_fisica_llena": 100.0 * tiempo_espera_llena / dur_med_min,
        "pct_tiempo_demanda_externa": 100.0 * tiempo_demanda_externa / dur_med_min,
        "pct_dias_desvio_externo": 100.0 * len(dias_con_desvio_externo) / dias_medicion,
        "pct_tiempo_overflow_2_plazas": 100.0 * tiempo_overflow_2 / dur_med_min,
        "pct_tiempo_overflow_4_plazas": 100.0 * tiempo_overflow_4 / dur_med_min,
        "pct_tiempo_in_gt_1_plaza": 100.0 * tiempo_espera_in_gt1 / dur_med_min,
        "pct_tiempo_out_gt_1_plaza": 100.0 * tiempo_espera_out_gt1 / dur_med_min,
        "pct_dias_cola_gt_2_plazas": 100.0 * dias_cola_gt_2 / dias_medicion,
        "pct_dias_cola_gt_4_plazas": 100.0 * dias_cola_gt_4 / dias_medicion,
        "pct_dias_cola_elegible_gt_2_plazas": (
            100.0 * dias_cola_elegible_gt_2 / dias_medicion
        ),
        "pct_dias_cola_elegible_gt_4_plazas": (
            100.0 * dias_cola_elegible_gt_4 / dias_medicion
        ),
        "pct_dias_desfase_24h": 100.0 * dias_desbordados_24h / dias_medicion,
        "pct_dias_cola_2300": 100.0 * dias_cola_2300 / dias_medicion,
        "pct_dias_cola_elegible_0000": 100.0 * dias_cola_elegible_0000 / dias_medicion,
        "cola_elegible_0000_media_veh": (
            sum(cola_elegible_0000.values()) / dias_medicion
            if dias_medicion > 0
            else 0.0
        ),
        "cola_elegible_0000_max_veh": (
            max(cola_elegible_0000.values()) if cola_elegible_0000 else 0
        ),
        "pct_dias_visitas_cita_sin_salir_0000": (
            100.0 * dias_visitas_cita_sin_salir_0000 / dias_medicion
        ),
        "visitas_cita_sin_salir_0000_media_veh": (
            sum(visitas_cita_sin_salir_0000.values()) / dias_medicion
            if dias_medicion > 0
            else 0.0
        ),
        "visitas_cita_sin_salir_0000_max_veh": (
            max(visitas_cita_sin_salir_0000.values())
            if visitas_cita_sin_salir_0000
            else 0
        ),
        "utilizacion_muelles_in_pct": util_in,
        "utilizacion_muelles_out_pct": util_out,
        "indisponibilidad_media_muelles_pct": 100.0
        * sum(tiempo_averiado_muelle)
        / (total_muelles * dur_med_min),
        "cierre_entradas_medio_muelles_pct": 100.0
        * sum(tiempo_cierre_entradas_muelle)
        / (total_muelles * dur_med_min),
        "averias_diferidas_en_ocupado": averias_diferidas,
        "detalle_averia_puntual": detalle_averia_puntual,
        "utilizacion_playa_pct": 100.0 * tiempo_playa_ocupada / dur_med_min,
        "utilizacion_operarios_total_pct": 100.0
        * (tiempo_op_muelle + tiempo_op_aux)
        / (n_operarios * dur_med_min),
        "utilizacion_operarios_muelle_pct": 100.0
        * tiempo_op_muelle
        / (n_operarios * dur_med_min),
        "utilizacion_operarios_s01_s02_pct": 100.0
        * tiempo_op_s01_s02
        / (n_operarios * dur_med_min),
        "utilizacion_operarios_residuos_apoyo_pct": 100.0
        * tiempo_op_aux_planta
        / (n_operarios * dur_med_min),
        "utilizacion_operarios_auxiliar_pct": 100.0
        * tiempo_op_aux
        / (n_operarios * dur_med_min),
        "utilizacion_operarios_con_pausas_pct": 100.0
        * (tiempo_op_muelle + tiempo_op_aux + tiempo_op_pausa)
        / (n_operarios * dur_med_min),
        "max_operarios_en_pausa_simultaneos": max_op_en_pausa_sim,
        "max_muelles_in_simultaneos": max_muelles_in_sim,
        "max_muelles_out_simultaneos": max_muelles_out_sim,
        "pico_bastidores_op_in": max_bastidores_op_in,
        "pico_bastidores_op_out": max_bastidores_op_out,
        "fin_ultimo_dia_max_min": max(muestras_fin_dia.values())
        if muestras_fin_dia
        else 0.0,
    }


def _correr_replica_crn(tarea: tuple) -> tuple[str, dict[str, dict]]:
    """Ejecuta una réplica CRN para todas las configuraciones solicitadas."""
    (
        esc,
        hijo_seed,
        configs,
        carga_res,
        plazas_lista,
        dias_warmup,
        dias_medicion,
    ) = tarea
    dias_totales = dias_warmup + dias_medicion
    s_lleg, s_serv, s_man, s_av = hijo_seed.spawn(4)
    cam_base = generar_camiones_campana(
        esc,
        dias_totales,
        np.random.default_rng(s_lleg),
        np.random.default_rng(s_serv),
        np.random.default_rng(s_man),
    )
    salida = {}
    for plazas_esp in plazas_lista:
        bucket_plaza = salida.setdefault(plazas_esp, {})
        for cfg in configs:
            copia = [Camion(**c.__dict__) for c in cam_base]
            bucket_plaza[cfg["id"]] = simular_muelles(
                copia,
                n_in=cfg["n_in"],
                n_out=cfg["n_out"],
                n_operarios=esc.n_operarios,
                carga_s01_por_camion_min=carga_res["s01_min_por_lote_camion_out"],
                carga_s02_por_camion_min=carga_res["s02_min_por_lote_camion_in"],
                carga_aux_planta_dia_min=carga_res["carga_auxiliar_planta_min_por_jornada"],
                lotes_aux_dia=carga_res["lotes_auxiliares_planta_por_jornada"],
                plazas_espera=plazas_esp,
                dias_warmup=dias_warmup,
                dias_medicion=dias_medicion,
                mttf_muelle_min=esc.mttf_muelle_min,
                mttr_muelle_min=esc.mttr_muelle_min,
                cv_mttr=esc.cv_mttr,
                rng_averia=np.random.default_rng(s_av),
            )
    return esc.id, salida


def resumir_replicas(filas: list[dict]) -> dict:
    """Agrega media, desviación, conteo de ceros e IC95 Student-t no degenerado."""
    claves = (
        "espera_elegible_media_min",
        "espera_elegible_p95_min",
        "espera_elegible_max_min",
        "espera_total_media_min",
        "espera_total_p95_min",
        "pct_camiones_espera_gt_15_min",
        "pct_camiones_espera_gt_30_min",
        "espera_salida_apron_media_min",
        "espera_operario_media_min",
        "espera_operario_p95_min",
        "estancia_total_media_min",
        "estancia_total_p95_min",
        "cola_media_veh",
        "cola_fisica_media_veh",
        "demanda_pendiente_externa_media_veh",
        "cola_elegible_media_veh",
        "cola_p95_veh",
        "cola_p99_veh",
        "cola_elegible_p95_veh",
        "cola_max_veh",
        "cola_fisica_max_veh",
        "demanda_pendiente_externa_max_veh",
        "cola_elegible_max_veh",
        "cola_in_max_veh",
        "cola_out_max_veh",
        "camiones_desviados_externo",
        "pct_camiones_desviados_externo",
        "reintentos_externos_totales",
        "pct_tiempo_espera_fisica_llena",
        "pct_tiempo_demanda_externa",
        "pct_dias_desvio_externo",
        "pct_tiempo_overflow_2_plazas",
        "pct_tiempo_overflow_4_plazas",
        "pct_tiempo_in_gt_1_plaza",
        "pct_tiempo_out_gt_1_plaza",
        "pct_dias_cola_gt_2_plazas",
        "pct_dias_cola_gt_4_plazas",
        "pct_dias_cola_elegible_gt_2_plazas",
        "pct_dias_cola_elegible_gt_4_plazas",
        "pct_dias_desfase_24h",
        "pct_dias_cola_2300",
        "pct_dias_cola_elegible_0000",
        "cola_elegible_0000_media_veh",
        "cola_elegible_0000_max_veh",
        "pct_dias_visitas_cita_sin_salir_0000",
        "visitas_cita_sin_salir_0000_media_veh",
        "visitas_cita_sin_salir_0000_max_veh",
        "utilizacion_muelles_in_pct",
        "utilizacion_muelles_out_pct",
        "indisponibilidad_media_muelles_pct",
        "cierre_entradas_medio_muelles_pct",
        "averias_diferidas_en_ocupado",
        "utilizacion_playa_pct",
        "utilizacion_operarios_total_pct",
        "utilizacion_operarios_muelle_pct",
        "utilizacion_operarios_s01_s02_pct",
        "utilizacion_operarios_residuos_apoyo_pct",
        "utilizacion_operarios_auxiliar_pct",
        "utilizacion_operarios_con_pausas_pct",
        "max_operarios_en_pausa_simultaneos",
        "max_muelles_in_simultaneos",
        "max_muelles_out_simultaneos",
        "pico_bastidores_op_in",
        "pico_bastidores_op_out",
    )
    out: dict = {"replicas": len(filas)}
    for k in claves:
        vals = [float(f[k]) for f in filas]
        est = estimar(vals)
        n_rep = len(vals)
        n_cero = sum(1 for v in vals if v == 0.0)
        todos_cero = n_cero == n_rep
        sin_varianza = est.desviacion == 0.0
        out[k] = {
            "media": round(est.media, 4),
            "desviacion": round(est.desviacion, 4),
            "ic95_inf": (
                None if (sin_varianza or est.ic95_inf is None) else round(est.ic95_inf, 4)
            ),
            "ic95_sup": (
                None if (sin_varianza or est.ic95_sup is None) else round(est.ic95_sup, 4)
            ),
            "min": round(min(vals), 4),
            "max": round(max(vals), 4),
            "replicas_cero": n_cero,
            "todos_cero_observado": todos_cero,
            "ic95_degenerado_omitido": sin_varianza,
            "cota_sup_95_regla_del_tres_replicas": (
                round(min(1.0, 3.0 / n_rep), 4) if todos_cero and n_rep > 0 else None
            ),
        }
    return out


def verificar_casos_deterministas(entradas: dict) -> dict:
    """Verifica el motor DES frente a casos deterministas, retención externa y paradas IN/OUT."""
    d0 = EscenarioDES(
        id="D0_base",
        descripcion="Reproducción determinista de 1 día con citas base (55/45 min, maniobra 8 min).",
        sigma_cita_min=0.0,
        prob_retraso_grave=0.0,
        retraso_grave_min=(0.0, 0.0),
        tasa_sin_cita_dia=0.0,
        cv_servicio=0.0,
        factor_servicio=1.0,
        maniobra_media_min=8.0,
        cv_maniobra=0.0,
        mttf_muelle_min=None,
        mttr_muelle_min=0.0,
        cv_mttr=0.0,
        n_operarios=2,
        ventana_anticipada_min=1e9,
    )
    rng_cero = np.random.default_rng(1)
    cam_d0 = generar_camiones_campana(d0, 1, rng_cero, rng_cero, rng_cero)
    res_d0_11 = simular_muelles(
        cam_d0,
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=PLAZAS_ESPERA_BASE,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )

    citas_solape = [
        Camion(
            vid=i,
            flujo=v.flujo,
            familia=v.familia,
            cita_min=float(v.cita + (45 if v.cita == 360 else 0)),
            llegada_min=float(v.cita + (45 if v.cita == 360 else 0)),
            elegible_min=float(v.cita + (45 if v.cita == 360 else 0)),
            bastidores=22,
            es_sin_cita=False,
            t_setup=8.0,
            t_manip=(70.0 if v.flujo == "IN" else 60.0) - 16.0,
            t_cierre=8.0,
            t_man_in=12.0,
            t_man_out=12.0,
        )
        for i, v in enumerate(citas_dia())
    ]
    res_d1_11_4pl = simular_muelles(
        [Camion(**c.__dict__) for c in citas_solape],
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=PLAZAS_ESPERA_SENS,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )
    res_d1_11_2pl = simular_muelles(
        [Camion(**c.__dict__) for c in citas_solape],
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=PLAZAS_ESPERA_BASE,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )
    res_d1_22_2pl = simular_muelles(
        [Camion(**c.__dict__) for c in citas_solape],
        n_in=2,
        n_out=2,
        n_operarios=2,
        plazas_espera=PLAZAS_ESPERA_BASE,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )

    cam_d2 = generar_camiones_campana(d0, 8, rng_cero, rng_cero, rng_cero)
    carga_res = entradas["carga_residual_agv"]

    def _correr_parada(flujo_av: str, t_av_offset: float, n_in: int, n_out: int) -> dict:
        t_av = 2 * JORNADA_MIN + t_av_offset
        return simular_muelles(
            [Camion(**c.__dict__) for c in cam_d2],
            n_in=n_in,
            n_out=n_out,
            n_operarios=2,
            carga_s01_por_camion_min=carga_res["s01_min_por_lote_camion_out"],
            carga_s02_por_camion_min=carga_res["s02_min_por_lote_camion_in"],
            carga_aux_planta_dia_min=carga_res["carga_auxiliar_planta_min_por_jornada"],
            lotes_aux_dia=carga_res["lotes_auxiliares_planta_por_jornada"],
            plazas_espera=PLAZAS_ESPERA_SENS,
            dias_warmup=1,
            dias_medicion=7,
            averia_puntual=(flujo_av, 0, t_av, 480.0),
        )

    def _resumen_parada(r: dict) -> dict:
        det_av = r["detalle_averia_puntual"] or {}
        return {
            "cola_elegible_max_veh": r["cola_elegible_max_veh"],
            "cola_fisica_max_veh": r["cola_fisica_max_veh"],
            "demanda_externa_max_veh": r["demanda_pendiente_externa_max_veh"],
            "espera_elegible_max_min": round(r["espera_elegible_max_min"], 2),
            "pct_dias_cola_gt_2": round(r["pct_dias_cola_gt_2_plazas"], 2),
            "pct_dias_desfase_24h": round(r["pct_dias_desfase_24h"], 2),
            "fue_diferida_por_camion_ocupado": det_av.get(
                "fue_diferida_por_camion_ocupado"
            ),
            "duracion_cierre_entradas_min": round(
                float(det_av.get("duracion_cierre_entradas_min") or 0.0), 2
            ),
            "duracion_parada_efectiva_min": round(
                float(det_av.get("duracion_parada_efectiva_min") or 0.0), 2
            ),
        }

    return {
        "D0_citas_base_1IN_1OUT": {
            "espera_elegible_max_min": round(res_d0_11["espera_elegible_max_min"], 3),
            "cola_max_veh": res_d0_11["cola_max_veh"],
            "ultima_salida_min": round(res_d0_11["fin_ultimo_dia_max_min"], 3),
            "esperado_referencia_min": 22 * 60 + 46,
        },
        "D1_solape_y_servicio_prolongado": {
            "1IN_1OUT_4_plazas": {
                "cola_max_veh": res_d1_11_4pl["cola_max_veh"],
                "cola_fisica_max_veh": res_d1_11_4pl["cola_fisica_max_veh"],
                "camiones_desviados_externo": res_d1_11_4pl[
                    "camiones_desviados_externo"
                ],
                "espera_elegible_max_min": round(
                    res_d1_11_4pl["espera_elegible_max_min"], 3
                ),
                "ultima_salida_min": round(res_d1_11_4pl["fin_ultimo_dia_max_min"], 3),
            },
            "1IN_1OUT_2_plazas_retencion": {
                "cola_fisica_max_veh": res_d1_11_2pl["cola_fisica_max_veh"],
                "demanda_externa_max_veh": res_d1_11_2pl[
                    "demanda_pendiente_externa_max_veh"
                ],
                "cola_elegible_max_veh": res_d1_11_2pl["cola_elegible_max_veh"],
                "camiones_desviados_externo": res_d1_11_2pl[
                    "camiones_desviados_externo"
                ],
                "reintentos_externos_totales": res_d1_11_2pl[
                    "reintentos_externos_totales"
                ],
                "espera_elegible_max_min": round(
                    res_d1_11_2pl["espera_elegible_max_min"], 3
                ),
                "ultima_salida_min": round(res_d1_11_2pl["fin_ultimo_dia_max_min"], 3),
            },
            "2IN_2OUT_2_plazas": {
                "cola_max_veh": res_d1_22_2pl["cola_max_veh"],
                "cola_fisica_max_veh": res_d1_22_2pl["cola_fisica_max_veh"],
                "camiones_desviados_externo": res_d1_22_2pl[
                    "camiones_desviados_externo"
                ],
                "espera_elegible_max_min": round(
                    res_d1_22_2pl["espera_elegible_max_min"], 3
                ),
                "ultima_salida_min": round(res_d1_22_2pl["fin_ultimo_dia_max_min"], 3),
            },
        },
        "D2_parada_aislada_8h_muelle_IN": {
            "1IN_1OUT": _resumen_parada(_correr_parada("IN", 380.0, 1, 1)),
            "2IN_1OUT": _resumen_parada(_correr_parada("IN", 380.0, 2, 1)),
            "1IN_2OUT": _resumen_parada(_correr_parada("IN", 380.0, 1, 2)),
            "2IN_2OUT": _resumen_parada(_correr_parada("IN", 380.0, 2, 2)),
        },
        "D2_parada_aislada_8h_muelle_OUT": {
            "1IN_1OUT": _resumen_parada(_correr_parada("OUT", 425.0, 1, 1)),
            "2IN_1OUT": _resumen_parada(_correr_parada("OUT", 425.0, 2, 1)),
            "1IN_2OUT": _resumen_parada(_correr_parada("OUT", 425.0, 1, 2)),
            "2IN_2OUT": _resumen_parada(_correr_parada("OUT", 425.0, 2, 2)),
        },
    }


def ejecutar_campana(
    entradas: dict,
    *,
    replicas: int = REPLICAS_BASE,
    dias_warmup: int = DIAS_WARMUP,
    dias_medicion: int = DIAS_MEDICION,
    procesos: int = 1,
) -> dict:
    """Ejecuta verificación determinista, matriz estocástica CRN (2 y 4 plazas) y sensibilidades."""
    verif = verificar_casos_deterministas(entradas)
    carga_res = entradas["carga_residual_agv"]
    plazas_matriz = (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS)

    ss_base = np.random.SeedSequence(SEMILLA)
    sens_specs = (
        (
            "S4_estres_3_operarios_2IN_2OUT",
            EscenarioDES(
                **{**ESCENARIOS[-1].__dict__, "id": "S4_3_operarios", "n_operarios": 3}
            ),
            (CONFIGURACIONES_MUELLES[2],),
            (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS),
        ),
        (
            "S1_sin_retencion_anticipada_2IN_2OUT",
            EscenarioDES(
                **{
                    **ESCENARIOS[0].__dict__,
                    "id": "S1_sin_retencion_anticipada",
                    "ventana_anticipada_min": 1e9,
                }
            ),
            (CONFIGURACIONES_MUELLES[2],),
            (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS),
        ),
    )

    hijos_esc = ss_base.spawn(len(ESCENARIOS) + len(sens_specs))
    tareas = []
    for idx_esc, esc in enumerate(ESCENARIOS):
        for hijo in hijos_esc[idx_esc].spawn(replicas):
            tareas.append(
                (
                    esc,
                    hijo,
                    CONFIGURACIONES_MUELLES,
                    carga_res,
                    plazas_matriz,
                    dias_warmup,
                    dias_medicion,
                )
            )
    for idx_s, (_sid, esc_s, cfgs_s, plazas_s) in enumerate(sens_specs):
        for hijo in hijos_esc[len(ESCENARIOS) + idx_s].spawn(replicas):
            tareas.append(
                (
                    esc_s,
                    hijo,
                    cfgs_s,
                    carga_res,
                    plazas_s,
                    dias_warmup,
                    dias_medicion,
                )
            )

    if procesos > 1 and len(tareas) > 1:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            salidas_crn = list(pool.map(_correr_replica_crn, tareas))
    else:
        salidas_crn = list(map(_correr_replica_crn, tareas))

    agrupado: dict[str, dict[int, dict[str, list[dict]]]] = {}
    for eid, por_plaza in salidas_crn:
        b_eid = agrupado.setdefault(eid, {})
        for pl, mapa_cfgs in por_plaza.items():
            b_pl = b_eid.setdefault(pl, {})
            for cid, row in mapa_cfgs.items():
                b_pl.setdefault(cid, []).append(row)

    def _construir_matriz(n_plazas: int) -> dict:
        matriz = {}
        for esc in ESCENARIOS:
            matriz[esc.id] = {
                "descripcion": esc.descripcion,
                "plazas_espera_fisicas": n_plazas,
                "parametros": {
                    "sigma_cita_min": esc.sigma_cita_min,
                    "prob_retraso_grave": esc.prob_retraso_grave,
                    "retraso_grave_min": list(esc.retraso_grave_min),
                    "tasa_sin_cita_dia": esc.tasa_sin_cita_dia,
                    "cv_servicio": esc.cv_servicio,
                    "factor_servicio": esc.factor_servicio,
                    "maniobra_media_min": esc.maniobra_media_min,
                    "cv_maniobra": esc.cv_maniobra,
                    "mttf_muelle_min": esc.mttf_muelle_min,
                    "mttr_muelle_min": esc.mttr_muelle_min,
                    "n_operarios_turno": esc.n_operarios,
                    "plazas_espera_fisicas": n_plazas,
                    "reintento_externo_min": REINTENTO_EXTERNO_MIN,
                },
                "configuraciones": {
                    cfg["id"]: resumir_replicas(agrupado[esc.id][n_plazas][cfg["id"]])
                    for cfg in CONFIGURACIONES_MUELLES
                },
            }
        return matriz

    matriz_2pl = _construir_matriz(PLAZAS_ESPERA_BASE)
    matriz_4pl = _construir_matriz(PLAZAS_ESPERA_SENS)

    sensibilidades: dict = {}
    for sid, esc_s, _, plazas_s in sens_specs:
        for pl in plazas_s:
            clave = f"{sid}_{pl}_plazas"
            sensibilidades[clave] = {
                "descripcion": f"Sensibilidad sobre 2IN_2OUT ({pl} plazas físicas): {sid}",
                "plazas_espera_fisicas": pl,
                "resumen": resumir_replicas(agrupado[esc_s.id][pl]["2IN_2OUT"]),
            }

    sensibilidades["comparativa_espera_2_vs_4_plazas_2IN_2OUT"] = {
        esc.id: {
            "2_plazas": {
                "espera_elegible_media_min": matriz_2pl[esc.id]["configuraciones"][
                    "2IN_2OUT"
                ]["espera_elegible_media_min"]["media"],
                "pct_camiones_desviados_externo": matriz_2pl[esc.id][
                    "configuraciones"
                ]["2IN_2OUT"]["pct_camiones_desviados_externo"]["media"],
                "demanda_pendiente_externa_max_veh": matriz_2pl[esc.id][
                    "configuraciones"
                ]["2IN_2OUT"]["demanda_pendiente_externa_max_veh"]["max"],
            },
            "4_plazas": {
                "espera_elegible_media_min": matriz_4pl[esc.id]["configuraciones"][
                    "2IN_2OUT"
                ]["espera_elegible_media_min"]["media"],
                "pct_camiones_desviados_externo": matriz_4pl[esc.id][
                    "configuraciones"
                ]["2IN_2OUT"]["pct_camiones_desviados_externo"]["media"],
                "demanda_pendiente_externa_max_veh": matriz_4pl[esc.id][
                    "configuraciones"
                ]["2IN_2OUT"]["demanda_pendiente_externa_max_veh"]["max"],
            },
        }
        for esc in ESCENARIOS
    }

    s4_22_4pl = matriz_4pl["S4_estres_combinado"]["configuraciones"]["2IN_2OUT"]
    pico_bast_in = math.ceil(s4_22_4pl["pico_bastidores_op_in"]["max"])
    pico_bast_out = math.ceil(s4_22_4pl["pico_bastidores_op_out"]["max"])
    cribado_4 = entradas["cribado_salidas_cuatro_muelles"]

    return {
        "alcance": (
            "Dimensionado DES estocástico de muelles, playa compartida (CR-U-COM-01), "
            "plazas de espera finitas (2 vs 4 con retención externa explícita) y bolsa "
            "polivalente residual de 2 operarios/turno alineada con AGV en U-45-COM (V300000)."
        ),
        "semilla": SEMILLA,
        "horizonte_simulacion": {
            "replicas": replicas,
            "dias_warmup": dias_warmup,
            "dias_medicion": dias_medicion,
            "camiones_programados_dia": (
                entradas["citas_dia_in"] + entradas["citas_dia_out"]
            ),
        },
        "entradas_repositorio": entradas,
        "supuestos_explicitos": {
            "demanda_y_calendario": (
                "15 camiones IN + 15 camiones OUT/día (30/día en 235 días/año de ENTREGAS_INTERRUMPIDAS), "
                "21–22 bastidores/camión de 12 piezas con retorno 1:1 de vacíos en la misma visita; "
                "articulado convencional 16,49×2,55 m (EMS/dúo excluidos de simultaneidad en muelle por regla 04/12/2026). "
                "El régimen de 235 jornadas es la envolvente diaria conservadora frente al calendario continuado de 249 días "
                "(300.000 piezas/familia/año repartidas en 101 bastidores/familia/día)."
            ),
            "desglose_servicio_base": {
                "setup_chocking_cmr_min": SETUP_MUELLE_MIN,
                "manipulacion_activa_in_min": MANIP_IN_MIN,
                "manipulacion_activa_out_min": MANIP_OUT_MIN,
                "cierre_desacople_min": CIERRE_MUELLE_MIN,
                "total_in_min": SETUP_MUELLE_MIN + MANIP_IN_MIN + CIERRE_MUELLE_MIN,
                "total_out_min": SETUP_MUELLE_MIN + MANIP_OUT_MIN + CIERRE_MUELLE_MIN,
                "maniobra_playa_min": MANIOBRA_PLAYA_MIN,
                "ventana_llegada_anticipada_min": VENTANA_ANTICIPADA_MIN,
            },
            "playa_y_cola_finita": (
                f"Playa Oeste compartida (CR-U-COM-01) limitada a 1 maniobra activa a la vez con prioridad "
                f"estricta a salidas listas (incluso ante empate exacto de instante); espera física parametrizada en "
                f"{PLAZAS_ESPERA_BASE} plazas (base) vs {PLAZAS_ESPERA_SENS} plazas (ampliación recomendada). "
                f"Cuando la espera física está llena y el camión no puede pasar directo a muelle libre de su flujo, "
                f"se retiene en demanda pendiente externa con reintento explícito cada {REINTENTO_EXTERNO_MIN:.0f} min "
                f"conservando su instante original de llegada y elegibilidad."
            ),
            "averias_en_muelle": (
                "Una avería que ocurre sobre un muelle libre lo cierra y comienza su reparación de inmediato; "
                "si ocurre sobre un muelle ocupado, se modela como diferida tras completar el servicio y desatraque "
                "del camión presente (cierre inmediato a nuevas entradas y parada efectiva de reparación al liberar el muelle)."
            ),
            "dotacion_y_carga_residual_agv": (
                f"Bolsa polivalente de {entradas['operarios_muelle_almacen_u45']} operarios/turno con pausas "
                f"estrictamente escalonadas (máximo 1 persona en pausa de {PAUSA_MIN:.0f} min a la vez, separadas "
                f"{SEPARACION_PAUSAS_MIN:.0f} min) y prioridad de atención a muelles. Incorpora exclusivamente la carga "
                f"tripulada residual de intralogistica-automatizada-u45.json sin volver a cargar L-01, L-03A ni ciclos 5N: "
                f"S-01 ({carga_res['s01_min_por_jornada']} min/jornada, {carga_res['s01_min_por_lote_camion_out']} min/lote OUT) "
                f"y S-02 ({carga_res['s02_min_por_jornada']} min/jornada, {carga_res['s02_min_por_lote_camion_in']} min/lote IN) "
                f"como cota conservadora sobre los 55/45 min de muelle, más residuos cuantificados W-01/W-02/W-03A "
                f"({carga_res['residuos_cuantificados_min_por_jornada']} min/jornada) y reserva estimada W-03B/consumibles/incidencias AGV "
                f"({carga_res['reserva_w03b_consumibles_incidencias_min_por_jornada']} min/jornada = 1.500 h/año), "
                f"agrupados en {LOTES_AUXILIARES_PLANTA_DIA} lotes periódicos/jornada de {carga_res['carga_auxiliar_planta_min_por_lote']} min/lote."
            ),
        },
        "precedentes_metodologicos": [
            {
                "referencia": "Gattuso y Cassone (2012), doi:10.1016/j.sbspro.2012.09.773",
                "uso": "Precedente metodológico para medición y ajuste empírico de llegadas, esperas y tiempos de servicio en plataforma real; sin transferir distribuciones ni tasas.",
            },
            {
                "referencia": "Neagoe et al., Mod. Supply Chain Impact of Digital Terminal Appointment Systems",
                "uso": "Precedente metodológico para puntualidad de citas, citas fallidas, llegadas sin cita y acoplamiento con rampa/espera finitas; sin transferir distribuciones ni tasas.",
            },
        ],
        "limitacion_calibracion": (
            "Las distribuciones de desviación de cita, llegadas sin cita, dispersión lognormal de servicio/maniobra, "
            "intervalo de reintento externo (10 min), reserva anual W-03B/consumibles/incidencias (1.500 h/año) y "
            "tasas de avería de rampa/puerta son hipótesis académicas explícitas (Nivel 1/3), no calibradas con registros "
            "reales de portería, báscula o SGA. Cuando una métrica registra cero eventos en las 24 réplicas, se informa "
            "el cero observado por réplica y se omite el IC t-Student degenerado, aportando la cota superior 3/n como referencia muestral."
        ),
        "verificacion_determinista_y_extremos": verif,
        "escenarios_estocasticos": matriz_2pl,
        "escenarios_estocasticos_4_plazas": matriz_4pl,
        "sensibilidades": sensibilidades,
        "verificacion_espacial_u45": {
            "validacion_layout_completa": False,
            "estado_layout_2IN_2OUT": (
                "candidato_de_estudio_condicionado_a_comprobacion_cinematica_completa"
            ),
            "fachada_oeste_op_in_m": entradas["fachada_op_in_m"],
            "fachada_oeste_op_out_m": entradas["fachada_op_out_m"],
            "muelles_por_flujo_compatibles_con_12m": 2,
            "ejes_centrados_cribado_salidas_m": SEPARACION_EJES_CENTRADOS_M,
            "margen_extremo_cribado_salidas_m": MARGEN_EXTREMO_CENTRADO_M,
            "fachada_requerida_3_puertas_m": (
                3 * MODULO_PUERTA_M + 2 * MARGEN_EXTREMO_3_PUERTAS_M
            ),
            "requiere_redibujo_nave_para_6_muelles": True,
            "cribado_cinematico_salidas_4_muelles": cribado_4,
            "pendiente_validacion_cinematica": [
                "Itinerario completo desde calle, portería y accesos exteriores hasta playa y esperas.",
                "Ubicación física y barrido con las 4 plazas de espera ocupadas (el cribado de salidas solo incluye las 2 esperas actuales).",
                "Validación cinemática de la maniobra de entrada en los 4 muelles con 3 articulados contiguos y esperas ocupadas.",
            ],
            "playa_interior_op_in_m2": entradas["op_in_m2"],
            "playa_interior_op_out_m2": entradas["op_out_m2"],
            "balance_detallado_acopios_verificado": False,
            "nota_acopios_interiores": (
                "La cota de bastidores en muelle es una cota bruta por ocupación simultánea de puertas; "
                "no verifica el balance dinámico de stock ni el detalle de pasillos y calles interiores en OP-IN y OP-OUT."
            ),
            "pico_bastidores_op_in_s4": pico_bast_in,
            "superficie_bruta_pico_op_in_m2": round(
                pico_bast_in * M2_BRUTOS_POR_BASTIDOR_PLAYA, 2
            ),
            "pico_bastidores_op_out_s4": pico_bast_out,
            "superficie_bruta_pico_op_out_m2": round(
                pico_bast_out * M2_BRUTOS_POR_BASTIDOR_PLAYA, 2
            ),
        },
        "decision_recomendada": {
            "muelles_totales": 4,
            "desglose_muelles": {"IN": 2, "OUT": 2},
            "estado_decision": (
                "candidato_y_coste_de_estudio_condicionado_a_comprobacion_cinematica"
            ),
            "validacion_layout_completa": False,
            "plazas_espera_recomendadas": PLAZAS_ESPERA_SENS,
            "fondo_playa_oeste_m": entradas["fondo_playa_base_m"],
            "operarios_muelle_almacen_por_turno": entradas["operarios_muelle_almacen_u45"],
            "sin_redibujo_layout_u45": True,
            "coherente_con_plantilla_u45_sin_cambio_bloque2": True,
        },
    }


def _imprimir_resumen(res: dict) -> None:
    print("=== VERIFICACION DETERMINISTA ===")
    print(res["verificacion_determinista_y_extremos"])
    for titulo, clave_matriz in (
        ("MATRIZ ESTOCASTICA (2 PLAZAS BASE)", "escenarios_estocasticos"),
        ("MATRIZ ESTOCASTICA (4 PLAZAS AMPLIACION)", "escenarios_estocasticos_4_plazas"),
    ):
        print(f"\n=== {titulo} ===")
        for esc_id, esc_data in res[clave_matriz].items():
            print(f"\n--- {esc_id} ---")
            for cfg_id, cfg in esc_data["configuraciones"].items():
                inf = cfg["espera_elegible_media_min"]["ic95_inf"]
                sup = cfg["espera_elegible_media_min"]["ic95_sup"]
                ic_txt = (
                    f"[{inf:5.2f},{sup:5.2f}]"
                    if inf is not None and sup is not None
                    else "[  N/A,  N/A]"
                )
                print(
                    f"  {cfg_id:8s} | esp={cfg['espera_elegible_media_min']['media']:6.2f}m {ic_txt} "
                    f"p95={cfg['espera_elegible_p95_min']['media']:6.2f}m "
                    f"fis_max={cfg['cola_fisica_max_veh']['max']:g} "
                    f"ext_max={cfg['demanda_pendiente_externa_max_veh']['max']:g} "
                    f"desv={cfg['pct_camiones_desviados_externo']['media']:5.2f}% "
                    f"cola00={cfg['pct_dias_cola_elegible_0000']['media']:4.1f}%d "
                    f"sinSal00={cfg['pct_dias_visitas_cita_sin_salir_0000']['media']:4.1f}%d "
                    f"uIN={cfg['utilizacion_muelles_in_pct']['media']:4.1f}% "
                    f"uOUT={cfg['utilizacion_muelles_out_pct']['media']:4.1f}% "
                    f"uOps={cfg['utilizacion_operarios_total_pct']['media']:4.1f}%"
                )
    print("\n=== SENSIBILIDADES ===")
    for sid, sdata in res["sensibilidades"].items():
        if "resumen" not in sdata:
            continue
        cfg = sdata["resumen"]
        print(
            f"  {sid}: esp={cfg['espera_elegible_media_min']['media']:5.2f}m "
            f"p95={cfg['espera_elegible_p95_min']['media']:5.2f}m "
            f"fis_max={cfg['cola_fisica_max_veh']['max']:g} "
            f"ext_max={cfg['demanda_pendiente_externa_max_veh']['max']:g} "
            f"desv={cfg['pct_camiones_desviados_externo']['media']:5.2f}% "
            f"uOps={cfg['utilizacion_operarios_total_pct']['media']:4.1f}%"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Dimensionado DES de muelles U-45-COM")
    parser.add_argument("--replicas", type=int, default=REPLICAS_BASE)
    parser.add_argument("--dias", type=int, default=DIAS_MEDICION)
    parser.add_argument(
        "--procesos", type=int, default=min(8, max(1, os.cpu_count() or 1))
    )
    parser.add_argument("--solo-imprimir", action="store_true")
    args = parser.parse_args()

    entradas = leer_entradas_repositorio()
    res = ejecutar_campana(
        entradas,
        replicas=args.replicas,
        dias_medicion=args.dias,
        procesos=args.procesos,
    )
    _imprimir_resumen(res)
    if not args.solo_imprimir:
        datos.save(DESTINO, res, ensure_ascii=False, indent=2)
        print(f"\nGuardado en SQLite: {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
