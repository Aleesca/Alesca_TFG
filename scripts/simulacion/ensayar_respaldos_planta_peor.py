"""Planta peor (``A980_ZF``) con reparaciones más cortas.

``planta_elegida`` es el caso ya guardado por la campaña de fiabilidad. Las averías llegan con la misma
frecuencia en todas las variantes, así que al acortar la reparación sube la disponibilidad.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_respaldos_planta_peor.py
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_respaldos_planta_peor.py --anos 8
"""

from __future__ import annotations

import argparse

import almacen_datos as datos
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import paralelo
import piloto_integrado as piloto
from simulador import planta

DESTINO = "data/fabricacion/resultados/respaldos-planta-peor.json"
PEOR = piloto.CASO_EXIGENTE
MTTR_H = PEOR["mttr_s"] / 3600
REFERENCIA = "planta_elegida"
# Reparación media de cada variante, en horas.
VARIANTES = {REFERENCIA: MTTR_H, "reparacion_2h": 2, "reparacion_1h": 1}


def disponibilidad(mttr_h):
    return PEOR["mttf_op_s"] / (PEOR["mttf_op_s"] + mttr_h * 3600)


def _tarea(variante, semilla):
    mttr_h = VARIANTES[variante]
    # Sin tocar la frecuencia de averías, reparar antes sube la disponibilidad.
    averias = {"disponibilidad_objetivo": disponibilidad(mttr_h), "mttr_s": mttr_h * 3600}
    return {
        "reparto": fiab.REPARTO_BASE,
        "semilla": semilla,
        "escenario": PEOR["id"],
        "averias": None if mttr_h == MTTR_H else averias,
    }


def _resumir(variante, filas):
    margenes = [f["margen_h"] for f in filas if f["margen_h"] is not None]
    return {
        "disponibilidad": disponibilidad(VARIANTES[variante]),
        "anos": len(filas),
        "cumplen_plazo": sum(f["cumple"] for f in filas),
        "cumplen_con_paradas_semanales": sum(
            f["cumple"] and f["margen_h"] >= fiab.cota_semanal_h() for f in filas
        ),
        "caben_en_alm_pt": sum(bool(f.get("cabe_alm_pt_325")) for f in filas),
        "margen_medio_h": sum(margenes) / len(margenes),
        "margen_minimo_h": min(margenes),
        "deficit_medio_pz": {
            f: sum(x["deficit_liberadas"][f] for x in filas if x["deficit_liberadas"])
            / len(margenes)
            for f in ("CUL", "TAP", "CIG")
        },
    }


CAMPOS = (
    "semilla",
    "cumple",
    "margen_h",
    "cabe_alm_pt_325",
    "deficit_liberadas",
    "espera_mantenimiento_h",
)


def _referencia(semillas):
    campana = datos.load(fiab.DESTINO, pointer="/bloque_d_caso_exigente/casos")
    filas = {f["semilla"]: f for f in campana.values()}
    if any(f["huella_planta"] != planta.huella() for f in filas.values()):
        raise SystemExit("La campaña de fiabilidad es de otra planta: repítala antes.")
    return [filas[s] for s in semillas]


def calcular(anos):
    semillas = fiab.SEMILLAS[:anos]
    por_variante = {REFERENCIA: _referencia(semillas)}
    nuevas = [v for v in VARIANTES if v != REFERENCIA]
    tareas = [(v, s) for v in nuevas for s in semillas]
    filas = paralelo.mapear(fiab.simular_ano, [_tarea(*t) for t in tareas])
    for (variante, _), fila in zip(tareas, filas, strict=True):
        por_variante.setdefault(variante, []).append(fila)
    return {
        "huella_planta": planta.huella(),
        "reparacion_media_h": VARIANTES,
        "respaldos_s_y_parte": planta.entradas()[3]["respaldos"],
        "resumen": {v: _resumir(v, f) for v, f in por_variante.items()},
        "casos": {v: [{c: f.get(c) for c in CAMPOS} for f in fs] for v, fs in por_variante.items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anos", type=int, help="solo los primeros años, sin guardar")
    args = parser.parse_args()
    registro = calcular(args.anos)
    for variante, fila in registro["resumen"].items():
        print(variante, fila)
    if args.anos is None:
        datos.save(DESTINO, registro)
