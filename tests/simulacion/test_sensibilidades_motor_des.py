from simulador import planta


def test_reglaje_de_culata_conserva_los_grupos_del_recuento():
    rutas = planta.entradas()[0]
    assert all(sub.lote_preparacion == 20 for paso in rutas["CUL"] for sub in paso.suboperaciones)
    assert all(
        sub.lote_preparacion == 1000
        for familia in ("TAP", "CIG")
        for paso in rutas[familia]
        for sub in paso.suboperaciones
    )
