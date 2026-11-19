"""Registra en el almacén una captura de medir_galerias_ciguenal_fusion."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = (
    ROOT
    / "data/definicion-piezas/resultados/trayectorias-galerias-ciguenal-fusion.json"
)


def sha(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """Contrasta las huellas de entrada y registra las mediciones de galerías."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado la medición de referencia")
    if sha(ROOT / "data/cad/Ciguenal.step") != result["step_sha256"]:
        raise ValueError("Ha cambiado el STEP de referencia")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
        or result["face_count"] != 176
        or result["identity_max_area_delta_mm2"] > result["identity_threshold_area_mm2"]
        or result["identity_max_bbox_delta_mm"] > result["identity_threshold_bbox_mm"]
        or [n["id"] for n in result["networks"]] != [f"CIG-5-{i}" for i in range(1, 5)]
    ):
        raise ValueError("La captura no supera el control de identidad")
    script = ROOT / "scripts/medir_galerias_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
