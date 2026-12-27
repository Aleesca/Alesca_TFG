"""Regresiones del cierre conjunto de costes."""


import calcular_costes_cierre_conjunto as cierre


def test_sustitucion_flota_y_conciliacion():
    casos = cierre.calcular()["casos"]
    esperados = {
        f"{nombre}_{limpieza}"
        for nombre in cierre.manutencion.calcular()["economia"]
        for limpieza in ("externa", "propia")
    }
    assert set(casos) == esperados
    assert len(casos) == 4
    # El plus llega a la plantilla a turnos de cada variante, no solo a la de cov4; oficina e ingeniería, sin él.
    plus = cierre.datos.load(cierre.complementos.DESTINO)["partidas"]["plus_domingos_festivos"]
    caso = casos["almacen_tripulado_externa"]
    total_plus = plus["eur_ano"]["base"] + caso["pasos_eur_ano"]["ajuste_plus_domingos_festivos"]
    assert round(total_plus / plus["eur_persona_ano"]) == 502
    for nombre, caso in casos.items():
        assert (
            abs(
                caso["total_eur_ano"]
                - sum(caso["familias_eur_ano_referencia"].values())
                - caso["comun_y_diferenciales_no_asignados_eur_ano"]
            )
            < 0.02
        )
        if nombre.startswith("almacen_automatico"):
            assert caso["capex_cinco_autonomas_pendiente"]
            assert caso["pasos_eur_ano"]["flota_licencias"] == 0
        else:
            assert caso["pasos_eur_ano"]["flota_licencias"] == -5 * cierre.equipos.LICENCIA
