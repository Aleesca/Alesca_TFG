"""El concepto mantiene almacén, separación de usos y crecimiento identificable."""

import importlib
import json
from pathlib import Path

import pytest

pytest.importorskip("shapely", reason="requiere uv run --group geometria")
pytest.importorskip("matplotlib", reason="requiere uv run --group geometria")

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("calcular_encajes_finalistas")


@pytest.fixture
def config():
    return json.loads((ROOT / "data/emplazamiento/encajes-finalistas.json").read_text())


def test_cuatro_encajes_condicionados_con_almacen_comun_y_balance_sin_duplicar(model, config):
    result, geometries = model.calculate(config)
    assert len(result["casos"]) == 4
    assert sum(row["tipo"] == "Parcela individual" for row in result["casos"]) == 3
    platea = next(row for row in result["casos"] if row["espacio_id"] == "ESP-ARA-01")
    assert platea["superficie_documental_m2"] == 35200.36
    assert platea["superficie_geometrica_m2"] == pytest.approx(35199.84)
    assert platea["admisibilidad"] == "inconclusa; esquema exploratorio"
    rows = result["casos"] + result["variantes_magaz"]
    assert len(geometries) == 5
    for row, (shapes, _) in zip(rows, geometries, strict=True):
        assert row["almacen_m2"] == pytest.approx(4811.06)
        assert row["incertidumbre_inicial_compacto_a_holgado_m2"] == pytest.approx(1650)
        assert row["nave_m2"] >= row["escenario_cubierto_inicial_m2"][1]
        assert row["nave_futura_ilustrada_m2"] == pytest.approx(
            row["nave_m2"] + row["ampliacion_ilustrada_m2"]
        )
        assert row["ampliacion_sobre_parcela_documental_pct"] == pytest.approx(
            100 * row["ampliacion_ilustrada_m2"] / row["superficie_documental_m2"]
        )
        assert row["ampliacion_sobre_nave_inicial_pct"] == pytest.approx(
            100 * row["ampliacion_ilustrada_m2"] / row["nave_m2"]
        )
        assert row["holgura_dibujo_sobre_escenario_holgado_m2"] == pytest.approx(
            row["nave_m2"] - row["escenario_cubierto_inicial_m2"][1]
        )
        assert row["superficie_geometrica_m2"] == pytest.approx(
            row["nave_m2"]
            + row["mercancias_union_m2"]
            + row["personal_union_m2"]
            + row["libre_sin_asignar_actual_m2"]
        )
        assert 3200 <= row["mercancias_union_m2"] <= 4800 + 1e-6
        assert row["barrido_y_operacion_simultanea_validados"] is False
        if row["ampliacion_ilustrada_m2"] is not None:
            assert row["ampliacion_ilustrada_m2"] < row["libre_sin_asignar_actual_m2"]
            assert shapes["ampliacion"].intersection(shapes["personal"]).area == 0


def test_cuatro_y_cinco_lotes_separan_crecimiento_de_nave_inicial(model, config):
    result, _ = model.calculate(config)
    five = result["casos"][0]
    four = result["variantes_magaz"][0]
    assert four["superficie_documental_m2"] == 23565
    assert five["superficie_documental_m2"] == 27662
    assert four["nave_m2"] == five["nave_m2"] == 9350
    assert four["ampliacion_ilustrada_m2"] == 1200
    assert five["ampliacion_ilustrada_m2"] == 3930
    for row, boundaries in ((four, 3), (five, 4)):
        assert len(row["linderos_compartidos"]) == boundaries
        assert all(p["lindero_m"] > 100 for p in row["linderos_compartidos"])


def test_el_crecimiento_no_cubre_carencias_del_programa_inicial(model, config):
    # Una reserva futura no puede completar una nave inicial insuficiente.
    config["casos"][0]["nave_caja_m"] = [-35, 12, 75, 92]
    with pytest.raises(ValueError, match="escenario_holgado_inicial_cubierto.*False"):
        model.calculate(config)


def test_no_reduce_almacen_para_hacer_caber_la_nave(model, config):
    config["almacen_dimensiones_m"] = [50, 50]
    with pytest.raises(ValueError, match="Almacén desfasado"):
        model.calculate(config)


def test_una_ampliacion_que_invade_el_patio_no_es_reserva_util(model, config):
    config["casos"][1]["ampliaciones_cajas_m"] = [[125, 40, 160, 90]]
    with pytest.raises(ValueError, match="ampliacion_identificada.*False"):
        model.calculate(config)


def test_no_presenta_un_patio_superpuesto_a_la_nave_como_encaje(model, config):
    config["casos"][1]["patio_caja_m"] = [100, 35, 230, 75]
    with pytest.raises(ValueError, match="sin_solapes_nave_exteriores.*False"):
        model.calculate(config)


def test_no_recorta_el_patio_con_el_lindero_para_aparentar_cabida(model, config):
    config["casos"][2]["patio_caja_m"] = [125, 10, 250, 60]
    with pytest.raises(ValueError, match="patio_rectangular_dentro_parcela.*False"):
        model.calculate(config)


def test_el_fondo_libre_se_mide_perpendicular_a_la_fachada(model, config):
    result, geometries = model.calculate(config)
    for row, (shapes, _) in zip(result["casos"], geometries[:4], strict=True):
        assert (
            row["fondo_libre_patio_m"]
            == {
                "ESP-CYL-01": 65,
                "ESP-ARA-01": 110,
                "ESP-ARA-03": 70,
                "ESP-GAL-03": 40,
            }[row["espacio_id"]]
        )
        assert shapes["parcela"].buffer(model.TOL).covers(shapes["patio"])
        assert shapes["patio"].covers(shapes["giro"])


def test_laminas_sin_ejes_con_escala_fisica_comun(model, config):
    result, geometries = model.calculate(config)
    rows = result["casos"] + result["variantes_magaz"]
    for row, (shapes, vehicles) in zip(rows, geometries, strict=True):
        fig = model.figure(row, shapes, vehicles)
        ax = fig.axes[0]
        assert not ax.axison
        fig.canvas.draw()
        # Un segmento de 50 m debe medir 33,33 mm en todas las hojas originales.
        a, b = ax.transData.transform([(0, 0), (50, 0)])
        assert (b[0] - a[0]) / fig.dpi * 25.4 == pytest.approx(50 * 1000 / model.SCALE)
        assert fig.get_size_inches() * 25.4 == pytest.approx([297, 210])
        model.plt.close(fig)
