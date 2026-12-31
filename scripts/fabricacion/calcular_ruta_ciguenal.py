"""Calcula tiempos, ocupación de recursos, equivalentes de operario, residencia,
dotación nominal/condicionada y análisis de sensibilidad de la ruta OP-10..OP-140 del cigüeñal.

Ejecutar con: scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_ruta_ciguenal.py
"""

import math
from decimal import ROUND_CEILING, Decimal

import almacen_datos as datos
from programa_anual import (
    BUENAS_ANUALES,
    CALIDAD_ESTIMADA,
    DISPONIBILIDAD_MAQUINA_VDI3423,
    DISPONIBILIDAD_MAQUINA_ZF,
    FRACCION_MANUAL_UTILIZABLE,
    MANUALES_CIGUENAL,
)

ROOT = datos.ROOT
CALENDARIO = ROOT / "data/emplazamiento/resultados/cadencia-objetivo.json"
BALANCE_TAPA = ROOT / "data/fabricacion/resultados/balance-tapa.json"
CONCESION = ROOT / "data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json"
BRIDA = ROOT / "data/fabricacion/resultados/taladrado-brida-ciguenal.json"
DEST = ROOT / "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"

BROCA_OP60_DIAMETRO_MM = 5.0
BROCA_OP60_UTIL_MM = 140.0  # >= 138 mm útiles (28xD) para superar el umbral 137,628 mm de CIG-5-1
BROCA_OP60_SALIDA_MM = 3.0
BROCA_OP60_ENTRADA_MM = 3.5
# Reserva N-1 validada en DES frente al techo estático 99,6 %.
RESERVA_DES_N_MENOS_1 = {
    "rectificadora_cbn_OP90": 4,
    "equilibradora_OP130": 2,
}


def ceil_units(entries, load_s, hours, avail):
    """Calcula el techo entero de puestos equivalentes para un recurso dado."""
    num = Decimal(str(entries)) * Decimal(str(load_s))
    den = Decimal(str(hours)) * Decimal(3600) * Decimal(str(avail))
    return int((num / den).to_integral_value(rounding=ROUND_CEILING))


def main():
    """Genera y guarda el balance reproducible de tiempos y recursos del cigüeñal."""
    cal = datos.load(CALENDARIO)
    horas = min(c["horas_nominales"] for c in cal["cadencias"])
    takt_nominal_s = horas * 3600 / BUENAS_ANUALES
    entradas_anuales = datos.load(BALANCE_TAPA, pointer="/escenarios/0/entradas_anuales")

    gal_nets = datos.load(CONCESION, pointer="/option_c_4straight_approved")
    brida = datos.load(BRIDA)

    # OP-60: 4 taladros rectos pasantes Ø5 mm con broca ≥ 138 mm útiles (140 mm, 28xD)
    vc_op60 = 80.0
    f_op60 = 0.22
    n_op60 = 1000.0 * vc_op60 / (math.pi * BROCA_OP60_DIAMETRO_MM)
    vf_op60 = n_op60 * f_op60
    recorrido_op60_mm = sum(
        n["length_through_semi_mm"] + BROCA_OP60_ENTRADA_MM + BROCA_OP60_SALIDA_MM for n in gal_nets
    )  # +3,5 entrada +3,0 salida
    t_taladro_op60 = 60.0 * recorrido_op60_mm / vf_op60
    t_fresado_asiento_op60 = 4.0 * 3.0  # 4 pequeñas caras planas de entrada en muñequilla
    t_proceso_op60 = round(t_taladro_op60 + t_fresado_asiento_op60, 2)
    t_aux_op60 = (
        25.0 + 4.0 * 6.0 + 12.0
    )  # carga/amarre/tope + 4 indexados/entradas + cambio fresa->broca

    # OP-110: 10 agujeros brida Ø10 con Nachi AQRVDS (reutilizando 46,122 s de taladrado-brida-ciguenal.json sin duplicar)
    t_proceso_op110 = round(brida["tiempo_avance_s"], 2)
    t_aux_op110 = round(
        brida["ocupacion_incremental_maquina_s"] - brida["tiempo_avance_s"] + 25.0, 2
    )
    # 32,0 s (posicionado + cambio) + 25,0 s carga/palpado/descarga sobre apoyos rectificados
    t_control_paso_brida = brida["auxiliares_hipotesis"]["control_pasante_visual_diez_agujeros_s"]

    operaciones = [
        {
            "op": "OP-10",
            "nombre": "Recepción, identidad de colada, reservas, dureza 100 % y END (MT/UT)",
            "recurso": "recepcion_ciguenal",
            "maquina_funcional": "Puesto de recepción y END (compartido lote/100 %)",
            "estado_previo": "Bruto forjado 42CrMo4 +QT (31,375 kg)",
            "estado_posterior": "Preforma liberada con trazabilidad de lote",
            "piezas_simultaneas": 1,
            "proceso_s": 90.0,
            "auxiliares_s": 30.0,
            "operario_s": 110.0,
            "lote_prep": 200,
            "prep_lote_s": 900.0,
            "base": "100 % visual, dureza HBW y plantillas/escaneado + amortización UT/MT y cupón/probeta testigo de colada suministrada aparte en certificado 3.1 (distinta de las 304 metalografías de proceso OP-70/80).",
        },
        {
            "op": "OP-15",
            "nombre": "Centrado por masas y taladrado de puntos de centrado Ø4 en extremos",
            "recurso": "centradora_OP15",
            "maquina_funcional": "Centradora por masas automática (comparador Schenck 400 TBTZ)",
            "estado_previo": "Preforma liberada con trazabilidad de lote",
            "estado_posterior": "Preforma con puntos de centrado forma A Ø4 sobre eje de inercia (excentricidad residual ≤ 0,07 mm)",
            "piezas_simultaneas": 1,
            "proceso_s": 32.0,
            "auxiliares_s": 26.0,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 1200.0,
            "base": "Schenck 400 TBTZ (25–32 s publicados sin carga/descarga; se adopta 32 s) + 26 s de carga/descarga asistida por pórtico sin reamarre intermedio.",
        },
        {
            "op": "OP-20",
            "nombre": "Torneado entre puntos de pistas −602/−110 y amarre en ellas para pista central −355 (Ø64,8 × 20 mm)",
            "recurso": "torno_pistas_OP20",
            "maquina_funcional": "Torno de preparación de pistas con contrapunto y plato compensador (respaldo: amarre bruto Ø69)",
            "estado_previo": "Preforma centrada por masas (puntos Ø4 en extremos)",
            "estado_posterior": "Tres pistas Ø64,8 mm concéntricas al eje de masas A",
            "piezas_simultaneas": 1,
            "proceso_s": 24.0,
            "auxiliares_s": 30.0,
            "operario_s": 18.0,
            "lote_prep": 1000,
            "prep_lote_s": 1200.0,
            "base": "Desbaste Ø69→Ø64,8 en 3 pistas × 20 mm (Sandvik P2.5.Z.HT hipótesis vc=180 m/min, fn=0,25 mm/rev) entre puntos con plato compensador + reamarre para pista central; conserva el presupuesto conservador de 30 s auxiliares que cubre también el respaldo sin OP-15.",
        },
        {
            "op": "OP-30",
            "nombre": "Torneado de resto de apoyos a Ø64,8 mm y hombros con reserva",
            "recurso": "turn_mill_OP30_40_50",
            "maquina_funcional": "Torno multi-eje / turn-mill (compartido OP-30, OP-40, OP-50)",
            "estado_previo": "Tres pistas Ø64,8 mm creadas en OP-20",
            "estado_posterior": "Cinco apoyos a Ø64,8 mm y hombros con 0,5 mm axial",
            "piezas_simultaneas": 1,
            "proceso_s": 46.0,
            "auxiliares_s": 22.0,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 1800.0,
            "criterio_preparacion": "Hipótesis de campaña: reúne al inicio del único amarre los tres presupuestos anteriores de 600 s.",
            "base": "Carga sobre pistas Ø64,8 con luneta central en x=−355; torneado de apoyos, hombros y acuerdos previos sin rectificar. Incluye 8 s para refrentar 1 mm en nueve hombros (3,1 mm radiales a vc=180 m/min y fn=0,25 mm/rev).",
        },
        {
            "op": "OP-40",
            "nombre": "Mecanizado de 4 muñequillas a Ø60,8 mm (2 fases, husillo parado al indexar)",
            "recurso": "turn_mill_OP30_40_50",
            "maquina_funcional": "Torno multi-eje / turn-mill (compartido OP-30, OP-40, OP-50)",
            "estado_previo": "Apoyos a Ø64,8 mm; muñequillas en bruto Ø65 mm",
            "estado_posterior": "Cuatro muñequillas a Ø60,8 mm y acuerdos con reserva; eje C fijado",
            "piezas_simultaneas": 1,
            "proceso_s": 76.0,
            "auxiliares_s": 24.0,
            "operario_s": 0.0,
            "lote_prep": 1000,
            "prep_lote_s": 0.0,
            "base": "Fresado exterior de 4 muñequillas (e=44 mm, 2 fases ±Z, arrastre positivo obligatorio en útil). Mismo amarre secuencial del turn-mill.",
        },
        {
            "op": "OP-50",
            "nombre": "Semiacabado en eje principal de brida F003, nariz F069, cono F067 y hombro F068",
            "recurso": "turn_mill_OP30_40_50",
            "maquina_funcional": "Torno multi-eje / turn-mill (compartido OP-30, OP-40, OP-50)",
            "estado_previo": "Apoyos Ø64,8 y muñequillas Ø60,8; caras extremas con reserva",
            "estado_posterior": "Brida/nariz/cono con reserva de acabado (0,30 mm) y anillo F068 despejado",
            "piezas_simultaneas": 1,
            "proceso_s": 36.0,
            "auxiliares_s": 18.0,
            "operario_s": 12.0,
            "lote_prep": 1000,
            "prep_lote_s": 0.0,
            "base": "Mismo turn-mill sin desmontar de OP-40; incluye despeje del anillo r∈[18;30] en F068 y descarga final de la máquina.",
        },
        {
            "op": "OP-60",
            "nombre": "Taladrado inclinado pasante de 4 galerías CIG-5 Ø5 mm (sin tapones)",
            "recurso": "centro_taladrado_OP60_110",
            "maquina_funcional": "Centro de taladrado multi-eje (compartido OP-60 y OP-110)",
            "estado_previo": "Semiacabado Ø64,8 / Ø60,8 mm",
            "estado_posterior": "4 galerías pasantes Ø5 mm desde corona de muñequilla a apoyo opuesto",
            "piezas_simultaneas": 1,
            "proceso_s": t_proceso_op60,
            "auxiliares_s": t_aux_op60,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 900.0,
            "herramienta_estudio": {
                "referencia_tipo": "CoroDrill 865 / broca profunda Ø5 >= 138 mm útiles con refrigeración interior",
                "diametro_mm": BROCA_OP60_DIAMETRO_MM,
                "longitud_util_mm": BROCA_OP60_UTIL_MM,
                "relacion_L_D": round(BROCA_OP60_UTIL_MM / BROCA_OP60_DIAMETRO_MM, 1),
                "entrada_mm": BROCA_OP60_ENTRADA_MM,
                "salida_mm": BROCA_OP60_SALIDA_MM,
                "refrigeracion_interior_obligatoria": True,
            },
            "base": (
                f"4 recorridos medidos en Fusion ({recorrido_op60_mm:.2f} mm totales c/desahogo), "
                f"broca Ø{BROCA_OP60_DIAMETRO_MM:.0f} × {BROCA_OP60_UTIL_MM:.0f} mm útiles (~28×D, ≥ 138 mm por CIG-5-1) "
                f"con refrigeración interior, vc={vc_op60:.0f} m/min, f={f_op60:.2f} mm/rev + 4 asientos de entrada."
            ),
        },
        {
            "op": "OP-70",
            "nombre": "Temple superficial por inducción en 9 pistas (5 apoyos + 4 muñequillas)",
            "recurso": "celda_induccion_OP70",
            "maquina_funcional": "Celda de inducción con útil propio",
            "estado_previo": "Semiacabado con galerías taladradas y bocas en sobreespesor 0,40 mm",
            "estado_posterior": "Capa endurecida previa al revenido (objetivo acabado ≥53 HRC, 0,7–1,5 mm a 450 HV)",
            "piezas_simultaneas": 1,
            "proceso_s": 54.0,
            "auxiliares_s": 22.0,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 1200.0,
            "base": "Inductores dedicados con guarda 1,5–2,5 mm respecto a R1,5; calentamiento + ducha polimérica por muñón (~6 s/muñón).",
        },
        {
            "op": "OP-80",
            "nombre": "Revenido de alivio en horno (150–180 °C, 60 min meseta, aire)",
            "recurso": "horno_revenido_OP80",
            "maquina_funcional": "Horno discontinuo / continuo por cestas de 36 piezas",
            "estado_previo": "Pistas recién templadas por inducción",
            "estado_posterior": "Tensiones aliviadas; control de deformación/alabeo previo a CBN",
            "piezas_simultaneas": 36,
            "proceso_s": 4500.0,  # 15 min subida + 60 min meseta = 4500 s por cesta de 36 piezas (enfriamiento al aire fuera de cámara o en descarga)
            "auxiliares_s": 540.0,  # carga/descarga de cesta de 36 piezas (15 s/pieza)
            "operario_s": 15.0,
            "operario_s_sensibilidad_antecedente": 10.0,
            "criterio_operario": "Hipótesis conservadora de atención durante los 540 s auxiliares de carga y descarga por cesta. El alabeo carece de cronometraje separado.",
            "lote_prep": 1000,
            "prep_lote_s": 600.0,
            "base": "Meseta obligatoria 60 min Ovako (4.500 s horno / cesta de 36 piezas = 125 s/pieza + 15 s/pieza carga/descarga); enfriamiento en aire fuera de cámara.",
        },
        {
            "op": "OP-90",
            "nombre": "Rectificado CBN de apoyos, muñequillas, hombros y acuerdos R1,5",
            "recurso": "rectificadora_cbn_OP90",
            "maquina_funcional": "Rectificadora CNC CBN con luneta y perfilado de muela R1,5",
            "estado_previo": "Semiacabado templado/revenido (Ø64,8 / Ø60,8 mm)",
            "estado_posterior": "Apoyos Ø64,000±0,0125 y muñequillas Ø60,000±0,0125, Ra ≤ 0,25 µm",
            "piezas_simultaneas": 1,
            "proceso_s": 156.0,
            "auxiliares_s": 34.0,
            "operario_s": 18.0,
            "lote_prep": 1000,
            "prep_lote_s": 1500.0,
            "base": "Secuencia US6878043B1 (desbaste apoyos → desbaste muñequillas → acabado muñequillas → acabado apoyos con luneta). Superacabado aparte solo si Ra>0,25 µm.",
        },
        {
            "op": "OP-100",
            "nombre": "Refrentado de extremos a x=−656,7 y +70 y acabado de brida, nariz, cono y rincón F068–F069",
            "recurso": "torno_extremos_OP100",
            "maquina_funcional": "Torno de acabado de extremos (referencia sobre apoyos rectificados)",
            "estado_previo": "Apoyos/muñequillas acabados; extremos con 3 mm de reserva",
            "estado_posterior": "Longitud 726,70 mm, brida Ø152, nariz Ø32, cono F067 y rincón F068–F069 [0;+0,20] mm",
            "piezas_simultaneas": 1,
            "proceso_s": 44.0,
            "auxiliares_s": 24.0,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 900.0,
            "base": "Elimina 3 mm por extremo en amarre sobre apoyos rectificados; acaba nariz con placa r_ε=0,20 mm.",
        },
        {
            "op": "OP-110",
            "nombre": "Taladrado de 10 agujeros pasantes Ø10 mm en brida (Nachi AQRVDS)",
            "recurso": "centro_taladrado_OP60_110",
            "maquina_funcional": "Centro de taladrado multi-eje (compartido OP-60 y OP-110)",
            "estado_previo": "Brida refrentada a 16,70 mm (F002/F170)",
            "estado_posterior": "10 taladros Ø10±0,075 mm en Ø119 mm (referencia A|B|C)",
            "piezas_simultaneas": 1,
            "proceso_s": t_proceso_op110,
            "auxiliares_s": t_aux_op110,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 600.0,
            "base": "46,122 s de ocupación incremental de taladrado-brida-ciguenal.json + 25 s carga/palpado/descarga (control manual de 30 s aparte).",
        },
        {
            "op": "OP-120",
            "nombre": "Desbarbado de bocas y aristas + lavado técnico de galerías y secado",
            "recurso": "desbarbado_lavado_OP120",
            "maquina_funcional": "Puesto de desbarbado + lavadora técnica de alta presión (lote de 4 o individual)",
            "estado_previo": "Pieza mecanizada completa con aristas y bocas por desbarbar",
            "estado_posterior": "Aristas ISO 13715, bocas [−0,30;−0,05] mm, residuo ≤5 mg (≤1,5 mg galerías)",
            "piezas_simultaneas": 1,
            "proceso_s": 125.0,  # 65 s desbarbado/cepillado mecánico + 60 s lavado/aclarado/secado por pieza equivalente
            "auxiliares_s": 25.0,
            "operario_s": 75.0,
            "lote_prep": 1000,
            "prep_lote_s": 600.0,
            "base": "Desbarbado manual/cepillado de 8 bocas CIG-5, 20 bocas de brida y aristas exteriores + lavado interior dirigido y secado térmico.",
        },
        {
            "op": "OP-130",
            "nombre": "Equilibrado dinámico bifásico y corrección radial autorizada + re-lavado puntual",
            "recurso": "equilibradora_OP130",
            "maquina_funcional": "Equilibradora automática con unidad de taladrado radial y soplado/lavado",
            "estado_previo": "Pieza limpia y seca",
            "estado_posterior": "Desequilibrio residual ≤ 15,0 g·mm/plano (U=1,5 g·mm); arcos Ø160 corregidos si procede",
            "piezas_simultaneas": 1,
            "proceso_s": 42.0,
            "auxiliares_s": 22.0,
            "operario_s": 15.0,
            "lote_prep": 1000,
            "prep_lote_s": 900.0,
            "base": "Medición en 2 planos + taladro radial Ø8–12 mm solo en arcos Ø160 de contrapeso (ligamento ≥8 mm a CIG-5) + desbarbado/re-lavado local.",
        },
        {
            "op": "OP-140",
            "nombre": "Control final (incl. 30 s paso brida), marcaje, protección anticorrosiva y embalaje",
            "recurso": "control_final_OP140",
            "maquina_funcional": "Puesto de control dimensional, boroscopio, protección y bastidor",
            "estado_previo": "Pieza equilibrada y limpia",
            "estado_posterior": "Pieza liberada, aceitada y protegida en bastidor (o retenida/rechazada)",
            "piezas_simultaneas": 1,
            "proceso_s": 78.0,
            "desglose_proceso_s": {
                "control_paso_brida": t_control_paso_brida,
                "resto_control_final_y_proteccion": 78.0 - t_control_paso_brida,
            },
            "auxiliares_s": 18.0,
            "operario_s": 96.0,
            "lote_prep": 200,
            "prep_lote_s": 300.0,
            "base": "El control de paso de brida de taladrado-brida-ciguenal.json está incluido en proceso_s. El resto agrupa metrología en línea, protecciones y la imputación de laboratorio aún pendiente de separar.",
        },
    ]

    total_residencia_pieza = 0.0
    total_ocupacion_equivalente = 0.0
    total_operario = 0.0
    for op in operaciones:
        ciclo = op["proceso_s"] + op["auxiliares_s"]
        prep_pz = op["prep_lote_s"] / op["lote_prep"]
        res_pieza = ciclo + prep_pz
        ocup_eq_pieza = ciclo / op["piezas_simultaneas"] + prep_pz
        op["ciclo_estacion_s"] = round(ciclo, 3)
        op["preparacion_amortizada_s_pieza"] = round(prep_pz, 3)
        op["residencia_pieza_s"] = round(res_pieza, 3)
        op["ocupacion_maquina_s_pieza"] = round(ocup_eq_pieza, 3)
        total_residencia_pieza += res_pieza
        total_ocupacion_equivalente += ocup_eq_pieza
        total_operario += op["operario_s"]

    # Agrupar por recurso funcional compartido (sin duplicar OP-30/40/50 ni OP-60/110)
    orden_recursos = []
    grupos = {}
    for op in operaciones:
        rec = op["recurso"]
        if rec not in grupos:
            orden_recursos.append(rec)
            grupos[rec] = {
                "recurso": rec,
                "maquina_funcional": op["maquina_funcional"],
                "operaciones": [],
                "carga_equivalente_s_pieza": 0.0,
                "operario_s_pieza": 0.0,
            }
        grupos[rec]["operaciones"].append(op["op"])
        grupos[rec]["carga_equivalente_s_pieza"] += op["ocupacion_maquina_s_pieza"]
        grupos[rec]["operario_s_pieza"] += op["operario_s"]

    puestos = []
    for rec in orden_recursos:
        g = grupos[rec]
        carga = round(g["carga_equivalente_s_pieza"], 3)
        es_manual = rec in MANUALES_CIGUENAL
        factor = FRACCION_MANUAL_UTILIZABLE if es_manual else DISPONIBILIDAD_MAQUINA_VDI3423
        u_nom = ceil_units(BUENAS_ANUALES, carga, horas, 1.0)
        u_techo = ceil_units(entradas_anuales, carga, horas, factor)
        u_val = max(u_techo, RESERVA_DES_N_MENOS_1.get(rec, u_techo))
        u_hist_085 = ceil_units(entradas_anuales, carga, horas, 0.85)
        u_opt = ceil_units(entradas_anuales, carga * 0.80, horas, factor)
        u_cons = ceil_units(entradas_anuales, carga * 1.35, horas, factor)
        puestos.append(
            {
                "recurso": rec,
                "tipo_recurso": "manual" if es_manual else "maquina",
                "maquina_funcional": g["maquina_funcional"],
                "operaciones": g["operaciones"],
                "carga_equivalente_s_pieza": carga,
                "operario_s_pieza": round(g["operario_s_pieza"], 2),
                "unidades_nominales": u_nom,
                "unidades_techo_vdi3423_996": u_techo,
                "unidades_validadas_des": u_val,
                "unidades_condicionadas_eta_A": u_val,
                "unidades_historico_085": u_hist_085,
                "sensibilidad_unidades_0_80x": u_opt,
                "sensibilidad_unidades_1_35x": u_cons,
            }
        )

    cuello = max(
        puestos,
        key=lambda p: p["carga_equivalente_s_pieza"] / p["unidades_condicionadas_eta_A"],
    )
    takt_entradas_s = horas * 3600 / entradas_anuales
    op60_110_grupo = next(p for p in puestos if p["recurso"] == "centro_taladrado_OP60_110")
    carga_op60_110 = op60_110_grupo["carga_equivalente_s_pieza"]
    u_op60_110 = op60_110_grupo["unidades_condicionadas_eta_A"]
    cap_3_centros_s = round(
        u_op60_110 * horas * 3600 * DISPONIBILIDAD_MAQUINA_VDI3423 / entradas_anuales, 3
    )
    holgura_op60_110_s = round(cap_3_centros_s - carga_op60_110, 3)
    t_taladro_max_s = round(t_taladro_op60 + holgura_op60_110_s, 2)
    vf_min_s = round(60.0 * recorrido_op60_mm / t_taladro_max_s, 1)
    f_min_vc80 = round(vf_min_s / n_op60, 3)
    escenarios_28xd = []
    for nombre_esc, vc_esc, f_esc, cambio_piloto_s in (
        ("nominal_catalogo_ISOP_GGG80", 80.0, 0.22, 0.0),
        ("conservador_42CrMo4_QT_f015", 60.0, 0.15, 0.0),
        ("piloto_separado_mas_f015", 60.0, 0.15, 12.0),
        ("reduccion_mitad_avance_f011", 80.0, 0.11, 0.0),
    ):
        vf_esc = (1000.0 * vc_esc / (math.pi * BROCA_OP60_DIAMETRO_MM)) * f_esc
        t_tal_esc = 60.0 * recorrido_op60_mm / vf_esc
        carga_op60_esc = round(
            t_tal_esc + t_fresado_asiento_op60 + t_aux_op60 + cambio_piloto_s + 900.0 / 1000.0,
            2,
        )
        carga_comp_esc = round(
            carga_op60_esc - (t_proceso_op60 + t_aux_op60 + 0.9) + carga_op60_110, 2
        )
        u_esc = ceil_units(entradas_anuales, carga_comp_esc, horas, DISPONIBILIDAD_MAQUINA_VDI3423)
        escenarios_28xd.append(
            {
                "escenario": nombre_esc,
                "vc_m_min": vc_esc,
                "f_mm_rev": f_esc,
                "vf_mm_min": round(vf_esc, 1),
                "cambio_piloto_adicional_s": cambio_piloto_s,
                "tiempo_taladrado_op60_s": round(t_tal_esc, 2),
                "carga_compartida_op60_110_s_pieza": carga_comp_esc,
                "centros_vdi3423_996": u_esc,
            }
        )

    payload = {
        "alcance": "Balance nominal reproducible de ruta OP-10..OP-140 para el cigüeñal bajo disponibilidad técnica VDI 3423 (A_T=0,996 en máquinas, + reserva N-1 validada en DES para OP-90 y OP-130) y fracción manual utilizable f=0,85 en OP-10 y OP-140; tiempos de corte/inducción/CBN/desbarbado son hipótesis explícitas de estudio sujetas a validación.",
        "programa": {
            "piezas_buenas_anuales": BUENAS_ANUALES,
            "horas_nominales_anuales": horas,
            "takt_nominal_s": round(takt_nominal_s, 3),
            "takt_nominal_entradas_s": round(takt_entradas_s, 6),
            "calidad_hipotesis_eta": CALIDAD_ESTIMADA,
            "disponibilidad_tecnica_maquina_vdi3423": DISPONIBILIDAD_MAQUINA_VDI3423,
            "disponibilidad_tecnica_maquina_zf": DISPONIBILIDAD_MAQUINA_ZF,
            "fraccion_tiempo_manual_utilizable": FRACCION_MANUAL_UTILIZABLE,
            "entradas_anuales_hipotesis": entradas_anuales,
        },
        "resumen_pieza": {
            "residencia_pieza_total_s": round(total_residencia_pieza, 3),
            "residencia_pieza_total_min": round(total_residencia_pieza / 60.0, 2),
            "ocupacion_equivalente_total_s_pieza": round(total_ocupacion_equivalente, 3),
            "trabajo_operario_directo_s_pieza": round(total_operario, 2),
            "total_unidades_equivalentes_nominales": sum(p["unidades_nominales"] for p in puestos),
            "total_unidades_equivalentes_condicionadas": sum(
                p["unidades_condicionadas_eta_A"] for p in puestos
            ),
            "recurso_cuello_de_botella": cuello["recurso"],
            "carga_cuello_s_pieza": cuello["carga_equivalente_s_pieza"],
            "criterio_cuello": "Mayor carga por unidad del parque condicionado, con igual disponibilidad y calendario; candidato estático, no capacidad dinámica.",
            "limite_residencia": "Suma de ciclos y preparación amortizada; no incluye espera de formación de cesta ni enfriamiento exterior.",
        },
        "operaciones": operaciones,
        "puestos_funcionales": puestos,
        "contraste_op60_28xd_y_compartido_op110": {
            "diametro_mm": BROCA_OP60_DIAMETRO_MM,
            "longitud_util_adoptada_mm": BROCA_OP60_UTIL_MM,
            "umbral_geometrico_CIG_5_1_mm": 137.628,
            "relacion_L_D_nominal": round(BROCA_OP60_UTIL_MM / BROCA_OP60_DIAMETRO_MM, 1),
            "refrigeracion_interior_obligatoria": True,
            "recorrido_total_cuatro_galerias_mm": round(recorrido_op60_mm, 2),
            "carga_compartida_base_s_pieza": carga_op60_110,
            "centros_base_vdi3423": u_op60_110,
            "techo_3_centros_vdi3423_s_pieza": cap_3_centros_s,
            "holgura_hasta_4_centro_s_pieza": holgura_op60_110_s,
            "tiempo_taladrado_max_sin_4_centro_s": t_taladro_max_s,
            "vf_min_sin_4_centro_mm_min": vf_min_s,
            "f_min_a_vc80_sin_4_centro_mm_rev": f_min_vc80,
            "escenarios_sensibilidad_42CrMo4_QT": escenarios_28xd,
            "vida_util_y_coste_broca": "Sin medida física ni tarifa en Bloque 4.4 (filos/brocas especiales excluidos sin asumir coste cero); las condiciones de partida (80 m/min, 0,22 mm/rev) derivan de cita GGG80 y requieren cualificación en 42CrMo4 +QT junto con presión/filtración de taladrina.",
        },
        "nota_superacabado_condicional": (
            "Si la rectificadora CBN (OP-90) no garantiza Ra <= 0,25 um de forma estable en las nueve pistas, "
            "se añade una estación dedicada de superacabado por piedra/cinta (OP-95 condicional, ~35–45 s/pieza, 1 unidad condicionada) "
            "sin consumir los 0,30 mm de rectificado ni duplicar tiempo en OP-90."
        ),
    }
    datos.save(DEST, payload)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")
    print(
        f"Suma convencional de ciclos y preparacion: {payload['resumen_pieza']['residencia_pieza_total_s']} s ({payload['resumen_pieza']['residencia_pieza_total_min']} min) | Ocupacion eq.: {payload['resumen_pieza']['ocupacion_equivalente_total_s_pieza']} s"
    )
    for p in puestos:
        print(
            f"  {p['recurso']:26s} | ops={','.join(p['operaciones']):18s} | {p['carga_equivalente_s_pieza']:7.2f} s/pz | "
            f"nom={p['unidades_nominales']} | cond={p['unidades_condicionadas_eta_A']} [{p['sensibilidad_unidades_0_80x']}..{p['sensibilidad_unidades_1_35x']}]"
        )


if __name__ == "__main__":
    main()
