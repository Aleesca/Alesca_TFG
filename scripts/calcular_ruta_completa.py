"""Escenario de ruta: corte, auxiliares, residencia y ocupación separados.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_ruta_completa.py.
No adopta capacidades ni introduce tiempos en la simulación de planta.
"""

import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/fabricacion"


def read(path):
    return _datos_sqlite.load(ROOT / path)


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
            lateral_toolguide = read(inputs["fuentes"]["toolguide_lateral_ra"])
            # Planeado de bocas (25,369 s * 2) + desahogo local extremo con fresa Ø25 (6 s * 2 = 12 s)
            t = 2 * lateral_toolguide["resultado"]["tiempo_s_por_lateral"] + 12.0
        elif model == "fresado_juntas_nominal":
            geometry = read("data/fabricacion/interfaces-laterales-culata.json")
            length = abs(
                geometry["fresado"]["centros_x_mm"][1]
                - geometry["fresado"]["centros_x_mm"][0]
            )
            assert math.isclose(length, base["longitud_por_pasada_mm"])
            assert all(
                r["reserva_fuera_barrido_mm3"] < 1e-6 for r in geometry["resultados"]
            )
            t = (
                60
                * length
                * base["pasadas_totales"]
                / (base["rpm"] * base["filos"] * base["fz_mm"])
            )
        elif model == "laterales":
            lateral = read("data/fabricacion/cierre-geometria-proceso.json")[
                "intencion_1"
            ]
            # Solo los dominios medidos de la esfera; queda reserva fuera.
            t = (
                60
                * lateral["area_barrida_centros_mm2"]
                * (
                    lateral["capas_desbaste"] / lateral["pasos_mm"][0]
                    + 1 / lateral["pasos_mm"][1]
                )
                / lateral["avance_mm_min"]
            )
        elif model == "recorrido":
            t = feed_time(
                base["L_mm"], base["D_mm"], base["vc"], base["z"] * base["fz"]
            )
        elif model == "torneado":
            t = feed_time(base["L_mm"], base["D_mm"], base["vc"], base["fn"])
            if op["id"] == "CIG-01":
                milling = read("data/fabricacion/cajeras-arrastre-ciguenal.json")["fresado_estudio"]
                t += milling["corte_cuatro_s"]
                assert all(op["auxiliares_s"]["cajeras_" + k] == v for k, v in milling["auxiliares_s"].items())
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
            assert (
                abs(
                    t
                    + pins["auxiliares_total_s"]
                    - pins["residencia_premecanizado_D60_6_s_pieza"]
                )
                < 1e-6
            )
        elif model == "taladros":
            t = sum(
                x["tiempo_avance_nominal_s"]
                for x in read(
                    "data/fabricacion/tiempos-taladros-ciguenal-preliminares.json"
                )["bocas"]
            )
        elif model == "desbarbado":
            added = process["desbarbado_inspeccion_evacuacion"]["tiempos_anadidos_s"]
            t = process["desbarbado_inspeccion_evacuacion"][
                "herramienta_UT_CIG_DEB_01"
            ]["tiempo_de_las_ocho_bocas_s"] + sum(added.values())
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
            pockets = read("data/fabricacion/equilibrado-estudio.json")["bolsillos"]
            diameter = base["diametro_fresa_mm"]
            pitch = base["paso_helice_mm"]
            feed = base["avance_centro_mm_min"]
            assert diameter > 0 and pitch > 0 and feed > 0
            assert math.isclose(feed, base["rpm"] * base["filos"] * base["fz_mm"])
            assert len(pockets) == base["numero_bolsillos"]
            length = 0.0
            for pocket in pockets:
                assert 0 < diameter < pocket["diametro_mm"]
                radius = (pocket["diametro_mm"] - diameter) / 2
                turns = pocket["profundidad_mm"] / pitch
                assert math.isclose(turns, round(turns))
                circumference = 2 * math.pi * radius
                length += radius + turns * math.hypot(circumference, pitch) + circumference
            t = base["mediciones_s"] + 60 * length / feed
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
        # CIG-06: cuatro cestas completas, próximas al lote de 20 de la ruta.
        # Es una hipótesis de planificación independiente de la carga de cesta.
        preparation_batch = 24 if op["id"] == "CIG-06" else (batch if batch > 1 else 20)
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
                else "Definicion nominal de culata para simulacion; CUL-01.3 usa huellas funcionales completas, PF-CUL-J y cuatro pasadas de estudio con plato funcional D63."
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
        "limites_cierre_ciguenal": [
            "CIG-01 incluye una vez el fresado R3 y sus auxiliares de estudio, además del torneado equivalente; requiere eje C y herramienta motorizada axial.",
            "CIG-02E incluye retirar las cajeras y la reserva local del cono del quinto apoyo; su recorrido equivalente no acredita el tiempo específico de esa transición ni el amarre sobre apoyos Ø64,6.",
            "CIG-02M usa un presupuesto académico de auxiliares por evento, no un ciclo medido ni capacidad de máquina.",
            process["desbarbado_inspeccion_evacuacion"]["paso_a_induccion"]["consecuencia"],
            "La presión 0,45±0,05 MPa del ejemplo no está ratificada por el manual UCON para ducha abierta; mezcla y ducha no cualificadas. No cambia el tiempo térmico de estudio ni acredita HRC o d450.",
            "R es residencia térmica de estudio separada de inducción. Ocupación compartida, lote y carga de horno no definidos: número de hornos sin determinar y capacidad térmica total de planta sin cerrar.",
        ],
        "estado": inputs["estado"],
        "entrada": "data/fabricacion/operaciones-estudio.json",
        "modelo": "Sumas secuenciales sin solape de una pieza; lavado CIG paralelo de seis. Ocupación dividida por lote solo en recurso compartido. Preparación separada.",
        "limites": inputs["escenarios"],
        "operaciones": results,
        "totales": totals,
        "paso_desbarbado_a_induccion": process["desbarbado_inspeccion_evacuacion"]["paso_a_induccion"],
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
            totals["CIG"]["residencia_secuencial_s_sin_colas"] + thermal["R_estudio_s"],
            3,
        ),
        "limite": "R se suma a la residencia que ya consume el premecanizado desarrollado de CIG-02M hasta Ø60,6 mm. No incluye el antecedente axial, ni el acabado a Ø60,0 mm, ni colas ni retenciones. No es ciclo medido, tiempo adoptable ni capacidad industrial.",
        "transferido_a_planta": False,
    }
    # CIG-02M integrado: premecanizado desarrollado hasta Ø60,6 mm.
    # El avance axial ideal y el acabado a Ø60,0 mm no entran en la suma.
    eccentric = next(x for x in results if x["id"] == "CIG-02M")
    remaining_cig = [
        x for x in results if x["id"].startswith("CIG") and x["id"] != "CIG-02M"
    ]
    exc_input = next(x for x in inputs["operaciones"] if x["id"] == "CIG-02M")
    antecedent = exc_input["antecedente_no_sumado"]
    antecedent_cut = 2 * sum(
        feed_time(z["longitud_mm"], 60.6, 120, 0.20)
        for z in journals
        if z["familia"] == "munequilla"
    )
    antecedent_residence = antecedent_cut + sum(antecedent["auxiliares_s"].values())
    exc_closure = read("data/fabricacion/comprobacion-montaje-excentrico.json")
    area_f_cig02m = exc_closure["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"][
        "cuatro_munequillas_CIG_02M"
    ]
    assert exc_closure["tiempo_adoptable_CIG_02M_s"] is None
    assert (
        abs(eccentric["proceso_s"] - area_f_cig02m["corte_premecanizado_D60_6_s"])
        < 1e-6
    )
    assert (
        abs(
            eccentric["residencia_s_pieza"]
            - area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"]
        )
        < 1e-6
    )
    residencia_resto_s = round(sum(x["residencia_s_pieza"] for x in remaining_cig), 3)
    prep_resto_s = sum(x["preparacion_amortizada_s_pieza"] for x in remaining_cig)
    output["ciguenal_sin_montaje_excentrico_acreditado"] = {
        "operacion_sin_tiempo_adoptable": "CIG-02M",
        "evidencia": "data/fabricacion/comprobacion-montaje-excentrico.json",
        "residencia_resto_escenario_s": residencia_resto_s,
        "preparacion_resto_escenario_s_pieza": prep_resto_s,
        "ocupacion_resto_por_recurso_s_pieza": {
            resource: round(
                sum(
                    x["ocupacion_equivalente_s_pieza"]
                    for x in remaining_cig
                    if x["recurso"] == resource
                ),
                3,
            )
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
            "lectura": "La diferencia entre el corte total y el premecanizado es solo el corte de acabado; no se suma otra vez el premecanizado ni los auxiliares.",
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
            "residencia_CIG_02M_premecanizado_D60_6_s": area_f_cig02m[
                "residencia_premecanizado_D60_6_s_pieza"
            ],
            "residencia_CIG_02M_con_acabado_D60_0_s": area_f_cig02m[
                "residencia_con_acabado_D60_0_s_pieza"
            ],
            "preparacion_CIG_02M_s_lote": area_f_cig02m["preparacion_s_lote"],
            "preparacion_CIG_02M_amortizada_s_pieza": area_f_cig02m[
                "preparacion_amortizada_s_pieza"
            ],
            "residencia_secuencial_CIG_con_premecanizado_1212_s_sin_R": round(
                residencia_resto_s
                + area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"],
                3,
            ),
            "residencia_secuencial_CIG_con_acabado_1212_s_sin_R": round(
                residencia_resto_s
                + area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"],
                3,
            ),
            "acabado_D60_0_consumido_por_totales": False,
            "preparacion_total_CIG_amortizada_s_pieza": prep_resto_s
            + area_f_cig02m["preparacion_amortizada_s_pieza"],
        },
    }
    assert (
        abs(
            output["totales"]["CIG"]["residencia_secuencial_s_sin_colas"]
            - (residencia_resto_s + eccentric["residencia_s_pieza"])
        )
        < 1e-6
    )
    finish_cut = (
        area_f_cig02m["corte_con_acabado_D60_0_s"]
        - area_f_cig02m["corte_premecanizado_D60_6_s"]
    )
    assert (
        abs(
            area_f_cig02m["residencia_con_acabado_D60_0_s_pieza"]
            - area_f_cig02m["residencia_premecanizado_D60_6_s_pieza"]
            - finish_cut
        )
        < 1e-6
    )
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
        "fuerza_desequilibrio_sin_contrapeso_N": mass
        * eccentricity
        * (rpm * math.pi / 30) ** 2,
        "diametro_cota_giro_pieza_mm": 2 * math.hypot(78, 80 + 44),
        "par_friccion_dos_platos_Nm": friction_torque,
        "par_corte_nominal_Nm": cutting_torque,
        "margen_par_frente_carga_doble_Nm": friction_torque - 2 * cutting_torque,
        "limite": "Densidad uniforme 7800 kg/m3; centro de volumen próximo al eje principal. Cota de giro por caja de preforma, sin útil. Fricción 0,15 y radio eficaz 32 mm supuestos, reparto ideal de par. El par de corte de esta criba usa la hipótesis histórica de 3000 N, no las fuerzas Kienzle del premecanizado desarrollado. No acredita giro, sincronismo ni rpm admisibles.",
        "revenido": "Salir en 54–58 HRC no omite el revenido. R = carga + calentamiento + permanencia + enfriamiento + descarga; ocupación equivalente R/B solo con B piezas simultáneas y recurso definido. 7200 s sería únicamente la permanencia de la hipótesis 170 °C/2 h, no R completo ni receta ratificada.",
    }
    _datos_sqlite.save(DATA / "tiempos-ruta-estudio.json", output, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(json.dumps(totals, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
