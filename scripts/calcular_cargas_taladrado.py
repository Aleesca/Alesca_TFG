"""Proyecta la fuerza y el par de una consulta ToolGuide en los ocho ejes.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_cargas_taladrado.py.
No resuelve reacciones, contactos ni deformaciones del amarre.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEOMETRY = ROOT / "data/fabricacion/comprobacion-conductos.json"
CATALOG = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
OUTPUT = ROOT / "data/fabricacion/cargas-taladrado-candidatas.json"


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def main():
    geometry = json.loads(GEOMETRY.read_text(encoding="utf-8-sig"))
    catalog = json.loads(CATALOG.read_text(encoding="utf-8-sig"))
    detail = catalog["consultas"][1]["resultado_unico"]["detalle_consulta_2026-11-02"]
    force = detail["fuerza_avance_N"]
    torque = detail["par_corte_Nm"]
    origin = [-610.0, 0.0, 0.0]
    bores = []
    for network in geometry["redes"]:
        for bore in network["bocas"]["ensayos_previos"]:
            point = bore["punto_mm"]
            node = bore["nudo_mm"]
            length = math.dist(point, node)
            axis = [(node[i] - point[i]) / length for i in range(3)]
            vector = [force * u for u in axis]
            arm_m = [(point[i] - origin[i]) / 1000 for i in range(3)]
            moment = cross(arm_m, vector)
            bores.append({"red": network["red"], "boca": bore["boca"], "punto_boca_mm": point,
                          "eje_de_entrada": axis, "fuerza_axial_positiva_N": vector,
                          "momento_de_fuerza_sobre_origen_Nm": moment,
                          "par_libre_positivo_Nm": [torque * u for u in axis]})
    assert len(bores) == 8
    result = {
        "estado": "cargas_candidatas_no_adoptadas",
        "fuentes": ["data/fabricacion/comprobacion-conductos.json", "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"],
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_cargas_taladrado.py",
        "origen_referencia_mm": origin,
        "consulta": {"fuerza_avance_N": force, "par_corte_Nm": torque, "potencia_corte_kW": detail["potencia_corte_kW"], "rpm": detail["n_rpm"]},
        "metodo": "Para cada boca se normaliza el vector de la boca al nudo. Se proyectan fuerza axial y par libre sobre ese eje. El momento de la fuerza se calcula como (boca−origen) × fuerza, con brazo en metros. La fuerza actúa a lo largo del eje y el momento es invariante al mover su aplicación sobre él. Para el cálculo posterior se deberán comprobar ambos sentidos del par y la envolvente de carga coherente con la operación.",
        "bocas": bores,
        "limites": "Fuerza de avance y par de una consulta de Ø5 × 80 mm, 42CrMo4 nominal 311 HB y condiciones favorables. No son mediciones de suministro, no demuestran picos de entrada inclinada o intersección ni componentes laterales, fricción, dispersión por dureza o desgaste. No se han aplicado factores de seguridad ni resuelto reacciones; se requieren apoyos, contacto y límites de incertidumbre para completar el caso. No añadir de nuevo el momento de la fuerza si se aplica ya en la boca.",
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Cargas candidatas proyectadas en ocho ejes; reacciones sin calcular")


if __name__ == "__main__":
    main()
