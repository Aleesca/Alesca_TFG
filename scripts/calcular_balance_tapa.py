"""Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM."""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]

# Presupuesto de proyecto para dimensionar; no tiempos medidos o de proveedor.
CONTORNO_JUNTA_MM = 4399.730077620077
VELOCIDAD_RASCADO_MM_S = 50.0
LOTE_PREPARACION = 1000


def operaciones_finales():
    return [
        {"id": "TAP-R", "recurso": "recepcion", "desglose_s": {"manipulacion": 20, "visual_trazabilidad": 45, "medicion": 25}, "piezas_ciclo": 1, "manual_s_pieza": 90, "preparacion_s_campana": 600, "modulo_m2": 10.5},
        {"id": "TAP-02", "recurso": "banco_tapa", "desglose_s": {"manipulacion": 25, "bocas_14_a_2_5_s": 35, "contorno": CONTORNO_JUNTA_MM / VELOCIDAD_RASCADO_MM_S, "aspiracion": 9, "cambios": 5, "visual": 30}, "piezas_ciclo": 1, "manual_s_pieza": None, "preparacion_s_campana": 300, "modulo_m2": 9},
        {"id": "TAP-03", "recurso": "lavadora_tapa", "desglose_s": {"carga_descarga_4_piezas": 80, "lavado": 35, "aclarado": 20, "drenaje": 15, "secado": 60}, "piezas_ciclo": 4, "manual_s_pieza": 20, "preparacion_s_campana": 600, "modulo_m2": 49},
        {"id": "TAP-04", "recurso": "control_tapa", "desglose_s": {"manipulacion_identificacion_proteccion": 45, "visual": 20, "referencias_plano": 22, "diametros_7_a_4_s": 28, "rugosidad": 20}, "piezas_ciclo": 1, "manual_s_pieza": 135, "preparacion_s_campana": 600, "modulo_m2": 10.5},
    ]


def main():
    # Caja conservadora de pieza y 50 mm libres por extremo como presupuesto.
    profundidad_inclinada = 86 * math.cos(math.radians(15)) + 270 * math.sin(math.radians(15))
    altura_inclinada = 270 * math.cos(math.radians(15)) + 86 * math.sin(math.radians(15))
    caja_lote = [567 + 100, 3 * 175 + profundidad_inclinada + 100, altura_inclinada + 100]
    assert all(a <= b for a, b in zip(caja_lote, (800, 800, 600)))
    fuente = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json"
    calendario = "data/emplazamiento/resultados/cadencia-objetivo.json"
    puesto = datos.load(ROOT / fuente)["puesto_estudio"]
    filas = puesto["residencias_filas_s"]
    subtotal = sum(filas)
    assert math.isclose(subtotal, puesto["residencia_total_s"], abs_tol=1e-8)
    cadencias = datos.load(ROOT / calendario)["cadencias"]
    horas = min(c["horas_nominales"] for c in cadencias if c["escenario_calendario"] == "BASE")
    manual = sum(filas[i] for i in (0, 2, 4, 6, 8, 10))
    factor = 0.85 * 0.98
    finales = operaciones_finales()
    for op in finales:
        op["ciclo_s"] = sum(op["desglose_s"].values())
        op["ocupacion_s_pieza"] = op["ciclo_s"] / op["piezas_ciclo"]
        if op["manual_s_pieza"] is None:
            op["manual_s_pieza"] = op["ocupacion_s_pieza"]
        op["ocupacion_con_preparacion_s_pieza"] = op["ocupacion_s_pieza"] + op["preparacion_s_campana"] / LOTE_PREPARACION
    escenarios = []
    for volumen in datos.load(ROOT / "data/emplazamiento/calendario-2025.json")["volumenes_por_familia"]:
        takt = horas * 3600 / volumen
        nominal = math.ceil(subtotal / takt)
        sensibilidad = math.ceil(subtotal / (takt * factor))
        escenarios.append({
            "piezas_buenas_anuales": volumen, "intervalo_objetivo_s": takt,
            "centros_minimos_con_subtotal_nominal": nominal,
            "centros_minimos_con_subtotal_y_perdidas": sensibilidad,
            "ciclo_maximo_para_esos_centros_con_perdidas_s": sensibilidad * takt * factor,
            "margen_sobre_subtotal_s": sensibilidad * takt * factor - subtotal,
            "trabajo_manual_minimo_equivalentes_por_turno": math.ceil(manual / (takt * 0.98 * 0.85)),
            "operaciones_finales": [
                {"id": op["id"], "unidades_dedicadas_nominales": math.ceil(op["ocupacion_con_preparacion_s_pieza"] / takt),
                 "unidades_dedicadas_con_perdidas": math.ceil(op["ocupacion_con_preparacion_s_pieza"] / (takt * factor)),
                 "reserva_dedicada_con_perdidas_m2": math.ceil(op["ocupacion_con_preparacion_s_pieza"] / (takt * factor)) * op["modulo_m2"]}
                for op in finales if op["id"] != "TAP-R"
            ],
            "recepcion_comun": {
                "carga_anterior_s_pieza_familia": 420,
                "carga_con_tapa_s_por_juego_de_familias": 420 + finales[0]["ocupacion_con_preparacion_s_pieza"],
                "incremento_puestos_nominal": math.ceil((420 + finales[0]["ocupacion_con_preparacion_s_pieza"]) / takt) - math.ceil(420 / takt),
                "incremento_puestos_con_perdidas": math.ceil((420 + finales[0]["ocupacion_con_preparacion_s_pieza"]) / (takt * factor)) - math.ceil(420 / (takt * factor)),
            },
            "manual_finales_s_pieza_con_preparacion": sum(op["manual_s_pieza"] + op["preparacion_s_campana"] / LOTE_PREPARACION for op in finales),
        })
    resultado = {
        "estado": "balance_condicional_ciclo_incompleto",
        "fuentes": [fuente, calendario, "data/emplazamiento/calendario-2025.json"],
        "horas_nominales_base": horas, "subtotal_cortes_manipulaciones_s": subtotal,
        "manual_incluido_s": manual, "ciclo_completo_s": None,
        "preparacion_por_lote_s": None,
        "sensibilidad_disponibilidad": 0.85, "sensibilidad_salida_buena": 0.98,
        "fraccion_tiempo_manual_utilizable_hipotesis": 0.85,
        "operaciones_finales_hipotesis": finales,
        "campana_preparacion_piezas_hipotesis": LOTE_PREPARACION,
        "medicion_contorno": {
            "archivo": "data/cad/CAD - Piezas/Tapa Culata.step",
            "sha256": datos.digest(ROOT / "data/cad/CAD - Piezas/Tapa Culata.step"),
            "longitud_mm": CONTORNO_JUNTA_MM,
            "metodo": "Fusion MCP, entrega volumen 2029.334423997413 cm3; nueve planos N.dot.x=82.141 mm; suma BRepLoop.edges.length solo isOuter; cm a mm. Excluye los bucles interiores de taladros.",
            "velocidad_rascado_hipotesis_mm_s": VELOCIDAD_RASCADO_MM_S,
        },
        "lavado_hipotesis": {
            "camara_mm": [800, 800, 600], "paso_piezas_mm": 175, "piezas_lote": 4,
            "caja_lote_con_holguras_mm": caja_lote, "inclinacion_grados": 15,
            "procedencia_camara_y_comparador": "https://www.noyen.com/machines/compact-800/",
            "limite": "Comparador: cesta 800x800x600 y exterior 3800x2600x2950 publicados; no selecciona equipo ni valida receta/ciclo. Cuerpo reservado 4x3 m más 1.5 m a cada lado y 2 m delante/detras: 7x7=49 m2.",
        },
        "auditoria_compartida_hipotesis": {"cmm_s_por_muestra": 300, "frecuencia_cmm_piezas": 20, "extraccion_s_por_muestra": 900, "frecuencia_extraccion_piezas": 300, "capacidad_libre_acreditada": False},
        "escenarios": escenarios,
        "limites": [
            "Son mínimos calculados con el subtotal anterior, no dotación suficiente.",
            "Factor elegido por analogía con sensibilidad de culata; no es OEE medido.",
            "Trabajo manual mínimo solo de las seis manipulaciones, sin atención auxiliar, descansos ni relevos.",
            "Disponibilidad de maquina y fraccion manual utilizable son hipotesis independientes aunque ambas valgan 0.85; calidad 0.98 implica sobreproduccion conservadora. No calcula plantilla contractual.",
            "Operaciones finales son presupuestos de proyecto. La carga de auditoria es marginal y no se supone absorbida por laboratorio existente.",
            "No se adoptan tolerancias de taladros, junta, arista ni limpieza sin especificacion; los tiempos de control son presupuestos sujetos al metodo finalmente requerido.",
            "Faltan trayectorias sin colisión, rápidos, aproximaciones, retiradas, cambios de herramienta, referencias y preparación por lote.",
            "No suma a planta una superficie ni atribuye capacidad libre a equipos comunes.",
        ],
    }
    datos.save(ROOT / "data/fabricacion/resultados/balance-tapa.json", resultado, ensure_ascii=False, indent=2)
    for e in escenarios:
        print(e)


if __name__ == "__main__":
    main()
