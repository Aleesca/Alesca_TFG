"""El contraste vigente de plazo no pisa el archivo histórico de oleadas."""

import pytest

import cerrar_capacidad_u45 as cerrar
import medir_cola_ocupacion_u45 as colas
import validar_plazo_cobertura_continua_u45 as vigente
import validar_plazo_reparto_u45 as plazo


def test_el_contraste_vigente_no_pisa_el_registro_de_oleadas():
    assert vigente.DESTINO != plazo.DESTINO
    with pytest.raises(ValueError, match="registro histórico"):
        plazo.guardar({}, {}, destino=plazo.DESTINO)
    with pytest.raises(ValueError, match="registro histórico"):
        plazo.guardar({}, {})


def test_scripts_historicos_rechazan_sobrescribir_registros_de_oleadas():
    with pytest.raises(ValueError, match="registro histórico"):
        colas.main(colas.DESTINO)
    with pytest.raises(ValueError, match="registro histórico"):
        cerrar.main(cerrar.DESTINO)
