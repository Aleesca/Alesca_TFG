"""Cargadores por subflota y una persona fija en ``OP-90`` y en ``OP-100``, por separado y juntos.

La referencia no limita los cargadores y atiende las dos máquinas en común. El año usa las semillas
emparejadas del cribado de intralogística; ``plena_carga_cig_pz_h`` mide el caudal con la
línea saturada, sin bajas y con una en la zona más justa.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_cargadores_puestos_fijos.py
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product
from unittest.mock import patch

import almacen_datos as datos
import ensayar_capacidad_reparto as capacidad
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_intralogistica_agv_anual as agv
import ensayar_personal_ciguenal as personal
import piloto_integrado as piloto
import reparto as diseno
from simulador import planta

DESTINO = "data/fabricacion/resultados/cargadores-puestos-fijos.json"
(ZONA,) = diseno.ZONAS_PUESTO_FIJO
RECURSOS = diseno.ZONAS_CIG[ZONA][1]
SIN_LIMITE, EN_COMUN = {"cargadores_flota": {}}, {"puestos_fijos": {}}
REFERENCIA = "sin_limite_en_comun"
VARIANTES = {
    REFERENCIA: {**SIN_LIMITE, **EN_COMUN},
    **{
        f"{n}_cargadores": {"cargadores_flota": dict.fromkeys(planta.CARGADORES, n), **EN_COMUN}
        for n in (1, 2, 3)
    },
    "puestos_fijos": SIN_LIMITE,
    "planta_elegida": {},
}
BAJAS = {"sin_bajas": {}, "una_baja_OP20_60_110": {"CIG_OP20_60_110": 1}}


def _correr(tarea):
    variante, semilla = tarea
    with piloto.capturar() as captura:
        _, _, fila = agv._correr_variante((variante, semilla, {}, VARIANTES[variante]))
    fila.pop("aproximacion_vacia_od", None)
    fila.pop("duracion_s")
    res = captura.get("resultado")
    if res is not None and not fila["colapso"]:
        fila["espera_cargador_h"] = {
            g: res.manutencion["flota_desglose"][g]["espera_cargador_s"] / 3600
            for g in ("Al", "Fe")
        }
        fila["caminata_zona_h"] = res.caminata_por_grupo_s[ZONA] / 3600
        fila["espera_personal_h"] = {r: res.espera_personal_s[r] / 3600 for r in RECURSOS}
    return variante, semilla, fila


def _caudal(tarea):
    variante, baja, semilla = tarea
    dotacion = {g: n - BAJAS[baja].get(g, 0) for g, n in diseno.DOTACION.items()}
    with patch.object(planta, "entradas", partial(planta.entradas, **VARIANTES[variante])):
        _, familias = capacidad._correr_replica(
            semilla, personal.PIEZAS, personal.VENTANA_H, dotacion=dotacion
        )
    return familias["CIG"]["caudal_pz_h"]


def _resumir(filas, referencia):
    diferencias = [
        f["margen_h"] - referencia[s]["margen_h"]
        for s, f in filas.items()
        if f["margen_h"] is not None and referencia[s]["margen_h"] is not None
    ]
    return {
        **agv._resumir_lote(filas),
        "margen_menos_referencia_h": {
            "media": sum(diferencias) / len(diferencias),
            "minima": min(diferencias),
            "maxima": max(diferencias),
        }
        if diferencias
        else None,
    }


def calcular(procesos=8):
    tareas = [(v, s) for v in VARIANTES for s in agv.SEMILLAS]
    detalle = {v: {} for v in VARIANTES}
    with ProcessPoolExecutor(max_workers=procesos, initializer=fiab._init_worker) as pool:
        for variante, semilla, fila in pool.map(_correr, tareas):
            detalle[variante][str(semilla)] = fila
            print(variante, semilla, fila["margen_h"], flush=True)
        plena_carga = {v: {b: {} for b in BAJAS} for v in VARIANTES}
        casos = list(product(VARIANTES, BAJAS, capacidad.SEMILLAS))
        for (variante, baja, semilla), caudal in zip(casos, pool.map(_caudal, casos), strict=True):
            plena_carga[variante][baja][str(semilla)] = caudal
    return {
        "huella_planta": planta.huella(),
        "variantes": VARIANTES,
        "resumen": {v: _resumir(f, detalle[REFERENCIA]) for v, f in detalle.items()},
        "plena_carga_cig_pz_h": plena_carga,
        "detalle": detalle,
    }


if __name__ == "__main__":
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
