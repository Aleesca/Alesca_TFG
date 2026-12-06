"""Recalcula los pesos AHP y sincroniza sus entradas activas."""

import hashlib
import sys
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ponderacion_ahp import ponderar

SOURCE = "data/emplazamiento/juicios-ahp.json"


def main():
    """Resuelve los juicios, sincroniza pesos y guarda sus matrices y huellas."""
    source = ROOT / SOURCE
    result = ponderar(_datos_sqlite.load(source))
    criteria_path = ROOT / "data/emplazamiento/criterios-usuario.json"
    criteria = _datos_sqlite.load(criteria_path)
    if criteria.get("ponderacion", {}).get("metodo") == "ponderacion_directa":
        raise ValueError("Los juicios AHP son un antecedente de la evaluación vigente")
    if set(result["pesos"]) != {r["nombre"] for r in criteria["criterios"]}:
        raise ValueError("Los criterios del AHP no corresponden a las rubricas")
    for row in criteria["criterios"]:
        row["peso"] = result["pesos"][row["nombre"]]
    criteria["ponderacion"] = {
        "entrada": SOURCE,
        "metodo": result["metodo"],
        "estado": result["estado_juicios"],
    }
    _datos_sqlite.save(
        criteria_path,
        criteria,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    matrix_path = ROOT / "data/emplazamiento/comparacion-criterios.json"
    matrix = _datos_sqlite.load(matrix_path)
    for parcel in matrix["parcelas"]:
        for key in ("evaluaciones", "evidencia_criterios"):
            for row in parcel[key]:
                row["peso"] = result["pesos"][row["criterio"]]
    _datos_sqlite.save(
        matrix_path, matrix, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    result["huellas_sha256"] = {
        path: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()
        for path in (
            SOURCE,
            "src/ponderacion_ahp.py",
            "scripts/emplazamiento/calcular_ahp_criterios.py",
        )
    }
    _datos_sqlite.save(
        ROOT / "data/emplazamiento/resultados/ponderaciones-ahp.json",
        result,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )


if __name__ == "__main__":
    main()
