"""Registra en el almacén la captura de medir_reserva_nariz_fusion."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/reserva-nariz-ciguenal-fusion.json"


def sha(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """Verifica los archivos de la captura y publica el muestreo de reservas de nariz."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado la medición de referencia")
    if any(
        sha(ROOT / name) != digest for name, digest in result["file_sha256"].items()
    ):
        raise ValueError("Han cambiado los STEP medidos")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
        or result["reference_face_count"] != 176
        or result["preform_face_count"] != 133
        or result["identity_max_area_delta_mm2"] > result["identity_area_threshold_mm2"]
        or result["identity_max_bbox_delta_mm"] > result["identity_bbox_threshold_mm"]
        or len(result["samples"]) != 120
        or any(sample["normal_distance_mm"] <= 0 for sample in result["samples"])
    ):
        raise ValueError("La captura no supera el control de identidad y muestras")
    script = ROOT / "scripts/medir_reserva_nariz_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
