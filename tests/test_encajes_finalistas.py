"""El concepto mantiene almacén, separación de usos y crecimiento identificable."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

pytest.importorskip("shapely", reason="requiere uv run --group geometria")  # noqa: TID251
pytest.importorskip(  # noqa: TID251
    "matplotlib", reason="requiere uv run --group geometria"
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("calcular_encajes_finalistas")


@pytest.fixture
def config():
    return _datos_sqlite.load(ROOT / "data/emplazamiento/encajes-finalistas.json")


def test_resumen_de_encajes_conserva_las_areas(model):
    full = _datos_sqlite.load(
        ROOT / "data/emplazamiento/resultados/encajes-finalistas.json"
    )
    saved = _datos_sqlite.load(
        ROOT / "data/emplazamiento/resultados/encajes-finalistas-resumen.json"
    )
    assert saved == model.published_summary(full)


def test_dos_encajes_condicionados_con_almacen_comun_y_balance_sin_duplicar(
    model, config
):
    result, geometries = model.calculate(config)
    assert len(result["casos"]) == 2
    assert result["programa_vigente_distribuido"] is False
    assert all(
        row["ampliacion_remanente_programa_vigente_m2"] is None
        for row in result["casos"]
    )
    assert sum(row["tipo"] == "Parcela individual" for row in result["casos"]) == 2
    platea = next(row for row in result["casos"] if row["espacio_id"] == "ESP-ARA-01")
    assert platea["superficie_documental_m2"] == 35200.36
    assert platea["superficie_geometrica_m2"] == pytest.approx(35199.84)
    assert platea["admisibilidad"] == "inconclusa; esquema exploratorio"
    rows = result["casos"]
    assert len(geometries) == 2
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
    config["casos"][0]["nave_caja_m"] = [15, 27.5, 100, 107.5]
    config["casos"][0].pop("distribucion_interior", None)
    with pytest.raises(ValueError, match="escenario_holgado_inicial_cubierto.*False"):
        model.calculate(config)


def test_no_reduce_almacen_para_hacer_caber_la_nave(model, config):
    config["almacen_dimensiones_m"] = [50, 50]
    with pytest.raises(ValueError, match="Almacén desfasado"):
        model.calculate(config)


def test_una_ampliacion_que_invade_el_patio_no_es_reserva_util(model, config):
    config["casos"][0]["ampliaciones_cajas_m"] = [[125, 40, 160, 90]]
    with pytest.raises(ValueError, match="ampliacion_identificada.*False"):
        model.calculate(config)


def test_no_presenta_un_patio_superpuesto_a_la_nave_como_encaje(model, config):
    config["casos"][0]["patio_caja_m"] = [100, 35, 230, 75]
    with pytest.raises(ValueError, match="sin_solapes_nave_exteriores.*False"):
        model.calculate(config)


def test_no_recorta_el_patio_con_el_lindero_para_aparentar_cabida(model, config):
    config["casos"][1]["patio_caja_m"] = [125, 10, 250, 60]
    with pytest.raises(ValueError, match="patio_rectangular_dentro_parcela.*False"):
        model.calculate(config)


def test_el_fondo_libre_se_mide_perpendicular_a_la_fachada(model, config):
    result, geometries = model.calculate(config)
    expected = {
        "ESP-ARA-01": 27.5,
        "ESP-ARA-03": 15,
    }
    for row, (shapes, _) in zip(result["casos"], geometries[:2], strict=True):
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
            "ESP-ARA-01",
            "ESP-ARA-03",
        }:
            interior = row["distribucion_interior"]
            assert interior["contenido_sin_solape"]
            assert len(interior["frentes_adyacentes_a_circulacion_m"]) == 9
            assert min(interior["frentes_adyacentes_a_circulacion_m"].values()) > 0
            assert not interior["recursos_y_capacidad_productiva_validados"]


def test_finalistas_activas_excluyen_retiradas_y_conservan_plazas_estudio(
    model, config
):
    result, _ = model.calculate(config)
    ids = {r["espacio_id"] for r in result["casos"]}
    assert ids == {"ESP-ARA-01", "ESP-ARA-03"}
    finalistas = set(model.read_json(config["preseleccion"])["finalistas"])
    assert finalistas == ids
    assert result["plazas_estudio"] == config["plazas_estudio"]
    for row in result["casos"]:
        assert not row["contraste_aparcamiento"]["disposicion_acotada"]
        assert not row["contraste_aparcamiento"]["cumplimiento_integral_acreditado"]
        assert not row["barrido_y_operacion_simultanea_validados"]


def test_rechaza_compresion_de_nave_sobre_bloques_funcionales(model, config):
    config["casos"][0]["nave_caja_m"] = [15, 27.5, 120, 125.7]
    with pytest.raises(ValueError, match="Bloque funcional fuera"):
        model.calculate(config)


def test_rechaza_bloque_aislado_de_circulacion_comun(model, config):
    case = config["casos"][0]
    prog = model.read_json(config["programa"])
    programme = prog.get("programa_antecedente_distribuido", prog)
    _, layout = model.interior_layout(case, config, programme)
    blocks = layout["rectangulos"]
    sup03 = next(r for r in blocks if r["id"] == "SUP-03")
    x0, y0, x1, y1 = sup03["caja_m"]
    sup03["caja_m"] = [x0, y0 - 1, x1, y1 - 1]
    case["distribucion_interior"] = {"tipo": "bloques_propios", "rectangulos": blocks}
    with pytest.raises(ValueError, match="sin conexión"):
        model.calculate(config)


def test_laminas_sin_ejes_con_escala_fisica_comun(model, config):
    result, geometries = model.calculate(config)
    rows = result["casos"]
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
