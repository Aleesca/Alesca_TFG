"""El concepto mantiene almacén, separación de usos y crecimiento identificable."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

pytest.importorskip("shapely", reason="requiere uv run --group geometria")  # noqa: TID251
pytest.importorskip(  # noqa: TID251
    "matplotlib", reason="requiere uv run --group geometria"
)

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("calcular_encajes_finalistas")


def _synthetic_case(eid, name, patio_x0=15.0):
    return {
        "espacio_id": eid,
        "configuracion_id": eid,
        "nombre": name,
        "tipo": "Parcela individual",
        "base": "plano_acotado",
        "fuente": "data/emplazamiento/encajes-finalistas.json",
        "vertices_locales_m": [[0, 0], [250, 0], [250, 200], [0, 200]],
        "superficie_documental_m2": 50000.0,
        "ocupacion": 0.7,
        "techo_maximo_m2": 50000.0,
        "retranqueo_m": 5.0,
        "frente_retranqueo_m": 5.0,
        "retranqueo_condicion": "Caso sintético de prueba",
        "nota": "Solo prueba geométrica",
        "almacen_origen_m": [50.0, 40.0],
        "nave_caja_m": [50.0, 40.0, 160.3, 138.2],
        "patio_caja_m": [patio_x0, 40.0, 50.0, 98.6],
        "ampliaciones_cajas_m": [[160.3, 40.0, 200.3, 138.2]],
        "personal_caja_m": [50.0, 10.0, 160.3, 35.0],
        "acceso_trazado_m": [[0.0, 69.3], [patio_x0, 69.3]],
        "acceso_ancho_m": 8.0,
        "personal_trazado_m": [[105.0, 0.0], [105.0, 10.0]],
        "personal_ancho_m": 6.0,
        "vehiculos_origen_m": [patio_x0 + 1.0, 42.0],
        "vehiculos_sentido": "x",
        "giro_centro_m": [(patio_x0 + 50.0) / 2, 69.3],
        "muelles": [
            {"id": "entrada", "segmento_m": [[50.0, 45.0], [50.0, 65.0]]},
            {"id": "salida", "segmento_m": [[50.0, 70.0], [50.0, 90.0]]},
        ],
        "distribucion_interior": {"tipo": "plantilla_comun", "origen_m": [50.0, 40.0]},
    }


@pytest.fixture
def config(model, monkeypatch):
    live = _datos_sqlite.load(ROOT / "data/emplazamiento/encajes-finalistas.json")
    live["programa_modelo"] = "antecedente"
    live["programa"] = "data/emplazamiento/envolvente-planta-preliminar.json"
    live["casos"] = [
        _synthetic_case("SINT-01", "Parcela sintética A", patio_x0=15.0),
        _synthetic_case("SINT-02", "Parcela sintética B", patio_x0=25.0),
    ]
    orig_read_json = model.read_json
    monkeypatch.setattr(
        model,
        "read_json",
        lambda p: {"finalistas": ["SINT-01", "SINT-02"]}
        if p == live["preseleccion"]
        else orig_read_json(p),
    )
    return live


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


def test_no_presenta_un_patio_superpuesto_a_la_nave_como_encaje(model, config):
    config["casos"][0]["patio_caja_m"] = [40, 40, 75, 98.6]
    with pytest.raises(ValueError, match="sin_solapes_nave_exteriores.*False"):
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


def test_el_crecimiento_no_cubre_carencias_del_programa_inicial(model, config):
    config["casos"][0]["nave_caja_m"] = [15, 27.5, 100, 107.5]
    config["casos"][0].pop("distribucion_interior", None)
    with pytest.raises(ValueError, match="escenario_holgado_inicial_cubierto.*False"):
        model.calculate(config)


def test_no_reduce_almacen_para_hacer_caber_la_nave(model, config):
    config["almacen_dimensiones_m"] = [50, 50]
    with pytest.raises(ValueError, match="Almacén desfasado"):
        model.calculate(config)


def test_una_ampliacion_que_invade_el_patio_no_es_reserva_util(model, config):
    config["casos"][0]["ampliaciones_cajas_m"] = [[15, 40, 50, 98.6]]
    with pytest.raises(ValueError, match="ampliacion_identificada.*False"):
        model.calculate(config)


def test_no_recorta_el_patio_con_el_lindero_para_aparentar_cabida(model, config):
    config["casos"][1]["patio_caja_m"] = [-5, 40, 50, 98.6]
    with pytest.raises(ValueError, match="patio_rectangular_dentro_parcela.*False"):
        model.calculate(config)


def test_rechaza_compresion_de_nave_sobre_bloques_funcionales(model, config):
    config["casos"][0]["nave_caja_m"] = [50, 40, 155, 138.2]
    with pytest.raises(ValueError, match="Bloque funcional fuera"):
        model.calculate(config)
