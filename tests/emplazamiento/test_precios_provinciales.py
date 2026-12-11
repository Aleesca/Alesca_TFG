"""Comprueba fecha, uso, ponderación y separación entre referencia y oferta."""

import importlib.util
import sys
from copy import deepcopy
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "precios", ROOT / "scripts/emplazamiento/actualizar_precios_emplazamiento.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def sample():
    """Lee las ofertas primarias conservadas para el cálculo provincial."""
    return _datos_sqlite.load(ROOT / M.SAMPLE)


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

    refs = M.provincial_benchmarks(sample())
    prices = {
        "inmuebles": [
            {
                "espacio_id": "SINT-COMERCIAL",
                "parcela": "Parcela sintética A",
                "superficie_comercial_publicada_m2": 45000.0,
                "precio_por_m2_publicado_eur": None,
                "precio_base_publicado_eur": None,
                "referencia_provincial_industrial": refs["Teruel"],
            },
            {
                "espacio_id": "SINT-CATASTRO",
                "parcela": "Parcela sintética B",
                "superficie_adoptada_catastro_m2": 50000.0,
                "precio_por_m2_publicado_eur": None,
                "precio_base_publicado_eur": None,
                "referencia_provincial_industrial": refs["Zaragoza"],
            },
        ]
    }
    rows = {r["espacio_id"]: r for r in acquisition_contrast(prices)["parcelas"]}
    for key in ("SINT-COMERCIAL", "SINT-CATASTRO"):
        assert rows[key]["desembolso_base_sin_iva_eur"] is None
        assert rows[key]["precio_unitario_base_eur_m2"] is None
    assert rows["SINT-COMERCIAL"]["superficie_base_estimacion_m2"] == 45000.0
    assert rows["SINT-CATASTRO"]["superficie_base_estimacion_m2"] == 50000.0
