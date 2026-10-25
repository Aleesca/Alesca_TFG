"""El concepto mantiene almacén, separación de usos y crecimiento identificable."""

import importlib
import json
import math
from pathlib import Path

import pytest

pytest.importorskip("shapely", reason="requiere uv run --group geometria")
pytest.importorskip("matplotlib", reason="requiere uv run --group geometria")
from shapely.geometry import box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("calcular_encajes_finalistas")


@pytest.fixture
def config():
    return json.loads((ROOT / "data/emplazamiento/encajes-finalistas.json").read_text())


def test_resumen_de_encajes_conserva_las_areas(model):
    full = json.loads(
        (ROOT / "results/emplazamiento/encajes-finalistas.json").read_text(
            encoding="utf-8"
        )
    )
    saved = json.loads(
        (ROOT / "results/emplazamiento/encajes-finalistas-resumen.json").read_text(
            encoding="utf-8"
        )
    )
    assert saved == model.published_summary(full)


def test_cuatro_encajes_condicionados_con_almacen_comun_y_balance_sin_duplicar(
    model, config
):
    result, geometries = model.calculate(config)
    assert len(result["casos"]) == 4
    assert result["programa_vigente_distribuido"] is False
    assert all(
        row["ampliacion_remanente_programa_vigente_m2"] is None
        for row in result["casos"]
    )
    assert sum(row["tipo"] == "Parcela individual" for row in result["casos"]) == 3
    platea = next(row for row in result["casos"] if row["espacio_id"] == "ESP-ARA-01")
    assert platea["superficie_documental_m2"] == 35200.36
    assert platea["superficie_geometrica_m2"] == pytest.approx(35199.84)
    assert platea["admisibilidad"] == "inconclusa; esquema exploratorio"
    rows = result["casos"] + result["variantes_magaz"]
    assert len(geometries) == 5
    for row, (shapes, _) in zip(rows, geometries, strict=True):
        assert row["almacen_m2"] == pytest.approx(4811.06)
        assert row["incertidumbre_inicial_compacto_a_holgado_m2"] == pytest.approx(
            row["escenario_cubierto_inicial_m2"][1]
            - row["escenario_cubierto_inicial_m2"][0]
        )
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
        assert row["comprobaciones_geometricas"]["patio_en_perimetro_de_almacen"]
        assert row["muelles"][0]["id"] == "entrada"
        assert row["muelles"][1]["id"] == "salida"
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
    assert four["nave_m2"] == 10395
    assert five["nave_m2"] == 11920
    assert four["ampliacion_ilustrada_m2"] == 400
    assert five["ampliacion_ilustrada_m2"] == 1400
    assert (
        four["distribucion_interior"]["estado"] == "pendiente_de_distribucion_funcional"
    )
    assert five["distribucion_interior"]["contenido_sin_solape"]
    for row, boundaries in ((four, 3), (five, 4)):
        assert len(row["linderos_compartidos"]) == boundaries
        assert all(p["lindero_m"] > 100 for p in row["linderos_compartidos"])


def test_aparcamiento_redondea_hacia_arriba_y_no_presume_reducciones(model):
    case = {"aparcamiento_norma": {"m2_construidos_por_plaza": 200}}
    result = model.contraste_aparcamiento(
        case, {"plazas_estudio": 32}, 10831.46, 15387.75
    )
    assert result["plazas_exigidas_iniciales"] == 55
    assert result["plazas_exigidas_con_ampliacion"] == 77
    assert result["deficit_conteo_inicial"] == 23
    assert result["disposicion_acotada"] is False
    assert result["cumplimiento_integral_acreditado"] is False


def test_el_crecimiento_no_cubre_carencias_del_programa_inicial(model, config):
    # Una reserva futura no puede completar una nave inicial insuficiente.
    config["casos"][0]["nave_caja_m"] = [-35, 12, 75, 92]
    config["casos"][0].pop("distribucion_interior", None)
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
    expected = {
        "ESP-CYL-01": 12,
        "ESP-ARA-01": 27.5,
        "ESP-ARA-03": 15,
        "ESP-CYL-04": 32,
    }
    for row, (shapes, _) in zip(result["casos"], geometries[:4], strict=True):
        assert row["fondo_libre_patio_m"] == pytest.approx(expected[row["espacio_id"]])
        assert shapes["parcela"].buffer(model.TOL).covers(shapes["patio"])
        contained = shapes["patio"].buffer(model.TOL).covers(shapes["giro"])
        assert row["comprobaciones_geometricas"]["reserva_giro_en_patio"] is contained
        if not contained:
            assert row["area_giro_fuera_de_patio_m2"] > 0


def test_funciones_acotadas_no_se_declaran_dotacion_ni_capacidad(model, config):
    result, _ = model.calculate(config)
    for row in result["casos"]:
        if row["espacio_id"] in {
            "ESP-CYL-01",
            "ESP-ARA-01",
            "ESP-ARA-03",
            "ESP-CYL-04",
        }:
            interior = row["distribucion_interior"]
            assert interior["contenido_sin_solape"]
            assert len(interior["frentes_adyacentes_a_circulacion_m"]) == 9
            assert min(interior["frentes_adyacentes_a_circulacion_m"].values()) > 0
            assert not interior["recursos_y_capacidad_productiva_validados"]


def test_valcorba_sustituye_reigosa_y_reserva_plazas_para_inicial_y_ampliacion(
    model, config
):
    result, geometries = model.calculate(config)
    ids = {r["espacio_id"] for r in result["casos"]}
    assert ids == {"ESP-CYL-01", "ESP-ARA-01", "ESP-ARA-03", "ESP-CYL-04"}
    assert "ESP-GAL-03" not in model.read_json(config["preseleccion"])["finalistas"]
    index = next(
        i for i, r in enumerate(result["casos"]) if r["espacio_id"] == "ESP-CYL-04"
    )
    row = result["casos"][index]
    case = next(r for r in config["casos"] if r["espacio_id"] == "ESP-CYL-04")
    rule = case["aparcamiento_hipotesis"]
    initial = math.ceil(
        row["nave_m2"] / 100 * rule["exigencia_normativa_plazas_por_100m2"]
    )
    future = math.ceil(
        row["nave_futura_ilustrada_m2"]
        / 100
        * rule["exigencia_normativa_plazas_por_100m2"]
    )
    assert (initial, future) == (109, 135)
    assert case["plazas_personal"] == rule["columnas"] * rule["filas"] == 144
    assert case["plazas_personal"] >= max(initial, future)
    width, depth = rule["plaza_m"]
    aisle = rule["calles_entre_filas_m"]
    x, y, _, _ = case["personal_caja_m"]
    bays = [
        box(
            x + c * width,
            y + module * (2 * depth + aisle) + offset,
            x + (c + 1) * width,
            y + module * (2 * depth + aisle) + offset + depth,
        )
        for module in range(rule["modulos_doble_fila"])
        for offset in (0, depth + aisle)
        for c in range(rule["columnas"])
    ]
    parking = geometries[index][0]["aparcamiento"]
    assert len(bays) == 144
    assert all(parking.buffer(model.TOL).covers(bay) for bay in bays)
    assert unary_union(bays).area == pytest.approx(144 * width * depth)
    assert parking.area == pytest.approx(
        144 * width * depth
        + rule["modulos_doble_fila"] * aisle * rule["columnas"] * width
    )
    assert not row["barrido_y_operacion_simultanea_validados"]


def test_rechaza_compresion_de_nave_sobre_bloques_funcionales(model, config):
    config["casos"][1]["nave_caja_m"] = [15, 27.5, 120, 125.7]
    with pytest.raises(ValueError, match="Bloque funcional fuera"):
        model.calculate(config)


def test_rechaza_bloque_aislado_de_circulacion_comun(model, config):
    blocks = config["casos"][0]["distribucion_interior"]["rectangulos"]
    next(r for r in blocks if r["id"] == "SUP-03")["caja_m"] = [-74, 75, -62, 90]
    with pytest.raises(ValueError, match="sin conexión"):
        model.calculate(config)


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
