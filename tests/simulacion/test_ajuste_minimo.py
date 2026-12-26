"""Criterio de riesgo, corte a 5.640 h y elección del refuerzo."""

import pytest

from dimensionar_ajuste_minimo import (
    ESPECIFICACIONES,
    HORAS,
    REPARTOS_MEC,
    RESERVA_CLIENTE,
    SEMILLAS,
    _desglose_disponibilidad,
    clave_de,
    criterio_riesgo,
    espera_alm_ent_simultanea_max,
    espera_alm_ent_simultanea_max_bastidores,
    evaluar,
    evaluar_entregas_alm_pt,
    horas_de_presencia,
    probabilidad_insuficiente,
    resumir_familia,
    seleccionar,
)

FAMILIAS = ("CUL", "TAP", "CIG")


@pytest.fixture(scope="module")
def criterio():
    return criterio_riesgo()


def test_presupuesto_de_plazo_no_consume_de_nuevo_el_cinco_por_ciento(criterio):
    assert criterio["riesgo_conjunto_acotado"] <= criterio["alpha_total"]
    # Sin reserva de plazo se recuperan los cupos del programa vigente.
    assert criterio["cupos_sin_reserva_de_plazo"] == {
        "CUL": 303461,
        "TAP": 303461,
        "CIG": 303768,
    }
    for f, cupo in criterio["cupos_liberadas"].items():
        alpha = criterio["alpha_rechazo_por_familia"]
        assert probabilidad_insuficiente(f, cupo, criterio["p_U"]) <= alpha
        assert probabilidad_insuficiente(f, cupo - 1, criterio["p_U"]) > alpha


def test_vaciado_de_agosto_cuenta_como_presencia_y_el_cierre_no():
    pausa = (100 * 3600.0, 604 * 3600.0)
    assert horas_de_presencia(99 * 3600.0, pausa, 4.0) == 99
    assert horas_de_presencia(102 * 3600.0, pausa, 4.0) == 102
    assert horas_de_presencia(604 * 3600.0, pausa, 4.0) == 104


def test_retraso_de_flujo_no_incluye_el_cierre():
    pausa = (20.0, 20.0 + 504 * 3600.0)
    reapertura = pausa[1]
    llegadas = [0.0, 10.0, reapertura, reapertura + 10.0]
    fines = [15.0, 25.0, reapertura + 15.0, reapertura + 25.0]
    fila = resumir_familia(list(zip(range(4), llegadas, fines, strict=True)), pausa, 5 / 3600, 4)
    assert fila["retraso_flujo_h"]["max"] == pytest.approx(15 / 3600)
    assert fila["h_liberacion_cupo"] == pytest.approx(50 / 3600)


def _trayectoria(
    criterio, *, en_curso=0, sin_admitir=0, cadencia=54.0, mant="cov3", **caso
):
    """Trayectoria sintética con su estado al corte de 5.640 h."""
    familias = {}
    for f in FAMILIAS:
        cupo = criterio["cupos_liberadas"][f]
        entradas = cupo - sin_admitir
        familias[f] = {
            "entradas_admitidas": cupo,
            "entradas_hasta_corte": entradas,
            "liberadas_hasta_corte": entradas - en_curso,
            "h_ultima_entrada": 5630.0,
            "h_liberacion_cupo": 5645.0 if en_curso or sin_admitir else 5636.0,
            "retraso_flujo_h": {"plazo": 4.0, "max": 5.0},
        }
    return {
        "cadencia_pz_h": cadencia,
        "mantenimiento": mant,
        "reparto_mec": caso.get("reparto", REPARTOS_MEC[0]),
        "semilla": caso.get("semilla", SEMILLAS[0]),
        "familias": familias,
    }


def test_corte_con_trabajo_en_curso_no_acredita_la_entrega(criterio):
    res = evaluar(_trayectoria(criterio, en_curso=200, sin_admitir=30), criterio)
    cig = res["por_familia"]["CIG"]
    assert cig["deficit_liberadas"] == 230
    assert not res["cupo_completo"]
    assert res["probabilidad_conjunta_objetivo"] is None
    # Reponer las existencias resuelve las 200 en curso, no las 30 sin admitir.
    assert cig["deficit_con_existencias_repuestas"] == 30


def test_retraso_recuperado_a_mitad_de_ano_no_penaliza_el_margen_ni_el_cumplimiento(
    criterio,
):
    tray = _trayectoria(criterio)
    # Retraso de cuantil 40 h con última entrada en 5620 h (5620 + 40 > 5640), pero el cupo
    # real se libera en 5625 h: cumple y el margen es HORAS - 5625.
    for fila in tray["familias"].values():
        fila["h_ultima_entrada"] = 5620.0
        fila["h_liberacion_cupo"] = 5625.0
        fila["retraso_flujo_h"] = {"plazo": 40.0, "max": 45.0}
    res = evaluar(tray, criterio)
    assert res["cumple"] is True
    assert res["margen_criterio_h"] == pytest.approx(HORAS - 5625.0)
    assert res["holgura_sobre_retraso_maximo_h"] == pytest.approx(HORAS - 5620.0 - 45.0)


def test_espera_alm_ent_simultanea_suma_en_la_misma_hora():
    colas = {
        ("CUL", 0, 0): {10: 400, 20: 50, 30: 10},
        ("TAP", 0, 0): {10: 20, 20: 500, 30: 10},
        ("CIG", 0, 0): {10: 15, 20: 25, 30: 300},
    }
    picos_separados = sum(max(serie.values()) for serie in colas.values())
    simultaneo = espera_alm_ent_simultanea_max(colas)
    assert simultaneo == 575  # hora 20: 50 + 500 + 25
    assert simultaneo < picos_separados
    # Redondeo al alza por familia en cada hora (12 pz/bast.): ceil(50/12)+ceil(500/12)+ceil(25/12) = 5+42+3 = 50 (> ceil(575/12)=48).
    assert espera_alm_ent_simultanea_max_bastidores(colas, 12) == 50


def test_alm_pt_detecta_desborde_intranual_aunque_cumpla_el_cupo_anual(criterio):
    pausa = (1e9, 1e9 + 10.0)
    cupos = criterio["cupos_liberadas"]

    # Producción uniforme hasta 5580 h: cumple el año y cabe dentro de 325 bastidores/familia.
    uniforme = {
        f: [(i, 0.0, (i + 1) * (5580.0 * 3600.0 / cupos[f])) for i in range(cupos[f])]
        for f in FAMILIAS
    }
    ok = evaluar_entregas_alm_pt(uniforme, pausa, 0.0)
    assert ok["cabe_alm_pt_325"] is True
    assert all(v <= RESERVA_CLIENTE for v in ok["stock_inicial_minimo_bastidores"].values())

    # Parada temprana de 100 h en CUL (entre h=100 y h=200) que recupera antes de 5620 h (< 5640 h):
    # libera todo el cupo en plazo, pero el atraso intranual rebasa 325 bastidores.
    n_cul = cupos["CUL"]
    antes_n = 5_400
    antes = [(i, 0.0, (i + 1) * (100.0 * 3600.0 / antes_n)) for i in range(antes_n)]
    resto = n_cul - antes_n
    despues = [
        (antes_n + i, 0.0, (200.0 + (i + 1) * (5420.0 / resto)) * 3600.0)
        for i in range(resto)
    ]
    con_parada = {**uniforme, "CUL": antes + despues}
    assert con_parada["CUL"][-1][2] / 3600.0 <= HORAS
    desborde = evaluar_entregas_alm_pt(con_parada, pausa, 0.0)
    assert desborde["cabe_alm_pt_325"] is False
    assert desborde["stock_inicial_minimo_bastidores"]["CUL"] > RESERVA_CLIENTE


def test_disponibilidad_separa_preventivo_y_usa_exposicion_ocupada():
    mantenimiento = {
        "proceso_por_recurso_h": {"m1": 900.0},
        "preparacion_por_recurso_h": {"m1": 80.0},
        "espera_personal_total_por_recurso_h": {"m1": 20.0},
        "reparacion_por_recurso_h": {"m1": 54.0},  # 50 h preventivo fijado + 4 h correctivo
        "preventivo_fijado_por_recurso_h": {"m1": 50.0},
        "espera_mant_por_recurso_h": {"m1": 1.0},
    }
    res = _desglose_disponibilidad({}, {}, {"m1"}, mantenimiento)
    assert res["exposicion_maquinas_h"] == pytest.approx(1000.0)
    assert res["reparacion_correctiva_h"] == pytest.approx(4.0)
    assert res["preventivo_fijado_h"] == pytest.approx(50.0)
    assert res["disponibilidad_correctiva_pct"] == pytest.approx(100.0 * 1000 / 1004)
    assert res["disponibilidad_efectiva_pct"] == pytest.approx(100.0 * 1000 / 1005)


def test_preventivo_aplazado_no_entra_como_correctivo_en_disponibilidad():
    import piloto_integrado as piloto
    from simulacion_estocastica.muestreo import flujos
    from simulador import motor, planta

    rutas, parque, takt, opciones = planta.entradas(semilla=20263041, paradas_preventivo=False)
    maquina = "torno_pistas_OP20"
    # Con llegadas activas en el primer recurso de CIG, el preventivo en t=5000 s se aplaza.
    opciones = {
        **opciones,
        "paradas_fijadas": ((maquina, 0, 5000.0, 3600.0, True),),
    }
    resumen, _, _ = piloto._correr(
        (rutas, parque, takt, opciones),
        120,
        motor.Politica(),
        next(flujos(20263041, 1)),
    )
    mant = resumen["mantenimiento_detalle"]
    hechas = resumen["paradas_fijadas_hechas"]
    assert len(hechas) == 1
    rec, u, pedida, fin, dur, preventiva = hechas[0]
    assert (rec, u, pedida, dur, preventiva) == (maquina, 0, 5000.0, 3600.0, True)
    assert fin - dur > pedida  # Aplazado tras la fecha solicitada.
    assert mant["preventivo_fijado_por_recurso_h"][maquina] == pytest.approx(1.0)
    desglose = _desglose_disponibilidad(rutas, {"CUL": 120, "TAP": 120, "CIG": 120}, {maquina}, mant)
    assert desglose["preventivo_fijado_h"] == pytest.approx(1.0)
    assert desglose["reparacion_correctiva_h"] == pytest.approx(0.0)
    assert desglose["disponibilidad_correctiva_pct"] == pytest.approx(100.0)


def test_se_elige_el_menor_refuerzo_que_cumple_en_todas_las_replicas(criterio):
    casos = [(r, s) for r in REPARTOS_MEC for s in SEMILLAS]
    alternativas = (
        # Sin refuerzo, pero falla en un caso: no es elegible.
        (54.0, "cov3", casos, casos[-1]),
        # Sin técnicos añadidos aunque corra más que la siguiente.
        (54.2, "cov3", casos, None),
        (54.0, "cov4", casos, None),
        # Cumple, pero le faltan réplicas.
        (54.1, "cov3", casos[:1], None),
    )
    trayectorias = {}
    for cadencia, mant, probados, falla in alternativas:
        for reparto, semilla in probados:
            trayectorias[cadencia, mant, reparto, semilla] = _trayectoria(
                criterio,
                en_curso=1 if (reparto, semilla) == falla else 0,
                cadencia=cadencia,
                mant=mant,
                reparto=reparto,
                semilla=semilla,
            )
    elegida = seleccionar(trayectorias, criterio)["equilibrada"]
    assert (elegida["cadencia_pz_h"], elegida["mantenimiento"]) == (54.2, "cov3")


def test_resultado_publicado_entrega_con_el_preventivo_completo(criterio):
    import almacen_datos as datos
    from dimensionar_ajuste_minimo import DESTINO
    from simulador.planta import MANTENIMIENTOS

    informe = datos.load(DESTINO)
    assert set(informe["des_anual"]) == {clave_de(e) for e in ESPECIFICACIONES}
    previsto = informe["ventanas_sin_produccion"]["preventivo_trasladable_h"]
    for t in informe["des_anual"].values():
        trasladado = MANTENIMIENTOS[t["mantenimiento"]]["preventivo_trasladado"]
        assert t["preventivo_ejecutado_h"] == pytest.approx(
            0.0 if trasladado else previsto, abs=0.5
        )
    elegida = informe["seleccion"]["equilibrada"]
    for caso in elegida["casos"]:
        clave = clave_de(
            (
                elegida["cadencia_pz_h"],
                elegida["mantenimiento"],
                caso["reparto_mec"],
                caso["semilla"],
            )
        )
        res = evaluar(informe["des_anual"][clave], criterio)
        assert res["cumple"]
        assert res["probabilidad_conjunta_objetivo"] >= 0.95
