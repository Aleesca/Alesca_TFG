"""Desglosa el método humano (controles, reglajes, OP-20) y la carga de SUP-03.

Publica `data/fabricacion/resultados/metodo-humano-sup03.json` en el almacén
canónico SQLite sin alterar `fases-atencion.json` ni invalidar los contrastes
de cobertura continua vigentes.
"""

from __future__ import annotations

import math

import almacen_datos as datos
import distribucion_elegida
from programa_anual import FRACCION_MANUAL_UTILIZABLE, HORAS_ANUALES

DESTINO = "data/fabricacion/resultados/metodo-humano-sup03.json"
FASES = "data/fabricacion/resultados/fases-atencion.json"
TIEMPOS_CUL = "data/fabricacion/tiempos-ruta-estudio.json"
RUTA_CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"

ABS_TOL = 1e-6
HORAS_EFECTIVAS_ANUALES = HORAS_ANUALES * FRACCION_MANUAL_UTILIZABLE
MARGEN_EVENTOS_LAB = 0.15


def _desglosar_controles_culata(tiempos_cul: dict) -> dict:
    """Desglosa los 1.500 s-persona/entrada de controles de culata."""
    aux_control = {
        op["id"]: float(op["auxiliares_s"]["control"]) for op in tiempos_cul["operaciones"]
    }
    esperado_total = math.fsum(aux_control.values())
    if not math.isclose(esperado_total, 1500.0, abs_tol=ABS_TOL):
        raise ValueError(f"Controles de culata inesperados: {esperado_total}")

    bloques = [
        {
            "operacion": "CUL-R",
            "recurso": "recepcion",
            "reserva_catalogo_s": aux_control["CUL-R"],
            "atencion_humana_efectiva_s": 60.0,
            "automatico_equipo_s": 0.0,
            "fraccion_humana_efectiva": 1.0,
            "solapable_con_otra_estacion": False,
            "subtareas": [
                {
                    "nombre": "inspeccion_visual_y_trazabilidad",
                    "duracion_s": 25.0,
                    "manual": True,
                },
                {
                    "nombre": "verificacion_dimensional_bruto",
                    "duracion_s": 20.0,
                    "manual": True,
                },
                {
                    "nombre": "registro_recepcion_y_probeta_lote_amortizada",
                    "duracion_s": 15.0,
                    "manual": True,
                },
            ],
        },
        *[
            {
                "operacion": op_id,
                "recurso": "centro_culata",
                "reserva_catalogo_s": aux_control[op_id],
                "atencion_humana_efectiva_s": round(aux_control[op_id] / 3.0, 6),
                "automatico_equipo_s": round(aux_control[op_id] * 2.0 / 3.0, 6),
                "fraccion_humana_efectiva": round(1.0 / 3.0, 6),
                "solapable_con_otra_estacion": True,
                "criterio_solape": (
                    "El palpado CNC en máquina (2/3 del bloque) libera al operario; "
                    "la verificación manual con galgas/SPC (1/3) se ejecuta al liberar el amarre."
                ),
                "subtareas": [
                    {
                        "nombre": "palpado_cnc_automatico_en_maquina",
                        "duracion_s": round(aux_control[op_id] * 2.0 / 3.0, 6),
                        "manual": False,
                    },
                    {
                        "nombre": "verificacion_manual_galgas_y_spc",
                        "duracion_s": round(aux_control[op_id] / 3.0, 6),
                        "manual": True,
                    },
                ],
            }
            for op_id in (
                "CUL-01.1",
                "CUL-01.2",
                "CUL-01.3",
                "CUL-01.4",
                "CUL-01.5G",
                "CUL-01.5C",
            )
        ],
        {
            "operacion": "CUL-02",
            "recurso": "desbarbado_culata",
            "reserva_catalogo_s": aux_control["CUL-02"],
            "atencion_humana_efectiva_s": 120.0,
            "automatico_equipo_s": 0.0,
            "fraccion_humana_efectiva": 1.0,
            "solapable_con_otra_estacion": False,
            "subtareas": [
                {
                    "nombre": "inspeccion_visual_aristas_bocas_fondos",
                    "duracion_s": 60.0,
                    "manual": True,
                },
                {
                    "nombre": "comprobacion_galgas_y_endoscopio_galerias",
                    "duracion_s": 45.0,
                    "manual": True,
                },
                {
                    "nombre": "marcado_conformidad_y_liberacion_a_lavado",
                    "duracion_s": 15.0,
                    "manual": True,
                },
            ],
        },
        {
            "operacion": "CUL-04",
            "recurso": "control_final_culata",
            "reserva_catalogo_s": aux_control["CUL-04"],
            "atencion_humana_efectiva_s": 360.0,
            "automatico_equipo_s": 240.0,
            "fraccion_humana_efectiva": 0.6,
            "solapable_con_otra_estacion": True,
            "criterio_solape": (
                "Prueba de estanqueidad en banco automático (240 s) sin atención continua; "
                "inspección visual, galgas, rugosidad en puesto y liberación (360 s) manuales. "
                "No duplica auditorías CMM/ISO 16232 de SUP-03."
            ),
            "subtareas": [
                {
                    "nombre": "banco_estanqueidad_automatico",
                    "duracion_s": 240.0,
                    "manual": False,
                },
                {
                    "nombre": "inspeccion_visual_y_galgas_pasa_no_pasa",
                    "duracion_s": 180.0,
                    "manual": True,
                },
                {
                    "nombre": "control_referencias_y_rugosidad_en_puesto",
                    "duracion_s": 120.0,
                    "manual": True,
                },
                {
                    "nombre": "trazabilidad_proteccion_y_liberacion",
                    "duracion_s": 60.0,
                    "manual": True,
                },
            ],
        },
    ]

    for bloque in bloques:
        suma = math.fsum(s["duracion_s"] for s in bloque["subtareas"])
        if not math.isclose(suma, bloque["reserva_catalogo_s"], abs_tol=ABS_TOL):
            raise ValueError(f"Desglose incoherente en {bloque['operacion']}")

    humana_total = math.fsum(b["atencion_humana_efectiva_s"] for b in bloques)
    auto_total = math.fsum(b["automatico_equipo_s"] for b in bloques)
    return {
        "reserva_catalogo_total_s_entrada": esperado_total,
        "atencion_humana_efectiva_total_s_entrada": humana_total,
        "automatico_equipo_total_s_entrada": auto_total,
        "fraccion_humana_global": round(humana_total / esperado_total, 6),
        "criterio_conservador": (
            "Los contrastes de cobertura base mantienen la reserva íntegra de 1.500 s; "
            "el desglose acredita la separación humano/automático (780 s / 720 s)."
        ),
        "operaciones": bloques,
    }


def _desglosar_reglajes(catalogo_fases: dict) -> dict:
    """Separa intervención humana y verificación automática en los 24 grupos de reglaje."""
    fracciones_por_recurso = {
        "centro_culata": (
            0.75,
            "SMED CNC: 75 % cambio/ajuste humano + 25 % palpado/prueba automática.",
        ),
        "centro_tapa": (
            0.75,
            "SMED CNC: 75 % cambio/ajuste humano + 25 % palpado/prueba automática.",
        ),
        "torno_pistas_OP20": (
            0.75,
            "SMED CNC: 75 % ajuste de garras/herramienta + 25 % ciclo de prueba.",
        ),
        "turn_mill_OP30_40_50": (
            0.75,
            "SMED CNC: 75 % cambio de plaquitas/ceros + 25 % ciclo de prueba.",
        ),
        "centro_taladrado_OP60_110": (
            0.75,
            "SMED CNC: 75 % ajuste de útiles/brocas + 25 % ciclo de prueba.",
        ),
        "celda_induccion_OP70": (
            0.75,
            "Ajuste de inductor y parámetros (75 % humano) + prueba en vacío (25 %).",
        ),
        "rectificadora_cbn_OP90": (
            0.75,
            "Reavivado/ajuste de muela CBN (75 % humano) + ciclo automático (25 %).",
        ),
        "torno_extremos_OP100": (
            0.75,
            "SMED CNC: 75 % ajuste de herramientas/ceros + 25 % ciclo de prueba.",
        ),
        "equilibradora_OP130": (
            0.75,
            "Calibración con pieza patrón (75 % humano) + giro de verificación (25 %).",
        ),
        "lavadora_culata": (
            0.50,
            "Cambio de boquillas/cestas (50 % humano) + purga/calentamiento automático (50 %).",
        ),
        "lavadora_tapa": (
            0.50,
            "Cambio de cestas/filtros (50 % humano) + purga/calentamiento automático (50 %).",
        ),
        "horno_revenido_OP80": (
            0.50,
            "Verificación de cestas/termopares (50 % humano) + estabilización térmica (50 %).",
        ),
        "desbarbado_lavado_OP120": (
            0.50,
            "Cambio de filtros/boquillas alta presión (50 % humano) + purga automática (50 %).",
        ),
    }

    grupos_out = []
    resumen_familia = {}
    for grupo in catalogo_fases["preparaciones"]:
        recurso = grupo["recurso"]
        fraccion, criterio = fracciones_por_recurso.get(
            recurso, (1.0, "Puesto manual: preparación y verificación íntegramente humanas.")
        )
        duracion = float(grupo["preparacion_s_lote"])
        lote = int(grupo["piezas_base"])
        humana_lote = round(duracion * fraccion, 6)
        auto_lote = round(duracion - humana_lote, 6)
        item = {
            "familia": grupo["familia"],
            "grupo": grupo["grupo"],
            "recurso": recurso,
            "operaciones": list(grupo["operaciones"]),
            "piezas_lote": lote,
            "preparacion_s_lote": duracion,
            "atencion_humana_efectiva_s_lote": humana_lote,
            "automatico_equipo_s_lote": auto_lote,
            "fraccion_humana_efectiva": fraccion,
            "amortizado_total_s_pieza": round(duracion / lote, 6),
            "amortizado_humano_s_pieza": round(humana_lote / lote, 6),
            "criterio": criterio,
        }
        grupos_out.append(item)
        acum = resumen_familia.setdefault(
            grupo["familia"],
            {"grupos": 0, "amortizado_total_s_pieza": 0.0, "amortizado_humano_s_pieza": 0.0},
        )
        acum["grupos"] += 1
        acum["amortizado_total_s_pieza"] += duracion / lote
        acum["amortizado_humano_s_pieza"] += humana_lote / lote

    for acum in resumen_familia.values():
        tot = acum["amortizado_total_s_pieza"]
        hum = acum["amortizado_humano_s_pieza"]
        acum["amortizado_total_s_pieza"] = round(tot, 6)
        acum["amortizado_humano_s_pieza"] = round(hum, 6)
        acum["amortizado_automatico_s_pieza"] = round(tot - hum, 6)
        acum["fraccion_humana_efectiva"] = round(hum / tot, 6)

    return {
        "total_grupos": len(grupos_out),
        "resumen_por_familia": resumen_familia,
        "grupos": grupos_out,
    }


def _desglosar_op20(ruta_cig: dict, encaje_comercial: dict) -> dict:
    """Desglosa OP-20 (18 s manuales + 12 s gantry + 24 s proceso = 54 s) y define cargador."""
    op20 = next(op for op in ruta_cig["operaciones"] if op["op"] == "OP-20")
    elementos = distribucion_elegida.cargar(encaje_comercial)["layout"]["elementos"]
    el_op20_1 = next(e for e in elementos if e["id"] == "OP-20-1")
    el_op20_res = next(e for e in elementos if e["id"] == "OP-20-RES")

    fases_elementales = [
        {
            "orden": 1,
            "nombre": "carga_asistida_y_verificacion_tope",
            "duracion_s": 9.0,
            "manual": True,
            "personas_requeridas": 1,
            "descripcion": "Presentación de forja (30,413 kg) en cuna de entrada, verificación de referencia axial y validación de ciclo.",
        },
        {
            "orden": 2,
            "nombre": "transferencia_gantry_y_amarre_hidraulico",
            "duracion_s": 6.0,
            "manual": False,
            "personas_requeridas": 0,
            "descripcion": "Introducción automática por cargador pórtico de doble pinza, cierre de garras/contrapunto y retirada de brazo.",
        },
        {
            "orden": 3,
            "nombre": "mecanizado_refrentado_y_centrado",
            "duracion_s": 24.0,
            "manual": False,
            "personas_requeridas": 0,
            "descripcion": "Refrentado de extremos y taladrado de centros de referencia CNC.",
        },
        {
            "orden": 4,
            "nombre": "desamarre_y_extraccion_gantry",
            "duracion_s": 6.0,
            "manual": False,
            "personas_requeridas": 0,
            "descripcion": "Apertura automática de puerta/contrapunto y extracción a cuna de salida por el cargador pórtico.",
        },
        {
            "orden": 5,
            "nombre": "inspeccion_rapida_y_retirada_cuna",
            "duracion_s": 9.0,
            "manual": True,
            "personas_requeridas": 1,
            "descripcion": "Comprobación rápida de centros/aspecto y liberación de cuna hacia OP-30.",
        },
    ]

    ciclo = math.fsum(f["duracion_s"] for f in fases_elementales)
    manual = math.fsum(f["duracion_s"] for f in fases_elementales if f["manual"])
    if not math.isclose(ciclo, op20["ciclo_estacion_s"], abs_tol=ABS_TOL):
        raise ValueError("Ciclo OP-20 no concilia")
    if not math.isclose(manual, op20["operario_s"], abs_tol=ABS_TOL):
        raise ValueError("Atención OP-20 no concilia")

    return {
        "operacion": "OP-20",
        "unidades_en_servicio": int(el_op20_1["unidades_subbloque"]),
        "ciclo_estacion_s": float(op20["ciclo_estacion_s"]),
        "proceso_s": float(op20["proceso_s"]),
        "auxiliares_s": float(op20["auxiliares_s"]),
        "atencion_humana_s": manual,
        "transferencia_automatica_cargador_s": 12.0,
        "cargador_definido": {
            "tipo": "cargador_portico_gantry_doble_pinza_integrado",
            "capacidad_minima_kg": 50.0,
            "masa_forja_kg": 30.413,
            "interfaz": "Cunas de entrada/salida con indexado y contrapunto hidráulico CNC",
            "resuelve_tramo_indeterminado_12s": True,
        },
        "reserva_espacial_op20_res": {
            "id_layout": el_op20_res["id"],
            "superficie_m2": float(el_op20_res["superficie_m2"]),
            "estado": "reserva_espacial_condicional_sin_maquina_ni_operario",
            "criterio": (
                "No suma torno ni operario en el escenario base; reserva hueco para un "
                "segundo torno con su pórtico si aumenta la demanda o se exige redundancia."
            ),
        },
        "fases_elementales": fases_elementales,
    }


def _calcular_sup03(catalogo_fases: dict, recuento: dict) -> dict:
    """Completa la carga de equipo y atención humana de SUP-03 para CUL, TAP y CIG."""
    lab = catalogo_fases["laboratorio_compartido"]
    entradas = int(lab["entradas_anuales_por_familia"])
    lavadoras_cul03 = next(
        int(p["unidades_validadas_des"])
        for p in recuento["puestos"]
        if p["recurso"] == "lavadora_culata"
    )
    if lavadoras_cul03 != 4:
        raise ValueError(f"Se esperaban 4 lavadoras CUL-03 validadas, hay {lavadoras_cul03}")

    muestras_cul_cmm = math.ceil(entradas / 20)
    muestras_cul_ext = math.ceil(entradas / 300) + (lavadoras_cul03 - 1)
    muestras_cig_cmm = math.ceil(entradas / 20)
    muestras_cig_rug = math.ceil(entradas / 50)
    muestras_cig_ext = math.ceil(entradas / 300)  # por lote, no por lavadora OP-120
    muestras_cig_met = math.ceil(entradas / 1000)

    aud_tap_cmm = lab["auditorias"][0]
    aud_tap_ext = lab["auditorias"][1]
    tap_cmm_h = float(aud_tap_cmm["carga_equipo_h_anuales"])
    tap_ext_h = float(aud_tap_ext["carga_equipo_h_anuales"])

    filas = [
        {
            "familia": "TAP",
            "operacion_origen": "TAP-04",
            "equipo": "CMM",
            "frecuencia": "1 cada 20 piezas (equivalente continuo 15 s/pz)",
            "muestras_anuales": round(entradas / 20.0, 2),
            "ocupacion_equipo_s_muestra": 300.0,
            "atencion_humana_s_muestra": 120.0,
            "carga_equipo_h_anuales": round(tap_cmm_h, 6),
            "carga_humana_h_anuales": round(tap_cmm_h * (120.0 / 300.0), 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CUL",
            "operacion_origen": "CUL-04",
            "equipo": "CMM",
            "frecuencia": "1 cada 20 piezas",
            "muestras_anuales": muestras_cul_cmm,
            "ocupacion_equipo_s_muestra": 300.0,
            "atencion_humana_s_muestra": 120.0,
            "carga_equipo_h_anuales": round(muestras_cul_cmm * 300.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cul_cmm * 120.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CIG",
            "operacion_origen": "OP-110/OP-140",
            "equipo": "CMM",
            "frecuencia": "Brida y apoyos: 1 cada 20 piezas",
            "muestras_anuales": muestras_cig_cmm,
            "ocupacion_equipo_s_muestra": 240.0,
            "atencion_humana_s_muestra": 100.0,
            "carga_equipo_h_anuales": round(muestras_cig_cmm * 240.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cig_cmm * 100.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CUL",
            "operacion_origen": "CUL-04",
            "equipo": "rugosimetro",
            "frecuencia": "1 cada 20 piezas",
            "muestras_anuales": muestras_cul_cmm,
            "ocupacion_equipo_s_muestra": 60.0,
            "atencion_humana_s_muestra": 45.0,
            "carga_equipo_h_anuales": round(muestras_cul_cmm * 60.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cul_cmm * 45.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CIG",
            "operacion_origen": "OP-90/OP-140",
            "equipo": "rugosimetro",
            "frecuencia": "PC-CIG-6 auditoría Ra <= 0,25 um: 1 cada 50 piezas",
            "muestras_anuales": muestras_cig_rug,
            "ocupacion_equipo_s_muestra": 90.0,
            "atencion_humana_s_muestra": 60.0,
            "carga_equipo_h_anuales": round(muestras_cig_rug * 90.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cig_rug * 60.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "TAP",
            "operacion_origen": "TAP-03",
            "equipo": "extraccion_ISO_16232_Al",
            "frecuencia": "1 cada 300 piezas (equivalente continuo 3 s/pz)",
            "muestras_anuales": round(entradas / 300.0, 2),
            "ocupacion_equipo_s_muestra": 900.0,
            "atencion_humana_s_muestra": 540.0,
            "desglose_s": {
                "extraccion_aclarado": 300.0,
                "filtracion": 180.0,
                "secado_estufa_automatico": 240.0,
                "analisis_optico_gravimetrico": 180.0,
            },
            "carga_equipo_h_anuales": round(tap_ext_h, 6),
            "carga_humana_h_anuales": round(tap_ext_h * (540.0 / 900.0), 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CUL",
            "operacion_origen": "CUL-03",
            "equipo": "extraccion_ISO_16232_Al",
            "frecuencia": f"1 cada 300 piezas/lavadora con {lavadoras_cul03} lavadoras vigentes (<= {muestras_cul_ext} muestras/año)",
            "muestras_anuales": muestras_cul_ext,
            "ocupacion_equipo_s_muestra": 900.0,
            "atencion_humana_s_muestra": 540.0,
            "desglose_s": {
                "extraccion_aclarado": 300.0,
                "filtracion": 180.0,
                "secado_estufa_automatico": 240.0,
                "analisis_optico_gravimetrico": 180.0,
            },
            "carga_equipo_h_anuales": round(muestras_cul_ext * 900.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cul_ext * 540.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CIG",
            "operacion_origen": "OP-120",
            "equipo": "extraccion_ISO_16232_Fe",
            "frecuencia": "PC-CIG-7: 1 por lote de 300 piezas entre las lavadoras OP-120 (cabina segregada Fe)",
            "muestras_anuales": muestras_cig_ext,
            "ocupacion_equipo_s_muestra": 1200.0,
            "atencion_humana_s_muestra": 720.0,
            "desglose_s": {
                "extraccion_alta_presion_galerias": 420.0,
                "filtracion": 180.0,
                "secado_estufa_automatico": 300.0,
                "analisis_optico_ferromagnetico": 300.0,
            },
            "carga_equipo_h_anuales": round(muestras_cig_ext * 1200.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cig_ext * 720.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
        {
            "familia": "CIG",
            "operacion_origen": "OP-70/OP-80",
            "equipo": "metalografia_y_dureza",
            "frecuencia": "Ensayo destructivo de capa templada y dureza: 1 cada 1.000 piezas",
            "muestras_anuales": muestras_cig_met,
            "ocupacion_equipo_s_muestra": 3600.0,
            "atencion_humana_s_muestra": 2400.0,
            "carga_equipo_h_anuales": round(muestras_cig_met * 3600.0 / 3600.0, 6),
            "carga_humana_h_anuales": round(muestras_cig_met * 2400.0 / 3600.0, 6),
            "no_duplica_estacion": True,
        },
    ]

    por_equipo: dict[str, dict[str, float]] = {}
    for f in filas:
        eq = por_equipo.setdefault(
            f["equipo"], {"carga_equipo_h_anuales": 0.0, "carga_humana_h_anuales": 0.0}
        )
        eq["carga_equipo_h_anuales"] += f["carga_equipo_h_anuales"]
        eq["carga_humana_h_anuales"] += f["carga_humana_h_anuales"]

    resumen_equipos = {}
    for nombre, val in por_equipo.items():
        h_eq = round(val["carga_equipo_h_anuales"], 6)
        h_hum = round(val["carga_humana_h_anuales"], 6)
        uso_pct = round(100.0 * h_eq / HORAS_EFECTIVAS_ANUALES, 2)
        resumen_equipos[nombre] = {
            "carga_equipo_h_anuales": h_eq,
            "carga_humana_h_anuales": h_hum,
            "utilizacion_sobre_4794h_pct": uso_pct,
            "equipos_minimos": max(1, math.ceil(h_eq / HORAS_EFECTIVAS_ANUALES)),
        }

    cmm_al_h = round(filas[0]["carga_equipo_h_anuales"] + filas[1]["carga_equipo_h_anuales"], 6)
    ext_al_h = round(filas[5]["carga_equipo_h_anuales"] + filas[6]["carga_equipo_h_anuales"], 6)
    humana_periodica_h = math.fsum(f["carga_humana_h_anuales"] for f in filas)
    humana_con_eventos_h = humana_periodica_h * (1.0 + MARGEN_EVENTOS_LAB)
    tecnicos_equivalentes = humana_con_eventos_h / HORAS_EFECTIVAS_ANUALES

    return {
        "bloque": "SUP-03",
        "calendario": {
            "regimen": "3_turnos_alineado_con_produccion",
            "horas_nominales_anuales": float(HORAS_ANUALES),
            "disponibilidad_referencia": FRACCION_MANUAL_UTILIZABLE,
            "horas_efectivas_anuales": HORAS_EFECTIVAS_ANUALES,
        },
        "lavadoras_cul03_vigentes": lavadoras_cul03,
        "segregacion_al_fe": {
            "normativa_referencia": "VDA 19.1 / ISO 16232 (ensayo de blanco <= 10 % del límite permitido)",
            "criterio": (
                "Cabinas de extracción físicamente separadas (EXT-AL para culata y tapa; "
                "EXT-FE dedicada a cigüeñal 42CrMo4 +QT) para evitar contaminación cruzada "
                "ferromagnética sobre componentes de aluminio."
            ),
            "cabinas_al": 1,
            "cabinas_fe": 1,
        },
        "regla_no_duplicacion": (
            "Las auditorías de SUP-03 son muestreos fuera de ciclo y no duplican los controles "
            "de estación de CUL-04, TAP-04 ni OP-140."
        ),
        "sensibilidad_aluminio_vigente": {
            "cmm_al_h_anuales": cmm_al_h,
            "cmm_al_redondeado_h": round(cmm_al_h, 1),
            "extraccion_al_h_anuales": ext_al_h,
            "extraccion_al_redondeado_h": round(ext_al_h, 1),
            "muestras_extraccion_culata_max": muestras_cul_ext,
            "carga_extraccion_culata_h_anuales": round(muestras_cul_ext * 900.0 / 3600.0, 6),
        },
        "resumen_por_equipo": resumen_equipos,
        "carga_humana_total": {
            "periodica_h_anuales": round(humana_periodica_h, 3),
            "margen_blancos_arranques_calibracion_pct": round(MARGEN_EVENTOS_LAB * 100.0, 1),
            "total_h_anuales": round(humana_con_eventos_h, 3),
            "tecnicos_equivalentes_por_turno": round(tecnicos_equivalentes, 3),
            "dotacion_recomendada_sup03_por_turno": max(1, math.ceil(tecnicos_equivalentes)),
            "utilizacion_tecnico_sup03_pct": round(
                100.0 * tecnicos_equivalentes / max(1, math.ceil(tecnicos_equivalentes)), 2
            ),
        },
        "auditorias": filas,
    }


def calcular() -> dict:
    """Calcula y valida el desglose de método humano y carga completa de SUP-03."""
    catalogo_fases = datos.load(FASES)
    tiempos_cul = datos.load(TIEMPOS_CUL)
    ruta_cig = datos.load(RUTA_CIG)
    recuento = datos.load(RECUENTO)
    encaje_comercial = datos.load(ENCAJE_COMERCIAL)

    return {
        "estado": "metodo_humano_y_sup03_cerrado",
        "controles_culata": _desglosar_controles_culata(tiempos_cul),
        "reglajes_familias": _desglosar_reglajes(catalogo_fases),
        "torno_op20": _desglosar_op20(ruta_cig, encaje_comercial),
        "laboratorio_sup03": _calcular_sup03(catalogo_fases, recuento),
    }


def main() -> None:
    """Calcula el desglose humano y de SUP-03 y lo guarda en SQLite."""
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    sup = resultado["laboratorio_sup03"]
    print(
        f"Guardado {DESTINO} | Controles CUL humanos: "
        f"{resultado['controles_culata']['atencion_humana_efectiva_total_s_entrada']} s / 1500 s | "
        f"SUP-03 Al ext: {sup['sensibilidad_aluminio_vigente']['extraccion_al_redondeado_h']} h/año | "
        f"Técnicos SUP-03/turno: {sup['carga_humana_total']['dotacion_recomendada_sup03_por_turno']}"
    )


if __name__ == "__main__":
    main()
