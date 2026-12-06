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


def test_longitudes_ensambladas_cierran_con_cotas_y_supuestos(config):
    cases = {item["geometria"]: item for item in config["vehiculos_estudio"]}
    assert cases["convencional"]["longitud_total_ensamblada_m"] == pytest.approx(
        4.49 + 12.0
    )
    assert cases["b_double"]["longitud_total_ensamblada_m"] == pytest.approx(
        4.49 + 8.76 + 12.0
    )
    assert cases["duo"]["longitud_total_ensamblada_m"] == pytest.approx(
        4.49 + 12.0 + 3.5 + 12.0
    )
    assert (
        config["componentes"]["fliegl_link"]["cotas"][
            "kingpin_a_quinta_rueda_trasera_m"
        ]["etiqueta"]
        == "hipotesis"
    )


def test_geometria_de_ejes_semi_y_acoples_permanece_constante(config):
    spec = config["vehiculos_estudio"][0]
    tractor, chain, _ = model.make_vehicle(spec)
    state = [0.0, 0.0, 0.23, -0.04]
    rows = model.pose_geometry(state, tractor, chain)
    hitch = rows[1]["front_hitch"]
    axle = rows[1]["axle_centers"][1]
    assert math.dist(hitch, axle) == pytest.approx(7.7)
    assert [
        math.dist(hitch, point) for point in rows[1]["axle_centers"]
    ] == pytest.approx([6.39, 7.7, 9.01])
    tail = model.add(hitch, model.scale(model.unit(rows[1]["heading_rad"]), -12.0))
    assert math.dist(hitch, tail) == pytest.approx(12.0)
    bdouble = config["vehiculos_estudio"][1]
    tractor, chain, _ = model.make_vehicle(bdouble, link_axle_m=7.5)
    rows = model.pose_geometry([0.0, 0.0, 0.0, 0.0, 0.0], tractor, chain)
    assert math.dist(rows[1]["front_hitch"], rows[1]["rear_hitch"]) == pytest.approx(
        8.76
    )


def test_barrido_retroceso_recto_alineado_conserva_articulaciones(config):
    spec = {**config["vehiculos_estudio"][2], "scenario": "retroceso"}
    run = model.simulate(spec, ds=0.1, dolly_delta_m=0.08)
    for sample in run["muestras_pose"]:
        assert sample["articulaciones_deg"] == pytest.approx([0.0, 0.0, 0.0], abs=1e-8)
    assert run["escenario"] == "retroceso"
    assert run["segmentos"][0]["segmento"] == "retroceso_recto_alineado"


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


def test_giro90_genera_articulacion_y_offtracking(config):
    spec = {**config["vehiculos_estudio"][0], "scenario": "entrada"}
    run = model.simulate(spec, ds=0.1, turn_radius_m=15.0)
    result = run["articulaciones"][0]
    assert result["angulo_absoluto_maximo_deg"] > 1.0
    assert result["desplazamiento_lateral_maximo_eje_equivalente_m"] > 0.1
    assert result["limite_fabricante_deg"] is None
    assert run["componentes_barridos"]["semirremolque"]["area_barrida_m2"] > 0


def test_refinamiento_ds_mejora_convergencia_del_area_barrida(config):
    spec = {**config["vehiculos_estudio"][0], "scenario": "entrada"}
    coarse = model.simulate(spec, ds=0.1, turn_radius_m=15.0)
    fine = model.simulate(spec, ds=0.05, turn_radius_m=15.0)
    coarse_area = coarse["componentes_barridos"]["semirremolque"]["area_barrida_m2"]
    fine_area = fine["componentes_barridos"]["semirremolque"]["area_barrida_m2"]
    assert abs(coarse_area - fine_area) / fine_area < 0.03


def test_resultado_completo_declara_modelo_discreto_y_sin_limites_fabricante(config):
    result = model.calculate(config, ds=0.1, turn_radius_m=15)
    assert len(result["resultados"]) == 14
    assert all(
        "No se valida continuidad" in " ".join(run["limitaciones"])
        for run in result["resultados"]
    )
    assert all(
        joint["limite_fabricante_deg"] is None
        for run in result["resultados"]
        for joint in run["articulaciones"]
    )
