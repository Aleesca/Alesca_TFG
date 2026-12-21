import comprobar_entregas_cliente_u45 as entregas


def test_la_cita_sin_bastidores_completos_se_aplaza_y_fija_el_stock_inicial():
    # 18 pz por hora y dos citas de un bastidor: la primera llega antes de la primera liberación.
    fila = entregas.comprobar_entregas("CUL", [18, 18], [(0.5, 1), (2.5, 1)], 1.0)
    assert fila["saldo_minimo_pz"] == -12
    assert fila["stock_inicial_minimo_bastidores"] == 1
    assert fila["citas_aplazadas"] == 1
    assert fila["retraso_maximo_cita_h"] == 0.5
    assert fila["pico_alm_pt_desde_cero_bastidores"] == 2  # 36 - 12 liberadas y cargadas
    assert fila["pico_alm_pt_con_stock_inicial_bastidores"] == 3


def test_el_rechazo_y_las_muestras_dejan_cita_sin_servir():
    citas = [(1.0, 1)]
    assert entregas.comprobar_entregas("CUL", [12], citas, 1.0)["citas_sin_servir"] == 0
    assert entregas.comprobar_entregas("CIG", [12], citas, 1.0)["citas_sin_servir"] == 1
    assert entregas.comprobar_entregas("CUL", [12], citas, 0.99)["citas_sin_servir"] == 1


def test_las_citas_reparten_el_ano_en_bastidores_y_no_avanzan_con_la_planta_cerrada():
    fabrica = ["2025-01-02", "2025-01-03"]
    citas = entregas.citas_anuales("CUL", ["2025-01-02", "2025-01-04"], fabrica, 0.0)
    assert sum(n for _, n in citas) == entregas.BUENAS // entregas.PIEZAS_BASTIDOR
    assert citas[0][0] == 0.75
    assert {hora for hora, _ in citas[5:]} == {48}
