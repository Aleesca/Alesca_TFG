"""Relevo escalonado, dotación sanitaria y dictamen derivado de SUP-08."""

import almacen_datos as datos
import validar_sup08 as sup08


def test_relevo_escalonado_cubre_puestos_sin_juntar_los_dos_turnos():
    relevo = sup08.simular_relevo(108, 7, 10)
    completo = sup08.simular_relevo(108, 108, 10, (0,))
    assert min(f["puesto"] for f in relevo["franjas_5_min"]) >= 108
    assert relevo["punta_simultanea"]["en_edificio"] < 216
    assert completo["punta_simultanea"]["en_edificio"] == 216
    assert not sup08.requisitos_vestuario(
        completo["punta_simultanea"]["vestuario"]
    )["cumple"]


def test_dotacion_fija_cubre_los_dos_repartos_de_diseno():
    dotacion = sup08.dotacion_fija(108)
    for reparto in dotacion["repartos"].values():
        for aparato in ("inodoros_h", "inodoros_m", "lavabos_h", "lavabos_m", "duchas_h", "duchas_m"):
            assert dotacion[aparato] >= reparto[aparato]
    assert (
        dotacion["inodoros_total"],
        dotacion["urinarios_total"],
        dotacion["lavabos_total"],
        dotacion["duchas_total"],
    ) == (10, 4, 14, 16)
    assert dotacion["superficie_aseos_requerida_m2"] == 70.8
    assert dotacion["superficie_duchas_requerida_m2"] == 72.0


def test_accesibles_siguen_al_total_de_inodoros_y_a_cada_recinto():
    dotacion = sup08.dotacion_fija(108)
    nucleo = {"id": "N", "cabinas": {"estandar": 1, "accesibles": 1}}
    oficinas = sup08.aseos_oficinas({"P2": 22, "P3": 19})
    inventario = sup08.inventario_inodoros(dotacion, [nucleo], oficinas)
    assert inventario["cumple"]
    sin_accesible = {"id": "N", "cabinas": {"estandar": 2, "accesibles": 0}}
    assert not sup08.inventario_inodoros(dotacion, [sin_accesible], oficinas)["cumple"]


def test_dictamen_sigue_a_las_rutas_y_a_la_nomina(monkeypatch):
    original = datos.load

    def con_datos(ida_s: float, ausencia: float | None = None):
        def load(ruta, *args, **kwargs):
            valor = original(ruta, *args, **kwargs)
            if kwargs.get("pointer") == "/aseos_taller":
                for r in valor["rutas"]:
                    r["despues"]["ida_s"] = ida_s
            elif ruta == sup08.COSTES_LABORAL and ausencia is not None:
                caso = valor["sensibilidades"]["3_ausencias_ampliadas_neta_7_71pct"]
                caso["parametros"]["ausencia_a"] = ausencia
            return valor

        monkeypatch.setattr(sup08.datos, "load", load)
        return sup08.calcular()

    cerca = con_datos(60.0)
    assert cerca["estado"] == "validado"
    assert cerca["incumplimientos"] == []
    assert cerca["contraste_plantilla_turno"]["adoptada_cov4_por_turno"] == 89
    taquillas = cerca["aforos_y_recintos_pb"]["taquillas"]
    assert taquillas["nomina_cov4_por_escenario"]["base_sin_ausencias"] == 291
    assert taquillas["nomina_maxima_cov4"] == 312
    lejos = con_datos(120.0, 0.4)
    assert lejos["estado"] == "con_incumplimientos"
    assert set(lejos["incumplimientos"]) == {
        "taquillas_diseno",
        "proximidad_grupos_criticos",
        "proximidad_todos_los_puestos",
    }


def test_dictamen_marca_el_redibujo_si_un_recinto_no_admite_la_plantilla_cov4(monkeypatch):
    monkeypatch.setattr(sup08, "AREA_VESTUARIOS_M2", 10.0)
    res = sup08.calcular()
    assert "cov4_vestuarios" in res["incumplimientos"]
    assert res["requiere_redibujo_sup08"]
