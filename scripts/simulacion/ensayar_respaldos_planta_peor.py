"""Planta peor (``A980_ZF``) con los respaldos de ``OP-20`` y ``TAP-03`` y con reparaciones más cortas.

``sin_respaldos`` es el caso ya guardado por la campaña de fiabilidad. Las averías llegan con la misma
frecuencia en todas las variantes, así que al acortar la reparación sube la disponibilidad. ``OP-20-RES``
releva a ``OP-20`` entero y ``CUL-03`` lava una parte de la tapa. No se cuentan la ``OP-100`` ni el lavado
externo.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_respaldos_planta_peor.py
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_respaldos_planta_peor.py --anos 8
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import comprobar_reposicion as reposicion
import ensayar_fase2_huecos as fase2
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_prueba_conjunta as conjunta
import piloto_integrado as piloto
from simulador import planta

DESTINO = "data/fabricacion/resultados/respaldos-planta-peor.json"
PEOR = piloto.CASO_EXIGENTE
MTTR_H = PEOR["mttr_s"] / 3600
REFERENCIA = "sin_respaldos"
# Nombre: horas hasta que entra el respaldo (sin él si es ``None``) y reparación media en horas.
VARIANTES = {
    REFERENCIA: (None, MTTR_H),
    "respaldos_8h": (reposicion.CAMBIO_RESPALDO_H, MTTR_H),
    "respaldos_1h": (1, MTTR_H),
    "respaldos_1h_reparacion_3h": (1, 3),
    "reparacion_2h": (None, 2),
    "respaldos_1h_reparacion_2h": (1, 2),
    "respaldos_1h_reparacion_1h": (1, 1),
}


def respaldos(cambio_h):
    if cambio_h is None:
        return {}
    parte = reposicion.lavado_tapa_en_cul03(PEOR["disponibilidad_objetivo"])
    return {fase2.OP20: (cambio_h * 3600.0, 1.0), fase2.MAQUINAS_AVERIA["TAP03"]: (cambio_h * 3600.0, parte)}


def disponibilidad(mttr_h):
    return PEOR["mttf_op_s"] / (PEOR["mttf_op_s"] + mttr_h * 3600)


def _tarea(variante, semilla):
    cambio_h, mttr_h = VARIANTES[variante]
    ley = (
        {"escenario": PEOR["id"]}
        if mttr_h == MTTR_H
        else {
            "a_t": disponibilidad(mttr_h),
            "mttr_s": mttr_h * 3600,
            "sigma_reparacion": PEOR["sigma_reparacion"],
        }
    )
    return {
        "bloque": "D",
        "clave": f"{variante}_s{semilla}",
        "reparto": fiab.REPARTO_BASE,
        "semilla": semilla,
        "opciones": {"respaldos": respaldos(cambio_h)},
        **ley,
    }


def _resumir(variante, filas):
    margenes = [f["margen_h"] for f in filas if f["margen_h"] is not None]
    return {
        "disponibilidad": disponibilidad(VARIANTES[variante][1]),
        "anos": len(filas),
        "cumplen_plazo": sum(f["cumple"] for f in filas),
        "cumplen_con_paradas_semanales": sum(
            f["cumple"] and f["margen_h"] >= conjunta.COTA_SEMANAL_H for f in filas
        ),
        "caben_en_alm_pt": sum(bool(f.get("cabe_alm_pt_325")) for f in filas),
        "margen_medio_h": sum(margenes) / len(margenes),
        "margen_minimo_h": min(margenes),
        "deficit_medio_pz": {
            f: sum(x["deficit_liberadas"][f] for x in filas if "deficit_liberadas" in x) / len(margenes)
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


def calcular(anos, procesos=8):
    semillas = fiab.SEMILLAS_BLOQUE_A[:anos]
    por_variante = {REFERENCIA: _referencia(semillas)}
    nuevas = [v for v in VARIANTES if v != REFERENCIA]
    with ProcessPoolExecutor(max_workers=procesos, initializer=fiab._init_worker) as pool:
        for i, r in enumerate(
            pool.map(fiab._simular_tarea_worker, [_tarea(v, s) for v in nuevas for s in semillas])
        ):
            por_variante.setdefault(nuevas[i // len(semillas)], []).append(r["fila"])
            print(r["clave"], r["fila"]["margen_h"], flush=True)
    return {
        "huella_planta": planta.huella(),
        "variantes": {
            v: {"cambio_respaldo_h": cambio, "reparacion_media_h": mttr}
            for v, (cambio, mttr) in VARIANTES.items()
        },
        "respaldos_s_y_parte": respaldos(1),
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
        datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
