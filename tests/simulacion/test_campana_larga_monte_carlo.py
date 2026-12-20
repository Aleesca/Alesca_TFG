"""Pruebas unitarias de cortes por tiempo, ventanas y telemetría de campaña larga."""

from __future__ import annotations

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.personal_planta import FaseAtencion
from simulacion_estocastica.ventanas import (
    agregar_replicas_ventanas,
    resumir_replica_ventanas,
)


def _paso(recurso, proceso, prep=0.0):
    sub = det.Suboperacion(f"op_{recurso}", proceso, prep, 1, recurso)
    return det.Paso(recurso, 1, (sub,))


def test_precision_del_piloto_no_incorpora_las_replicas_posteriores():
    parque = dict.fromkeys(det.FAMILIAS, 1)
    resumenes = []
    for ciclo in (2, 2, 5):
        (resultado,) = ejecutar(
            {f: (_paso(f, ciclo),) for f in parque},
            parque,
            [det.Llegadas(f, 4, 10) for f in parque],
            cortes_s=[10, 20, 30, 40],
        )
        resumenes.append(
            resumir_replica_ventanas(
                resultado,
                parque,
                intervalo_s=10,
                piezas_por_familia=4,
                bloque=1,
                corte_ciclo2=2,
                calidad_eta=0.95,
            )
        )
    informe = agregar_replicas_ventanas(resumenes, piloto_n=2)
    assert informe["precision"]["piloto"]["semiamplitud_relativa_max"] == 0
    assert not informe["precision"]["final"]["precision_5pct_alcanzada"]
    segundo = informe["segundo_ciclo_9000_18000"]
    assert segundo["por_familia"]["CUL"]["estancia_cohorte_media_s"]["media"] == 3
    assert segundo["estaciones"]["CUL"]["oee_diagnostico_calidad_diseno"][
        "media"
    ] == pytest.approx(0.95)


def test_cortes_fraccionan_ciclo_reparacion_espera_bloqueo_y_personal():
    # Ciclo de 10 s con preparación de 4 s y proceso de 6 s.
    # Un corte en t=7 s debe capturar prep=4 s y proc=3 s (antes del fin en t=10).
    rutas = {"CUL": (_paso("m", 6.0, prep=4.0),)}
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
