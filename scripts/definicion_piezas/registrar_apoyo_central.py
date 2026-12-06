"""Registra la captura de evaluar_apoyo_central_fusion en el almacén."""

import argparse
import json
from pathlib import Path

import almacen_datos as datos
from _comun import ROOT, save_json, sha256_path

DEST = ROOT / "data/definicion-piezas/resultados/apoyo-central-ciguenal-fusion.json"


def main():
    """Verifica las entradas de la captura y publica el contraste de apoyo central."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    for key in ("source", "stock_data"):
        if datos.digest(ROOT / result[key]) != result[f"{key}_sha256"]:
            raise ValueError(f"Ha cambiado la entrada {key}")
    if sha256_path(ROOT / result["step"]) != result["step_sha256"]:
        raise ValueError("Ha cambiado el STEP de la preforma")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["face_count"] != 176
        or result["preform_face_count"] != 145
        or result["identity_max_area_delta_mm2"] > 0.001
        or result["identity_max_bbox_delta_mm"] > 0.001
        or result["initial_support"]["test"]["errors"]
        or result["intermediate_support"]["test"]["errors"]
    ):
        raise ValueError("La captura no supera el control geométrico")
    script = ROOT / "scripts/definicion_piezas/fusion/evaluar_apoyo_central_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha256_path(script)
    save_json(DEST, result)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
