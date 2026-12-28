"""El cambio de cesta cabe con la implantación y las cotas del modelo."""

from comprobar_carga_horno import calcular


def test_la_carretilla_carga_los_tres_hornos_sin_ocupar_la_espera():
    resultado = calcular()
    assert resultado["horquilla_necesaria_m"] <= resultado["horquilla_supuesta_m"]
    assert resultado["bruto_modelo_kg"] <= resultado["capacidad_por_vuelco_kg"]
    assert len(resultado["barridos"]) == 3
    for barrido in resultado["barridos"]:
        assert barrido["separacion_hornos_m"] > 0
        assert barrido["invasion_wip_cig_2a_m2"] == 0
