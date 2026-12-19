"""Contrasta demanda de almacén y servicio residual con resultados existentes."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "infra"))
import almacen_datos as datos  # noqa: E402
import dimensionar_intralogistica_u45 as des  # noqa: E402

INTRA = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
RESIDUAL = "data/fabricacion/resultados/conductores-residuales-u45.json"


def calcular() -> dict:
    intra = datos.load(INTRA)
    alm = intra["desglose_cargas_y_flujos_u45"]["almacenes_5n"]
    horas = intra["parametros_base"]["apertura_h_anuales"]
    # El 85 % es un umbral de planificación, no disponibilidad humana medida.
    umbral = intra["parametros_base"]["tope_utilizacion_operativa_pct"] / 100
    zonas = {}
    for zona in ("ent", "pt"):
        fila = alm[f"alm_{zona}"]
        zonas[zona] = {
            "viajes_ano": fila["ciclos_efectivos_ano"],
            "ciclo_s": fila["ciclo_ponderado_s"],
            "horas_ano": fila["ciclos_efectivos_ano"]
            * fila["ciclo_ponderado_s"]
            / 3600,
        }
    sensibilidad = {}
    # Los factores exploran tiempos humanos desconocidos; no son mediciones.
    for factor in (1.0, 1.25, 1.5):
        cargas = {z: f["horas_ano"] * factor / horas for z, f in zonas.items()}
        sensibilidad[str(factor)] = {
            "carga_por_zona": cargas,
            "minimo_por_zona_al_umbral": {
                z: math.ceil(c / umbral) for z, c in cargas.items()
            },
            "ocupacion_2_ent_1_pt_pct": {
                z: 100 * c / n for (z, c), n in zip(cargas.items(), (2, 1), strict=True)
            },
            "ocupacion_2_ent_2_pt_pct": {z: 100 * c / 2 for z, c in cargas.items()},
            "ocupacion_pool_3_pct": 100 * sum(cargas.values()) / 3,
        }
    residual = datos.load(RESIDUAL)
    colas = {}
    for factor in (1.0, 1.25, 1.5):
        for dotacion in ("2+1", "2+2"):
            colas[f"{dotacion}_factor_{factor}"] = {}
            for zona, activos in zip(
                ("ent", "pt"), (2, 1 if dotacion == "2+1" else 2), strict=True
            ):
                fila = alm[f"alm_{zona}"]
                spec = des.SubflotaSpec(
                    id=zona,
                    activos=activos,
                    standby=0,
                    carga_ciclo_eq=fila["carga_equivalente_pares"] * factor,
                    viajes_anuales=fila["ciclos_efectivos_ano"],
                    ciclo_medio_s=fila["ciclo_ponderado_s"] * factor,
                    cv_ciclo=0.18,
                )
                colas[f"{dotacion}_factor_{factor}"][zona] = des._simular_subflota_des(
                    spec,
                    con_standby=False,
                    carga_oportunidad_pct=0.0,
                    disp_tecnica=1.0,
                    baja_prolongada_h=0.0,
                    apertura_h=horas,
                )
    referencia = des._simular_5n_dos_zonas_des(alm, horas)[
        "nominal_con_carga_y_disponibilidad"
    ]
    return {
        "apertura_h_ano": horas,
        "umbral_planificacion": umbral,
        "zonas": zonas,
        "sensibilidad_tiempos": sensibilidad,
        "colas_tripuladas": colas,
        "referencia_automatica": referencia,
        "residual_s4": residual["escenarios"]["S4_estres_combinado"],
        "horizonte_residual": residual["horizonte"],
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
