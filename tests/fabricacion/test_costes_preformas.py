import pytest

import calcular_costes_preformas as preformas


@pytest.mark.parametrize("familia", ["culata", "tapa_culata", "ciguenal"])
def test_sensibilidad_del_metal_no_revaloriza_la_transformacion(familia):
    precios = [3.65, 3.75] if familia == "culata" else [2.4, 2.5]
    coste = preformas.estimar(familia, 10, precios, 1, 1, 1000, 990)
    base = coste["base"]
    banda = coste["sensibilidad"]["metal_y_rendimiento"]
    assert coste["min"]["eur_ano"] <= banda["min"]["eur_ano"] < base["eur_ano"]
    assert base["eur_ano"] < banda["max"]["eur_ano"] <= coste["max"]["eur_ano"]
    for extremo in banda.values():
        for concepto, valor in base["desglose_eur_preforma"].items():
            if concepto != "metal_exw":
                assert extremo["desglose_eur_preforma"][concepto] == valor


def test_precio_de_fundicion_ya_incluye_metal_y_servicios():
    # Para el volumen publicado, el importe debe recuperar la venta neta del INE.
    coste = preformas.estimar("culata", 12, [3.65, 3.75], 1.08, 22, 22000, 21700)
    assert coste["base"]["eur_ano"] == 2_592_000


@pytest.mark.parametrize("familia", ["culata", "tapa_culata", "ciguenal"])
def test_sensibilidades_separan_precio_y_rendimiento(familia):
    coste = preformas.estimar(familia, 10, [3.65, 3.75], 1, 1, 1000, 990)
    base = coste["base"]
    for extremo in coste["sensibilidad"]["precio_metal"].values():
        assert extremo["rendimiento_neto"] == base["rendimiento_neto"]
    for extremo in coste["sensibilidad"]["rendimiento"].values():
        assert extremo["metal_eur_kg"] == base["metal_eur_kg"]
    assert coste["sensibilidad"]["rendimiento"]["min"]["eur_ano"] < base["eur_ano"]
    assert coste["sensibilidad"]["rendimiento"]["max"]["eur_ano"] > base["eur_ano"]


@pytest.mark.parametrize("familia", ["culata", "ciguenal"])
def test_mas_lotes_aumentan_los_servicios_sin_revalorar_conversion(familia):
    coste = preformas.estimar(familia, 10, [3.65, 3.75], 1, 100, 10000, 9900)
    base = coste["base"]["desglose_eur_preforma"]
    menos = coste["sensibilidad"]["numero_lotes"]["min"]["desglose_eur_preforma"]
    mas = coste["sensibilidad"]["numero_lotes"]["max"]["desglose_eur_preforma"]
    assert menos["certificado"] < base["certificado"] < mas["certificado"]
    assert menos["conversion"] == base["conversion"] == mas["conversion"]
    if familia == "culata":
        assert menos["end"] <= base["end"] <= mas["end"]
    else:
        assert menos["end"] == base["end"] == mas["end"]
