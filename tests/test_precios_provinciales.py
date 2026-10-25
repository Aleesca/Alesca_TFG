"""Comprueba fecha, uso, ponderación y separación entre referencia y oferta."""

import importlib.util
import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "precios", ROOT / "scripts/actualizar_precios_emplazamiento.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def sample():
    """Lee las ofertas primarias conservadas para el cálculo provincial."""
    return json.loads((ROOT / M.SAMPLE).read_text(encoding="utf-8"))


def test_la_actualizacion_lee_la_muestra_y_no_el_catalogo():
    assert M.INPUTS == (
        "data/emplazamiento/precios-suelo.json",
        "data/emplazamiento/precios-industriales-muestra-provincial.json",
        "data/emplazamiento/comparacion-criterios.json",
    )
    assert M.SAMPLE == M.INPUTS[1]


def test_ponderacion_por_superficie_y_no_promedio_de_unitarios():
    refs = M.provincial_benchmarks(sample())
    assert refs["Teruel"]["precio_medio_eur_m2"] == pytest.approx(137710.28 / 7052)
    assert refs["Zaragoza"]["precio_medio_eur_m2"] == pytest.approx(2025919 / 22071.8)
    assert refs["Zaragoza"]["media_con_igual_peso_por_municipio_eur_m2"] == 62.5
    soria = refs["Soria"]
    assert soria["parcelas"] == 28
    assert soria["municipios"] == ["Los Rábanos", "Navaleno", "Vinuesa"]
    assert soria["superficie_muestra_m2"] == pytest.approx(37731)
    assert soria["importe_base_muestra_eur"] == pytest.approx(521099.95)
    assert soria["precio_medio_eur_m2"] == pytest.approx(521099.95 / 37731)
    assert round(soria["precio_medio_eur_m2"], 2) == 13.81
    assert round(soria["media_con_igual_peso_por_municipio_eur_m2"], 2) == 18.58
    assert M.price_score(soria["precio_medio_eur_m2"]) == 100


@pytest.mark.parametrize(
    "field,value",
    [
        ("fecha_precio", "2022-12-31"),
        ("uso", "residencial"),
        ("superficie_m2", 0),
        ("importe_base_eur", float("nan")),
    ],
)
def test_rechaza_datos_anteriores_no_industriales_o_invalidos(field, value):
    data = sample()
    data["ofertas"][0][field] = value
    with pytest.raises(ValueError):
        M.provincial_benchmarks(data)


def test_no_duplica_parcelas_ni_usa_un_unico_municipio():
    data = sample()
    data["ofertas"].append(deepcopy(data["ofertas"][0]))
    with pytest.raises(ValueError, match="duplicada"):
        M.provincial_benchmarks(data)
    data["ofertas"] = [data["ofertas"][0]]
    with pytest.raises(ValueError, match="dos municipios"):
        M.provincial_benchmarks(data)


def test_prioridad_oferta_y_rechazo_de_media_antigua():
    ref = M.provincial_benchmarks(sample())["Teruel"]
    parcel = {"referencia_provincial_industrial": ref}
    assert M.reference_price(parcel)["eur_m2"] == ref["precio_medio_eur_m2"]
    parcel["referencia_provincial_industrial"]["fecha_dato"] = "2012-04-03"
    with pytest.raises(ValueError, match="2023"):
        M.reference_price(parcel)
    parcel["precio_por_m2_publicado_eur"] = 80
    assert M.reference_price(parcel)["eur_m2"] == 80


def test_estimacion_no_se_convierte_en_oferta_y_respeta_area_del_lote():
    from evaluar_comparacion_emplazamientos import acquisition_contrast

    prices = json.loads(
        (ROOT / "data/emplazamiento/precios-suelo.json").read_text(encoding="utf-8")
    )
    rows = {r["espacio_id"]: r for r in acquisition_contrast(prices)["parcelas"]}
    for key in ("ESP-ARA-01", "ESP-ARA-03"):
        assert rows[key]["desembolso_base_sin_iva_eur"] is None
        assert rows[key]["precio_unitario_base_eur_m2"] is None
    assert rows["ESP-ARA-01"]["superficie_base_estimacion_m2"] == 35200.36
    assert rows["ESP-ARA-01"]["importe_referencia_estimado_eur"] == 687386.76
    assert rows["ESP-ARA-03"]["importe_referencia_estimado_eur"] == 3099944.83
    assert rows["ESP-CYL-04"]["desembolso_base_sin_iva_eur"] is None
    assert rows["ESP-CYL-04"]["precio_unitario_base_eur_m2"] is None
    assert rows["ESP-CYL-04"]["tipo_dato"] == "media_muestra_provincial_industrial"
    assert rows["ESP-CYL-04"]["superficie_base_estimacion_m2"] == 38792.92
    assert rows["ESP-CYL-04"]["importe_referencia_estimado_eur"] == 535766.05
