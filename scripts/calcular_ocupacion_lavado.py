"""Distingue residencia y ocupación específica de los lavados propuestos.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_ocupacion_lavado.py.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/fabricacion/soluciones-procesos-posteriores.json"
OUTPUT = ROOT / "data/fabricacion/ocupacion-lavado-preliminar.json"


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8-sig"))["lavado"]
    head = data["culata"]["tiempos_s"]["total"]
    crank = data["ciguenal"]["tiempos_s"]["residencia_de_una_pieza"]
    batch = 6
    result = {
        "estado": "estimaciones_candidatas_no_adoptadas",
        "fuente": "data/fabricacion/soluciones-procesos-posteriores.json#/lavado",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_ocupacion_lavado.py",
        "culata": {"tamano_lote_piezas": 1, "residencia_s_pieza": head,
                   "ocupacion_recurso_s_pieza": head},
        "ciguenal": {"tamano_lote_piezas": batch, "residencia_s_pieza": crank,
                     "ocupacion_recurso_s_lote": crank,
                     "ocupacion_recurso_equivalente_s_pieza": crank / batch},
        "hipotesis": "Culata individual y seis cigüeñales procesados en paralelo; las duraciones de la fuente incluyen carga. La ocupación por pieza divide la ocupación del lote entre seis, no reduce la residencia de una pieza. Los componentes ya incluidos en cada ciclo no se suman de nuevo.",
        "limites": "Lote completo y sin solape entre ciclos. No incluye espera de formación de lote ni preparación compartida no contemplada en la fuente. No demuestra cabida con útil, carga admisible, caudal en cada pieza, limpieza o capacidad industrial; esas comprobaciones condicionan el uso en planta.",
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Lavado: {head:.1f} s/culata y {crank:.1f} s/lote de {batch}")


if __name__ == "__main__":
    main()
