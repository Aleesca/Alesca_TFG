"""Estima solo el corte helicoidal y perfilado de las ocho cajas de culata.

Ejecutar con scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_tiempos_cajas.py.
No estima tiempos de pieza o de recurso ni adopta condiciones de planta.
"""

import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/fabricacion/perfilador-cajas.json"
OUTPUT = ROOT / "data/fabricacion/tiempos-cajas-preliminares.json"


def main():
    """Publica el tiempo parcial de corte para las ocho cajas de culata."""
    source = _datos_sqlite.load(SOURCE)
    prep = source["preparacion"]
    cut = prep["condiciones_elegidas"]
    finish = source["condiciones_elegidas"]
    rpm_mill = 1000 * cut["vc_m_min"] / (math.pi * 20)
    feed_mill = rpm_mill * cut["fz_mm_diente"] * cut["labios"]
    pitch = cut["paso_axial_mm_vuelta"]
    results = []
    for box in source["cajas"]:
        depth = box["apertura"]["profundidad_desde_boca_mm"]
        radius = box["apertura"]["radio_interpolacion_mm"]
        revolutions = depth / pitch
        helix_length = revolutions * math.hypot(2 * math.pi * radius, pitch)
        rough_s = 60 * helix_length / feed_mill
        rpm_finish = (
            1000 * finish["vc_m_min"] / (math.pi * box["diametro_filo_objetivo_mm"])
        )
        finish_s = 60 * (abs(prep["fondo_s_mm"]) / finish["fn_mm_rev"] + 2) / rpm_finish
        results.append(
            {
                "eje": box["eje"],
                "diametro_caja_mm": box["diametro_nominal_caja_mm"],
                "profundidad_apertura_mm": depth,
                "radio_helice_mm": radius,
                "vueltas_helice": revolutions,
                "longitud_helice_mm": helix_length,
                "apertura_corte_s": rough_s,
                "perfilado_corte_s": finish_s,
            }
        )
    total = sum(x["apertura_corte_s"] + x["perfilado_corte_s"] for x in results)
    result = {
        "estado": "estimacion_parcial_candidata_no_adoptada",
        "fuente": "data/fabricacion/perfilador-cajas.json",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_tiempos_cajas.py",
        "modelo": "Fresa Ø20: n=1000 vc/(πD), vf=n z fz. Hélice de paso constante desde la boca hasta el fondo de apertura; longitud=vueltas·sqrt((2πr)²+paso²), vueltas=profundidad/paso. Se supone vf programado en el centro de la fresa. Perfilador: avance axial desde el fondo de apertura hasta el plano final, más dos vueltas sin avance, a velocidad y avance constantes.",
        "fresa_n_rpm": rpm_mill,
        "fresa_vf_mm_min": feed_mill,
        "ejes": results,
        "tiempo_corte_ocho_cajas_s": total,
        "sensibilidad_s": {
            "avance_efectivo_80_por_ciento": total / 0.8,
            "avance_efectivo_120_por_ciento": total / 1.2,
        },
        "limites": "Las cifras no incluyen entrada radial a la hélice, aproximación, salida, cambios de herramienta, aceleración, reorientación, medición, limpieza ni manipulación. La sensibilidad es un escenario de velocidad, no un intervalo de confianza. Las trayectorias y avances reales dependen de capacidad de máquina y puesta a punto. No incluye mecanizado de guías ni tiempos de la ruta completa; condicionado a la comprobación del amarre y herramienta.",
    }
    _datos_sqlite.save(
        OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(f"Corte parcial ocho cajas: {total:.3f} s")


if __name__ == "__main__":
    main()
