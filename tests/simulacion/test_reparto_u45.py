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
    assert {r: sum(n for _, n, _, _ in filas) for r, filas in roles.items()} == reparto.PUESTOS_DIRECTOS
    assert sum(reparto.PUESTOS_DIRECTOS.values()) == 79
    rutas, _, _, opciones = ensayo.configurar_entradas(
        reparto.DOTACION, semilla=ensayo.SEMILLAS[0], relevo_lavado=reparto.RELEVO_LAVADO
    )
    assert {p.recurso for p in rutas["CIG"]} == set(reparto.ZONA_POR_RECURSO)
    assert opciones["relevo_lavado"]
    assert set(opciones["grupo_por_recurso"].values()) == set(reparto.DOTACION)


def test_un_bastidor_parcial_tambien_necesita_un_hueco_fuera_de_transferencias():
    from validar_plazo_reparto_u45 import comprobar_espacio, espacio

    capacidad = espacio()
    limite = capacidad["neto_piezas"]
    assert comprobar_espacio(limite, capacidad)["cabe_alm_ent"]
    pico = comprobar_espacio(limite + 1, capacidad)
    assert not pico["cabe_alm_ent"]
    assert pico["max_otros_bastidores"] == 1250
