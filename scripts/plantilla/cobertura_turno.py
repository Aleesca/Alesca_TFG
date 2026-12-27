"""Dotación por turno: directos del reparto, indirectos y plan de preventivo.

Publica `data/fabricacion/resultados/cobertura-turno.json` en el almacén SQLite.
"""

from __future__ import annotations

import almacen_datos as datos
import distribucion_elegida
from distribucion_elegida import ENCAJE_COMERCIAL
from programa_anual import HORAS_ANUALES, RECURSOS_MANUALES
from reparto import PUESTOS_DIRECTOS
from simulacion_determinista import simulacion_determinista as det

DESTINO = "data/fabricacion/resultados/cobertura-turno.json"
CONTRASTE_MANUT = "data/fabricacion/resultados/contraste-manutencion-comercial-iu.json"
METODO_SUP03 = "data/fabricacion/resultados/metodo-humano-sup03.json"
INTRALOGISTICA_AUTO = "data/fabricacion/resultados/intralogistica-automatizada.json"
CONDUCTORES_RESIDUALES = "data/fabricacion/resultados/conductores-residuales.json"

VELOCIDAD_PEATON_M_S = 1.2
TURNO_S = 8 * 3600.0
SOLAPE_RELEVO_S = 10 * 60.0  # relevo en puesto
# Régimen vigente: 40 min/turno en tres pausas (10+20+10) fuera de los 40 min extremos.
PAUSAS_TURNO_MIN = (10, 20, 10)


# Mapeo recurso DES -> prefijos/ids de bloque en encaje-comercial
MAPEO_BLOQUE = {
    "recepcion": ("REC-AL",),
    "centro_culata": ("CUL-01",),
    "banco_culata": ("CUL-02",),
    "lavadora_culata": ("CUL-03",),
    "metrologia_culata": ("CUL-04",),
    "centro_tapa": ("TAP-01",),
    "banco_tapa": ("TAP-02",),
    "lavadora_tapa": ("TAP-03",),
    "control_tapa": ("TAP-04",),
    "recepcion_ciguenal": ("OP-10",),
    "torno_pistas_OP20": ("OP-20-1",),
    "turn_mill_OP30_40_50": ("OP-30", "OP-40", "OP-50"),
    "centro_taladrado_OP60_110": ("OP-60", "OP-110"),
    "celda_induccion_OP70": ("OP-70",),
    "horno_revenido_OP80": ("OP-80",),
    "rectificadora_cbn_OP90": ("OP-90",),
    "torno_extremos_OP100": ("OP-100",),
    "desbarbado_lavado_OP120": ("OP-120",),
    "equilibradora_OP130": ("OP-130",),
    "control_final_OP140": ("OP-140",),
}


def _extraer_centroides(encaje_comercial: dict) -> dict[str, tuple[float, float]]:
    """Calcula el centroide medio (x, y) para cada recurso productivo y SUP-01."""
    elementos = distribucion_elegida.cargar(encaje_comercial)["layout"]["elementos"]
    centroides: dict[str, tuple[float, float]] = {}
    for recurso, prefijos in MAPEO_BLOQUE.items():
        pts = [
            (e["x_m"] + e["ancho_m"] / 2.0, e["y_m"] + e["alto_m"] / 2.0)
            for e in elementos
            if any(
                e["id"].startswith(p) or e.get("canonical_id", "").startswith(p) for p in prefijos
            )
            and not e["id"].endswith("-RES")
        ]
        if not pts:
            raise ValueError(f"No se encontraron bloques para {recurso}")
        centroides[recurso] = (
            sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts),
        )
    sup01_pts = [
        (e["x_m"] + e["ancho_m"] / 2.0, e["y_m"] + e["alto_m"] / 2.0)
        for e in elementos
        if e["id"].startswith("SUP-01")
    ]
    centroides["SUP-01"] = (
        sum(p[0] for p in sup01_pts) / len(sup01_pts),
        sum(p[1] for p in sup01_pts) / len(sup01_pts),
    )
    return centroides


def _matriz_desplazamientos_s(
    centroides: dict[str, tuple[float, float]],
    parque: dict[str, int],
    factor_subzona: float = 0.5,
) -> dict:
    """Calcula tiempos de desplazamiento peatonal (Manhattan / 1,2 m/s)."""
    # Distancia media entre máquinas adyacentes de una misma celda/recurso (m)
    dist_intra_m = {
        "centro_culata": 8.0,
        "metrologia_culata": 6.0,
        "banco_culata": 5.0,
        "lavadora_culata": 6.0,
        "centro_tapa": 7.0,
        "rectificadora_cbn_OP90": 7.0,
    }
    tiempos_intra = {
        r: round(dist_intra_m.get(r, 4.5) / VELOCIDAD_PEATON_M_S, 3) for r in MAPEO_BLOQUE
    }

    # Distancias Manhattan entre centroides de recursos dentro de la misma familia
    inter_m: dict[str, dict[str, float]] = {}
    for r1 in MAPEO_BLOQUE:
        inter_m[r1] = {}
        x1, y1 = centroides[r1]
        for r2 in MAPEO_BLOQUE:
            x2, y2 = centroides[r2]
            if r1 == r2:
                inter_m[r1][r2] = dist_intra_m.get(r1, 4.5)
            else:
                # Factor 0,5 porque en polivalencia cada operario se asigna a subzona contigua
                inter_m[r1][r2] = round(factor_subzona * (abs(x1 - x2) + abs(y1 - y2)), 2)

    # Distancia media de mantenimiento desde SUP-01 ponderada por las 79 máquinas electromecánicas
    x0, y0 = centroides["SUP-01"]
    recursos_elec = [r for r in MAPEO_BLOQUE if r not in RECURSOS_MANUALES]
    total_maquinas_elec = sum(parque[r] for r in recursos_elec)
    dist_media_mant_m = (
        sum(
            (abs(centroides[r][0] - x0) + abs(centroides[r][1] - y0)) * parque[r]
            for r in recursos_elec
        )
        / total_maquinas_elec
    )

    return {
        "velocidad_peaton_m_s": VELOCIDAD_PEATON_M_S,
        "tiempos_intra_celda_s": tiempos_intra,
        "distancias_entre_recursos_m": inter_m,
        "distancia_media_sup01_a_maquinas_m": round(dist_media_mant_m, 2),
        "tiempo_desplazamiento_mantenedor_ida_vuelta_s": round(
            2.0 * dist_media_mant_m / VELOCIDAD_PEATON_M_S, 1
        ),
    }


PLAN_PREVENTIVO_FAMILIAS = (
    ("CNC Aluminio (CUL-01, TAP-01)", 50, 40.0, 56.0, "proceso"),
    ("CNC y CBN Acero (OP-20..60/110, OP-90, OP-100)", 14, 57.0, 72.0, "proceso"),
    ("Lavadoras acuosas (CUL-03, TAP-03, OP-120)", 8, 74.5, 40.0, "proceso"),
    ("Inducción (OP-70, sin análisis térmico/TUS)", 2, 98.0, 48.0, "proceso"),
    ("Hornos de revenido (OP-80, sin TUS ni CFD)", 3, 34.5, 24.0, "proceso"),
    ("Equilibradoras (OP-130, ISO 21940-21)", 2, 40.0, 24.0, "proceso"),
)


def _construir_plan_preventivo(medios_agv: int, medios_tripulados: int) -> dict:
    """Consolida la estimación de preventivo para el parque físico."""
    equipos = (
        *PLAN_PREVENTIVO_FAMILIAS,
        ("AGV/AMR intralogística 5N y taller", medios_agv, 15.0, 20.0, "manutencion"),
        ("Equipos tripulados residuales", medios_tripulados, 15.0, 20.0, "manutencion"),
    )
    familias = []
    for nombre, uds, lv_u, fuera_u, bloque in equipos:
        lv_h = round(uds * lv_u, 1)
        fuera_h = round(uds * fuera_u, 1)
        familias.append(
            {
                "familia": nombre,
                "bloque": bloque,
                "unidades": uds,
                "horas_lv_por_unidad_anuales": lv_u,
                "horas_fuera_turno_por_unidad_anuales": fuera_u,
                "horas_lv_anuales": lv_h,
                "horas_fuera_turno_anuales": fuera_h,
                "horas_totales_anuales": round(lv_h + fuera_h, 1),
            }
        )
    proc_lv = round(sum(f["horas_lv_anuales"] for f in familias if f["bloque"] == "proceso"), 1)
    proc_fuera = round(
        sum(f["horas_fuera_turno_anuales"] for f in familias if f["bloque"] == "proceso"), 1
    )
    total_lv = round(sum(f["horas_lv_anuales"] for f in familias), 1)
    total_fuera = round(sum(f["horas_fuera_turno_anuales"] for f in familias), 1)
    return {
        "activos_totales": sum(f["unidades"] for f in familias),
        "maquinas_proceso": sum(f["unidades"] for f in familias if f["bloque"] == "proceso"),
        "medios_manutencion": sum(f["unidades"] for f in familias if f["bloque"] == "manutencion"),
        "horas_proceso_lv_anuales": proc_lv,
        "horas_proceso_fuera_turno_anuales": proc_fuera,
        "horas_lv_anuales": total_lv,
        "horas_fuera_turno_anuales": total_fuera,
        "horas_totales_anuales": round(total_lv + total_fuera, 1),
        "puestos_equivalentes_lv": round(total_lv / HORAS_ANUALES, 4),
        "puestos_equivalentes_totales": round((total_lv + total_fuera) / HORAS_ANUALES, 4),
        "alcance": (
            "Estimación bottom-up por familia de equipo en 3 turnos (5.640 h/año L-V). "
            "Excluye mantenimiento autónomo diario de nivel 1 (operarios directos) y análisis térmico/TUS/CFD de OP-70/OP-80. "
            "El bloque fuera de turno corresponde a sábados, parada de agosto y campañas OEM/FEM 4.004."
        ),
        "familias": familias,
    }


def calcular() -> dict:
    """Reúne la dotación por turno, los recorridos medios y el plan de preventivo."""
    encaje_comercial = datos.load(ENCAJE_COMERCIAL)
    metodo_sup03 = datos.load(METODO_SUP03)
    intra_auto = datos.load(INTRALOGISTICA_AUTO)

    centroides = _extraer_centroides(encaje_comercial)
    desplazamientos = _matriz_desplazamientos_s(centroides, det.construir_referencia()["parque"])

    # Conciliación expresa de intralogística automatizada (AGV/AMR + residual tripulado vs tripulados previos)
    resumen_auto = intra_auto["resumen_parque_unico_3_turnos"]
    conductores_residuales = datos.load(
        CONDUCTORES_RESIDUALES, pointer="/decision/conductores_turno"
    )
    parque_agv = resumen_auto["agv_amr_parque_fisico_total"]
    tripulado_anterior = resumen_auto["antecedente_conductores_turno_tripulado"]
    intralogistica = {
        "modelo_vigente": "intralogistica_automatizada_agv_amr_con_residual_tripulado",
        "fuente_intralogistica": INTRALOGISTICA_AUTO,
        "parque_unico_agv_amr_3_turnos": {
            "subflotas": resumen_auto["subflotas_automatizadas"],
            "activos_base": resumen_auto["agv_amr_activos_base"],
            "standby_fisico": resumen_auto["agv_amr_standby_fisico"],
            "fisicos_totales": parque_agv,
            "por_subflota": {
                s["id"]: {
                    "activos": s["activos_base"],
                    "standby": s["standby_fisico_n_mas_1"],
                    "fisicos": s["parque_fisico_total"],
                }
                for s in intra_auto["subflotas_agv_amr"]
            },
        },
        "servicios_tripulados_residuales": [
            "muelle_in_y_retornables_s02",
            "muelle_out_residuos_consumibles_incidencias",
        ],
        "antecedente_tripulado": {
            "pares_linea_base": resumen_auto["antecedente_linea_tripulado_pares"],
            "conductores_muelles_almacen_residuos": 3,
            "total_conductores_turno_anterior": tripulado_anterior,
            "reduccion_puestos_turno_vs_anterior": tripulado_anterior - conductores_residuales,
        },
        "criterio_conciliacion": (
            f"El caso de estudio asigna los flujos de almacén 5N y suministro a línea a {parque_agv} "
            "AGV/AMR en un parque común a los tres turnos. El Bloque 2 recoge "
            f"{conductores_residuales} conductores residuales por turno para muelles, residuos, "
            f"consumibles e incidencias, frente a los {tripulado_anterior} del antecedente tripulado."
        ),
        "total_conductores_turno_base": conductores_residuales,
    }

    mantenimiento = {
        "especialidades_por_turno": {
            "mecanico_hidraulico_neumatico": 1,
            "electrico_electronico_cnc": 1,
            "polivalente_preventivo_correctivo": 1,
            "total": 3,
        },
        # Una contrapesada por conductor
        "plan_preventivo_estimado": _construir_plan_preventivo(parque_agv, conductores_residuales),
    }

    calidad_y_utillaje = {
        "calidad_por_turno": {
            "tecnico_laboratorio_sup03": int(
                metodo_sup03["laboratorio_sup03"]["carga_humana_total"][
                    "dotacion_recomendada_sup03_por_turno"
                ]
            ),
            "verificador_calidad_planta": 1,
            "total": 2,
        },
        "utillaje_y_coordinacion_por_turno": {
            "tecnico_utillaje_preajuste_sup04": 1,
            "coordinador_jefe_turno": 1,
            "total": 2,
        },
    }

    indirectos_base = (
        intralogistica["total_conductores_turno_base"]
        + mantenimiento["especialidades_por_turno"]["total"]
        + calidad_y_utillaje["calidad_por_turno"]["total"]
        + calidad_y_utillaje["utillaje_y_coordinacion_por_turno"]["total"]
    )

    directos = sum(PUESTOS_DIRECTOS.values())
    total = directos + indirectos_base
    resumen_plantilla_turno = {
        "perfil_operativo_recomendado": {
            "id": "reparto_por_turno",
            "directos_por_turno": directos,
            "indirectos_por_turno": indirectos_base,
            "total_taller_por_turno": total,
            "encaja_en_sup08_108": total <= 108,
            "holgura_frente_a_108": 108 - total,
            "antecedente_tripulado_total_turno": total
            - conductores_residuales
            + tripulado_anterior,
            "justificacion": (
                "Directos del reparto por turno, con las pausas a cargo de los relevistas, e indirectos "
                f"conciliados con {conductores_residuales} conductores residuales."
            ),
        },
        "desglose_indirectos_base": {
            "intralogistica_total": intralogistica["total_conductores_turno_base"],
            "mantenimiento": mantenimiento["especialidades_por_turno"]["total"],
            "calidad": calidad_y_utillaje["calidad_por_turno"]["total"],
            "utillaje_y_coordinacion": calidad_y_utillaje["utillaje_y_coordinacion_por_turno"][
                "total"
            ],
            "total": indirectos_base,
        },
    }

    return {
        "estado": "dotacion_por_turno",
        "layout_referencia": distribucion_elegida.identificador(),
        "reglas_turno": {
            "duracion_turno_h": 8.0,
            "turnos_dia": 3,
            "pausas_turno_min": list(PAUSAS_TURNO_MIN),
            "pausa_reglamentaria_min": sum(PAUSAS_TURNO_MIN),
            "solape_relevo_min": 10,
            "velocidad_peaton_m_s": VELOCIDAD_PEATON_M_S,
        },
        "desplazamientos": desplazamientos,
        "intralogistica_conciliada": intralogistica,
        "mantenimiento": mantenimiento,
        "calidad_y_utillaje": calidad_y_utillaje,
        "resumen_plantilla_turno": resumen_plantilla_turno,
    }


def main() -> None:
    """Calcula la dotación por turno y la publica en SQLite."""
    res = calcular()
    datos.save(DESTINO, res)
    r = res["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    print(
        f"Perfil operativo: {r['directos_por_turno']} dir + {r['indirectos_por_turno']} ind = "
        f"{r['total_taller_por_turno']} personas/turno (encaja SUP-08 108: {r['encaja_en_sup08_108']})"
    )


if __name__ == "__main__":
    main()
