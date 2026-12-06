"""Distingue residencia y ocupación específica de los lavados propuestos.

Ejecutar con scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_ocupacion_lavado.py.
"""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/fabricacion/soluciones-procesos-posteriores.json"
OUTPUT = ROOT / "data/fabricacion/ocupacion-lavado-preliminar.json"


def main():
    """Publica la residencia y ocupación candidatas del lavado de culata."""
    data = _datos_sqlite.load(SOURCE)["lavado"]
    head = data["culata"]["tiempos_s"]["total"]
    result = {
        "estado": "estimaciones_candidatas_no_adoptadas",
        "fuente": "data/fabricacion/soluciones-procesos-posteriores.json#/lavado",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_ocupacion_lavado.py",
        "culata": {
            "tamano_lote_piezas": 1,
            "residencia_s_pieza": head,
            "ocupacion_recurso_s_pieza": head,
        },
        "hipotesis": "Culata individual procesada pieza a pieza; la duración de la fuente incluye carga.",
        "limites": "Sin solape entre ciclos. No demuestra cabida con útil, carga admisible, caudal en cada pieza, limpieza o capacidad industrial; esas comprobaciones condicionan el uso en planta.",
    }
    _datos_sqlite.save(
        OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(f"Lavado: {head:.1f} s/culata")


if __name__ == "__main__":
    main()
