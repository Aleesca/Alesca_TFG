"""Avance axial ideal en nueve muñones, bajo una hipótesis de premecanizado.

Recalcular con scripts/uv.ps1 run --locked python scripts/calcular_tiempos_munones_previos.py.
No incluye posicionamiento, entrada, salida ni verifica los amarres.
"""

import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
ZONES = "data/fabricacion/soluciones-procesos-posteriores.json"


def read(path):
    return _datos_sqlite.load(ROOT / path)


def query(consultas, prefix):
    matches = [x for x in consultas if x["operacion"].startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(prefix)
    return matches[0]


def main():
    guide = read(GUIDE)["consultas"]
    queries = {
        "apoyo": query(guide, "Mecanizado previo de un apoyo"),
        "munequilla": query(guide, "Mecanizado previo de una muñequilla"),
    }
    values = []
    for i, zone in enumerate(read(ZONES)["induccion"]["zonas"], 1):
        q = queries[zone["familia"]]
        result = q["resultado_primero"]
        diameter = q["entradas"]["DME_mm"]
        rpm = 1000 * result["vc_m_min"] / (math.pi * diameter)
        feed = rpm * result["fn_mm"]
        seconds = 60 * zone["ancho_mm"] / feed * result["pasadas"]
        values.append({"zona": i, "familia": zone["familia"], "longitud_mm": zone["ancho_mm"],
                       "diametro_corte_mm": diameter, "n_rpm_calculada": rpm,
                       "vf_mm_min_calculada": feed, "avance_axial_ideal_s": seconds})
    output = {
        "estado": "hipotesis_parcial_no_adoptada",
        "fuentes": [GUIDE, ZONES],
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_tiempos_munones_previos.py",
        "metodo": "Una pasada axial por zona: n=1000 vc/(π D final), vf=n·fn y t=60 L/vf. Se usan longitudes de las zonas y condiciones de las dos consultas representativas.",
        "hipotesis": "Se supone premecanizado uniforme Ø69 para apoyos y Ø65 para muñequillas antes de una pasada a Ø64,6 y Ø60,6 mm, respectivamente. No se demuestra ese estado ni la trayectoria para cada zona; ToolGuide consideró material nominal 311 HB, superficie premecanizada y máquina genérica.",
        "zonas": values,
        "avance_axial_nueve_zonas_s": sum(v["avance_axial_ideal_s"] for v in values),
        "limites": "Solo avance axial ideal. No incluye entrada radial, desplazamientos, posicionamiento de muñequillas excéntricas, otras pasadas, tratamiento de extremos, cambios de amarre o herramienta, medición ni preparación. No acredita disponibilidad de fuerza, potencia, herramienta, accesibilidad o capacidad de amarre. La consulta representativa de ToolGuide con otra longitud no es una medida de ciclo. No usar como ciclo de producción ni entrada de simulación.",
    }
    path = ROOT / "data/fabricacion/tiempos-munones-previos-ideales.json"
    _datos_sqlite.save(path, output, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(f"Avance axial ideal, nueve muñones: {output['avance_axial_nueve_zonas_s']:.3f} s")


if __name__ == "__main__":
    main()
