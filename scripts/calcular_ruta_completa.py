"""Escenario de ruta: corte, auxiliares, residencia y ocupación separados.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_ruta_completa.py.
No adopta capacidades ni introduce tiempos en la simulación de planta.
"""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/fabricacion"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def main():
    inputs = read("data/fabricacion/operaciones-estudio.json")
    guide = read(inputs["fuentes"]["toolguide"])["consultas"]
    process = read(inputs["fuentes"]["procesos"])
    journals = read("data/fabricacion/tiempos-munones-previos-ideales.json")["zonas"]

    def guide_time(prefix):
        matches = [x for x in guide if x["operacion"].startswith(prefix)]
        assert len(matches) == 1, prefix
        m, s = matches[0]["resultado_primero"]["tiempo_toolguide"].split()[0].split(":")
        return 60 * float(m) + float(s)

    def feed_time(length, diameter, vc, fn):
        return 60 * length / (1000 * vc / (math.pi * diameter) * fn)

    results = []
    for op in inputs["operaciones"]:
        model, base = op["modelo"], op["base"]
        if model == "manual":
            t = base
        elif model == "inferior":
            t = guide_time("Planeado del plano inferior de culata")
        elif model == "cierres":
            # Las dos consultas de cierres ya están identificadas por huella.
            # Retirada local: 6 recorridos supuestos de 20 mm a 600 mm/min.
            t = (
                sum(
                    guide_time(x["operacion"])
                    for x in guide
                    if "huella" in x["operacion"].lower()
                    and "cierre" in x["operacion"].lower()
                )
                + 12
            )
            assert t > 12, "No se localizaron consultas de cierres"
        elif model == "fresado_laterales":
            lateral_toolguide = read(
                "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-lateral-ra-2026-11-02.json"
            )
            t = 2 * lateral_toolguide["resultado"]["tiempo_s_por_lateral"]
        elif model == "laterales":
            lateral = read("data/fabricacion/cierre-geometria-proceso.json")["intencion_1"]
            # Solo los dominios medidos de la esfera; queda reserva fuera.
            t = 60 * lateral["area_barrida_centros_mm2"] * (
                lateral["capas_desbaste"] / lateral["pasos_mm"][0]
                + 1 / lateral["pasos_mm"][1]
            ) / lateral["avance_mm_min"]
        elif model == "recorrido":
            t = feed_time(
                base["L_mm"], base["D_mm"], base["vc"], base["z"] * base["fz"]
            )
        elif model == "torneado":
            t = feed_time(base["L_mm"], base["D_mm"], base["vc"], base["fn"])
        elif model == "guias":
            t = 8 * (feed_time(16, 5.8, 80, 0.1) + feed_time(16, 6.005, 30, 0.05))
        elif model == "cajas":
            t = read("data/fabricacion/tiempos-cajas-preliminares.json")[
                "tiempo_corte_ocho_cajas_s"
            ]
        elif model == "apoyos":
            t = 2 * sum(
                feed_time(z["longitud_mm"], 64.6, 175, 0.30)
                for z in journals
                if z["familia"] == "apoyo"
            )
        elif model == "excentrico_desarrollado":
            pins = read("data/fabricacion/comprobacion-montaje-excentrico.json")[
                "cierre_areas_B_D_E_F"
            ]["area_F_secuencia_y_tiempos"]["cuatro_munequillas_CIG_02M"]
            t = pins["corte_premecanizado_D60_6_s"]
            assert op["auxiliares_s"] == pins["auxiliares_desglosados_s"]
            assert abs(
                t + pins["auxiliares_total_s"]
                - pins["residencia_premecanizado_D60_6_s_pieza"]
            ) < 1e-6
        elif model == "taladros":
            t = sum(
                x["tiempo_avance_nominal_s"]
                for x in read(
                    "data/fabricacion/tiempos-taladros-ciguenal-preliminares.json"
                )["bocas"]
            )
        elif model == "desbarbado":
            added = process["desbarbado_inspeccion_evacuacion"]["tiempos_anadidos_s"]
            t = (
                process["desbarbado_inspeccion_evacuacion"][
                    "herramienta_UT_CIG_DEB_01"
                ]["tiempo_de_las_ocho_bocas_s"]
                + sum(added.values())
            )
        elif model == "induccion":
            t = (
                process["induccion"]["tiempo_preliminar_s"][
                    "total_sin_revenido_ni_manipulacion"
                ]
                + 90
                + 180
            )
        elif model == "rectificado":
            t = process["rectificado"]["tiempo_de_los_nueve_munones_s"]
        elif model == "equilibrado":
            t = 120 + feed_time(500, 10, 120, 3 * 0.03)
        elif model.startswith("lavado_"):
            family = "culata" if model.endswith("culata") else "ciguenal"
            t = read("data/fabricacion/ocupacion-lavado-preliminar.json")[family][
                "residencia_s_pieza"
            ]
        else:
            raise ValueError(model)
        assert math.isfinite(t) and t >= 0
        residence = t + sum(op["auxiliares_s"].values())
        batch = op["lote"]
        preparation_batch = batch if batch > 1 else 20
        results.append(
            {
                "id": op["id"],
                "recurso": op["recurso"],
                "caso": op["caso"],
                "proceso_s": round(t, 3),
                "auxiliares_s": op["auxiliares_s"],
                "residencia_s_pieza": round(residence, 3),
                "intervalo_escenario_s": [round(residence * f, 3) for f in (0.8, 1.5)],
                "piezas_simultaneas": batch,
                "ocupacion_s_ciclo": round(residence, 3),
                "ocupacion_equivalente_s_pieza": round(residence / batch, 3),
                "preparacion_s_lote": op["preparacion_s_lote"],
                "piezas_lote_preparacion": preparation_batch,
                "preparacion_amortizada_s_pieza": op["preparacion_s_lote"]
                / preparation_batch,
            }
        )
    assert len({x["id"] for x in results}) == len(results)
    cases = read("data/fabricacion/casos-comprobacion-amarres.json")[
        "definicion_operativa"
    ]
    assert all(x["caso"] in cases for x in results)
    totals = {}
    for family in ("CUL", "CIG"):
        selected = [x for x in results if x["id"].startswith(family)]
        totals[family] = {
            "residencia_secuencial_s_sin_colas": round(
                sum(x["residencia_s_pieza"] for x in selected), 3
            ),
            "preparacion_amortizada_s_pieza": sum(
                x["preparacion_amortizada_s_pieza"] for x in selected
            ),
            "adicion_no_resuelta": "R de receta térmica y espera de lote"
            if family == "CIG"
            else "esperas por recursos",
            "consumo": (
                "Incluye la residencia de estudio de CIG-02M hasta Ø60,6 mm. "
                "Excluye el antecedente axial y el acabado a Ø60,0 mm. "
                "R y la espera de lote van aparte. No es tiempo adoptable."
                if family == "CIG"
                else "Dimensiona el planeado de los dos planos de junta laterales F004/F251 según ToolGuide con preforma de rebajes fundidos R6 y reserva localizada en juntas. La alternativa previa de microfresado Ø5 y EDM queda como antecedente de contraste."
            ),
            "ocupacion_por_recurso_s_pieza": {
                resource: round(
                    sum(
                        x["ocupacion_equivalente_s_pieza"]
                        for x in selected
                        if x["recurso"] == resource
                    ),
                    3,
                )
                for resource in sorted({x["recurso"] for x in selected})
            },
        }
    output = {
        "estado": inputs["estado"],
        "entrada": "data/fabricacion/operaciones-estudio.json",
        "modelo": "Sumas secuenciales sin solape de una pieza; lavado CIG paralelo de seis. Ocupación dividida por lote solo en recurso compartido. Preparación separada.",
        "limites": inputs["escenarios"],
        "operaciones": results,
        "totales": totals,
    }
    thermal = process["bano_horno"]["horno"]
    output["escenario_bano_horno_calculado"] = {
        "fuente": "data/fabricacion/soluciones-procesos-posteriores.json#/bano_horno",
        "condiciones": "data/fabricacion/condiciones-bano-horno.json",
        "tramos_R_s": thermal["tramos_R_s"],
        "R_estudio_s": round(thermal["R_estudio_s"], 3),
        "naturaleza_R": thermal["naturaleza_R"],
        "base_tabla_CIG_s": totals["CIG"]["residencia_secuencial_s_sin_colas"],
        "residencia_tabla_CIG_con_R_estudio_s": round(
            totals["CIG"]["residencia_secuencial_s_sin_colas"]
            + thermal["R_estudio_s"], 3
        ),
        "limite": "R se suma a la residencia que ya consume el premecanizado desarrollado de CIG-02M hasta Ø60,6 mm. No incluye el antecedente axial, ni el acabado a Ø60,0 mm, ni colas ni retenciones. No es ciclo medido, tiempo adoptable ni capacidad industrial.",
        "transferido_a_planta": False,
    }
    # CIG-02M integrado: premecanizado desarrollado hasta Ø60,6 mm.
    # El avance axial ideal y el acabado a Ø60,0 mm no entran en la suma.
    eccentric = next(x for x in results if x["id"] == "CIG-02M")
    remaining_cig = [x for x in results if x["id"].startswith("CIG") and x["id"] != "CIG-02M"]
    exc_input = next(x for x in inputs["operaciones"] if x["id"] == "CIG-02M")
    antecedent = exc_input["antecedente_no_sumado"]
    antecedent_cut = 2 * sum(
        feed_time(z["longitud_mm"], 60.6, 120, 0.20)
        for z in journals
        if z["familia"] == "munequilla"
    )
    antecedent_residence = antecedent_cut + sum(antecedent["auxiliares_s"].values())
    exc_closure = read("data/fabricacion/comprobacion-montaje-excentrico.json")
    area_f_cig02m = exc_closure["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"]["cuatro_munequillas_CIG_02M"]
    assert exc_closure["tiempo_adoptable_CIG_02M_s"] is None
    assert abs(eccentric["proceso_s"] - area_f_cig02m["corte_premecanizado_D60_6_s"]) < 1e-6
    assert abs(eccentric["residencia_s_pieza"] - area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"]) < 1e-6
    residencia_resto_s = round(sum(x["residencia_s_pieza"] for x in remaining_cig), 3)
    prep_resto_s = sum(x["preparacion_amortizada_s_pieza"] for x in remaining_cig)
    output["ciguenal_sin_montaje_excentrico_acreditado"] = {
        "operacion_sin_tiempo_adoptable": "CIG-02M",
        "evidencia": "data/fabricacion/comprobacion-montaje-excentrico.json",
        "residencia_resto_escenario_s": residencia_resto_s,
        "preparacion_resto_escenario_s_pieza": prep_resto_s,
        "ocupacion_resto_por_recurso_s_pieza": {
            resource: round(sum(x["ocupacion_equivalente_s_pieza"] for x in remaining_cig if x["recurso"] == resource), 3)
            for resource in sorted({x["recurso"] for x in remaining_cig})
        },
        "antecedente_CIG_02M_no_sumado": {
            "proceso_s": round(antecedent_cut, 3),
            "auxiliares_s": antecedent["auxiliares_s"],
            "residencia_s_pieza": round(antecedent_residence, 3),
            "herramienta": antecedent["herramienta"],
            "condiciones": antecedent["condiciones"],
            "criterio": antecedent["criterio"],
        },
        "residencia_CIG_02M_consumida_s": eccentric["residencia_s_pieza"],
        "ocupacion_CIG_02M_consumida_s": eccentric["ocupacion_equivalente_s_pieza"],
        "preparacion_CIG_02M_s_lote": eccentric["preparacion_s_lote"],
        "tiempo_adoptable_CIG_02M_s": None,
        "expresion_residencia_s": "residencia_resto_escenario_s + residencia_CIG_02M_premecanizado_D60_6 + R + esperas_y_retenciones",
        "criterio": "Los totales del cigüeñal consumen una sola vez la residencia de premecanizado hasta Ø60,6 mm. El antecedente axial no se suma. El acabado a Ø60,0 mm queda en alternativa_excluida_acabado_D60_0. tiempo_adoptable_CIG_02M_s sigue vacío.",
        "antecedente_secuencial_con_fila_axial_s": round(
            residencia_resto_s + antecedent_residence, 3
        ),
        "alternativa_excluida_acabado_D60_0": {
            "corte_total_con_acabado_s": area_f_cig02m["corte_con_acabado_D60_0_s"],
            "corte_acabado_respecto_del_premecanizado_s": round(
                area_f_cig02m["corte_con_acabado_D60_0_s"]
                - area_f_cig02m["corte_premecanizado_D60_6_s"],
                3,
            ),
            "residencia_s_pieza": area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"],
            "lectura": "5532,099 s es el corte total con el acabado incluido. La diferencia contra 4773,833 s es solo el corte de acabado; no se suma otra vez el premecanizado ni los auxiliares.",
            "motivo": "Ese acabado retira la reserva radial de 0,30 mm que la secuencia vigente deja para CIG-04 después de la inducción.",
        },
        "propuesta_excentrica_desarrollada_A_F": {
            "evidencia_geometrica": "data/fabricacion/geometria-montaje-excentrico-fusion.json#/c_pendientes_c1_c6_1212",
            "evidencia_mecanica_y_tiempos": "data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F",
            "rpm_estudio": 240.0,
            "intervalo_rpm_estudio": [180.0, 300.0],
            "corte_premecanizado_D60_6_s": area_f_cig02m["corte_premecanizado_D60_6_s"],
            "corte_con_acabado_R08_D60_0_s": area_f_cig02m["corte_con_acabado_D60_0_s"],
            "auxiliares_desglosados_s": area_f_cig02m["auxiliares_desglosados_s"],
            "residencia_CIG_02M_premecanizado_D60_6_s": area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"],
            "residencia_CIG_02M_con_acabado_D60_0_s": area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"],
            "preparacion_CIG_02M_s_lote": area_f_cig02m["preparacion_s_lote"],
            "preparacion_CIG_02M_amortizada_s_pieza": area_f_cig02m["preparacion_amortizada_s_pieza"],
            "residencia_secuencial_CIG_con_premecanizado_1212_s_sin_R": round(
                residencia_resto_s + area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"], 3
            ),
            "residencia_secuencial_CIG_con_acabado_1212_s_sin_R": round(
                residencia_resto_s + area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"], 3
            ),
            "acabado_D60_0_consumido_por_totales": False,
            "preparacion_total_CIG_amortizada_s_pieza": prep_resto_s + area_f_cig02m["preparacion_amortizada_s_pieza"],
        },
    }
    assert abs(
        output["totales"]["CIG"]["residencia_secuencial_s_sin_colas"]
        - (residencia_resto_s + eccentric["residencia_s_pieza"])
    ) < 1e-6
    finish_cut = (
        area_f_cig02m["corte_con_acabado_D60_0_s"]
        - area_f_cig02m["corte_premecanizado_D60_6_s"]
    )
    assert abs(
        area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"]
        - area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"]
        - finish_cut
    ) < 1e-6
    # La alternativa CNC+EDM sustituye el barrido parcial de la esfera;
    # no se suman escenarios laterales distintos.
    lateral = read("data/fabricacion/tiempos-laterales-desarrollados.json")
    edm = read("data/fabricacion/comprobacion-edm-laterales.json")
    cnc = lateral["CNC_conocido"]
    replaced = next(x for x in results if x["id"] == "CUL-01.3")
    others = [x for x in results if x["id"].startswith("CUL") and x != replaced]
    return_transfer = lateral["continuacion"]["retorno_EDM_a_cierres"]
    known_residence = sum(x["residencia_s_pieza"] for x in others) + cnc["residencia_secuencial_s"] + return_transfer["duracion_s"]
    known_setup = sum(x["preparacion_amortizada_s_pieza"] for x in others) + cnc["preparacion_amortizada_s"]
    proposed_order=[x["id"] for x in results if x["id"].startswith("CUL")]
    closures=proposed_order.index("CUL-01.2");laterals=proposed_order.index("CUL-01.3")
    proposed_order[closures],proposed_order[laterals]=proposed_order[laterals],proposed_order[closures]
    output["alternativa_laterales_sin_ciclo_cerrado"] = {
        "evidencia": "data/fabricacion/tiempos-laterales-desarrollados.json",
        "continuacion": "data/fabricacion/comprobacion-edm-laterales.json",
        "operacion_base_excluida": replaced["id"],
        "orden_operaciones_CUL": proposed_order,
        "precedencia": "Inferior CUL-01.1 antes de laterales CUL-01.3(CNC+EDM), conservando cierres brutos para sus aprietes; despues retorno y CUL-01.2, distribucion y alojamientos. No cambiar el orden numerico de identificadores ni sumar la esfera parcial.",
        "retorno_EDM_a_cierres": return_transfer,
        "tiempo_total_s": None,
        "CNC_laterales": cnc,
        "subtotal_conocido_culata": {
            "operaciones_restantes": [x["id"] for x in others],
            "residencia_secuencial_s_sin_EDM_ni_colas": known_residence,
            "preparacion_amortizada_s_sin_EDM": known_setup,
            "preparacion_EDM_amortizada_s_pieza": edm["planificacion_temporal"]["preparacion"]["amortizada_s_pieza"],
            "preparacion_amortizada_s_con_EDM": known_setup + edm["planificacion_temporal"]["preparacion"]["amortizada_s_pieza"],
            "condicion_preparacion_EDM": "Hipotesis de 90 min por lote de 20 piezas; no incluye fabricacion ni control de electrodos.",
            "alcance": "Subtotal de la alternativa: otras operaciones CUL del escenario mas CNC lateral desarrollado y900s de retorno EDM-CNC hipotetico. No incluye residencia EDM ni acredita cobertura/capacidad de las otras operaciones. No es tiempo total de pieza ni dato medido.",
        },
        "terminos_no_resueltos": {
            "residencia_EDM_s": None,
            "ocupacion_EDM_s": None,
            "fabricacion_control_electrodos_amortizada_s": None,
            "esperas_por_recursos_s": None,
        },
        "expresion_residencia_culata": "subtotal_conocido_culata.residencia_secuencial_s_sin_EDM_ni_colas + T_residencia_EDM + T_esperas_recursos",
        "tiempo_edm_s": edm["tiempo"]["valor_s"],
        "planificacion_EDM": "data/fabricacion/comprobacion-edm-laterales.json#/planificacion_temporal",
        "criterio": "La tabla numérica usa el barrido parcial medido de la esfera como referencia. Esta alternativa lo excluye una sola vez y enlaza el CNC desarrollado. T_EDM_laterales agrupa trabajo de varios recursos; no sumarlo íntegro como residencia de pieza ni duplicar transferencia, preparación o fabricación de electrodos. El subtotal no es una reducción de ciclo demostrada; los términos desconocidos no son cero.",
    }
    # Cribas de viabilidad: no sustituyen tiempos por trayectorias no verificadas.
    limits = inputs["limites_esenciales"]
    area = sum(limits["lateral"]["areas_planas_mm2"])
    vf = 1000 * 100 / (math.pi * 5) * 2 * 0.02
    mass = limits["excentrico"]["volumen_preforma_mm3"] * 7.8e-6
    rpm = 1000 * 120 / (math.pi * 60.6)
    eccentricity = 0.044
    friction_torque = 2 * 15000 * 0.15 * 0.032
    cutting_torque = 3000 * 0.0303
    output["cribas_limites_esenciales"] = {
        "acabado_plano_por_area_s": round(60 * area / (0.1 * vf), 3),
        "alcance_area": "Solo A/p de acabado plano; excluye desbaste, bordes, entradas, huecos y transiciones. No es tiempo de operación ni cota rigurosa de trayectoria.",
        "masa_preforma_kg": mass,
        "rpm_a_vc120": rpm,
        "fuerza_desequilibrio_sin_contrapeso_N": mass * eccentricity * (rpm * math.pi / 30) ** 2,
        "diametro_cota_giro_pieza_mm": 2 * math.hypot(78, 80 + 44),
        "par_friccion_dos_platos_Nm": friction_torque,
        "par_corte_nominal_Nm": cutting_torque,
        "margen_par_frente_carga_doble_Nm": friction_torque - 2 * cutting_torque,
        "limite": "Densidad uniforme 7800 kg/m3; centro de volumen próximo al eje principal. Cota de giro por caja de preforma, sin útil. Fricción 0,15 y radio eficaz 32 mm supuestos, reparto ideal de par. El par de corte de esta criba usa la hipótesis histórica de 3000 N, no las fuerzas Kienzle del premecanizado desarrollado. No acredita giro, sincronismo ni rpm admisibles.",
        "revenido": "Salir en 54–58 HRC no omite el revenido. R = carga + calentamiento + permanencia + enfriamiento + descarga; ocupación equivalente R/B solo con B piezas simultáneas y recurso definido. 7200 s sería únicamente la permanencia de la hipótesis 170 °C/2 h, no R completo ni receta ratificada.",
    }
    (DATA / "tiempos-ruta-estudio.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(totals, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
