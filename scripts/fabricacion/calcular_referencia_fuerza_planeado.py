"""Convierte el par medio de dos consultas ToolGuide en fuerza tangencial.

Ejecutar con scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_referencia_fuerza_planeado.py.
"""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SOURCE = (
    ROOT
    / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
)
LATERAL = (
    ROOT
    / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-lateral-ra-2026-11-02.json"
)
OUTPUT = ROOT / "data/fabricacion/fuerzas-planeado-preliminares.json"


def main():
    """Convierte los pares de ToolGuide en referencias de fuerza de planeado."""
    data = _datos_sqlite.load(SOURCE)
    rows = []
    for index, diameter_field in ((4, "DC_mm"), (5, "DCX_mm")):
        consultation = data["consultas"][index]
        tool = consultation["resultado_primero"]
        diameter = tool[diameter_field]
        stages = []
        for stage in ("desbaste", "acabado"):
            if stage not in tool:
                continue
            torque = tool[stage]["par_Nm"]
            stages.append(
                {
                    "etapa": stage,
                    "par_Nm": torque,
                    "fuerza_tangencial_media_equivalente_N": 2000 * torque / diameter,
                }
            )
        rows.append(
            {
                "operacion": consultation["operacion"],
                "diametro_mm": diameter,
                "etapas": stages,
            }
        )
    lateral = _datos_sqlite.load(LATERAL)
    tool = lateral["resultado"]
    diameter = tool["diametro_maximo_corte_mm"]
    stages = [
        {
            "etapa": stage,
            "par_Nm": tool[stage]["par_Nm"],
            "fuerza_tangencial_media_equivalente_N": 2000
            * tool[stage]["par_Nm"]
            / diameter,
        }
        for stage in ("desbaste", "acabado")
    ]
    rows.append(
        {
            "operacion": lateral["operacion"],
            "diametro_mm": diameter,
            "etapas": stages,
            "fuente": str(LATERAL.relative_to(ROOT)).replace("\\", "/"),
        }
    )
    result = {
        "estado": "referencia_preliminar_no_adoptada",
        "fuente": "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_referencia_fuerza_planeado.py",
        "metodo": "F tangencial equivalente = 2·par / diámetro, con diámetro en metros; par y diámetro de la misma consulta. Equivalente en el radio exterior, no vector de fuerza medido.",
        "consultas": rows,
        "limites": "Son valores medios de las recomendaciones para material, piel, geometría y máquina aproximados de ToolGuide. No incluyen fuerzas radial o axial, pico por interrupción, momento aplicado al amarre ni condiciones reales de montaje. Se usa DCX como radio equivalente y no se determina la distribución real de fuerzas sobre el filo. No se trasladan directamente como cargas máximas de los casos mecánicos; comprobar par disponible según rpm, capacidad y dinámica.",
        "comparacion": "La consulta anterior sin requisito de Ra da una referencia de desbaste lateral superior a la hipótesis de 500 N en plano de CUL-EQUILIBRIO; la nueva consulta con Ra usa otra fresa. Ninguna comparación prueba cumplimiento o incumplimiento porque faltan fuerza máxima completa, orientación, simultaneidad y tratamiento de mayoración.",
    }
    _datos_sqlite.save(
        OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print("Referencias de par convertidas para plano inferior y lateral")


if __name__ == "__main__":
    main()
