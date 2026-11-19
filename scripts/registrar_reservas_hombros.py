"""Registra la captura de evaluar_reservas_hombros_fusion en el almacén."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"


def sha(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """Verifica las entradas y registra las reservas y accesos de los hombros."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado la medición de referencia")
    if any(sha(ROOT / path) != h for path, h in result["step_sha256"].items()):
        raise ValueError("Ha cambiado un STEP de referencia")
    if sha(ROOT / result["export"]["path"]) != result["export"]["sha256"]:
        raise ValueError("Ha cambiado el STEP exportado")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["body"] != "Cuerpo1"
        or result["face_count"] != 176
        or result["candidate_lumps"] != 1
        or result["identity_max_area_delta_mm2"] > 0.001
        or result["identity_max_bbox_delta_mm"] > 0.001
        or len(result["specs"]) != 18
        or len(result["samples"]) != 184
        or any(s["candidate_at_0_499_mm_state"] != 0 for s in result["samples"])
        or any(c["lumps"] for c in result["export"]["comparisons"].values())
        or len(result["drill_after_facing"]["rows"]) != 10
    ):
        raise ValueError("La captura no supera el control geométrico")
    script = ROOT / "scripts/evaluar_reservas_hombros_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
