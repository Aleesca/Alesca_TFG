"""Comparación parcial de dotaciones y costes de manutención U-45."""

import json
import sys
from pathlib import Path

import almacen_datos as datos
import cuadrante_anual_u45 as cuad
import dimensionar_relevistas_u45 as relevos

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fabricacion"))
import calcular_costes_estanterias_manutencion as equipos  # noqa: E402


def calcular():
    laboral = datos.load(cuad.COSTES_LABORAL)
    escenarios, _ = cuad._calcular_escenarios(
        laboral, datos.load(cuad.VALIDACION_SUP08)
    )
    caso = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]
    apertura = laboral["parametros_internos_nivel_1"]["apertura_h_anuales"]
    jornada = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[0]]["parametros"][
        "jornada_h"
    ]
    ausencia = caso["ausencia"]
    casos = {}
    for nombre, grupos in {
        "automatico_2_residuales": {"muelles_auxiliares": (2, "manutencion")},
        "automatico_3_residuales": {"muelles_auxiliares": (3, "manutencion")},
        "tripulado_2_residuales_4_almacen": {
            "muelles_auxiliares": (2, "manutencion"),
            "almacen_ent_pt": (4, "manutencion"),
        },
        "tripulado_3_residuales_4_almacen": {
            "muelles_auxiliares": (3, "manutencion"),
            "almacen_ent_pt": (4, "manutencion"),
        },
    }.items():
        resultado = relevos.calcular(grupos)["grupos"]
        for grupo, (n, _) in grupos.items():
            g = resultado[grupo]
            g["titulares_nomina_sin_ausencias"] = cuad.nomina_rol(
                n, 0, apertura, jornada
            )
            g["titulares_nomina_con_reserva"] = cuad.nomina_rol(
                n, 0, apertura, jornada, ausencia
            )
            g["coste_titulares_y_relevistas_eur_ano"] = round(
                (
                    g["titulares_nomina_con_reserva"]["personas_nomina"]
                    + g["nomina_reserva_ausencias"]["personas_nomina"]
                )
                * g["coste_unitario_eur"],
                2,
            )
        casos[nombre] = {
            "grupos": resultado,
            "nomina_eur_ano": round(
                sum(
                    g["coste_titulares_y_relevistas_eur_ano"]
                    for g in resultado.values()
                ),
                2,
            ),
        }
    coste = equipos.calcular_modelo(equipos._leer_entradas())
    partidas = {p["id"]: p["importe_eur"] for p in coste["partidas"]}
    comun = coste["capex_lectura_eur"] - partidas["ALM_5N_RETRACTIL"]
    comun_licencia = coste["licencia_eur_ano"] - 5 * equipos.LICENCIA
    anual_comun = comun * equipos.COEF + comun_licencia
    referencia_tripulada = 5 * equipos.RETRACTIL
    economia = {}
    for nombre, extra, lic in (
        ("automatico_2_residuales", 0, 5),
        ("automatico_3_residuales", equipos.RESIDUAL, 5),
        ("tripulado_2_residuales_4_almacen", 0, 0),
        ("tripulado_3_residuales_4_almacen", equipos.RESIDUAL, 0),
    ):
        # El umbral compara con el almacén tripulado que tiene los mismos conductores residuales.
        manual = casos[nombre.replace("automatico", "tripulado").removesuffix("_4_almacen") + "_4_almacen"][
            "nomina_eur_ano"
        ]
        nomina = casos[nombre]["nomina_eur_ano"]
        economia[nombre] = {
            "capex_comun_eur": comun,
            "capex_diferencial_con_referencia_tripulada_eur": referencia_tripulada
            + extra,
            "anualidad_comun_eur": round(anual_comun, 2),
            "amortizacion_diferencial_referencia_eur": round(
                (referencia_tripulada + extra) * equipos.COEF, 2
            ),
            "licencias_diferenciales_eur_ano": round(lic * equipos.LICENCIA, 2),
            "nomina_eur_ano": nomina,
            "anualidad_parcial_referencia_eur": round(
                anual_comun
                + (referencia_tripulada + extra) * equipos.COEF
                + lic * equipos.LICENCIA
                + nomina,
                2,
            ),
            "umbral_sobrecoste_5_autonomas_eur": round(
                (manual - nomina - lic * equipos.LICENCIA) / equipos.COEF,
                2,
            )
            if lic
            else None,
        }
    return {"casos": casos, "economia": economia, "ausencia": ausencia}


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
