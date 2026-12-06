"""Registra la captura de evaluar_secuencia_pistas_fusion en el almacén."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "data/definicion-piezas/resultados/secuencia-pistas-ciguenal-fusion.json"


def main():
    """Verifica la traza de captura y publica la secuencia de preparación de pistas."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    for key in ("source", "stock_data"):
        if datos.digest(ROOT / result[key]) != result[f"{key}_sha256"]:
            raise ValueError(f"Ha cambiado la entrada {key}")
    if (
        hashlib.sha256((ROOT / result["step"]).read_bytes()).hexdigest()
        != result["step_sha256"]
    ):
        raise ValueError("Ha cambiado el STEP de la preforma")
    if (
        result["document_id"] != "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
        or result["version"] != 1
        or result["face_count"] != 176
        or result["preform_face_count"] != 145
        or result["identity_max_area_delta_mm2"] > 0.001
        or result["identity_max_bbox_delta_mm"] > 0.001
        or [step["cut_center_x_mm"] for step in result["steps"]] != [-355, -602, -110]
        or any(step["cut_radii_mm"] != [32.4, 34.5] for step in result["steps"])
        or len(result["final_supports"]) != 3
    ):
        raise ValueError("La captura no supera el control geométrico")
    for step in result["steps"]:
        all_supports = step["supports_before_cut"] + step["supports_after_cut"]
        if (
            step["cut_intersection_objective"]["lumps"]
            or step["objective_minus_state"]["lumps"]
            or any(x["lumps"] for x in step["cut_intersections_active_supports"])
            or any(
                s["face_boolean_errors"] or s["stock_intersection"]["lumps"]
                for s in all_supports
            )
        ):
            raise ValueError("La captura contiene interferencias o errores booleanos")
    if any(
        s["face_boolean_errors"] or s["stock_intersection"]["lumps"]
        for s in result["final_supports"]
    ):
        raise ValueError("La captura contiene errores en apoyos finales")
    script = ROOT / "scripts/definicion_piezas/fusion/evaluar_secuencia_pistas_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = hashlib.sha256(script.read_bytes()).hexdigest()
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
