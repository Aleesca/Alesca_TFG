"""Presupuesta las reservas nominales y el marco ISO 8062-3 de la tapa de culata.

Ejecutar con: scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_reservas_tapa.py
"""

import math
from pathlib import Path

from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
PREFORMA_STEP = ROOT / "data/cad/estudio/preforma-tapa-culata-estudio.step"
ENTREGA_STEP = ROOT / "data/cad/CAD - Piezas/Tapa Culata.step"
AENOR_FUENTE = (
    ROOT
    / "data/fabricacion/fuentes/definicion-piezas/tapa-culata-aenor-2026-11-07.json"
)
DEST = ROOT / "data/fabricacion/resultados/presupuesto-reservas-tapa.json"

DENSIDAD_KG_DM3 = 2.75
GRAVEDAD_M_S2 = 9.80665
ANGULO_CUNA_DEG = 8.0


def _propiedades_step(ruta):
    """Calcula volumen, masa nominal, peso y centro de gravedad CAD y máquina de un STEP."""
    lector = STEPControl_Reader()
    if lector.ReadFile(str(ruta)) != IFSelect_RetDone:
        raise RuntimeError(f"No se pudo leer {ruta}")
    lector.SetSystemLengthUnit(1.0)
    if not lector.TransferRoot(1):
        raise RuntimeError(f"No se pudo transferir {ruta}")
    forma = lector.Shape(1)
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(forma, props, True, True, False)
    vol_cm3 = float(props.Mass()) / 1000.0
    cg = props.CentreOfMass()
    cg_cad = [float(cg.X()), float(cg.Y()), float(cg.Z())]
    cs = math.cos(math.radians(ANGULO_CUNA_DEG))
    sn = math.sin(math.radians(ANGULO_CUNA_DEG))
    cg_maq = [
        cg_cad[0],
        cg_cad[1] * cs - cg_cad[2] * sn,
        cg_cad[1] * sn + cg_cad[2] * cs,
    ]
    masa_kg = vol_cm3 * DENSIDAD_KG_DM3 / 1000.0
    return {
        "volumen_cm3": round(vol_cm3, 6),
        "masa_kg": round(masa_kg, 4),
        "peso_N": round(masa_kg * GRAVEDAD_M_S2, 3),
        "cg_cad_mm": [round(v, 3) for v in cg_cad],
        "cg_maquina_8deg_mm": [round(v, 3) for v in cg_maq],
    }


def _presupuesto_zona(
    nominal, var_entrada, localizacion, alabeo_controlado, saneado, acabado
):
    """Calcula el remanente positivo tras descontar variaciones, saneado y acabado."""
    consumo = round(
        var_entrada + localizacion + alabeo_controlado + saneado + acabado, 6
    )
    margen = round(nominal - consumo, 6)
    return {
        "nominal_mm": nominal,
        "variacion_entrada_mm": var_entrada,
        "localizacion_3_2_1_mm": localizacion,
        "alabeo_y_flexion_controlados_mm": alabeo_controlado,
        "saneado_piel_hpdc_mm": saneado,
        "acabado_asignado_mm": acabado,
        "consumo_total_mm": consumo,
        "margen_o_remanente_mm": margen,
        "reserva_minima_recepcion_mm": round(nominal - var_entrada, 3),
    }


def main():
    """Calcula propiedades físicas exactas, marco ISO 8062-3:2023 y presupuesto de reservas de la tapa."""
    preforma = _propiedades_step(PREFORMA_STEP)
    entrega = _propiedades_step(ENTREGA_STEP)
    viruta_cm3 = round(preforma["volumen_cm3"] - entrega["volumen_cm3"], 4)
    viruta_kg = round(preforma["masa_kg"] - entrega["masa_kg"], 4)

    iso_8062_3 = {
        "norma": "UNE-EN ISO 8062-3:2023",
        "identificador_aenor": "N0072273",
        "lectura_directa": "Visor AENORmás ULE (sesión abierta, páginas 17, 18, 21, 23, 24, 28, 29, 30).",
        "mayor_dimension_mm": 566.90,
        "tramo_tabla_7_y_12": "> 400 mm a <= 630 mm",
        "dctg_anexo_A1_moldeo_presion_aleaciones_ligeras_gt500mm": {
            "clase_ordinaria_nota_b": "DCTG 9",
            "clase_compleja_nota_b": "DCTG 10",
            "tabla_7_400_a_630_DCTG9_mm": 3.6,
            "tabla_7_400_a_630_DCTG10_mm": 5.0,
        },
        "espesor_pared_capitulo_9": {
            "regla": "Por defecto, la tolerancia de espesor de pared en DCTG 1..15 sube una clase respecto a DCTG general.",
            "espesor_acabado_mm": 10.00,
            "espesor_bruto_preforma_mm": 11.50,
            "tramo_tabla_7_bruto": "> 10 mm a <= 16 mm",
            "DCTG10_total_mm": 2.2,
            "DCTG10_simetrica_mm": "+/-1.10",
            "DCTG11_total_mm": 3.0,
            "nota_7_2_disposicion_asimetrica": (
                "ISO 8062-3:2023 §7.2 Nota 4 reconoce que en moldeo a presión se aplica a menudo disposición "
                "asimétrica de tolerancias. Con DCTG 10 simétrica (±1,10 mm sobre 11,50 mm), el extremo inferior "
                "10,40 mm (s=0,40 mm) no limpiaría tras localización y planitud; por ello se exige especificación "
                "asimétrica +1,10 / −0,40 mm sobre 11,50 mm (s_min = 1,10 mm desde datum A)."
            ),
        },
        "gctg_anexo_A3_y_tabla_9_planitud": {
            "clase_moldeo_presion_nota_b": "GCTG 3 (ordinaria sin correderas laterales) / GCTG 4 (compleja o con correderas)",
            "tramo_tabla_9": "> 300 mm a <= 1000 mm",
            "GCTG3_planitud_mm": 0.9,
            "GCTG4_planitud_mm": 1.4,
        },
        "rmag_anexo_B1_y_tabla_12": {
            "rango_recomendado_aleaciones_ligeras_presion": "RMAG B a D",
            "celdas_400_a_630_mm": {"RMAG_B": 0.8, "RMAG_C": 1.1, "RMAG_D": 1.5},
            "clase_adoptada": "RMAG D = 1,5 mm",
            "limite_piel_hpdc": (
                "En aluminio inyectado HPDC la pasada de planeado debe mantenerse <= 1,5 mm nominales "
                "(con máximo en pieza <= 2,6 mm bajo +1,10 mm) para no perforar la piel densa superficial "
                "y exponer microporosidad subsuperficial de gas."
            ),
        },
    }

    presupuesto = {
        "TAP_1_junta_axial": {
            **_presupuesto_zona(
                nominal=1.50,
                var_entrada=0.40,
                localizacion=0.25,
                alabeo_controlado=0.25,
                saneado=0.20,
                acabado=0.15,
            ),
            "nota": (
                "Pasada única ap=1,5 mm en R245 (el saneado y acabado se consumen dentro de la propia pasada "
                "frente a planitud global <= 0,05 mm). Requiere contrapunto central en F139/F140 para limitar "
                "la flecha bajo JI1/JI2 (< 0,02 mm) dentro de la partida de alabeo/flexión controlada (0,25 mm)."
            ),
        },
        "TAP_2_taladros_radial": {
            **_presupuesto_zona(
                nominal=1.50,
                var_entrada=0.25,
                localizacion=0.25,
                alabeo_controlado=0.20,
                saneado=0.20,
                acabado=0.20,
            ),
            "nota": (
                "Prenúcleo Ø7,0 mm a Ø10,0 mm (1,50 mm radial): variación de prenúcleo 0,25 mm + descentrado/posición "
                "0,25 mm + localización 3-2-1 0,20 mm + saneado P1 (Ø7->Ø8, ap=0,50 mm) + acabado P3 (Ø9,6->Ø10, "
                "ap=0,20 mm) dejan 0,40 mm de remanente absorbido en desbaste P2 (ap=0,80 mm)."
            ),
        },
        "criterio_parada_PC_TAP_1": {
            "desigualdad": "s_min_medido_desde_A - U_dim >= 1,10 mm (y prenúcleos Ø7 <= 7,50 mm en recepción)",
            "U_dim_max_mm": 0.05,
            "valor_aceptacion_en_medida_mm": 1.15,
            "nota": "Evita no-clean-up en las 9 caras coplanarias de junta; sin liberación por promedio de lote.",
        },
    }

    payload = {
        "alcance": "Propiedades másicas exactas de preforma/entrega, verificación ISO 8062-3:2023 y presupuesto formal de reservas de la tapa de culata.",
        "fuentes": [
            PREFORMA_STEP.relative_to(ROOT).as_posix(),
            ENTREGA_STEP.relative_to(ROOT).as_posix(),
            AENOR_FUENTE.relative_to(ROOT).as_posix(),
        ],
        "fuentes_sha256": {
            "preforma": datos.digest(PREFORMA_STEP),
            "entrega": datos.digest(ENTREGA_STEP),
            "aenor": datos.digest(AENOR_FUENTE),
        },
        "propiedades_fisicas_AC46000": {
            "densidad_nominal_kg_dm3": DENSIDAD_KG_DM3,
            "preforma_entrada": preforma,
            "pieza_entrega": entrega,
            "viruta_eliminada_cm3": viruta_cm3,
            "viruta_eliminada_kg": viruta_kg,
            "fraccion_arranque_porcentaje": round(
                100.0 * viruta_cm3 / preforma["volumen_cm3"], 3
            ),
        },
        "marco_normativo_iso_8062_3": iso_8062_3,
        "presupuesto_zonas_mm": presupuesto,
    }
    datos.save(DEST, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
