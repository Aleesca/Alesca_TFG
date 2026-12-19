"""Estimación de dirección y servicios U-45; salida JSON sin modificar el almacén."""

import json
import math

import almacen_datos as datos
import cuadrante_anual_u45 as cuad
import estructura_ingenieria_u45 as ingenieria
from dimensionar_relevistas_u45 import PAUSA_TOTAL


def calcular():
    laboral = datos.load(cuad.COSTES_LABORAL)
    p = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[-1]]["parametros"]
    base = laboral["coste_unitario_por_grupo_2026"]
    dias = 235
    capacidad = p["jornada_h"] * (1 - p["ausencia_a"])
    unitario = ingenieria.calcular()["parametros"]["coste_diurno_grupo_3_eur"]
    funciones = {
        "direccion": (1, 2.5),
        "finanzas_controller": (1, 1.8),
        "recursos_humanos": (1, 1.6),
        "administracion": (2, 1.0),
        "compras": (2, 1.2),
        "planificacion": (2, 1.2),
        "prevencion": (1, 1.4),
        "recepcion_visitas": (2, 1.0),
    }
    roles = {
        k: {
            "nomina": n,
            "presencia_maxima_diurna": n,
            "coste_anual_eur": round(n * unitario * factor, 2),
            "factor_grupo_3": factor,
        }
        for k, (n, factor) in funciones.items()
    }
    # SUP-08 390 m² húmedos, aseos de taller 48 y 95 en P2/P3;
    # resto SUP-08 común. Taller: PB sin SUP-08 ni núcleos húmedos.
    humedos = 390 + 48 + 95
    comunes = 2400 - 390 - 95
    taller = 24163.6 - 960 - 48
    accesible_taller = taller * 0.25
    zonas = {
        "humedos": {"m2": humedos, "pasadas_dia": 3, "m2_h": 200},
        "comunes_sup08": {"m2": comunes, "pasadas_dia": 1, "m2_h": 500},
        "taller_accesible": {"m2": accesible_taller, "pasadas_dia": 1, "m2_h": 400},
    }
    for z in zonas.values():
        z["horas_dia"] = round(z["m2"] * z["pasadas_dia"] / z["m2_h"], 3)
    carga = sum(z["horas_dia"] for z in zonas.values())
    # Una pasada húmeda por turno; taller según capacidad libre tras las pausas.
    humedos_turno = zonas["humedos"]["horas_dia"] / 3
    personas = (2, 1, 1)
    comunes_turno = (zonas["comunes_sup08"]["horas_dia"], 0, 0)
    libres = [
        n * (8 - PAUSA_TOTAL / 60) - humedos_turno - comun
        for n, comun in zip(personas, comunes_turno, strict=True)
    ]
    assert all(libre >= 0 for libre in libres)
    taller_h = zonas["taller_accesible"]["horas_dia"]
    asignaciones = [round(taller_h * libre / sum(libres), 3) for libre in libres[:2]]
    asignaciones.append(round(taller_h - sum(asignaciones), 3))
    reparto = {}
    for nombre, n, comun, taller_turno in zip(
        ("manana_06_14", "tarde_14_22", "noche_22_06"),
        personas,
        comunes_turno,
        asignaciones,
        strict=True,
    ):
        carga_turno = round(humedos_turno + comun + taller_turno, 3)
        margen = round(n * (8 - PAUSA_TOTAL / 60) - carga_turno, 3)
        assert margen >= 0
        reparto[nombre] = {
            "humedos": humedos_turno,
            "comunes_sup08": comun,
            "taller_accesible": taller_turno,
            "carga_h": carga_turno,
            "capacidad_h": n * 8,
            "margen_h": margen,
        }
    assert math.isclose(
        sum(t["carga_h"] for t in reparto.values()), carga, abs_tol=0.001
    )
    assert math.isclose(
        sum(t["taller_accesible"] for t in reparto.values()), taller_h, abs_tol=0.001
    )
    horas_contratadas = 4 * 8 * dias  # dos personas M, una T y una N
    nomina = math.ceil(horas_contratadas / capacidad)
    limpieza = {
        "zonas": zonas,
        "taller_total_m2": taller,
        "fraccion_taller_accesible_supuesta": 0.25,
        "carga_h_dia": round(carga, 3),
        "presencia_por_turno": [2, 1, 1],
        "reparto_turnos": reparto,
        "horas_servicio_anual": horas_contratadas,
        "nomina_propia": nomina,
        "coste_propio_laboral_eur": round(
            nomina * base["6_II"]["coste_empresa_anual"], 2
        ),
        "coste_externo_eur_sin_iva": round(horas_contratadas * 17.85, 2),
    }
    coste_roles = sum(r["coste_anual_eur"] for r in roles.values())
    visitas = {
        "grupos_anuales_hipotesis": 100,
        "personas_por_grupo": 5,
        "recepcion_h_por_grupo": 0.5,
        "anfitrion_h_por_grupo": 2,
        "consumo_eur_por_visitante_sensibilidad": [0, 5, 10],
    }
    visitas["recepcion_h_anuales"] = (
        visitas["grupos_anuales_hipotesis"] * visitas["recepcion_h_por_grupo"]
    )
    visitas["anfitrion_h_anuales"] = (
        visitas["grupos_anuales_hipotesis"] * visitas["anfitrion_h_por_grupo"]
    )
    visitas["coste_recepcion_imputado_eur"] = round(
        visitas["recepcion_h_anuales"] * unitario / capacidad, 2
    )
    visitas["coste_anfitrion_imputado_eur"] = round(
        visitas["anfitrion_h_anuales"] * unitario / capacidad, 2
    )
    visitas["consumo_anual_eur_sensibilidad"] = [
        visitas["grupos_anuales_hipotesis"] * visitas["personas_por_grupo"] * x
        for x in visitas["consumo_eur_por_visitante_sensibilidad"]
    ]
    return {
        "visitas": visitas,
        "parametros": {
            "dias": dias,
            "jornada_h": p["jornada_h"],
            "ausencia": p["ausencia_a"],
            "capacidad_h_persona": round(capacidad, 2),
            "coste_grupo_3_eur": unitario,
        },
        "funciones": roles,
        "limpieza": limpieza,
        "alternativas": {
            "propia": {
                "nomina_total": sum(x[0] for x in funciones.values()) + nomina,
                "coste_anual_parcial_eur": round(
                    coste_roles + limpieza["coste_propio_laboral_eur"], 2
                ),
            },
            "externa": {
                "nomina_total": sum(x[0] for x in funciones.values()),
                "coste_anual_parcial_eur": round(
                    coste_roles + limpieza["coste_externo_eur_sin_iva"], 2
                ),
            },
        },
        "p07": {
            "puestos_oficina_propios": sum(x[0] for x in funciones.values()),
            "visitantes_simultaneos_hipotesis": 20,
            "limpieza_simultanea": 2,
            "vigilancia_simultanea": 1,
        },
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
