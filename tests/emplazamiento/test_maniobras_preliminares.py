import importlib
import math
import sys
from itertools import pairwise
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

pytest.importorskip("shapely", reason="requiere uv run --group geometria")  # noqa: TID251
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
model = importlib.import_module("calcular_maniobras_preliminares")


@pytest.fixture
def config():
    return _datos_sqlite.load(ROOT / "data/emplazamiento/vehiculos-preliminares.json")


@pytest.mark.parametrize(
    ("vehicle_index", "variant"),
    [
        (0, {}),
        (1, {"link_axle_m": 7.5}),
        (2, {"dolly_delta_m": 0.08}),
    ],
)
def test_acoples_se_mantienen_coincidentes_en_toda_la_trayectoria(
    config, vehicle_index, variant
):
    spec = {**config["vehiculos_estudio"][vehicle_index], "scenario": "entrada"}
    run = model.simulate(spec, ds=0.1, **variant)
    tractor, chain, _ = model.make_vehicle(spec, **variant)
    for sample in run["muestras_pose"]:
        headings = sample["angulos_modulos_deg"]
        ordered = ["tractor"] + [body["id"] for body in chain]
        state = sample["posicion_eje_motriz_m"] + [
            math.radians(headings[module_id]) for module_id in ordered
        ]
        rows = model.pose_geometry(state, tractor, chain)
        tractor_kingpin = model.add(
            (state[0], state[1]),
            model.scale(
                model.unit(state[2]), model.TRACTOR_KINGPIN_AHEAD_OF_REAR_AXLE_M
            ),
        )
        assert math.dist(tractor_kingpin, rows[1]["front_hitch"]) < 1e-8
        for parent, child in pairwise(rows[1:]):
            assert math.dist(parent["rear_hitch"], child["front_hitch"]) < 1e-8


def test_refinamiento_ds_mejora_convergencia_del_area_barrida(config):
    spec = {**config["vehiculos_estudio"][0], "scenario": "entrada"}
    coarse = model.simulate(spec, ds=0.1, turn_radius_m=15.0)
    fine = model.simulate(spec, ds=0.05, turn_radius_m=15.0)
    coarse_area = coarse["componentes_barridos"]["semirremolque"]["area_barrida_m2"]
    fine_area = fine["componentes_barridos"]["semirremolque"]["area_barrida_m2"]
    assert abs(coarse_area - fine_area) / fine_area < 0.03
