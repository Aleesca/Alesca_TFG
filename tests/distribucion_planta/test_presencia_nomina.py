"""La nómina y los aforos cuadran al sustituir a los conductores por el grupo de manutención."""


import conciliar_presencia_nomina as conciliacion
import valorar_equipamiento_sup08 as valoracion


def test_conciliacion_p05_y_limpieza():
    casos = conciliacion.calcular()["casos"]
    assert {k: v["externa"]["nomina_propia_incluida_oficina"] for k, v in casos.items()} == {
        "almacen_automatico": 509,
        "almacen_tripulado": 530,
    }
    for caso in casos.values():
        externa, propia = caso["externa"], caso["propia"]
        assert (
            propia["nomina_propia_incluida_oficina"]
            - externa["nomina_propia_incluida_oficina"]
            == 5
        )
        assert propia["aforo_por_turno"] == externa["aforo_por_turno"]
        assert "conductores" not in externa["competencias_p02_sin_conductores"]
        assert (
            externa["sustitucion_conductores"]["nomina_p05"]
            == externa["taquillas"]["manutencion_p05"]
        )


def test_valoracion_unitaria():
    casos = valoracion.calcular(dict.fromkeys(valoracion.TARIFAS, 1))
    assert [v["total_eur"] for v in casos.values()] == [120, 147]
