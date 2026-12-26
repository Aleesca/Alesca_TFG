"""Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM."""

import math
from pathlib import Path

import numpy as np

import almacen_datos as datos
from calcular_almacenamiento_preliminar import disponer
from calcular_ciclo_tapa import calcular as calcular_ciclo
from calcular_ciclo_tapa import calcular_arco_abierto
from calcular_envolvente_planta_preliminar import buscar_fila_almacen

ROOT = Path(__file__).resolve().parents[2]

# Presupuesto de proyecto para dimensionar; no tiempos medidos o de proveedor.
CONTORNO_JUNTA_MM = 4399.730077620077
VELOCIDAD_RASCADO_MM_S = 50.0
LOTE_PREPARACION = 1000
DISPONIBILIDAD_MAQUINA_VDI3423 = 0.996
DISPONIBILIDAD_MAQUINA_ZF = 0.980
FRACCION_MANUAL_UTILIZABLE = 0.85
RECURSOS_MANUALES_TAPA = frozenset({"TAP-R", "TAP-02", "TAP-04"})


def evaluar_capacidad_tap01(
    entradas,
    horas,
    ciclo_s,
    manual_s,
    preparacion_s_pieza,
    manual_resto_ruta_s,
    disponibilidad_maquina=DISPONIBILIDAD_MAQUINA_VDI3423,
    fraccion_manual=FRACCION_MANUAL_UTILIZABLE,
):
    """Evalúa centros, operarios locales TAP-01 y equivalentes manuales para una cadencia dada."""
    ocupacion_s = round(ciclo_s + preparacion_s_pieza, 3)
    cap_maquina_s = horas * 3600 * disponibilidad_maquina / entradas
    cap_manual_s = horas * 3600 * fraccion_manual / entradas
    centros = math.ceil(ocupacion_s / cap_maquina_s)
    operarios_locales = math.ceil(manual_s / cap_manual_s)
    manual_total_s = manual_resto_ruta_s + manual_s
    equivalentes_ruta = math.ceil(manual_total_s / cap_manual_s)
    return {
        "entradas_equivalentes_anuales": entradas,
        "cadencia_pz_h": round(entradas / horas, 6),
        "capacidad_por_centro_s": round(cap_maquina_s, 6),
        "capacidad_por_operario_s": round(cap_manual_s, 6),
        "ciclo_s": round(ciclo_s, 3),
        "ocupacion_s": ocupacion_s,
        "manual_tap01_s": round(manual_s, 3),
        "centros_vdi3423": centros,
        "superficie_centros_m2": centros * 64,
        "holgura_centro_s": round(centros * cap_maquina_s - ocupacion_s, 3),
        "operarios_locales_tap01": operarios_locales,
        "holgura_manual_tap01_s": round(operarios_locales * cap_manual_s - manual_s, 3),
        "manual_total_ruta_tapa_s": round(manual_total_s, 3),
        "equivalentes_manuales_ruta_total": equivalentes_ruta,
    }


def operaciones_finales():
    """Define las operaciones auxiliares y finales de la ruta de tapa de culata."""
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
    """Calcula el balance completo de capacidad, escenarios 0..3 y almacenes de la tapa."""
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
    # Respaldo en CUL-03 (cámara MWX600): cuatro tapas de canto, inclinadas a lo largo para escurrir.
    angulo = math.radians(15)
    camara_cul03, paso_cul03 = [800, 600, 600], 135
    caja_cul03 = [
        567 * math.cos(angulo) + 270 * math.sin(angulo) + 100,
        3 * paso_cul03 + 86 + 100,
        567 * math.sin(angulo) + 270 * math.cos(angulo) + 100,
    ]
    assert all(a <= b for a, b in zip(caja_cul03, camara_cul03, strict=True))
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
    mecanizado_arco_abierto = calcular_arco_abierto()
    cierre_cap = datos.load(ROOT / "data/fabricacion/resultados/cierre-capacidad.json")
    entradas_cierre_comun = int(
        cierre_cap["balance_anual"]["por_familia"]["CIG"]["requerido"]["p_U"]["entradas"]
    )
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
    assert min(reacciones) > 0
    assert all(
        r / (math.pi * a["radio_huella_mm"] ** 2) < 80
        for a, r in zip(apoyos, reacciones, strict=True)
    )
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
    ruta_cul = datos.load(ROOT / "data/fabricacion/tiempos-ruta-estudio.json")
    cul_r_carga_s = next(
        op["residencia_s_pieza"] / op["piezas_simultaneas"]
        + op["preparacion_s_lote"] / op["piezas_lote_preparacion"]
        for op in ruta_cul["operaciones"]
        if op["id"] == "CUL-R"
    )
    entradas = investigacion["modelo_estadistico"]["entradas_planificadas_por_familia"]
    ciclo_e1 = round(mecanizado["ciclo_s"] - 180.0 + 48.0, 3)
    manual_e1 = round(mecanizado["manual_s"] - 180.0, 3)
    ocupacion_e1 = ciclo_e1 + preparacion_centro_s_campana / LOTE_PREPARACION
    ocupacion_preliminar = (
        mecanizado["ciclo_s"] + preparacion_centro_s_campana / LOTE_PREPARACION
    )
    manual_total_ruta_s = (
        finales[0]["manual_s_pieza"]
        + manual_e1
        + finales[1]["manual_s_pieza"]
        + finales[2]["manual_s_pieza"]
        + finales[3]["manual_s_pieza"]
    )

    for volumen in datos.load(ROOT / "data/emplazamiento/calendario-2025.json")[
        "volumenes_por_familia"
    ]:
        if volumen != 300000:
            raise ValueError("Solo se admite la demanda vigente de 300000 por familia")
        takt = horas * 3600 / volumen
        cap_maquina = horas * 3600 * DISPONIBILIDAD_MAQUINA_VDI3423 / entradas
        cap_manual = horas * 3600 * FRACCION_MANUAL_UTILIZABLE / entradas
        n = math.ceil(ocupacion_e1 / cap_maquina)
        n_sub_cond = math.ceil(subtotal / cap_maquina)
        op_finales_list = []
        for op in finales:
            if op["id"] == "TAP-R":
                continue
            cap_op = cap_manual if op["id"] in RECURSOS_MANUALES_TAPA else cap_maquina
            unidades_nom = math.ceil(op["ocupacion_con_preparacion_s_pieza"] / takt)
            unidades_cond = math.ceil(
                op["ocupacion_con_preparacion_s_pieza"] / cap_op
            )
            op_finales_list.append(
                {
                    "id": op["id"],
                    "unidades_dedicadas_nominales": unidades_nom,
                    "unidades_dedicadas_con_perdidas": unidades_cond,
                    "reserva_dedicada_con_perdidas_m2": unidades_cond * op["modulo_m2"],
                }
            )

        escenarios.append(
            {
                "piezas_buenas_anuales": volumen,
                "intervalo_objetivo_s": takt,
                "rendimiento_adoptado": calidad,
                "entradas_anuales": entradas,
                "estado": "hipotesis_diseno_adoptada_vdi3423",
                "centros_minimos_con_subtotal_nominal": math.ceil(subtotal / takt),
                "centros_minimos_con_subtotal_y_perdidas": n_sub_cond,
                "ciclo_maximo_para_esos_centros_con_perdidas_s": n * cap_maquina,
                "margen_sobre_subtotal_s": round(n_sub_cond * cap_maquina - subtotal, 3),
                "margen_sobre_ciclo_activo_s": round(n * cap_maquina - ocupacion_e1, 3),
                "margen_sobre_ciclo_preliminar_s": round(
                    math.ceil(ocupacion_preliminar / cap_maquina) * cap_maquina
                    - ocupacion_preliminar,
                    3,
                ),
                "trabajo_manual_minimo_equivalentes_por_turno": math.ceil(
                    entradas * manual / cap_manual / entradas
                )
                if False
                else math.ceil(entradas * manual / (horas * 3600 * FRACCION_MANUAL_UTILIZABLE)),
                "operaciones_finales": op_finales_list,
                "recepcion_comun": {
                    "carga_anterior_s_pieza_familia": cul_r_carga_s,
                    "carga_con_tapa_s_por_juego_de_familias": cul_r_carga_s
                    + finales[0]["ocupacion_con_preparacion_s_pieza"],
                    "incremento_puestos_nominal": math.ceil(
                        (
                            cul_r_carga_s
                            + finales[0]["ocupacion_con_preparacion_s_pieza"]
                        )
                        / takt
                    )
                    - math.ceil(cul_r_carga_s / takt),
                    "incremento_puestos_con_perdidas": math.ceil(
                        (
                            cul_r_carga_s
                            + finales[0]["ocupacion_con_preparacion_s_pieza"]
                        )
                        / cap_manual
                    )
                    - math.ceil(cul_r_carga_s / cap_manual),
                },
                "centros_ciclo_activo_validado_des": n,
                "superficie_centros_activo_m2": n * 64,
                "centros_ciclo_preliminar_con_perdidas": n,
                "superficie_centros_preliminar_m2": n * 64,
                "presencia_manual_centro_sin_margen_personal": math.ceil(
                    entradas * manual_e1 / (horas * 3600)
                ),
                "equivalentes_manuales_ruta_con_margen_independiente": math.ceil(
                    entradas * manual_total_ruta_s / (horas * 3600 * FRACCION_MANUAL_UTILIZABLE)
                ),
                "limite": "Calidad del recuento Toyota más reserva binomial; disponibilidad técnica de máquinas VDI 3423 A_T=0,996 (sensibilidad ZF 0,980) y fracción manual utilizable f=0,85 en puestos manuales. Escenario activo TAP-01 E1 (ATC 4 conjuntos) validado por DES. Todas las entradas reciben la ruta completa, sin factor de velocidad adicional ni duplicación de rechazo.",
            }
        )

    takt_base = horas * 3600 / 300000
    cap_maq_base = horas * 3600 * DISPONIBILIDAD_MAQUINA_VDI3423 / entradas
    cap_man_base = horas * 3600 * FRACCION_MANUAL_UTILIZABLE / entradas
    espera_formacion_tap03_s = 3.0 * (
        ocupacion_e1 / math.ceil(ocupacion_e1 / cap_maq_base)
    )
    residencia_fisica_serie = {
        "TAP_R_s": finales[0]["ocupacion_con_preparacion_s_pieza"],
        "TAP_01_s": ocupacion_e1,
        "TAP_02_s": finales[1]["ocupacion_con_preparacion_s_pieza"],
        "TAP_03_ciclo_y_preparacion_s": finales[2]["ciclo_s"]
        + finales[2]["preparacion_s_campana"] / LOTE_PREPARACION,
        "TAP_03_espera_formacion_lote_3_intervalos_s": round(
            espera_formacion_tap03_s, 3
        ),
        "TAP_03_residencia_fisica_total_s": round(
            finales[2]["ciclo_s"]
            + finales[2]["preparacion_s_campana"] / LOTE_PREPARACION
            + espera_formacion_tap03_s,
            3,
        ),
        "TAP_04_s": finales[3]["ocupacion_con_preparacion_s_pieza"],
    }
    residencia_fisica_serie["total_serie_fisica_s"] = round(
        residencia_fisica_serie["TAP_R_s"]
        + residencia_fisica_serie["TAP_01_s"]
        + residencia_fisica_serie["TAP_02_s"]
        + residencia_fisica_serie["TAP_03_residencia_fisica_total_s"]
        + residencia_fisica_serie["TAP_04_s"],
        3,
    )

    def _fila_puesto(nombre, occ_s, res_fis_s, man_s, mod_m2, cap_recurso):
        u_nom = math.ceil(occ_s / takt_base)
        u_cond = math.ceil(occ_s / cap_recurso)
        s_min = math.ceil(0.80 * occ_s / cap_recurso)
        s_max = math.ceil(1.35 * occ_s / cap_recurso)
        return {
            "operacion": nombre,
            "ocupacion_equivalente_s": round(occ_s, 3),
            "residencia_fisica_s": round(res_fis_s, 3),
            "operario_s": round(man_s, 3),
            "unidades_nominales": u_nom,
            "unidades_condicionadas": u_cond,
            "sensibilidad_0_80_a_1_35": [s_min, s_max],
            "modulo_m2": mod_m2,
            "superficie_condicionada_m2": u_cond * mod_m2,
        }

    resumen_puestos = [
        _fila_puesto(
            "TAP-R",
            finales[0]["ocupacion_con_preparacion_s_pieza"],
            residencia_fisica_serie["TAP_R_s"],
            finales[0]["manual_s_pieza"],
            10.5,
            cap_man_base,
        ),
        _fila_puesto(
            "TAP-01",
            ocupacion_e1,
            residencia_fisica_serie["TAP_01_s"],
            manual_e1,
            64.0,
            cap_maq_base,
        ),
        _fila_puesto(
            "TAP-02",
            finales[1]["ocupacion_con_preparacion_s_pieza"],
            residencia_fisica_serie["TAP_02_s"],
            finales[1]["manual_s_pieza"],
            9.0,
            cap_man_base,
        ),
        _fila_puesto(
            "TAP-03",
            finales[2]["ocupacion_con_preparacion_s_pieza"],
            residencia_fisica_serie["TAP_03_residencia_fisica_total_s"],
            finales[2]["manual_s_pieza"],
            49.0,
            cap_maq_base,
        ),
        _fila_puesto(
            "TAP-04",
            finales[3]["ocupacion_con_preparacion_s_pieza"],
            residencia_fisica_serie["TAP_04_s"],
            finales[3]["manual_s_pieza"],
            10.5,
            cap_man_base,
        ),
    ]

    # Escenarios comparativos 0..3 para TAP-01 (activo = Escenario 1 ATC validado DES)
    def _escenario_tap01(eid, nombre, ciclo_s, manual_s, estado, nota):
        occ = ciclo_s + preparacion_centro_s_campana / LOTE_PREPARACION
        u_nom = math.ceil(occ / takt_base)
        u_cond = math.ceil(occ / cap_maq_base)
        u_hist_085 = math.ceil(occ / cap_man_base)
        return {
            "escenario": eid,
            "nombre": nombre,
            "estado": estado,
            "ciclo_s": round(ciclo_s, 3),
            "ocupacion_s": round(occ, 3),
            "manual_s": round(manual_s, 3),
            "centros_nominales": u_nom,
            "centros_condicionados": u_cond,
            "centros_historico_085": u_hist_085,
            "superficie_m2": u_cond * 64,
            "operarios_centro_085": math.ceil(
                entradas * manual_s / (horas * 3600 * FRACCION_MANUAL_UTILIZABLE)
            ),
            "nota": nota,
        }

    ciclo_e2 = (
        ciclo_e1 - 60.0 + 10.0
    )  # -60s traslado manual JI1/JI2, +10s doble actuador hidráulico solapado
    ciclo_e3 = (
        ciclo_e2 - 24.0 + 12.0
    )  # -24s palpado manual, +12s sonda husillo + contrapuntos F139/F140
    comparativa_escenarios = [
        _escenario_tap01(
            0,
            "Antecedente histórico: 1 cabezal + cambios/reglajes manuales",
            mecanizado["ciclo_s"],
            mecanizado["manual_s"],
            "antecedente_historico_sin_atc",
            "Referencia histórica previa sin ATC (324 s manuales, 7 nom / 7 VDI3423 99,6 % / 8 histórico 0,85).",
        ),
        _escenario_tap01(
            1,
            "Escenario activo: ATC 4 conjuntos preajustados",
            ciclo_e1,
            manual_e1,
            "escenario_activo_validado_des",
            "Elimina 180 s manuales de cambio de barra y 4 reglajes por pieza (+48 s de 4 cambios ATC a 12 s); 5 nom / 5 VDI3423 (validado por DES) y 320 m2.",
        ),
        _escenario_tap01(
            2,
            "ATC 4 conjuntos + doble actuador automático JI1/JI2",
            ciclo_e2,
            mecanizado["manual_s"] - 240.0,
            "alternativa_cuantificada_sin_activar",
            "Automatiza secuencia solapada JI1/JI2 (-60 s manuales, +10 s actuador); 4 nom / 4 VDI3423 y 256 m2.",
        ),
        _escenario_tap01(
            3,
            "Revisión estabilizada integral (ATC + JI auto + sonda + contrapuntos F139/F140)",
            ciclo_e3,
            60.0,
            "alternativa_cuantificada_sin_activar",
            "Carga/descarga manual (60 s) + palpado por sonda en husillo (12 s) + contrapuntos autoblocantes en F139/F140 (flecha <15 um); 4 nom / 4 VDI3423.",
        ),
    ]

    prep_s_pz = preparacion_centro_s_campana / LOTE_PREPARACION
    manual_resto_ruta_s = (
        finales[0]["manual_s_pieza"]
        + finales[1]["manual_s_pieza"]
        + finales[2]["manual_s_pieza"]
        + finales[3]["manual_s_pieza"]
    )
    modos_cp = (
        ("cp_autoblocantes_integrados_en_carga", 0.0, 0.0),
        ("cp_actuador_solapado", 10.0, 0.0),
        ("cp_una_intervencion_manual_30s", 30.0, 30.0),
        ("cp_dos_intervenciones_manuales_60s", 60.0, 60.0),
    )
    cadencias_eval = (
        ("referencia_V300000", entradas),
        ("cierre_comun_pU_53_905_pz_h", entradas_cierre_comun),
    )
    matriz_riesgo_05 = {}
    for nombre_cad, ent_eval in cadencias_eval:
        por_trayectoria = {}
        for nombre_tray, ciclo_base in (
            ("E1_DES_vigente", ciclo_e1),
            ("E1_arco_abierto_R80", mecanizado_arco_abierto["ciclo_e1_s"]),
        ):
            por_trayectoria[nombre_tray] = {
                modo: evaluar_capacidad_tap01(
                    ent_eval,
                    horas,
                    ciclo_base + add_maq,
                    manual_e1 + add_man,
                    prep_s_pz,
                    manual_resto_ruta_s,
                )
                for modo, add_maq, add_man in modos_cp
            }
        matriz_riesgo_05[nombre_cad] = por_trayectoria

    # Solución del útil comprobada en 3D: arco abierto y contrapuntos en la secuencia hidráulica.
    util = datos.load(
        ROOT / "data/definicion-piezas/resultados/util-tap01-fusion.json"
    )
    solucion = {
        nombre: matriz["E1_arco_abierto_R80"]["cp_actuador_solapado"]
        for nombre, matriz in matriz_riesgo_05.items()
    }
    ocupacion_solucion = solucion["referencia_V300000"]["ocupacion_s"]
    if ocupacion_solucion > ocupacion_e1:
        raise ValueError("La solución supera la ocupación simulada de TAP-01")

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
        "estado_ciclo_activo": "escenario_1_atc_validado_des",
        "horas_nominales_base": horas,
        "subtotal_cortes_manipulaciones_s": subtotal,
        "manual_incluido_en_subtotal_s": manual,
        "ciclo_activo_s": ciclo_e1,
        "manual_activo_s": manual_e1,
        "ciclo_preliminar_s": mecanizado["ciclo_s"],
        "mecanizado_preliminar": mecanizado,
        "mecanizado_arco_abierto_R80": mecanizado_arco_abierto,
        "analisis_riesgos_04_05": {
            "verificacion_JI1_JI2_solapado_s": {
                "presupuestado_en_E1_manual_s": 60.0,
                "desglose_manual_E1_s": {
                    "carga_descarga": 60.0,
                    "relevo_JA_a_JI1": 30.0,
                    "relevo_JI1_a_JI2": 30.0,
                    "palpado_manual": 24.0,
                    "total_manual_E1": manual_e1,
                },
                "nota": "Cada relevo es una maniobra de 30 s: el apriete entrante cierra antes de soltar y retirar el saliente. CP1/CP2 bloquean en la secuencia hidráulica de la carga, sin intervención manual.",
            },
            "matriz_cadencia_y_CP1_CP2": matriz_riesgo_05,
            "solucion_verificada_3D": {
                "geometria": "data/definicion-piezas/resultados/util-tap01-fusion.json",
                "trayectoria": "E1_arco_abierto_R80",
                "sujecion": "cp_actuador_solapado",
                "carrera_retirada_mm": util["carrera_retirada_mm"],
                "holgura_minima_herramienta_mm": min(
                    e["holgura_minima_mm"] for e in util["estados"].values()
                ),
                "por_cadencia": solucion,
                "ocupacion_simulada_s": round(ocupacion_e1, 3),
                "margen_bajo_ocupacion_simulada_s": round(
                    ocupacion_e1 - ocupacion_solucion, 3
                ),
            },
        },
        "residencia_fisica_serie_s": residencia_fisica_serie,
        "resumen_operario_y_ocupacion": resumen_puestos,
        "comparativa_escenarios_TAP_01": comparativa_escenarios,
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
        "disponibilidad_tecnica_maquina_vdi3423": DISPONIBILIDAD_MAQUINA_VDI3423,
        "disponibilidad_tecnica_maquina_zf_sensibilidad": DISPONIBILIDAD_MAQUINA_ZF,
        "sensibilidad_disponibilidad_historica_085": 0.85,
        "sensibilidad_salida_buena": calidad,
        "fraccion_tiempo_manual_utilizable_hipotesis": FRACCION_MANUAL_UTILIZABLE,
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
            "limite": "Comparador: cesta 800x800x600 y exterior 3800x2600x2950 publicados; no selecciona equipo ni valida receta/ciclo. Cuerpo reservado 4x3 m más 1.5 m a cada lado y 2 m delante/detras: 7x7=49 m2.",
        },
        "respaldo_cul03_hipotesis": {
            "camara_mm": camara_cul03,
            "paso_piezas_mm": paso_cul03,
            "piezas_lote": 4,
            "caja_lote_con_holguras_mm": caja_cul03,
            "inclinacion_grados": 15,
        },
        "auditoria_compartida_hipotesis": {
            "cmm_s_por_muestra": 300,
            "frecuencia_cmm_piezas": 20,
            "cmm_horas_anuales": round(entradas / 20.0 * 300.0 / 3600.0, 1),
            "extraccion_s_por_muestra": 900,
            "frecuencia_extraccion_piezas": 300,
            "extraccion_horas_anuales": round(entradas / 300.0 * 900.0 / 3600.0, 1),
            "total_laboratorio_horas_anuales": round(
                entradas / 20.0 * 300.0 / 3600.0 + entradas / 300.0 * 900.0 / 3600.0, 1
            ),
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
            "Disponibilidad técnica VDI 3423 en máquinas (A_T=0,996, sensibilidad ZF 0,980) y fracción utilizable f=0,85 en puestos manuales son hipótesis independientes. Calidad 0,9906 es una hipótesis propia extrapolada y autorizada, no una media industrial ni OEE.",
            "Operaciones finales son presupuestos de proyecto. La carga de auditoria de laboratorio (1.264,4 h/año CMM + 252,9 h/año extraccion) no se supone absorbida por capacidad libre sin acreditar.",
            "Se adoptan prescripciones funcionales de estudio para taladros (Ø10 H11 +0,090/0,000 mm, pos 0.20), junta (planitud 0.05, Ra 1.6), aristas (-0.2 a 0 mm) y limpieza (<=3 mg); los tiempos de control son presupuestos sujetos a cualificacion y cronometraje de taller.",
            "Trayectoria funcional calculada con envolventes ideales; la auditoría mecánica reside en mecanica-tapa.json. Las condiciones de envolvente y contrapunto pueden cambiar utillaje y dotacion.",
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
