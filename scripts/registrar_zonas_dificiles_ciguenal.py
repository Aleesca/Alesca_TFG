"""Registra las comprobaciones Fusion de zonas difíciles y acuerdos R1,5 del cigüeñal."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json"


def sha(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unwrap_fusion_output(raw_text):
    """Extrae el JSON de la captura directa o de la respuesta del conector de Fusion."""
    obj = json.loads(raw_text)
    if "result" in obj and "content" in obj["result"]:
        inner = json.loads(obj["result"]["content"][0]["text"])
        if not inner.get("success", True):
            raise RuntimeError(f"Fusion devolvió error: {inner}")
        return json.loads(inner["message"])
    return obj


def main():
    """Verifica la captura y registra los cribados de acceso y reservas del cigüeñal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "captura",
        type=Path,
        help="Captura JSON directa de Fusion o respuesta de su MCP",
    )
    args = parser.parse_args()
    result = unwrap_fusion_output(args.captura.read_text(encoding="utf-8-sig"))

    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado ciguenal-fusion.json")
    if sha(ROOT / "data/cad/Ciguenal.step") != result["step_orig_sha256"]:
        raise ValueError("Ha cambiado Ciguenal.step")
    if (
        sha(ROOT / "data/cad/estudio/preforma-ciguenal-reservas-axiales.step")
        != result["step_pre_sha256"]
    ):
        raise ValueError("Ha cambiado preforma-ciguenal-reservas-axiales.step")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
        or result["face_count"] != 176
        or result["identity_max_area_delta_mm2"] > 0.001
        or result["identity_max_bbox_delta_mm"] > 0.001
    ):
        raise ValueError("Fallo de identidad del cuerpo")

    if len(result["inner_fillets_R1_5_stock"]) != 17 or any(
        f["min_mm"] <= 2.5 for f in result["inner_fillets_R1_5_stock"]
    ):
        raise ValueError("Reserva insuficiente en acuerdos R1,5")
    if len(result["collars_phi71_stock"]) != 17 or any(
        c["max_mm"] != 0.0 for c in result["collars_phi71_stock"]
    ):
        raise ValueError("Se esperaba reserva nula en collares Ø71")
    if any(c["semi_hit_mm3"] != 0.0 for c in result["crankpin_corridors_34mm"]):
        raise ValueError("Colisión en corredor de muñequillas sobre semiacabado")
    if any(c["semi_hit_mm3"] != 0.0 for c in result["journal_corridors"]):
        raise ValueError("Colisión en corredor de apoyos sobre semiacabado")
    if result["nose_corner_F068_F069"]["prefinish_r18_holder_rev_hit_mm3"] != 0.0:
        raise ValueError("Colisión de soporte en estado previo al acabado de nariz")
    if result["cbn_wheel_500mm_checks"]["wheel_500_j3_w30_8_pz_orig_mm3"] != 0.0:
        raise ValueError("Colisión en muela CBN sobre apoyo")
    if result["cbn_wheel_500mm_checks"]["wheel_500_p1_w37_8_pz_orig_mm3"] != 0.0:
        raise ValueError("Colisión en muela CBN sobre muñequilla")

    script = ROOT / "scripts/evaluar_zonas_dificiles_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
