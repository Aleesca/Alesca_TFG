"""Cargadores por subflota y una persona fija en ``OP-90`` y en ``OP-100``, frente a la planta base.

Usa las semillas emparejadas del cribado de intralogística.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_cargadores_puestos_fijos.py
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_intralogistica_agv_anual as agv
import piloto_integrado as piloto
import reparto as diseno
from simulador import planta

DESTINO = "data/fabricacion/resultados/cargadores-puestos-fijos.json"
ZONA = "CIG_OP90_100"
PUESTOS = {ZONA: diseno.ZONAS_CIG[ZONA][1]}


def _cargadores(n):
    return {"cargadores_flota": {"Al": n, "Fe": n}}


VARIANTES = {
    "base": {},
    **{f"{n}_cargadores": _cargadores(n) for n in (1, 2, 3)},
    "puestos_fijos": {"puestos_fijos": PUESTOS},
    "2_cargadores_y_puestos_fijos": {**_cargadores(2), "puestos_fijos": PUESTOS},
}


def _correr(tarea):
    variante, semilla = tarea
    with piloto.capturar() as captura:
        _, _, fila = agv._correr_variante((variante, semilla, {}, VARIANTES[variante]))
    fila.pop("aproximacion_vacia_od", None)
    fila.pop("duracion_s")
    res = captura.get("resultado")
    if res is not None and not fila["colapso"]:
        fila["espera_cargador_h"] = {
            g: res.manutencion["flota_desglose"][g]["espera_cargador_s"] / 3600 for g in ("Al", "Fe")
        }
        fila["caminata_zona_h"] = res.caminata_por_grupo_s[ZONA] / 3600
        fila["espera_personal_h"] = {r: res.espera_personal_s[r] / 3600 for r in PUESTOS[ZONA]}
    return variante, semilla, fila


def _resumir(filas, base):
    diferencias = [
        f["margen_h"] - base[s]["margen_h"]
        for s, f in filas.items()
        if f["margen_h"] is not None and base[s]["margen_h"] is not None
    ]
    return {
        **agv._resumir_lote(filas),
        "margen_menos_base_h": {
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
    return {
        "huella_planta": planta.huella(),
        "variantes": VARIANTES,
        "resumen": {v: _resumir(f, detalle["base"]) for v, f in detalle.items()},
        "detalle": detalle,
    }


if __name__ == "__main__":
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
