"""Tiempo ideal de avance de las ocho bocas, con la consulta registrada.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_tiempos_taladros_ciguenal.py.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEOMETRY = ROOT / "data/fabricacion/comprobacion-conductos.json"
CATALOG = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
OUTPUT = ROOT / "data/fabricacion/tiempos-taladros-ciguenal-preliminares.json"


def main():
    geom = json.loads(GEOMETRY.read_text(encoding="utf-8-sig"))
    catalog = json.loads(CATALOG.read_text(encoding="utf-8-sig"))
    recommendation = catalog["consultas"][1]["resultado_unico"]
    feed = recommendation["vf_mm_min"]
    assert recommendation["referencia"] == "861.1-0500-100A1-GM GC34" and feed > 0
    bores = []
    for network in geom["redes"]:
        for bore in network["bocas"]["ensayos_previos"]:
            distance = math.dist(bore["punto_mm"], bore["nudo_mm"])
            cylindrical = distance + 5.0
            tip_140 = 2.5 / math.tan(math.radians(70))
            tip_120 = 2.525 / math.tan(math.radians(60))
            bores.append({"red": network["red"], "boca": bore["boca"],
                          "distancia_boca_nudo_mm": distance,
                          "carrera_nominal_punta_mm": cylindrical + tip_140,
                          "tiempo_avance_nominal_s": 60 * (cylindrical + tip_140) / feed,
                          "carrera_extrema_modelo_120_mm": cylindrical + 0.2 + tip_120})
    assert len(bores) == 8
    total = sum(x["tiempo_avance_nominal_s"] for x in bores)
    maximum = sum(60 * x["carrera_extrema_modelo_120_mm"] / (feed * 0.8) for x in bores)
    result = {
        "estado": "estimacion_parcial_candidata_no_adoptada",
        "fuentes": ["data/fabricacion/comprobacion-conductos.json", "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"],
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_tiempos_taladros_ciguenal.py",
        "metodo": "Trasladar como hipótesis el avance de la consulta representativa de taladro largo a cada boca. Carrera desde la boca nominal hasta el extremo de punta: distancia al nudo + 5 mm de cilindro + radio/tan(ángulo/2). Tiempo de avance = carrera/avance lineal. Se suma cada boca secuencialmente.",
        "avance_nominal_mm_min": feed, "bocas": bores,
        "avance_corte_ocho_bocas_s": total,
        "sensibilidad": {"explicacion": "Hipótesis conjunta de punta 120°, radio 2,525 mm, fondo +0,20 mm y 80 % del avance nominal; no es tolerancia de fabricante ni intervalo estadístico.", "tiempo_s": maximum},
        "limites": "El avance de ToolGuide procede de una única consulta de 80 mm, no acredita estabilidad o selección para cada boca y su herramienta figura en retirada de catálogo. No incluye aproximación, entrada oblicua, ciclos de penetración, salida, control de viruta, indexado, cambio, inspección ni amarre. La distancia desde la boca terminada no representa el sobremetal previo. No es el tiempo de pieza ni la liberación de CIG-02.",
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Avance ideal ocho bocas: {total:.3f} s")


if __name__ == "__main__":
    main()
