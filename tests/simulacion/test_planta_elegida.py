"""Todos los ensayos parten de la misma planta y cada uno solo cambia lo que declara."""

from concurrent.futures import ThreadPoolExecutor

import pytest

import cerrar_capacidad
import dimensionar_ajuste_minimo as ajuste
import ensayar_capacidad_cobertura_bajas as cobertura_bajas
import ensayar_capacidad_reparto as capacidad
import ensayar_fase2_huecos as fase2
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_parque_minimo as parque_minimo
import ensayar_personal_ciguenal as personal
import ensayar_prueba_conjunta as conjunta
import evaluar_parada_semanal as parada_semanal
import piloto_integrado as piloto
import reparto
import validar_plazo_reparto as plazo
from simulacion_estocastica.muestreo import flujos
from simulador import planta

SEMILLA = planta.SEMILLA
PARADAS = "paradas_fijadas"
PREVENTIVO_TECNICO = "cobertura_mantenimiento.preventivo_lv_h"
MECANICO = "cobertura_mantenimiento.reparto_mec"


class _Capturado(Exception):
    pass


def test_la_planta_sin_argumentos_es_la_de_reparto(monkeypatch):
    def comprobar():
        _, _, intervalo, opciones = planta.entradas()
        assert opciones["dotacion"] == reparto.DOTACION
        assert intervalo == pytest.approx(3600 / reparto.CADENCIA)
        grupos = opciones["grupo_por_recurso"]
        assert {r: grupos[r] for r in reparto.ZONA_POR_RECURSO} == reparto.ZONA_POR_RECURSO

    comprobar()
    # Se lee de ``reparto``, no de una copia.
    monkeypatch.setitem(reparto.DOTACION, "CUL", reparto.DOTACION["CUL"] - 1)
    monkeypatch.setattr(reparto, "CADENCIA", reparto.CADENCIA - 1)
    comprobar()


def _planas(entradas):
    rutas, parque, intervalo, opciones = entradas
    cobertura = opciones["cobertura_mantenimiento"] or {}
    return {
        "rutas": rutas,
        "parque": parque,
        "cadencia": intervalo,
        **{k: v for k, v in opciones.items() if k != "cobertura_mantenimiento"},
        **{f"cobertura_mantenimiento.{k}": v for k, v in cobertura.items()},
    }


def _replica_capacidad():
    capacidad._correr_replica(SEMILLA, 1800, (16, 24))


def _cierre():
    cerrar_capacidad.calcular()


ENSAYOS = {
    "capacidad": (_replica_capacidad, {"cadencia"}),
    "capacidad_con_bajas": (cobertura_bajas.main, {"cadencia", "bajas_turnos"}),
    "cierre": (_cierre, set()),
    "plazo": (lambda: plazo.simular((0.70, SEMILLA, False, False)), set()),
    "fiabilidad": (
        lambda: fiab._simular_tarea_worker(
            {"bloque": "A", "clave": "c", "reparto": 0.70, "semilla": SEMILLA}
        ),
        {"bajas_turnos"},
    ),
    # La campaña y los ensayos que usan su margen mantienen el reparto mecánico del 100 %.
    "fase2": (
        lambda: fase2.simular_caso({"ensayo": "referencia", "clave": "c", "semilla": SEMILLA}),
        {"bajas_turnos", MECANICO},
    ),
    "conjunta": (
        lambda: conjunta.simular(
            {"ensayo": "conjunta", "clave": "c", "zonas": [4, 3], "a_t": 0.98, "semilla": SEMILLA}
        ),
        {"bajas_turnos", MECANICO},
    ),
    "ajuste": (
        lambda: ajuste.simular_anual((reparto.CADENCIA, "cov4", 0.70, SEMILLA)),
        set(),
    ),
    "parque_minimo": (lambda: parque_minimo._saturar((None, {}, SEMILLA)), {"cadencia"}),
    "personal_ciguenal": (
        lambda: personal._replica(personal._caso((4, 3)), SEMILLA),
        {"cadencia"},
    ),
    "parada_semanal": (
        lambda: parada_semanal._trayectoria((0.0, 100)),
        {PARADAS, "cobertura_mantenimiento"},
    ),
    "piloto": (lambda: piloto.calcular(piezas=1800), {PARADAS, PREVENTIVO_TECNICO}),
}


@pytest.mark.parametrize("nombre", ENSAYOS)
def test_cada_ensayo_parte_de_la_planta_elegida(monkeypatch, nombre):
    ejecutar, declarados = ENSAYOS[nombre]

    def capturar(entradas, *args, **opciones):
        raise _Capturado(entradas)

    monkeypatch.setattr(piloto, "_correr", capturar)
    # Los ensayos con procesos propios deben llegar al motor sustituido.
    for modulo in (cobertura_bajas, cerrar_capacidad):
        monkeypatch.setattr(modulo, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(cobertura_bajas, "SEMILLAS", (SEMILLA,))
    with pytest.raises(_Capturado) as capturado:
        ejecutar()

    elegida = _planas(planta.entradas())
    ensayada = _planas(capturado.value.args[0])
    if "cobertura_mantenimiento" in declarados:
        declarados = declarados - {"cobertura_mantenimiento"} | {
            k for k in elegida if k.startswith("cobertura_mantenimiento.")
        }
    distintos = {k for k in elegida.keys() | ensayada.keys() if elegida.get(k) != ensayada.get(k)}
    assert distintos <= declarados | {"cobertura_mantenimiento"}
    assert declarados <= distintos


def test_una_corrida_corta_de_la_planta_elegida_la_vacia():
    entradas = planta.entradas()
    # ``_correr`` falla si quedan piezas, transportes o plazas ocupadas.
    resumen, fines, _ = piloto._correr(
        entradas, 1800, ajuste.politica_nominal(entradas[1]), next(flujos(SEMILLA, 1))
    )
    assert {f: len(t) for f, t in fines.items()} == dict.fromkeys(fines, 1800)
    assert len(resumen["paradas_fijadas_hechas"]) == len(entradas[3]["paradas_fijadas"])
    assert sum(resumen["calidad"]["retrabajos_por_puerta"].values()) > 0
