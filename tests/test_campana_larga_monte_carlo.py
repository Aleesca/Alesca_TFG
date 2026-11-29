"""Pruebas unitarias de cortes por tiempo, ventanas y telemetría de campaña larga."""

from __future__ import annotations

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import caso_referencia, llegadas_de
from simulacion_estocastica.escenarios import (
    MAX_FALLOS_CAMPANA_LARGA,
    MAX_PIEZAS,
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import ejecutar, iterar_replicas
from simulacion_estocastica.personal_planta import FaseAtencion
from simulacion_estocastica.ventanas import (
    agregar_replicas_ventanas,
    cortes_campana,
    resumir_replica_ventanas,
)


def _paso(recurso: str, proceso: float, piezas: int = 1, prep: float = 0.0, lote: int = 1):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion(f"op_{recurso}", proceso, prep, lote, f"{recurso}:g"),),
    )


def test_tope_piezas_admite_54000():
    assert MAX_PIEZAS == 54_000
    assert MAX_FALLOS_CAMPANA_LARGA == 100
    caso = caso_referencia()
    llegadas = llegadas_de(caso, 18_000)
    assert sum(item.piezas for item in llegadas) == 54_000


def test_cortes_fraccionan_ciclo_reparacion_espera_bloqueo_y_personal():
    # Ciclo de 10 s con preparación de 4 s y proceso de 6 s.
    # Un corte en t=7 s debe capturar prep=4 s y proc=3 s (antes del fin en t=10).
    rutas = {"CUL": (_paso("m", 6.0, prep=4.0, lote=1),)}
    res = ejecutar(
        rutas,
        {"m": 1},
        [det.Llegadas("CUL", 1, 0.0)],
        cortes_s=[7.0],
        comprobar=True,
    )[0]
    snap = res.instantaneas_cortes[0]
    assert snap.instante_s == 7.0
    assert snap.preparacion_s["m"] == pytest.approx(4.0)
    assert snap.proceso_s["m"] == pytest.approx(3.0)
    assert snap.entradas_por_familia["CUL"] == 1
    assert snap.terminadas_por_familia["CUL"] == 0
    assert snap.wip_por_familia["CUL"] == 1

    # Reparación cruzando t=5 s (fallo en t=2, espera 0, reparación 6 s -> [2, 8))
    res_rep = ejecutar(
        {"CUL": (_paso("m", 10.0),)},
        {"m": 1},
        [det.Llegadas("CUL", 1, 0.0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 2.0, 6.0),), mantenedores=1),
        cortes_s=[5.0],
        comprobar=True,
    )[0]
    s_rep = res_rep.instantaneas_cortes[0]
    assert s_rep.proceso_s["m"] == pytest.approx(2.0)
    assert s_rep.reparacion_s == pytest.approx(3.0)
    assert s_rep.en_reparacion == 1
    assert s_rep.en_espera_mantenimiento == 0

    # Espera de mantenimiento cruzando t=5 s (dos unidades fallan en t=1, 1 mantenedor)
    res_esp = ejecutar(
        {"CUL": (_paso("m", 10.0),)},
        {"m": 2},
        [det.Llegadas("CUL", 2, 0.0)],
        politica=Politica(
            fallos=(
                FalloExplicito("m", 0, 1.0, 6.0),
                FalloExplicito("m", 1, 1.0, 6.0),
            ),
            mantenedores=1,
        ),
        cortes_s=[5.0],
        comprobar=True,
    )[0]
    s_esp = res_esp.instantaneas_cortes[0]
    assert s_esp.en_reparacion == 1
    assert s_esp.en_espera_mantenimiento == 1
    assert s_esp.reparacion_s == pytest.approx(4.0)
    assert s_esp.espera_mantenimiento_s == pytest.approx(4.0)

    # Bloqueo cruzando t=8 s (a=2 s, b=10 s, cola_max b=0, piezas en t=0)
    # p0 ocupa b en [2, 12); p1 termina a en [2, 4) y queda bloqueada [4, 12)
    res_bloq = ejecutar(
        {"CUL": (_paso("a", 2.0), _paso("b", 10.0))},
        {"a": 1, "b": 1},
        [det.Llegadas("CUL", 2, 0.0)],
        cola_max={"b": 0},
        cortes_s=[8.0],
        comprobar=True,
    )[0]
    s_bloq = res_bloq.instantaneas_cortes[0]
    assert s_bloq.bloqueo_s["a"] == pytest.approx(4.0)

    # Personal: espera de personal y fase manual cruzando t=5 s
    rutas_p = {"CUL": (_paso("m", 8.0),)}
    fases_p = {
        "op_m": (
            FaseAtencion(4.0, True, "carga"),
            FaseAtencion(4.0, False, "corte"),
        )
    }
    res_pers = ejecutar(
        rutas_p,
        {"m": 2},
        [det.Llegadas("CUL", 2, 0.0)],
        dotacion={"m": 1},
        fases=fases_p,
        cortes_s=[3.0, 6.0],
        comprobar=True,
    )[0]
    s3, s6 = res_pers.instantaneas_cortes
    # En t=3: unidad 0 lleva 3 s de fase manual (reserva=3), unidad 1 lleva 3 s esperando personal
    assert s3.reserva_personal_s["m"] == pytest.approx(3.0)
    assert s3.espera_personal_s["m"] == pytest.approx(3.0)
    # En t=6: unidad 0 terminó manual (4 s) y lleva 2 s automático; unidad 1 esperó 4 s y lleva 2 s manual
    assert s6.reserva_personal_s["m"] == pytest.approx(6.0)
    assert s6.espera_personal_s["m"] == pytest.approx(4.0)
    assert s6.proceso_s["m"] == pytest.approx(8.0)


def test_cortes_y_sin_intervalos_conservan_trayectoria_exacta():
    caso = caso_referencia()
    llegadas = llegadas_de(caso, 360)
    takt = caso["intervalo_s"]
    _, cortes_s = cortes_campana(360, takt, bloque=180, extra_cortes=(180, 360))
    pol = Politica(cv_proceso=0.10)

    con_traza = ejecutar(
        caso["rutas"], caso["parque"], llegadas, politica=pol, semilla=20261116, replicas=1
    )[0]
    sin_intervalos = ejecutar(
        caso["rutas"],
        caso["parque"],
        llegadas,
        politica=pol,
        semilla=20261116,
        replicas=1,
        cortes_s=cortes_s,
        conservar_intervalos=False,
    )[0]

    assert sin_intervalos.base.makespan_s == con_traza.base.makespan_s
    assert sin_intervalos.base.proceso_s == con_traza.base.proceso_s
    assert sin_intervalos.base.preparacion_s == con_traza.base.preparacion_s
    assert sin_intervalos.base.terminadas == con_traza.base.terminadas
    assert sin_intervalos.base.espera_media_s == pytest.approx(con_traza.base.espera_media_s)
    assert sin_intervalos.base.intervalos == {}
    assert len(sin_intervalos.salidas_piezas["CUL"]) == 360
    assert sin_intervalos.eventos_procesados > 0


def test_ventanas_cohorte_y_agregado_en_serie_corta():
    rutas = {
        fam: (_paso(f"m_{fam}", 8.0),) for fam in det.FAMILIAS
    }
    parque = {f"m_{fam}": 1 for fam in det.FAMILIAS}
    intervalo = 10.0
    llegadas = [det.Llegadas(fam, 360, intervalo) for fam in det.FAMILIAS]
    _, cortes_s = cortes_campana(360, intervalo, bloque=60, extra_cortes=(180, 270, 360))
    ley = LeyFallo(media_ttf_s=200.0, media_reparacion_s=5.0, max_fallos_por_unidad=50, reloj="operativo")
    pol = Politica(cv_proceso=0.05, ley=ley, mantenedores=1)

    resumenes = []
    for _idx, res in iterar_replicas(
        rutas,
        parque,
        llegadas,
        politica=pol,
        semilla=20261116,
        replicas=4,
        cortes_s=cortes_s,
        conservar_intervalos=False,
        comprobar=True,
    ):
        resumen = resumir_replica_ventanas(
            res,
            parque,
            intervalo_s=intervalo,
            piezas_por_familia=360,
            bloque=60,
            corte_ciclo2=180,
            calidad_eta=0.99,
        )
        resumenes.append(resumen)
        assert resumen["vaciado"]["en_curso_final"] == 0
        assert not resumen["telemetria"]["tope_fallos_alcanzado"]

    agg = agregar_replicas_ventanas(resumenes, piloto_n=2)
    assert agg["replicas"] == 4
    assert len(agg["ventana_completa_0_18000"]["serie_bloques_media"]) == 6
    assert "oee_diagnostico_calidad_diseno" in agg["segundo_ciclo_9000_18000"]["estaciones"]["m_CUL"]
    assert agg["precision"]["final"]["aplicable"] is True


def test_detecta_tope_fallos_por_unidad():
    res = ejecutar(
        {"CUL": (_paso("m", 5.0),)},
        {"m": 1},
        [det.Llegadas("CUL", 100, 10.0)],
        politica=Politica(
            ley=LeyFallo(
                media_ttf_s=1.0,
                media_reparacion_s=1.0,
                max_fallos_por_unidad=3,
                reloj="operativo",
            )
        ),
        semilla=20261116,
        comprobar=True,
    )[0]
    assert res.max_fallos_por_unidad_observado == 3
    assert res.tope_fallos_alcanzado is True
    assert res.unidades_en_tope_fallos_por_recurso == {"m": 1}


def test_eventos_operativos_obsoletos_con_personal_no_adelantan_makespan():
    rutas = {"CUL": (_paso("m", 5.0),)}
    parque = {"m": 1}
    llegadas = [det.Llegadas("CUL", 20, 10.0)]
    fases = {"op_m": (FaseAtencion(5.0, True, "manual"),)}
    ley = LeyFallo(
        media_ttf_s=100_000.0,
        media_reparacion_s=10.0,
        max_fallos_por_unidad=50,
        reloj="operativo",
    )
    pol = Politica(ley=ley, mantenedores=1)
    r_ilim = ejecutar(rutas, parque, llegadas, politica=pol, semilla=20261116)[0]
    r_hres = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=pol,
        dotacion={"m": 1},
        fases=fases,
        semilla=20261116,
    )[0]
    assert r_hres.base.makespan_s == pytest.approx(r_ilim.base.makespan_s)
    assert r_hres.base.makespan_s < 500.0
