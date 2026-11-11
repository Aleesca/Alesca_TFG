"""Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM."""

import math
from pathlib import Path

import numpy as np

import almacen_datos as datos
from calcular_almacenamiento_preliminar import disponer
from calcular_ciclo_tapa import calcular as calcular_ciclo
from calcular_envolvente_planta_preliminar import buscar_fila_almacen

ROOT = Path(__file__).resolve().parents[1]

# Presupuesto de proyecto para dimensionar; no tiempos medidos o de proveedor.
CONTORNO_JUNTA_MM = 4399.730077620077
VELOCIDAD_RASCADO_MM_S = 50.0
LOTE_PREPARACION = 1000


def operaciones_finales():
    return [
        {
            "id": "TAP-R",
            "recurso": "recepcion",
            "desglose_s": {
                "manipulacion": 20,
                "visual_trazabilidad": 45,
                "medicion": 25,
            },
            "piezas_ciclo": 1,
            "manual_s_pieza": 90,
            "preparacion_s_campana": 600,
            "modulo_m2": 10.5,
        },
        {
            "id": "TAP-02",
            "recurso": "banco_tapa",
            "desglose_s": {
                "manipulacion": 25,
                "bocas_14_a_2_5_s": 35,
                "contorno": CONTORNO_JUNTA_MM / VELOCIDAD_RASCADO_MM_S,
                "aspiracion": 9,
                "cambios": 5,
                "visual": 30,
            },
            "piezas_ciclo": 1,
            "manual_s_pieza": None,
            "preparacion_s_campana": 300,
            "modulo_m2": 9,
        },
        {
            "id": "TAP-03",
            "recurso": "lavadora_tapa",
            "desglose_s": {
                "carga_descarga_4_piezas": 80,
                "lavado": 35,
                "aclarado": 20,
                "drenaje": 15,
                "secado": 60,
            },
            "piezas_ciclo": 4,
            "manual_s_pieza": 20,
            "preparacion_s_campana": 600,
            "modulo_m2": 49,
        },
        {
            "id": "TAP-04",
            "recurso": "control_tapa",
            "desglose_s": {
                "manipulacion_identificacion_proteccion": 45,
                "visual": 20,
                "referencias_plano": 22,
                "diametros_7_a_4_s": 28,
                "rugosidad": 20,
            },
            "piezas_ciclo": 1,
            "manual_s_pieza": 135,
            "preparacion_s_campana": 600,
            "modulo_m2": 10.5,
        },
    ]


def main():
    # Caja conservadora de pieza y 50 mm libres por extremo como presupuesto.
    profundidad_inclinada = 86 * math.cos(math.radians(15)) + 270 * math.sin(
        math.radians(15)
    )
    altura_inclinada = 270 * math.cos(math.radians(15)) + 86 * math.sin(
        math.radians(15)
    )
    caja_lote = [
        567 + 100,
        3 * 175 + profundidad_inclinada + 100,
        altura_inclinada + 100,
    ]
    assert all(a <= b for a, b in zip(caja_lote, (800, 800, 600), strict=True))
    fuente = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json"
    calendario = "data/emplazamiento/resultados/cadencia-objetivo.json"
    puesto = datos.load(ROOT / fuente)["puesto_estudio"]
    filas = puesto["residencias_filas_s"]
    subtotal = sum(filas)
    assert math.isclose(subtotal, puesto["residencia_total_s"], abs_tol=1e-8)
    cadencias = datos.load(ROOT / calendario)["cadencias"]
    horas = min(
        c["horas_nominales"] for c in cadencias if c["escenario_calendario"] == "BASE"
    )
    manual = sum(filas[i] for i in (0, 2, 4, 6, 8, 10))

    config_almacen = datos.load(
        ROOT / "data/emplazamiento/almacenamiento-preliminar.json"
    )
    almacen = datos.load(
        ROOT / "data/emplazamiento/resultados/almacenamiento-preliminar.json"
    )
    config_planta = datos.load(
        ROOT / "data/emplazamiento/envolvente-planta-preliminar.json"
    )
    ref = config_planta["bloque_almacen_referencia"]
    fila_terminado = buscar_fila_almacen(
        almacen,
        ref["entregas"],
        ref["bloque"],
        ref["niveles_incluido_suelo"],
        ref["pasillo_m"],
    )
    ref_entrada = config_planta["bloque_entrada_y_vacios_referencia"]
    fila_entrada = next(
        f
        for f in almacen["politica_entrada_y_retornables"]["sensibilidades"]
        if f["entregas"] == ref_entrada["entregas"]
        and f["cobertura_jornadas"] == ref_entrada["cobertura_jornadas"]
    )
    bastidores_entrada_por_familia = (
        fila_entrada["preformas_bastidores_por_familia"]
        + fila_entrada["vacios_bastidores_por_familia"]
    )
    almacen_tres = disponer(
        fila_terminado["bastidores_por_familia"],
        3,
        3,
        4.2,
        config_almacen["disposicion"],
    )
    entrada_tres = disponer(
        3 * bastidores_entrada_por_familia, 1, 2, 4.2, config_almacen["disposicion"]
    )
    mecanizado = calcular_ciclo()
    amarre = datos.load(ROOT / "data/fabricacion/amarres-tapa-culata-2026-11-07.json")
    apoyos = amarre["apoyos"]
    aprietes = amarre["aprietes_taladros"]
    next(a for a in aprietes if a["nombre"] == "JA2")["punto_mm"] = [
        160,
        -43.24166081343789,
        87.51090529048092,
    ]
    origen = np.mean([a["punto_mm"] for a in apoyos], axis=0)

    def torsor(punto, fuerza):
        return np.concatenate((fuerza, np.cross(np.array(punto) - origen, fuerza)))

    matriz = np.column_stack(
        [torsor(a["punto_mm"], -np.array(a["normal_exterior"])) for a in apoyos]
    )
    externo = sum(
        (
            torsor(a["punto_mm"], -np.array(a["normal_exterior"]) * a["fuerza_N"])
            for a in aprietes
        ),
        start=np.zeros(6),
    )
    reacciones = np.linalg.solve(matriz, -externo)
    assert np.linalg.matrix_rank(matriz) == 6
    assert min(reacciones) > 0 and max(reacciones) / (math.pi * 36) < 80
    sn, cs = math.sin(math.radians(8)), math.cos(math.radians(8))
    separacion_cabezal = min(
        math.dist(
            (a["punto_mm"][0], a["punto_mm"][1] * cs - a["punto_mm"][2] * sn), eje
        )
        for a in aprietes
        if a["nombre"].startswith("JA")
        for eje in mecanizado["ejes_xy_mm"]
    )
    assert separacion_cabezal > 20 + 6
    preparacion_centro_s_campana = (
        1200  # Presupuesto independiente del reglaje por pieza.
    )
    finales = operaciones_finales()
    for op in finales:
        op["ciclo_s"] = sum(op["desglose_s"].values())
        op["ocupacion_s_pieza"] = op["ciclo_s"] / op["piezas_ciclo"]
        if op["manual_s_pieza"] is None:
            op["manual_s_pieza"] = op["ocupacion_s_pieza"]
        op["ocupacion_con_preparacion_s_pieza"] = (
            op["ocupacion_s_pieza"] + op["preparacion_s_campana"] / LOTE_PREPARACION
        )
    escenarios = []
    investigacion = datos.load(
        ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
    )
    calidad = investigacion["rendimiento_adoptado"]["tapa"]
    for volumen in datos.load(ROOT / "data/emplazamiento/calendario-2025.json")[
        "volumenes_por_familia"
    ]:
        if volumen != 300000:
            raise ValueError("Solo se admite la demanda vigente de 300000 por familia")
        takt = horas * 3600 / volumen
        escenarios.append(
            {
                "piezas_buenas_anuales": volumen,
                "intervalo_objetivo_s": takt,
                "rendimiento_adoptado": None,
                "entradas_anuales": None,
                "estado": "pendiente_de_rendimiento_empirico_comparable",
                "centros_minimos_con_subtotal_nominal": math.ceil(subtotal / takt),
                "centros_minimos_con_subtotal_y_perdidas": None,
                "ciclo_maximo_para_esos_centros_con_perdidas_s": None,
                "margen_sobre_subtotal_s": None,
                "trabajo_manual_minimo_equivalentes_por_turno": None,
                "operaciones_finales": [
                    {
                        "id": op["id"],
                        "unidades_dedicadas_nominales": math.ceil(
                            op["ocupacion_con_preparacion_s_pieza"] / takt
                        ),
                        "unidades_dedicadas_con_perdidas": None,
                        "reserva_dedicada_con_perdidas_m2": None,
                    }
                    for op in finales
                    if op["id"] != "TAP-R"
                ],
                "recepcion_comun": {
                    "carga_anterior_s_pieza_familia": 420,
                    "carga_con_tapa_s_por_juego_de_familias": 420
                    + finales[0]["ocupacion_con_preparacion_s_pieza"],
                    "incremento_puestos_nominal": math.ceil(
                        (420 + finales[0]["ocupacion_con_preparacion_s_pieza"]) / takt
                    )
                    - math.ceil(420 / takt),
                    "incremento_puestos_con_perdidas": None,
                },
                "centros_ciclo_preliminar_con_perdidas": None,
                "superficie_centros_preliminar_m2": None,
                "presencia_manual_centro_sin_margen_personal": None,
                "equivalentes_manuales_ruta_con_margen_independiente": None,
                "limite": "Los nominales son límites inferiores de carga, no adopción de rendimiento1 ni dotación para la salida buena requerida.",
            }
        )
        e = escenarios[-1]
        entradas = investigacion["modelo_estadistico"][
            "entradas_planificadas_por_familia"
        ]
        ocupacion = (
            mecanizado["ciclo_s"] + preparacion_centro_s_campana / LOTE_PREPARACION
        )
        capacidad = horas * 3600 * 0.85 / entradas
        n = math.ceil(ocupacion / capacidad)
        e.update(
            {
                "rendimiento_adoptado": calidad,
                "entradas_anuales": entradas,
                "estado": "hipotesis_diseno_adoptada",
                "centros_ciclo_preliminar_con_perdidas": n,
                "superficie_centros_preliminar_m2": n * 64,
                "ciclo_maximo_para_esos_centros_con_perdidas_s": n * capacidad,
                "margen_sobre_ciclo_preliminar_s": n * capacidad - ocupacion,
                "presencia_manual_centro_sin_margen_personal": math.ceil(
                    entradas * mecanizado["manual_s"] / (horas * 3600)
                ),
                "limite": "Calidad del recuento Toyota más reserva binomial; disponibilidad0.85 de diseño. Todas las entradas reciben la ruta completa, sin factor de velocidad adicional ni duplicación de rechazo. No son resultados medidos.",
            }
        )
        for op, fila in zip(
            (o for o in finales if o["id"] != "TAP-R"),
            e["operaciones_finales"],
            strict=True,
        ):
            unidades = math.ceil(op["ocupacion_con_preparacion_s_pieza"] / capacidad)
            fila["unidades_dedicadas_con_perdidas"] = unidades
            fila["reserva_dedicada_con_perdidas_m2"] = unidades * op["modulo_m2"]
        e["recepcion_comun"]["incremento_puestos_con_perdidas"] = math.ceil(
            (420 + finales[0]["ocupacion_con_preparacion_s_pieza"]) / capacidad
        ) - math.ceil(420 / capacidad)
    config_planta["programa_comun"]["ampliacion_tapa"] = {
        "estado": "presupuesto_preliminar_condicionado_sin_encaje_geometrico_de_parcela",
        "familias_del_programa_ampliado": ["culata", "cigüeñal", "tapa"],
        "resultado_dueno": "data/fabricacion/resultados/balance-tapa.json",
        "documento_dueno": "docs/distribucion-planta.md#ampliacion-del-programa-de-emplazamiento-por-la-tapa",
        "limite": "Los bloques y encajes historicos de dos familias no incorporan automaticamente esta ampliacion; revisar distribucion, cargas y servicios antes de adoptar un total de planta o aptitud de parcela.",
    }
    datos.save(
        ROOT / "data/emplazamiento/envolvente-planta-preliminar.json",
        config_planta,
        ensure_ascii=False,
        indent=2,
    )
    resultado = {
        "estado": "hipotesis_diseno_con_demanda_unica_300000",
        "fuentes": [fuente, calendario, "data/emplazamiento/calendario-2025.json"],
        "huellas_sha256": {
            p: datos.digest(ROOT / p)
            for p in [
                fuente,
                calendario,
                "scripts/calcular_ciclo_tapa.py",
                "scripts/calcular_almacenamiento_preliminar.py",
                "scripts/calcular_envolvente_planta_preliminar.py",
                "scripts/calcular_balance_tapa.py",
                "data/fabricacion/amarres-tapa-culata-2026-11-07.json",
                "data/cad/estudio/preforma-tapa-culata-estudio.step",
                "data/emplazamiento/almacenamiento-preliminar.json",
                "data/emplazamiento/resultados/almacenamiento-preliminar.json",
                "data/emplazamiento/envolvente-planta-preliminar.json",
                "data/fabricacion/fuentes/rendimiento-produccion.json",
                "scripts/modelo_rechazo_produccion.py",
            ]
        },
        "horas_nominales_base": horas,
        "subtotal_cortes_manipulaciones_s": subtotal,
        "manual_incluido_en_subtotal_s": manual,
        "ciclo_preliminar_s": mecanizado["ciclo_s"],
        "mecanizado_preliminar": mecanizado,
        "revision_JA2": {
            "fuente_antecedente": "data/fabricacion/amarres-tapa-culata-2026-11-07.json",
            "punto_world_mm": next(
                a["punto_mm"] for a in aprietes if a["nombre"] == "JA2"
            ),
            "punto_plano_mm": [160, -55],
            "fuerza_N": 2500,
            "huella_fusion": "Disco R6 en cara5 de preforma, centro y 72 puntos perimetrales sobre cara; plano medido N.dot.x=80.6411791497615 mm. No se modifica STEP.",
            "reacciones_precarga_N": {
                a["nombre"]: float(r) for a, r in zip(apoyos, reacciones, strict=True)
            },
            "separacion_minima_eje_zapata_mm": separacion_cabezal,
            "envolvente_cabezal_hipotesis_mm": 40,
            "holgura_radial_ideal_mm": separacion_cabezal - 26,
            "limite": "Misma precarga y apoyos del antecedente; sin peso, friccion, fuerzas de corte, rigidez ni cuerpo completo del util. No equivale a validacion de mecanizado.",
        },
        "preparacion_centro_s_campana": preparacion_centro_s_campana,
        "sensibilidad_disponibilidad": 0.85,
        "sensibilidad_salida_buena": calidad,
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
            "camara_mm": [800, 800, 600],
            "paso_piezas_mm": 175,
            "piezas_lote": 4,
            "caja_lote_con_holguras_mm": caja_lote,
            "inclinacion_grados": 15,
            "procedencia_camara_y_comparador": "https://www.noyen.com/machines/compact-800/",
            "limite": "Comparador: cesta 800x800x600 y exterior 3800x2600x2950 publicados; no selecciona equipo ni valida receta/ciclo. Cuerpo reservado 4x3 m más 1.5 m a cada lado y 2 m delante/detras: 7x7=49 m2.",
        },
        "auditoria_compartida_hipotesis": {
            "cmm_s_por_muestra": 300,
            "frecuencia_cmm_piezas": 20,
            "extraccion_s_por_muestra": 900,
            "frecuencia_extraccion_piezas": 300,
            "capacidad_libre_acreditada": False,
        },
        "ampliacion_almacenamiento_V300000": {
            "piezas_por_bastidor_hipotesis": 12,
            "terminado_tres_familias": almacen_tres,
            "incremento_terminado_m2": almacen_tres["superficie_m2"]
            - fila_terminado["superficie_m2"],
            "entrada_y_vacios_tres_familias": entrada_tres,
            "incremento_entrada_y_vacios_m2": entrada_tres["superficie_m2"]
            - ref_entrada["superficie_m2"],
            "preformas_bastidores_tapa": fila_entrada[
                "preformas_bastidores_por_familia"
            ],
            "vacios_bastidores_tapa": fila_entrada["vacios_bastidores_por_familia"],
            "terminado_bastidores_tapa": fila_terminado["bastidores_por_familia"],
            "limite": "Recalcula disposicion conjunta con pasillos compartidos, sin triplicar superficies. Solo V300000 y politica existente de piezas buenas equivalentes; no incorpora rechazo de suministro ni recalcula emplazamientos. 12 tapas/bastidor y segregacion por posicion son hipotesis pendientes de diseño del retornable.",
        },
        "escenarios": escenarios,
        "limites": [
            "Son mínimos calculados con el subtotal anterior, no dotación suficiente.",
            "Factor elegido por analogía con sensibilidad de culata; no es OEE medido.",
            "El trabajo manual del ciclo preliminar es un presupuesto, sin cronometraje ni validacion de relevos y atencion simultanea.",
            "Disponibilidad y tiempo manual utilizable son hipotesis independientes. Calidad0.9906 es una hipotesis propia extrapolada y autorizada, no una media industrial ni OEE.",
            "Operaciones finales son presupuestos de proyecto. La carga de auditoria es marginal y no se supone absorbida por laboratorio existente.",
            "Se adoptan prescripciones funcionales de estudio para taladros (Ø10 H11, pos 0.20), junta (planitud 0.05, Ra 1.6), aristas (-0.2 a 0 mm) y limpieza (<=3 mg); los tiempos de control son presupuestos sujetos a cualificacion y cronometraje de taller.",
            "Trayectoria funcional calculada con envolventes ideales; no certifica colision del conjunto real, fuerzas de corte ni programa NC. Las condiciones de envolvente pueden cambiar utillaje y dotacion.",
            "Superficies de proyecto y ampliacion de almacenes calculadas sin declarar capacidad libre en servicios comunes ni aptitud de parcelas.",
        ],
    }
    datos.save(
        ROOT / "data/fabricacion/resultados/balance-tapa.json",
        resultado,
        ensure_ascii=False,
        indent=2,
    )
    for e in escenarios:
        print(
            e["piezas_buenas_anuales"],
            e["entradas_anuales"],
            e["centros_ciclo_preliminar_con_perdidas"],
        )


if __name__ == "__main__":
    main()
