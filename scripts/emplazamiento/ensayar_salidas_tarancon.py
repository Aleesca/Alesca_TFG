"""Ensayo de salidas desde muelles de I-12 hasta el lindero de calle París.

No demuestra la incorporación a la calzada ni la llegada a los muelles.
"""

import json
import math
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import box
from shapely.ops import unary_union

import almacen_datos as datos
import calcular_maniobras_preliminares as motor
import diagnosticar_maniobras_implantaciones as diag

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/emplazamiento/resultados/salidas-tarancon.json"
VEHICLES = (
    ("convencional", 11.625, {}),
    ("b_double", 20.385, {"link_axle_m": 7.5}),
    ("duo", 27.125, {"dolly_delta_m": 0.08}),
)
WAIT_OFFSET_M = -15


def route(dock_y, offset):
    """Salida hacia el acceso conceptual; el último tramo cruza el lindero."""
    return {
        "start": [-77 - offset, dock_y, math.pi],
        "segments": [
            ("giro_patio", 15 * math.pi / 2, 1 / 15, 1),
            ("sur", 110 + dock_y - 29.8, 0, 1),
            ("giro_este", 15 * math.pi / 2, 1 / 15, 1),
            ("este", 45 + offset - 11.625, 0, 1),
            ("giro_acceso", 15 * math.pi / 2, -1 / 15, 1),
            ("hacia_lindero", 40, 0, 1),
        ],
    }


def study_case(config):
    """Devuelve el caso del que dependen los tramos dimensionados de salida."""
    case = next(c for c in config["casos"] if c["espacio_id"] == "ESP-CLM-01")
    docks = {d["id"]: d["target_xy_m"] for d in case["trazados_muelles"]["muelles"]}
    expected = {"salida": (-77, 29.8), "entrada": (-77, 46.8)}
    if set(docks) != set(expected) or any(
        math.dist(docks[key], expected[key]) > 1e-6 for key in expected
    ):
        raise ValueError("El trazado ensayado debe revisarse tras el cambio de muelles")
    return case


def calculate():
    config = datos.load(diag.CONFIG)
    case = study_case(config)
    shapes = diag.diagnostic_shapes(case, config)
    waits = translate(shapes["esperas"], xoff=WAIT_OFFSET_M)
    pci = unary_union([box(*p) for p in case["vial_pci_cajas_m"]])
    tractor, chain, _ = motor.make_vehicle({"geometria": "convencional"})
    results = []
    for kind, offset, kwargs in VEHICLES:
        for dock, y, other_y in (("salida", 29.8, 46.8), ("entrada", 46.8, 29.8)):
            other_state = [-88.625, other_y, math.pi, math.pi]
            other = unary_union(
                [
                    motor.rectangle_for_pose(row)
                    for row in motor.pose_geometry(other_state, tractor, chain)
                ]
            )
            trace = route(y, offset)
            sweep, _, _, _, _, _, joints, rows, *_ = diag.simulate_route(
                {"geometria": kind}, trace, **kwargs
            )
            fine, *_ = diag.simulate_route(
                {"geometria": kind}, trace, ds=0.05, **kwargs
            )
            results.append(
                {
                    "vehiculo": kind,
                    "parametros": kwargs,
                    "muelle": dock,
                    "inicio_eje_m": trace["start"],
                    "fases": trace["segments"],
                    "error_cola_inicial_m": round(
                        math.dist(
                            diag.tail_of(
                                motor.pose_geometry(
                                    [*trace["start"][:2]] + [math.pi] * (len(rows)),
                                    *motor.make_vehicle({"geometria": kind}, **kwargs)[
                                        :2
                                    ],
                                )[-1]
                            ),
                            (-77, y),
                        ),
                        4,
                    ),
                    "distancia_esperas_m": round(sweep.distance(waits), 3),
                    "distancia_otro_vehiculo_m": round(sweep.distance(other), 3),
                    "solape_nave_m2": round(sweep.intersection(shapes["nave"]).area, 3),
                    "solape_aparcamiento_m2": round(
                        sweep.intersection(shapes["personal"]).area, 3
                    ),
                    "solape_pci_m2": round(sweep.intersection(pci).area, 3),
                    "area_fuera_parcela_m2": round(
                        sweep.difference(shapes["parcela"]).area, 3
                    ),
                    "max_articulacion_deg": max(
                        j["maximo_absoluto_deg"] for j in joints
                    ),
                    "hausdorff_paso_0_1_0_05_m": round(
                        sweep.hausdorff_distance(fine), 4
                    ),
                }
            )
    return {
        "alcance": "Salidas hacia lindero con cuatro esperas trasladadas 15 m al oeste y otro muelle ocupado por convencional; no comprueba entrada, espera ni giro en calle.",
        "esperas_fuera_parcela_m2": round(waits.difference(shapes["parcela"]).area, 3),
        "esperas_solape_pci_m2": round(waits.intersection(pci).area, 3),
        "fuentes": [
            "data/emplazamiento/encajes-finalistas.json",
            "scripts/emplazamiento/calcular_maniobras_preliminares.py",
        ],
        "resultados": results,
    }


if __name__ == "__main__":
    result = calculate()
    datos.save(
        OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
