"""Registra la captura de evaluar_rincon_nariz_fusion en el almacén."""

import argparse
import json
from pathlib import Path

import almacen_datos as datos
from _comun import ROOT, save_json, sha256_path

DEST = (
    ROOT / "data/definicion-piezas/resultados/acceso-rincon-nariz-ciguenal-fusion.json"
)


def main():
    """Verifica la captura y publica el contraste de acceso al rincón de nariz."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado la medición de referencia")
    if any(sha256_path(ROOT / p) != h for p, h in result["step_sha256"].items()):
        raise ValueError("Ha cambiado un STEP de referencia")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
        or result["face_count"] != 176
        or result["preform_face_count"] != 133
        or result["identity_max_area_delta_mm2"] > 0.001
        or result["identity_max_bbox_delta_mm"] > 0.001
        or result["preparation"]["finished_intersection_mm3"] > 1e-6
    ):
        raise ValueError("La captura no supera el control geométrico")
    script = ROOT / "scripts/definicion_piezas/fusion/evaluar_rincon_nariz_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha256_path(script)
    save_json(DEST, result)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
