import comprobar_reservas_u45 as reservas
import pytest
from shapely.geometry import box


@pytest.fixture(scope="module")
def resultado():
    return reservas.calcular(), reservas.geometria()


def test_los_modulos_caben_en_suelo_libre_sin_solaparse_ni_tocar_peatones(resultado):
    r, g = resultado
    cajas = [(s["poligono"], box(*s["caja"])) for s in r["modulos"]["sitios"]]
    for i, caja in cajas:
        assert g["libres"][i].buffer(1e-6).contains(caja)
        assert caja.distance(g["exclusion"]) >= reservas.SEPARACION_PEATONAL_M - 1e-6
    for k, (_, a) in enumerate(cajas):
        assert all(a.intersection(b).area < 1e-6 for _, b in cajas[:k])


def test_cada_necesidad_de_reserva_tiene_un_sitio_distinto(resultado):
    r, _ = resultado
    cobertura = r["cobertura_de_necesidades"]
    assert cobertura["sin_sitio"] == []
    assert cobertura["cubiertos"] == cobertura["necesarios"]
    cajas = [tuple(v["caja"]) for v in cobertura["asignacion"].values()]
    assert len(set(cajas)) == len(cajas) == cobertura["necesarios"]


def test_ninguna_asignacion_usa_fondo_de_saco_habiendo_alternativa(resultado):
    r, _ = resultado
    accesos = [v["acceso"] for v in r["cobertura_de_necesidades"]["asignacion"].values()]
    assert "TRUNK-DIV-W" not in accesos


def test_margen_giro_incluye_retractil_y_puertas_no_mezclan_paso_recto_y_giro(resultado):
    r, _ = resultado
    assert all(m["MiR"] >= 1.0 for m in r["margen_de_giro_90_m"].values())
    assert all("ALM_5N" in m for m in r["margen_de_giro_90_m"].values())
    assert r["margen_de_giro_90_m"]["TRUNK-MID2"]["ALM_5N"] >= 0.4
    assert r["margen_de_giro_90_m"]["BR-AL1N"]["ALM_5N"] < 0
    for p in r["puertas_de_transferencia"]:
        assert p["tipo_paso"] == "paso_recto"
        assert p["giro_90_en_puerta"] is False
        assert "margen_sobre_giro_mir_m" not in p
        assert "margen_sobre_giro_mp2000_m" not in p
