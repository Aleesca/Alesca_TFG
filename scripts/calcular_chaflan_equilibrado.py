"""Sensibilidad nominal del equilibrado al chaflán de la fresa Ø4.

El CAD y sus residuales siguen siendo los del fondo de arista viva. Se añade
analíticamente el material que conservaría un chaflán ideal de 0,1×45°.
"""
import json
import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]


def calcular():
    model = datos.load(ROOT / "data/fabricacion/equilibrado-estudio.json")
    pockets = model["bolsillos"]
    chamfer = 0.1
    density_g_mm3 = 0.0078
    results = []
    for plane in model["despues"]["planos"]:
        delta_y = delta_z = 0.0
        contributions = []
        for pocket in pockets:
            if not math.isclose(pocket["plano_x_mm"], plane["x_mm"], abs_tol=1e-6):
                continue
            radius = pocket["diametro_mm"] / 2
            volume = math.pi * (radius * chamfer**2 - chamfer**3 / 3)
            mass = volume * density_g_mm3
            # Centroide axial del anillo: integra el radio variable R-s.
            centroid = (radius * chamfer**3 / 6 - chamfer**4 / 24) / (radius * chamfer**2 / 2 - chamfer**3 / 6)
            ratio = centroid / pocket["profundidad_mm"]
            center = [end + (mouth - end) * ratio for mouth, end in zip(pocket["boca_mm"], pocket["fin_mm"], strict=True)]
            delta_y += mass * center[1]
            delta_z += mass * center[2]
            contributions.append({"angulo_grados": pocket["angulo_grados"], "volumen_mm3": volume, "masa_g": mass})
        initial_y, initial_z = plane["U_YZ_g_mm"]
        final = math.hypot(initial_y + delta_y, initial_z + delta_z)
        results.append({"x_mm": plane["x_mm"], "inicial_g_mm": plane["modulo_g_mm"],
                        "incremento_vectorial_g_mm": [delta_y, delta_z], "final_g_mm": final,
                        "limite_g_mm": plane["limite_guardado_g_mm"],
                        "dentro_limite": final <= plane["limite_guardado_g_mm"],
                        "bolsillos": contributions})
    assert sum(len(row["bolsillos"]) for row in results) == len(pockets) == 4
    return {"chaflan_mm": chamfer, "densidad_g_mm3": density_g_mm3, "planos": results,
            "limite": "Sensibilidad analítica nominal; no modifica el CAD ni acredita forma, dimensiones o desequilibrio de pieza mecanizada."}


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
