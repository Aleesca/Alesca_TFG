"""Comprobaciones del cálculo y fronteras del bloque de costes de preformas (V300000)."""

from __future__ import annotations

import pytest

import almacen_datos as datos
from scripts import calcular_costes_preformas as cp


def test_calculo_costes_preformas_respeta_frontera_y_escala():
    """Verifica identidades V300000, separación de metal base y estado abierto de preforma."""
    fuentes = cp.construir_fuentes()
    assert len(fuentes["fuentes"]) >= 15
    assert all(not f["adoptable_como_preforma"] for f in fuentes["fuentes"])

    resultado = cp.calcular_resultados(datos.digest(cp.DESTINO_FUENTES))
    prog = resultado["programa"]
    assert prog["escenario"] == "V300000"
    assert prog["entradas_anuales_por_familia"] == 303461
    assert prog["piezas_buenas_anuales_por_familia"] == 300000
    assert prog["muestras_destructivas_ciguenal_incluidas"] == 304
    assert prog["merma_externa_proveedor_anadida"] == 0
    assert prog["credito_viruta_chatarra_eur"] == 0.0

    # Ninguna preforma conformada se cierra sin respaldo público suficiente
    for nombre in ("culata", "tapa_culata", "ciguenal"):
        fam = resultado["familias"][nombre]
        assert fam["referencia_metal_nominal"]["adoptable_como_preforma"] is False
        assert fam["preforma_conformada"]["estado"] == "pendiente_cotizacion"
        adoptado = fam["preforma_conformada"]["valor_adoptado"]
        assert adoptado["eur_preforma"] is None
        assert adoptado["eur_ano"] is None
        assert adoptado["eur_pieza_buena"] is None

    # Identidad aritmética en tapa (Fastmarkets MB-AL-0005: 2,43-2,53 EUR/kg * 5,7822 kg)
    tapa_min = resultado["familias"]["tapa_culata"]["referencia_metal_nominal"][
        "intervalo_referencial"
    ]["min"]
    assert tapa_min["eur_preforma"] == pytest.approx(14.05, abs=0.01)
    assert tapa_min["eur_ano"] == pytest.approx(5.7822 * 2.43 * 303461, abs=1.0)
    assert tapa_min["eur_pieza_buena"] == pytest.approx(
        tapa_min["eur_ano"] / 300000, abs=0.01
    )

    # Identidad aritmética en culata y cigüeñal
    cul_min = resultado["familias"]["culata"]["referencia_metal_nominal"][
        "intervalo_referencial"
    ]["min"]
    assert cul_min["eur_preforma"] == pytest.approx(56.73, abs=0.01)
    cig_ref = resultado["familias"]["ciguenal"]["referencia_metal_nominal"][
        "referencia_minorista_no_adoptable"
    ]
    assert cig_ref["eur_preforma"] == pytest.approx(63.87, abs=0.01)
