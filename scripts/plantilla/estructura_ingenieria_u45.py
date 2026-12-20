"""Estimación exploratoria de la carga de ingeniería U-45, salida JSON."""

import json
import math
import sys
from pathlib import Path

import almacen_datos as datos
import cuadrante_anual_u45 as cuad

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fabricacion"))
import calcular_costes_maquinaria_especial as especial  # noqa: E402


def calcular():
    laboral = datos.load(cuad.COSTES_LABORAL)
    p = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[-1]]["parametros"]
    grupo = laboral["coste_unitario_por_grupo_2026"]["3"]
    bruto = grupo["bruto_anual"] - grupo["turnicidad"] - grupo["nocturnidad"]
    coste = bruto * (1 + grupo["ss_empresa"] / grupo["bruto_anual"])
    capacidad = p["jornada_h"] * (1 - p["ausencia_a"]) * 0.8
    maquinas = {"CUL-01": 45, "TAP-01": 5, "OP-20-1": 1, **especial.PARQUE}
    auxiliares = {k: 1 for k in especial.AUXILIARES}
    laboratorio = {
        k: v["unidades"]
        for k, v in especial.leer_entradas()["laboratorio"]["equipos"].items()
    }
    # Frecuencias y duraciones son una hipótesis de planificación, no observaciones.
    actividades = {
        "familias": {"eventos": 3, "h_evento": 2350},
        "seguimiento_maquinas": {"eventos": sum(maquinas.values()) * 4, "h_evento": 25},
        "seguimiento_auxiliares": {
            "eventos": sum(auxiliares.values()) * 2,
            "h_evento": 10,
        },
        "seguimiento_laboratorio": {
            "eventos": sum(laboratorio.values()) * 2,
            "h_evento": 10,
        },
        "utillajes_herramientas": {"eventos": 4, "h_evento": 500},
        "automatizacion": {"eventos": 2, "h_evento": 700},
        "mejora_proceso": {"eventos": 4, "h_evento": 500},
    }
    anual = sum(x["eventos"] * x["h_evento"] for x in actividades.values())
    inicio = {
        "industrializacion_familias": 3 * 1800,
        "aceptacion_maquinas": sum(maquinas.values()) * 100,
        "aceptacion_auxiliares_y_laboratorio": (
            sum(auxiliares.values()) + sum(laboratorio.values())
        )
        * 30,
        "coordinacion_integracion": 2000,
    }
    horas_inicio = sum(inicio.values())
    perfiles = {
        "responsable_polivalente_procesos": 1,
        "procesos_y_metodos": 4,
        "programacion_cnc_y_herramientas": 4,
        "automatizacion_y_datos": 2,
        "calidad_de_proceso_y_metrologia": 2,
        "utillajes_y_diseno": 2,
        "industrializacion_y_proyectos": 1,
    }
    propios = sum(perfiles.values())
    escenarios = {}
    for nombre, factor in [("bajo", 0.7), ("base", 1), ("alto", 1.5)]:
        carga = anual * factor
        n = math.ceil(carga / capacidad)
        escenarios[nombre] = {
            "horas_anuales": carga,
            "personas": n,
            "coste_laboral_eur": round(n * coste, 2),
        }
    deficit = max(0, anual - propios * capacidad)
    arranque_adicional = math.ceil(
        max(0, anual + horas_inicio - propios * capacidad) / capacidad
    )
    return {
        "parametros": {
            "jornada_h": p["jornada_h"],
            "ausencia": p["ausencia_a"],
            "fraccion_carga_tecnica": 0.8,
            "capacidad_h_persona": round(capacidad, 2),
            "coste_diurno_grupo_3_eur": round(coste, 2),
            "tarifa_externa_hipotesis_eur_h": 60,
        },
        "inventario": {
            "maquinas_productivas": maquinas,
            "total_maquinas": sum(maquinas.values()),
            "auxiliares_compartidos": auxiliares,
            "laboratorio_sup03": laboratorio,
        },
        "entradas_anuales": actividades,
        "carga_anual_h": anual,
        "escenarios": escenarios,
        "recomendacion": {
            "perfiles": perfiles,
            "personas": propios,
            "capacidad_h": round(propios * capacidad, 2),
            "deficit_h": round(deficit, 2),
            "coste_laboral_eur": round(propios * coste, 2),
            "puestos_oficina_y_presencia_maxima": propios,
        },
        "externalizacion_total_hipotetica": {
            "horas": anual,
            "coste_eur": round(anual * 60, 2),
        },
        "arranque_unico": {
            "detalle_h": inicio,
            "horas": horas_inicio,
            "carga_total_si_un_ano_h": anual + horas_inicio,
            "refuerzo_temporal_personas_si_un_ano": arranque_adicional,
            "coste_refuerzo_laboral_eur": round(arranque_adicional * coste, 2),
            "externalizar_arranque_eur": round(horas_inicio * 60, 2),
        },
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
