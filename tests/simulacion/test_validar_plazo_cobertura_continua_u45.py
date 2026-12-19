"""El contraste histórico de plazo no se mezcla con la cobertura continua."""

import pytest

import validar_plazo_cobertura_continua_u45 as vigente
import validar_plazo_reparto_u45 as plazo


def test_el_registro_historico_rechaza_cobertura_continua():
    casos = {
        plazo.clave_caso(1.0, 20261130, False): {
            "regimen_pausas": "cobertura_continua",
            "espera_alm_ent_max": 0,
        }
    }
    with pytest.raises(ValueError, match="oleadas"):
        plazo.guardar({}, casos)


def test_el_contraste_vigente_no_pisa_el_registro_de_oleadas():
    assert vigente.DESTINO != plazo.DESTINO
