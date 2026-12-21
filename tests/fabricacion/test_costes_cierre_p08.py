"""Regresiones del puente económico P08."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "fabricacion"))
import calcular_costes_cierre_p08 as p08


def test_sustitucion_flota_y_conciliacion():
    casos = p08.calcular()["casos"]
    esperados = {
        f"{nombre}_{limpieza}"
        for nombre in p08.manutencion.calcular()["economia"]
        for limpieza in ("externa", "propia")
    }
    assert set(casos) == esperados
    assert len(casos) == 6
    # El plus llega a la plantilla a turnos de cada variante, no solo a la de cov4; oficina e ingeniería, sin él.
    plus = p08.datos.load(p08.complementos.DESTINO)["partidas"]["plus_domingos_festivos"]
    caso = casos["tripulado_2_residuales_4_almacen_externa"]
    total_plus = plus["eur_ano"]["base"] + caso["pasos_eur_ano"]["ajuste_plus_domingos_festivos"]
    assert round(total_plus / plus["eur_persona_ano"]) == 494
    for nombre, caso in casos.items():
        assert (
            abs(
                caso["total_eur_ano"]
                - sum(caso["familias_eur_ano_referencia"].values())
                - caso["comun_y_diferenciales_no_asignados_eur_ano"]
            )
            < 0.02
        )
        if nombre.startswith("automatico"):
            assert caso["capex_cinco_autonomas_pendiente"]
            assert caso["pasos_eur_ano"]["flota_licencias"] == 0
        else:
            assert caso["pasos_eur_ano"]["flota_licencias"] == -5 * p08.equipos.LICENCIA
