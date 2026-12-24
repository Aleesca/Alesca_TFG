"""Redibujo comercial compactado en paridad de I-45-COM y U-45-COM sobre el programa común 5N/5N."""

from __future__ import annotations

import heapq
from copy import deepcopy
from decimal import ROUND_HALF_UP, Decimal
from html import escape
from itertools import pairwise
from math import ceil, hypot, isclose

import almacen_datos as datos
import calcular_encaje_espacial_iu as iu
from _encaje_iu_grafo import (
    _aisle_centerline,
    _build_aisle_crossings,
    _port_on_adjacent_aisle,
)
from calcular_almacenamiento_preliminar import disponer
from calcular_aparcamiento_operativo import DESTINO as APARCAMIENTO_OPERATIVO
from contrastar_continuidad_fabricacion import ENCAJE, TRAMOS
from planos_bloque_social import ESTILOS_PLANOS_SOCIALES, render_planos_sociales
from simulacion_determinista import simulacion_determinista as det
from simular_cobertura_turno import VELOCIDAD_PEATON_M_S
from simular_reparto_local_culata import (
    DESTINO as REPARTO_CULATA,
)
from simular_reparto_local_culata import (
    _cargar_fases_cul01,
    extraer_geometria_local,
    simular_reparto_local,
)
from validar_sup08 import DESTINO as VALIDACION_SUP08
from validar_sup08 import (
    M2_ACCESIBLE,
    M2_INODORO,
    M2_LAVABO,
    OBJETIVO_IDA_ASEO_S,
)

ROOT = iu.ROOT
DESTINO = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
HTML = DESTINO.with_suffix(".html")

PASILLO_ALMACEN_M = 3.6
NIVELES_ALMACEN = {"ALM-PT": 5, "ALM-ENT": 5}
ALTURA_CERCHA_M = [10.0, 10.5]
ALMACEN_BASE_3N_2N_M2 = 10023.18

TAP01_E1_UDS = 5
TAP01_E1_AREA_M2 = 320.0
OP20_TORNO = (8.389, 6.5)
OP20_UDS = 1
CUL03_LAVADORA = (7.254, 6.78)
CUL03_UDS = 4
OP30_50_COM = (9.8, 8.68)
OP30_50_UDS = 4
OP60_110_UDS = 3
OP60_110_AREA_M2 = 144.0

# Distribución que usan los demás cálculos; la otra queda como antecedente comparado.
ELEGIDA = "U-45"

APARCAMIENTO_BASE_PLAZAS = 278
APARCAMIENTO_BASE_M2 = 8340.0
APARCAMIENTO_SENS_PLAZAS = 334
APARCAMIENTO_SENS_M2 = 10020.0
ESPERA_CAMIONES_BASE_M2 = 160.0
FONDO_PATIO_BASE_M = 32.0
BANDA_ESPERA_EXT_M = 4.0
VIAL_PCI_M = 6.0
PASO_PEATONAL_SUR_M = 2.0

# Núcleos de aseos de taller: huecos libres comparados. El primero se elige
# por los grupos críticos y el segundo por los puestos que aún superan el criterio.
ASEO_TALLER_LADOS_M = (6.0, 4.0)
ASEO_TALLER_VESTIBULO_M2 = 10.0
NUCLEOS_ASEO_TALLER = (
    {
        "id": "ASEO-T2",
        "cabinas": {"estandar": 2, "accesibles": 1},
        "prioridad": "grupos_criticos",
        "candidatos": (
            {"id": "junto_expedicion", "x_m": 60.6, "y_m": 67.4, "puerta_m": (63.6, 71.4), "pasillo": "TRUNK-DIV-W"},
            {"id": "junto_tapa", "x_m": 71.6, "y_m": 33.5, "puerta_m": (74.6, 37.5), "pasillo": "TRUNK-AL-C"},
            {"id": "esquina_noroeste", "x_m": 41.4, "y_m": 116.8, "puerta_m": (44.9, 116.8), "pasillo": "TRUNK-MID1"},
        ),
    },
    {
        "id": "ASEO-T3",
        "cabinas": {"estandar": 1, "accesibles": 1},
        "prioridad": "fuera_de_criterio",
        "candidatos": (
            {"id": "noreste_troncal", "x_m": 185.5, "y_m": 115.2, "puerta_m": (191.5, 117.2), "pasillo": "PED-E"},
            {"id": "noreste_fachada", "x_m": 185.5, "y_m": 121.2, "puerta_m": (191.5, 123.2), "pasillo": "PED-E"},
            {"id": "entre_residuos_y_utillaje", "x_m": 129.0, "y_m": 115.2, "lados_m": (4.0, 6.0), "puerta_m": (131.0, 115.2), "pasillo": "TRUNK-N"},
        ),
    },
)
PUERTA_SUP08_M = (150.5, 26.0)
ORIGENES_CRITICOS = ("OP-10", "OP-140", "REC-AL-1", "TAP-")

# Retención de tapas: bastidor de estudio y picos del piloto
PIEZAS_BASTIDOR = 12
BASTIDOR_FRENTE_M = 1.0
BASTIDOR_FONDO_M = 1.2
HOLGURA_BASTIDORES_M = 0.10
PICOS_Q_TAP_PIEZAS = {"A996_base": 72, "A980_ZF": 67}


def construir_programa_comercial(canonical: dict) -> dict:
    """Construye el programa espacial comercial común (116 base + OP-95 + reservas, almacenes 5N/5N a 3,60 m)."""
    alm_cfg = canonical["datos"]["data/emplazamiento/almacenamiento-preliminar.json"]["disposicion"]
    ent = disponer(1251, 1, NIVELES_ALMACEN["ALM-ENT"], PASILLO_ALMACEN_M, alm_cfg)
    pt = disponer(1607, 3, NIVELES_ALMACEN["ALM-PT"], PASILLO_ALMACEN_M, alm_cfg)

    prog45 = iu._build_program_dedicado_45(iu.build_spatial_program(canonical))
    areas_com = {
        "ALM-ENT": ent["superficie_m2"],
        "ALM-PT": pt["superficie_m2"],
        "TAP-01": TAP01_E1_AREA_M2,
        "OP-20": round(OP20_UDS * OP20_TORNO[0] * OP20_TORNO[1], 2),
        "CUL-03": round(CUL03_UDS * CUL03_LAVADORA[0] * CUL03_LAVADORA[1], 2),
        "OP-30-50": round(OP30_50_UDS * OP30_50_COM[0] * OP30_50_COM[1], 2),
        "OP-60-110": OP60_110_AREA_M2,
    }

    puestos_nuevos = []
    for item in prog45["puestos_base"]:
        nuevo = deepcopy(item)
        if item["id"] == "TAP-01":
            nuevo["unidades"] = TAP01_E1_UDS
            nuevo["superficie_total_m2"] = areas_com["TAP-01"]
            nuevo["nota"] = "TAP-01 E1 con ATC (5 uds validadas VDI 3423 / DES, 320,0 m² + 64,0 m² reserva)"
        elif item["id"] == "OP-20":
            nuevo["unidades"] = OP20_UDS
            nuevo["superficie_total_m2"] = areas_com["OP-20"]
            nuevo["nota"] = "Un torno instalado comparador Haas ST-30L (8,389 × 6,500 m) + plaza reservada OP-20-RES (54,53 m²)"
        elif item["id"] == "CUL-03":
            nuevo["unidades"] = CUL03_UDS
            nuevo["superficie_total_m2"] = areas_com["CUL-03"]
            nuevo["nota"] = "Cuatro lavadoras comparador MecWash MWX600 (7,254 × 6,780 m/ud.)"
        elif item["id"] == "OP-30-50":
            nuevo["unidades"] = OP30_50_UDS
            nuevo["superficie_total_m2"] = areas_com["OP-30-50"]
            nuevo["nota"] = "Cuatro centros comparador Komatsu GPM320 (9,80 × 8,68 m/ud.)"
        elif item["id"] == "OP-60-110":
            nuevo["unidades"] = OP60_110_UDS
            nuevo["superficie_total_m2"] = areas_com["OP-60-110"]
            nuevo["nota"] = "Tres centros de taladrado (18,0 × 8,0 m) + reserva RES-OP-60 (6,0 × 8,0 m)"
        puestos_nuevos.append(nuevo)

    almacenes_nuevos = []
    for item in prog45["almacenes"]:
        nuevo = deepcopy(item)
        info = ent if item["id"] == "ALM-ENT" else pt
        nuevo["superficie_m2"] = info["superficie_m2"]
        nuevo["lados_m"] = info["lados_m"]
        nuevo["niveles"] = NIVELES_ALMACEN[item["id"]]
        nuevo["pasillo_m"] = PASILLO_ALMACEN_M
        almacenes_nuevos.append(nuevo)

    cuarentenas_nuevas = []
    for item in prog45["cuarentenas"]:
        nuevo = deepcopy(item)
        if item["id"] == "Q-CIG-FIN":
            nuevo["superficie_m2"] = 30.0
            nuevo["lados_m"] = [4.0, 7.5]
            nuevo["nota"] = "Cuarentena final cigüeñales (4,0 × 7,5 m, 6 bastidores en 1 fila con holgura, cubre pico 62 pz)"
        cuarentenas_nuevas.append(nuevo)

    prog = deepcopy(prog45)
    prog["puestos_base"] = puestos_nuevos
    prog["almacenes"] = almacenes_nuevos
    prog["cuarentenas"] = cuarentenas_nuevas
    prog["superficie_cuarentenas_m2"] = round(
        sum(q["superficie_m2"] for q in cuarentenas_nuevas), 2
    )
    prog["total_unidades_base"] = sum(p["unidades"] for p in puestos_nuevos)
    prog["recuento_aluminio_common"] = sum(
        p["unidades"]
        for p in puestos_nuevos
        if p["familia"] in {"comun_aluminio", "culata", "tapa"}
    )
    prog["recuento_acero"] = sum(
        p["unidades"] for p in puestos_nuevos if p["familia"] == "ciguenal"
    )
    prog["superficie_produccion_base_m2"] = round(
        sum(p["superficie_total_m2"] for p in puestos_nuevos), 2
    )
    prog["superficie_produccion_con_op95_m2"] = round(
        prog["superficie_produccion_base_m2"] + prog["reserva_condicional_OP95"]["superficie_m2"],
        2,
    )
    prog["superficie_almacenes_m2"] = round(sum(a["superficie_m2"] for a in almacenes_nuevos), 2)
    prog["ahorro_almacenes_vs_base_3n_2n_m2"] = round(
        ALMACEN_BASE_3N_2N_M2 - prog["superficie_almacenes_m2"], 2
    )
    neto_pb = round(
        prog["superficie_produccion_con_op95_m2"]
        + prog["superficie_almacenes_m2"]
        + prog["superficie_operaciones_logisticas_m2"]
        + prog["superficie_buffers_wip_m2"]
        + prog["superficie_cuarentenas_m2"]
        + prog["superficie_apoyos_m2"],
        2,
    )
    prog["superficie_funcional_neta_total_m2"] = neto_pb
    prog["superficie_funcional_construida_total_m2"] = round(
        neto_pb + prog["superficie_plantas_elevadas_sup08_m2"], 2
    )
    prog["almacenes_disposicion"] = {"ALM-ENT": ent, "ALM-PT": pt}
    return prog


def build_layout_I45_com(base_i45: dict) -> dict:
    """Construye I-45-COM (204,6 × 116,2 m) con 45 centros CUL-01 y reservas interiores planificadas."""
    old = {e["id"]: e for e in base_i45["elementos"]}
    dx = -23.4
    largo, ancho = 204.6, 116.2
    items = [
        iu._block("ALM-ENT", "warehouse", 0.0, 0.0, 28.4, 42.4, "any1", "almacen", label="ALM-ENT 5N (1.204,2 m²)"),
        iu._block("SUP-01-07-OP-IN", "ops", 0.0, 42.4, 12.0, 42.0, "any1", "entrada", label="Muelles IN (504 m²)"),
        iu._block("TRUNK-W-REC", "aisle", 12.0, 42.4, 5.0, 58.8, "none", "vehiculos", label="Troncal Recepción O (5,0 m)"),
        iu._block("TRUNK-W-HOR", "aisle", 17.0, 42.4, 11.4, 5.0, "none", "vehiculos", label="Troncal Hor. O (5,0 m)"),
        iu._block("REC-AL", "prod", 17.0, 47.4, 3.5, 21.0, "any1", "aluminio", label="REC-AL (7 uds)"),
        iu._block("Q-REC-AL", "quarantine", 17.0, 70.0, 4.0, 6.0, "any1", "aluminio", label="Q-REC-AL"),
        iu._block("TRUNK-W-INT", "aisle", 28.4, 0.0, 5.0, 82.5, "none", "vehiculos", label="Troncal Interior O (5,0 m)"),
    ]
    for bid in (
        "TRUNK-S-AL",
        "TRUNK-AL-C",
        "BR-AL1S",
        "BR-AL2S",
        "BR-AL3S",
        "BR-AL1N",
        "BR-AL2N",
        "BR-AL3N",
        "BR-AL4",
        "CUL-A-A",
        "CUL-A-B",
        "BASE-MAN-CUL",
        "CUL-BRUTO-C1",
        "ESP-CUL-B-OUT",
        "CUL-A-D1",
        "CUL-A-D2",
        "ESP-CUL-A-IN",
        "ESP-CUL-A-OUT",
        "CUL-CIERRES-E1",
        "ESP-CUL-C-IN",
        "CUL-CIERRES-F",
        "Q-TAP",
        "TAP-04",
        "TAP-03",
        "WIP-TAP-1",
        "TAP-02",
        "PED-PROD-W",
        "PED-SUP-N",
        "SUP-08-PB",
        "SUP-08-COM",
        "SUP-08-OFF",
        "PED-SUP-E",
        "PED-N-AL",
    ):
        bloque = deepcopy(old[bid])
        bloque["x_m"] = round(bloque["x_m"] + dx, 3)
        items.append(bloque)

    items += [
        iu._block("TAP-01-1", "prod", round(97.2 + dx, 3), 5.0, 16.0, 16.0, "both_EW", "aluminio", "TAP-01", "TAP-01 E1 (4 uds)", 4),
        iu._block("TAP-01-2", "prod", round(97.2 + dx, 3), 21.0, 8.0, 8.0, "any1", "aluminio", "TAP-01", "TAP-01 E1 (1 ud)", 1),
        iu._block("RES-TAP-01", "reserve", round(105.2 + dx, 3), 21.0, 8.0, 8.0, "any1", "condicional", label="RES-TAP-01"),
        iu._block("RES-CUL-BRUTO", "reserve", round(56.8 + dx, 3), 42.5, 8.0, 8.0, "any1", "condicional", label="RES-CUL-BRUTO"),
        iu._block("RES-CUL-A", "reserve", round(77.0 + dx, 3), 50.5, 16.0, 8.0, "both_EW", "condicional", label="RES-CUL-A"),
        iu._block("RES-CUL-CIERRES", "reserve", round(105.2 + dx, 3), 42.5, 8.0, 8.0, "any1", "condicional", label="RES-CUL-CIERRES"),
        iu._block("WIP-CUL-1", "wip", 114.2, 70.5, 4.0, 12.0, "any1", "aluminio", label="WIP-CUL-1"),
        iu._block("Q-CUL", "quarantine", 114.2, 62.0, 4.0, 7.5, "any1", "aluminio", label="Q-CUL"),
        iu._block("CUL-02", "prod", 118.2, 73.5, 8.0, 9.0, "any1", "aluminio", "CUL-02", "CUL-02 (6 uds)", 6),
        iu._block("CUL-04", "prod", 118.2, 51.5, 8.0, 21.0, "any1", "aluminio", "CUL-04", "CUL-04 (12 uds)", 12),
        iu._block("BR-AL5", "aisle", 126.2, 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 5 (4,2 m)"),
        iu._block("CUL-03", "prod", 130.4, 53.484, 6.78, 29.016, "any1", "aluminio", "CUL-03", "CUL-03 (4 MWX600)", 4),
        iu._block("TRUNK-E-INT", "aisle", 140.2, 0.0, 5.0, 96.2, "none", "vehiculos", label="Troncal Interior E (5,0 m)"),
        iu._block("ALM-PT", "warehouse", 145.2, 0.0, 59.4, 66.6, "any1", "almacen", label="ALM-PT 5N (3.956,0 m²)"),
        iu._block("SUP-01-07-OP-OUT", "ops", 154.6, 66.6, 50.0, 12.0, "any1", "salida", label="Muelles OUT (600 m²)"),
        iu._block("TRUNK-E", "aisle", 145.2, 78.6, 59.4, 5.0, "none", "vehiculos", label="Troncal Norte PT (5,0 m)"),
        iu._block("BR-FE-E", "aisle", 199.6, 83.6, 5.0, 12.6, "none", "vehiculos", label="Enlace Este Fe (5,0 m)"),
        iu._block("TRUNK-SEP-FE", "aisle", 17.0, 82.5, 123.2, 5.0, "none", "vehiculos", label="Barrera Al/Fe (5,0 m)"),
        iu._block("OP-10", "prod", 17.0, 87.5, 15.0, 4.0, "any1", "acero", label="OP-10 (3 uds)"),
        iu._block("Q-REC-FE", "quarantine", 17.0, 92.2, 6.0, 4.0, "any1", "acero", label="Q-REC-FE"),
        iu._block("WIP-CIG-1", "wip", 23.0, 92.2, 9.0, 4.0, "any1", "acero", label="WIP-CIG-1 (48 pz · 4 bast.)"),
        iu._block("OP-20-1", "prod", 32.3, 89.7, 8.389, 6.5, "any1", "acero", "OP-20", "OP-20-1 (1 ud)", 1),
        iu._block("OP-20-RES", "reserve", 40.7, 89.7, 8.389, 6.5, "any1", "condicional", label="OP-20-RES"),
        iu._block("OP-30-50", "prod", 49.5, 87.5, 39.2, 8.68, "any1", "acero", "OP-30-50", "OP-30/50 GPM320 (4 uds)", 4),
        iu._block("OP-70", "prod", 89.2, 88.7, 15.0, 7.5, "any1", "acero", label="OP-70 (2 uds)"),
        iu._block("WIP-CIG-2A", "wip", 104.7, 88.2, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2A (4->36)"),
        iu._block("OP-80", "prod", 110.2, 88.2, 22.5, 8.0, "any1", "acero", label="OP-80 (3 uds)"),
        iu._block("WIP-CIG-2B", "wip", 133.2, 88.2, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2B (3x36 · 60 min)"),
        iu._block("PED-N-CIG1", "aisle", 138.7, 87.5, 1.5, 8.7, "none", "peaton", label="Paso Peatonal Fe-1"),
        iu._block("OP-120", "prod", 145.2, 88.7, 25.5, 7.5, "any1", "acero", label="OP-120 (3 uds)"),
        iu._block("Q-CIG-120", "quarantine", 171.2, 92.2, 2.0, 4.0, "any1", "acero", label="Q-CIG-120"),
        iu._block("OP-130", "prod", 173.7, 90.2, 12.0, 6.0, "any1", "acero", label="OP-130 (2 uds)"),
        iu._block("OP-140", "prod", 186.2, 88.2, 5.0, 8.0, "any1", "acero", label="OP-140 (2 uds)"),
        iu._block("Q-CIG-FIN", "quarantine", 191.7, 88.7, 4.0, 7.5, "any1", "acero", label="Q-CIG-FIN"),
        iu._block("TRUNK-CIG", "aisle", 17.0, 96.2, 187.6, 5.0, "none", "vehiculos", label="Troncal Cigüeñal (5,0 m)"),
        iu._block("OP-90", "prod", 17.0, 101.2, 38.0, 8.0, "any1", "acero", label="OP-90 CBN (4 uds)"),
        iu._block("Q-CIG-90", "quarantine", 55.5, 101.2, 4.0, 2.0, "any1", "acero", label="Q-CIG-90"),
        iu._block("OP-95", "cond", 60.0, 101.2, 6.5, 6.5, "any1", "condicional", label="OP-95 (Reserva)"),
        iu._block("OP-100", "prod", 67.0, 101.2, 12.0, 8.0, "any1", "acero", label="OP-100 (2 uds)"),
        iu._block("OP-60-110", "prod", 79.5, 101.2, 18.0, 8.0, "any1", "acero", label="OP-60/110 (3 uds)"),
        iu._block("RES-OP-60", "reserve", 97.5, 101.2, 6.0, 8.0, "any1", "condicional", label="RES-OP-60"),
        iu._block("WIP-CIG-3", "wip", 116.0, 101.2, 4.5, 8.0, "any1", "acero", label="WIP-CIG-3"),
        iu._block("SUP-03", "support", 122.0, 101.2, 16.0, 15.0, "any1", "calidad", label="SUP-03 Laboratorio"),
        iu._block("PED-N-CIG2", "aisle", 138.7, 101.2, 1.5, 15.0, "none", "peaton", label="Paso Peatonal Fe-N"),
        iu._block("SUP-05-06", "support", 141.0, 101.2, 36.0, 15.0, "any1", "residuos", label="SUP-05-06 Residuos/Salas"),
        iu._block("SUP-04", "support", 179.0, 101.2, 24.0, 15.0, "any1", "apoyo", label="SUP-04 Utillajes/Mant."),
    ]
    bruta = round(largo * ancho, 2)
    return {
        "id": "I-45-COM",
        "nombre": "Implantación I-45 comercial compactada (5N/5N · 3,60 m · 204,6×116,2 m)",
        "largo_m": largo,
        "ancho_m": ancho,
        "superficie_bruta_m2": bruta,
        "superficie_plantas_elevadas_m2": 1440.0,
        "superficie_construida_total_m2": round(bruta + 1440.0, 2),
        "relacion_aspecto": round(largo / ancho, 3),
        "elementos": items,
    }


def build_layout_U45_com(base_i45: dict) -> dict:
    """Construye U-45-COM (193,0 × 125,2 m) con 1 OP-20 + OP-20-RES, 4 CUL-03, 5 TAP-01 E1 y reservas."""
    old_i = {e["id"]: e for e in base_i45["elementos"]}
    largo, ancho = 193.0, 125.2
    dx_n = 71.6 - 56.8
    items = [
        iu._block("ALM-PT", "warehouse", 0.0, 0.0, 66.6, 59.4, "any1", "almacen", label="ALM-PT 5N (3.956,0 m²)"),
        iu._block("SUP-01-07-OP-OUT", "ops", 0.0, 59.4, 50.0, 12.0, "any1", "salida", label="Muelles OUT (600 m²)"),
        iu._block("TRUNK-DIV-W", "aisle", 0.0, 71.4, 66.6, 5.0, "none", "vehiculos", label="Separación Logística O (5,0 m)"),
        iu._block("SUP-01-07-OP-IN", "ops", 0.0, 76.4, 42.0, 12.0, "any1", "entrada", label="Muelles IN (504 m²)"),
        iu._block("ALM-ENT", "warehouse", 0.0, 88.4, 42.4, 28.4, "any1", "almacen", label="ALM-ENT 5N (1.204,2 m²)"),
        iu._block("TRUNK-MID1", "aisle", 42.4, 76.4, 5.0, 40.4, "none", "vehiculos", label="Troncal Servicio C1 (5,0 m)"),
        iu._block("TRUNK-MID2", "aisle", 66.6, 0.0, 5.0, 82.5, "none", "vehiculos", label="Troncal Retorno Al/Fe (5,0 m)"),
        iu._block("REC-AL-1", "prod", 47.4, 76.4, 14.0, 3.0, "any1", "aluminio", "REC-AL", "REC-AL 1 (4 uds)", 4),
        iu._block("REC-AL-2", "prod", 47.4, 79.5, 10.5, 3.0, "any1", "aluminio", "REC-AL", "REC-AL 2 (3 uds)", 3),
        iu._block("Q-REC-AL", "quarantine", 62.0, 76.4, 4.0, 6.0, "any1", "aluminio", label="Q-REC-AL"),
        iu._block("TRUNK-S-AL", "aisle", 71.6, 0.0, 73.0, 5.0, "none", "vehiculos", label="Troncal Sur Al (5,0 m)"),
        iu._block("TRUNK-AL-C", "aisle", 71.6, 37.5, 115.4, 5.0, "none", "vehiculos", label="Troncal Al-Centro (5,0 m)"),
        iu._block("TAP-01-1", "prod", 71.6, 5.0, 16.0, 16.0, "both_EW", "aluminio", "TAP-01", "TAP-01 E1 (4 uds)", 4),
        iu._block("TAP-01-2", "prod", 71.6, 21.0, 8.0, 8.0, "any1", "aluminio", "TAP-01", "TAP-01 E1 (1 ud)", 1),
        iu._block("RES-TAP-01", "reserve", 79.6, 21.0, 8.0, 8.0, "any1", "condicional", label="RES-TAP-01"),
        iu._block("BR-AL1S", "aisle", 87.6, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 1S (4,2 m)"),
        iu._block("TAP-04", "prod", 91.8, 5.0, 3.5, 9.0, "any1", "aluminio", label="TAP-04 (3 uds)"),
        iu._block("TAP-03", "prod", 91.8, 14.2, 7.0, 7.0, "any1", "aluminio", label="TAP-03 (1 ud)"),
        iu._block("WIP-TAP-1", "wip", 91.8, 21.4, 4.0, 8.0, "any1", "aluminio", label="WIP-TAP-1"),
        iu._block("TAP-02", "prod", 91.8, 29.6, 6.0, 6.0, "any1", "aluminio", label="TAP-02 (4 uds)"),
        iu._block("Q-TAP", "quarantine", 95.8, 5.0, 4.0, 5.0, "any1", "aluminio", label="Q-TAP"),
        iu._block("BR-AL2S", "aisle", 100.0, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 2S (4,2 m)"),
        iu._block("CUL-A-B", "prod", 104.2, 5.0, 16.0, 24.0, "both_EW", "aluminio", "CUL-01-A", "CUL-A B (6 uds)", 6),
        iu._block("BASE-MAN-CUL", "support", 104.2, 29.5, 4.0, 6.0, "any1", "aluminio", label="BASE-MAN-CUL"),
        iu._block("BR-AL3S", "aisle", 120.2, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 3S (4,2 m)"),
        iu._block("CUL-A-A", "prod", 124.4, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01-A", "CUL-A A (8 uds)", 8),
        iu._block("BR-AL4S", "aisle", 140.4, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 4S (4,2 m)"),
    ]
    for bid in (
        "BR-AL1N",
        "BR-AL2N",
        "BR-AL3N",
        "BR-AL4",
        "CUL-BRUTO-C1",
        "ESP-CUL-B-OUT",
        "CUL-A-D1",
        "CUL-A-D2",
        "ESP-CUL-A-IN",
        "ESP-CUL-A-OUT",
        "CUL-CIERRES-E1",
        "ESP-CUL-C-IN",
        "CUL-CIERRES-F",
    ):
        bloque = deepcopy(old_i[bid])
        bloque["x_m"] = round(bloque["x_m"] + dx_n, 3)
        items.append(bloque)

    items += [
        iu._block("RES-CUL-BRUTO", "reserve", round(56.8 + dx_n, 3), 42.5, 8.0, 8.0, "any1", "condicional", label="RES-CUL-BRUTO"),
        iu._block("RES-CUL-A", "reserve", round(77.0 + dx_n, 3), 50.5, 16.0, 8.0, "both_EW", "condicional", label="RES-CUL-A"),
        iu._block("RES-CUL-CIERRES", "reserve", round(105.2 + dx_n, 3), 42.5, 8.0, 8.0, "any1", "condicional", label="RES-CUL-CIERRES"),
        iu._block("WIP-CUL-1", "wip", round(114.2 + 38.2, 3), 70.5, 4.0, 12.0, "any1", "aluminio", label="WIP-CUL-1"),
        iu._block("Q-CUL", "quarantine", round(114.2 + 38.2, 3), 62.0, 4.0, 7.5, "any1", "aluminio", label="Q-CUL"),
        iu._block("CUL-02", "prod", round(118.2 + 38.2, 3), 73.5, 8.0, 9.0, "any1", "aluminio", "CUL-02", "CUL-02 (6 uds)", 6),
        iu._block("CUL-04", "prod", round(118.2 + 38.2, 3), 51.5, 8.0, 21.0, "any1", "aluminio", "CUL-04", "CUL-04 (12 uds)", 12),
        iu._block("BR-AL5", "aisle", round(126.2 + 38.2, 3), 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 5 (4,2 m)"),
        iu._block("CUL-03", "prod", round(130.4 + 38.2, 3), 53.484, 6.78, 29.016, "any1", "aluminio", "CUL-03", "CUL-03 (4 MWX600)", 4),
        iu._block("PED-PROD-W", "aisle", 149.0, 16.0, 1.5, 20.0, "none", "peaton", label="Paso Acceso Producción"),
        iu._block("PED-SUP-N", "aisle", 149.0, 36.0, 44.0, 1.5, "none", "peaton", label="Paso Peatonal Social N"),
        iu._block("SUP-08-PB", "support", 150.5, 16.0, 36.0, 20.0, "ped_only", "personas", "SUP-08", "SUP-08 PB+P2+P3"),
        iu._block("SUP-08-COM", "support", 150.5, 6.0, 18.0, 10.0, "ped_only", "personas", "SUP-08", "SUP-08 Comedor"),
        iu._block("SUP-08-OFF", "support", 150.5, 0.0, 10.0, 6.0, "ped_only", "personas", "SUP-08", "SUP-08 Office"),
        iu._block("PED-E", "aisle", 191.5, 37.5, 1.5, 87.7, "none", "peaton", label="Paso Peatonal Este"),
        iu._block("BR-U-E", "aisle", 187.0, 37.5, 4.5, 45.0, "none", "vehiculos", label="Ramal U-E (4,5 m)"),
        iu._block("TRUNK-SEP-FE", "aisle", 47.4, 82.5, 144.1, 5.0, "none", "vehiculos", label="Barrera Al/Fe (5,0 m)"),
        iu._block("OP-140", "prod", 47.4, 87.5, 5.0, 8.0, "any1", "acero", label="OP-140 (2 uds)"),
        iu._block("Q-CIG-FIN", "quarantine", 53.0, 88.0, 4.0, 7.5, "any1", "acero", label="Q-CIG-FIN"),
        iu._block("OP-130", "prod", 58.0, 89.5, 12.0, 6.0, "any1", "acero", label="OP-130 (2 uds)"),
        iu._block("Q-CIG-120", "quarantine", 70.5, 91.5, 2.0, 4.0, "any1", "acero", label="Q-CIG-120"),
        iu._block("OP-120", "prod", 73.0, 88.0, 25.5, 7.5, "any1", "acero", label="OP-120 (3 uds)"),
        iu._block("WIP-CIG-3", "wip", 99.0, 87.5, 4.5, 8.0, "any1", "acero", label="WIP-CIG-3"),
        iu._block("OP-100", "prod", 104.0, 87.5, 12.0, 8.0, "any1", "acero", label="OP-100 (2 uds)"),
        iu._block("OP-95", "cond", 116.5, 89.0, 6.5, 6.5, "any1", "condicional", label="OP-95 (Reserva)"),
        iu._block("OP-90", "prod", 123.5, 87.5, 38.0, 8.0, "any1", "acero", label="OP-90 CBN (4 uds)"),
        iu._block("Q-CIG-90", "quarantine", 162.0, 91.5, 2.0, 4.0, "any1", "acero", label="Q-CIG-90"),
        iu._block("WIP-CIG-2B", "wip", 165.0, 87.5, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2B (3x36 · 60 min)"),
        iu._block("BR-CIG-E1", "aisle", 187.0, 87.5, 4.5, 8.0, "none", "vehiculos", label="Enlace Este CIG-1 (4,5 m)"),
        iu._block("TRUNK-CIG-M", "aisle", 47.4, 95.5, 144.1, 6.0, "none", "vehiculos", label="Troncal Cigüeñal M (6,0 m)"),
        iu._block("Q-REC-FE", "quarantine", 47.4, 101.5, 6.0, 4.0, "any1", "acero", label="Q-REC-FE"),
        iu._block("WIP-CIG-1", "wip", 53.4, 101.5, 9.0, 4.0, "any1", "acero", label="WIP-CIG-1 (48 pz · 4 bast.)"),
        iu._block("OP-10", "prod", 47.4, 106.2, 15.0, 4.0, "any1", "acero", label="OP-10 (3 uds)"),
        iu._block("OP-20-1", "prod", 62.6, 101.5, 8.389, 6.5, "any1", "acero", "OP-20", "OP-20-1 (1 ud)", 1),
        iu._block("OP-20-RES", "reserve", 71.0, 101.5, 8.389, 6.5, "any1", "condicional", label="OP-20-RES"),
        iu._block("OP-30-50", "prod", 79.6, 101.5, 39.2, 8.68, "any1", "acero", "OP-30-50", "OP-30/50 GPM320 (4 uds)", 4),
        iu._block("OP-60-110", "prod", 119.0, 101.5, 18.0, 8.0, "any1", "acero", label="OP-60/110 (3 uds)"),
        iu._block("RES-OP-60", "reserve", 137.0, 101.5, 6.0, 8.0, "any1", "condicional", label="RES-OP-60"),
        iu._block("OP-70", "prod", 143.2, 101.5, 15.0, 7.5, "any1", "acero", label="OP-70 (2 uds)"),
        iu._block("WIP-CIG-2A", "wip", 158.5, 101.5, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2A (4->36)"),
        iu._block("OP-80", "prod", 163.8, 101.5, 22.5, 8.0, "any1", "acero", label="OP-80 (3 uds)"),
        iu._block("BR-CIG-E2", "aisle", 187.0, 101.5, 4.5, 8.7, "none", "vehiculos", label="Enlace Este CIG-2 (4,5 m)"),
        iu._block("TRUNK-N", "aisle", 47.4, 110.2, 144.1, 5.0, "none", "vehiculos", label="Troncal Técnico N (5,0 m)"),
        iu._block("SUP-03", "support", 47.4, 115.2, 24.0, 10.0, "any1", "calidad", label="SUP-03 Laboratorio"),
        iu._block("SUP-05-06", "support", 75.0, 115.2, 54.0, 10.0, "any1", "residuos", label="SUP-05-06 Residuos/Salas"),
        iu._block("SUP-04", "support", 133.0, 115.2, 36.0, 10.0, "any1", "apoyo", label="SUP-04 Utillajes/Mant."),
    ]
    bruta = round(largo * ancho, 2)
    return {
        "id": "U-45-COM",
        "nombre": "Implantación U-45 comercial compactada (5N/5N · 3,60 m · 193,0×125,2 m)",
        "largo_m": largo,
        "ancho_m": ancho,
        "superficie_bruta_m2": bruta,
        "superficie_plantas_elevadas_m2": 1440.0,
        "superficie_construida_total_m2": round(bruta + 1440.0, 2),
        "relacion_aspecto": round(largo / ancho, 3),
        "elementos": items,
    }


def bloque_aseo_taller(nucleo_id: str, candidato: dict) -> dict:
    """Construye el recinto de un núcleo de taller en la ubicación indicada."""
    return iu._block(
        nucleo_id,
        "support",
        candidato["x_m"],
        candidato["y_m"],
        *candidato.get("lados_m", ASEO_TALLER_LADOS_M),
        "ped_only",
        "personas",
        label="Aseos de taller",
    )


def _distancia_a_rect(punto: tuple[float, float], b: dict) -> float:
    """Distancia ortogonal desde un punto de pasillo al borde de un bloque."""
    return max(b["x_m"] - punto[0], 0.0, punto[0] - b["x_m"] - b["ancho_m"]) + max(
        b["y_m"] - punto[1], 0.0, punto[1] - b["y_m"] - b["alto_m"]
    )


def trazar_ruta_peatonal(
    layout: dict, origen_id: str, puerta: tuple[float, float], pasillo: str | None
) -> dict:
    """Ruta más corta desde un puesto a SUP-08 (pasillo=None) o a un núcleo.

    Se camina por troncales y corredores peatonales (PED-PROD-W, PED-SUP-N y
    PED-E, unidos a los troncales en los cruces catalogados); un ramal de
    máquinas solo sirve para salir del puesto que linda con él. La ruta acaba
    en la puerta, sin recorrido interior.
    """
    by_id = {e["id"]: e for e in layout["elementos"]}
    origen = by_id[origen_id]
    lineas, puertos = [], []
    for a in layout["elementos"]:
        if a["categoria"] != "aisle" or min(a["ancho_m"], a["alto_m"]) < 4.19:
            continue
        linea = (a["id"], _aisle_centerline(a), a)
        puerto = _port_on_adjacent_aisle(origen, linea)
        if a["id"].startswith("TRUNK-") or puerto is not None:
            lineas.append(linea)
        if puerto is not None:
            puertos.append((a["id"], puerto))
    puntos: dict[str, set] = {a[0]: set() for a in lineas}
    aristas = [(u, v, w) for u, v, w in _build_aisle_crossings(lineas, puntos)]
    for aid, puerto in puertos:
        puntos[aid].add(puerto)

    def _manhattan(u: tuple, v: tuple) -> float:
        return abs(u[0] - v[0]) + abs(u[1] - v[1])

    # PED-PROD-W -> PED-SUP-N -> PED-E, con salida a troncales en cada cruce
    cruces = {
        c["id"]: tuple(c["ubicacion_m"])
        for c in _catalogar_cruces_comerciales()["U-45"]["cruces"]
    }
    x_oeste = _aisle_centerline(by_id["PED-PROD-W"])[1]
    y_norte = _aisle_centerline(by_id["PED-SUP-N"])[1]
    x_este = _aisle_centerline(by_id["PED-E"])[1]
    social = cruces["CR-U-COM-05"]
    puntos["TRUNK-AL-C"].add(social)
    aristas.append(((x_oeste, y_norte), social, _manhattan((x_oeste, y_norte), social)))
    corredor_este = [(x_este, y_norte)]
    for cruce, troncal in (
        ("CR-U-COM-06", "TRUNK-SEP-FE"),
        ("CR-U-COM-07", "TRUNK-CIG-M"),
        ("CR-U-COM-08", "TRUNK-N"),
    ):
        actual = cruces[cruce]
        fin = (by_id[troncal]["x_m"] + by_id[troncal]["ancho_m"], actual[1])
        puntos[troncal].add(fin)
        aristas.append((actual, fin, _manhattan(actual, fin)))
        corredor_este.append(actual)

    tramos = []
    if pasillo is None:
        tramos.append([puerta, (x_oeste, puerta[1]), (x_oeste, y_norte)])
    else:
        orientacion, eje, _, _ = _aisle_centerline(by_id[pasillo])
        sobre_eje = (puerta[0], eje) if orientacion == "H" else (eje, puerta[1])
        if pasillo == "PED-E":
            corredor_este.append(sobre_eje)
        else:
            puntos[pasillo].add(sobre_eje)
        aristas.append((sobre_eje, puerta, _manhattan(sobre_eje, puerta)))
    tramos.append([(x_oeste, y_norte), *sorted(corredor_este, key=lambda p: p[1])])
    for tramo in tramos:
        aristas += [(u, v, _manhattan(u, v)) for u, v in pairwise(tramo)]

    for aid, (orientacion, _, _, _), _ in lineas:
        k = 0 if orientacion == "H" else 1
        ordenados = sorted(puntos[aid], key=lambda p, k=k: p[k])
        aristas += [(u, v, _manhattan(u, v)) for u, v in pairwise(ordenados)]

    grafo: dict[tuple, list] = {}
    for u, v, w in aristas:
        if u != v:
            grafo.setdefault(u, []).append((v, w))
            grafo.setdefault(v, []).append((u, w))

    dist = {p: _distancia_a_rect(p, origen) for _, p in puertos}
    previo: dict[tuple, tuple] = {}
    cola = [(d, p) for p, d in dist.items()]
    heapq.heapify(cola)
    while cola:
        d, u = heapq.heappop(cola)
        if d > dist[u] + 1e-9:
            continue
        for v, w in grafo.get(u, []):
            if d + w + 1e-9 < dist.get(v, float("inf")):
                dist[v] = d + w
                previo[v] = u
                heapq.heappush(cola, (d + w, v))

    camino = [puerta]
    while camino[-1] in previo:
        camino.append(previo[camino[-1]])
    metros = dist[puerta]
    return {
        "metros": round(metros, 2),
        "ida_s": round(metros / VELOCIDAD_PEATON_M_S, 1),
        "ida_vuelta_s": round(2 * metros / VELOCIDAD_PEATON_M_S, 1),
        "trazado_m": [[round(x, 2), round(y, 2)] for x, y in reversed(camino)],
    }


def evaluar_aseos_taller(layout: dict) -> dict:
    """Ubica los núcleos de taller y traza rutas solo con SUP-08 y con ellos."""
    ids = {n["id"] for n in NUCLEOS_ASEO_TALLER}
    base = [e for e in layout["elementos"] if e["id"] not in ids]
    sup08 = next(e for e in base if e["id"] == "SUP-08-PB")
    origenes = [
        e["id"]
        for e in base
        if e["categoria"] == "prod" or e["id"] in {"SUP-03", "SUP-04"}
    ]
    antes = {
        o: trazar_ruta_peatonal(layout, o, PUERTA_SUP08_M, None) for o in origenes
    }
    mejores = dict(antes)
    destinos = dict.fromkeys(origenes, "SUP-08-PB")
    implantados: list[dict] = []
    nucleos = []
    for spec in NUCLEOS_ASEO_TALLER:
        if spec["prioridad"] == "grupos_criticos":
            objetivo = [o for o in origenes if o.startswith(ORIGENES_CRITICOS)]
        else:
            objetivo = [o for o in origenes if mejores[o]["ida_s"] > OBJETIVO_IDA_ASEO_S]
        candidatos = []
        for candidato in spec["candidatos"]:
            bloque = bloque_aseo_taller(spec["id"], candidato)
            variante = dict(layout, elementos=[*base, *implantados, bloque])
            iu._check_envelope_and_overlaps(
                variante["elementos"], layout["largo_m"], layout["ancho_m"], layout["id"]
            )
            rutas = {
                o: trazar_ruta_peatonal(
                    variante, o, candidato["puerta_m"], candidato["pasillo"]
                )
                for o in origenes
            }
            metros = {o: min(rutas[o]["metros"], mejores[o]["metros"]) for o in origenes}
            candidatos.append(
                {
                    "id": candidato["id"],
                    "objetivo_max_m": max((metros[o] for o in objetivo), default=0.0),
                    "todos_max_m": max(metros.values()),
                    "candidato": candidato,
                    "bloque": bloque,
                    "rutas": rutas,
                }
            )
        elegido = min(candidatos, key=lambda c: (c["objetivo_max_m"], c["todos_max_m"]))
        implantados.append(elegido["bloque"])
        for o, ruta in elegido["rutas"].items():
            if ruta["metros"] < mejores[o]["metros"]:
                mejores[o], destinos[o] = ruta, spec["id"]

        cabinas = spec["cabinas"]
        bloque = elegido["bloque"]
        nucleos.append(
            {
                "id": spec["id"],
                "ubicacion": elegido["id"],
                "x_m": bloque["x_m"],
                "y_m": bloque["y_m"],
                "ancho_m": bloque["ancho_m"],
                "alto_m": bloque["alto_m"],
                "superficie_m2": round(bloque["ancho_m"] * bloque["alto_m"], 2),
                "superficie_requerida_m2": round(
                    cabinas["estandar"] * (M2_INODORO + M2_LAVABO)
                    + cabinas["accesibles"] * (M2_ACCESIBLE + M2_LAVABO)
                    + ASEO_TALLER_VESTIBULO_M2,
                    1,
                ),
                "puerta_m": list(elegido["candidato"]["puerta_m"]),
                "pasillo_de_acceso": elegido["candidato"]["pasillo"],
                "cabinas": cabinas,
                "uso": "Cabinas completas con lavabo, cierre propio y uso separado.",
                "puerta": "Corredera; no invade el pasillo.",
                "ventilacion": "Prevista extracción mecánica propia a cubierta; caudal sin dimensionar.",
                "saneamiento": "Trazado hasta la red, pendiente o bombeo sin definir.",
                "candidatos": [
                    {k: c[k] for k in ("id", "objetivo_max_m", "todos_max_m")}
                    for c in candidatos
                ],
            }
        )

    rutas = []
    for o in origenes:
        bloque = next(e for e in base if e["id"] == o)
        rutas.append(
            {
                "origen": o,
                "grupo_critico": o.startswith(ORIGENES_CRITICOS),
                "recta_a_sup08_m": round(
                    hypot(
                        max(0.0, sup08["x_m"] - bloque["x_m"] - bloque["ancho_m"], bloque["x_m"] - sup08["x_m"] - sup08["ancho_m"]),
                        max(0.0, sup08["y_m"] - bloque["y_m"] - bloque["alto_m"], bloque["y_m"] - sup08["y_m"] - sup08["alto_m"]),
                    ),
                    2,
                ),
                "antes": antes[o],
                "destino": destinos[o],
                "despues": mejores[o],
            }
        )
    return {
        "criterio_red": (
            "Troncales y corredores peatonales unidos en los cruces CR-U-COM-05..08; "
            "ramales solo para salir del puesto contiguo; sin recorrido interior."
        ),
        "velocidad_m_s": VELOCIDAD_PEATON_M_S,
        "criterio_eleccion": (
            "Menor ida máxima desde los puestos objetivo de cada núcleo: grupos "
            "críticos para ASEO-T2 y puestos fuera de criterio para ASEO-T3."
        ),
        "nucleos": nucleos,
        "rutas": rutas,
    }


def ubicar_bastidores_q_tap(layout: dict) -> dict:
    """Sitúa bastidores en Q-TAP con retirada frontal desde un pasillo, sin moverse otros."""
    by_id = {e["id"]: e for e in layout["elementos"]}
    q = by_id["Q-TAP"]
    paso = BASTIDOR_FRENTE_M + HOLGURA_BASTIDORES_M

    def _caben(longitud: float) -> int:
        return int((longitud + HOLGURA_BASTIDORES_M + 1e-9) // paso)

    posiciones = [
        {
            "frente": "BR-AL2S",
            "x_m": round(q["x_m"] + q["ancho_m"] - BASTIDOR_FONDO_M, 2),
            "y_m": round(q["y_m"] + i * paso, 2),
            "ancho_m": BASTIDOR_FONDO_M,
            "alto_m": BASTIDOR_FRENTE_M,
        }
        for i in range(_caben(q["alto_m"]))
    ] + [
        {
            "frente": "TRUNK-S-AL",
            "x_m": round(q["x_m"] + i * paso, 2),
            "y_m": q["y_m"],
            "ancho_m": BASTIDOR_FRENTE_M,
            "alto_m": BASTIDOR_FONDO_M,
        }
        for i in range(_caben(q["ancho_m"] - BASTIDOR_FONDO_M))
    ]

    def _solapan(a: dict, b: dict) -> bool:
        return (
            min(a["x_m"] + a["ancho_m"], b["x_m"] + b["ancho_m"]) - max(a["x_m"], b["x_m"]) > 1e-6
            and min(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"]) - max(a["y_m"], b["y_m"]) > 1e-6
        )

    for i, pos in enumerate(posiciones):
        pasillo = by_id[pos["frente"]]
        if pos["frente"] == "BR-AL2S":
            inicio = pos["x_m"] + pos["ancho_m"]
            retirada = dict(pos, x_m=inicio, ancho_m=pasillo["x_m"] - inicio)
            cubierto = (
                pasillo["y_m"] <= pos["y_m"]
                and pos["y_m"] + pos["alto_m"] <= pasillo["y_m"] + pasillo["alto_m"]
            )
        else:
            fin = pasillo["y_m"] + pasillo["alto_m"]
            retirada = dict(pos, y_m=fin, alto_m=pos["y_m"] - fin)
            cubierto = (
                pasillo["x_m"] <= pos["x_m"]
                and pos["x_m"] + pos["ancho_m"] <= pasillo["x_m"] + pasillo["ancho_m"]
            )
        dentro = (
            q["x_m"] <= pos["x_m"]
            and pos["x_m"] + pos["ancho_m"] <= q["x_m"] + q["ancho_m"] + 1e-9
            and q["y_m"] <= pos["y_m"]
            and pos["y_m"] + pos["alto_m"] <= q["y_m"] + q["alto_m"] + 1e-9
        )
        otros = [p for j, p in enumerate(posiciones) if j != i]
        bloques = [e for e in layout["elementos"] if e["id"] not in {"Q-TAP", pos["frente"]}]
        if not dentro or not cubierto or any(_solapan(pos, p) for p in otros):
            raise ValueError(f"Bastidor {i + 1} de Q-TAP mal situado")
        if any(_solapan(retirada, b) for b in [*otros, *bloques]):
            raise ValueError(f"Bastidor {i + 1} de Q-TAP sin retirada libre")

    requeridos = {k: ceil(v / PIEZAS_BASTIDOR) for k, v in PICOS_Q_TAP_PIEZAS.items()}
    return {
        "bastidor_frente_fondo_m": [BASTIDOR_FRENTE_M, BASTIDOR_FONDO_M],
        "piezas_por_bastidor": PIEZAS_BASTIDOR,
        "holgura_entre_bastidores_m": HOLGURA_BASTIDORES_M,
        "posiciones": posiciones,
        "capacidad_bastidores": len(posiciones),
        "capacidad_piezas": len(posiciones) * PIEZAS_BASTIDOR,
        "fila_unica_con_holgura_bastidores": _caben(q["alto_m"]),
        "picos_piezas": PICOS_Q_TAP_PIEZAS,
        "bastidores_requeridos": requeridos,
        "cumple": len(posiciones) >= max(requeridos.values()),
        "condicion": "Falta verificar el pasillo de maniobra del equipo de retirada y la parada en el ramal.",
    }


def _verificar_segregacion_y_cul01(layout: dict) -> float:
    """Comprueba separación >= 5,0 m entre bloques Al/Fe y no mezcla entre grupos CUL-01."""
    elementos = layout["elementos"]
    cul_blocks = [b for b in elementos if b["canonical_id"].startswith("CUL-01-")]
    if sum(b["unidades_subbloque"] for b in cul_blocks) != 45:
        raise ValueError(f"{layout['id']} no suma 45 centros en CUL-01")
    for idx, bloque_a in enumerate(cul_blocks):
        for bloque_b in cul_blocks[idx + 1 :]:
            if bloque_a["canonical_id"] != bloque_b["canonical_id"] and iu._rects_share_edge(bloque_a, bloque_b):
                raise ValueError(f"{layout['id']} mezcla arista entre {bloque_a['id']} y {bloque_b['id']}")

    al = [b for b in elementos if b["corriente"] == "aluminio"]
    fe = [b for b in elementos if b["corriente"] == "acero"]
    separacion = min(
        hypot(
            max(0.0, a["x_m"] - f["x_m"] - f["ancho_m"], f["x_m"] - a["x_m"] - a["ancho_m"]),
            max(0.0, a["y_m"] - f["y_m"] - f["alto_m"], f["y_m"] - a["y_m"] - a["alto_m"]),
        )
        for a in al
        for f in fe
    )
    if separacion < 5.0 - 1e-6:
        raise ValueError(f"{layout['id']} segregación Al/Fe insuficiente: {separacion} m")
    return round(separacion, 2)


def _catalogar_cruces_comerciales() -> dict:
    """Cataloga los cruces puntuales e interfaces paralelas de los redibujos comerciales I-45 y U-45."""
    return {
        "I-45": {
            "cruces": [
                {
                    "id": "CR-I-COM-01",
                    "ubicacion_m": [14.5, 44.9],
                    "flujos": ["Transferencia SUP-01-07-OP-IN -> REC-AL / ALM-ENT", "Tráfico en esquina TRUNK-W-REC / TRUNK-W-HOR (5,0 m)"],
                    "tratamiento": "Espejos y prioridad de descarga sin invadir el paso directo ALM-ENT ↔ OP-IN.",
                },
                {
                    "id": "CR-I-COM-02",
                    "ubicacion_m": [30.9, 85.0],
                    "flujos": ["Enlace barras/forja OP-10 <-> ALM-ENT", "Cruce TRUNK-W-INT (5,0 m) con barrera TRUNK-SEP-FE (5,0 m)"],
                    "tratamiento": "Cruce ortogonal señalizado con prioridad de retorno hacia cabecera Oeste sin entrar en pasillos Al.",
                },
                {
                    "id": "CR-I-COM-03",
                    "ubicacion_m": [142.7, 98.7],
                    "flujos": ["Contenedores cerrados viruta Al (CUL-01/TAP-01 -> SUP-05-06)", "Flujo longitudinal de acero en TRUNK-CIG (5,0 m) vía TRUNK-E-INT"],
                    "tratamiento": "Contenedores cerrados por lote con franja controlada desde TRUNK-E-INT hacia acceso Sur de SUP-05-06.",
                },
                {
                    "id": "CR-I-COM-04",
                    "ubicacion_m": [139.45, 40.0],
                    "flujos": ["Peatones PED-SUP-E / PED-SUP-N -> PED-N-AL", "Tráfico vehicular en extremo Este de TRUNK-AL-C (5,0 m)"],
                    "tratamiento": "Paso peatonal balizado con barrera de retención y espejo convexo (RD 486/1997).",
                },
                {
                    "id": "CR-I-COM-05",
                    "ubicacion_m": [139.45, 85.0],
                    "flujos": ["Peatones PED-N-AL -> PED-N-CIG1", "Desembocadura Este de TRUNK-SEP-FE (5,0 m)"],
                    "tratamiento": "Paso peatonal protegido con quitamiedos y señalización prioritaria en cabecera.",
                },
                {
                    "id": "CR-I-COM-06",
                    "ubicacion_m": [139.45, 98.7],
                    "flujos": ["Peatones PED-N-CIG1 -> PED-N-CIG2", "Cruce único de acero sobre TRUNK-CIG (5,0 m)"],
                    "tratamiento": "Paso peatonal protegido con barrera de retención y control visual; elimina CR-I-07/08 previos.",
                },
            ],
            "interfaces_paralelas": [
                "PED-PROD-W / PED-SUP-N (x=101,2..140,2; y=16,0..37,5) || SUP-08-PB / TRUNK-AL-C con barandilla y rodapié (RD 486/1997).",
                "PED-N-AL / PED-N-CIG1..2 (x=138,7..140,2) || TRUNK-E-INT (x=140,2..145,2) con defensa física continua hasta pasos en y=40,0 / 85,0 / 98,7.",
            ],
        },
        "U-45": {
            "cruces": [
                {
                    "id": "CR-U-COM-01",
                    "ubicacion_m": [6.0, 73.9],
                    "flujos": ["Muelles Oeste salida OUT (Sur) y entrada IN (Norte)"],
                    "tratamiento": "Separación interior de 5,0 m (TRUNK-DIV-W) sin troncal interpuesto a almacenes; persiste riesgo de maniobra en playa exterior común.",
                },
                {
                    "id": "CR-U-COM-02",
                    "ubicacion_m": [44.9, 79.5],
                    "flujos": ["Recepción aluminio SUP-01-07-OP-IN -> REC-AL / ALM-ENT", "Tráfico en TRUNK-MID1 (5,0 m)"],
                    "tratamiento": "Paso balizado sobre TRUNK-MID1 respetando contacto directo ALM-ENT ↔ OP-IN al Oeste.",
                },
                {
                    "id": "CR-U-COM-03",
                    "ubicacion_m": [69.1, 40.0],
                    "flujos": ["Retornos aluminio TAP-04 / CUL-04 hacia ALM-PT", "Tráfico transversal N-S en TRUNK-MID2 (5,0 m) y salida a TRUNK-SEP-FE (y=85,0)"],
                    "tratamiento": "Regulación de intersección en eje TRUNK-MID2 manteniendo segregación Al vs Fe.",
                },
                {
                    "id": "CR-U-COM-04",
                    "ubicacion_m": [135.0, 98.5],
                    "flujos": ["Ida de forja/mecanizado OP-20..80 (fila Norte)", "Retorno OP-90..140 y reentrada OP-100 -> OP-110 -> WIP-CIG-3 -> OP-120 en TRUNK-CIG-M (6,0 m)"],
                    "tratamiento": "Flujo regulado y segregado en cuna no abrasiva sobre TRUNK-CIG-M sin invadir zona aluminio.",
                },
                {
                    "id": "CR-U-COM-05",
                    "ubicacion_m": [149.75, 40.0],
                    "flujos": ["Peatones salida PB vestuarios (PED-PROD-W / PED-SUP-N)", "Tráfico vehicular en TRUNK-AL-C (5,0 m)"],
                    "tratamiento": "Paso peatonal balizado con barrera de retención y espejo junto a acceso Sur de CUL-01 (RD 486/1997).",
                },
                {
                    "id": "CR-U-COM-06",
                    "ubicacion_m": [192.25, 85.0],
                    "flujos": ["Peatones corredor PED-E", "Desembocadura Este de TRUNK-SEP-FE (5,0 m)"],
                    "tratamiento": "Paso peatonal perimetral Este protegido con quitamiedos en cabecera de TRUNK-SEP-FE.",
                },
                {
                    "id": "CR-U-COM-07",
                    "ubicacion_m": [192.25, 98.5],
                    "flujos": ["Peatones corredor PED-E", "Desembocadura Este de TRUNK-CIG-M (6,0 m)"],
                    "tratamiento": "Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera Este de TRUNK-CIG-M.",
                },
                {
                    "id": "CR-U-COM-08",
                    "ubicacion_m": [192.25, 112.7],
                    "flujos": ["Peatones corredor PED-E", "Desembocadura Este de TRUNK-N (5,0 m)"],
                    "tratamiento": "Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera Este de TRUNK-N.",
                },
            ],
            "interfaces_paralelas": [
                "PED-PROD-W / PED-SUP-N (x=149,0..193,0; y=16,0..37,5) || TRUNK-AL-C (y=37,5..42,5) con barrera física continua.",
                "PED-E (x=191,5..193,0; y=37,5..125,2) || BR-U-E y enlaces Este CIG-1/2 con pasos únicamente en cabeceras catalogadas.",
            ],
        },
    }


def _distancia_od_layout(dist_fn, origen: str, destino: str) -> float:
    """Adapta orígenes/destinos de CUL-01 al reparto dedicado 8+19+18 sobre el grafo del layout."""
    if destino == "CUL-01":
        return dist_fn(origen, "CUL-01-BRUTO")
    if origen == "CUL-01":
        if destino == "WIP-CUL-1":
            return dist_fn("CUL-01-CIERRES", destino)
        ponderada = (
            8 * dist_fn("CUL-01-BRUTO", destino)
            + 19 * dist_fn("CUL-01-A", destino)
            + 18 * dist_fn("CUL-01-CIERRES", destino)
        ) / 45.0
        return round(ponderada, 2)
    return dist_fn(origen, destino)


def _medir_matriz_od_comercial(matriz_base: list[dict], dist_I, dist_U) -> tuple[list[dict], dict]:
    """Calcula la matriz O-D comercial completa y sus totales ida e ida+vuelta por grupo."""
    pares = []
    tot_I = Decimal("0.00")
    tot_U = Decimal("0.00")
    tot_I_rt = Decimal("0.00")
    tot_U_rt = Decimal("0.00")
    por_grupo: dict[str, dict[str, Decimal]] = {}

    for row in matriz_base:
        origen_lbl = "CUL-01-CIERRES" if row["origen"] == "CUL-01" and row["destino"] == "WIP-CUL-1" else (
            "CUL-01 (8+19+18)" if row["origen"] == "CUL-01" else row["origen"]
        )
        destino_lbl = "CUL-01-BRUTO" if row["destino"] == "CUL-01" else row["destino"]
        dI = _distancia_od_layout(dist_I, row["origen"], row["destino"])
        dU = _distancia_od_layout(dist_U, row["origen"], row["destino"])
        v = row["viajes_anuales"]
        if isinstance(v, (int, float)):
            dI_dec = Decimal(f"{dI:.2f}")
            dU_dec = Decimal(f"{dU:.2f}")
            v_dec = Decimal(str(v))
            kmI_dec = (dI_dec * v_dec / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            kmU_dec = (dU_dec * v_dec / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            kmI_rt_dec = (kmI_dec * Decimal(2)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            kmU_rt_dec = (kmU_dec * Decimal(2)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tot_I += kmI_dec
            tot_U += kmU_dec
            tot_I_rt += kmI_rt_dec
            tot_U_rt += kmU_rt_dec
            grp = por_grupo.setdefault(row["grupo"], {"I": Decimal("0.00"), "U": Decimal("0.00")})
            grp["I"] += kmI_dec
            grp["U"] += kmU_dec
            kmI, kmU, kmI_rt, kmU_rt = float(kmI_dec), float(kmU_dec), float(kmI_rt_dec), float(kmU_rt_dec)
        else:
            kmI = kmU = kmI_rt = kmU_rt = "ND"

        pares.append(
            {
                "id": row["id"],
                "grupo": row["grupo"],
                "origen": origen_lbl,
                "destino": destino_lbl,
                "unidad_transferencia": row["unidad_transferencia"],
                "viajes_anuales": row["viajes_anuales"],
                "viajes_diarios_medios": row["viajes_diarios_medios"],
                "distancia_I_m": dI,
                "distancia_U_m": dU,
                "delta_U_menos_I_m": round(dU - dI, 2),
                "km_anuales_ida_I": kmI,
                "km_anuales_ida_U": kmU,
                "km_anuales_ida_y_vuelta_I": kmI_rt,
                "km_anuales_ida_y_vuelta_U": kmU_rt,
                "descripcion": row["descripcion"],
            }
        )

    delta = tot_U - tot_I
    pct = (Decimal(100) * delta / tot_I).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    resumen = {
        "I_km_anuales_ida": float(tot_I),
        "U_km_anuales_ida": float(tot_U),
        "delta_U_menos_I_km_ida": float(delta),
        "diferencia_porcentual_U_vs_I": float(pct),
        "I_km_anuales_ida_y_vuelta_2x": float(tot_I_rt),
        "U_km_anuales_ida_y_vuelta_2x": float(tot_U_rt),
        "por_grupo_km_ida": {
            k: {"I_km_ida": float(vals["I"]), "U_km_ida": float(vals["U"])}
            for k, vals in por_grupo.items()
        },
    }
    return pares, resumen


def _recalcular_traspasos_cul01(layout: dict, dist_fn) -> dict:
    """Recalcula eje y borde a borde de los dos enlaces entre esperas de CUL-01."""
    staging = ("BASE-MAN-CUL", "ESP-CUL-B-OUT", "ESP-CUL-A-IN", "ESP-CUL-A-OUT", "ESP-CUL-C-IN")
    anchos = {bid: iu._single_aisle_width(layout, bid) for bid in staging}
    out = {}
    for key, orig, dst in (
        ("L1_BRUTO_A", "ESP-CUL-B-OUT", "ESP-CUL-A-IN"),
        ("L2_A_CIERRES", "ESP-CUL-A-OUT", "ESP-CUL-C-IN"),
    ):
        acc_e = dist_fn("BASE-MAN-CUL", orig)
        ida_e = dist_fn(orig, dst)
        ret_e = dist_fn(dst, "BASE-MAN-CUL")
        vac_e = dist_fn(dst, orig)
        acc_b = iu._r2(acc_e + anchos["BASE-MAN-CUL"] / 2.0 + anchos[orig] / 2.0)
        ida_b = iu._r2(ida_e + anchos[orig] / 2.0 + anchos[dst] / 2.0)
        ret_b = iu._r2(ret_e + anchos[dst] / 2.0 + anchos["BASE-MAN-CUL"] / 2.0)
        vac_b = iu._r2(vac_e + anchos[dst] / 2.0 + anchos[orig] / 2.0)
        out[key] = {
            "origen": orig,
            "destino": dst,
            "ancho_pasillo_origen_m": anchos[orig],
            "ancho_pasillo_destino_m": anchos[dst],
            "eje_m": {
                "acceso": acc_e,
                "ida": ida_e,
                "retorno_base": ret_e,
                "retorno_vacia": vac_e,
                "ciclo_simple": iu._r2(acc_e + ida_e + ret_e),
                "ciclo_acoplado_vacia": iu._r2(acc_e + ida_e + vac_e + acc_e),
            },
            "borde_a_borde_m": {
                "acceso": acc_b,
                "ida": ida_b,
                "retorno_base": ret_b,
                "retorno_vacia": vac_b,
                "ciclo_simple": iu._r2(acc_b + ida_b + ret_b),
                "ciclo_acoplado_vacia": iu._r2(acc_b + ida_b + vac_b + acc_b),
            },
        }
    return out


def _medir_pasos_familia(layout: dict, dist_fn, geom_local: dict) -> dict[str, list[float]]:
    """Mide cada transición productiva de TRAMOS integrando el traspaso interno de CUL-01."""
    res_loc = geom_local["resumen_distancias_locales_m"]
    trasp = geom_local["distancias_traspaso"]
    medidas = {
        familia: [iu._r2(sum(dist_fn(o, d) for o, d in pairwise(tramo))) for tramo in tramos]
        for familia, tramos in TRAMOS.items()
    }
    medidas["CUL"][1] = iu._r2(
        res_loc["CUL-BRUTO_a_ESP-CUL-B-OUT"]["borde_media_m"]
        + trasp["L1_BRUTO_A"]["borde_a_borde_m"]["ida"]
        + res_loc["ESP-CUL-A-IN_a_CUL-A"]["borde_media_m"]
    )
    medidas["CUL"][2] = iu._r2(
        res_loc["CUL-A_a_ESP-CUL-A-OUT"]["borde_media_m"]
        + trasp["L2_A_CIERRES"]["borde_a_borde_m"]["ida"]
        + res_loc["ESP-CUL-C-IN_a_CUL-CIERRES"]["borde_media_m"]
    )
    return medidas


def evaluar_contraste_parcela(layout: dict, techos: list[dict] | None = None) -> dict:
    """Evalúa rectángulos exteriores de cribado, ocupación PB y contraste con techos disponibles."""
    largo = layout["largo_m"]
    ancho = layout["ancho_m"]
    pb = layout["superficie_bruta_m2"]
    constr = layout["superficie_construida_total_m2"]

    finalistas = {}
    suma_usos_parcial = round(pb + APARCAMIENTO_BASE_M2 + ESPERA_CAMIONES_BASE_M2, 2)
    for item in techos or []:
        eid = item["espacio_id"]
        techo_pb = item["techo_ocupacion_pb_m2"]
        techo_edif = item["techo_edificabilidad_m2"]
        parcela = item["parcela_m2"]
        finalistas[eid] = {
            "nombre": item["nombre"],
            "parcela_m2": parcela,
            "techo_ocupacion_pb_m2": techo_pb,
            "margen_ocupacion_pb_m2": round(techo_pb - pb, 2),
            "cumple_techo_ocupacion_pb": pb <= techo_pb + 1e-6,
            "techo_edificabilidad_m2": techo_edif,
            "margen_edificabilidad_m2": round(techo_edif - constr, 2),
            "cumple_techo_edificabilidad": constr <= techo_edif + 1e-6,
            "suma_parcial_pb_aparc_espera_m2": suma_usos_parcial,
            "suelo_restante_para_patios_viales_retranqueos_m2": round(parcela - suma_usos_parcial, 2),
            "cabe_programa_exterior_completo": False,
        }

    def _rectangulo(
        aparc_m2: float,
        patios_este_y_oeste: bool,
        fondo_override_m: int | None = None,
    ) -> dict:
        lado_patio = FONDO_PATIO_BASE_M + BANDA_ESPERA_EXT_M + VIAL_PCI_M
        ext_e = lado_patio if patios_este_y_oeste else VIAL_PCI_M
        ext_o = lado_patio
        fondo_park = ceil(aparc_m2 / largo) if fondo_override_m is None else fondo_override_m
        rect_l = round(largo + ext_o + ext_e, 2)
        rect_w = round(ancho + VIAL_PCI_M + (VIAL_PCI_M + PASO_PEATONAL_SUR_M + fondo_park), 2)
        rect_a = round(rect_l * rect_w, 2)
        return {
            "largo_m": rect_l,
            "ancho_m": rect_w,
            "superficie_m2": rect_a,
            "banda_oeste_m": ext_o,
            "banda_este_m": ext_e,
            "banda_norte_m": VIAL_PCI_M,
            "banda_sur_m": VIAL_PCI_M + PASO_PEATONAL_SUR_M + fondo_park,
            "fondo_aparcamiento_sur_m": fondo_park,
            "superficie_banda_aparcamiento_m2": round(largo * fondo_park, 2),
            "ocupacion_minima_pct": round(100.0 * pb / rect_a, 2),
            "edificabilidad_minima_m2_m2": round(constr / rect_a, 4),
        }

    es_doble_patio = layout["id"].startswith("I-")
    rect_base = _rectangulo(APARCAMIENTO_BASE_M2, es_doble_patio)
    rect_sens = _rectangulo(APARCAMIENTO_SENS_M2, es_doble_patio)
    rect_43 = _rectangulo(APARCAMIENTO_BASE_M2, es_doble_patio, fondo_override_m=43)
    perimetro = round(2.0 * (largo + ancho), 2)
    return {
        "finalistas": finalistas,
        "regla_fondo_aparcamiento_sur": "ceil(A_aparcamiento_m2 / largo_nave_m)",
        "rectangulo_cribado_base": rect_base,
        "rectangulo_cribado_334pl": rect_sens,
        "comparacion_banda_43m_fijos_base_m2": rect_43["superficie_m2"],
        "perimetro_nave_m": perimetro,
        "fachada_accesible_15pct_rd164_m": round(0.15 * perimetro, 2),
    }


def _auditar_hojas_perimetrales(layout: dict, hojas: list[dict]) -> dict:
    """Distingue cero fondos de saco en ramales BR-* de los extremos troncales perimetrales."""
    hojas_ramal = [h for h in hojas if any(aid.startswith("BR-") for aid in h["aisles"])]
    if layout["id"].startswith("I-"):
        tramos = [
            {
                "troncal": "TRUNK-E-INT",
                "longitud_fondo_saco_m": 37.5,
                "destino_unico": "Frente Oeste de picking en ALM-PT (cero puestos productivos); heredado de I-50 previo.",
                "holgura_maniobra": "Pasillo de 5,0 m >= Ast y bolsa libre contigua de 19,5 x 16,0 m (x=120,7..140,2; y=0,0..16,0) al Sur de SUP-08-PB para giro o escape.",
            },
            {
                "troncal": "TRUNK-W-REC",
                "longitud_fondo_saco_m": 2.5,
                "destino_unico": "Esquina de arranque en fachada Suroeste de TRUNK-W-REC.",
                "holgura_maniobra": "Cabecera de 5,0 m junto al acceso directo a OP-IN.",
            },
            {
                "troncal": "TRUNK-S-AL",
                "longitud_fondo_saco_m": 2.1,
                "destino_unico": "Enrase de la esquina Sureste de TRUNK-S-AL junto a BR-AL3S.",
                "holgura_maniobra": "Tramo terminal de 5,0 m en encuentro en T con BR-AL3S.",
            },
        ]
    else:
        tramos = [
            {
                "troncal": "TRUNK-DIV-W",
                "longitud_fondo_saco_m": 42.4,
                "destino_unico": "Franja divisoria interior entre OP-OUT (Sur) y OP-IN (Norte) hasta fachada Oeste x=0,0; heredado de U-50 previo.",
                "holgura_maniobra": "Sin bucle ni ensanche terminal interior al quedar confinada entre ambos bloques de muelle; requiere gálibo de 5,0 m, portón de servicio o regla de no retorno.",
            },
            {
                "troncal": "TRUNK-MID1",
                "longitud_fondo_saco_m": 3.3,
                "destino_unico": "Extremo Norte de TRUNK-MID1 sobre la unión en T con TRUNK-N.",
                "holgura_maniobra": "Recorrido terminal de 3,3 m en ancho de 5,0 m para servicio de borde Norte de ALM-ENT.",
            },
            {
                "troncal": "TRUNK-S-AL",
                "longitud_fondo_saco_m": 2.1,
                "destino_unico": "Enrase de la esquina Sureste de TRUNK-S-AL junto a BR-AL4S.",
                "holgura_maniobra": "Tramo terminal de 5,0 m en encuentro en T con BR-AL4S.",
            },
        ]
    return {
        "hojas_en_ramales_maquina_br": hojas_ramal,
        "total_hojas_grafo_ejes": len(hojas),
        "tramos_troncales_perimetrales": tramos,
    }


def _resumir_revalidacion_local(layout_id: str, geom: dict, sim_res: dict | None, ref_loc_i: dict) -> dict:
    """Resume invariancia en I-45 comercial o resultados DES cerrados en U-45 comercial."""
    if sim_res is None:
        ref_dist = ref_loc_i["resumen_distancias_locales_m"]
        cur_dist = geom["resumen_distancias_locales_m"]
        max_diff_local = max(
            abs(cur_dist[k]["borde_media_m"] - ref_dist[k]["borde_media_m"])
            for k in ref_dist
        )
        return {
            "revalidacion_requerida": False,
            "invariancia_local_cul01_m": round(max_diff_local, 6),
            "pares_locales_referencia": 4,
            "pares_inter_esperas_referencia": 2,
            "total_pares_cul01": 6,
            "distancias_traspaso_borde_m": {
                k: v["borde_a_borde_m"] for k, v in geom["distancias_traspaso"].items()
            },
            "nota": "Traslación rígida dx=-23,4 m de las bahías CUL-01; conserva idénticos recorridos locales e inter-esperas de I-45.",
        }

    medios = sim_res["medios_manutencion"]
    return {
        "revalidacion_requerida": True,
        "ejecutado_con_comprobar": True,
        "n_medios_local": [1, 1, 1, 1],
        "pares_locales": 4,
        "pares_inter_esperas": 2,
        "total_pares_cul01": 6,
        "distancias_traspaso_borde_m": {
            k: v["borde_a_borde_m"] for k, v in geom["distancias_traspaso"].items()
        },
        "distancias_locales_borde_media_m": {
            k: v["borde_media_m"] for k, v in geom["resumen_distancias_locales_m"].items()
        },
        "caudal_y_wip": sim_res["caudal_y_wip"],
        "utilizacion_inter_esperas_pct": {
            k: v["utilizacion_ventana_pct"] for k, v in medios["inter_esperas"].items()
        },
        "utilizacion_reparto_local_pct": {
            k: v["utilizacion_ventana_pct"] for k, v in medios["reparto_local"].items()
        },
        "retornos_vacias_ventana": {
            k: {
                "acoplados": v["acoplados_ventana"],
                "independientes": v["independientes_ventana"],
                "retenciones_0_piezas_efectivas": v["retenciones_0_piezas_dest_efectivas_ventana"],
            }
            for k, v in sim_res["retornos_vacias"].items()
        },
        "balance_vaciado": sim_res["balance_vaciado"],
    }


def _medir_fachadas_muelles(layout: dict, contactos_muelles: dict) -> dict:
    """Devuelve longitudes exteriores e interiores de ambos bloques de muelle."""
    largo, ancho = layout["largo_m"], layout["ancho_m"]
    by_id = {b["id"]: b for b in layout["elementos"]}
    op_in = by_id["SUP-01-07-OP-IN"]
    op_out = by_id["SUP-01-07-OP-OUT"]

    def _frente_exterior(b: dict) -> dict:
        lados = {}
        if abs(b["x_m"]) < 1e-6:
            lados["Oeste"] = b["alto_m"]
        if abs(b["x_m"] + b["ancho_m"] - largo) < 1e-6:
            lados["Este"] = b["alto_m"]
        if abs(b["y_m"]) < 1e-6:
            lados["Sur"] = b["ancho_m"]
        if abs(b["y_m"] + b["alto_m"] - ancho) < 1e-6:
            lados["Norte"] = b["ancho_m"]
        return lados

    return {
        "OP_IN_fachada_m": _frente_exterior(op_in),
        "OP_OUT_fachada_m": _frente_exterior(op_out),
        "contacto_interno_ENT_IN_m": contactos_muelles["contacto_ent_in_m"],
        "contacto_interno_PT_OUT_m": contactos_muelles["contacto_pt_out_m"],
        "frentes_desacoplados": layout["id"].startswith("I-"),
        "nota_sensibilidad_3_puertas_16m": "La sensibilidad de 3 puertas a 4 m + 2 m de margen requiere 16 m de fachada; los frentes de 12 m obligarían a girar o alargar.",
    }


def calcular() -> dict:
    """Ejecuta el redibujo comercial compactado en paridad de I-45 y U-45 y valida geometría y parcelas."""
    canonical = iu.load_canonical_inputs()
    programa = construir_programa_comercial(canonical)
    referencia = datos.load(ROOT / ENCAJE, pointer="/solucion_cul01_dedicado_45")
    matriz_base = datos.load(
        ROOT / ENCAJE, pointer="/intralogistica_y_distancias/matriz_origen_destino"
    )
    ref_local_i45 = datos.load(
        ROOT / REPARTO_CULATA, pointer="/geometria_modulos_y_distancias/I-45_45"
    )
    techos = iu.analyze_siting_and_height(canonical)["contraste_parcelas_finalistas"]

    base_i45 = referencia["layouts"]["I-45"]
    layouts_raw = {
        "I-45": build_layout_I45_com(base_i45),
        "U-45": build_layout_U45_com(base_i45),
    }

    # Los núcleos de aseos de taller solo se implantan en la distribución elegida
    aseos = evaluar_aseos_taller(layouts_raw[ELEGIDA])
    layouts_raw[ELEGIDA]["elementos"] += [
        bloque_aseo_taller(n["id"], dict(n, lados_m=(n["ancho_m"], n["alto_m"])))
        for n in aseos["nucleos"]
    ]
    programas = {
        "I-45": programa,
        "U-45": dict(
            programa,
            apoyos=[
                *programa["apoyos"],
                *({"id": n["id"], "superficie_m2": n["superficie_m2"]} for n in aseos["nucleos"]),
            ],
        ),
    }

    nets = {}
    geoms = {}
    validaciones = {}
    separaciones = {}
    traspasos = {}
    cruces = _catalogar_cruces_comerciales()

    for key, layout in layouts_raw.items():
        validaciones[key] = iu.validate_layout(layout, programas[key])
        separaciones[key] = _verificar_segregacion_y_cul01(layout)
        nets[key] = iu.build_aisle_graph_and_distances(layout)
        traspasos[key] = _recalcular_traspasos_cul01(layout, nets[key]["distancia_fn"])
        geoms[key] = extraer_geometria_local(
            "I-45",
            encaje={
                "solucion_cul01_dedicado_45": {
                    "layouts": {"I-45": layout},
                    "analisis": {"I-45": {"distancias_traspaso": traspasos[key]}},
                }
            },
        )

    # Verifica invariancia exacta de I-45-COM respecto a I-45 canónico en distancias de CUL-01
    for enlace in ("L1_BRUTO_A", "L2_A_CIERRES"):
        for tramo, valor in traspasos["I-45"][enlace]["borde_a_borde_m"].items():
            ref_val = referencia["analisis"]["I-45"]["distancias_traspaso"][enlace][
                "borde_a_borde_m"
            ][tramo]
            if not isclose(valor, ref_val, abs_tol=1e-9):
                raise ValueError(f"I-45-COM alteró {enlace}.{tramo}: {valor} != {ref_val}")
    for clave_loc, info_loc in geoms["I-45"]["resumen_distancias_locales_m"].items():
        ref_val = ref_local_i45["resumen_distancias_locales_m"][clave_loc]["borde_media_m"]
        if not isclose(info_loc["borde_media_m"], ref_val, abs_tol=1e-9):
            raise ValueError(f"I-45-COM alteró {clave_loc}: {info_loc['borde_media_m']} != {ref_val}")

    # Revalidación DES de CUL-01 local para U-45-COM
    ref_det = det.construir_referencia()
    fases_cul = _cargar_fases_cul01(ref_det)
    sim_u_local = simular_reparto_local(
        geoms["U-45"], ref_det, fases_cul, n_medios_local=(1, 1, 1, 1), comprobar=True
    )

    pares_od, resumen_od = _medir_matriz_od_comercial(
        matriz_base, nets["I-45"]["distancia_fn"], nets["U-45"]["distancia_fn"]
    )

    layouts_salida = {}
    for key, layout in layouts_raw.items():
        sim_local = None if key == "I-45" else sim_u_local
        layouts_salida[key] = {
            "layout": layout,
            "validacion_geometrica": {
                **validaciones[key],
                "separacion_minima_bloques_al_fe_m": separaciones[key],
                "puertas_transferencia_directa_almacen_playa": nets[key][
                    "puertas_transferencia_directa_almacen_playa"
                ],
                "ramales_maquina_sin_hojas_en_grafo_ejes": nets[key][
                    "ramales_maquina_sin_hojas_en_grafo_ejes"
                ],
                "nodos_hoja_grafo_ejes": nets[key]["nodos_hoja_grafo_ejes"],
                "extremos_troncales_perimetrales_en_fondo_saco": _auditar_hojas_perimetrales(
                    layout, nets[key]["nodos_hoja_grafo_ejes"]
                ),
                "fachada_muelles": _medir_fachadas_muelles(
                    layout, validaciones[key]["almacenes_en_fachada_muelles"]
                ),
            },
            "cruces_catalogados": cruces[key],
            "distancias_por_paso_m": _medir_pasos_familia(
                layout, nets[key]["distancia_fn"], geoms[key]
            ),
            "geometria_local_cul01": {
                k_g: (layout["id"] if k_g == "layout_id" else v_g)
                for k_g, v_g in geoms[key].items()
                if k_g not in {"dist_borde", "dist_eje"}
            },
            "revalidacion_local_cul01": _resumir_revalidacion_local(
                key, geoms[key], sim_local, ref_local_i45
            ),
            "contraste_parcela": evaluar_contraste_parcela(layout, techos),
        }


    return {
        "estado": "encaje_comercial_compactado_iu_5n_5n",
        "configuracion_elegida": ELEGIDA,
        "alcance": (
            "Redibujo comercial compactado en paridad de I-45-COM y U-45-COM bajo VDI 3423 y DES (reloj nominal 66,9081 s/entrada): "
            "116 puestos base (87 aluminio + 29 cigüeñal) + OP-95 condicional + reservas interiores planificadas de flexibilidad "
            "(422,53 m² netos, incluyendo plaza contigua OP-20-RES, RES-TAP-01, RES-CUL-BRUTO/A/CIERRES y RES-OP-60), "
            "TAP-01 E1 (5 uds), 1 torno OP-20 (+ OP-20-RES), 4 lavadoras CUL-03 MWX600, 4 Komatsu GPM320 OP-30-50, 3 OP-60/110, "
            "almacenes 5N/5N con pasillo de 3,60 m, WIP-CIG-1 ampliado a 48 piezas (4 bastidores) y WIP-CIG-2B de 108 piezas. "
            "La diferencia neta de planta baja frente al programa U-50 de 125 puestos (14.845,43 m²) es 521,71 m². "
            "Los 535,71 m² medían esa diferencia cuando el redibujo estaba en 14.309,72 m², antes de ampliar Q-CIG-FIN. "
            "Conserva las cajas exteriores U (193,0×125,2 m) e I (204,6×116,2 m). La referencia vigente es U-45-COM; I-45-COM queda como antecedente comparado."
        ),
        "programa_comercial": {
            "puestos_base_totales": programa["total_unidades_base"],
            "puestos_aluminio_comun": programa["recuento_aluminio_common"],
            "puestos_acero": programa["recuento_acero"],
            "reserva_condicional_op95": 1,
            "plaza_reserva_op20_res": 1,
            "reservas_flexibilidad_interior_m2": validaciones[ELEGIDA]["reservas_flexibilidad_interior_m2"],
            "niveles_almacen": NIVELES_ALMACEN,
            "pasillo_interno_almacen_m": PASILLO_ALMACEN_M,
            "altura_libre_cercha_m": ALTURA_CERCHA_M,
            "alm_ent": programa["almacenes_disposicion"]["ALM-ENT"],
            "alm_pt": programa["almacenes_disposicion"]["ALM-PT"],
            "ahorro_almacenes_vs_3n_2n_4_2m_m2": programa["ahorro_almacenes_vs_base_3n_2n_m2"],
            "wip_cig_1_piezas": 48,
            "wip_cig_2b_plazas_cesta": 3,
            "wip_cig_2b_piezas": 108,
            "sup08_construidos_m2": 2400.0,
            "superficie_neta_pb_m2": programa["superficie_funcional_neta_total_m2"],
            "superficie_neta_construida_m2": programa["superficie_funcional_construida_total_m2"],
        },
        "layouts": layouts_salida,
        "aseos_taller": aseos,
        "retencion_q_tap": ubicar_bastidores_q_tap(layouts_raw[ELEGIDA]),
        "intralogistica_y_distancias": {
            "resumen_recorridos_totales_cuantificados": resumen_od,
            "matriz_origen_destino": pares_od,
        },
    }


def _svg_con_cruces_exactos(
    layout: dict, crossings_list: list[dict], scale: float = 4.0
) -> str:
    """Renderiza el plano SVG ampliando el viewBox y situando los cruces en su coordenada exacta."""
    vw, vh = round(layout["largo_m"] * scale), round(layout["ancho_m"] * scale)
    pad = 36
    base_svg = iu._svg_for_layout(layout, crossings_list=[], scale=scale)
    target_vb = f'viewBox="0 0 {vw} {vh}"'
    if target_vb not in base_svg:
        raise ValueError(f"viewBox inesperado al ajustar SVG de {layout['id']}")
    base_svg = base_svg.replace(
        target_vb,
        f'viewBox="{-pad} {-pad} {vw + 2 * pad} {vh + 2 * pad}"',
        1,
    )
    marcadores = []
    for cr in crossings_list:
        cx = round(cr["ubicacion_m"][0] * scale, 1)
        cy = round((layout["ancho_m"] - cr["ubicacion_m"][1]) * scale, 1)
        marcadores.append(iu._marcador_cruce(cr, cx, cy, 6.5))
    return base_svg.replace("</svg>", f"{''.join(marcadores)}</svg>", 1)


def _render_aparcamiento() -> str:
    """Renderiza el resumen HTML del aparcamiento operativo de la banda sur."""
    aparcamiento = datos.load(APARCAMIENTO_OPERATIVO)
    escenarios = aparcamiento["escenarios_demanda"]
    base = escenarios["operativo_base"]
    conservador = escenarios["operativo_conservador_alpha_100"]
    alpha_base = f'{base["reparto_modal_alpha"]:.2f}'.replace(".", ",")
    alpha_conservador = f'{conservador["reparto_modal_alpha"]:.2f}'.replace(".", ",")
    banda = aparcamiento["geometria_en_plano_banda_sur"]
    return (
        '<p><strong>Aparcamiento operativo · banda sur de '
        f'{banda["frente_disponible_m"]:g} × {banda["fondo_disponible_m"]:g} m.</strong> '
        f'Demanda de <b>{base["plazas_totales_requeridas"]} plazas</b> (α = {alpha_base}) y '
        f'<b>{conservador["plazas_totales_requeridas"]} plazas</b> (α = {alpha_conservador}). '
        f'Capacidad calculada de <b>{banda["plazas_totales_trazadas"]} plazas, '
        f'incluidas {banda["plazas_pmr_trazadas"]} accesibles</b> según el criterio de proyecto. '
        'Se prevé un itinerario peatonal protegido hasta SUP-08, separado del tráfico pesado '
        'y del acceso de catering. '
        '<a href="../../../specs/especificacion-parcela.md#implantación-exterior">'
        'Ver condiciones del encaje exterior</a>.</p>'
    )


def _nota_aseos_y_q_tap(resultado: dict) -> str:
    """Resume en el plano los núcleos de taller y la retención de tapas."""
    aseos = resultado["aseos_taller"]
    q_tap = resultado["retencion_q_tap"]
    antes = max(r["antes"]["ida_s"] for r in aseos["rutas"])
    despues = max(r["despues"]["ida_s"] for r in aseos["rutas"])
    nucleos = " y ".join(
        f'{n["id"]} ({n["ancho_m"]:g} × {n["alto_m"]:g} m)' for n in aseos["nucleos"]
    )
    return (
        f'<p><strong>Aseos de taller.</strong> Núcleos {nucleos}, junto a expedición y en el '
        f"extremo noreste. La ida máxima desde los puestos pasa de {antes:.0f} s solo con "
        f"SUP-08 a {despues:.0f} s.</p>"
        f'<p><strong>Q-TAP.</strong> {q_tap["capacidad_bastidores"]} bastidores '
        f'({q_tap["capacidad_piezas"]} piezas) con retirada frontal desde BR-AL2S y '
        "TRUNK-S-AL; falta verificar la maniobra del equipo.</p>"
    )


def render(resultado: dict) -> str:
    """Genera el plano comparativo HTML/SVG a escala para I-45-COM y U-45-COM."""
    apoyos = datos.load(ENCAJE, pointer="/programa_espacial/apoyos")
    bloque_social = next(apoyo for apoyo in apoyos if apoyo["id"] == "SUP-08")
    sup08 = datos.load(VALIDACION_SUP08, pointer="/contraste_plantilla_turno")
    nota_social = (
        f'{ELEGIDA} · {sup08["operativo_por_turno"]} operarios por turno, '
        f'frente a {sup08["envolvente_sup08_por_turno"]} de diseño.'
    )
    secciones = []
    od_res = resultado["intralogistica_y_distancias"]["resumen_recorridos_totales_cuantificados"]
    roles = {"U-45": "referencia vigente", "I-45": "antecedente comparado"}
    for key in ("U-45", "I-45"):
        info = resultado["layouts"][key]
        plano = info["layout"]
        val = info["validacion_geometrica"]
        parc = info["contraste_parcela"]
        cruces = info["cruces_catalogados"]["cruces"]
        rect_b = parc["rectangulo_cribado_base"]
        rect_s = parc["rectangulo_cribado_334pl"]
        svg = _svg_con_cruces_exactos(plano, cruces)
        tag = "I" if key == "I-45" else "U"
        km_ida = od_res[f"{tag}_km_anuales_ida"]
        reval = info["revalidacion_local_cul01"]
        reval_txt = (
            f"Invariante (diff ≤ {reval['invariancia_local_cul01_m']} m · 6 pares)"
            if not reval["revalidacion_requerida"]
            else f"DES (1,1,1,1): salidas={reval['caudal_y_wip']['salidas']}, util. máx.="
            f"{max(reval['utilizacion_reparto_local_pct'].values()):.2f} %"
        )
        aparcamiento_operativo = ""
        notas_equipos = ""
        if key == ELEGIDA:
            aparcamiento_operativo = _render_aparcamiento()
            notas_equipos = (
                '<p><strong>SUP-03.</strong> Cabinas de extracción segregadas EXT-AL (aluminio) '
                'y EXT-FE (acero). <strong>OP-20.</strong> Torno con cargador pórtico integrado '
                'de doble pinza.</p>'
                + _nota_aseos_y_q_tap(resultado)
            )
        secciones.append(
            f"<section><h2>{escape(key)} comercial ({escape(roles[key])}) · {plano['largo_m']:g} × {plano['ancho_m']:g} m "
            f"({plano['superficie_bruta_m2']:,.2f} m² PB / {plano['superficie_construida_total_m2']:,.2f} m² constr.)</h2>"
            f"<p>Separación OP-70↔OP-90: <b>{val['separacion_op70_op90_m']:.2f} m</b> · "
            f"Segregación Al/Fe: <b>{val['separacion_minima_bloques_al_fe_m']:.2f} m</b> · "
            f"Recorrido O–D cuantificado: <b>{km_ida:,.2f} km/año ida</b> · "
            f"CUL-01 local: {escape(reval_txt)}</p>"
            f"<p>Cribado exterior base (32 m de patio / {APARCAMIENTO_BASE_PLAZAS} plazas): "
            f"<b>{rect_b['largo_m']:g} × {rect_b['ancho_m']:g} m ({rect_b['superficie_m2']:,.2f} m²)</b> · "
            f"Sensibilidad de aparcamiento ({APARCAMIENTO_SENS_PLAZAS} plazas): "
            f"<b>{rect_s['largo_m']:g} × {rect_s['ancho_m']:g} m ({rect_s['superficie_m2']:,.2f} m²)</b>.</p>"
            f"{aparcamiento_operativo}{svg}{notas_equipos}</section>"
        )

    return (
        '<!doctype html><html lang="es"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>Encaje comercial compactado · U-45-COM vs I-45-COM</title><style>"
        "body{font:16px/1.45 system-ui,sans-serif;margin:24px auto;padding:0 16px;max-width:1180px;color:#18252c}"
        "svg{width:100%;height:auto;border:1px solid #d5dee3;background:#fff}"
        "section{margin:2rem 0}"
        f"{ESTILOS_PLANOS_SOCIALES}</style>"
        "<main><h1>Encaje comercial compactado · U-45-COM vs I-45-COM (5N/5N · 3,60 m)</h1>"
        f"<p>{escape(resultado['alcance'])}</p>"
        "<p>Los puntos rojos señalan cruces; los rectángulos discontinuos amarillos señalan reservas interiores planificadas (OP-95, OP-20-RES, RES-*). Pasa el cursor sobre una zona o un cruce para ver su nombre.</p>"
        '<p><a href="#oficinas-y-servicios">Ver las plantas de oficinas y servicios</a>.</p>'
        f"{''.join(secciones)}{render_planos_sociales(bloque_social, nota_pb=nota_social)}</main></html>\n"
    )


def main() -> None:
    """Calcula, guarda en SQLite y renderiza el encaje comercial en paridad de I-45 y U-45."""
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    HTML.write_text(render(resultado), encoding="utf-8")
    od = resultado["intralogistica_y_distancias"]["resumen_recorridos_totales_cuantificados"]
    print(
        f"I-45-COM: {resultado['layouts']['I-45']['layout']['superficie_bruta_m2']:.2f} m2 PB, "
        f"OD={od['I_km_anuales_ida']:.2f} km/a | "
        f"U-45-COM: {resultado['layouts']['U-45']['layout']['superficie_bruta_m2']:.2f} m2 PB, "
        f"OD={od['U_km_anuales_ida']:.2f} km/a"
    )


if __name__ == "__main__":
    main()
