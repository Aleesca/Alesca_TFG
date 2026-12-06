"""Contraste del paquete estocástico con el motor determinista y casos pequeños."""

from pathlib import Path

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    HIPOTESIS_CV_CICLO_BAJA,
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import (
    contraste_sintetico,
    ejecutar,
    linea_vacia,
    recuperacion_sintetica,
    rutas_publicadas,
)
from simulacion_estocastica.resultados import estimar, fines_de, proporcion

PAQUETE = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "simulacion"
    / "simulacion_estocastica"
)


def _paso(recurso, proceso, piezas=1, preparacion=0.0, lote=1):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion("op", proceso, preparacion, lote, f"{recurso}:g"),),
    )


def _fines(resultado, familia="CUL"):
    fines = []
    identificador = 0
    while (familia, identificador) in resultado.intervalos:
        fines.append(resultado.intervalos[(familia, identificador)][-1][2])
        identificador += 1
    return fines


def test_variacion_nula_repite_el_determinista():
    rutas = {"CUL": (_paso("a", 5), _paso("b", 10, piezas=2))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 4, 3)]
    paradas = [det.Parada("a", 4, 6)]
    esperado = det.simular(rutas, parque, llegadas, paradas, comprobar=True)
    obtenido = ejecutar(
        rutas,
        parque,
        llegadas,
        paradas=paradas,
        semilla=7,
        replicas=2,
        comprobar=True,
    )
    assert obtenido[0].base.intervalos == esperado.intervalos
    assert obtenido[0].base.proceso_s == esperado.proceso_s
    assert obtenido[0].base.preparacion_s == esperado.preparacion_s
    assert obtenido[0].base.bloqueo_s == esperado.bloqueo_s
    assert obtenido[0].base.intervalos == obtenido[1].base.intervalos
    assert obtenido[0].fallos == 0
    assert obtenido[0].reparacion_s == 0


def test_la_misma_semilla_repite_la_variacion():
    rutas, parque, llegadas = linea_vacia()
    politica = Politica(cv_proceso=HIPOTESIS_CV_CICLO_BAJA)
    una = ejecutar(
        rutas, parque, llegadas, politica=politica, semilla=11, comprobar=True
    )
    otra = ejecutar(
        rutas, parque, llegadas, politica=politica, semilla=11, comprobar=True
    )
    assert una[0].base.intervalos == otra[0].base.intervalos
    assert una[0].base.terminadas["CUL"] == 7
    assert una[0].base.en_curso == 0


def test_buffer_cero_y_transporte_tienen_efecto_conocido():
    tabla = contraste_sintetico()
    assert tabla["base_makespan"].media == 68
    assert tabla["buffer_0"] == 25
    assert tabla["buffer_0_bloqueo"] == 5
    assert tabla["buffer_4"] == 25
    assert tabla["buffer_4_bloqueo"] == 0
    assert tabla["transporte_7s"] == 22
    assert tabla["fallo_makespan"] == 68
    assert tabla["fallo_reparacion_s"] == 10
    assert tabla["fines_fallo"] == [8, 28, 36, 44, 52, 60, 68]


def test_el_fallo_interrumpe_y_conserva_el_proceso():
    rutas = {"CUL": (_paso("m", 8),)}
    resultado = ejecutar(
        rutas,
        {"m": 1},
        [det.Llegadas("CUL", 1, 0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 3.0, 10.0),)),
        comprobar=True,
    )[0]
    assert _fines(resultado.base) == [18]
    assert resultado.base.proceso_s == {"m": 8}
    assert resultado.reparacion_s == 10
    assert resultado.espera_mantenimiento_s == 0
    tramos = resultado.base.intervalos[("CUL", 0)]
    assert tramos[0][1] == 0
    assert tramos[0][2] == 3
    assert tramos[-1][2] == 18


def test_un_mantenedor_hace_esperar_a_la_segunda_unidad():
    resultado = ejecutar(
        {"CUL": (_paso("m", 10),)},
        {"m": 2},
        [det.Llegadas("CUL", 2, 0)],
        politica=Politica(
            fallos=(
                FalloExplicito("m", 0, 0.0, 5.0),
                FalloExplicito("m", 1, 0.0, 5.0),
            ),
            mantenedores=1,
        ),
        comprobar=True,
    )[0]
    assert resultado.espera_mantenimiento_s == 5
    assert resultado.reparacion_s == 10
    assert _fines(resultado.base) == [15, 20]


def test_el_horizonte_deja_en_curso_lo_que_no_cabe():
    resultado = ejecutar(
        {"CUL": (_paso("m", 8),)},
        {"m": 1},
        [det.Llegadas("CUL", 5, 10)],
        horizonte_s=25,
        comprobar=True,
    )[0]
    assert resultado.base.terminadas["CUL"] == 2
    assert resultado.base.en_curso == 1


def test_recuperacion_separa_el_atraso_del_ritmo():
    ritmo = recuperacion_sintetica()
    assert ritmo.absorcion_s == 60
    assert ritmo.ritmo_s is None
    assert ritmo.deficit_final == 0


def test_la_estimacion_de_una_muestra_degenerada_es_puntual():
    estimacion = estimar([4.0, 4.0])
    assert estimacion.ic95_inf == estimacion.media
    assert proporcion(1, 4) == 0.25


def test_rechaza_topes_y_mezclas():
    rutas, parque, llegadas = linea_vacia()
    with pytest.raises(ValueError):
        ejecutar(rutas, parque, llegadas, replicas=0)
    with pytest.raises(ValueError):
        ejecutar(rutas, parque, llegadas, replicas=10_000)
    with pytest.raises(ValueError):
        ejecutar(
            rutas,
            parque,
            [det.Llegadas("CUL", 55_000, 10)],
        )
    with pytest.raises(ValueError):
        ejecutar(
            rutas,
            parque,
            llegadas,
            politica=Politica(ley=LeyFallo(0.0, 10.0)),
        )
    with pytest.raises(ValueError):
        ejecutar(
            rutas,
            parque,
            llegadas,
            politica=Politica(
                ley=LeyFallo(100.0, 10.0),
                fallos=(FalloExplicito("m", 0, 1.0, 1.0),),
            ),
        )


def test_las_rutas_publicadas_no_simulan_el_ano():
    caso = rutas_publicadas()
    assert caso["entradas_anuales"] > 0
    assert "CUL" in caso["rutas"]
    assert caso["parque"]


def test_el_fallo_en_el_instante_de_fin_no_toma_otra_pieza():
    resultado = ejecutar(
        {"CUL": (_paso("m", 5),)},
        {"m": 1},
        [det.Llegadas("CUL", 2, 0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),)),
        comprobar=True,
    )[0]
    assert _fines(resultado.base) == [5, 20]
    assert resultado.reparacion_s == 10


def test_el_horizonte_cuenta_el_tramo_ya_hecho():
    resultado = ejecutar(
        {"CUL": (_paso("m", 8),)},
        {"m": 1},
        [det.Llegadas("CUL", 1, 0)],
        horizonte_s=5,
        comprobar=True,
    )[0]
    assert resultado.base.terminadas["CUL"] == 0
    assert resultado.base.en_curso == 1
    assert resultado.base.proceso_s["m"] == pytest.approx(5)


def test_varias_entradas_comparten_el_tope_de_piezas():
    with pytest.raises(ValueError):
        ejecutar(
            {"CUL": (_paso("m", 1),), "TAP": (_paso("m", 1),)},
            {"m": 1},
            [det.Llegadas("CUL", 30_000, 1), det.Llegadas("TAP", 30_000, 1)],
        )


def test_fines_de_no_se_detiene_en_un_hueco():
    fines = fines_de({("CUL", 1): (("op", 0.0, 4.0, 0),)}, "CUL")
    assert fines == [4.0]


def test_el_destino_parado_en_vuelo_no_pierde_la_pieza():
    resultado = ejecutar(
        {"CUL": (_paso("a", 1), _paso("b", 10))},
        {"a": 1, "b": 1},
        [det.Llegadas("CUL", 1, 0)],
        cola_max={"b": 0},
        politica=Politica(
            transporte_s=5.0,
            medios=1,
            fallos=(FalloExplicito("b", 0, 2.0, 10.0),),
        ),
        comprobar=True,
    )[0]
    assert _fines(resultado.base) == [22]
    assert resultado.reparacion_s == 10


def test_reloj_operativo_congela_en_libre_y_separa_recursos():
    # Máquina 'a' trabaja 1 s cada 100 s (1% utilización); 'b' sin ley de fallo.
    rutas = {"CUL": (_paso("a", 1.0), _paso("b", 1.0))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 50, 100.0)]
    ley_op = LeyFallo(
        media_ttf_s=10.0, media_reparacion_s=2.0, max_fallos_por_unidad=50, reloj="operativo"
    )
    ley_pared = LeyFallo(
        media_ttf_s=10.0, media_reparacion_s=2.0, max_fallos_por_unidad=50, reloj="pared"
    )
    res_op = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(leyes_por_recurso={"a": ley_op}, mantenedores=1),
        semilla=20261116,
        replicas=1,
        comprobar=True,
    )[0]
    res_pared = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(leyes_por_recurso={"a": ley_pared}, mantenedores=1),
        semilla=20261116,
        replicas=1,
        comprobar=True,
    )[0]
    assert res_op.fallos_por_recurso["b"] == 0
    assert res_op.reparacion_por_recurso_s["b"] == 0.0
    assert sum(res_op.fallos_por_recurso.values()) == res_op.fallos
    assert sum(res_op.reparacion_por_recurso_s.values()) == pytest.approx(
        res_op.reparacion_s
    )
    assert sum(res_op.espera_mantenimiento_por_recurso_s.values()) == pytest.approx(
        res_op.espera_mantenimiento_s
    )
    # Con 50 s operativos y MTTF=10 s, el reloj operativo falla ~5 veces (<=15),
    # mientras que el reloj de pared sobre 5.000 s alcanza el tope de 50 fallos.
    assert 1 <= res_op.fallos <= 15
    assert res_pared.fallos == 50
    # El reloj operativo no debe adelantar makespan_s por eventos obsoletos futuros.
    ultimo_fin = max(
        tramo[2] for ops in res_op.base.intervalos.values() for tramo in ops
    )
    assert res_op.base.makespan_s == pytest.approx(ultimo_fin)


def test_el_paquete_no_ejecuta_ni_abre_red():
    prohibido = ("eval(", "exec(", "pickle", "subprocess", "socket", "urllib")
    for ruta in PAQUETE.glob("*.py"):
        texto = ruta.read_text(encoding="utf-8")
        for token in prohibido:
            assert token not in texto
