"""Programa espacial de tres familias, contraste geométrico I/U y distancias O-D."""

from __future__ import annotations

import argparse
import hashlib
import heapq
from copy import deepcopy
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from html import escape
from itertools import pairwise
from math import ceil, hypot
from pathlib import Path

import almacen_datos as ad
import contrastar_flujo_culata as cfc
from calcular_almacenamiento_preliminar import disponer
from simulacion_determinista import simulacion_determinista as det


def _r2(val: float | Decimal) -> float:
    """Redondea a 2 decimales con criterio aritmético estándar (ROUND_HALF_UP)."""
    d = val if isinstance(val, Decimal) else Decimal(f"{val:.9f}")
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _r2_ceil(val: float | Decimal) -> float:
    """Redondea al alza a 2 decimales (ROUND_CEILING) para cotas mínimas seguras."""
    d = val if isinstance(val, Decimal) else Decimal(f"{val:.9f}")
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_CEILING))

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT_JSON = ROOT / "data/distribucion-planta/resultados/encaje-espacial-iu.json"
DEFAULT_OUT_HTML = ROOT / "data/distribucion-planta/resultados/esquema-general.html"

INPUT_PATHS = (
    "data/fabricacion/resultados/recuento-puestos.json",
    "data/fabricacion/resultados/ruta-tiempos-ciguenal.json",
    "data/fabricacion/resultados/balance-tapa.json",
    "data/fabricacion/resultados/validacion-tapa.json",
    "data/emplazamiento/almacenamiento-preliminar.json",
    "data/emplazamiento/resultados/envolvente-planta-preliminar.json",
    "data/emplazamiento/resultados/produccion-preliminar.json",
    "data/emplazamiento/resultados/reserva-cierre.json",
    "data/emplazamiento/encajes-finalistas.json",
    "data/emplazamiento/identificacion-inmuebles.json",
    "data/emplazamiento/fuentes/maquinas-candidatas-mecanizado.json",
    "data/fabricacion/soluciones-procesos-posteriores.json",
    "data/fabricacion/cierre-geometria-proceso.json",
    "data/fabricacion/resultados/presupuesto-reservas-tapa.json",
    "data/fabricacion/resultados/presupuesto-reservas-ciguenal.json",
    "results/emplazamiento/componentes/masa-ciguenal-nominal-revisada.json",
    "results/emplazamiento/componentes/propuesta-embalaje-ciguenal.json",
    "data/emplazamiento/residuos-seguridad.json",
    "data/distribucion-planta/fuentes/normativa-implantacion-iu.json",
)

DENSIDAD_CULATA_KG_M3 = 2660.0
CAPACIDAD_CONTENEDOR_VIRUTA_KG = 500.0
CARGAS_BASTIDOR_ALMACEN = 12
CARGAS_BANDEJA_INTEROPERACION = 4
CARGAS_CESTA_CIG_TERMICO = 36

# Definición unitaria homogénea por bloque funcional:
# - A_celula_proceso: cuerpo + 1,5 m lat + 2,0 m frente/fondo + periféricos locales
# - B_banco_ergonomico_asistido: banco ergonómico, utillaje y ayuda mecánica RD 487/1997 / INSST 2024
STATION_SPECS = {
    "REC-AL": {
        "familia": "comun_aluminio",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Recepción común culata y tapa (CUL-R + TAP-R)",
        "modulo_m": [3.5, 3.0],
        "estado_evidencia": "dato_registrado",
        "origen": "balance-tapa.json / recuento-puestos.json (7 uds)",
        "nota_perifericos": "Recepción contada una sola vez para culata y tapa, con ayuda mecánica RD 487/1997 para bastidores de 12 piezas.",
    },
    "CUL-01": {
        "familia": "culata",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Centro de mecanizado vertical culata (CUL-01.1..5C)",
        "modulo_m": [8.0, 8.0],
        "estado_evidencia": "dato_registrado",
        "origen": "distribucion-planta.md / recuento-puestos.json (48 uds)",
        "nota_perifericos": "Cuerpo 5,0×4,0 m + bandas 1,5/2,0 m (comparador MAG-SPECHT450DUO/VF-4SS) y extracción localizada en origen.",
    },
    "CUL-02": {
        "familia": "culata",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Banco de desbarbado de culata",
        "modulo_m": [4.0, 3.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Criterio homogéneo estudio sobre recuento-puestos.json (6 uds)",
        "nota_perifericos": "Banco ergonómico con extracción de polvo de aluminio y ayuda mecánica/polipasto prevista como hipótesis preventiva de diseño para culatas de 14,2–15,6 kg (RD 487/1997; Guía INSST 2024 Tabla 2: ref. orientativa 15/20/25 kg según sexo y edad).",
    },
    "CUL-03": {
        "familia": "culata",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Lavado individual de culata, aclarado y secado",
        "modulo_m": [7.0, 7.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Hipótesis preliminar 7,0×7,0 m (cuerpo 4,0×3,0 m + bandas 1,5/2,0 m simétricas a TAP-03, 5 uds)",
        "nota_perifericos": "Hipótesis preliminar 7,0×7,0 m (cuerpo 4,0×3,0 m + bandas 1,5/2,0 m), menor que la EcoCflex 3L descartada (cuerpo 7,9×3,6 m, 500 mm < 566,9 mm); pendiente de oferta OEM para culata de 566,9 mm.",
    },
    "CUL-04": {
        "familia": "culata",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Control final, fugas e identificación de culata",
        "modulo_m": [4.0, 3.5],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Criterio homogéneo estudio sobre recuento-puestos.json (12 uds)",
        "nota_perifericos": "Puesto ergonómico asistido con calibres, banco de fugas y descarga sin duplicar SUP-03.",
    },
    "TAP-01": {
        "familia": "tapa",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Centro de mecanizado de tapa (Escenario E0)",
        "modulo_m": [8.0, 8.0],
        "estado_evidencia": "dato_registrado",
        "origen": "balance-tapa.json / distribucion-planta.md (8 uds)",
        "nota_perifericos": "Cuerpo 5,0×4,0 m con cuna a 8° + bandas 1,5/2,0 m.",
    },
    "TAP-02": {
        "familia": "tapa",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Banco de desbarbado de tapa",
        "modulo_m": [3.0, 3.0],
        "estado_evidencia": "dato_registrado",
        "origen": "balance-tapa.json / distribucion-planta.md (4 uds)",
        "nota_perifericos": "Mesa ergonómica de desbarbado ISO 13715 con extracción localizada de finos de aluminio.",
    },
    "TAP-03": {
        "familia": "tapa",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Lavadora acuosa de tapa por cestas de cuatro",
        "modulo_m": [7.0, 7.0],
        "estado_evidencia": "dato_registrado",
        "origen": "balance-tapa.json / distribucion-planta.md (1 ud)",
        "nota_perifericos": "Cuerpo 4,0×3,0 m + bandas 1,5/2,0 m + zona de cesta de 4 piezas.",
    },
    "TAP-04": {
        "familia": "tapa",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Control, protección y salida de tapa",
        "modulo_m": [3.5, 3.0],
        "estado_evidencia": "dato_registrado",
        "origen": "balance-tapa.json / distribucion-planta.md (3 uds)",
        "nota_perifericos": "Planitud, Ra, calibres Ø10 y embalaje protector asistido en bastidor de 12 tapas.",
    },
    "OP-10": {
        "familia": "ciguenal",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Recepción técnica y END de forja cigüeñal",
        "modulo_m": [5.0, 4.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (3 uds)",
        "nota_perifericos": "Incluye brazo manipulador/ayuda de elevación mecánica para forja 727 mm y 30,413 kg (>25 kg, techo de la Tabla 2 de la Guía INSST 2024 / RD 487/1997).",
    },
    "OP-20": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Torno de preparación de pistas (OP-20)",
        "modulo_m": [8.0, 6.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Anclado en comparador HAAS-ST30L (4,75×1,78 -> 7,75×5,78) en produccion-preliminar.json (1 ud)",
        "nota_perifericos": "Redondeo modular 8,0×6,0 m con extractor de viruta férrea, manipulación mecánica y acceso luneta/contrapunto.",
    },
    "OP-30-50": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Células multi-eje / turn-mill cigüeñal (OP-30/40/50)",
        "modulo_m": [9.5, 8.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Anclado en comparador KOMATSU-GPM240 (6,40×4,00 -> 9,40×8,00) en produccion-preliminar.json (4 uds)",
        "nota_perifericos": "Incluye transportador de viruta férrea, extracción de neblinas (BASEQUIM 031) y carga/descarga frontal.",
    },
    "OP-60-110": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Taladrado profundo de galerías y remate (OP-60/110)",
        "modulo_m": [8.0, 6.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Anclado en comparador MOLLART-DRILLSPRINT (3,0×1,5 -> 6,0×5,5) más grupo hidráulico (4 uds)",
        "nota_perifericos": "Reserva extra para filtrado de taladrina a alta presión y cuna larga.",
    },
    "OP-70": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Célula de temple por inducción y temple polimérico",
        "modulo_m": [7.5, 7.5],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (2 uds) con generador HF y extracción de vapores",
        "nota_perifericos": "Incluye armario generador HF, enfriador, tanque polímero y campana de extracción; desacoplada >= 5 m de OP-90.",
    },
    "OP-80": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Horno de revenido por cestas de 36 cigüeñales",
        "modulo_m": [8.0, 7.5],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (3 uds) con manipulación mecánica de cestas",
        "nota_perifericos": "Módulo ampliado para carga/descarga de cestas térmicas de 36 piezas (~1.095 kg netos).",
    },
    "OP-90": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Rectificado CNC CBN en aceite integral",
        "modulo_m": [9.5, 8.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Anclado en comparador JUNKER-JUCRANK6S (cuerpo 4,10×3,75 m -> 7,10×7,75 m con bandas) + ~21 m² de filtración dedicada de aceite/lodos CBN = 9,5×8,0 m (4 uds)",
        "nota_perifericos": "Incluye equipo dedicado de filtrado fino de aceite integral, decantación de lodos CBN y enfriador local; prevención ATEX de neblinas (RD 681/2003 / BASEQUIM 031).",
    },
    "OP-100": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Torno/acabado de extremos y chavetero sobre apoyos rectificados",
        "modulo_m": [8.0, 6.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (2 uds) sobre cunas no abrasivas",
        "nota_perifericos": "Ubicado estrictamente aguas abajo de OP-90 para no devolver apoyos rectificados a zona sucia de desbaste.",
    },
    "OP-120": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Desbarbado y lavado de alta presión galerías CIG-5",
        "modulo_m": [8.5, 7.5],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (3 uds) con colector dirigido y filtración fina",
        "nota_perifericos": "Módulo multietapa con secado por vacío/aire caliente para exigir <= 1,5 mg galerías.",
    },
    "OP-130": {
        "familia": "ciguenal",
        "categoria_huella": "A_celula_proceso",
        "bloque_nombre": "Equilibradora bifásica con taladrado radial",
        "modulo_m": [6.0, 6.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "Anclado en comparador CEMB-ZBK200-TA (2,9×1,8 -> 5,9×5,8) en produccion-preliminar.json (2 uds)",
        "nota_perifericos": "Incluye unidad de taladrado radial, manipulación asistida (>25 kg) y aspiración puntual de viruta seca.",
    },
    "OP-140": {
        "familia": "ciguenal",
        "categoria_huella": "B_banco_ergonomico_asistido",
        "bloque_nombre": "Control dimensional final, paso brida y protección",
        "modulo_m": [5.0, 4.0],
        "estado_evidencia": "hipotesis_de_diseno",
        "origen": "ruta-tiempos-ciguenal.json (2 uds)",
        "nota_perifericos": "Boroscopio, calibre de brida, aceitado protector anticorrosión y manipulación mecánica a cuna/bastidor de salida.",
    },
}

OP95_SPEC = {
    "id": "OP-95",
    "familia": "ciguenal",
    "categoria_huella": "A_celula_proceso",
    "bloque_nombre": "Superacabado condicional por piedra/cinta (reserva física fuera de las 30 uds)",
    "unidades": 1,
    "modulo_m": [6.5, 6.5],
    "superficie_m2": 42.25,
    "estado_evidencia": "reserva_condicionada",
    "origen": "ruta-tiempos-ciguenal.json#/nota_superacabado_condicional",
    "condicion_activacion": (
        "Solo entra si PC-CIG-6 detecta Ra > 0,25 um con diámetros en cota "
        "(fuera de línea al Norte de TRUNK-N-E en I; bahía física de reserva puenteada entre OP-90 y OP-100 en U; freq=0 en caso base)."
    ),
}


def _sha256_input(rel_path: str) -> str:
    """Calcula la huella SHA-256 física o reconstruida del documento SQLite."""
    p = ROOT / rel_path
    return hashlib.sha256(ad.read_bytes(p)).hexdigest()


def load_canonical_inputs() -> dict:
    """Carga desde SQLite todos los registros canónicos requeridos."""
    datos = {p: ad.load(p) for p in INPUT_PATHS}
    huellas = {p: _sha256_input(p) for p in INPUT_PATHS}
    huellas["scripts/calcular_encaje_espacial_iu.py"] = hashlib.sha256(
        Path(__file__).read_bytes()
    ).hexdigest()
    return {"datos": datos, "huellas": huellas}


def build_spatial_program(canonical: dict) -> dict:
    """Construye el programa espacial completo de tres familias sin duplicar áreas."""
    datos = canonical["datos"]
    recuento = {r["recurso"]: r for r in datos["data/fabricacion/resultados/recuento-puestos.json"]["puestos"]}
    ciguenal = {
        tuple(r["operaciones"]): r
        for r in datos["data/fabricacion/resultados/ruta-tiempos-ciguenal.json"]["puestos_funcionales"]
    }
    tapa = datos["data/fabricacion/resultados/balance-tapa.json"]
    val_tapa = datos["data/fabricacion/resultados/validacion-tapa.json"]

    unit_counts = {
        "REC-AL": recuento["recepcion"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "CUL-01": recuento["centro_culata"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "CUL-02": recuento["banco_culata"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "CUL-03": recuento["lavadora_culata"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "CUL-04": recuento["metrologia_culata"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "TAP-01": tapa["comparativa_escenarios_TAP_01"][0]["centros_condicionados"],
        "TAP-02": recuento["banco_tapa"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "TAP-03": recuento["lavadora_tapa"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "TAP-04": recuento["control_tapa"]["unidades_con_calidad_y_disponibilidad_hipotesis"],
        "OP-10": ciguenal[("OP-10",)]["unidades_condicionadas_eta_A"],
        "OP-20": ciguenal[("OP-20",)]["unidades_condicionadas_eta_A"],
        "OP-30-50": ciguenal[("OP-30", "OP-40", "OP-50")]["unidades_condicionadas_eta_A"],
        "OP-60-110": ciguenal[("OP-60", "OP-110")]["unidades_condicionadas_eta_A"],
        "OP-70": ciguenal[("OP-70",)]["unidades_condicionadas_eta_A"],
        "OP-80": ciguenal[("OP-80",)]["unidades_condicionadas_eta_A"],
        "OP-90": ciguenal[("OP-90",)]["unidades_condicionadas_eta_A"],
        "OP-100": ciguenal[("OP-100",)]["unidades_condicionadas_eta_A"],
        "OP-120": ciguenal[("OP-120",)]["unidades_condicionadas_eta_A"],
        "OP-130": ciguenal[("OP-130",)]["unidades_condicionadas_eta_A"],
        "OP-140": ciguenal[("OP-140",)]["unidades_condicionadas_eta_A"],
    }

    puestos_tabla = []
    for pid, spec in STATION_SPECS.items():
        n = unit_counts[pid]
        u_w, u_h = spec["modulo_m"]
        unit_area = round(u_w * u_h, 2)
        total_area = round(n * unit_area, 2)
        puestos_tabla.append(
            {
                "id": pid,
                "familia": spec["familia"],
                "categoria_huella": spec["categoria_huella"],
                "nombre": spec["bloque_nombre"],
                "unidades": n,
                "modulo_unitario_m": [u_w, u_h],
                "superficie_unitaria_m2": unit_area,
                "superficie_total_m2": total_area,
                "estado_evidencia": spec["estado_evidencia"],
                "origen": spec["origen"],
                "nota_perifericos": spec["nota_perifericos"],
            }
        )

    total_unidades_base = sum(p["unidades"] for p in puestos_tabla)
    total_prod_base_m2 = round(sum(p["superficie_total_m2"] for p in puestos_tabla), 2)
    total_prod_con_op95_m2 = round(total_prod_base_m2 + OP95_SPEC["superficie_m2"], 2)

    alm_pt_reg = tapa["ampliacion_almacenamiento_V300000"]["terminado_tres_familias"]
    alm_ent_reg = val_tapa["entrada_y_vacios_con_rechazo_hipotetico"]["escenarios"]["hipotesis_adoptada"]["por_posicion_exclusiva"]

    almacenes = [
        {
            "id": "ALM-PT",
            "nombre": "Almacén de producto terminado (3 familias, 3 niveles)",
            "lados_m": list(alm_pt_reg["lados_m"]),
            "superficie_m2": round(alm_pt_reg["superficie_m2"], 2),
            "capacidad_bastidores": alm_pt_reg["capacidad_bastidores"],
            "demanda_bastidores": 3 * tapa["ampliacion_almacenamiento_V300000"]["terminado_bastidores_tapa"],
            "pasillo_interno_incluido_m": 4.2,
            "estado_evidencia": "dato_registrado",
            "nota": "Incluye sus 10 pasillos selectivos internos de 4,2 m; no se duplican en circulación.",
        },
        {
            "id": "ALM-ENT",
            "nombre": "Almacén de preformas y retornables vacíos (3 familias, 2 niveles)",
            "lados_m": list(alm_ent_reg["lados_m"]),
            "superficie_m2": round(alm_ent_reg["superficie_m2"], 2),
            "capacidad_bastidores": alm_ent_reg["capacidad_bastidores"],
            "demanda_bastidores": val_tapa["entrada_y_vacios_con_rechazo_hipotetico"]["escenarios"]["hipotesis_adoptada"]["demanda_posiciones"],
            "pasillo_interno_incluido_m": 4.2,
            "estado_evidencia": "dato_registrado",
            "nota": "Cubre 1.251 posiciones (3×216 preformas + 3×201 vacíos) con 1.260 posiciones y pasillos de 4,2 m incluidos.",
        },
    ]

    operaciones_logisticas = [
        {
            "id": "SUP-01-07-OP-IN",
            "nombre": "Playa cubierta de muelles de entrada y verificación de recepción",
            "dimensiones_m": [12.0, 42.0],
            "superficie_m2": 504.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": (
                "Adosada directamente a la fachada de muelles y contigua a ALM-ENT y REC-AL sin vial troncal "
                "interpuesto (paso directo almacen-playa). Reserva de estudio (pendiente pico de llegadas y n.o "
                "de muelles; UNE-EN 1398:2010 <= 12,5 %, ancho >= via + 0,70 m, min 1,25 m). Absorbe ~323 "
                "bastidores/dia de preformas y, si coincide el calendario con vacios retornables (~301/dia), "
                "hasta ~624 movimientos/dia combinados."
            ),
        },
        {
            "id": "SUP-01-07-OP-OUT",
            "nombre": "Playa cubierta de preparación de pedidos y muelles de expedición",
            "dimensiones_m": [12.0, 50.0],
            "superficie_m2": 600.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": (
                "Adosada directamente a la fachada de muelles y contigua al frente largo de ALM-PT e IF-MONTAJE "
                "sin troncal interpuesto (~301 bastidores PT/dia entre las 3 familias en 249 dias de entrega; sin "
                "devolucion de vacios en esta playa). Pendiente dimensionado por pico de expedicion y puertas "
                "(UNE-EN 1398:2010)."
            ),
        },
        {
            "id": "IF-MONTAJE",
            "nombre": "Reserva de interfaz futura a montaje y ensayo",
            "dimensiones_m": [12.0, 8.0],
            "superficie_m2": 96.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": "Espacio de conexión logística en el frente de salida liberada sin desarrollar montaje ni ensayo.",
        },
    ]

    buffers_wip = [
        {"id": "WIP-CUL-1", "familia": "culata", "dimensiones_m": [4.0, 12.0], "superficie_m2": 48.0, "ubicacion_funcional": "Entre CUL-01 y CUL-02/03", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "WIP-TAP-1", "familia": "tapa", "dimensiones_m": [4.0, 8.0], "superficie_m2": 32.0, "ubicacion_funcional": "Entre TAP-01/02 y TAP-03 (absorbe los 6 bastidores de tapa registrados en SUP-02)", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "WIP-CIG-1", "familia": "ciguenal", "dimensiones_m": [9.0, 4.0], "superficie_m2": 36.0, "ubicacion_funcional": "Entre ALM-ENT (forja validada en OP-10) y OP-20/30-50", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "WIP-CIG-2A", "familia": "ciguenal", "dimensiones_m": [5.0, 8.0], "superficie_m2": 40.0, "ubicacion_funcional": "Formación de cestas térmicas de 36 piezas (de bandejas de 4) entre OP-70 y OP-80", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "WIP-CIG-2B", "familia": "ciguenal", "dimensiones_m": [5.0, 8.0], "superficie_m2": 40.0, "ubicacion_funcional": "Playa interior ventilada de enfriamiento en aire ambiente tras revenido OP-80 antes de rectificado CBN OP-90 (dentro de nave; no es patio exterior)", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "WIP-CIG-3", "familia": "ciguenal", "dimensiones_m": [4.5, 8.0], "superficie_m2": 36.0, "ubicacion_funcional": "Tras rectificado CBN OP-90/100/110 sobre cunas no abrasivas antes de OP-120", "estado_evidencia": "hipotesis_de_diseno"},
    ]

    cuarentenas = [
        {"id": "Q-REC-AL", "corriente": "aluminio", "dimensiones_m": [4.0, 6.0], "superficie_m2": 24.0, "punto_deteccion": "REC-AL", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-REC-FE", "corriente": "acero", "dimensiones_m": [6.0, 4.0], "superficie_m2": 24.0, "punto_deteccion": "OP-10", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-CUL", "corriente": "aluminio", "dimensiones_m": [4.0, 7.5], "superficie_m2": 30.0, "punto_deteccion": "CUL-04", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-TAP", "corriente": "aluminio", "dimensiones_m": [4.0, 5.0], "superficie_m2": 20.0, "punto_deteccion": "TAP-04", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-CIG-90", "corriente": "acero", "dimensiones_m": [4.0, 2.0], "superficie_m2": 8.0, "punto_deteccion": "OP-90 (PC-CIG-6)", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-CIG-120", "corriente": "acero", "dimensiones_m": [2.0, 4.0], "superficie_m2": 8.0, "punto_deteccion": "OP-120", "estado_evidencia": "hipotesis_de_diseno"},
        {"id": "Q-CIG-FIN", "corriente": "acero", "dimensiones_m": [4.0, 4.0], "superficie_m2": 16.0, "punto_deteccion": "OP-140", "estado_evidencia": "hipotesis_de_diseno"},
    ]

    apoyos = [
        {
            "id": "SUP-03",
            "nombre": "Laboratorio metrológico y cabinas de extracción gravimétrica segregadas Al / Fe",
            "superficie_m2": 240.0,
            "estado_evidencia": "reserva_condicionada",
            "nota": (
                "Protección frente a vibraciones/polvo y separación física Al vs Fe en extracción clasificada "
                "como hipótesis preventiva de diseño frente a contaminación cruzada verificable mediante blancos "
                "representativos (no como cláusula prescriptiva ISO). Sin fijar nº CMM, plantilla, lotes de "
                "auditoría abiertos ni temperatura obligatoria 20 °C. ISO 16232:2018 verificada en catálogo ISO/UNE "
                "y vista previa (criterio de blanco <= 10 % del límite requerido) junto con VDA 19.1 (sin exigir "
                "sala limpia fija ISO 14644 si el blanco cumple), pendiente de cotejo en texto íntegro por método."
            ),
        },
        {
            "id": "SUP-04",
            "nombre": "Preajuste de herramientas, utillajes, calibres, repuestos y taller de mantenimiento",
            "superficie_m2": 360.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": "Acceso directo desde las tres familias y salida técnica para intervención y retirada de conjuntos.",
        },
        {
            "id": "SUP-05-06",
            "nombre": "Patio/nave de virutas segregadas (3 aleaciones), lodos CBN y salas técnicas",
            "superficie_m2": 540.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": "Central común de fluidos explícitamente sin seleccionar (células locales en máquina); contenedores independientes AlSi7MgCu0.5, EN AC-46000, 42CrMo4 +QT y lodos CBN.",
        },
        {
            "id": "SUP-08",
            "nombre": "Bloque social, comedor/office y oficinas de 3 plantas (PB 960 m² + P2/P3 1.440 m² = 2.400 m²)",
            "superficie_m2": 960.0,
            "superficie_plantas_elevadas_m2": 1440.0,
            "superficie_construida_total_m2": 2400.0,
            "estancias_pb_m2": {"cuerpo_principal_36x20": 720.0, "comedor_18x10": 180.0, "cocina_office_10x6": 60.0},
            "desglose_plantas": {
                "PB": {
                    "huella_m2": 960.0,
                    "geometria_m": "36,0x20,0 m cuerpo principal + saliente Sur 18,0x10,0 m (comedor) y 10,0x6,0 m (cocina/office)",
                    "usos_y_m2": {
                        "vestuarios_hombres_mujeres": 230.0,
                        "duchas_hombres_mujeres_incluso_pmr": 80.0,
                        "aseos_hombres_mujeres_visitas_incluso_pmr": 80.0,
                        "botiquin_primeros_auxilios_rd486": 20.0,
                        "recepcion_y_espera_visitas": 60.0,
                        "nucleo_vertical_2_escaleras_ascensor": 50.0,
                        "pasillo_distribuidor_e_instalaciones": 200.0,
                        "comedor_84_plazas": 180.0,
                        "cocina_office_servicio_y0": 60.0,
                    },
                },
                "P2_oficina_ingenieros_y_rrhh": {
                    "superficie_m2": 720.0,
                    "geometria_m": "36,0x20,0 m sobre cuerpo principal (comedor y cocina permanecen en PB)",
                    "puestos_diseno": 22,
                    "usos_y_m2": {
                        "oficina_ingenieros_planta_abierta": 260.0,
                        "sala_recursos_humanos_rrhh": 55.0,
                        "salas_reuniones_grandes": 95.0,
                        "salas_pequenas_recepcion_y_entrevistas": 45.0,
                        "sala_archivos_p2": 35.0,
                        "banos_hombres_mujeres_separados_y_pmr_p2": 50.0,
                        "nucleo_vertical_2_escaleras_ascensor": 50.0,
                        "pasillo_distribuidor_e_instalaciones_it_p2": 130.0,
                    },
                },
                "P3_direccion_ingenieros_senior_economia_ade_finanzas": {
                    "superficie_m2": 720.0,
                    "geometria_m": "36,0x20,0 m sobre P2",
                    "puestos_diseno": 19,
                    "resolucion_sigla_adi": (
                        "ADE / Administración (4 puestos contables, administración y control; junto a los perfiles "
                        "nombrados de Economía y Finanzas sin imponer un organigrama departamental rígido)"
                    ),
                    "usos_y_m2": {
                        "puestos_y_despachos_direccion": 140.0,
                        "despachos_individuales_ingenieros_senior": 120.0,
                        "area_economia_ade_finanzas": 180.0,
                        "sala_apoyo_direccion_y_visitas": 65.0,
                        "banos_p3_incluso_pmr": 45.0,
                        "archivo_p3": 40.0,
                        "nucleo_vertical_2_escaleras_ascensor": 50.0,
                        "pasillo_distribuidor_y_reprografia_p3": 80.0,
                    },
                },
            },
            "base_aforo_y_plantilla_diseno": {
                "capa_1_produccion_directa_simulada_por_turno": {
                    "hipotesis_base_diseno_puestos": 96,
                    "sensibilidad_polivalente_sin_desplazamiento": 89,
                    "sensibilidad_reserva_ciclo_H_RES_01": 124,
                    "cota_parcial_referencia_previa_576m2": "52-61 equiv. directos (mantenida solo como cota de carga)",
                    "estado_nomina_oficial_docs_dimensionado_plantilla": "null (no se sobrescribe ni falsifica)",
                },
                "capa_2_indirectos_taller_por_turno_hipotesis": {
                    "puestos_por_turno": 12,
                    "desglose_orientativo": "Mantenimiento (4), calidad/SUP-03 (3), intralogística/muelles (4) y utillajes/SUP-04 (1)",
                    "total_planta_por_turno": 108,
                    "equivalente_3_turnos_nominal_sin_absentismo": 324,
                },
                "capa_3_oficinas_recepcion_p2_p3_jornada_diurna": {
                    "puestos_fijos_y_uso": 42,
                    "concurrencia_externa_visitas_auditorias_catering": "15-20 personas/turno diurno",
                    "pico_concurrencia_relevo_vestuarios_y_comedor": "~180-210 operarios + 42 oficinas + 15-20 visitas",
                    "capacidad_comedor_por_turno": "84 plazas simultáneas (180 m² = 2,14 m²/plaza; 2 turnos cubren hasta 168 servicios)",
                },
            },
            "marco_normativo_y_criterios_diseno": {
                "sector_incendios_rsciei_art_4": "Actividad administrativa subsidiaria > 250 m²: cumple CTE DB-SI y constituye sector independiente de la nave industrial.",
                "cocina_office_db_si_1_tabla_2_1": "Potencia térmica de preparación con ignición P <= 20 kW (sin superar umbral de riesgo especial bajo 20 < P <= 30 kW); servicio exterior directo en y=0.",
                "evacuacion_y_accesibilidad_cte": "2 escaleras descendentes en PB/P2/P3 (DB-SI 3 Tabla 5.1 h <= 14 m y DB-SUA 1) + 1 ascensor accesible UNE-EN 81-70 + aseos/vestuarios accesibles SUA 9 §1.2.6 (1/10, giro Ø 1,50 m, paso >= 1,20 m).",
                "primeros_auxilios_y_ratios_insst": "Botiquín obligatorio PB 20 m² cerca de producción con acceso camilla (RD 486/1997 Anexo VI > 50 trabajadores); dotación vestuarios/duchas basada en recomendación FAQ INSST (1/15M, 1/25H+urinario, 1/10 duchas) como hipótesis auditable.",
            },
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": (
                "Edificio social/oficinas de 3 plantas (PB 960 m² en huella + P2 720 m² + P3 720 m² = 2.400 m² construidos) "
                "dimensionado sobre la base auditable de 3 capas (96 directos/turno + 12 indirectos taller + 42 oficina/P2-P3 "
                "y 15-20 visitas), resolviendo la sigla ADI del esquema como ADE/Administración y manteniendo null la nómina "
                "industrial pendiente de dimensionado-plantilla.md."
            ),
        },
    ]

    sum_alm = round(sum(a["superficie_m2"] for a in almacenes), 2)
    sum_ops = round(sum(o["superficie_m2"] for o in operaciones_logisticas), 2)
    sum_wip = round(sum(w["superficie_m2"] for w in buffers_wip), 2)
    sum_q = round(sum(q["superficie_m2"] for q in cuarentenas), 2)
    sum_sup = round(sum(s["superficie_m2"] for s in apoyos), 2)
    sum_elev_sup08 = round(sum(s.get("superficie_plantas_elevadas_m2", 0.0) for s in apoyos), 2)
    neto_sin_pasillos = round(total_prod_con_op95_m2 + sum_alm + sum_ops + sum_wip + sum_q + sum_sup, 2)
    construido_neto_total = round(neto_sin_pasillos + sum_elev_sup08, 2)

    return {
        "puestos_base": puestos_tabla,
        "total_unidades_base": total_unidades_base,
        "recuento_aluminio_common": sum(
            p["unidades"] for p in puestos_tabla if p["familia"] in {"comun_aluminio", "culata", "tapa"}
        ),
        "recuento_ciguenal": sum(p["unidades"] for p in puestos_tabla if p["familia"] == "ciguenal"),
        "superficie_produccion_base_m2": total_prod_base_m2,
        "reserva_condicional_OP95": OP95_SPEC,
        "superficie_produccion_con_op95_m2": total_prod_con_op95_m2,
        "almacenes": almacenes,
        "superficie_almacenes_m2": sum_alm,
        "operaciones_logisticas": operaciones_logisticas,
        "superficie_operaciones_logisticas_m2": sum_ops,
        "buffers_wip": buffers_wip,
        "superficie_buffers_wip_m2": sum_wip,
        "cuarentenas": cuarentenas,
        "superficie_cuarentenas_m2": sum_q,
        "apoyos": apoyos,
        "superficie_apoyos_m2": sum_sup,
        "superficie_plantas_elevadas_sup08_m2": sum_elev_sup08,
        "superficie_funcional_neta_total_m2": neto_sin_pasillos,
        "superficie_funcional_construida_total_m2": construido_neto_total,
        "lotes_preparacion_conservados": {"culata": 20, "ciguenal": [200, 1000], "tapa": 1000},
        "regla_no_duplicidad": (
            "Las bandas locales de máquina quedan en los módulos unitarios; los pasillos selectivos internos "
            "de 4,2 m permanecen contabilizados dentro de ALM-PT y ALM-ENT; las 6 posiciones WIP de tapa "
            "se alojan en WIP-TAP-1 sin duplicar SUP-02; SUP-08 aporta 960 m² en PB dentro de los 19.586,18 m² "
            "netos de planta baja y 1.440 m² adicionales en P2+P3 (21.026,18 m² construidos netos); los pasillos "
            "troncales/ramales/peatonales se miden exclusivamente en la geometría de cada implantación."
        ),
    }


def _block(
    bid: str,
    cat: str,
    x: float,
    y: float,
    w: float,
    h: float,
    access: str,
    corriente: str = "neutro",
    canonical_id: str | None = None,
    label: str | None = None,
    bay_units: int | None = None,
) -> dict:
    """Construye un rectángulo paramétrico del esquema espacial I/U."""
    return {
        "id": bid,
        "canonical_id": canonical_id or bid,
        "categoria": cat,
        "corriente": corriente,
        "x_m": round(x, 3),
        "y_m": round(y, 3),
        "ancho_m": round(w, 3),
        "alto_m": round(h, 3),
        "superficie_m2": round(w * h, 2),
        "acceso_requerido": access,
        "etiqueta": label or bid,
        "unidades_subbloque": bay_units,
    }


def build_layout_geometries() -> dict:
    """Devuelve las dos implantaciones paramétricas en igualdad de área bruta (29.250 m2 PB / 30.690 m2 construidos)."""
    I_items = [
        _block("ALM-ENT", "warehouse", 0.0, 0.0, 51.8, 57.9, "any1", "almacen", label="ALM-ENT 2N (2.999,2 m²)"),
        _block("SUP-01-07-OP-IN", "ops", 0.0, 57.9, 12.0, 42.0, "any1", "entrada", label="Muelles IN (504 m²)"),
        _block("TRUNK-W-REC", "aisle", 12.0, 57.9, 5.0, 50.7, "none", "vehiculos", label="Troncal Recepción O (5,0 m)"),
        _block("TRUNK-W-HOR", "aisle", 17.0, 57.9, 34.8, 5.0, "none", "vehiculos", label="Troncal Hor. O (5,0 m)"),
        _block("REC-AL", "prod", 17.0, 62.9, 21.0, 3.5, "any1", "aluminio", label="REC-AL (7 uds)"),
        _block("Q-REC-AL", "quarantine", 39.0, 62.9, 6.0, 4.0, "any1", "aluminio", label="Q-REC-AL"),
        _block("TRUNK-W-INT", "aisle", 51.8, 0.0, 5.0, 78.0, "none", "vehiculos", label="Troncal Interior O (5,0 m)"),
        _block("TRUNK-S-AL", "aisle", 56.8, 0.0, 60.6, 5.0, "none", "vehiculos", label="Troncal S-Al (5,0 m)"),
        _block("TRUNK-AL-C", "aisle", 56.8, 37.5, 106.8, 5.0, "none", "vehiculos", label="Troncal Al-Centro (5,0 m)"),
        _block("CUL-01A", "prod", 56.8, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01A (8 uds)", 8),
        _block("BR-AL1S", "aisle", 72.8, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 1S (4,2 m)"),
        _block("BR-AL1N", "aisle", 72.8, 42.5, 4.2, 35.5, "none", "vehiculos", label="Ramal Al 1N (4,2 m)"),
        _block("CUL-01B", "prod", 77.0, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01B (8 uds)", 8),
        _block("BR-AL2S", "aisle", 93.0, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 2S (4,2 m)"),
        _block("BR-AL2N", "aisle", 93.0, 42.5, 4.2, 35.5, "none", "vehiculos", label="Ramal Al 2N (4,2 m)"),
        _block("TAP-01", "prod", 97.2, 5.0, 16.0, 32.0, "both_EW", "aluminio", "TAP-01", "TAP-01 (8 uds)", 8),
        _block("BR-AL3S", "aisle", 113.2, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal Al 3S (4,2 m)"),
        _block("BR-AL3N", "aisle", 113.2, 42.5, 4.2, 35.5, "none", "vehiculos", label="Ramal Al 3N (4,2 m)"),
        _block("Q-TAP", "quarantine", 117.4, 0.0, 5.0, 4.0, "any1", "aluminio", label="Q-TAP"),
        _block("TAP-04", "prod", 117.4, 5.0, 3.5, 9.0, "any1", "aluminio", label="TAP-04 (3 uds)"),
        _block("TAP-03", "prod", 117.4, 14.2, 7.0, 7.0, "any1", "aluminio", label="TAP-03 (1 ud)"),
        _block("WIP-TAP-1", "wip", 117.4, 21.4, 4.0, 8.0, "any1", "aluminio", label="WIP-TAP-1 (6 bast.)"),
        _block("TAP-02", "prod", 117.4, 29.6, 6.0, 6.0, "any1", "aluminio", label="TAP-02 (4 uds)"),
        _block("CUL-01C", "prod", 56.8, 42.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01C (8 uds)", 8),
        _block("CUL-01D", "prod", 77.0, 42.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01D (8 uds)", 8),
        _block("CUL-01E", "prod", 97.2, 42.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01E (8 uds)", 8),
        _block("CUL-01F", "prod", 117.4, 42.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01F (8 uds)", 8),
        _block("BR-AL4", "aisle", 133.4, 42.5, 4.2, 35.5, "none", "vehiculos", label="Ramal Al 4 (4,2 m)"),
        _block("WIP-CUL-1", "wip", 137.6, 66.0, 4.0, 12.0, "any1", "aluminio", label="WIP-CUL-1"),
        _block("CUL-02", "prod", 137.6, 47.0, 4.0, 18.0, "any1", "aluminio", label="CUL-02 (6 uds)"),
        _block("CUL-03", "prod", 145.0, 43.0, 7.0, 35.0, "any1", "aluminio", label="CUL-03 (5 uds)"),
        _block("CUL-04", "prod", 155.6, 57.0, 8.0, 21.0, "any1", "aluminio", label="CUL-04 (12 uds)"),
        _block("Q-CUL", "quarantine", 156.1, 52.5, 7.5, 4.0, "any1", "aluminio", label="Q-CUL"),
        _block("PED-PROD-W", "aisle", 124.6, 16.0, 1.5, 20.0, "none", "peaton", label="Paso Acceso Producción"),
        _block("PED-SUP-N", "aisle", 124.6, 36.0, 39.0, 1.5, "none", "peaton", label="Paso Peatonal Social N"),
        _block("SUP-08-PB", "support", 126.1, 16.0, 36.0, 20.0, "ped_only", "personas", "SUP-08", "SUP-08 PB+P2+P3 (720 m²/pl)"),
        _block("SUP-08-COM", "support", 126.1, 6.0, 18.0, 10.0, "ped_only", "personas", "SUP-08", "SUP-08 Comedor (180 m²)"),
        _block("SUP-08-OFF", "support", 126.1, 0.0, 10.0, 6.0, "ped_only", "personas", "SUP-08", "SUP-08 Office (60 m²)"),
        _block("PED-SUP-E", "aisle", 162.1, 16.0, 1.5, 20.0, "none", "peaton", label="Paso Peatonal Social E"),
        _block("TRUNK-E-INT", "aisle", 163.6, 0.0, 5.0, 125.0, "none", "vehiculos", label="Troncal Interior E (5,0 m)"),
        _block("ALM-PT", "warehouse", 168.6, 0.0, 65.4, 107.4, "any1", "almacen", label="ALM-PT 3N (7.024,0 m²)"),
        _block("IF-MONTAJE", "ops", 168.6, 107.4, 8.0, 12.0, "any1", "salida", label="IF-Montaje (96 m²)"),
        _block("SUP-01-07-OP-OUT", "ops", 184.0, 107.4, 50.0, 12.0, "any1", "salida", label="Muelles OUT (600 m²)"),
        _block("TRUNK-E", "aisle", 168.6, 119.4, 65.4, 5.6, "none", "vehiculos", label="Troncal Norte PT (5,6 m)"),
        _block("TRUNK-SEP-FE", "aisle", 17.0, 78.0, 146.6, 5.0, "none", "vehiculos", label="Barrera Al/Fe (5,0 m)"),
        _block("Q-REC-FE", "quarantine", 17.0, 83.0, 6.0, 4.0, "any1", "acero", label="Q-REC-FE"),
        _block("WIP-CIG-1", "wip", 23.0, 83.0, 9.0, 4.0, "any1", "acero", label="WIP-CIG-1"),
        _block("OP-10", "prod", 17.0, 87.0, 15.0, 4.0, "any1", "acero", label="OP-10 (3 uds)"),
        _block("OP-20", "prod", 33.0, 83.0, 6.0, 8.0, "any1", "acero", label="OP-20 (1 ud)"),
        _block("OP-30-50", "prod", 40.0, 83.0, 38.0, 8.0, "any1", "acero", label="OP-30/40/50 (4 uds)"),
        _block("OP-70", "prod", 79.0, 83.5, 15.0, 7.5, "any1", "acero", label="OP-70 (2 uds)"),
        _block("WIP-CIG-2A", "wip", 95.0, 83.0, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2A (4->36)"),
        _block("OP-80", "prod", 101.0, 83.0, 22.5, 8.0, "any1", "acero", label="OP-80 (3 uds)"),
        _block("WIP-CIG-2B", "wip", 124.5, 83.0, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2B (enfr.)"),
        _block("OP-130", "prod", 131.0, 85.0, 12.0, 6.0, "any1", "acero", label="OP-130 (2 uds)"),
        _block("OP-140", "prod", 144.0, 83.0, 5.0, 8.0, "any1", "acero", label="OP-140 (2 uds)"),
        _block("Q-CIG-FIN", "quarantine", 150.0, 87.0, 4.0, 4.0, "any1", "acero", label="Q-CIG-FIN"),
        _block("BR-CIG", "aisle", 17.0, 91.0, 146.6, 4.2, "none", "vehiculos", label="Ramal Cigüeñal (4,2 m)"),
        _block("OP-90", "prod", 17.0, 95.2, 38.0, 8.0, "any1", "acero", label="OP-90 CBN (4 uds)"),
        _block("OP-100", "prod", 63.0, 95.2, 12.0, 8.0, "any1", "acero", label="OP-100 (2 uds)"),
        _block("OP-60-110", "prod", 76.0, 95.2, 24.0, 8.0, "any1", "acero", label="OP-60/110 (4 uds)"),
        _block("WIP-CIG-3", "wip", 101.0, 95.2, 4.5, 8.0, "any1", "acero", label="WIP-CIG-3"),
        _block("OP-120", "prod", 106.5, 95.2, 25.5, 7.5, "any1", "acero", label="OP-120 (3 uds)"),
        _block("Q-CIG-120", "quarantine", 133.0, 95.2, 2.0, 4.0, "any1", "acero", label="Q-CIG-120"),
        _block("TRUNK-N-E", "aisle", 17.0, 103.2, 146.6, 5.4, "none", "vehiculos", label="Troncal Norte-Fe (5,4 m)"),
        _block("OP-95", "cond", 20.0, 108.6, 6.5, 6.5, "any1", "condicional", label="OP-95 (Reserva)"),
        _block("Q-CIG-90", "quarantine", 36.0, 108.6, 4.0, 2.0, "any1", "acero", label="Q-CIG-90"),
        _block("SUP-05-06", "support", 42.0, 108.6, 33.75, 16.0, "any1", "residuos", label="SUP-05-06 Residuos/Salas"),
        _block("SUP-04", "support", 82.0, 108.6, 22.5, 16.0, "any1", "apoyo", label="SUP-04 Utillajes/Mant."),
        _block("SUP-03", "support", 112.0, 108.6, 15.0, 16.0, "any1", "calidad", label="SUP-03 Metrología (Cond.)"),
        _block("PED-N-CIG1", "aisle", 162.1, 83.0, 1.5, 8.0, "none", "peaton", label="Paso Peatonal Fe-1"),
        _block("PED-N-CIG2", "aisle", 162.1, 95.2, 1.5, 8.0, "none", "peaton", label="Paso Peatonal Fe-2"),
        _block("PED-N-CIG3", "aisle", 162.1, 108.6, 1.5, 16.4, "none", "peaton", label="Paso Peatonal Fe-N"),
    ]

    U_items = [
        _block("ALM-PT", "warehouse", 0.0, 0.0, 107.4, 65.4, "any1", "almacen", label="ALM-PT 3N (7.024,0 m²)"),
        _block("SUP-01-07-OP-OUT", "ops", 0.0, 65.4, 50.0, 12.0, "any1", "salida", label="Muelles OUT (600 m²)"),
        _block("IF-MONTAJE", "ops", 50.0, 65.4, 8.0, 12.0, "any1", "salida", label="IF-Montaje (96 m²)"),
        _block("TRUNK-DIV-W", "aisle", 0.0, 77.4, 107.4, 5.0, "none", "vehiculos", label="Separación Logística O (5,0 m)"),
        _block("SUP-01-07-OP-IN", "ops", 0.0, 82.4, 42.0, 12.0, "any1", "entrada", label="Muelles IN (504 m²)"),
        _block("ALM-ENT", "warehouse", 0.0, 94.4, 57.9, 51.8, "any1", "almacen", label="ALM-ENT 2N (2.999,2 m²)"),
        _block("TRUNK-MID1", "aisle", 57.9, 82.4, 5.0, 63.8, "none", "vehiculos", label="Troncal Servicio C1 (5,0 m)"),
        _block("TRUNK-MID2", "aisle", 107.4, 0.0, 5.0, 108.0, "none", "vehiculos", label="Troncal Retorno Al/Fe (5,0 m)"),
        _block("REC-AL", "prod", 62.9, 82.4, 21.0, 3.5, "any1", "aluminio", label="REC-AL (7 uds)"),
        _block("Q-REC-AL", "quarantine", 85.0, 82.4, 6.0, 4.0, "any1", "aluminio", label="Q-REC-AL"),
        _block("BR-CORE", "aisle", 62.9, 87.8, 44.5, 4.2, "none", "vehiculos", label="Ramal Central U (4,2 m)"),
        _block("TAP-01", "prod", 62.9, 92.0, 32.0, 16.0, "both_NS", "aluminio", "TAP-01", "TAP-01 (8 uds)", 8),
        _block("TAP-02", "prod", 96.0, 92.0, 6.0, 6.0, "any1", "aluminio", label="TAP-02 (4 uds)"),
        _block("WIP-TAP-1", "wip", 103.4, 92.0, 4.0, 8.0, "any1", "aluminio", label="WIP-TAP-1"),
        _block("TRUNK-S-AL", "aisle", 112.4, 0.0, 40.4, 5.0, "none", "vehiculos", label="Troncal Sur Al (5,0 m)"),
        _block("TRUNK-S-E", "aisle", 112.4, 37.5, 81.1, 5.0, "none", "vehiculos", label="Troncal Sur-E (5,0 m)"),
        _block("CUL-01A", "prod", 112.4, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01A (8 uds)", 8),
        _block("BR-U1S", "aisle", 128.4, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal U1S (4,2 m)"),
        _block("BR-U1N", "aisle", 128.4, 42.5, 4.2, 65.5, "none", "vehiculos", label="Ramal U1N (4,2 m)"),
        _block("CUL-01B", "prod", 132.6, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01B (8 uds)", 8),
        _block("BR-U2S", "aisle", 148.6, 5.0, 4.2, 32.5, "none", "vehiculos", label="Ramal U2S (4,2 m)"),
        _block("BR-U2N", "aisle", 148.6, 42.5, 4.2, 65.5, "none", "vehiculos", label="Ramal U2N (4,2 m)"),
        _block("CUL-04", "prod", 112.4, 42.5, 4.0, 42.0, "any1", "aluminio", label="CUL-04 (12 uds)"),
        _block("Q-CUL", "quarantine", 112.4, 85.0, 7.5, 4.0, "any1", "aluminio", label="Q-CUL"),
        _block("TAP-03", "prod", 112.4, 89.5, 7.0, 7.0, "any1", "aluminio", label="TAP-03 (1 ud)"),
        _block("TAP-04", "prod", 112.4, 97.0, 3.0, 10.5, "any1", "aluminio", label="TAP-04 (3 uds)"),
        _block("Q-TAP", "quarantine", 116.0, 103.0, 4.0, 5.0, "any1", "aluminio", label="Q-TAP"),
        _block("CUL-03", "prod", 121.4, 42.5, 7.0, 35.0, "any1", "aluminio", label="CUL-03 (5 uds)"),
        _block("CUL-02", "prod", 124.4, 78.0, 4.0, 18.0, "any1", "aluminio", label="CUL-02 (6 uds)"),
        _block("WIP-CUL-1", "wip", 124.4, 96.0, 4.0, 12.0, "any1", "aluminio", label="WIP-CUL-1"),
        _block("CUL-01C", "prod", 132.6, 42.5, 16.0, 48.0, "both_EW", "aluminio", "CUL-01", "CUL-01C (12 uds)", 12),
        _block("CUL-01D", "prod", 152.8, 42.5, 16.0, 48.0, "both_EW", "aluminio", "CUL-01", "CUL-01D (12 uds)", 12),
        _block("BR-U3", "aisle", 168.8, 42.5, 4.2, 65.5, "none", "vehiculos", label="Ramal U3 (4,2 m)"),
        _block("CUL-01E", "prod", 173.0, 42.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01", "CUL-01E (8 uds)", 8),
        _block("BR-U4", "aisle", 189.0, 42.5, 4.5, 65.5, "none", "vehiculos", label="Ramal U4 (4,5 m)"),
        _block("PED-PROD-W", "aisle", 156.0, 16.0, 1.5, 20.0, "none", "peaton", label="Paso Acceso Producción"),
        _block("PED-SUP-N", "aisle", 156.0, 36.0, 39.0, 1.5, "none", "peaton", label="Paso Peatonal Social N"),
        _block("PED-SUP-W", "aisle", 152.8, 36.0, 3.2, 1.5, "none", "peaton", label="Enlace Peatonal O"),
        _block("SUP-08-PB", "support", 157.5, 16.0, 36.0, 20.0, "ped_only", "personas", "SUP-08", "SUP-08 PB+P2+P3 (720 m²/pl)"),
        _block("SUP-08-COM", "support", 157.5, 6.0, 18.0, 10.0, "ped_only", "personas", "SUP-08", "SUP-08 Comedor (180 m²)"),
        _block("SUP-08-OFF", "support", 157.5, 0.0, 10.0, 6.0, "ped_only", "personas", "SUP-08", "SUP-08 Office (60 m²)"),
        _block("PED-E", "aisle", 193.5, 37.5, 1.5, 112.5, "none", "peaton", label="Paso Peatonal Este"),
        _block("TRUNK-SEP-FE", "aisle", 62.9, 108.0, 130.6, 5.0, "none", "vehiculos", label="Barrera Al/Fe (5,0 m)"),
        _block("OP-140", "prod", 62.9, 113.0, 5.0, 8.0, "any1", "acero", label="OP-140 (2 uds)"),
        _block("Q-CIG-FIN", "quarantine", 68.5, 113.0, 4.0, 4.0, "any1", "acero", label="Q-CIG-FIN"),
        _block("OP-130", "prod", 73.5, 115.0, 12.0, 6.0, "any1", "acero", label="OP-130 (2 uds)"),
        _block("Q-CIG-120", "quarantine", 86.0, 117.0, 2.0, 4.0, "any1", "acero", label="Q-CIG-120"),
        _block("OP-120", "prod", 88.5, 113.5, 25.5, 7.5, "any1", "acero", label="OP-120 (3 uds)"),
        _block("WIP-CIG-3", "wip", 114.5, 113.0, 4.5, 8.0, "any1", "acero", label="WIP-CIG-3"),
        _block("OP-100", "prod", 119.5, 113.0, 12.0, 8.0, "any1", "acero", label="OP-100 (2 uds)"),
        _block("OP-95", "cond", 132.0, 114.5, 6.5, 6.5, "any1", "condicional", label="OP-95 (Reserva)"),
        _block("OP-90", "prod", 139.0, 113.0, 38.0, 8.0, "any1", "acero", label="OP-90 CBN (4 uds)"),
        _block("Q-CIG-90", "quarantine", 177.0, 113.0, 2.0, 4.0, "any1", "acero", label="Q-CIG-90"),
        _block("WIP-CIG-2B", "wip", 180.0, 113.0, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2B (enfr.)"),
        _block("TRUNK-CIG-M", "aisle", 62.9, 121.0, 130.6, 5.8, "none", "vehiculos", label="Troncal Cigüeñal M (5,8 m)"),
        _block("BR-CIG-E1", "aisle", 189.0, 113.0, 4.5, 8.0, "none", "vehiculos", label="Enlace Este CIG-1 (4,5 m)"),
        _block("BR-CIG-E2", "aisle", 189.0, 126.8, 4.5, 8.0, "none", "vehiculos", label="Enlace Este CIG-2 (4,5 m)"),
        _block("OP-10", "prod", 62.9, 126.8, 15.0, 4.0, "any1", "acero", label="OP-10 (3 uds)"),
        _block("Q-REC-FE", "quarantine", 62.9, 130.8, 6.0, 4.0, "any1", "acero", label="Q-REC-FE"),
        _block("WIP-CIG-1", "wip", 68.9, 130.8, 9.0, 4.0, "any1", "acero", label="WIP-CIG-1"),
        _block("OP-20", "prod", 78.0, 126.8, 6.0, 8.0, "any1", "acero", label="OP-20 (1 ud)"),
        _block("OP-30-50", "prod", 84.1, 126.8, 38.0, 8.0, "any1", "acero", label="OP-30/40/50 (4 uds)"),
        _block("OP-60-110", "prod", 122.2, 126.8, 24.0, 8.0, "any1", "acero", label="OP-60/110 (4 uds)"),
        _block("OP-70", "prod", 146.3, 127.3, 15.0, 7.5, "any1", "acero", label="OP-70 (2 uds)"),
        _block("WIP-CIG-2A", "wip", 161.4, 126.8, 5.0, 8.0, "any1", "acero", label="WIP-CIG-2A (4->36)"),
        _block("OP-80", "prod", 166.5, 126.8, 22.5, 8.0, "any1", "acero", label="OP-80 (3 uds)"),
        _block("TRUNK-N", "aisle", 62.9, 134.8, 130.6, 5.2, "none", "vehiculos", label="Troncal Técnico N (5,2 m)"),
        _block("SUP-03", "support", 62.9, 140.0, 24.0, 10.0, "any1", "calidad", label="SUP-03 Metrología (Cond.)"),
        _block("SUP-05-06", "support", 90.0, 140.0, 54.0, 10.0, "any1", "residuos", label="SUP-05-06 Residuos/Salas"),
        _block("SUP-04", "support", 148.0, 140.0, 36.0, 10.0, "any1", "apoyo", label="SUP-04 Utillajes/Mant."),
    ]

    return {
        "I": {
            "id": "I",
            "nombre": "Implantación en I (avance Oeste-Este, muelles opuestos y almacenes en fachada)",
            "largo_m": 234.0,
            "ancho_m": 125.0,
            "superficie_bruta_m2": 29250.0,
            "superficie_plantas_elevadas_m2": 1440.0,
            "superficie_construida_total_m2": 30690.0,
            "relacion_aspecto": round(234.0 / 125.0, 3),
            "elementos": I_items,
        },
        "U": {
            "id": "U",
            "nombre": "Implantación en U (frente logístico concentrado al Oeste y retornos por familia)",
            "largo_m": 195.0,
            "ancho_m": 150.0,
            "superficie_bruta_m2": 29250.0,
            "superficie_plantas_elevadas_m2": 1440.0,
            "superficie_construida_total_m2": 30690.0,
            "relacion_aspecto": round(195.0 / 150.0, 3),
            "elementos": U_items,
        },
    }


def _rects_share_edge(a: dict, b: dict, eps: float = 0.05) -> bool:
    """Devuelve si dos rectángulos se tocan por un lado con solape positivo."""
    ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
    bx, by, bw, bh = b["x_m"], b["y_m"], b["ancho_m"], b["alto_m"]
    if (abs((ax + aw) - bx) <= eps or abs((bx + bw) - ax) <= eps) and min(ay + ah, by + bh) - max(ay, by) > eps:
        return True
    if (abs((ay + ah) - by) <= eps or abs((by + bh) - ay) <= eps) and min(ax + aw, bx + bw) - max(ax, bx) > eps:
        return True
    return False


def bloqueo_encaje_cul01_dedicado(layouts: dict | None = None) -> dict:
    """Registra por qué 9, 21 y 20 centros de CUL-01 no encajan limpios en I ni en U.

    Lee las bahías publicadas y no las modifica. No sustituye el programa de 48
    centros ni cierra un recorrido de traspaso entre amarres.
    """
    if layouts is None:
        layouts = build_layout_geometries()
    modulo = STATION_SPECS["CUL-01"]["modulo_m"][0]
    assert modulo == STATION_SPECS["CUL-01"]["modulo_m"][1] == 8.0
    por_fila = 2
    centros = 9 + 21 + 20

    def bahias(layout_id: str) -> list[dict]:
        return [e for e in layouts[layout_id]["elementos"] if e["id"].startswith("CUL-01")]

    def pasillo(layout_id: str, bid: str) -> dict:
        return next(e for e in layouts[layout_id]["elementos"] if e["id"] == bid)

    i_bays = bahias("I")
    assert [b["id"] for b in i_bays] == [f"CUL-01{letra}" for letra in "ABCDEF"]
    unidades_i = sum(b["unidades_subbloque"] for b in i_bays)
    assert unidades_i == 48
    assert all(b["ancho_m"] == 16.0 and b["alto_m"] == 32.0 and b["unidades_subbloque"] == 8 for b in i_bays)
    sur_i = [b for b in i_bays if b["id"] in ("CUL-01A", "CUL-01B")]
    norte_i = [b for b in i_bays if b["id"] in ("CUL-01C", "CUL-01D", "CUL-01E", "CUL-01F")]
    trunk_i = pasillo("I", "TRUNK-AL-C")
    sep_i = pasillo("I", "TRUNK-SEP-FE")
    holgura_sur_i = round(trunk_i["y_m"] - max(b["y_m"] + b["alto_m"] for b in sur_i), 1)
    holgura_norte_i = round(sep_i["y_m"] - max(b["y_m"] + b["alto_m"] for b in norte_i), 1)
    assert holgura_sur_i == 0.5 and holgura_norte_i == 3.5
    assert holgura_sur_i < modulo and holgura_norte_i < modulo

    u_bays = {b["id"]: b for b in bahias("U")}
    assert set(u_bays) == {"CUL-01A", "CUL-01B", "CUL-01C", "CUL-01D", "CUL-01E"}
    assert sum(b["unidades_subbloque"] for b in u_bays.values()) == 48
    trunk_u = pasillo("U", "TRUNK-S-E")
    sep_u = pasillo("U", "TRUNK-SEP-FE")
    suelo_norte = round(trunk_u["y_m"] + trunk_u["alto_m"], 1)
    envolvente = round(sep_u["y_m"] - suelo_norte, 1)
    assert suelo_norte == 42.5 and envolvente == 65.5
    max_norte = int(envolvente // modulo) * por_fila
    assert max_norte == 16
    holgura_sur_u = round(
        trunk_u["y_m"] - max(u_bays[i]["y_m"] + u_bays[i]["alto_m"] for i in ("CUL-01A", "CUL-01B")),
        1,
    )
    assert holgura_sur_u == 0.5 and holgura_sur_u < modulo
    max_por_bahia = {"A": 8, "B": 8, "C": max_norte, "D": max_norte, "E": max_norte}
    assert max(max_por_bahia.values()) < 20

    ids = list(u_bays)
    pares = [
        (ids[i], ids[j])
        for i in range(len(ids))
        for j in range(i + 1, len(ids))
        if _rects_share_edge(u_bays[ids[i]], u_bays[ids[j]])
    ]
    assert pares == []
    b, c = u_bays["CUL-01B"], u_bays["CUL-01C"]
    assert b["x_m"] == c["x_m"] and b["ancho_m"] == c["ancho_m"]
    separacion_bc = round(c["y_m"] - (b["y_m"] + b["alto_m"]), 1)
    assert separacion_bc == round(trunk_u["alto_m"] + holgura_sur_u, 1)

    d_corto = {**u_bays["CUL-01D"], "alto_m": 10 / por_fila * modulo}
    e_largo = {**u_bays["CUL-01E"], "alto_m": 14 / por_fila * modulo}
    assert d_corto["alto_m"] == 40.0 and e_largo["alto_m"] == 56.0
    assert e_largo["alto_m"] <= envolvente
    assert not _rects_share_edge(u_bays["CUL-01A"], e_largo)

    bahia_del_9 = ((9 + por_fila - 1) // por_fila) * por_fila
    assert bahia_del_9 == 10 and bahia_del_9 > 9
    assert (centros + (bahia_del_9 - 9)) % por_fila == 1

    return {
        "estado": "bloqueo_encaje_dedicado_50",
        "programa_publicado_centros": unidades_i,
        "centros_dedicados": {"CUL-BRUTO": 9, "CUL-A": 21, "CUL-CIERRES": 20},
        "I": {
            "cabe_limpio": False,
            "modulos_publicados": unidades_i,
            "deficit_modulos": centros - unidades_i,
            "deficit_m2": (centros - unidades_i) * modulo * modulo,
            "holgura_norte_fila_sur_m": holgura_sur_i,
            "holgura_norte_fila_norte_m": holgura_norte_i,
            "fila_8_m_cabe": False,
        },
        "U": {
            "cabe_limpio": False,
            "modulos_publicados": 48,
            "max_modulos_bahia": max_por_bahia,
            "reparto_bahias": "1+2+2",
            "pares_con_arista": pares,
            "B_y_C_misma_columna": True,
            "separacion_B_C_m": separacion_bc,
            "separador_B_C": "TRUNK-S-E",
            "ejemplo_D10_E14_A_y_E_comparten_arista": False,
            "cincuenta_sin_hueco_con_un_amarre_por_bahia": False,
            "cincuenta_sin_hueco_exige_mezclar_amarre_en_bahia": True,
        },
        "distancias": {
            "mision_unica": False,
            "ancho_ramal_m": 4.2,
            "ancho_ramal_es_la_mision": False,
            "eje_0_m_es_artefacto": True,
            "recorrido_cerrado": False,
        },
        "tiempos": {
            "mision_60_s_en_tramos_de_15_s": "hipotesis_del_repositorio",
            "retorno_vacias": "sin_tiempo_ni_numero_de_cunas",
        },
    }


def _build_program_dedicado_50(base_program: dict) -> dict:
    """Construye el programa espacial derivado para 50 centros dedicados (9+21+20), esperas y base."""
    program = deepcopy(base_program)
    puestos_nuevos = []
    for item in program["puestos_base"]:
        if item["id"] == "CUL-01":
            for gid, nombre, uds in (
                ("CUL-01-BRUTO", "Centros dedicados CUL-BRUTO (CUL-01.1)", 9),
                ("CUL-01-A", "Centros dedicados CUL-A (CUL-01.2/.3/.4)", 21),
                ("CUL-01-CIERRES", "Centros dedicados CUL-CIERRES (CUL-01.5G/.5C)", 20),
            ):
                puestos_nuevos.append(
                    {
                        **item,
                        "id": gid,
                        "nombre": nombre,
                        "unidades": uds,
                        "superficie_total_m2": round(uds * 64.0, 2),
                    }
                )
        else:
            puestos_nuevos.append(item)

    program["puestos_base"] = puestos_nuevos
    program["total_unidades_base"] = sum(p["unidades"] for p in puestos_nuevos)
    program["recuento_aluminio_common"] = sum(
        p["unidades"]
        for p in puestos_nuevos
        if p["familia"] in {"comun_aluminio", "culata", "tapa"}
    )
    program["superficie_produccion_base_m2"] = round(
        sum(p["superficie_total_m2"] for p in puestos_nuevos), 2
    )
    program["superficie_produccion_con_op95_m2"] = round(
        program["superficie_produccion_base_m2"] + OP95_SPEC["superficie_m2"], 2
    )

    for bid, desc in (
        ("ESP-CUL-B-OUT", "Espera salida CUL-BRUTO (3+1 plazas = 4,80 m² netos en reserva 6×4 m)"),
        ("ESP-CUL-A-IN", "Espera entrada CUL-A (3+1 plazas = 4,80 m² netos en reserva 6×4 m)"),
        ("ESP-CUL-A-OUT", "Espera salida CUL-A (3+1 plazas = 4,80 m² netos en reserva 6×4 m)"),
        ("ESP-CUL-C-IN", "Espera entrada CUL-CIERRES (3+1 plazas = 4,80 m² netos en reserva 6×4 m)"),
    ):
        program["buffers_wip"].append(
            {
                "id": bid,
                "familia": "culata",
                "dimensiones_m": [6.0, 4.0],
                "superficie_m2": 24.0,
                "ubicacion_funcional": desc,
                "estado_evidencia": "hipotesis_de_diseno",
            }
        )

    program["apoyos"].append(
        {
            "id": "BASE-MAN-CUL",
            "nombre": "Base de manutención y retorno de cunas de CUL-01",
            "superficie_m2": 24.0,
            "estado_evidencia": "hipotesis_de_diseno",
            "nota": "Estacionamiento/carga de 1–2 medios de manutención de CUL-01 y reserva de cunas vacías.",
        }
    )

    program["superficie_buffers_wip_m2"] = round(
        sum(w["superficie_m2"] for w in program["buffers_wip"]), 2
    )
    program["superficie_apoyos_m2"] = round(
        sum(a["superficie_m2"] for a in program["apoyos"]), 2
    )
    neto_pb = round(
        program["superficie_produccion_con_op95_m2"]
        + program["superficie_almacenes_m2"]
        + program["superficie_operaciones_logisticas_m2"]
        + program["superficie_buffers_wip_m2"]
        + program["superficie_cuarentenas_m2"]
        + program["superficie_apoyos_m2"],
        2,
    )
    program["superficie_funcional_neta_total_m2"] = neto_pb
    program["superficie_funcional_construida_total_m2"] = round(
        neto_pb + program["superficie_plantas_elevadas_sup08_m2"], 2
    )
    return program


def _build_layout_I_50(base_layout_I: dict) -> dict:
    """Construye I-50 (234×125 m) con 9+21+20 centros dedicados sin mezclar bahías."""
    keep_unchanged = {
        "ALM-ENT",
        "SUP-01-07-OP-IN",
        "TRUNK-W-HOR",
        "REC-AL",
        "Q-REC-AL",
        "TRUNK-S-AL",
        "BR-AL1S",
        "BR-AL2S",
        "TAP-01",
        "BR-AL3S",
        "Q-TAP",
        "TAP-04",
        "TAP-03",
        "WIP-TAP-1",
        "TAP-02",
        "TRUNK-AL-C",
        "PED-PROD-W",
        "PED-SUP-N",
        "SUP-08-PB",
        "SUP-08-COM",
        "SUP-08-OFF",
        "PED-SUP-E",
        "TRUNK-E-INT",
        "ALM-PT",
        "IF-MONTAJE",
        "SUP-01-07-OP-OUT",
        "TRUNK-E",
    }
    items = [deepcopy(e) for e in base_layout_I["elementos"] if e["id"] in keep_unchanged]
    items += [
        _block("TRUNK-W-REC", "aisle", 12.0, 57.9, 5.0, 55.1, "none", "vehiculos", label="Troncal Recepción O (5,0 m)"),
        _block("TRUNK-W-INT", "aisle", 51.8, 0.0, 5.0, 82.5, "none", "vehiculos", label="Troncal Interior O (5,0 m)"),
        _block("BR-AL1N", "aisle", 72.8, 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 1N (4,2 m)"),
        _block("BR-AL2N", "aisle", 93.0, 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 2N (4,2 m)"),
        _block("BR-AL3N", "aisle", 113.2, 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 3N (4,2 m)"),
        _block("BR-AL4", "aisle", 133.4, 42.5, 4.2, 40.0, "none", "vehiculos", label="Ramal Al 4 (4,2 m)"),
        _block("CUL-BRUTO-C1", "prod", 56.8, 50.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01-BRUTO", "CUL-BRUTO C1 (8 uds)", 8),
        _block("CUL-BRUTO-C2", "prod", 56.8, 42.5, 8.0, 8.0, "any1", "aluminio", "CUL-01-BRUTO", "CUL-BRUTO C2 (1 ud)", 1),
        _block("ESP-CUL-B-OUT", "wip", 65.8, 42.5, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-B-OUT (3+1)"),
        _block("CUL-A-A", "prod", 56.8, 5.0, 16.0, 32.0, "both_EW", "aluminio", "CUL-01-A", "CUL-A A (8 uds)", 8),
        _block("CUL-A-B", "prod", 77.0, 5.0, 16.0, 24.0, "both_EW", "aluminio", "CUL-01-A", "CUL-A B (6 uds)", 6),
        _block("BASE-MAN-CUL", "support", 89.0, 29.5, 4.0, 6.0, "any1", "aluminio", label="BASE-MAN-CUL"),
        _block("CUL-A-D1", "prod", 77.0, 58.5, 16.0, 24.0, "both_EW", "aluminio", "CUL-01-A", "CUL-A D1 (6 uds)", 6),
        _block("CUL-A-D2", "prod", 77.0, 50.5, 8.0, 8.0, "any1", "aluminio", "CUL-01-A", "CUL-A D2 (1 ud)", 1),
        _block("ESP-CUL-A-IN", "wip", 78.0, 42.5, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-A-IN (3+1)"),
        _block("ESP-CUL-A-OUT", "wip", 86.0, 42.5, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-A-OUT (3+1)"),
        _block("CUL-CIERRES-E1", "prod", 97.2, 50.5, 16.0, 32.0, "both_EW", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES E1 (8 uds)", 8),
        _block("CUL-CIERRES-E2", "prod", 105.2, 42.5, 8.0, 8.0, "any1", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES E2 (1 ud)", 1),
        _block("ESP-CUL-C-IN", "wip", 98.2, 42.5, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-C-IN (3+1)"),
        _block("CUL-CIERRES-F", "prod", 117.4, 42.5, 16.0, 40.0, "both_EW", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES F (10 uds)", 10),
        _block("CUL-CIERRES-G", "prod", 137.6, 42.5, 8.0, 8.0, "any1", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES G (1 ud)", 1),
        _block("WIP-CUL-1", "wip", 137.6, 70.5, 4.0, 12.0, "any1", "aluminio", label="WIP-CUL-1"),
        _block("CUL-02", "prod", 137.6, 51.5, 4.0, 18.0, "any1", "aluminio", label="CUL-02 (6 uds)"),
        _block("Q-CUL", "quarantine", 142.0, 75.0, 4.0, 7.5, "any1", "aluminio", label="Q-CUL"),
        _block("CUL-03", "prod", 146.5, 47.5, 7.0, 35.0, "any1", "aluminio", label="CUL-03 (5 uds)"),
        _block("CUL-04", "prod", 154.1, 61.5, 8.0, 21.0, "any1", "aluminio", label="CUL-04 (12 uds)"),
        _block("PED-N-AL", "aisle", 162.1, 42.5, 1.5, 40.0, "none", "peaton", label="Paso Peatonal Al-N"),
    ]
    shifted_ids = {
        "TRUNK-SEP-FE",
        "Q-REC-FE",
        "WIP-CIG-1",
        "OP-10",
        "OP-20",
        "OP-30-50",
        "OP-70",
        "WIP-CIG-2A",
        "OP-80",
        "WIP-CIG-2B",
        "OP-130",
        "OP-140",
        "Q-CIG-FIN",
        "BR-CIG",
        "OP-90",
        "OP-100",
        "OP-60-110",
        "WIP-CIG-3",
        "OP-120",
        "Q-CIG-120",
        "PED-N-CIG1",
        "PED-N-CIG2",
    }
    for e in base_layout_I["elementos"]:
        if e["id"] in shifted_ids:
            ne = deepcopy(e)
            ne["y_m"] = round(ne["y_m"] + 4.5, 3)
            items.append(ne)
    items += [
        _block("TRUNK-N-E", "aisle", 17.0, 107.7, 146.6, 5.3, "none", "vehiculos", label="Troncal Norte-Fe (5,3 m)"),
        _block("OP-95", "cond", 20.0, 113.0, 6.5, 6.5, "any1", "condicional", label="OP-95 (Reserva)"),
        _block("Q-CIG-90", "quarantine", 36.0, 113.0, 4.0, 2.0, "any1", "acero", label="Q-CIG-90"),
        _block("SUP-05-06", "support", 42.0, 113.0, 45.0, 12.0, "any1", "residuos", label="SUP-05-06 Residuos/Salas"),
        _block("SUP-04", "support", 92.0, 113.0, 30.0, 12.0, "any1", "apoyo", label="SUP-04 Utillajes/Mant."),
        _block("SUP-03", "support", 128.0, 113.0, 20.0, 12.0, "any1", "calidad", label="SUP-03 Metrología (Cond.)"),
        _block("PED-N-CIG3", "aisle", 162.1, 113.0, 1.5, 12.0, "none", "peaton", label="Paso Peatonal Fe-N"),
    ]
    return {
        **deepcopy(base_layout_I),
        "id": "I-50",
        "nombre": "Implantación I-50 (9+21+20 dedicados de CUL-01 en 234×125 m)",
        "elementos": items,
    }


def _build_layout_U_50(base_layout_U: dict) -> dict:
    """Construye U-50 (195×150 m) reorientando solo el bloque CUL-01 a bandas horizontales."""
    drop_ids = {"CUL-01A", "CUL-01B", "CUL-01C", "CUL-01D", "CUL-01E", "BR-U2N", "BR-U3"}
    items = [deepcopy(e) for e in base_layout_U["elementos"] if e["id"] not in drop_ids]
    items += [
        _block("BR-U-H0", "aisle", 132.6, 55.4, 56.4, 4.2, "none", "vehiculos", label="Ramal U-H0 (4,2 m)"),
        _block("BR-U-H1", "aisle", 132.6, 75.6, 56.4, 4.2, "none", "vehiculos", label="Ramal U-H1 (4,2 m)"),
        _block("BR-U-H2", "aisle", 132.6, 87.8, 56.4, 4.2, "none", "vehiculos", label="Ramal U-H2 (4,2 m)"),
        _block("CUL-BRUTO-A", "prod", 112.4, 5.0, 16.0, 16.0, "both_EW", "aluminio", "CUL-01-BRUTO", "CUL-BRUTO A (4 uds)", 4),
        _block("CUL-BRUTO-B1", "prod", 132.6, 5.0, 16.0, 16.0, "both_EW", "aluminio", "CUL-01-BRUTO", "CUL-BRUTO B1 (4 uds)", 4),
        _block("CUL-BRUTO-B2", "prod", 132.6, 21.0, 8.0, 8.0, "any1", "aluminio", "CUL-01-BRUTO", "CUL-BRUTO B2 (1 ud)", 1),
        _block("ESP-CUL-B-OUT", "wip", 134.6, 33.5, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-B-OUT (3+1)"),
        _block("CUL-A-S", "prod", 132.6, 42.5, 56.0, 8.0, "any1", "aluminio", "CUL-01-A", "CUL-A Sur (7 uds)", 7),
        _block("ESP-CUL-A-IN", "wip", 134.6, 51.4, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-A-IN (3+1)"),
        _block("BASE-MAN-CUL", "support", 146.6, 51.4, 6.0, 4.0, "any1", "aluminio", label="BASE-MAN-CUL"),
        _block("ESP-CUL-A-OUT", "wip", 178.6, 51.4, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-A-OUT (3+1)"),
        _block("CUL-A-N", "prod", 132.6, 59.6, 56.0, 16.0, "both_NS", "aluminio", "CUL-01-A", "CUL-A Norte (14 uds)", 14),
        _block("CUL-CIERRES-S", "prod", 132.6, 79.8, 48.0, 8.0, "any1", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES Sur (6 uds)", 6),
        _block("ESP-CUL-C-IN", "wip", 181.6, 79.8, 6.0, 4.0, "any1", "aluminio", label="ESP-CUL-C-IN (3+1)"),
        _block("CUL-CIERRES-N", "prod", 132.6, 92.0, 56.0, 16.0, "both_NS", "aluminio", "CUL-01-CIERRES", "CUL-CIERRES Norte (14 uds)", 14),
    ]
    return {
        **deepcopy(base_layout_U),
        "id": "U-50",
        "nombre": "Implantación U-50 (9+21+20 dedicados de CUL-01 en 195×150 m)",
        "elementos": items,
    }


def _single_aisle_width(layout: dict, block_id: str) -> float:
    """Devuelve el ancho del único pasillo vehicular que toca un bloque de espera o base."""
    b = next(e for e in layout["elementos"] if e["id"] == block_id)
    veh_aisles = [a for a in layout["elementos"] if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19]
    widths = []
    for a in veh_aisles:
        ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
        tx = min(b["x_m"] + b["ancho_m"], ax + aw) - max(b["x_m"], ax)
        ty = min(b["y_m"] + b["alto_m"], ay + ah) - max(b["y_m"], ay)
        touch_lr = (abs(ax + aw - b["x_m"]) < 0.1 or abs(ax - (b["x_m"] + b["ancho_m"])) < 0.1) and ty > 0.5
        touch_tb = (abs(ay + ah - b["y_m"]) < 0.1 or abs(ay - (b["y_m"] + b["alto_m"])) < 0.1) and tx > 0.5
        if touch_lr or touch_tb:
            widths.append(min(aw, ah))
    assert len(widths) == 1, f"{layout['id']} {block_id} toca {len(widths)} pasillos: {widths}"
    return widths[0]


def _evaluar_acopio_local_8x8(layout: dict) -> dict:
    """Mide distancias mínimas, medias y máximas por pasillo desde módulos 8×8 m a cada espera."""
    slot_lay = deepcopy(layout)
    slot_lay["elementos"] = [e for e in slot_lay["elementos"] if not e["canonical_id"].startswith("CUL-01-")]
    slot_ids: dict[str, list[str]] = {}
    for cid in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"):
        grupo_slots = []
        for e in layout["elementos"]:
            if e["canonical_id"] != cid:
                continue
            nx = round(e["ancho_m"] / 8.0)
            ny = round(e["alto_m"] / 8.0)
            assert nx * ny == e["unidades_subbloque"]
            for ix in range(nx):
                for iy in range(ny):
                    sid = f"{e['id']}_{ix}_{iy}"
                    grupo_slots.append(
                        _block(
                            sid,
                            "prod",
                            e["x_m"] + ix * 8.0,
                            e["y_m"] + iy * 8.0,
                            8.0,
                            8.0,
                            "any1",
                            "aluminio",
                            sid,
                            sid,
                            1,
                        )
                    )
        slot_lay["elementos"].extend(grupo_slots)
        slot_ids[cid] = [s["id"] for s in grupo_slots]

    snet = build_aisle_graph_and_distances(slot_lay)
    sd = snet["distancia_fn"]
    tramos = {}
    for etiqueta, cid, esp in (
        ("CUL-BRUTO_a_ESP-CUL-B-OUT", "CUL-01-BRUTO", "ESP-CUL-B-OUT"),
        ("ESP-CUL-A-IN_a_CUL-A", "CUL-01-A", "ESP-CUL-A-IN"),
        ("CUL-A_a_ESP-CUL-A-OUT", "CUL-01-A", "ESP-CUL-A-OUT"),
        ("ESP-CUL-C-IN_a_CUL-CIERRES", "CUL-01-CIERRES", "ESP-CUL-C-IN"),
    ):
        dists = [sd(sid, esp) for sid in slot_ids[cid]]
        tramos[etiqueta] = {
            "n_maquinas": len(dists),
            "min_m": _r2(min(dists)),
            "media_m": _r2(sum(dists) / len(dists)),
            "max_m": _r2(max(dists)),
        }
    return tramos


def _analizar_variante_50(layout: dict, program50: dict, ref_det: dict) -> dict:
    """Valida layout 50, calcula recorridos, sensibilidad paramétrica, DES cerrado y acopio 8×8."""
    res_val = validate_layout(layout, program50)
    net = build_aisle_graph_and_distances(layout)
    d = net["distancia_fn"]

    # Ningún par de bloques CUL-01 de distinto amarre comparte arista física ni hay mezcla en bahías
    cul_blocks = [e for e in layout["elementos"] if e["canonical_id"].startswith("CUL-01-")]
    assert sum(b["unidades_subbloque"] for b in cul_blocks) == 50
    for i, a in enumerate(cul_blocks):
        for b in cul_blocks[i + 1 :]:
            if a["canonical_id"] != b["canonical_id"]:
                assert not _rects_share_edge(a, b), f"{layout['id']} mezcla {a['id']} y {b['id']}"

    al = [e for e in layout["elementos"] if e["corriente"] == "aluminio"]
    fe = [e for e in layout["elementos"] if e["corriente"] == "acero"]
    sep_al_fe = _r2(min(e["y_m"] for e in fe) - max(e["y_m"] + e["alto_m"] for e in al))
    assert sep_al_fe == 5.0, f"{layout['id']} sep Al/Fe={sep_al_fe} != 5.0"

    staging_ids = ("BASE-MAN-CUL", "ESP-CUL-B-OUT", "ESP-CUL-A-IN", "ESP-CUL-A-OUT", "ESP-CUL-C-IN")
    anchos = {bid: _single_aisle_width(layout, bid) for bid in staging_ids}

    def medicion(orig: str, dst: str) -> tuple[float, float]:
        eje = d(orig, dst)
        borde = _r2(eje + anchos[orig] / 2.0 + anchos[dst] / 2.0)
        assert eje > 0.0 and borde > eje
        return eje, borde

    enlaces_spec = (
        ("L1_BRUTO_A", "ESP-CUL-B-OUT", "ESP-CUL-A-IN"),
        ("L2_A_CIERRES", "ESP-CUL-A-OUT", "ESP-CUL-C-IN"),
    )
    distancias = {}
    for key, orig, dst in enlaces_spec:
        acc_e, acc_b = medicion("BASE-MAN-CUL", orig)
        ida_e, ida_b = medicion(orig, dst)
        ret_e, ret_b = medicion(dst, "BASE-MAN-CUL")
        vac_e, vac_b = medicion(dst, orig)
        distancias[key] = {
            "origen": orig,
            "destino": dst,
            "ancho_pasillo_origen_m": anchos[orig],
            "ancho_pasillo_destino_m": anchos[dst],
            "eje_m": {
                "acceso": acc_e,
                "ida": ida_e,
                "retorno_base": ret_e,
                "retorno_vacia": vac_e,
                "ciclo_simple": _r2(acc_e + ida_e + ret_e),
                "ciclo_acoplado_vacia": _r2(acc_e + ida_e + vac_e + acc_e),
            },
            "borde_a_borde_m": {
                "acceso": acc_b,
                "ida": ida_b,
                "retorno_base": ret_b,
                "retorno_vacia": vac_b,
                "ciclo_simple": _r2(acc_b + ida_b + ret_b),
                "ciclo_acoplado_vacia": _r2(acc_b + ida_b + vac_b + acc_b),
            },
        }

    distancias["flujos_externos_m"] = {
        "L-04_ALM_ENT_a_CUL_BRUTO": d("ALM-ENT", "CUL-01-BRUTO"),
        "C-01_CUL_CIERRES_a_WIP_CUL_1": d("CUL-01-CIERRES", "WIP-CUL-1"),
        "QT-02_CUL_04_a_Q_CUL": d("CUL-04", "Q-CUL"),
        "QT-05A_OP_90_a_Q_CIG_90": d("OP-90", "Q-CIG-90"),
        "QT-05B_OP_120_a_Q_CIG_120": d("OP-120", "Q-CIG-120"),
        "QT-05C_OP_140_a_Q_CIG_FIN": d("OP-140", "Q-CIG-FIN"),
    }

    viajes_anuales = ceil(303461 / 4)  # 75.866 misiones/año/enlace
    apertura_h = 5640.0
    takt_f10_s = round(apertura_h * 3600.0 / viajes_anuales, 3)
    takt_f085_s = round(4.0 * (apertura_h * 3600.0 * 0.85 / 303461.0), 3)
    man = {"recogida_llena": 15.0, "entrega_llena": 15.0, "recogida_vacia": 10.0, "deposito_vacia": 10.0}

    sensibilidad_tiempos = []
    des_por_vel = {}
    for v in (1.0, 1.5, 2.0):
        m_simple = {}
        m_acopl = {}
        t_full_arg = []
        t_vac_arg = []
        for key, _, _ in enlaces_spec:
            b = distancias[key]["borde_a_borde_m"]
            t_toma = round(b["acceso"] / v + man["recogida_llena"], 2)
            t_ent = round(t_toma + b["ida"] / v + man["entrega_llena"], 2)
            t_v_sim = round(t_ent + b["retorno_base"] / v, 2)
            t_v_aco = round(
                t_ent
                + man["recogida_vacia"]
                + b["retorno_vacia"] / v
                + man["deposito_vacia"]
                + b["acceso"] / v,
                2,
            )
            m_simple[key] = {
                "t_toma_s": t_toma,
                "t_entrega_s": t_ent,
                "t_vuelta_s": t_v_sim,
                "ocupacion_enlace_f085_pct": _r2(100.0 * t_v_sim / takt_f085_s),
            }
            m_acopl[key] = {
                "t_toma_s": t_toma,
                "t_entrega_s": t_ent,
                "t_vuelta_s": t_v_aco,
                "ocupacion_enlace_f085_pct": _r2(100.0 * t_v_aco / takt_f085_s),
            }
            t_full_arg.append((t_toma, t_ent))
            t_vac_arg.append(
                (
                    man["recogida_vacia"],
                    b["retorno_vacia"] / v,
                    man["deposito_vacia"],
                    b["acceso"] / v,
                    b["retorno_base"] / v,
                )
            )
        des_por_vel[v] = (tuple(t_full_arg), tuple(t_vac_arg))

        for modo_tag, m_dict in (("simple", m_simple), ("retorno_acoplado_vacia", m_acopl)):
            sum_s = round(sum(m["t_vuelta_s"] for m in m_dict.values()), 2)
            horas = _r2(viajes_anuales * sum_s / 3600.0)
            sensibilidad_tiempos.append(
                {
                    "velocidad_m_s": v,
                    "modo": modo_tag,
                    "enlaces": m_dict,
                    "suma_dos_enlaces_s": sum_s,
                    "horas_anuales_conductor": horas,
                    "ocupacion_1_par_apertura_pct": _r2(100.0 * horas / apertura_h),
                    "ocupacion_1_par_f085_pct": _r2(100.0 * horas / (apertura_h * 0.85)),
                    "pares_necesarios_f085": 1 if sum_s <= takt_f085_s else 2,
                }
            )

    sum_sim_m = sum(distancias[k]["borde_a_borde_m"]["ciclo_simple"] for k, _, _ in enlaces_spec)
    sum_aco_m = sum(distancias[k]["borde_a_borde_m"]["ciclo_acoplado_vacia"] for k, _, _ in enlaces_spec)
    man_simple_s = 2.0 * (man["recogida_llena"] + man["entrega_llena"])
    man_acopl_s = 2.0 * (
        man["recogida_llena"] + man["entrega_llena"] + man["recogida_vacia"] + man["deposito_vacia"]
    )
    v_min_simple_raw = sum_sim_m / (takt_f085_s - man_simple_s)
    v_min_acopl_raw = sum_aco_m / (takt_f085_s - man_acopl_s)
    v_min_simple = _r2_ceil(v_min_simple_raw)
    v_min_acopl = _r2_ceil(v_min_acopl_raw)
    assert sum_sim_m / v_min_simple + man_simple_s <= takt_f085_s
    assert sum_aco_m / v_min_acopl + man_acopl_s <= takt_f085_s

    # Verificación DES con cunas cerradas sobre ventana [1000, 8000) de 9000 entradas
    verificacion_des = []
    for v in (1.0, 1.5):
        tf, tv = des_por_vel[v]
        for centros in ((9, 20, 20), (9, 21, 20)):
            for n_cunas in (3, 4, 8):
                r = cfc.simular_cunas_cerradas(
                    ref_det,
                    centros,
                    9000,
                    3,
                    n_cunas,
                    tf,
                    tv,
                    plazas_vacias_extremo=1,
                    compartido=False,
                    ventana=(1000, 8000),
                    comprobar=True,
                )
                verificacion_des.append(
                    {
                        "velocidad_m_s": v,
                        "parque": sum(centros),
                        "centros": list(centros),
                        "pares_medio_conductor": 2,
                        "compartido": False,
                        "plazas_por_extremo": 3,
                        "plazas_vacias_extremo": 1,
                        "cunas_por_enlace": n_cunas,
                        "cunas_totales_dos_enlaces": 2 * n_cunas,
                        "salidas": r["salidas"],
                        "variacion_wip": r["variacion_wip"],
                        "bloqueo_s_por_entrada": [_r2(x / 7000.0) for x in r["bloqueo_s"]],
                        "viajes_vacia_acoplado": list(r["viajes_vacia_acoplado"]),
                        "viajes_vacia_independiente": list(r["viajes_vacia_independiente"]),
                        "viajes_vacia_independiente_ventana": list(r["viajes_vacia_independiente_ventana"]),
                        "viajes_reserva_base": list(r["viajes_reserva_base"]),
                        "pico_orig_plazas": list(r["pico_orig_plazas"]),
                        "pico_orig_total": list(r["pico_orig_total"]),
                        "pico_dest_plazas": list(r["pico_dest_plazas"]),
                        "pico_dest_total": list(r["pico_dest_total"]),
                        "pico_dest_vacias": list(r["pico_dest_vacias"]),
                        "pico_base_vacias": list(r["pico_base_vacias"]),
                    }
                )
    if layout["id"] == "I-50":
        for v in (1.5, 2.0):
            tf, tv = des_por_vel[v]
            for centros in ((9, 20, 20), (9, 21, 20)):
                r = cfc.simular_cunas_cerradas(
                    ref_det,
                    centros,
                    9000,
                    3,
                    8,
                    tf,
                    tv,
                    plazas_vacias_extremo=1,
                    compartido=True,
                    ventana=(1000, 8000),
                    comprobar=True,
                )
                verificacion_des.append(
                    {
                        "velocidad_m_s": v,
                        "parque": sum(centros),
                        "centros": list(centros),
                        "pares_medio_conductor": 1,
                        "compartido": True,
                        "plazas_por_extremo": 3,
                        "plazas_vacias_extremo": 1,
                        "cunas_por_enlace": 8,
                        "cunas_totales_dos_enlaces": 16,
                        "salidas": r["salidas"],
                        "variacion_wip": r["variacion_wip"],
                        "bloqueo_s_por_entrada": [_r2(x / 7000.0) for x in r["bloqueo_s"]],
                        "viajes_vacia_acoplado": list(r["viajes_vacia_acoplado"]),
                        "viajes_vacia_independiente": list(r["viajes_vacia_independiente"]),
                        "viajes_vacia_independiente_ventana": list(r["viajes_vacia_independiente_ventana"]),
                        "viajes_reserva_base": list(r["viajes_reserva_base"]),
                        "pico_orig_plazas": list(r["pico_orig_plazas"]),
                        "pico_orig_total": list(r["pico_orig_total"]),
                        "pico_dest_plazas": list(r["pico_dest_plazas"]),
                        "pico_dest_total": list(r["pico_dest_total"]),
                        "pico_dest_vacias": list(r["pico_dest_vacias"]),
                        "pico_base_vacias": list(r["pico_base_vacias"]),
                    }
                )

    acopio_local = _evaluar_acopio_local_8x8(layout)
    resumen_superficies = {
        **res_val,
        "nodos_grafo_pasillos": net["nodos_grafo"],
        "nodos_hoja_grafo_ejes": net["nodos_hoja_grafo_ejes"],
        "ramales_maquina_sin_hojas_en_grafo_ejes": net["ramales_maquina_sin_hojas_en_grafo_ejes"],
        "puertas_transferencia_directa_almacen_playa": net["puertas_transferencia_directa_almacen_playa"],
        "separacion_al_fe_m": sep_al_fe,
    }
    return {
        "layout": {**layout, "resumen_superficies": resumen_superficies},
        "distancias_traspaso": distancias,
        "sensibilidad_tiempos": {
            "estado_evidencia": "hipotesis_parametrica_estudio",
            "maniobras_s": man,
            "takt_4_piezas_f10_s": takt_f10_s,
            "takt_4_piezas_f085_s": takt_f085_s,
            "v_min_1_par_simple_f085_exacto_m_s": round(v_min_simple_raw, 4),
            "v_min_1_par_simple_f085_m_s": v_min_simple,
            "v_min_1_par_acoplado_f085_exacto_m_s": round(v_min_acopl_raw, 4),
            "v_min_1_par_acoplado_f085_m_s": v_min_acopl,
            "casos": sensibilidad_tiempos,
        },
        "verificacion_cunas_cerradas_des": verificacion_des,
        "acopio_local_8x8_m": acopio_local,
    }


def resolver_encaje_cul01_dedicado_50(base_program: dict, base_layouts: dict) -> dict:
    """Traza y verifica I-50 y U-50 (9+21+20 dedicados de CUL-01) sin alterar el programa de 48."""
    program50 = _build_program_dedicado_50(base_program)
    ref_det = det.construir_referencia()
    lay_i50 = _build_layout_I_50(base_layouts["I"])
    lay_u50 = _build_layout_U_50(base_layouts["U"])

    ana_i50 = _analizar_variante_50(lay_i50, program50, ref_det)
    ana_u50 = _analizar_variante_50(lay_u50, program50, ref_det)

    # Cruces actualizados en I-50 tras desplazar TRUNK-SEP-FE / CIG +4,5 m al Norte y cerrar PED-N-AL
    cruces_i_base = deepcopy(catalog_crossings()["cruces_I"])
    ajustes_i50 = {
        "CR-I-03": {"ubicacion_m": [137.6, 85.0]},
        "CR-I-04": {
            "flujos": [
                "Peatones PED-SUP-N / PED-SUP-E -> PED-N-AL",
                "Tráfico vehicular en extremo Este de TRUNK-AL-C (5,0 m)",
            ]
        },
        "CR-I-05": {"ubicacion_m": [91.0, 97.6]},
        "CR-I-06": {
            "ubicacion_m": [162.85, 85.0],
            "flujos": [
                "Peatones PED-N-AL -> PED-N-CIG1",
                "Desembocadura Este de TRUNK-SEP-FE (5,0 m)",
            ],
        },
        "CR-I-07": {
            "ubicacion_m": [162.85, 110.35],
            "flujos": [
                "Peatones PED-N-CIG2 -> PED-N-CIG3",
                "Desembocadura Este de TRUNK-N-E (5,3 m)",
            ],
            "tratamiento": "Paso peatonal protegido en encuentro PED-N-CIG / TRUNK-N-E (5,3 m) con barrera de retención y control visual en giro.",
        },
    }
    for cr in cruces_i_base:
        if cr["id"] in ajustes_i50:
            cr.update(ajustes_i50[cr["id"]])
    cruces_i_base.append(
        {
            "id": "CR-I-08",
            "ubicacion_m": [162.85, 97.6],
            "flujos": [
                "Peatones PED-N-CIG1 -> PED-N-CIG2",
                "Extremo Este de ramal BR-CIG (4,2 m)",
            ],
            "tratamiento": "Paso peatonal protegido sobre extremo Este de BR-CIG (4,2 m) con balizamiento y prioridad peatonal (RD 486/1997).",
        }
    )

    return {
        "estado": "variante_dedicada_50_verificada_sin_sustituir_48",
        "conserva_programa_publicado_48": True,
        "compatibilidad_49_subconjunto": (
            "El reparto de comparación 49 (9+20+20) comparte exactamente los mismos pasillos y esperas: "
            "en I-50 basta retirar CUL-A-D2 (1 ud, 8×8 m) y en U-50 basta acortar CUL-A-S de 7 a 6 uds (48×8 m)."
        ),
        "programa_espacial_variante_50": {
            "total_unidades_base": program50["total_unidades_base"],
            "centros_dedicados_cul01": {"CUL-01-BRUTO": 9, "CUL-01-A": 21, "CUL-01-CIERRES": 20},
            "superficie_produccion_con_op95_m2": program50["superficie_produccion_con_op95_m2"],
            "superficie_esperas_traspaso_m2": 96.0,
            "superficie_neta_plazas_cunas_m2": 19.2,
            "superficie_base_manutencion_m2": 24.0,
            "superficie_funcional_neta_total_m2": program50["superficie_funcional_neta_total_m2"],
            "superficie_funcional_construida_total_m2": program50["superficie_funcional_construida_total_m2"],
            "envolvente_bruta_comun_pb_m2": 29250.0,
            "edificabilidad_total_comun_m2": 30690.0,
        },
        "layouts": {"I-50": ana_i50["layout"], "U-50": ana_u50["layout"]},
        "cruces_actualizados_I50": cruces_i_base,
        "analisis": {
            "I-50": {k: v for k, v in ana_i50.items() if k != "layout"},
            "U-50": {k: v for k, v in ana_u50.items() if k != "layout"},
        },
        "cunas_circuito_cerrado": {
            "capacidad_cuna_piezas": cfc.PIEZAS_CUNA,
            "plazas_por_extremo": 3,
            "plaza_intercambio_vacia_por_extremo": 1,
            "capacidad_fisica_extremo": 4,
            "suelo_determinista_50_centros_cunas_por_enlace": 3,
            "suelo_determinista_49_centros_sin_retorno_indep_cunas_por_enlace": 4,
            "flota_estructural_3_mas_1_por_enlace": 8,
            "flota_estructural_total_dos_enlaces": 16,
            "politica_retorno": (
                "En ESP-*: tope físico 3+1=4 cunas (retención 0-piezas en dest_cunas si dest_vacias llena); "
                "el excedente inicial de la flota 8/enlace (4 cunas/enlace) y los desbordamientos residen en BASE-MAN-CUL "
                "(cada reposición desde base imputa t_pick_v + t_drop_v = 20 s adicionales); "
                "retorno acoplado IN->OUT en cada entrega llena con vacía disponible o respaldo independiente si orig_vacias==0."
            ),
        },
        "frontera_atencion_operario_y_acopio_local": {
            "decision_cerrada": "soporte_cuna_local_en_modulo_8x8_y_acopio_por_manutencion",
            "nota": (
                "Las distancias máquina-espera en los módulos 8×8 m van de 8,00 m min (medias 33,60–39,76 m, max 72,80 m) "
                "en I-50 y de 1,00 m min (medias 38,68–49,52 m, max 86,10 m) en U-50. La Guía técnica de manipulación "
                "manual de cargas del INSST (ed. 2024) establece como criterio preventivo no transportar cargas manualmente "
                "más de 1 m, advierte de grandes demandas físicas por encima de 10 m y reduce la masa acumulada en turno de 8 h "
                "de 10.000 kg (<= 10 m) a 6.000 kg (> 10 m); a una marcha orientativa sin carga de 1,38 m/s (83 m/min), "
                "8–86 m solo ida ya consumen 6–62 s antes de vuelta y manipulación. Queda cerrada la decisión de operar cada CNC "
                "con soporte/cuna local en su módulo 8×8 m (conservando la reserva de plantilla de 1.140 s/pieza y picos de "
                "26/33 operarios con desplazamiento nulo) y asignar el acopio por pasillo a manutención. El DES verifica "
                "los enlaces ESP-* <-> ESP-* y no modela las sub-rutas internas 8×8 m <-> ESP-*."
            ),
        },
        "decisiones_operativas_cerradas": {
            "pares_minimos_U50": 2,
            "justificacion_U50_y_velocidades": (
                "El umbral teórico de 1 par en U-50 (2,54 m/s = 9,14 km/h) queda demasiado próximo al techo preventivo "
                "general de 10 km/h (2,78 m/s) de la NTP 714 del INSST, que exige además reducir velocidad en giros "
                "e intersecciones. Se cierra U-50 con 2 pares dedicados y se acota la operación interior al rango "
                "conservador 1,0–2,0 m/s (3,6–7,2 km/h), cubierto por transpaletas/apiladores eléctricos europeos "
                "(p. ej. Jungheinrich ERE 120/125/225/230, velocidades punta 6/9/12,5/14 km/h)."
            ),
            "soporte_local_8x8": (
                "Cerrado por criterio preventivo de distancia de transporte manual (INSST Guía MMC 2024: ideal <= 1 m, "
                "demanda elevada > 10 m) frente a recorridos medios de 33,60–49,52 m y máximos de 72,80–86,10 m."
            ),
            "orden_magnitud_maniobras_suelo": (
                "15 s por toma/depósito a nivel de suelo concuerda con la referencia orientativa de carretilla frontal "
                "(15 s toma / 13,8 s depósito; transpaleta 18 s). Se descarta VDI 3561 Blatt 2 (2019) por aplicarse a "
                "transelevadores en gran altura y no a carretillas en suelo."
            ),
        },
        "referencias_operativas_verificadas": [
            {
                "id": "INSST-NTP-714",
                "organismo": "INSST",
                "titulo": "NTP 714: Carretillas elevadoras automotoras (II): principales peligros y medidas preventivas",
                "anio": 2005,
                "estado": "vigente",
                "alcance": "Recomendación general <= 10 km/h (2,78 m/s) y reducción de velocidad en giros e intersecciones.",
                "url": "https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/20-serie-ntp-numeros-681-a-715-ano-2005/ntp-714-carretillas-elevadoras-automotoras-ii-principales-peligros-y-medidas-preventivas",
            },
            {
                "id": "INSST-GUIA-MMC-2024",
                "organismo": "INSST",
                "titulo": "Guía técnica para la evaluación y prevención de los riesgos relativos a la manipulación manual de cargas",
                "anio": 2024,
                "estado": "vigente",
                "alcance": "Referencia preventiva <= 1 m ideal, > 10 m demanda física elevada; límite acumulado en 8 h: 10.000 kg (<= 10 m) y 6.000 kg (> 10 m).",
                "url": "https://www.insst.es/documentacion/material-normativo/guia-tecnica-para-la-evaluacion-y-prevencion-de-los-riesgos-relativos-a-la-manipulacion-manual-de-cargas",
            },
            {
                "id": "OEM-JUNGHEINRICH-ERE",
                "organismo": "Jungheinrich España",
                "titulo": "Transpaletas eléctricas ERE 120 / 125 / 225 / 230",
                "anio": None,
                "estado": "catalogo_oem_europeo",
                "alcance": "Configuraciones comerciales con velocidades punta de 6 / 9 / 12,5 / 14 km/h (dato de producto, no consigna en curva).",
                "url": "https://www.jungheinrich.es/productos/carretillas-nuevas/transpaletas/transpaletas-electricas/ere-120-125-225-230-482544",
            },
            {
                "id": "REF-FREE-LOGISTICS",
                "organismo": "Free Logistics",
                "titulo": "Tiempos estándares de operaciones en Logística",
                "anio": None,
                "estado": "referencia_orientativa_no_oficial",
                "alcance": "Valores orientativos: carretilla frontal en suelo 15 s toma / 13,8 s depósito; transpaleta 18 s; marcha sin carga 83 m/min (1,38 m/s).",
                "url": "https://www.free-logistics.com/index.php/es/Fichas-Tecnicas/Generalidades/Tiempos-estandares-de-operaciones-en-Logistica.html",
            },
        ],
        "limites_abiertos": [
            "Las maniobras de cuna vacía (10 s), los tiempos agregados de misión (30/50/20 s) y las velocidades efectivas en giros/cruces dependen del equipo concreto en oferta OEM.",
            "El acopio interno de máquinas 8×8 m hasta cada zona ESP-* (sub-rutas, carga de conductores y averías) queda para la fase de simulación estocástica.",
        ],
    }


def _side_coverage(block: dict, veh_aisles: list[dict], side: str) -> float:
    """Calcula la longitud de borde de un bloque cubierta por pasillos vehiculares en un lado."""
    x, y, w, h = block["x_m"], block["y_m"], block["ancho_m"], block["alto_m"]
    cov = 0.0
    for a in veh_aisles:
        ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
        if (side == "W" and abs(ax + aw - x) < 0.05) or (side == "E" and abs(ax - (x + w)) < 0.05):
            cov += max(0.0, min(y + h, ay + ah) - max(y, ay))
        elif (side == "S" and abs(ay + ah - y) < 0.05) or (side == "N" and abs(ay - (y + h)) < 0.05):
            cov += max(0.0, min(x + w, ax + aw) - max(x, ax))
    return cov


def validate_layout(layout: dict, program: dict) -> dict:
    """Valida contención, cero solapes, frentes de pasillo, separación OP-70/90, grafo conexo e igualdad de programa."""
    L, W = layout["largo_m"], layout["ancho_m"]
    items = layout["elementos"]
    aisles = [r for r in items if r["categoria"] == "aisle"]
    blocks = [r for r in items if r["categoria"] != "aisle"]
    veh_aisles = [a for a in aisles if min(a["ancho_m"], a["alto_m"]) >= 4.19]
    ped_aisles = [a for a in aisles if min(a["ancho_m"], a["alto_m"]) < 4.19]

    for r in items:
        assert r["ancho_m"] > 0 and r["alto_m"] > 0, f"{layout['id']} {r['id']} dim <= 0"
        assert r["x_m"] >= -1e-6 and r["y_m"] >= -1e-6, f"{layout['id']} {r['id']} x/y < 0"
        assert r["x_m"] + r["ancho_m"] <= L + 1e-6 and r["y_m"] + r["alto_m"] <= W + 1e-6, (
            f"{layout['id']} {r['id']} fuera de envolvente"
        )

    for i, a in enumerate(items):
        for b in items[i + 1 :]:
            ox = min(a["x_m"] + a["ancho_m"], b["x_m"] + b["ancho_m"]) - max(a["x_m"], b["x_m"])
            oy = min(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"]) - max(a["y_m"], b["y_m"])
            if ox > 1e-6 and oy > 1e-6:
                raise AssertionError(f"{layout['id']} solape {a['id']} y {b['id']} ({ox:.2f}x{oy:.2f})")

    for b in blocks:
        mode = b["acceso_requerido"]
        if mode == "ped_only":
            continue
        cW = _side_coverage(b, veh_aisles, "W")
        cE = _side_coverage(b, veh_aisles, "E")
        cS = _side_coverage(b, veh_aisles, "S")
        cN = _side_coverage(b, veh_aisles, "N")
        if mode == "both_EW":
            assert cW >= b["alto_m"] - 0.5 and cE >= b["alto_m"] - 0.5, f"{layout['id']} {b['id']} EW"
        elif mode == "both_NS":
            assert cS >= b["ancho_m"] - 0.5 and cN >= b["ancho_m"] - 0.5, f"{layout['id']} {b['id']} NS"
        elif mode == "any1":
            assert max(cW, cE, cS, cN) >= min(b["ancho_m"], b["alto_m"]) - 0.5, (
                f"{layout['id']} {b['id']} sin acceso a pasillo de vehículos"
            )

    by_id = {b["id"]: b for b in blocks}
    op70, op90 = by_id["OP-70"], by_id["OP-90"]
    dx7090 = max(0.0, op70["x_m"] - (op90["x_m"] + op90["ancho_m"]), op90["x_m"] - (op70["x_m"] + op70["ancho_m"]))
    dy7090 = max(0.0, op70["y_m"] - (op90["y_m"] + op90["alto_m"]), op90["y_m"] - (op70["y_m"] + op70["alto_m"]))
    sep_op70_op90 = _r2(hypot(dx7090, dy7090))
    assert sep_op70_op90 >= 5.0, f"{layout['id']} separación OP-70/OP-90={sep_op70_op90} m < 5,0 m"

    # Conectividad y ausencia de fondos de saco en ramales internos de máquinas
    adj = {i: set() for i in range(len(veh_aisles))}
    for i, a in enumerate(veh_aisles):
        for j in range(i + 1, len(veh_aisles)):
            b = veh_aisles[j]
            ox = min(a["x_m"] + a["ancho_m"], b["x_m"] + b["ancho_m"]) - max(a["x_m"], b["x_m"])
            oy = min(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"]) - max(a["y_m"], b["y_m"])
            if (ox > 0.1 and oy >= -0.05) or (oy > 0.1 and ox >= -0.05):
                adj[i].add(j)
                adj[j].add(i)
    seen = {0}
    queue = [0]
    while queue:
        u = queue.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    assert len(seen) == len(veh_aisles), f"{layout['id']} pasillos vehiculares desconectados"

    dead_ends = [
        veh_aisles[idx]["id"]
        for idx, nbrs in adj.items()
        if len(nbrs) < 2 and veh_aisles[idx]["id"] not in {"TRUNK-E"}
    ]
    assert not dead_ends, f"{layout['id']} fondos de saco en pasillos de máquina: {dead_ends}"

    def _shared_dock_contact(a: dict, b: dict) -> float:
        ox = min(a["x_m"] + a["ancho_m"], b["x_m"] + b["ancho_m"]) - max(a["x_m"], b["x_m"])
        oy = min(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"]) - max(a["y_m"], b["y_m"])
        if (abs(a["y_m"] + a["alto_m"] - b["y_m"]) < 0.05 or abs(b["y_m"] + b["alto_m"] - a["y_m"]) < 0.05) and ox > 0.5:
            return _r2(ox)
        if (abs(a["x_m"] + a["ancho_m"] - b["x_m"]) < 0.05 or abs(b["x_m"] + b["ancho_m"] - a["x_m"]) < 0.05) and oy > 0.5:
            return _r2(oy)
        return 0.0

    def _on_exterior_perimeter(blk: dict) -> bool:
        return (
            blk["x_m"] <= 1e-6
            or blk["y_m"] <= 1e-6
            or abs(blk["x_m"] + blk["ancho_m"] - L) <= 1e-6
            or abs(blk["y_m"] + blk["alto_m"] - W) <= 1e-6
        )

    alm_ent, op_in = by_id["ALM-ENT"], by_id["SUP-01-07-OP-IN"]
    alm_pt, op_out = by_id["ALM-PT"], by_id["SUP-01-07-OP-OUT"]
    contacto_ent_in = _shared_dock_contact(alm_ent, op_in)
    contacto_pt_out = _shared_dock_contact(alm_pt, op_out)
    assert contacto_ent_in >= 12.0, f"{layout['id']} ALM-ENT sin contacto directo con OP-IN: {contacto_ent_in} m"
    assert contacto_pt_out >= 50.0, f"{layout['id']} ALM-PT sin contacto directo con OP-OUT: {contacto_pt_out} m"
    for dock_blk in (alm_ent, op_in, alm_pt, op_out):
        assert _on_exterior_perimeter(dock_blk), f"{layout['id']} {dock_blk['id']} no alcanza fachada exterior"

    sup08_parts = [b for b in blocks if b["canonical_id"] == "SUP-08"]
    assert {b["id"] for b in sup08_parts} == {"SUP-08-PB", "SUP-08-COM", "SUP-08-OFF"}, f"{layout['id']} subbloques SUP-08"
    assert abs(by_id["SUP-08-OFF"]["y_m"]) < 1e-6, f"{layout['id']} SUP-08-OFF debe abrir a fachada Sur exterior y=0"

    # Paridad exacta contra el programa funcional neto (19.586,18 m2 en 43 bloques canónicos)
    by_canonical = {}
    for b in blocks:
        cid = b["canonical_id"]
        by_canonical[cid] = round(by_canonical.get(cid, 0.0) + b["superficie_m2"], 2)

    expected = {p["id"]: p["superficie_total_m2"] for p in program["puestos_base"]}
    expected[program["reserva_condicional_OP95"]["id"]] = program["reserva_condicional_OP95"]["superficie_m2"]
    for grupo in ("almacenes", "operaciones_logisticas", "buffers_wip", "cuarentenas", "apoyos"):
        for item in program[grupo]:
            expected[item["id"]] = item["superficie_m2"]
    assert by_canonical == expected, f"{layout['id']} difiere del programa: {set(by_canonical) ^ set(expected)}"

    area_blks = round(sum(b["superficie_m2"] for b in blocks), 2)
    area_veh = round(sum(a["superficie_m2"] for a in veh_aisles), 2)
    area_ped = round(sum(a["superficie_m2"] for a in ped_aisles), 2)
    area_aisles = round(area_veh + area_ped, 2)
    area_residuo = round(layout["superficie_bruta_m2"] - area_blks - area_aisles, 2)
    bloques_ped_only = [b["id"] for b in blocks if b["acceso_requerido"] == "ped_only"]

    return {
        "bloques_funcionales_m2": area_blks,
        "pasillos_vehiculares_troncales_y_ramales_m2": area_veh,
        "corredores_peatonales_m2": area_ped,
        "circulacion_total_nave_m2": area_aisles,
        "residuo_geometrico_empaquetado_y_holgura_m2": area_residuo,
        "pct_residuo_geometrico": _r2(100.0 * area_residuo / layout["superficie_bruta_m2"]),
        "superficie_construida_total_m2": round(layout["superficie_bruta_m2"] + layout.get("superficie_plantas_elevadas_m2", 0.0), 2),
        "nota_residuo_geometrico": (
            "Residuo de empaquetado geométrico entre bloques y pasillos (no sustituye la retícula "
            "estructural de pilares ni la playa exterior de tráiler)."
        ),
        "pasillos_vehiculares_conexos": True,
        "pasillos_maquina_sin_fondo_saco": True,
        "bloques_con_acceso_vehicular_fisico": len(blocks) - len(bloques_ped_only),
        "bloques_solo_peatonal": bloques_ped_only,
        "almacenes_en_fachada_muelles": {"contacto_ent_in_m": contacto_ent_in, "contacto_pt_out_m": contacto_pt_out, "sin_troncal_interpuesto": True},
        "separacion_op70_op90_m": sep_op70_op90,
        "n_pasillos_vehiculares": len(veh_aisles),
        "n_corredores_peatonales": len(ped_aisles),
    }


def build_aisle_graph_and_distances(layout: dict) -> dict:
    """Construye la red ortogonal multipuerto de pasillos (>=4,2 m) y calcula distancias Manhattan por Dijkstra."""
    items = layout["elementos"]
    veh_aisles = [a for a in items if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19]

    def centerline(a: dict) -> tuple[str, float, float, float]:
        if a["ancho_m"] >= a["alto_m"]:
            ym = round(a["y_m"] + a["alto_m"] / 2.0, 3)
            return ("H", ym, round(a["x_m"], 3), round(a["x_m"] + a["ancho_m"], 3))
        xm = round(a["x_m"] + a["ancho_m"] / 2.0, 3)
        return ("V", xm, round(a["y_m"], 3), round(a["y_m"] + a["alto_m"], 3))

    lines = [(a["id"], centerline(a), a) for a in veh_aisles]
    points_per_aisle: dict[str, set[tuple[float, float]]] = {a["id"]: set() for a in veh_aisles}
    cross_edges: list[tuple[tuple[float, float], tuple[float, float], float]] = []

    # Intersecciones y uniones en T entre ejes de pasillo
    for i, (id1, l1, a1) in enumerate(lines):
        t1, c1, s1, e1 = l1
        for id2, l2, a2 in lines[i + 1 :]:
            t2, c2, s2, e2 = l2
            ox = min(a1["x_m"] + a1["ancho_m"], a2["x_m"] + a2["ancho_m"]) - max(a1["x_m"], a2["x_m"])
            oy = min(a1["y_m"] + a1["alto_m"], a2["y_m"] + a2["alto_m"]) - max(a1["y_m"], a2["y_m"])
            if ox < -0.05 or oy < -0.05 or (ox <= 0.05 and oy <= 0.05):
                continue
            if t1 != t2:
                hx, h_ais = (c2, c1) if t1 == "H" else (c1, c2)
                p1 = (
                    round(min(max(hx, a1["x_m"]), a1["x_m"] + a1["ancho_m"]) if t1 == "H" else c1, 3),
                    round(c1 if t1 == "H" else min(max(h_ais, a1["y_m"]), a1["y_m"] + a1["alto_m"]), 3),
                )
                p2 = (
                    round(min(max(hx, a2["x_m"]), a2["x_m"] + a2["ancho_m"]) if t2 == "H" else c2, 3),
                    round(c2 if t2 == "H" else min(max(h_ais, a2["y_m"]), a2["y_m"] + a2["alto_m"]), 3),
                )
                points_per_aisle[id1].add(p1)
                points_per_aisle[id2].add(p2)
                cross_edges.append((p1, p2, abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])))
            else:
                ov_s, ov_e = max(s1, s2), min(e1, e2)
                if ov_e >= ov_s - 0.05:
                    mid = round((ov_s + ov_e) / 2.0, 3)
                    p1 = (mid, c1) if t1 == "H" else (c1, mid)
                    p2 = (mid, c2) if t2 == "H" else (c2, mid)
                    points_per_aisle[id1].add(p1)
                    points_per_aisle[id2].add(p2)
                    cross_edges.append((p1, p2, abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])))

    # Multipuerto: cada bloque obtiene un puerto en CADA pasillo vehicular adyacente (borde compartido > 0,5 m)
    blocks = [r for r in items if r["categoria"] != "aisle"]
    block_ports_by_id: dict[str, tuple[dict, list[tuple[float, float]]]] = {}
    for b in blocks:
        b_ports: list[tuple[float, float]] = []
        for aid, (typ, coord, seg_s, seg_e), a in lines:
            ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
            tx_s, tx_e = max(b["x_m"], ax), min(b["x_m"] + b["ancho_m"], ax + aw)
            ty_s, ty_e = max(b["y_m"], ay), min(b["y_m"] + b["alto_m"], ay + ah)
            touch_lr = (abs(ax + aw - b["x_m"]) < 0.1 or abs(ax - (b["x_m"] + b["ancho_m"])) < 0.1) and (ty_e - ty_s) > 0.5
            touch_tb = (abs(ay + ah - b["y_m"]) < 0.1 or abs(ay - (b["y_m"] + b["alto_m"])) < 0.1) and (tx_e - tx_s) > 0.5
            if touch_lr:
                py = round((ty_s + ty_e) / 2.0, 3)
                if typ == "V":
                    p = (coord, round(min(max(py, seg_s), seg_e), 3))
                else:
                    bx_edge = ax + aw if abs(ax + aw - b["x_m"]) < 0.1 else ax
                    p = (round(min(max(bx_edge, seg_s), seg_e), 3), coord)
                points_per_aisle[aid].add(p)
                b_ports.append(p)
            elif touch_tb:
                px = round((tx_s + tx_e) / 2.0, 3)
                if typ == "H":
                    p = (round(min(max(px, seg_s), seg_e), 3), coord)
                else:
                    by_edge = ay + ah if abs(ay + ah - b["y_m"]) < 0.1 else ay
                    p = (coord, round(min(max(by_edge, seg_s), seg_e), 3))
                points_per_aisle[aid].add(p)
                b_ports.append(p)
        if not b_ports and b["acceso_requerido"] == "ped_only":
            cx = round(b["x_m"] + b["ancho_m"] / 2.0, 3)
            cy = round(b["y_m"] + b["alto_m"] / 2.0, 3)
            best = min(
                (
                    abs(cx - (min(max(cx, s), e) if t == "H" else c))
                    + abs(cy - (c if t == "H" else min(max(cy, s), e))),
                    aid,
                    (round(min(max(cx, s), e), 3), c) if t == "H" else (c, round(min(max(cy, s), e), 3)),
                )
                for aid, (t, c, s, e), _ in lines
            )
            points_per_aisle[best[1]].add(best[2])
            b_ports.append(best[2])
        assert b_ports, f"{layout['id']} sin puertos para {b['id']}"
        block_ports_by_id[b["id"]] = (b, b_ports)

    # Puertas directas de transferencia entre almacén y playa/interfaz contiguos (>= 5 m borde común, paso 2,00 m)
    gate_edges: list[tuple[tuple[float, float], tuple[float, float], float]] = []
    puertas_directas: list[dict] = []
    for w in (x for x in blocks if x["categoria"] == "warehouse"):
        for o in (x for x in blocks if x["categoria"] == "ops"):
            ox_s, ox_e = max(w["x_m"], o["x_m"]), min(w["x_m"] + w["ancho_m"], o["x_m"] + o["ancho_m"])
            oy_s, oy_e = max(w["y_m"], o["y_m"]), min(w["y_m"] + w["alto_m"], o["y_m"] + o["alto_m"])
            touch_h = (
                abs(w["y_m"] + w["alto_m"] - o["y_m"]) < 0.05 or abs(o["y_m"] + o["alto_m"] - w["y_m"]) < 0.05
            ) and (ox_e - ox_s) >= 5.0
            touch_v = (
                abs(w["x_m"] + w["ancho_m"] - o["x_m"]) < 0.05 or abs(o["x_m"] + o["ancho_m"] - w["x_m"]) < 0.05
            ) and (oy_e - oy_s) >= 5.0
            if touch_h:
                gx = round((ox_s + ox_e) / 2.0, 3)
                gy = round(
                    w["y_m"] + w["alto_m"]
                    if abs(w["y_m"] + w["alto_m"] - o["y_m"]) < 0.05
                    else o["y_m"] + o["alto_m"],
                    3,
                )
                pw = (gx, round(gy - 1.0 if w["y_m"] < o["y_m"] else gy + 1.0, 3))
                po = (gx, round(gy + 1.0 if w["y_m"] < o["y_m"] else gy - 1.0, 3))
                block_ports_by_id[w["id"]][1].append(pw)
                block_ports_by_id[o["id"]][1].append(po)
                gate_edges.append((pw, po, 2.0))
                puertas_directas.append({"almacen": w["id"], "playa": o["id"], "contacto_m": _r2(ox_e - ox_s), "paso_m": 2.0})
            elif touch_v:
                gy = round((oy_s + oy_e) / 2.0, 3)
                gx = round(
                    w["x_m"] + w["ancho_m"]
                    if abs(w["x_m"] + w["ancho_m"] - o["x_m"]) < 0.05
                    else o["x_m"] + o["ancho_m"],
                    3,
                )
                pw = (round(gx - 1.0 if w["x_m"] < o["x_m"] else gx + 1.0, 3), gy)
                po = (round(gx + 1.0 if w["x_m"] < o["x_m"] else gx - 1.0, 3), gy)
                block_ports_by_id[w["id"]][1].append(pw)
                block_ports_by_id[o["id"]][1].append(po)
                gate_edges.append((pw, po, 2.0))
                puertas_directas.append({"almacen": w["id"], "playa": o["id"], "contacto_m": _r2(oy_e - oy_s), "paso_m": 2.0})

    bay_ports: dict[str, list[tuple[list[tuple[float, float]], int]]] = {}
    for b, b_ports in block_ports_by_id.values():
        bay_ports.setdefault(b["canonical_id"], []).append((list(dict.fromkeys(b_ports)), b["unidades_subbloque"] or 1))

    graph: dict[tuple[float, float], list[tuple[tuple[float, float], float]]] = {}

    def add_edge(u: tuple[float, float], v: tuple[float, float], w: float) -> None:
        if u == v:
            return
        graph.setdefault(u, []).append((v, w))
        graph.setdefault(v, []).append((u, w))

    for aid, (typ, _, _, _), _ in lines:
        pts = sorted(points_per_aisle[aid], key=(lambda p: p[0]) if typ == "H" else (lambda p: p[1]))
        for p, q in pairwise(pts):
            add_edge(p, q, abs(p[0] - q[0]) + abs(p[1] - q[1]))

    for u, v, w in cross_edges + gate_edges:
        add_edge(u, v, w)

    aisle_nodes = set().union(*points_per_aisle.values())
    nodos_hoja = []
    for u, edges in sorted(graph.items()):
        if u not in aisle_nodes:
            continue
        nbrs = {v for v, _ in edges if v != u}
        if len(nbrs) == 1:
            aisle_ids = sorted(aid for aid, _, _ in lines if u in points_per_aisle[aid])
            nodos_hoja.append({"punto_m": [u[0], u[1]], "aisles": aisle_ids})
    bad_branch_leaves = [
        leaf for leaf in nodos_hoja if any(aid.startswith("BR-") for aid in leaf["aisles"])
    ]
    assert not bad_branch_leaves, f"{layout['id']} nodos hoja en ramal interno BR-*: {bad_branch_leaves}"

    def shortest_between_ports(src_id: str, dst_id: str) -> float:
        if src_id == dst_id:
            return 0.0
        src_list = bay_ports[src_id]
        dst_list = bay_ports[dst_id]
        total_w = 0.0
        weighted_d = 0.0
        for s_ports, sw in src_list:
            dist_map = {sp: 0.0 for sp in s_ports}
            pq = [(0.0, sp) for sp in s_ports]
            heapq.heapify(pq)
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist_map[u] + 1e-9:
                    continue
                for v, w in graph.get(u, []):
                    nd = d + w
                    if nd + 1e-9 < dist_map.get(v, 1e12):
                        dist_map[v] = nd
                        heapq.heappush(pq, (nd, v))
            dst_sum = sum(dw for _, dw in dst_list)
            for d_ports, dw in dst_list:
                best_d = min(dist_map[dp] for dp in d_ports if dp in dist_map)
                w_pair = sw * dw / dst_sum
                weighted_d += w_pair * best_d
                total_w += w_pair
        return _r2(weighted_d / total_w)

    return {
        "nodos_grafo": len(graph),
        "nodos_hoja_grafo_ejes": nodos_hoja,
        "ramales_maquina_sin_hojas_en_grafo_ejes": True,
        "puertas_transferencia_directa_almacen_playa": puertas_directas,
        "puertos": {
            cid: [[list(pt) for pt in ports] for ports, _ in bay_list]
            for cid, bay_list in bay_ports.items()
        },
        "distancia_fn": shortest_between_ports,
    }


def build_od_flows_and_distances(canonical: dict, net_I: dict, net_U: dict) -> dict:
    """Deriva unidades de transferencia, frecuencias y matriz O-D Manhattan multipuerto comparable entre I y U."""
    datos = canonical["datos"]
    recuento = datos["data/fabricacion/resultados/recuento-puestos.json"]
    val_tapa = datos["data/fabricacion/resultados/validacion-tapa.json"]
    tapa_bal = datos["data/fabricacion/resultados/balance-tapa.json"]
    tapa_fis = datos["data/fabricacion/resultados/presupuesto-reservas-tapa.json"]["propiedades_fisicas_AC46000"]
    cierre = datos["data/fabricacion/cierre-geometria-proceso.json"]
    cig_res = datos["data/fabricacion/resultados/presupuesto-reservas-ciguenal.json"]
    cig_masa = datos["results/emplazamiento/componentes/masa-ciguenal-nominal-revisada.json"]
    cig_emb = datos["results/emplazamiento/componentes/propuesta-embalaje-ciguenal.json"]

    entradas_anuales = recuento["puestos"][0]["entradas_anuales_hipotesis"]  # 303461
    buenas_anuales = recuento["piezas_buenas_anuales_por_familia"]  # 300000
    dias_prod = val_tapa["entrada_y_vacios_con_rechazo_hipotetico"]["dias_apertura"]  # 235
    dias_ent = val_tapa["entrada_y_vacios_con_rechazo_hipotetico"]["dias_entrega"]  # 249

    # Masas por pieza trazables
    vol_cul_pf = cierre["procedencia"]["fuentes"][0]["volumen_mm3"]
    vol_cul_fin = cierre["procedencia"]["fuentes"][1]["volumen_mm3"]
    m_cul_pf = round(vol_cul_pf * DENSIDAD_CULATA_KG_M3 / 1e9, 4)
    m_cul_fin = round(vol_cul_fin * DENSIDAD_CULATA_KG_M3 / 1e9, 4)
    viruta_cul_kg = round(m_cul_pf - m_cul_fin, 4)

    m_tap_pf = round(tapa_fis["preforma_entrada"]["masa_kg"], 4)
    m_tap_fin = round(tapa_fis["pieza_entrega"]["masa_kg"], 4)
    viruta_tap_kg = round(tapa_fis["viruta_eliminada_kg"], 4)

    m_cig_pf = round(cig_res["analisis_sin_centros_extremos"]["masa_preforma_kg"], 3)
    m_cig_fin = round(cig_masa["masa_nominal_kg"], 4)
    remocion_cig_kg = round(m_cig_pf - m_cig_fin, 4)

    viajes_in_anual = ceil(entradas_anuales / CARGAS_BASTIDOR_ALMACEN)  # 25289
    viajes_pt_anual = ceil(buenas_anuales / CARGAS_BASTIDOR_ALMACEN)  # 25000
    viajes_bandeja4_anual = ceil(entradas_anuales / CARGAS_BANDEJA_INTEROPERACION)  # 75866
    viajes_cesta36_anual = ceil(entradas_anuales / CARGAS_CESTA_CIG_TERMICO)  # 8430

    aud_tapa = tapa_bal["auditoria_compartida_hipotesis"]
    viajes_tapa_cmm = ceil(entradas_anuales / aud_tapa["frecuencia_cmm_piezas"])  # 15174
    viajes_tapa_ext = ceil(entradas_anuales / aud_tapa["frecuencia_extraccion_piezas"])  # 1012

    ton_cul = round(entradas_anuales * viruta_cul_kg / 1000.0, 2)
    ton_tap = round(entradas_anuales * viruta_tap_kg / 1000.0, 2)
    ton_cig = round(entradas_anuales * remocion_cig_kg / 1000.0, 2)
    viajes_res_cul = ceil(ton_cul * 1000.0 / CAPACIDAD_CONTENEDOR_VIRUTA_KG)
    viajes_res_tap = ceil(ton_tap * 1000.0 / CAPACIDAD_CONTENEDOR_VIRUTA_KG)
    viajes_res_cig = ceil(ton_cig * 1000.0 / CAPACIDAD_CONTENEDOR_VIRUTA_KG)

    # Catálogo rectificado de pares O-D comparables
    pairs_spec = [
        # Logística 12-piezas bastidor (común y por familia)
        ("L-01", "logistica_entrada", "SUP-01-07-OP-IN", "REC-AL", "bastidor_12", round(2 * viajes_in_anual), dias_prod, "Preformas culata+tapa de muelles IN a REC-AL"),
        ("L-02", "logistica_entrada", "REC-AL", "ALM-ENT", "bastidor_12", round(2 * viajes_in_anual), dias_prod, "Preformas aluminio liberadas a ALM-ENT"),
        ("L-03A", "logistica_entrada", "SUP-01-07-OP-IN", "OP-10", "bastidor_12", viajes_in_anual, dias_prod, "Forjas de cigüeñal desde muelles IN a recepción técnica/END OP-10 (sin mezclar bruto sin liberar con ALM-ENT)"),
        ("L-03B", "logistica_entrada", "OP-10", "ALM-ENT", "bastidor_12", viajes_in_anual, dias_prod, "Forjas de cigüeñal liberadas en OP-10 hacia ALM-ENT"),
        ("L-04", "culata", "ALM-ENT", "CUL-01", "bastidor_12", viajes_in_anual, dias_prod, "Abastecimiento preformas culata a línea CUL-01"),
        ("L-05", "tapa", "ALM-ENT", "TAP-01", "bastidor_12", viajes_in_anual, dias_prod, "Abastecimiento preformas tapa a línea TAP-01"),
        ("L-06", "ciguenal", "ALM-ENT", "WIP-CIG-1", "bastidor_12", viajes_in_anual, dias_prod, "Abastecimiento de forjas liberadas desde ALM-ENT a pulmón WIP-CIG-1"),
        # Interoperaciones culata (bandejas 4 uds ~ 57-64 kg)
        ("C-01", "culata", "CUL-01", "WIP-CUL-1", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Culatas mecanizadas hacia buffer WIP-CUL-1"),
        ("C-02", "culata", "WIP-CUL-1", "CUL-02", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Buffer WIP-CUL-1 hacia desbarbado CUL-02"),
        ("C-03", "culata", "CUL-02", "CUL-03", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Desbarbado CUL-02 hacia lavado CUL-03"),
        ("C-04", "culata", "CUL-03", "CUL-04", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Lavado CUL-03 hacia control final CUL-04"),
        ("C-05", "culata", "CUL-04", "ALM-PT", "bastidor_12", viajes_pt_anual, dias_prod, "Culatas liberadas protegidas a ALM-PT"),
        # Interoperaciones tapa (bandejas 4 uds ~ 22-23 kg, alineado con cesta TAP-03)
        ("T-01", "tapa", "TAP-01", "TAP-02", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Tapas mecanizadas hacia desbarbado TAP-02"),
        ("T-02", "tapa", "TAP-02", "WIP-TAP-1", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Formación de lote de 4 en WIP-TAP-1"),
        ("T-03", "tapa", "WIP-TAP-1", "TAP-03", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Cestas de 4 tapas a lavado acuoso TAP-03"),
        ("T-04", "tapa", "TAP-03", "TAP-04", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Tapas lavadas a control/protección TAP-04"),
        ("T-05", "tapa", "TAP-04", "ALM-PT", "bastidor_12", viajes_pt_anual, dias_prod, "Tapas liberadas a ALM-PT"),
        # Interoperaciones cigüeñal (bandejas 4 uds y cestas térmicas 36 uds tras WIP-CIG-2A hasta OP-90)
        ("G-02", "ciguenal", "WIP-CIG-1", "OP-20", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Pulmón WIP-CIG-1 a torno pistas OP-20"),
        ("G-03", "ciguenal", "OP-20", "OP-30-50", "bandeja_4", viajes_bandeja4_anual, dias_prod, "OP-20 a turn-mill OP-30/40/50"),
        ("G-04", "ciguenal", "OP-30-50", "OP-60-110", "bandeja_4", viajes_bandeja4_anual, dias_prod, "OP-30/50 a taladrado profundo OP-60"),
        ("G-05", "ciguenal", "OP-60-110", "OP-70", "bandeja_4", viajes_bandeja4_anual, dias_prod, "OP-60 a temple inducción OP-70"),
        ("G-06A", "ciguenal", "OP-70", "WIP-CIG-2A", "bandeja_4", viajes_bandeja4_anual, dias_prod, "Cigüeñales templados en bandejas de 4 a formación de cesta WIP-CIG-2A"),
        ("G-06B", "ciguenal", "WIP-CIG-2A", "OP-80", "cesta_36", viajes_cesta36_anual, dias_prod, "Cesta térmica de 36 piezas desde WIP-CIG-2A a horno de revenido OP-80"),
        ("G-07", "ciguenal", "OP-80", "WIP-CIG-2B", "cesta_36", viajes_cesta36_anual, dias_prod, "Cesta revenida de 36 piezas a playa interior ventilada de enfriamiento en aire ambiente WIP-CIG-2B"),
        ("G-08", "ciguenal", "WIP-CIG-2B", "OP-90", "cesta_36", viajes_cesta36_anual, dias_prod, "Cesta enfriada de 36 piezas desde WIP-CIG-2B a rectificado CBN OP-90"),
        ("G-09", "ciguenal", "OP-90", "OP-100", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Rectificado CBN a acabado extremos OP-100 en cuna no abrasiva"),
        ("G-10", "ciguenal", "OP-100", "OP-60-110", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Reentrada OP-100 a remate taladros OP-110 (OP-60-110)"),
        ("G-11", "ciguenal", "OP-60-110", "WIP-CIG-3", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Reentrada OP-110 a pulmón pre-lavado WIP-CIG-3"),
        ("G-12", "ciguenal", "WIP-CIG-3", "OP-120", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Pulmón WIP-CIG-3 a lavado galerías OP-120"),
        ("G-13", "ciguenal", "OP-120", "OP-130", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Lavado OP-120 a equilibrado OP-130"),
        ("G-14", "ciguenal", "OP-130", "OP-140", "cuna_no_abrasiva_4", viajes_bandeja4_anual, dias_prod, "Equilibrado OP-130 a control/protección OP-140"),
        ("G-15", "ciguenal", "OP-140", "ALM-PT", "bastidor_12", viajes_pt_anual, dias_prod, "Cigüeñales liberados protegidos a ALM-PT"),
        # Expedición e interfaz montaje
        ("S-01", "logistica_salida", "ALM-PT", "SUP-01-07-OP-OUT", "bastidor_12", round(3 * viajes_pt_anual), dias_ent, "Expedición de producto terminado (3 familias)"),
        ("S-02", "retornables", "SUP-01-07-OP-IN", "ALM-ENT", "bastidor_12_vacio", round(3 * viajes_pt_anual), dias_ent, "Retornables vacíos de descarga/entrega hacia ALM-ENT (pendiente ciclo real)"),
        ("S-03", "interfaz_futura", "ALM-PT", "IF-MONTAJE", "bastidor_12", None, None, "Conexión futura a montaje (fuera del alcance productivo actual)"),
        # Reserva condicional OP-95 (frecuencia base = 0 hasta activación)
        ("COND-01", "condicional", "OP-90", "OP-95", "cuna_no_abrasiva_4", 0, dias_prod, "Camino condicional OP-90 -> OP-95 fuera de línea (freq=0 en caso base)"),
        ("COND-02", "condicional", "OP-95", "OP-100", "cuna_no_abrasiva_4", 0, dias_prod, "Retorno condicional OP-95 -> OP-100 si se activa superacabado; freq=0 en caso base"),
        # Muestreos hacia SUP-03 (cota superior individual para tapa sin agrupación en lote; culata y cigüeñal ND)
        ("Q-S-TAP-CMM", "calidad_muestreo", "TAP-04", "SUP-03", "muestra_individual", viajes_tapa_cmm, dias_prod, "Auditoría CMM de tapa (c/20 piezas; cota superior sin agrupación en lote de traslado)"),
        ("Q-S-TAP-EXT", "calidad_muestreo", "TAP-03", "SUP-03", "muestra_individual", viajes_tapa_ext, dias_prod, "Auditoría gravimétrica de tapa tras lavado TAP-03 (c/300 piezas; cota superior sin agrupación)"),
        ("Q-S-CUL", "calidad_muestreo", "CUL-04", "SUP-03", "ND", None, None, "Auditoría de culata hacia SUP-03 (lote/frecuencia abiertos en ruta: ND)"),
        ("Q-S-CIG-120", "calidad_muestreo", "OP-120", "SUP-03", "ND", None, None, "Auditoría gravimétrica galerías cigüeñal hacia SUP-03 (frecuencia ND)"),
        ("Q-S-CIG-140", "calidad_muestreo", "OP-140", "SUP-03", "ND", None, None, "Auditoría metrológica cigüeñal hacia SUP-03 (frecuencia ND)"),
        # Cuarentenas (frecuencia ND; tasa 1-eta = 0,94% es cota de no conformidad sin tasa de retrabajo)
        ("QT-01", "cuarentena", "REC-AL", "Q-REC-AL", "bandeja_o_bastidor", None, None, "Retención entrada aluminio (frecuencia ND)"),
        ("QT-02", "cuarentena", "OP-10", "Q-REC-FE", "bandeja_o_bastidor", None, None, "Retención entrada forja acero (frecuencia ND)"),
        ("QT-03", "cuarentena", "CUL-04", "Q-CUL", "bandeja_4", None, None, "Cuarentena final culata (frecuencia ND; rechazo base 1-eta=0,94%)"),
        ("QT-04", "cuarentena", "TAP-04", "Q-TAP", "bandeja_4", None, None, "Cuarentena final tapa (frecuencia ND; rechazo base 1-eta=0,94%)"),
        ("QT-05A", "cuarentena", "OP-90", "Q-CIG-90", "cuna_no_abrasiva_4", None, None, "Retención en proceso PC-CIG-6 junto a OP-90 (frecuencia ND)"),
        ("QT-05B", "cuarentena", "OP-120", "Q-CIG-120", "cuna_no_abrasiva_4", None, None, "Retención en proceso junto a lavado de galerías OP-120 (frecuencia ND)"),
        ("QT-05C", "cuarentena", "OP-140", "Q-CIG-FIN", "cuna_no_abrasiva_4", None, None, "Cuarentena final cigüeñal OP-140 (frecuencia ND; rechazo base 1-eta=0,94%)"),
        # Residuos segregados hacia SUP-05-06
        ("W-01", "residuos", "CUL-01", "SUP-05-06", "contenedor_500kg", viajes_res_cul, dias_prod, f"Viruta AlSi7MgCu0.5 LER 12 01 03 (~{ton_cul} t/año; cota proxy PF-CUL-02)"),
        ("W-02", "residuos", "TAP-01", "SUP-05-06", "contenedor_500kg", viajes_res_tap, dias_prod, f"Viruta EN AC-46000 LER 12 01 03 (~{ton_tap} t/año)"),
        ("W-03A", "residuos", "OP-30-50", "SUP-05-06", "contenedor_500kg", viajes_res_cig, dias_prod, f"Viruta férrea 42CrMo4 +QT LER 12 01 01 (~{ton_cig} t/año brutos sin partición ponderal definitiva con lodo CBN)"),
        ("W-03B", "residuos", "OP-90", "SUP-05-06", "contenedor_lodos_cbn", None, None, "Lodos de rectificado CBN en aceite integral LER 12 01 14*/18* desde OP-90 a SUP-05-06 (distancia medida; frecuencia ND sin duplicar el tonelaje bruto de W-03A)"),
    ]

    d_I_fn = net_I["distancia_fn"]
    d_U_fn = net_U["distancia_fn"]
    pares = []
    tot_I_dec = Decimal("0.00")
    tot_U_dec = Decimal("0.00")
    tot_I_rt_dec = Decimal("0.00")
    tot_U_rt_dec = Decimal("0.00")
    por_grupo_dec: dict[str, dict[str, Decimal]] = {}

    for pid, grp, src, dst, unit, freq_yr, days_ref, desc in pairs_spec:
        dI = d_I_fn(src, dst)
        dU = d_U_fn(src, dst)
        dI_dec = Decimal(f"{dI:.2f}")
        dU_dec = Decimal(f"{dU:.2f}")
        f_dec = Decimal(freq_yr) if freq_yr is not None else None
        f_day = _r2(f_dec / Decimal(days_ref)) if (f_dec is not None and days_ref) else None
        km_I_dec = (
            (dI_dec * f_dec / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if f_dec is not None
            else None
        )
        km_U_dec = (
            (dU_dec * f_dec / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if f_dec is not None
            else None
        )
        km_I = float(km_I_dec) if km_I_dec is not None else None
        km_U = float(km_U_dec) if km_U_dec is not None else None
        km_I_rt = float((km_I_dec * Decimal(2)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) if km_I_dec is not None else None
        km_U_rt = float((km_U_dec * Decimal(2)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) if km_U_dec is not None else None

        if km_I_dec is not None and km_U_dec is not None:
            tot_I_dec += km_I_dec
            tot_U_dec += km_U_dec
            tot_I_rt_dec += km_I_dec * Decimal(2)
            tot_U_rt_dec += km_U_dec * Decimal(2)
            g = por_grupo_dec.setdefault(grp, {"I": Decimal("0.00"), "U": Decimal("0.00")})
            g["I"] += km_I_dec
            g["U"] += km_U_dec

        pares.append(
            {
                "id": pid,
                "grupo": grp,
                "origen": src,
                "destino": dst,
                "unidad_transferencia": unit,
                "viajes_anuales": "ND" if freq_yr is None else freq_yr,
                "viajes_diarios_medios": "ND" if f_day is None else f_day,
                "distancia_I_m": dI,
                "distancia_U_m": dU,
                "delta_U_menos_I_m": _r2(dU_dec - dI_dec),
                "km_anuales_ida_I": "ND" if km_I is None else km_I,
                "km_anuales_ida_U": "ND" if km_U is None else km_U,
                "km_anuales_ida_y_vuelta_I": "ND" if km_I_rt is None else km_I_rt,
                "km_anuales_ida_y_vuelta_U": "ND" if km_U_rt is None else km_U_rt,
                "descripcion": desc,
            }
        )

    totales = {
        "I": {"km_anuales_ida": float(tot_I_dec), "km_anuales_ida_y_vuelta": float(tot_I_rt_dec)},
        "U": {"km_anuales_ida": float(tot_U_dec), "km_anuales_ida_y_vuelta": float(tot_U_rt_dec)},
    }
    por_grupo = {k: {"I_km_ida": float(v["I"]), "U_km_ida": float(v["U"])} for k, v in por_grupo_dec.items()}
    delta_km_dec = tot_U_dec - tot_I_dec
    pct_dec = (Decimal(100) * delta_km_dec / tot_I_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "metrica": (
            "Camino mínimo ortogonal (Manhattan) sobre red multipuerto en todos los pasillos vehiculares "
            "adyacentes (>= 4,2 m) más puertas directas de 2,00 m en almacén-playa contiguos (S-01, S-02, S-03) "
            "sin troncal interpuesto, ponderado por unidades en sub-bahías; el recorrido interno selectivo de "
            "4,2 m es idéntico en I y U y se cancela en Δ(U - I)."
        ),
        "unidades_transferencia_y_masas": {
            "bastidor_almacen_12": {
                "capacidad_piezas": CARGAS_BASTIDOR_ALMACEN,
                "huella_m": [1.2, 1.0],
                "viajes_anuales_entrada_por_familia": viajes_in_anual,
                "viajes_anuales_salida_por_familia": viajes_pt_anual,
                "estado_evidencia": "dato_registrado",
                "detalle_ciguenal_registrado": {
                    "patron_xyz": list(cig_emb["hipotesis_propuesta"]["patron_xyz"]),
                    "ocupacion_xyz_mm": [round(v, 2) for v in cig_emb["cribado_cajas_sin_utiles"]["ocupacion_xyz_mm"]],
                    "masa_neta_terminado_kg": round(cig_emb["masa_neta_piezas_por_bastidor_kg"], 2),
                    "masa_neta_preforma_aprox_kg": round(12 * m_cig_pf, 1),
                    "interior_bastidor_propio_validado": cig_emb["cribado_cajas_sin_utiles"]["interior_bastidor_propio_validado"],
                    "tara_bastidor_propio_kg": cig_emb["tara_bastidor_propio_kg"],
                },
            },
            "bandeja_interoperacion_4": {
                "capacidad_piezas": CARGAS_BANDEJA_INTEROPERACION,
                "viajes_anuales_por_familia": viajes_bandeja4_anual,
                "carga_neta_culata_kg": [round(4 * m_cul_fin, 1), round(4 * m_cul_pf, 1)],
                "carga_neta_tapa_kg": [round(4 * m_tap_fin, 1), round(4 * m_tap_pf, 1)],
                "carga_neta_ciguenal_kg": [round(4 * m_cig_fin, 1), round(4 * m_cig_pf, 1)],
                "estado_evidencia": "hipotesis_de_diseno",
                "nota": "Alineada con la cesta de 4 piezas de TAP-03; usa cunas no abrasivas tras OP-90 en cigüeñal y exige manutención mecánica RD 487/1997.",
            },
            "cesta_termica_ciguenal_36": {
                "capacidad_piezas": CARGAS_CESTA_CIG_TERMICO,
                "viajes_anuales": viajes_cesta36_anual,
                "estado_evidencia": "dato_registrado",
                "nota": "Restringida al tramo WIP-CIG-2A -> OP-80 -> WIP-CIG-2B -> OP-90 según ruta-tiempos-ciguenal.json.",
            },
            "corrientes_virutas_y_lodos": {
                "culata_AlSi7MgCu0_5": {
                    "viruta_kg_pieza_proxy": viruta_cul_kg,
                    "toneladas_año_proxy": ton_cul,
                    "codigo_ler_candidato": "12 01 03",
                    "limite": "Derivada con proxy PF-CUL-02 vs CUL-E-02 y densidad 2.660 kg/m³.",
                },
                "tapa_EN_AC_46000": {
                    "viruta_kg_pieza": viruta_tap_kg,
                    "toneladas_año": ton_tap,
                    "codigo_ler_candidato": "12 01 03",
                },
                "ciguenal_42CrMo4_QT": {
                    "remocion_bruta_kg_pieza": remocion_cig_kg,
                    "toneladas_año_brutas": ton_cig,
                    "codigos_ler_candidatos": ["12 01 01", "12 01 14*", "12 01 18*"],
                    "limite": "W-03A registra el bruto sin partición ponderal definitiva con el lodo CBN de W-03B (pendiente sobreespesor real 0,30 mm en OP-90).",
                },
                "capacidad_contenedor_estudio_kg": CAPACIDAD_CONTENEDOR_VIRUTA_KG,
                "estado_evidencia": "derivacion_con_hipotesis_de_contenedor",
            },
        },
        "resumen_recorridos_totales_cuantificados": {
            "I_km_anuales_ida": totales["I"]["km_anuales_ida"],
            "U_km_anuales_ida": totales["U"]["km_anuales_ida"],
            "delta_U_menos_I_km_ida": float(delta_km_dec),
            "diferencia_porcentual_U_vs_I": float(pct_dec),
            "I_km_anuales_ida_y_vuelta_2x": totales["I"]["km_anuales_ida_y_vuelta"],
            "U_km_anuales_ida_y_vuelta_2x": totales["U"]["km_anuales_ida_y_vuelta"],
            "por_grupo_km_ida": por_grupo,
            "nota_interpretacion": (
                "Con almacenes adosados directamente a fachada de muelles y paso directo de 2,00 m en S-01/S-02/S-03 "
                "(150,00 km/año simétricos en expedición y retornables vacíos), se invierte el signo frente al modelo "
                "previo con vial troncal interpuesto: I reduce el recorrido anual cuantificado frente a U en -5.021,69 km/año "
                "(41.297,39 frente a 46.319,08 km/año, +12,16 % en U) y mantiene mayor desacoplamiento térmico/CBN entre "
                "OP-70 y OP-90 (24,36 m frente a 6,30 m). El contraste obedece a la adyacencia directa Oeste de I en "
                "recepción/alimentación de culata (L-01..L-04, especialmente ALM-ENT -> CUL-01: 44,33 m en I frente a "
                "148,75 m en U), mientras U conserva ventaja en tapa (ALM-ENT -> TAP-01: 20,30 m frente a 70,85 m), "
                "muestreo a SUP-03 (1.471,77 frente a 3.128,55 km) y residuos (201,38 frente a 341,18 km), además de "
                "recuperar fachada Norte exterior para SUP-03/05-06/04. Incluye solo frecuencias cuantificadas y no "
                "declara superioridad definitiva sin simulación estocástica ni selección de parcela."
            ),
        },
        "matriz_origen_destino": pares,
    }


def analyze_siting_and_height(canonical: dict) -> dict:
    """Evalúa la suficiencia frente a 12.000 m2, techos de parcela y sensibilidad en altura/aéreo."""
    datos = canonical["datos"]
    env = datos["data/emplazamiento/resultados/envolvente-planta-preliminar.json"]
    alm_cfg = datos["data/emplazamiento/almacenamiento-preliminar.json"]["disposicion"]
    ii = {im["id"]: im for im in datos["data/emplazamiento/identificacion-inmuebles.json"]["inmuebles"]}
    ef = {c["espacio_id"]: c for c in datos["data/emplazamiento/encajes-finalistas.json"]["casos"]}

    objetivo_pb_m2 = 29250.0
    objetivo_edif_total_m2 = 30690.0
    elevadas_sup08_m2 = 1440.0

    contraste_parcelas = []
    for c in env["escenario_referencia_entregas_continuadas"]["contraste_parcelas"]:
        eid = c["espacio_id"]
        if eid not in {"ESP-CYL-01", "ESP-ARA-01", "ESP-ARA-03", "ESP-CYL-04"}:
            continue
        techo_pb = c["techo_efectivo_planta_baja_m2"]
        techo_edif = ef[eid].get("techo_maximo_m2")
        if techo_edif is None:
            pf = ii[eid].get("parametros_ficha", {})
            techo_edif = round(c["superficie_parcela_m2"] * pf["edificabilidad_m2_m2"], 2)
        h_max = ii[eid].get("parametros_ficha", {}).get("altura_maxima_m") or ii[eid].get("parametros_ordenanza", {}).get("altura_cubierta_maxima_m")
        if eid == "ESP-CYL-04":
            consecuencia = (
                "Excede tanto su techo de ocupación en planta baja (17.423,55 m², déficit 11.826,45 m²) como su "
                "edificabilidad total (17.456,81 m², déficit 13.233,19 m² sobre 30.690,00 m²) incluso frente a los "
                "19.586,18 m² netos en PB / 21.026,18 m² construidos antes de pasillos, además del límite de 10 m "
                "de altura; inviable en esta configuración sin revisión sustancial."
            )
        elif eid == "ESP-CYL-01":
            consecuencia = (
                "Excede tanto su techo de ocupación en planta baja (21.023,12 m², déficit 8.226,88 m²) como su "
                "edificabilidad máxima (21.023,12 m², déficit 9.666,88 m²) incluso reduciendo almacenes a 5N/3N "
                "(~25.746,66 m² en PB / ~27.186,66 m² construidos); inviable en una sola parcela M2-08..M2-12 sin "
                "replanteo de edificabilidad o parcela adicional."
            )
        else:
            holgura_edif = round(techo_edif - objetivo_edif_total_m2, 2)
            consecuencia = (
                f"Supera su techo de ocupación en planta baja (29.250,00 m², déficit {round(objetivo_pb_m2 - techo_pb, 2):,.2f} m²), "
                f"conservando +{holgura_edif:,.2f} m² de margen sobre la edificabilidad total construida (30.690,00 m² "
                "con P2+P3 de SUP-08); exige elevar estanterías, entreplantas técnicas o ajustar parcela/encaje."
            )
        contraste_parcelas.append(
            {
                "espacio_id": eid,
                "nombre": c["nombre"],
                "parcela_m2": c["superficie_parcela_m2"],
                "techo_ocupacion_pb_m2": techo_pb,
                "techo_edificabilidad_m2": techo_edif,
                "altura_maxima_referencia_m": h_max,
                "nave_objetivo_pb_m2": objetivo_pb_m2,
                "edificabilidad_objetivo_total_m2": objetivo_edif_total_m2,
                "cumple_una_planta_pb_m2": techo_pb >= objetivo_pb_m2,
                "deficit_ocupacion_pb_m2": round(objetivo_pb_m2 - techo_pb, 2),
                "cumple_edificabilidad_total_con_sup08_m2": techo_edif >= objetivo_edif_total_m2,
                "margen_o_deficit_edificabilidad_m2": round(techo_edif - objetivo_edif_total_m2, 2),
                "consecuencia": consecuencia,
            }
        )

    niveles_combos = [(3, 2, "Base vigente"), (4, 2, "Sensibilidad S1"), (4, 3, "Sensibilidad S2"), (5, 3, "Sensibilidad S3")]
    sensibilidad_altura = []
    for n_pt, n_ent, tag in niveles_combos:
        pt = disponer(1607, 3, n_pt, 4.2, alm_cfg)
        ent = disponer(1251, 1, n_ent, 4.2, alm_cfg)
        suma = round(pt["superficie_m2"] + ent["superficie_m2"], 2)
        ahorro = round(10023.18 - suma, 2)
        nave_est = round(objetivo_pb_m2 - ahorro, 2)
        sensibilidad_altura.append(
            {
                "caso": tag,
                "niveles_pt": n_pt,
                "niveles_ent": n_ent,
                "alm_pt_m2": pt["superficie_m2"],
                "alm_pt_lados_m": pt["lados_m"],
                "alm_ent_m2": ent["superficie_m2"],
                "alm_ent_lados_m": ent["lados_m"],
                "suma_almacenes_m2": suma,
                "ahorro_suelo_frente_base_m2": ahorro,
                "nave_estimada_en_una_planta_m2": nave_est,
                "edificabilidad_estimada_con_p2_p3_m2": round(nave_est + elevadas_sup08_m2, 2),
                "verificaciones_pendientes": (
                    "Exige comprobar holgura vertical Y3 (UNE-EN 15620: 100 mm a 6 m, 125 mm a 9 m), "
                    "desplome global phi_uls >= 1/500, Qph, impacto accidental 2,5/1,25 kN y losa (UNE-EN 15512:2021+A1:2024), "
                    "régimen PRSES e inspecciones <= 12 meses (UNE-EN 15635:2010), alcance Ast + >=200 mm, "
                    "gálibo bajo cercha, altura exterior urbanística y sectorización/rociadores RSCIEI (RD 164/2025)."
                    if (n_pt > 3 or n_ent > 2)
                    else "Hipótesis de partida 3N/2N conservada en este encaje (sujeta a UNE-EN 15620/15635 y RSCIEI)."
                ),
            }
        )

    return {
        "antecedente_dos_familias_m2": env["plantillas_distribucion"]["variantes"][0]["caja_interior_superficie_m2"],
        "cajas_provisionales_insuficientes_m2": [12000.0],
        "cajas_provisionales_dimensiones": [[120.0, 100.0], [150.0, 80.0]],
        "contraste_parcelas_finalistas": contraste_parcelas,
        "sensibilidad_altura_almacenes": sensibilidad_altura,
        "nota_tecnica_transporte_aereo": {
            "alcance": (
                "Nota cualitativa de ingeniería; no sustituye el encaje base en una planta. Elevar "
                "únicamente buffers WIP aporta como máximo <= 232 m² de ahorro directo en suelo; una reducción "
                "sustancial de huella requiere elevar estanterías y/o entreplantas técnicas."
            ),
            "referencia_visual_no_normativa": "https://www.youtube.com/watch?v=ZkQfKeqALyE",
            "descripcion": (
                "En plantas de mecanizado automotriz de alta cadencia es práctica habitual elevar sobre el "
                "gálibo libre de operarios el transporte aéreo por monorraíl/pórtico o entreplantas técnicas "
                "para reducir congestión en pasillos terrestres."
            ),
            "verificaciones_obligatorias": [
                "UNE-EN 619:2022 (§4.2.6, §4.20.8.1–4): resguardos/bandejas contra caída de cargas, >= 1,0 m junto a puertas/pasos/escaleras, >= 0,5 m lateral hasta 2,5 m y vertical sobre máquinas/vehículos, y <= 0,2 m/s sobre puestos.",
                "UNE-EN ISO 14122-1/2/3:2017: jerarquía acceso desde suelo/escalera, altura libre >= 2.100 mm, anchura >= 800/1.000 mm, barandillas 1.100 mm desde > 500 mm y rodapié >= 100 mm.",
                "RD 1215/1997 (Anexo II) y RD 164/2025 (RSCIEI): restricción de cargas suspendidas sobre puestos ocupados sin protección, control de energías en altura y compatibilidad con rociadores.",
            ],
        },
    }


def catalog_crossings() -> dict:
    """Identifica explícitamente todos los cruces inevitables, interfases paralelas y sus medidas de mitigación en I y U."""
    return {
        "criterio": (
            "Todos los cruces puntuales inevitables e interfaces paralelas continuas peatón-vehículo quedan "
            "geolocalizados y sujetos a tratamiento físico o de control; ninguno implica validar el flujo ni la "
            "explotación sin simulación estocástica y evaluación de riesgos."
        ),
        "limitaciones_fisicas_implantacion": [
            "La retirada o sustitución de cuerpos de máquina de 5×4 m (CUL-01, TAP-01) a través de ramales de 4,2 m exige ventana de parada y despeje controlado conforme al RD 1215/1997.",
            "En la alternativa I, el paso entre zona aluminio y zona acero emplea pasos peatonales balizados (PED-SUP-E -> PED-N-CIG1..3) sobre TRUNK-AL-C, TRUNK-SEP-FE y TRUNK-N-E; en ambas alternativas SUP-08-OFF abre directamente al Sur y=0 para carga de catering sin cruzar producción.",
            "Tanto en I como en U, OP-95 ocupa una bahía física de reserva puenteada junto a OP-90/OP-100 (freq=0 en caso base), fuera del camino principal hasta eventual activación de superacabado.",
            "Al ubicar SUP-03, SUP-05-06 y SUP-04 en la fachada Norte exterior de ambas configuraciones (en I junto a TRUNK-N-E / fachada Norte y=125 m; en U en y=140..150 m), se resuelve la antigua falta de fachada exterior directa en U.",
        ],
        "interfaces_paralelas_segregacion": [
            {
                "id": "INT-I-01",
                "layout": "I",
                "tramo": "PED-PROD-W (X=124,6..126,1 m) y PED-SUP-N (Y=36,0..37,5 m) || cuerpo principal SUP-08-PB y TRUNK-AL-C",
                "tratamiento": "Barandilla y rodapié de segregación peatón-vehículo entre salida de vestuarios PB y vial TRUNK-AL-C (RD 486/1997).",
            },
            {
                "id": "INT-I-02",
                "layout": "I",
                "tramo": "PED-N-CIG1..3 (X=162,1..163,6 m) || TRUNK-E-INT (X=163,6..168,6 m)",
                "tratamiento": "Defensa física continua entre pasillo peatonal de personal hacia zona acero/apoyos Norte y troncal Este de acceso a ALM-PT.",
            },
            {
                "id": "INT-U-01",
                "layout": "U",
                "tramo": "PED-PROD-W / PED-SUP-N / PED-SUP-W (X=152,8..195,0 m; Y=16,0..37,5 m) || TRUNK-S-E (Y=37,5..42,5 m)",
                "tratamiento": "Barrera física continua / quitamiedos separando acceso peatonal de SUP-08-PB y enlace hacia PED-E frente a TRUNK-S-E (RD 486/1997).",
            },
            {
                "id": "INT-U-02",
                "layout": "U",
                "tramo": "PED-E (X=193,5..195,0 m; Y=37,5..150,0 m) || BR-U4 y enlaces Este CIG-1/2",
                "tratamiento": "Segregación lateral continua en todo el flanco Este con cruces marcados solo en desembocaduras TRUNK-SEP-FE, TRUNK-CIG-M y TRUNK-N.",
            },
        ],
        "cruces_I": [
            {
                "id": "CR-I-01",
                "ubicacion_m": [17.0, 60.4],
                "flujos": ["Transferencia SUP-01-07-OP-IN -> REC-AL / ALM-ENT", "Tráfico en TRUNK-W-REC / TRUNK-W-HOR"],
                "tratamiento": "Regulación de cruce en esquina de recepción aluminio con espejos y prioridad de descarga sin invadir paso directo ALM-ENT ↔ OP-IN.",
            },
            {
                "id": "CR-I-02",
                "ubicacion_m": [54.3, 64.9],
                "flujos": ["Recepción acero/barras hacia OP-10 / WIP-CIG-1", "Tráfico Norte-Sur de aluminio en TRUNK-W-INT (5,0 m)"],
                "tratamiento": "Cruce ortogonal señalizado con prioridad para barras de forja hacia CIG sobre TRUNK-W-INT.",
            },
            {
                "id": "CR-I-03",
                "ubicacion_m": [137.6, 80.5],
                "flujos": ["Contenedores cerrados de viruta Al (CUL-01/TAP-01 -> SUP-05-06)", "Flujo longitudinal de acero en TRUNK-SEP-FE (5,0 m)"],
                "tratamiento": "Contenedores cerrados por lote de viruta de aluminio con horario/franja controlada al cruzar hacia zona Norte.",
            },
            {
                "id": "CR-I-04",
                "ubicacion_m": [162.85, 40.0],
                "flujos": ["Peatones PED-SUP-N / PED-SUP-E -> PED-N-CIG1", "Tráfico vehicular en extremo Este de TRUNK-AL-C (5,0 m)"],
                "tratamiento": "Paso peatonal balizado con barrera de retención y espejo convexo sobre TRUNK-AL-C (RD 486/1997).",
            },
            {
                "id": "CR-I-05",
                "ubicacion_m": [91.0, 93.1],
                "flujos": ["Maniobras cigüeñal OP-70 / OP-60-110 / OP-100 -> OP-90", "Retirada de equipos 5×4 m en ramal BR-CIG (4,2 m)"],
                "tratamiento": "Regulación de prioridad/sentido único alterno sobre BR-CIG (4,2 m) y despeje programado en mantenimiento (RD 1215/1997).",
            },
            {
                "id": "CR-I-06",
                "ubicacion_m": [162.85, 80.5],
                "flujos": ["Peatones PED-SUP-E -> PED-N-CIG1", "Desembocadura Este de TRUNK-SEP-FE (5,0 m)"],
                "tratamiento": "Paso peatonal protegido con quitamiedos y señalización prioritaria en cabecera de TRUNK-SEP-FE.",
            },
            {
                "id": "CR-I-07",
                "ubicacion_m": [162.85, 105.9],
                "flujos": ["Peatones PED-N-CIG2 -> PED-N-CIG3", "Desembocadura Este de TRUNK-N-E (5,4 m)"],
                "tratamiento": "Paso peatonal protegido en encuentro PED-N-CIG / TRUNK-N-E con barrera de retención y control visual en giro.",
            },
        ],
        "cruces_U": [
            {
                "id": "CR-U-01",
                "ubicacion_m": [6.0, 79.9],
                "flujos": ["Muelles Oeste salida OUT (Sur) y entrada IN (Norte)"],
                "tratamiento": "Separación física interior de 5,0 m (TRUNK-DIV-W) entre ambos grupos de muelles con acceso directo sin vial entre almacén y playa; riesgo operativo remanente en playa exterior común de camiones.",
            },
            {
                "id": "CR-U-02",
                "ubicacion_m": [60.4, 84.15],
                "flujos": ["Recepción aluminio SUP-01-07-OP-IN -> REC-AL", "Tráfico en TRUNK-MID1 (5,0 m)"],
                "tratamiento": "Paso balizado sobre TRUNK-MID1 respetando paso directo ALM-ENT ↔ OP-IN al Oeste.",
            },
            {
                "id": "CR-U-03",
                "ubicacion_m": [109.9, 89.9],
                "flujos": ["Retornos aluminio TAP-01/CUL-04/TAP-04 hacia ALM-PT", "Tráfico transversal en TRUNK-MID2 / BR-CORE"],
                "tratamiento": "Regulación de intersección en eje TRUNK-MID2 manteniendo segregación física frente a cigüeñal al Norte.",
            },
            {
                "id": "CR-U-04",
                "ubicacion_m": [135.0, 123.9],
                "flujos": ["Reentrada acabada OP-100 -> WIP-CIG-3 -> OP-120 (cunas no abrasivas)", "Flujo paralelo OP-60-110 -> OP-70 y lodos CBN OP-90 -> SUP-05-06"],
                "tratamiento": "Flujo regulado y segregado por contenedor/cuna dentro de la pierna acero sobre eje TRUNK-CIG-M (5,8 m) sin invadir la zona aluminio.",
            },
            {
                "id": "CR-U-05",
                "ubicacion_m": [156.75, 40.0],
                "flujos": ["Peatones salida PB vestuarios PED-PROD-W / PED-SUP-W hacia producción", "Tráfico vehicular en TRUNK-S-E (5,0 m)"],
                "tratamiento": "Paso peatonal balizado con barrera de retención y espejo convexo junto al acceso Sur de CUL-01 (RD 486/1997).",
            },
            {
                "id": "CR-U-06",
                "ubicacion_m": [194.25, 110.5],
                "flujos": ["Peatones corredor PED-E", "Desembocadura Este de TRUNK-SEP-FE (5,0 m)"],
                "tratamiento": "Paso peatonal perimetral Este protegido por quitamiedos en cabecera de TRUNK-SEP-FE.",
            },
            {
                "id": "CR-U-07",
                "ubicacion_m": [194.25, 123.9],
                "flujos": ["Peatones corredor PED-E hacia zona Norte acero/apoyos", "Desembocaduras Este de TRUNK-CIG-M y TRUNK-N"],
                "tratamiento": "Paso balizado y protegido en encuentros PED-E / TRUNK-CIG-M / TRUNK-N con señalización de prioridad.",
            },
        ],
    }


def _svg_for_layout(layout: dict, crossings_list: list[dict] | None = None, scale: float = 4.0) -> str:
    """Construye el SVG interactivo a escala exacta para un layout (I o U) con marcadores de cruce."""
    L, W = layout["largo_m"], layout["ancho_m"]
    vw, vh = round(L * scale), round(W * scale)
    palette = {
        "aluminio": ("#d8eef6", "#2b6f8a"),
        "acero": ("#fbe4d5", "#a84c20"),
        "condicional": ("#fef2c0", "#9c7000"),
        "almacen": ("#e5eaee", "#4d6070"),
        "entrada": ("#dff3e4", "#2f7a43"),
        "salida": ("#e2e8fa", "#3454a8"),
        "calidad": ("#efe2fa", "#6c39a3"),
        "residuos": ("#f8e0e0", "#a12f2f"),
        "apoyo": ("#eaeaf8", "#505694"),
        "personas": ("#faecd8", "#8f5b14"),
        "vehiculos": ("#f3f5f7", "#cbd4dc"),
        "peaton": ("#d4f0c8", "#4f8d38"),
    }
    group_layer = {
        "aluminio": "aluminio",
        "acero": "acero",
        "condicional": "condicional",
        "almacen": "almacenes",
        "entrada": "logistica",
        "salida": "logistica",
        "calidad": "apoyos",
        "residuos": "residuos",
        "apoyo": "apoyos",
        "personas": "personas",
        "vehiculos": "pasillos",
        "peaton": "peatones",
    }
    rects = []
    ordered = sorted(layout["elementos"], key=lambda e: 0 if e["categoria"] == "aisle" else 1)
    for el in ordered:
        x = round(el["x_m"] * scale, 1)
        y = round((W - (el["y_m"] + el["alto_m"])) * scale, 1)
        w = round(el["ancho_m"] * scale, 1)
        h = round(el["alto_m"] * scale, 1)
        fill, stroke = palette.get(el["corriente"], ("#eee", "#666"))
        layer = group_layer.get(el["corriente"], "otros")
        if el["categoria"] in {"wip", "quarantine"}:
            layer = "wip_cuarentena"
        dash = ' stroke-dasharray="5,3"' if el["categoria"] in {"cond", "quarantine", "wip"} else ""
        stroke_w = "1" if el["categoria"] == "aisle" else "1.6"
        opac = "0.75" if el["categoria"] == "aisle" else "0.95"
        title = escape(f"{el['id']} | {el['etiqueta']} | {el['ancho_m']}×{el['alto_m']} m = {el['superficie_m2']} m²")
        rects.append(
            f'<g class="map-item" data-layer="{layer}" data-id="{escape(el["id"])}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{stroke_w}" fill-opacity="{opac}"{dash}><title>{title}</title></rect>'
        )
        if el["categoria"] != "aisle" and w >= 24 and h >= 14:
            tx = round(x + w / 2.0, 1)
            ty = round(y + h / 2.0 + 3.0, 1)
            font_sz = 9 if w >= 70 and h >= 28 else 6.8
            lbl = escape(el["id"] if w < 62 else el["etiqueta"])
            rects.append(
                f'<text x="{tx}" y="{ty}" text-anchor="middle" font-size="{font_sz}" '
                f'font-family="system-ui,sans-serif" fill="#1a222b">{lbl}</text>'
            )
        rects.append("</g>")

    for cr in crossings_list or []:
        cx = round(min(max(cr["ubicacion_m"][0] * scale, 14.0), vw - 14.0), 1)
        cy = round(min(max((W - cr["ubicacion_m"][1]) * scale, 14.0), vh - 14.0), 1)
        ctitle = escape(f"{cr['id']} | {' vs '.join(cr['flujos'])} | {cr['tratamiento']}")
        rects.append(
            f'<g class="map-item" data-layer="cruces" data-id="{escape(cr["id"])}">'
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="#b42318" stroke="#fff" stroke-width="1.5"><title>{ctitle}</title></circle>'
            f'<text x="{cx}" y="{round(cy + 14.0, 1)}" text-anchor="middle" font-size="7" font-weight="700" '
            f'font-family="system-ui,sans-serif" fill="#7a1610">{escape(cr["id"])}</text></g>'
        )

    return (
        f'<svg viewBox="0 0 {vw} {vh}" role="img" '
        f'aria-label="Implantación {layout["id"]} a escala ({L}×{W} m, {layout["superficie_bruta_m2"]} m²)">'
        f'<rect x="0" y="0" width="{vw}" height="{vh}" fill="#ffffff" stroke="#22303c" stroke-width="2"/>'
        f'{"".join(rects)}</svg>'
    )


def render_esquema_html(result: dict) -> str:
    """Genera esquema-general.html actualizado a tres familias con planos interactivos I/U, cruces y tablas."""
    prog = result["programa_espacial"]
    layouts = result["layouts"]
    I_lay, U_lay = layouts["I"], layouts["U"]
    od = result["intralogistica_y_distancias"]
    res_od = od["resumen_recorridos_totales_cuantificados"]
    sit = result["envolvente_y_emplazamiento"]
    cruces = result["cruces_inevitables"]

    rows_od = []
    for r in od["matriz_origen_destino"]:
        rows_od.append(
            "<tr>"
            f"<td>{escape(r['id'])}</td>"
            f"<td>{escape(r['origen'])} → {escape(r['destino'])}</td>"
            f"<td>{escape(r['unidad_transferencia'])}</td>"
            f"<td>{r['viajes_anuales']}</td>"
            f"<td>{r['distancia_I_m']:.2f} m</td>"
            f"<td>{r['distancia_U_m']:.2f} m</td>"
            f"<td>{r['km_anuales_ida_I']}</td>"
            f"<td>{r['km_anuales_ida_U']}</td>"
            "</tr>"
        )

    rows_height = []
    for hrow in sit["sensibilidad_altura_almacenes"]:
        rows_height.append(
            "<tr>"
            f"<td>{escape(hrow['caso'])}</td>"
            f"<td>PT {hrow['niveles_pt']}N / ENT {hrow['niveles_ent']}N</td>"
            f"<td>{hrow['alm_pt_m2']:.2f} m² ({hrow['alm_pt_lados_m'][0]}×{hrow['alm_pt_lados_m'][1]})</td>"
            f"<td>{hrow['alm_ent_m2']:.2f} m² ({hrow['alm_ent_lados_m'][0]}×{hrow['alm_ent_lados_m'][1]})</td>"
            f"<td>{hrow['suma_almacenes_m2']:.2f} m²</td>"
            f"<td>{hrow['nave_estimada_en_una_planta_m2']:.2f} m²</td>"
            f"<td>{hrow['edificabilidad_estimada_con_p2_p3_m2']:.2f} m²</td>"
            "</tr>"
        )

    rows_parcelas = []
    for p in sit["contraste_parcelas_finalistas"]:
        h_txt = f"{p['altura_maxima_referencia_m']} m" if p["altura_maxima_referencia_m"] is not None else "—"
        rows_parcelas.append(
            "<tr>"
            f"<td>{escape(p['espacio_id'])} · {escape(p['nombre'])}</td>"
            f"<td>{p['parcela_m2']:,.2f} m²</td>"
            f"<td>{p['techo_ocupacion_pb_m2']:,.2f} m²</td>"
            f"<td>{p['techo_edificabilidad_m2']:,.2f} m²</td>"
            f"<td>{escape(h_txt)}</td>"
            f"<td>{escape(p['consecuencia'])}</td>"
            "</tr>"
        )

    rows_cruces = []
    for lay_tag, cr_list in (("I", cruces["cruces_I"]), ("U", cruces["cruces_U"])):
        for cr in cr_list:
            rows_cruces.append(
                "<tr>"
                f"<td>{escape(cr['id'])} ({lay_tag})</td>"
                f"<td>({cr['ubicacion_m'][0]:.2f}, {cr['ubicacion_m'][1]:.2f}) m</td>"
                f"<td>{escape(' vs '.join(cr['flujos']))}</td>"
                f"<td>{escape(cr['tratamiento'])}</td>"
                "</tr>"
            )

    sup08 = next(s for s in prog["apoyos"] if s["id"] == "SUP-08")
    sup08_pl = sup08["desglose_plantas"]
    sup08_cap = sup08["base_aforo_y_plantilla_diseno"]
    p2 = sup08_pl["P2_oficina_ingenieros_y_rrhh"]
    p3 = sup08_pl["P3_direccion_ingenieros_senior_economia_ade_finanzas"]
    rows_sup08_html = "".join(
        f"<tr><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(c)}</td><td>{escape(d)}</td></tr>"
        for a, b, c, d in [
            (
                "PB · Vestuarios, comedor y primeros auxilios",
                sup08_pl["PB"]["geometria_m"],
                f"{sup08_pl['PB']['huella_m2']:,.2f} m²",
                (
                    "Vestuarios H/M (230 m²), duchas incl. PMR (80 m²), aseos H/M/visitas incl. PMR (80 m²), "
                    "botiquín RD 486/1997 (20 m²), recepción/espera (60 m²), núcleo 2 escaleras + ascensor (50 m²), "
                    "pasillo/instalaciones (200 m²), comedor 84 plazas (180 m²) y cocina/office P <= 20 kW con acceso y=0 (60 m²)."
                ),
            ),
            (
                "P2 · Oficina ingenieros, RRHH y reuniones",
                p2["geometria_m"],
                f"{p2['superficie_m2']:,.2f} m²",
                (
                    "Oficina de ingenieros en planta abierta (260 m²), sala RRHH (55 m²), salas reuniones grandes (95 m²), "
                    "salas pequeñas de recepción/entrevistas (45 m²), archivo (35 m²), baños separados H/M + PMR (50 m²), "
                    "núcleo vertical (50 m²) y distribuidor/IT (130 m²); 22 puestos fijos."
                ),
            ),
            (
                "P3 · Dirección, ing. senior, Economía, ADE y Finanzas",
                p3["geometria_m"],
                f"{p3['superficie_m2']:,.2f} m²",
                (
                    "Puestos/despachos dirección (140 m²), despachos individuales ing. senior (120 m²), perfiles Economía, "
                    "ADE/Administración (sigla ADI resuelta) y Finanzas (180 m²), apoyo/visitas (65 m²), baños planta + PMR (45 m²), "
                    "archivo (40 m²), núcleo vertical (50 m²) y distribuidor (80 m²); 19 puestos fijos (+ recepción PB = 42)."
                ),
            ),
        ]
    )

    svg_I = _svg_for_layout(I_lay, cruces["cruces_I"])
    svg_U = _svg_for_layout(U_lay, cruces["cruces_U"])
    sol50 = result["solucion_cul01_dedicado_50"]
    i50_lay = sol50["layouts"]["I-50"]
    u50_lay = sol50["layouts"]["U-50"]
    svg_I50 = _svg_for_layout(i50_lay, sol50["cruces_actualizados_I50"])
    svg_U50 = _svg_for_layout(u50_lay, cruces["cruces_U"])

    rows_sol50 = []
    for lid in ("I-50", "U-50"):
        ana = sol50["analisis"][lid]
        d_tr = ana["distancias_traspaso"]
        for k, tag in (("L1_BRUTO_A", "L1 · BRUTO→A"), ("L2_A_CIERRES", "L2 · A→CIERRES")):
            ej = d_tr[k]["eje_m"]
            bo = d_tr[k]["borde_a_borde_m"]
            c15 = next(c for c in ana["sensibilidad_tiempos"]["casos"] if c["velocidad_m_s"] == 1.5 and c["modo"] == "retorno_acoplado_vacia")
            m15 = c15["enlaces"][k]
            rows_sol50.append(
                f"<tr><td>{lid}</td><td>{tag}</td>"
                f"<td>{ej['acceso']:.1f} / {ej['ida']:.1f} / {ej['retorno_base']:.1f} m (acopl. {ej['ciclo_acoplado_vacia']:.1f} m)</td>"
                f"<td>{bo['acceso']:.1f} / {bo['ida']:.1f} / {bo['retorno_base']:.1f} m (acopl. {bo['ciclo_acoplado_vacia']:.1f} m)</td>"
                f"<td>{m15['t_toma_s']:.2f} / {m15['t_entrega_s']:.2f} / {m15['t_vuelta_s']:.2f} s ({m15['ocupacion_enlace_f085_pct']:.2f} % f=0,85)</td>"
                "</tr>"
            )

    pct_res_I = I_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_U = U_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_I50 = i50_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_U50 = u50_lay["resumen_superficies"]["pct_residuo_geometrico"]

    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Encaje espacial de tres familias · I vs U</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:var(--background,#fff);color:var(--foreground,#1d252e);font:14px/1.45 var(--font-sans,system-ui,sans-serif);padding:24px 18px}}
main{{max-width:1180px;margin:auto}}h1{{font-size:24px;margin:0 0 6px}}h2{{font-size:19px;margin:28px 0 10px;border-top:1px solid #d4dbe2;padding-top:18px}}
.sub{{color:#52616e;font-size:13px;margin:0 0 12px}}
.warn{{padding:10px 14px;border:1px solid #d9b87a;background:#fff8eb;border-radius:8px;font-size:12.5px;color:#5c4213;margin-bottom:16px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-bottom:18px}}
.kpi{{padding:12px;border:1px solid #d4dbe2;border-radius:8px;background:#f8fafb}}.kpi strong{{display:block;font-size:17px}}.kpi span{{font-size:12px;color:#52616e}}
.controls{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}}.btn{{padding:6px 11px;border:1px solid #b8c4cf;border-radius:16px;background:#fff;cursor:pointer;font-size:12px}}
.btn[aria-pressed="true"]{{background:#1d252e;color:#fff;border-color:#1d252e}}
.grid-plans{{display:grid;grid-template-columns:1fr;gap:20px}}.grid-plans.both{{grid-template-columns:1fr 1fr}}
.card{{border:1px solid #d4dbe2;border-radius:8px;padding:14px;background:#fcfdfe}}.card svg{{width:100%;height:auto;display:block}}
.hidden{{display:none}}.dim-layer{{opacity:.15}}
table{{width:100%;border-collapse:collapse;font-size:12px}}th,td{{padding:7px 8px;border-bottom:1px solid #dce2e8;text-align:left;vertical-align:top}}th{{background:#f3f6f9}}
.legend{{display:flex;flex-wrap:wrap;gap:10px;font-size:11px;margin:10px 0}}.sw{{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:middle;margin-right:4px;border:1px solid #666}}
</style>
</head>
<body>
<main>
<h1>Programa espacial preliminar de tres familias y contraste a escala I vs U</h1>
<p class="sub">Culata, tapa de culata y cigüeñal · 300.000 piezas buenas/año por familia · Grafo multipuerto Manhattan con paso directo almacén-playa · 43 bloques canónicos</p>
<div class="warn"><strong>Alcance preliminar:</strong> sectorización PCI/RSCIEI (RD 164/2025, incluido sector administrativo independiente &gt; 250 m² para SUP-08), retícula estructural de pilares, patio exterior de tráileres, oferta OEM de CUL-03, nómina industrial oficial pendiente en dimensionado-plantilla.md, ISO 16232:2018 en texto íntegro (catálogo ISO/UNE, vista previa &lt;= 10 % blanco y VDA 19.1 contrastados) y simulación estocástica pendientes. El residuo de empaquetado ({pct_res_I:.2f} % en I / {pct_res_U:.2f} % en U) no equivale a patio ni retícula estructural.</div>

<section class="kpis">
  <div class="kpi"><span>Parque base + reserva OP-95</span><strong>{prog["total_unidades_base"]} + 1 = {prog["superficie_produccion_base_m2"]:,.2f} / {prog["superficie_produccion_con_op95_m2"]:,.2f} m²</strong><span>94 aluminio + 30 cigüeñal base · OP-95 (42,25 m²) condicional</span></div>
  <div class="kpi"><span>Almacenes en fachada de muelles (3N PT / 2N ENT)</span><strong>{prog["superficie_almacenes_m2"]:,.2f} m²</strong><span>107,4×65,4 m + 57,9×51,8 m · paso directo 2,00 m sin troncal interpuesto</span></div>
  <div class="kpi"><span>Programa neto (PB / construido con SUP-08 3P)</span><strong>{prog["superficie_funcional_neta_total_m2"]:,.2f} / {prog["superficie_funcional_construida_total_m2"]:,.2f} m²</strong><span>PB 19.586,18 m² + P2/P3 1.440,00 m² · supera 12.000 m²</span></div>
  <div class="kpi"><span>Envolvente común I y U (PB / construida total)</span><strong>{I_lay["superficie_bruta_m2"]:,.2f} / {I_lay["superficie_construida_total_m2"]:,.2f} m²</strong><span>I: 234×125 m · U: 195×150 m (paridad bruta)</span></div>
  <div class="kpi"><span>Recorrido anual cuantificado (ida)</span><strong>I: {res_od["I_km_anuales_ida"]:,.2f} km · U: {res_od["U_km_anuales_ida"]:,.2f} km</strong><span>Δ U vs I: {res_od["diferencia_porcentual_U_vs_I"]:+.2f} % (ida y vuelta 2×: {res_od["I_km_anuales_ida_y_vuelta_2x"]:,.2f} vs {res_od["U_km_anuales_ida_y_vuelta_2x"]:,.2f} km)</span></div>
</section>

<div class="controls" aria-label="Selector de vista">
  <button class="btn view-btn" data-view="both" aria-pressed="true">Comparar I y U</button>
  <button class="btn view-btn" data-view="I" aria-pressed="false">Solo I (234×125 m)</button>
  <button class="btn view-btn" data-view="U" aria-pressed="false">Solo U (195×150 m)</button>
</div>
<div class="controls" aria-label="Filtros de capa">
  <button class="btn layer-btn" data-layer="all" aria-pressed="true">Todas las capas</button>
  <button class="btn layer-btn" data-layer="aluminio" aria-pressed="false">Aluminio (CUL + TAP)</button>
  <button class="btn layer-btn" data-layer="acero" aria-pressed="false">Acero (CIG)</button>
  <button class="btn layer-btn" data-layer="condicional" aria-pressed="false">OP-95 Condicional</button>
  <button class="btn layer-btn" data-layer="wip_cuarentena" aria-pressed="false">WIP y Cuarentenas</button>
  <button class="btn layer-btn" data-layer="residuos" aria-pressed="false">Residuos (SUP-05-06)</button>
  <button class="btn layer-btn" data-layer="peatones" aria-pressed="false">Peatones y SUP-08</button>
  <button class="btn layer-btn" data-layer="cruces" aria-pressed="false">Cruces inevitables</button>
</div>

<div class="legend">
  <span><i class="sw" style="background:#d8eef6;border-color:#2b6f8a"></i>Aluminio (CUL/TAP)</span>
  <span><i class="sw" style="background:#fbe4d5;border-color:#a84c20"></i>Acero (CIG)</span>
  <span><i class="sw" style="background:#fef2c0;border-color:#9c7000"></i>OP-95 Condicional</span>
  <span><i class="sw" style="background:#e5eaee;border-color:#4d6070"></i>Almacenes 3N/2N</span>
  <span><i class="sw" style="background:#eaeaf8;border-color:#505694"></i>Apoyos / SUP-03..04</span>
  <span><i class="sw" style="background:#f8e0e0;border-color:#a12f2f"></i>SUP-05-06 Residuos</span>
  <span><i class="sw" style="background:#d4f0c8;border-color:#4f8d38"></i>Peatones (1,5 m)</span>
  <span><i class="sw" style="background:#b42318;border-color:#fff;border-radius:50%"></i>Cruces (CR-I/U)</span>
</div>

<section class="grid-plans both" id="plans">
  <article class="card" id="card-I"><h3>Alternativa I · {I_lay["largo_m"]:.1f} × {I_lay["ancho_m"]:.1f} m (PB 29.250,00 m² · total 30.690,00 m², relación {I_lay["relacion_aspecto"]:.3f}:1 · OP-70↔OP-90: {I_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m)</h3>{svg_I}</article>
  <article class="card" id="card-U"><h3>Alternativa U · {U_lay["largo_m"]:.1f} × {U_lay["ancho_m"]:.1f} m (PB 29.250,00 m² · total 30.690,00 m², relación {U_lay["relacion_aspecto"]:.3f}:1 · OP-70↔OP-90: {U_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m)</h3>{svg_U}</article>
</section>

<h2>Programa del bloque social y oficinas (SUP-08 · 3 plantas = 2.400,00 m²)</h2>
<p class="sub">Hipótesis auditable de plantilla en 3 capas: <strong>{sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["hipotesis_base_diseno_puestos"]} directos/turno</strong> (sensibilidades {sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["sensibilidad_polivalente_sin_desplazamiento"]} y {sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["sensibilidad_reserva_ciclo_H_RES_01"]}) + <strong>{sup08_cap["capa_2_indirectos_taller_por_turno_hipotesis"]["puestos_por_turno"]} indirectos taller/turno</strong> ({sup08_cap["capa_2_indirectos_taller_por_turno_hipotesis"]["total_planta_por_turno"]} planta/turno) + <strong>{sup08_cap["capa_3_oficinas_recepcion_p2_p3_jornada_diurna"]["puestos_fijos_y_uso"]} oficina/dirección/ADE en P2-P3</strong> y {escape(sup08_cap["capa_3_oficinas_recepcion_p2_p3_jornada_diurna"]["concurrencia_externa_visitas_auditorias_catering"])}; comedor <strong>84 plazas</strong> y cocina P &lt;= 20 kW (CTE DB-SI 1 Tabla 2.1, RD 164/2025 art. 4, CTE DB-SI 3, CTE DB-SUA 1/9 y RD 486/1997).</p>
<table><thead><tr><th>Planta</th><th>Geometría</th><th>Superficie</th><th>Estancias principales</th></tr></thead>
<tbody>{rows_sup08_html}</tbody></table>

<h2>Sensibilidad de almacenamiento por altura de estantería</h2>
<p class="sub">Elevar solo buffers WIP ahorra &lt;= 232 m²; reducir huella requiere elevar estanterías y/o entreplantas. <a href="https://www.youtube.com/watch?v=ZkQfKeqALyE" target="_blank" rel="noopener">Referencia visual ilustrativa no normativa</a> de transporte aéreo elevado, condicionada a UNE-EN 619:2022, UNE-EN ISO 14122-1/2/3:2017, RD 1215/1997 y RD 164/2025.</p>
<table><thead><tr><th>Caso</th><th>Niveles</th><th>ALM-PT</th><th>ALM-ENT</th><th>Suma almacenes</th><th>Nave aprox. PB</th><th>Construido incl. P2+P3</th></tr></thead>
<tbody>{"".join(rows_height)}</tbody></table>

<h2>Contraste con techos de parcelas finalistas</h2>
<table><thead><tr><th>Candidatura</th><th>Parcela</th><th>Techo PB</th><th>Edificabilidad total</th><th>H máx.</th><th>Consecuencia</th></tr></thead>
<tbody>{"".join(rows_parcelas)}</tbody></table>

<h2>Catálogo de cruces inevitables y mitigaciones (CR-I-* y CR-U-*)</h2>
<table><thead><tr><th>ID</th><th>Coordenadas</th><th>Flujos implicados</th><th>Tratamiento propuesto</th></tr></thead>
<tbody>{"".join(rows_cruces)}</tbody></table>

<h2>Matriz comparativa de distancias Manhattan multipuerto y flujo anual</h2>
<p class="sub">Puertos ubicados en los centroides de frente de cada célula/sub-bahía; <strong>Q-S-TAP-CMM (15.174 viajes/año) y Q-S-TAP-EXT (1.012 viajes/año) representan cada una una cota superior sin agrupación en lote de traslado</strong>; W-03B mide distancia con frecuencia ND sin duplicar la masa bruta de W-03A.</p>
<table><thead><tr><th>ID</th><th>Origen → Destino</th><th>Unidad</th><th>Viajes/año</th><th>Dist. I</th><th>Dist. U</th><th>km/año I</th><th>km/año U</th></tr></thead>
<tbody>{"".join(rows_od)}</tbody></table>

<h2>Variante de 50 centros dedicados en CUL-01 (I-50 vs U-50 · 9+21+20 sin mezcla de amarres)</h2>
<p class="sub">Resuelve el bloqueo dentro de la misma envolvente bruta de 29.250,00 m² PB / 30.690,00 m² construidos (19.834,18 m² netos funcionales en PB incluyendo 4 esperas ESP-CUL-* de 6×4 m y BASE-MAN-CUL de 24 m²; residuo {pct_res_I50:.2f} % en I-50 / {pct_res_U50:.2f} % en U-50). Tiempos de traslado mostrados a v = 1,5 m/s en retorno acoplado de cuna vacía como hipótesis paramétrica de estudio (sin NTP 1131 ni oferta OEM; acopio local 8×8 m separado de la atención CNC).</p>
<section class="grid-plans both">
  <article class="card"><h3>I-50 · 234,0 × 125,0 m (9+21+20 dedicados · OP-70↔OP-90: 24,36 m · sep. Al/Fe: 5,0 m)</h3>{svg_I50}</article>
  <article class="card"><h3>U-50 · 195,0 × 150,0 m (9+21+20 dedicados · OP-70↔OP-90: 6,30 m · sep. Al/Fe: 5,0 m)</h3>{svg_U50}</article>
</section>
<table><thead><tr><th>Variante</th><th>Enlace</th><th>Dist. eje (acc/ida/ret)</th><th>Dist. borde-a-borde (acc/ida/ret)</th><th>Misión acoplada v=1,5 m/s (toma/ent/vuelta)</th></tr></thead>
<tbody>{"".join(rows_sol50)}</tbody></table>

<script>
const plans=document.getElementById('plans'),cI=document.getElementById('card-I'),cU=document.getElementById('card-U');
document.querySelectorAll('.view-btn').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.view-btn').forEach(x=>x.setAttribute('aria-pressed','false'));
  b.setAttribute('aria-pressed','true');
  const v=b.dataset.view;
  plans.classList.toggle('both',v==='both');
  cI.classList.toggle('hidden',v==='U');
  cU.classList.toggle('hidden',v==='I');
}}));
document.querySelectorAll('.layer-btn').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.layer-btn').forEach(x=>x.setAttribute('aria-pressed','false'));
  b.setAttribute('aria-pressed','true');
  const l=b.dataset.layer;
  document.querySelectorAll('.map-item').forEach(el=>{{
    const ml=el.dataset.layer;
    const match=l==='all'||ml===l||(l==='peatones'&&ml==='personas');
    el.classList.toggle('dim-layer',!match);
  }});
}}));
</script>
</main>
</body>
</html>
"""


def compute_encaje(canonical: dict | None = None) -> dict:
    """Calcula, valida y reúne el resultado canónico completo del encaje espacial I/U."""
    if canonical is None:
        canonical = load_canonical_inputs()
    program = build_spatial_program(canonical)
    layouts = build_layout_geometries()
    res_I = validate_layout(layouts["I"], program)
    res_U = validate_layout(layouts["U"], program)
    assert layouts["I"]["superficie_bruta_m2"] == layouts["U"]["superficie_bruta_m2"]

    net_I = build_aisle_graph_and_distances(layouts["I"])
    net_U = build_aisle_graph_and_distances(layouts["U"])
    layouts["I"]["resumen_superficies"] = {
        **res_I,
        "nodos_grafo_pasillos": net_I["nodos_grafo"],
        "nodos_hoja_grafo_ejes": net_I["nodos_hoja_grafo_ejes"],
        "ramales_maquina_sin_hojas_en_grafo_ejes": net_I["ramales_maquina_sin_hojas_en_grafo_ejes"],
        "puertas_transferencia_directa_almacen_playa": net_I["puertas_transferencia_directa_almacen_playa"],
    }
    layouts["U"]["resumen_superficies"] = {
        **res_U,
        "nodos_grafo_pasillos": net_U["nodos_grafo"],
        "nodos_hoja_grafo_ejes": net_U["nodos_hoja_grafo_ejes"],
        "ramales_maquina_sin_hojas_en_grafo_ejes": net_U["ramales_maquina_sin_hojas_en_grafo_ejes"],
        "puertas_transferencia_directa_almacen_playa": net_U["puertas_transferencia_directa_almacen_playa"],
    }

    bloqueo_cul01 = bloqueo_encaje_cul01_dedicado(layouts)
    solucion_cul01 = resolver_encaje_cul01_dedicado_50(program, layouts)
    od = build_od_flows_and_distances(canonical, net_I, net_U)
    sit = analyze_siting_and_height(canonical)
    crossings = catalog_crossings()
    norm = canonical["datos"]["data/distribucion-planta/fuentes/normativa-implantacion-iu.json"]

    return {
        "estado": "programa_espacial_iu_preliminar_verificado_en_geometria_y_grafo",
        "alcance": (
            "Programa espacial de tres familias (43 bloques canónicos, PB 19.586,18 m² + P2/P3 SUP-08 1.440,00 m²), "
            "insuficiencia de 12.000 m², contraste en igualdad de área I (234×125 m) vs U (195×150 m) con almacenes "
            "adosados a fachada de muelles y paso directo de 2,00 m, matriz multipuerto Manhattan O-D, sensibilidad "
            "de altura y registro normativo BOE/CTE/INSST + UNE + ISO 16232:2018."
        ),
        "trazabilidad": canonical["huellas"],
        "marco_normativo_y_fuentes": {
            "registro_sql": "data/distribucion-planta/fuentes/normativa-implantacion-iu.json",
            "n_boe_insst_verificadas": len(norm["fuentes_boe_insst_verificadas"]),
            "n_une_verificadas": len(norm["fuentes_une_verificadas"]),
            "normas_une_verificadas": [u["norma"] for u in norm["fuentes_une_verificadas"]],
            "pendientes_texto_integro": [p["norma"] for p in norm["normas_pendientes_acceso_integro"]],
        },
        "programa_espacial": program,
        "bloqueo_cul01_dedicado_50": bloqueo_cul01,
        "solucion_cul01_dedicado_50": solucion_cul01,
        "layouts": layouts,
        "cruces_inevitables": crossings,
        "intralogistica_y_distancias": od,
        "envolvente_y_emplazamiento": sit,
        "limites_y_fuera_de_alcance": [
            "No selecciona parcela ni rehace las maniobras exteriores de EMS/dúo-tráiler.",
            "No selecciona central de fluidos ni fija dotación CMM, nómina industrial oficial de dimensionado-plantilla.md (null) ni tamaño de lotes abiertos en CUL-04/OP-120/OP-140.",
            "No ejecuta simulación estocástica comparativa ni valoración económica; tampoco declara superioridad logística definitiva entre I y U.",
            "Conserva el programa publicado de 48 centros de CUL-01 como referencia agregada; la variante aparte I-50 / U-50 encaja 9+21+20 centros dedicados dentro de 29.250 m² manteniendo velocidades, maniobras fijas y acopio local como hipótesis paramétricas de estudio.",
            "ISO 16232:2018 verificada en catálogo ISO/UNE, vista previa (blanco <= 10 %) y VDA 19.1, pero pendiente de texto íntegro (no se fijan procedimientos cerrados, blancos por método ni temperatura 20 °C en SUP-03).",
            "La sectorización PCI/RSCIEI (RD 164/2025 art. 4 para sector administrativo > 250 m²), comprobación literal completa de CTE DB-SI/SUA y la retícula estructural de pilares permanecen abiertas para ingeniería de detalle.",
            "No edita la memoria TFG_Memoria/.",
        ],
    }


def main() -> None:
    """Ejecuta el cálculo, persiste el JSON canónico en SQLite y regenera el esquema HTML."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida-json", type=Path, default=DEFAULT_OUT_JSON)
    parser.add_argument("--salida-html", type=Path, default=DEFAULT_OUT_HTML)
    args = parser.parse_args()

    resultado = compute_encaje()
    ad.save(args.salida_json, resultado, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n")
    args.salida_html.parent.mkdir(parents=True, exist_ok=True)
    args.salida_html.write_text(render_esquema_html(resultado), encoding="utf-8")

    I_s = resultado["layouts"]["I"]["resumen_superficies"]
    U_s = resultado["layouts"]["U"]["resumen_superficies"]
    od_s = resultado["intralogistica_y_distancias"]["resumen_recorridos_totales_cuantificados"]
    print(f"Programa neto PB: {resultado['programa_espacial']['superficie_funcional_neta_total_m2']:.2f} m2 | Construido: {resultado['programa_espacial']['superficie_funcional_construida_total_m2']:.2f} m2 ({resultado['programa_espacial']['total_unidades_base']} base + 1 OP-95)")
    print(f"I (234x125): blks={I_s['bloques_funcionales_m2']} + ais={I_s['circulacion_total_nave_m2']} + residuo={I_s['residuo_geometrico_empaquetado_y_holgura_m2']}")
    print(f"U (195x150): blks={U_s['bloques_funcionales_m2']} + ais={U_s['circulacion_total_nave_m2']} + residuo={U_s['residuo_geometrico_empaquetado_y_holgura_m2']}")
    print(f"Distancia anual ida: I={od_s['I_km_anuales_ida']} km/yr | U={od_s['U_km_anuales_ida']} km/yr ({od_s['diferencia_porcentual_U_vs_I']:+.2f}%)")


if __name__ == "__main__":
    main()
