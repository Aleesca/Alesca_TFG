import pytest

import ensayar_capacidad_reparto as ensayo
import reparto
from simulador import planta


def test_la_reserva_no_decide_si_se_sostiene_la_admision():
    resumen = {"CUL": {"media_semillas_pz_h": 54.52, "minimo_semilla_pz_h": 54.46}}
    caso = ensayo.diagnostico(resumen, 54.1)
    assert caso["sostiene_admision"] and not caso["alcanza_reserva"]
    assert ensayo.diagnostico(resumen, 54.1, reserva=0)["alcanza_reserva"]
    assert not ensayo.diagnostico(resumen, 54.5)["sostiene_admision"]
    con_ic = {
        "CIG": {"media_semillas_pz_h": 54.77, "minimo_semilla_pz_h": 54.36, "ic95_inf_pz_h": 54.65}
    }
    assert ensayo.diagnostico(con_ic, 54.5)["sostiene_admision"]
    bajo_ic = {
        "CUL": {"media_semillas_pz_h": 53.86, "minimo_semilla_pz_h": 53.68, "ic95_inf_pz_h": 53.83}
    }
    assert not ensayo.diagnostico(bajo_ic, 54.5)["sostiene_admision"]


def test_cuadrante_y_motor_comparten_los_puestos_y_las_zonas():
    roles = reparto.subpuestos_directos()
    assert {
        r: sum(n for _, n, _, _ in filas) for r, filas in roles.items()
    } == reparto.PUESTOS_DIRECTOS
    rutas, _, _, opciones = planta.entradas()
    assert {p.recurso for p in rutas["CIG"]} == set(reparto.ZONA_POR_RECURSO)
    assert set(opciones["grupo_por_recurso"].values()) == set(reparto.DOTACION)


def test_retirar_una_maquina_retira_sus_soportes():
    def entradas(parque_extra=None):
        _, parque, _, opciones = planta.entradas(parque_extra=parque_extra)
        return parque, opciones["plazas"]

    parque, plazas = entradas()
    for etapa in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"):
        menos, plazas_menos = entradas({etapa: -1})
        assert menos == {**parque, etapa: parque[etapa] - 1}
        assert plazas_menos == {
            lugar: n - 2 if lugar.startswith(f"{etapa}:") else n for lugar, n in plazas.items()
        }


def test_un_bastidor_parcial_tambien_necesita_un_hueco_fuera_de_transferencias():
    from validar_plazo_reparto import comprobar_espacio, espacio

    capacidad = espacio()
    limite = capacidad["neto_piezas"]
    assert comprobar_espacio(limite, capacidad)["cabe_culata_alm_ent"]
    pico = comprobar_espacio(limite + 1, capacidad)
    assert not pico["cabe_culata_alm_ent"]
    assert pico["max_otros_bastidores"] == 1250
    simultaneo = comprobar_espacio(0, capacidad, limite + 1, pico_simultaneo_bastidores=30)
    assert "cabe_alm_ent" not in simultaneo
    assert simultaneo["espera_alm_ent_simultanea_bastidores"] == 30


def test_el_pico_de_espera_no_consume_la_proteccion_de_un_dia():
    import validar_plazo_reparto as plazo

    anual = plazo.datos.load("data/fabricacion/resultados/plazo-cobertura-continua.json")
    casos = anual["casos"]
    capacidad = anual["alm_ent"]
    cadencia = anual["cadencia_pz_h"]
    reserva = plazo.reserva_culata(casos, capacidad, cadencia)
    n = reserva["proteccion_24h_bastidores"]
    piezas = capacidad["piezas_por_bastidor"]
    assert (n - 1) * piezas < cadencia * 24 <= n * piezas
    assert reserva["ciclo_max_bastidores"] >= 26  # Mayor entrega prevista.
    pico = max(c["espera_bastidores"] for c in casos.values())
    assert sum(reserva.values()) + pico == capacidad["huecos_netos"]


def test_comparativa_reparto_continua_rechaza_registro_de_oleadas(monkeypatch):
    monkeypatch.setattr(
        ensayo, "correr_caso", lambda *a, **k: {"regimen_pausas": "cobertura_continua"}
    )
    with pytest.raises(ValueError, match="registro histórico"):
        ensayo.ejecutar(
            piezas=1800,
            semillas=(ensayo.SEMILLAS[0],),
            casos=("propuesto",),
            destino=ensayo.DESTINO,
        )


def test_un_ensayo_parcial_de_la_comparativa_continua_no_pisa_su_registro_canonico(monkeypatch):
    guardados = []
    monkeypatch.setattr(
        ensayo, "correr_caso", lambda *a, **k: {"regimen_pausas": "cobertura_continua"}
    )
    monkeypatch.setattr(ensayo.datos, "save", lambda destino, *a, **k: guardados.append(destino))
    parcial = {"piezas": 1800, "semillas": (ensayo.SEMILLAS[0],), "casos": ("propuesto",)}
    ensayo.ejecutar(**parcial, destino=ensayo.DESTINO_REPARTO_CONTINUA)
    ensayo.ejecutar(
        piezas=36000,
        semillas=ensayo.SEMILLAS,
        casos=tuple(ensayo.REPARTOS),
        destino=ensayo.DESTINO_REPARTO_CONTINUA,
    )
    assert guardados == [ensayo.DESTINO_PERSONALIZADO, ensayo.DESTINO_REPARTO_CONTINUA]


def test_otro_equipo_de_mantenimiento_conserva_las_bajas_de_produccion():
    import validar_plazo_reparto as plazo

    def separar(turnos):
        bajas = [t["bajas_con_polivalencia"] for t in turnos]
        return (
            [{g: n for g, n in b.items() if not g.startswith("mant_")} for b in bajas],
            [sum(n for g, n in b.items() if g.startswith("mant_")) for b in bajas],
        )

    produccion, tecnicos = separar(plazo.bajas_turnos(20263001))
    produccion_cov3, tecnicos_cov3 = separar(plazo.bajas_turnos(20263001, "cov3"))
    assert produccion_cov3 == produccion
    assert tecnicos_cov3 != tecnicos and max(tecnicos_cov3) <= 3
    assert plazo.bajas_turnos(20263001, "cov4_vent") == plazo.bajas_turnos(20263001, "cov4")
    _, _, _, opciones = planta.entradas(mantenimiento="cov4_vent")
    assert opciones["cobertura_mantenimiento"]["preventivo_lv_h"] == 0.0
    assert opciones["paradas_fijadas"] == ()
