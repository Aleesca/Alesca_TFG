from periodos_activos import diagnostico


def tramo(u, a, b):
    return {"recurso": "torno", "unidad": u, "inicio_s": a, "fin_s": b}


def test_cambio_entre_paralelas_y_recorte():
    eventos = {
        "fases": [tramo(0, 0, 4), tramo(0, 4, 10), tramo(1, 8, 19), tramo(2, 7, 9)],
        "incidentes": [],
    }
    d = diagnostico(eventos, 6, 12)
    assert d["cuellos"] == [
        {"inicio_s": 6, "fin_s": 8, "puestos": [("torno", 0)]},
        {"inicio_s": 8, "fin_s": 10, "puestos": [("torno", 0), ("torno", 1)]},
        {"inicio_s": 10, "fin_s": 12, "puestos": [("torno", 1)]},
    ]


def test_espera_de_tecnico_interrumpe_el_periodo_y_reparacion_lo_reanuda():
    eventos = {
        "fases": [tramo(0, 0, 3), tramo(0, 6, 7)],
        "incidentes": [{**tramo(0, 3, 6), "reparacion_s": 5}],
    }
    assert diagnostico(eventos, 0, 7)["periodos"] == [(0, 3, ("torno", 0)), (5, 7, ("torno", 0))]


def test_empate_con_redondeo_flotante_conserva_ambos_lideres():
    eventos = {
        "fases": [tramo(0, 100.1, 160.1), tramo(1, 100.2, 160.2)],
        "incidentes": [],
    }
    cuellos = diagnostico(eventos, 100.1, 160.2)["cuellos"]
    assert cuellos[1] == {
        "inicio_s": 100.2,
        "fin_s": 160.1,
        "puestos": [("torno", 0), ("torno", 1)],
    }
