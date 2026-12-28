import reparto
from simulador import planta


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


def test_trasladar_el_preventivo_conserva_las_bajas_y_no_para_maquinas():
    import validar_plazo_reparto as plazo

    assert plazo.bajas_turnos(20263001, "cov4_vent") == plazo.bajas_turnos(20263001, "cov4")
    _, _, _, opciones = planta.entradas(mantenimiento="cov4_vent")
    assert opciones["cobertura_mantenimiento"]["preventivo_lv_h"] == 0.0
    assert opciones["paradas_fijadas"] == ()
