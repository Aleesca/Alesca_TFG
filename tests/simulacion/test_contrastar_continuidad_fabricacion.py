"""Comprobación del contraste con producción agrupada y horizonte finito."""


from contrastar_continuidad_fabricacion import _flujo, _recuperacion


def test_retornar_al_ritmo_no_absorbe_el_atraso_durante_el_vaciado():
    referencia = [0.5, 0.5, 2.5, 2.5, 4.5, 4.5, 6.5, 6.5]
    con_fallo = [0.5, 0.5, 4.5, 4.5, 6.5, 6.5, 8.0, 8.0]
    cortes = [2, 4, 6, 8]
    flujo = _flujo(con_fallo, 1.0, cortes)
    recuperacion = _recuperacion(
        referencia,
        con_fallo,
        intervalo=1.0,
        cortes=cortes,
        inicio_fallo=2.0,
        fin_reparacion=4.0,
    )
    assert flujo["delta_wip"] == 2
    assert recuperacion["deficit_maximo_piezas"] == 2
    assert recuperacion["saldo_piezas_pendientes_al_cierre"] == 2
    assert recuperacion["retorno_ritmo_desde_reparacion_s"] == 4.0
    assert recuperacion["absorcion_desde_reparacion_s"] is None
