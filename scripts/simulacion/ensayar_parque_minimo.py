"""Ensaya la planta con una máquina menos en cada etapa productiva.

La cota estática descarta las etapas cuyas máquinas restantes no alcanzan la
cadencia de admisión. Las demás se miden en saturación con el personal actual y
con otras formas de atenderlas. El año completo se simula en los dos casos más
ajustados del contraste de plazo. Los parques que podrían adoptarse, también con varias
máquinas menos a la vez, pasan los doce, un corte de suministro y la avería larga de otra
máquina de la etapa reducida, junto a la planta completa como referencia.
``--solo-robustez`` rehace solo esto último.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_parque_minimo.py
"""

from __future__ import annotations

import argparse

import almacen_datos as datos
import comprobar_reposicion as reposicion
import corte_anual
import ensayar_capacidad_reparto as ensayo
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import paralelo
import piloto_integrado as piloto
import planificar_respuesta_averias as averias
import reparto as diseno
import validar_plazo_cobertura_continua as continua
import validar_plazo_reparto as plazo
from simulacion_determinista import simulacion_determinista as det
from simulador import planta

DESTINO = "data/fabricacion/resultados/ensayo-parque-minimo.json"
# También se simula la etapa que queda justo por debajo de la admisión.
MARGEN_CRIBA = 0.01


def caso_critico():
    """Reparto y semilla con menor margen entre los años con bajas de la planta completa."""
    casos = datos.load(continua.DESTINO, pointer="/casos")
    return min(
        ((r, s) for r, s, bajas, _ in plazo.tareas() if bajas),
        key=lambda par: casos[plazo.clave_caso(*par, True)]["margen_h"],
    )


OP90, OP130 = "rectificadora_cbn_OP90", "equilibradora_OP130"
BRUTO, CIERRES = "CUL-01-BRUTO", "CUL-01-CIERRES"
ZONA_OP90, ZONA_OP130, ZONA_OP20 = (
    diseno.ZONA_POR_RECURSO[r] for r in (OP90, OP130, "torno_pistas_OP20")
)
# Dos personas solo para OP-90 y un puesto más por turno para OP-100.
# El par conserva el nombre de la zona para que reciba sus bajas.
OP90_DEDICADA = {
    "personal": {"CIG_OP100": 1},
    "zonas": {"torno_extremos_OP100": "CIG_OP100"},
    "marcha_anticipada": (OP90,),
}
# Lo mismo sin ampliar la plantilla: el puesto sale de OP-20/60/110.
OP90_DEDICADA_MISMA_PLANTILLA = {
    **OP90_DEDICADA,
    "personal": {**OP90_DEDICADA["personal"], ZONA_OP20: -1},
}
# Otras formas de atender las máquinas que quedan.
ATENCION = {
    BRUTO: ({"personal": {"CUL": 6}},),
    "CUL-01-A": (
        {"personal": {"CUL": 6}},
        {"marcha_anticipada": tuple(planta.ESTACIONES_CUL01)},
    ),
    CIERRES: (
        {"personal": {"CUL": 6}},
        {"marcha_anticipada": tuple(planta.ESTACIONES_CUL01)},
    ),
    OP90: (
        {"personal": {ZONA_OP90: 2}},
        OP90_DEDICADA,
        OP90_DEDICADA_MISMA_PLANTILLA,
    ),
    OP130: ({"personal": {ZONA_OP130: 2}},),
}
# Máquinas retiradas y atención de cada parque que se contrasta a fondo.
PARQUES = (
    ((), {}),
    ((BRUTO,), {}),
    ((CIERRES,), {}),
    ((BRUTO, CIERRES), {}),
    ((OP90,), OP90_DEDICADA),
    ((BRUTO, CIERRES, OP90), OP90_DEDICADA),
)


def criba():
    """Capacidad de cada etapa productiva con su parque y con una máquina menos."""
    rutas, parque, _, _ = planta.entradas()
    leyes = piloto._politica_disponibilidad(parque, piloto.CASO_BASE).leyes_por_recurso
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


def _cambios(retiradas, atencion):
    """Cambios de ``planta.entradas`` al quitar una máquina de cada etapa y su atención."""
    personal = atencion.get("personal", {})
    cambios = {
        "dotacion": {
            g: diseno.DOTACION.get(g, 0) + personal.get(g, 0)
            for g in {**diseno.DOTACION, **personal}
        },
        "zonas": atencion.get("zonas"),
    }
    if retiradas:
        cambios["parque_extra"] = dict.fromkeys(retiradas, -1)
    if anticipada := atencion.get("marcha_anticipada"):
        # El operario cambia de máquina durante el ciclo automático y ya espera en ella.
        cambios["tiempos_a_pie_s"] = {
            (a, b): 0.0 if a[0] == b[0] and a[0] in anticipada else s
            for (a, b), s in planta.tiempos_a_pie_s().items()
        }
    return cambios


def _saturar(tarea):
    """Caudal de una semilla con llegadas por encima de la capacidad."""
    retiradas, atencion, semilla = tarea
    familias = ensayo.correr_replica(semilla, **_cambios(retiradas, atencion))
    return {f: x["caudal_pz_h"] for f, x in familias.items()}


def _anual(tarea):
    retiradas, atencion, caso = tarea
    try:
        clave, fila = plazo.simular(caso, **_cambios(retiradas, atencion))
    except corte_anual.ColapsoCierreAgostoError:
        return {
            "retiradas": retiradas,
            "atencion": atencion,
            "caso": str(caso),
            "cumple": False,
            "margen_h": None,
            "deficit_liberadas": None,
            "vaciado_agosto_h": None,
            "colapso_agosto": True,
        }
    campos = ("cumple", "margen_h", "deficit_liberadas", "vaciado_agosto_h")
    return {
        "retiradas": retiradas,
        "atencion": atencion,
        "caso": clave,
        **{k: fila[k] for k in campos},
    }


def _corte(tarea):
    """Año con bajas y el corte de suministro adoptado."""
    retiradas, atencion, (reparto, semilla) = tarea
    try:
        clave, fila = reposicion.con_desabastecimiento(
            (reparto, semilla, True, reposicion.CORTE_PLAZO), **_cambios(retiradas, atencion)
        )
    except corte_anual.ColapsoCierreAgostoError:
        return {
            "retiradas": retiradas,
            "atencion": atencion,
            "caso": f"{reparto}_{semilla}",
            "margen_h": None,
            "deficit_liberadas": None,
            "colapso_agosto": True,
        }
    return {
        "retiradas": retiradas,
        "atencion": atencion,
        "caso": clave,
        "margen_h": fila["margen_criterio_h"],
        "deficit_liberadas": fila["deficit_liberadas"],
    }


def _averia(tarea):
    """Año más ajustado, con bajas, y otra máquina de la etapa averiada varias horas."""
    retiradas, atencion, maquina, horas, instante, critico = tarea
    pausa = corte_anual.cierre._calendario_anual()["pausa_calendario_s"]
    inicio_s = piloto.aplicar_pausa(averias.inicio_h(maquina, instante, horas) * 3600.0, pausa)
    try:
        clave, fila = plazo.simular(
            (*critico, True, False),
            **_cambios(retiradas, atencion),
            paradas_extra=((maquina, 0, inicio_s, horas * 3600.0),),
        )
    except corte_anual.ColapsoCierreAgostoError:
        return {
            "retiradas": retiradas,
            "atencion": atencion,
            "maquina": maquina,
            "duracion_h": horas,
            "instante": instante,
            "caso": str(critico),
            "margen_h": None,
            "deficit_liberadas": None,
            "colapso_agosto": True,
        }
    return {
        "retiradas": retiradas,
        "atencion": atencion,
        "maquina": maquina,
        "duracion_h": horas,
        "instante": instante,
        "caso": clave,
        "margen_h": fila["margen_h"],
        "deficit_liberadas": fila["deficit_liberadas"],
    }


def robustez():
    """Cortes y averías largas de cada parque; la planta completa pasa las de todas las etapas."""
    cortes = [(*p, (r, s)) for p in PARQUES for r, s, bajas, _ in plazo.tareas() if bajas]
    critico = caso_critico()
    largas = [
        (retiradas, atencion, maquina, horas, instante, critico)
        for retiradas, atencion in PARQUES
        for maquina in retiradas or (BRUTO, CIERRES, OP90)
        for horas in averias.VUELTA_TORNO_H
        for instante in ("mitad", "preagosto", "cierre")
    ]
    with paralelo.abrir() as pool:
        cortes, largas = pool.map(_corte, cortes), pool.map(_averia, largas)
        return {"cortes": list(cortes), "averias": list(largas)}


def ejecutar():
    filas = criba()
    candidatas = [r for r, f in filas.items() if f["se_simula"]]
    casos = [((r,), atencion) for r in candidatas for atencion in ({}, *ATENCION[r])]
    casos += [p for p in PARQUES if p not in casos]
    critico = caso_critico()
    anuales = [(*p, caso) for p in PARQUES for caso in plazo.tareas()] + [
        (*p, (*critico, bajas, False))
        for p in [*(((r,), {}) for r in candidatas), ((OP90,), OP90_DEDICADA_MISMA_PLANTILLA)]
        if p not in PARQUES
        for bajas in (False, True)
    ]
    with paralelo.abrir() as pool:
        anual = pool.map(_anual, anuales)
        caudales = pool.map(_saturar, [(*caso, s) for caso in casos for s in corte_anual.SEMILLAS])
        saturacion = []
        for retiradas, atencion in casos:
            por_semilla = [next(caudales) for _ in corte_anual.SEMILLAS]
            minimo = {f: min(x[f] for x in por_semilla) for f in det.FAMILIAS}
            saturacion.append(
                {
                    "retiradas": retiradas,
                    "atencion": atencion,
                    "caudal_pz_h": dict(zip(corte_anual.SEMILLAS, por_semilla, strict=True)),
                    "minimo_pz_h": minimo,
                    "sostiene_admision": min(minimo.values()) >= diseno.CADENCIA,
                }
            )
        anual = list(anual)
    informe = {
        "cadencia_pz_h": diseno.CADENCIA,
        "margen_paradas_semanales_h": fiab.cota_semanal_h(),
        "criba": filas,
        "saturacion": saturacion,
        "anual": anual,
    }
    return informe


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-robustez", action="store_true")
    informe = datos.load(DESTINO) if parser.parse_args().solo_robustez else ejecutar()
    informe["robustez"] = robustez()
    datos.save(DESTINO, informe)
