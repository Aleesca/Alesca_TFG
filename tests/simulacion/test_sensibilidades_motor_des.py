import sensibilidades_motor_des as sens
from cerrar_capacidad import capacidad_estatica
from simulador import planta


def test_la_planta_base_opera_sin_reglaje_periodico_y_conserva_los_tiempos_de_cambio():
    rutas, _, _, opciones = planta.entradas()
    assert all(
        sub.lote_preparacion == 0
        for ruta in rutas.values()
        for paso in ruta
        for sub in paso.suboperaciones
    )
    op60_110 = [
        sub
        for paso in rutas["CIG"]
        if paso.recurso == "centro_taladrado_OP60_110"
        for sub in paso.suboperaciones
    ]
    assert opciones["campanas"] == {"centro_taladrado_OP60_110": 48}
    assert all(sub.preparacion_s > 0 for sub in op60_110)


def test_los_lotes_historicos_siguen_reproducibles_sin_alterar_la_base():
    rutas_20 = planta.entradas(lote_reglaje=sens.LOTE_HISTORICO_20)[0]
    assert all(
        sub.lote_preparacion == 20 for paso in rutas_20["CUL"] for sub in paso.suboperaciones
    )
    assert all(
        sub.lote_preparacion == 1000
        for familia in ("TAP", "CIG")
        for paso in rutas_20[familia]
        for sub in paso.suboperaciones
    )
    rutas_1000 = planta.entradas(lote_reglaje=1000)[0]
    assert all(
        sub.lote_preparacion == 1000
        for ruta in rutas_1000.values()
        for paso in ruta
        for sub in paso.suboperaciones
    )


def test_consumidores_estaticos_admiten_lote_preparacion_cero():
    res = capacidad_estatica(planta.entradas(), {"base": 0.996}, 0.85)
    assert res["cuello_por_familia"]


def test_las_alternancias_de_cuna_reducen_la_cobertura_del_respaldo(monkeypatch):
    con_cambios = planta.lavado_tapa_en_cul03(0.95)
    monkeypatch.setattr(planta, "CAMBIO_CUNA_H", 0)
    assert con_cambios < planta.lavado_tapa_en_cul03(0.95)


def test_recarga_agrupada_cubre_cada_paso_de_mecanizado_una_vez():
    casos = dict(sens.variantes_operativas())
    manual = casos["parque_manual_corta"]["reposicion_herramienta"]
    atc = casos["parque_atc_corta"]["reposicion_herramienta"]
    assert atc.keys() == manual.keys() == casos["mecanizado"]["reposicion_herramienta"].keys()
    assert atc["OP-60"][0] == 2 * manual["OP-60"][0]
    assert atc["OP-110"][0] > atc["OP-60"][0]
    assert atc["OP-30"] == manual["OP-30"]


def test_solo_las_gemelas_eximen_la_verificacion_por_desgaste():
    casos = dict(sens.variantes_operativas())
    manual = set(casos["parque_manual_corta"]["recargas_preajustadas"])
    atc = set(casos["parque_atc_corta"]["recargas_preajustadas"])
    assert atc - manual == {"OP-60", "OP-110"}
    assert {"OP-20", "OP-100", "TAP-01"} <= manual
    assert not atc.intersection({"OP-30", "OP-90"})


def test_admision_exige_turno_neto_y_vaciado_sin_redondear():
    fila = {"cumple": True, "margen_h": 25, "vacia_al_cierre": True, "cabe_alm_pt_325": True}
    assert sens.evaluar(fila, 17)["admisible"]
    assert not sens.evaluar(fila, 17.01)["admisible"]
    assert not sens.evaluar(fila | {"vacia_al_cierre": False}, 17)["admisible"]
    assert not sens.evaluar({"cumple": False, "margen_h": None}, 17)["admisible"]


def test_la_oferta_atc_solo_amplia_la_recarga_de_aluminio():
    casos = dict(sens.variantes_operativas())
    compra = dict(sens.contrastes_compra(casos))["aluminio_atc"]
    base = casos["parque_atc_corta"]["reposicion_herramienta"]
    for op, (vida, cambio) in compra["reposicion_herramienta"].items():
        if op.startswith(("CUL-", "TAP-")):
            assert cambio > base[op][1]
            assert vida == base[op][0]
        else:
            assert (vida, cambio) == base[op]


def test_planta_nominal_aplica_la_oferta_y_permite_aislar_el_desgaste():
    casos = dict(sens.variantes_operativas())
    oferta = dict(sens.contrastes_compra(casos))["aluminio_atc"]
    opciones = planta.entradas()[3]
    assert all(opciones[k] == v for k, v in oferta.items())
    control = planta.entradas(**casos["sin_desgaste"])[3]
    assert not any(control.get(k) for k in oferta)
