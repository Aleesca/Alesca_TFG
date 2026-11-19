"""Registra la verificación Fusion de la concesión de galerías CIG-5 en el almacén canónico."""

import argparse
import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = (
    ROOT / "data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json"
)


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
    """Verifica la captura y registra las comprobaciones de la concesión de galerías."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "captura",
        type=Path,
        help="Captura JSON directa de Fusion o respuesta de su MCP",
    )
    args = parser.parse_args()
    result = unwrap_fusion_output(args.captura.read_text(encoding="utf-8-sig"))

    if datos.digest(ROOT / result["source"]) != result["source_sha256"]:
        raise ValueError("Ha cambiado la fuente ciguenal-fusion.json")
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
        raise ValueError("Fallo en verificación de identidad del cuerpo de Fusion")

    for net in result["option_c_4straight_approved"]:
        if (
            net["ext_lumps_semi"] != 2
            or net["ext_lumps_pre"] != 2
            or len(net["touched_orig_faces"]) != 2
            or net["pin_circ_edge_min_mm"] < 3.0
            or net["jnl_circ_edge_min_mm"] < 3.0
            or net["holder_16x60_at_8mm_hit_mm3"] != 0.0
            or net["holder_16x60_at_10mm_hit_mm3"] != 0.0
            or min(l["dist_mm"] for l in net["min_ligaments_mm"]) <= 0.0
        ):
            raise ValueError(
                f"La red {net['id']} no cumple las condiciones geométricas de aceptación"
            )

    for pair in result["option_c_inter_network"]:
        if pair["overlap_mm3"] != 0.0 or pair["min_dist_mm"] <= 0.0:
            raise ValueError(f"Interferencia entre redes: {pair}")

    script = ROOT / "scripts/evaluar_concesion_galerias_ciguenal_fusion.py"
    result["script"] = script.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha(script)
    result["decision_usuario"] = (
        "Concesion aprobada por el usuario: 4 taladros rectos pasantes Ø5 mm sin tapones, "
        "reubicando 180 grados cuatro bocas (F095 z=+32->-32, F125 z=-14->-74, F147 z=-14->-74, F155 z=+32->-32)."
    )
    datos.save(DEST, result, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
