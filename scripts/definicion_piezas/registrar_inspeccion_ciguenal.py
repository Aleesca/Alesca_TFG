"""Registra la salida JSON temporal de inspeccionar_ciguenal_fusion en SQLite."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "data/definicion-piezas/resultados/censo-exterior-ciguenal-fusion.json"


def main():
    """Verifica la medición y el STEP y publica la inspección de identidad del cuerpo."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    source = ROOT / result["source"]
    if datos.digest(source) != result["source_sha256"]:
        raise ValueError("La medición de referencia ha cambiado")
    step = ROOT / "data/cad/Ciguenal.step"
    if hashlib.sha256(step.read_bytes()).hexdigest() != result["step_sha256"]:
        raise ValueError("El STEP de referencia ha cambiado")
    if (
        result["face_count"] != 176
        or result["comparison"]["differences"]
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
    ):
        raise ValueError("La identidad de la medición no coincide")
    script = ROOT / "scripts/definicion_piezas/fusion/inspeccionar_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = hashlib.sha256(script.read_bytes()).hexdigest()
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
