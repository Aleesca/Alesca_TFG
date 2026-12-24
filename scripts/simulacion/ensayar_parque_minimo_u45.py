"""Ensaya U-45 con una máquina menos en cada etapa productiva.

La cota estática descarta las etapas cuyas máquinas restantes no alcanzan la
cadencia de admisión. Las demás se miden en saturación con el personal actual y
con otras formas de atenderlas. El año completo se simula en los dos casos más
ajustados del contraste de plazo y, para OP-90 con personal dedicado, en los doce.
Esa variante se somete además a un corte de suministro y al preventivo en turno.
Tarda unos 50 minutos con catorce procesos; ``--solo-robustez`` rehace solo esto último.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_parque_minimo_u45.py
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import comprobar_reposicion_u45 as reposicion
import ensayar_capacidad_reparto_u45 as ensayo
import piloto_integrado_u45 as piloto
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo
from simulacion_determinista import simulacion_determinista as det
from simulador import planta

DESTINO = "data/fabricacion/resultados/ensayo-parque-minimo-u45.json"
# También se simula la etapa que queda justo por debajo de la admisión.
MARGEN_CRIBA = 0.01
# Reparto de averías y semilla con menor margen en el contraste de plazo.
PEOR_CASO = (1.0, 20261131)
PIEZAS, VENTANA_H = 36_000, (ensayo.VENTANA_INICIO_H, 576)

OP90, OP130 = "rectificadora_cbn_OP90", "equilibradora_OP130"
ZONA_OP90, ZONA_OP130, ZONA_OP20 = (
    diseno.ZONA_POR_RECURSO[r] for r in (OP90, OP130, "torno_pistas_OP20")
)
# Dos personas solo para OP-90 y un puesto más por turno para OP-70/80.
# El par conserva el nombre de la zona para que reciba sus bajas.
OP90_DEDICADA = {
    "personal": {"CIG_OP70_80": 1},
    "zonas": dict.fromkeys(("celda_induccion_OP70", "horno_revenido_OP80"), "CIG_OP70_80"),
    "marcha_anticipada": (OP90,),
}
# Lo mismo sin ampliar la plantilla: el puesto sale de OP-20/60/110.
OP90_DEDICADA_MISMA_PLANTILLA = {
    **OP90_DEDICADA,
    "personal": {**OP90_DEDICADA["personal"], ZONA_OP20: -1},
}
# Otras formas de atender las máquinas que quedan.
ATENCION = {
    "CUL-01-BRUTO": ({"personal": {"CUL": 6}},),
    "CUL-01-A": ({"personal": {"CUL": 6}}, {"marcha_anticipada": ("centro_culata",)}),
    "CUL-01-CIERRES": (
        {"personal": {"CUL": 6}},
        {"marcha_anticipada": ("centro_culata",)},
    ),
    OP90: (
        {"personal": {ZONA_OP90: 2}},
        OP90_DEDICADA,
        OP90_DEDICADA_MISMA_PLANTILLA,
    ),
    OP130: ({"personal": {ZONA_OP130: 2}},),
}


def criba():
    """Capacidad de cada etapa productiva con su parque y con una máquina menos."""
    rutas, parque, _, _ = planta.entradas()
    leyes = piloto._politica_u45_disponibilidad(
        parque, piloto.CASOS_ALEATORIOS[1]
    ).leyes_por_recurso
    cargas = det._cargas_modelo(rutas)
    filas = {}
    for recurso, ley in leyes.items():
        disponibilidad = ley.media_ttf_s / (ley.media_ttf_s + ley.media_reparacion_s)
        por_maquina = 3600 * disponibilidad / cargas[recurso]
        n = parque[recurso]
        filas[recurso] = {
            "unidades": n,
            "capacidad_pz_h": n * por_maquina,
            "capacidad_sin_una_pz_h": (n - 1) * por_maquina,
            "se_simula": (n - 1) * por_maquina >= diseno.CADENCIA * (1 - MARGEN_CRIBA),
        }
    return filas


def _entradas(retirada, atencion):
    """Reparto, zonas y cambios del motor para una retirada y su atención."""
    personal = atencion.get("personal", {})
    dotacion = {
        g: diseno.DOTACION.get(g, 0) + personal.get(g, 0)
        for g in {**diseno.DOTACION, **personal}
    }
    cambios = {"marcha_anticipada": atencion.get("marcha_anticipada", ())}
    if retirada:
        cambios["parque_extra"] = {retirada: -1}
    return dotacion, {**diseno.ZONA_POR_RECURSO, **atencion.get("zonas", {})}, cambios


def _saturar(tarea):
    """Caudal de una semilla con llegadas por encima de la capacidad."""
    retirada, atencion, semilla = tarea
    dotacion, zonas, cambios = _entradas(retirada, atencion)
    _, familias = ensayo._correr_replica(
        ("parque", dotacion, zonas, PIEZAS, semilla, VENTANA_H),
        **cambios,
    )
    return {f: x["caudal_pz_h"] for f, x in familias.items()}


def _anual(tarea):
    retirada, atencion, caso = tarea
    dotacion, zonas, cambios = _entradas(retirada, atencion)
    clave, fila = plazo.simular(caso, dotacion, zonas, **cambios)
    campos = ("cumple", "margen_h", "deficit_liberadas", "vaciado_agosto_h")
    return {
        "retirada": retirada,
        "atencion": atencion,
        "caso": clave,
        **{k: fila[k] for k in campos},
    }


def _robustez(tarea):
    """Año con bajas, con el corte de suministro adoptado o con OP-90 parada en el preventivo."""
    tipo, retirada, atencion, (reparto, semilla) = tarea
    dotacion, zonas, cambios = _entradas(retirada, atencion)
    if tipo == "corte":
        cortes = reposicion.CORTE_PLAZO
    else:
        cortes = ()
        plan = datos.load(
            planta.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado/familias"
        )
        horas = next(f for f in plan if "OP-90" in f["familia"])["horas_lv_por_unidad_anuales"]
        cambios["paradas_h"] = {OP90: horas}
    clave, fila = reposicion.con_desabastecimiento(
        (reparto, semilla, True, cortes), dotacion, zonas, **cambios
    )
    return {
        "ensayo": tipo,
        "retirada": retirada,
        "atencion": atencion,
        "caso": clave,
        "margen_h": fila["margen_criterio_h"],
        "deficit_liberadas": fila["deficit_liberadas"],
    }


def robustez(procesos):
    combinaciones = [(r, s) for r, s, bajas, _ in plazo.tareas() if bajas]
    tareas = [
        (tipo, OP90, OP90_DEDICADA, c) for tipo in ("corte", "preventivo") for c in combinaciones
    ] + [("preventivo", None, {}, PEOR_CASO)]
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        return list(pool.map(_robustez, tareas))


def ejecutar(procesos):
    filas = criba()
    candidatas = [r for r, f in filas.items() if f["se_simula"]]
    casos = [(None, {})] + [
        (r, atencion) for r in candidatas for atencion in ({}, *ATENCION[r])
    ]
    anuales = [
        (r, atencion, (*PEOR_CASO, bajas, False))
        for r, atencion in [
            *((r, {}) for r in candidatas),
            (OP90, OP90_DEDICADA_MISMA_PLANTILLA),
        ]
        for bajas in (False, True)
    ] + [(OP90, OP90_DEDICADA, caso) for caso in plazo.tareas()]
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        anual = pool.map(_anual, anuales)
        caudales = pool.map(
            _saturar, [(*caso, s) for caso in casos for s in ensayo.SEMILLAS]
        )
        saturacion = []
        for retirada, atencion in casos:
            por_semilla = [next(caudales) for _ in ensayo.SEMILLAS]
            minimo = {f: min(x[f] for x in por_semilla) for f in det.FAMILIAS}
            saturacion.append(
                {
                    "retirada": retirada,
                    "atencion": atencion,
                    "caudal_pz_h": dict(zip(ensayo.SEMILLAS, por_semilla, strict=True)),
                    "minimo_pz_h": minimo,
                    "sostiene_admision": min(minimo.values()) >= diseno.CADENCIA,
                }
            )
        anual = list(anual)
    informe = {
        "cadencia_pz_h": diseno.CADENCIA,
        "criba": filas,
        "saturacion": saturacion,
        "anual": anual,
    }
    return informe


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--procesos", type=int, default=14)
    parser.add_argument("--solo-robustez", action="store_true")
    parser.add_argument("--destino", required=True, help="clave SQLite distinta del registro histórico")
    args = parser.parse_args()
    if args.destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite sobrescritura con cobertura continua"
        )
    informe = datos.load(args.destino) if args.solo_robustez else ejecutar(args.procesos)
    informe["robustez_op90"] = robustez(args.procesos)
    datos.save(args.destino, informe, ensure_ascii=False, indent=2)
