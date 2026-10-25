"""Recalcula los pesos AHP y sincroniza sus entradas activas."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ponderacion_ahp import ponderar

SOURCE = "data/emplazamiento/juicios-ahp.json"


def main():
    """Resuelve los juicios, sincroniza pesos y guarda sus matrices y huellas."""
    source = ROOT / SOURCE
    result = ponderar(json.loads(source.read_text(encoding="utf-8")))
    criteria_path = ROOT / "data/emplazamiento/criterios-usuario.json"
    criteria = json.loads(criteria_path.read_text(encoding="utf-8"))
    if set(result["pesos"]) != {r["nombre"] for r in criteria["criterios"]}:
        raise ValueError("Los criterios del AHP no corresponden a las rubricas")
    for row in criteria["criterios"]:
        row["peso"] = result["pesos"][row["nombre"]]
    criteria["ponderacion"] = {
        "entrada": SOURCE,
        "metodo": result["metodo"],
        "estado": result["estado_juicios"],
    }
    criteria_path.write_text(
        json.dumps(criteria, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    matrix_path = ROOT / "data/emplazamiento/comparacion-criterios.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    for parcel in matrix["parcelas"]:
        for key in ("evaluaciones", "evidencia_criterios"):
            for row in parcel[key]:
                row["peso"] = result["pesos"][row["criterio"]]
    matrix_path.write_text(
        json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    result["huellas_sha256"] = {
        path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for path in (
            SOURCE,
            "src/ponderacion_ahp.py",
            "scripts/calcular_ahp_criterios.py",
        )
    }
    (ROOT / "results/emplazamiento/ponderaciones-ahp.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
