"""El contraste vigente de plazo no pisa el archivo histórico de oleadas."""

import validar_plazo_cobertura_continua_u45 as vigente
import validar_plazo_reparto_u45 as plazo


def test_el_contraste_vigente_no_pisa_el_registro_de_oleadas():
    assert vigente.DESTINO != plazo.DESTINO
