"""Registra la captura de evaluar_taladros_rectos_ciguenal_fusion."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/candidata-taladros-ciguenal-fusion.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    for key in ("source", "paths"):
        if datos.digest(ROOT / result[key]) != result[f"{key}_sha256"]:
            raise ValueError(f"Ha cambiado la entrada {key}")
    if sha(ROOT / "data/cad/Ciguenal.step") != result["step_sha256"]:
        raise ValueError("Ha cambiado el STEP de referencia")
    if (result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
            or result["version"] != 1 or result["body"] != "Cuerpo1"
            or result["face_count"] != 176 or result["identity_max_area_delta_mm2"] > 0.001
            or result["identity_max_bbox_delta_mm"] > 0.001
            or [n["id"] for n in result["networks"]]
            != [f"CIG-5-{i}" for i in range(1, 5)]
            or any(n["failed_face_booleans"] or n["tool_lumps"] != 1
                   for n in result["networks"])):
        raise ValueError("La captura no supera la comprobación de identidad y booleanas")
    script = ROOT / "scripts/evaluar_taladros_rectos_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
