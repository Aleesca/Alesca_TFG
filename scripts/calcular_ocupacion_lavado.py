"""Distingue residencia y ocupación específica de los lavados propuestos.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_ocupacion_lavado.py.
"""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Data/fabricacion/soluciones-procesos-posteriores.json"
OUTPUT = ROOT / "Data/fabricacion/ocupacion-lavado-preliminar.json"


def main():
    data = _datos_sqlite.load(SOURCE)["lavado"]
    head = data["culata"]["tiempos_s"]["total"]
    crank = data["ciguenal"]["tiempos_s"]["residencia_de_una_pieza"]
    batch = 6
    result = {
        "estado": "estimaciones_candidatas_no_adoptadas",
        "fuente": "Data/fabricacion/soluciones-procesos-posteriores.json#/lavado",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_ocupacion_lavado.py",
        "culata": {"tamano_lote_piezas": 1, "residencia_s_pieza": head,
                   "ocupacion_recurso_s_pieza": head},
        "ciguenal": {"tamano_lote_piezas": batch, "residencia_s_pieza": crank,
                     "ocupacion_recurso_s_lote": crank,
                     "ocupacion_recurso_equivalente_s_pieza": crank / batch},
        "hipotesis": "Culata individual y seis cigüeñales procesados en paralelo; las duraciones de la fuente incluyen carga. La ocupación por pieza divide la ocupación del lote entre seis, no reduce la residencia de una pieza. Los componentes ya incluidos en cada ciclo no se suman de nuevo.",
        "limites": "Lote completo y sin solape entre ciclos. No incluye espera de formación de lote ni preparación compartida no contemplada en la fuente. No demuestra cabida con útil, carga admisible, caudal en cada pieza, limpieza o capacidad industrial; esas comprobaciones condicionan el uso en planta.",
    }
    _datos_sqlite.save(OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(f"Lavado: {head:.1f} s/culata y {crank:.1f} s/lote de {batch}")


if __name__ == "__main__":
    main()
