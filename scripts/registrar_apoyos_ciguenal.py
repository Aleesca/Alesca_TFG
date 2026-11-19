"""Registra la captura de evaluar_apoyos_ciguenal_fusion en el almacén."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/apoyos-preforma-ciguenal-fusion.json"


def sha(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """Verifica la preforma y su STEP antes de registrar las reservas de los apoyos."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado el registro de la preforma")
    if sha(ROOT / result["step"]) != result["step_sha256"]:
        raise ValueError("Ha cambiado el STEP de la preforma")
    if (
        result["preform_face_count"] != 145
        or len(result["rings"]) != 2
        or any(ring["failed_face_operations"] for ring in result["rings"])
    ):
        raise ValueError("La captura no supera el control geométrico")
    script = ROOT / "scripts/evaluar_apoyos_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
