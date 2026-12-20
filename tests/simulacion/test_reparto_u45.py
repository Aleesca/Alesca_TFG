import ensayar_capacidad_reparto_u45 as ensayo
import reparto_u45 as reparto


def test_la_reserva_no_decide_si_se_sostiene_la_admision():
    resumen = {"CUL": {"media_semillas_pz_h": 54.52, "minimo_semilla_pz_h": 54.46}}
    caso = ensayo.diagnostico(resumen, 54.1)
    assert caso["sostiene_admision"] and not caso["alcanza_reserva"]
    assert ensayo.diagnostico(resumen, 54.1, reserva=0)["alcanza_reserva"]
    assert not ensayo.diagnostico(resumen, 54.5)["sostiene_admision"]


def test_cuadrante_y_motor_comparten_los_puestos_y_las_zonas():
    roles = reparto.subpuestos_directos()
    assert {
        r: sum(n for _, n, _, _ in filas) for r, filas in roles.items()
    } == reparto.PUESTOS_DIRECTOS
    rutas, _, _, opciones = ensayo.configurar_entradas(
        reparto.DOTACION,
        semilla=ensayo.SEMILLAS[0],
        relevo_lavado=reparto.RELEVO_LAVADO,
    )
    assert {p.recurso for p in rutas["CIG"]} == set(reparto.ZONA_POR_RECURSO)
    assert opciones["relevo_lavado"]
    assert set(opciones["grupo_por_recurso"].values()) == set(reparto.DOTACION)


def test_retirar_una_maquina_retira_sus_soportes():
    def entradas(parque_extra=None):
        _, parque, _, opciones = ensayo.configurar_entradas(
            reparto.DOTACION,
            semilla=ensayo.SEMILLAS[0],
            relevo_lavado=reparto.RELEVO_LAVADO,
            parque_extra=parque_extra,
        )
        return parque, opciones["plazas"]

    parque, plazas = entradas()
    for etapa in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"):
        menos, plazas_menos = entradas({etapa: -1})
        assert menos == {**parque, etapa: parque[etapa] - 1}
        assert plazas_menos == {
            lugar: n - 2 if lugar.startswith(f"{etapa}:") else n
            for lugar, n in plazas.items()
        }


def test_un_bastidor_parcial_tambien_necesita_un_hueco_fuera_de_transferencias():
    from validar_plazo_reparto_u45 import comprobar_espacio, espacio

    capacidad = espacio()
    limite = capacidad["neto_piezas"]
    assert comprobar_espacio(limite, capacidad)["cabe_alm_ent"]
    pico = comprobar_espacio(limite + 1, capacidad)
    assert not pico["cabe_alm_ent"]
    assert pico["max_otros_bastidores"] == 1250


def test_el_pico_de_espera_no_consume_la_proteccion_de_un_dia():
    import validar_plazo_reparto_u45 as plazo

    anual = plazo.datos.load(
        "data/fabricacion/resultados/plazo-cobertura-continua-u45.json"
    )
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


def test_comparativa_reparto_continua_no_pisa_registro_de_oleadas():
    import pytest

    assert ensayo.DESTINO_REPARTO_CONTINUA != ensayo.DESTINO
    with pytest.raises(ValueError, match="oleadas"):
        ensayo.ejecutar(
            piezas=1800,
            semillas=(ensayo.SEMILLAS[0],),
            casos=("propuesto",),
            destino=ensayo.DESTINO,
            cobertura_continua=True,
        )


def test_un_ensayo_parcial_de_la_comparativa_continua_no_pisa_su_registro_canonico(monkeypatch):
    guardados = []
    monkeypatch.setattr(ensayo, "correr_caso", lambda *a, **k: {"regimen_pausas": "cobertura_continua"})
    monkeypatch.setattr(ensayo.datos, "save", lambda destino, *a, **k: guardados.append(destino))
    parcial = dict(piezas=1800, semillas=(ensayo.SEMILLAS[0],), casos=("propuesto",))
    ensayo.ejecutar(**parcial, destino=ensayo.DESTINO_REPARTO_CONTINUA, cobertura_continua=True)
    ensayo.ejecutar(
        piezas=36000, semillas=ensayo.SEMILLAS, casos=tuple(ensayo.REPARTOS),
        destino=ensayo.DESTINO_REPARTO_CONTINUA, cobertura_continua=True,
    )
    assert guardados == [ensayo.DESTINO_PERSONALIZADO, ensayo.DESTINO_REPARTO_CONTINUA]
