"""Ventana Montecarlo del caso de referencia.

540 entradas por familia, planta vacía y vaciado completo, con las rutas y
el parque de ``construir_referencia``. Cierra los lotes de 20, 4 y 36. La
campaña de tapa de 1000 y los lotes de cigüeñal de 200 y 1000 quedan
abiertos: el tope de esta capa es 2000 piezas en total, y 9000 por familia
no cabe. El año de 303461 entradas tampoco cabe. La demanda de referencia
sigue siendo 300000 piezas buenas; esta ventana no la estima.

El caso R0 repite el determinista. S1 y S2 aplican los coeficientes de
ciclo ya definidos como hipótesis. S3 para una unidad del centro de culata
durante la carga de modelo de ese puesto, al cumplirse la residencia en
serie de la culata. No son mediciones, ni la disponibilidad 0,85, ni la
calidad ya contenidas en el parque y en el intervalo.
"""

from __future__ import annotations

import math
import statistics
from itertools import pairwise

from simulacion_determinista import simulacion_determinista as determinista

from .escenarios import (
    HIPOTESIS_CV_CICLO_ALTA,
    HIPOTESIS_CV_CICLO_BAJA,
    MAX_REPLICAS,
    FalloExplicito,
    Politica,
)
from .experimentos import ejecutar
from .resultados import critico_ic95, estimar, fines_de, proporcion, recuperacion

PIEZAS_POR_FAMILIA = 540
SEMILLA = 20261116
PILOTO = 8
FRACCION_PRECISION = 0.05
LOTE_CERRADO = 180
RECURSOS_CULATA_CERRADOS = (
    "centro_culata",
    "banco_culata",
    "lavadora_culata",
    "metrologia_culata",
)


def caso_referencia():
    return determinista.construir_referencia()


def llegadas_de(caso):
    if PIEZAS_POR_FAMILIA % LOTE_CERRADO:
        raise ValueError("la ventana no cierra los lotes de 20, 4 y 36")
    if PIEZAS_POR_FAMILIA * len(determinista.FAMILIAS) > 2000:
        raise ValueError("ventana")
    return [
        determinista.Llegadas(familia, PIEZAS_POR_FAMILIA, caso["intervalo_s"])
        for familia in determinista.FAMILIAS
    ]


def residencia_serie_culata(caso) -> float:
    """Suma de los procesos de culata, sin colas y sin la preparación."""
    return sum(
        sub.proceso_s for paso in caso["rutas"]["CUL"] for sub in paso.suboperaciones
    )


def fallo_centro_culata(caso) -> FalloExplicito:
    return FalloExplicito(
        "centro_culata",
        0,
        residencia_serie_culata(caso),
        caso["carga_modelo_s"]["centro_culata"],
    )


def politica_de(caso, escenario: str) -> Politica:
    if escenario == "R0":
        return Politica()
    if escenario == "S1":
        return Politica(cv_proceso=HIPOTESIS_CV_CICLO_BAJA)
    if escenario == "S2":
        return Politica(cv_proceso=HIPOTESIS_CV_CICLO_ALTA)
    if escenario == "S3":
        return Politica(fallos=(fallo_centro_culata(caso),))
    raise ValueError("escenario")


def lanzar(caso, politica: Politica, replicas: int, *, comprobar: bool = False):
    return ejecutar(
        caso["rutas"],
        caso["parque"],
        llegadas_de(caso),
        politica=politica,
        semilla=SEMILLA,
        replicas=replicas,
        comprobar=comprobar,
    )


def tiempo_flujo_medio(fines: list[float], intervalo_s: float, piezas: int) -> float:
    """Media de estancia. No empareja cada salida con su llegada."""
    if len(fines) != piezas or piezas < 1 or intervalo_s < 0:
        raise ValueError("flujo")
    return statistics.fmean(fines) - intervalo_s * (piezas - 1) / 2


def wip_medio(
    fines: list[float], intervalo_s: float, piezas: int, makespan_s: float
) -> float:
    if not makespan_s > 0:
        raise ValueError("wip")
    return piezas * tiempo_flujo_medio(fines, intervalo_s, piezas) / makespan_s


def flujos_por_familia(resultado, intervalo_s: float) -> dict[str, float]:
    return {
        familia: tiempo_flujo_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            PIEZAS_POR_FAMILIA,
        )
        for familia in determinista.FAMILIAS
    }


def wip_por_familia(resultado, intervalo_s: float) -> dict[str, float]:
    return {
        familia: wip_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            PIEZAS_POR_FAMILIA,
            resultado.base.makespan_s,
        )
        for familia in determinista.FAMILIAS
    }


def utilizacion(resultado, parque) -> dict[str, float]:
    reloj = resultado.base.makespan_s
    if not reloj > 0:
        raise ValueError("utilizacion")
    return {
        recurso: (
            resultado.base.proceso_s[recurso] + resultado.base.preparacion_s[recurso]
        )
        / (unidades * reloj)
        for recurso, unidades in parque.items()
    }


def replicas_necesarias(desviacion: float, media: float) -> int:
    """Menor tamaño, entre 8 y 128, cuya t publicada cabe en el 5 % de ``media``.

    Usa el mismo crítico que ``estimar``. Si ni 128 cabe, devuelve 128.
    """
    if desviacion < 0 or not media > 0:
        raise ValueError("precision")
    if desviacion == 0:
        return PILOTO
    anchura = FRACCION_PRECISION * media
    for candidata in range(PILOTO, MAX_REPLICAS + 1):
        mitad = critico_ic95(candidata) * desviacion / math.sqrt(candidata)
        if mitad <= anchura:
            return candidata
    return MAX_REPLICAS


def familia_de_diseno(replicas, intervalo_s: float):
    """Familia cuya estancia varía más entre las réplicas del piloto."""
    elegida = None
    for familia in determinista.FAMILIAS:
        valores = [
            tiempo_flujo_medio(
                fines_de(item.base.intervalos, familia),
                intervalo_s,
                PIEZAS_POR_FAMILIA,
            )
            for item in replicas
        ]
        dispersion = statistics.stdev(valores) if len(valores) > 1 else 0.0
        media = statistics.fmean(valores)
        if elegida is None or dispersion > elegida[1]:
            elegida = (familia, dispersion, media)
    return elegida


def ids_de(ruta) -> list[str]:
    return [sub.id for paso in ruta for sub in paso.suboperaciones]


def precedencias_cumplidas(resultado, rutas) -> bool:
    for (familia, _identificador), tramos in resultado.base.intervalos.items():
        if [op for op, *_resto in tramos] != ids_de(rutas[familia]):
            return False
        if any(anterior[2] > actual[1] for anterior, actual in pairwise(tramos)):
            return False
    return True


def amarre_turnmill_continuo(resultado) -> bool:
    for (familia, _identificador), tramos in resultado.base.intervalos.items():
        if familia != "CIG":
            continue
        por_id = {op: (inicio, fin, unidad) for op, inicio, fin, unidad in tramos}
        primera, segunda, tercera = por_id["OP-30"], por_id["OP-40"], por_id["OP-50"]
        if primera[2] != segunda[2] or segunda[2] != tercera[2]:
            return False
        if primera[1] != segunda[0] or segunda[1] != tercera[0]:
            return False
    return True


def grupos_de(resultado, familia: str, operacion: str) -> dict:
    grupos: dict[tuple, list] = {}
    for (clave, identificador), tramos in resultado.base.intervalos.items():
        if clave != familia:
            continue
        for op, inicio, fin, unidad in tramos:
            if op == operacion:
                grupos.setdefault((inicio, fin, unidad), []).append(identificador)
    return grupos


def _estimar_familia(replicas, intervalo_s: float) -> dict:
    return {
        familia: estimar(
            [
                tiempo_flujo_medio(
                    fines_de(item.base.intervalos, familia),
                    intervalo_s,
                    PIEZAS_POR_FAMILIA,
                )
                for item in replicas
            ]
        )
        for familia in determinista.FAMILIAS
    }


def _proporcion_no_mayor(replicas, intervalo_s: float, referencia: dict) -> dict:
    return {
        familia: proporcion(
            sum(
                tiempo_flujo_medio(
                    fines_de(item.base.intervalos, familia),
                    intervalo_s,
                    PIEZAS_POR_FAMILIA,
                )
                <= referencia[familia]
                for item in replicas
            ),
            len(replicas),
        )
        for familia in determinista.FAMILIAS
    }


def correr():
    """Ejecuta R0, el piloto de S2, S1, S2 y el fallo S3."""
    caso = caso_referencia()
    intervalo = caso["intervalo_s"]
    r0 = lanzar(caso, politica_de(caso, "R0"), 1, comprobar=True)[0]
    piloto = lanzar(caso, politica_de(caso, "S2"), PILOTO)
    familia, desviacion, media = familia_de_diseno(piloto, intervalo)
    copias = replicas_necesarias(desviacion, media)
    s2 = piloto if copias == PILOTO else lanzar(caso, politica_de(caso, "S2"), copias)
    s1 = lanzar(caso, politica_de(caso, "S1"), copias)
    s3 = lanzar(caso, politica_de(caso, "S3"), 1, comprobar=True)[0]
    fallo = fallo_centro_culata(caso)
    referencia = flujos_por_familia(r0, intervalo)
    estimacion_s2 = _estimar_familia(s2, intervalo)
    objetivo = estimacion_s2[familia]
    semiamplitud = None
    if objetivo.ic95_inf is not None:
        semiamplitud = (objetivo.ic95_sup - objetivo.ic95_inf) / 2
    ritmo = {
        nombre: recuperacion(
            fines_de(r0.base.intervalos, nombre),
            fines_de(s3.base.intervalos, nombre),
            t_reparacion=fallo.inicio_s + fallo.reparacion_s,
            intervalo_s=intervalo,
        )
        for nombre in determinista.FAMILIAS
    }
    return {
        "caso": caso,
        "r0": r0,
        "s3": s3,
        "replicas": copias,
        "familia_diseno": familia,
        "desviacion_piloto": desviacion,
        "media_piloto": media,
        "flujo_r0": referencia,
        "wip_r0": wip_por_familia(r0, intervalo),
        "utilizacion_r0": utilizacion(r0, caso["parque"]),
        "espera_r0": r0.base.espera_media_s,
        "formacion_r0": r0.base.formacion_media_s,
        "estimacion_s1": _estimar_familia(s1, intervalo),
        "estimacion_s2": estimacion_s2,
        "proporcion_s1": _proporcion_no_mayor(s1, intervalo, referencia),
        "proporcion_s2": _proporcion_no_mayor(s2, intervalo, referencia),
        "semiamplitud_s2": semiamplitud,
        "precision_alcanzada": semiamplitud is not None
        and semiamplitud <= FRACCION_PRECISION * media,
        "recuperacion": ritmo,
        "fallo": fallo,
    }


def informar() -> None:
    tabla = correr()
    r0 = tabla["r0"]
    print(
        "Ventana de referencia. No es el año ni el contraste de 9000. "
        f"{PIEZAS_POR_FAMILIA} entradas por familia, semilla {SEMILLA}."
    )
    print(
        f"R0 makespan {r0.base.makespan_s:.3f} s. "
        f"Terminadas {r0.base.terminadas}. En curso {r0.base.en_curso}."
    )
    print(f"Flujo medio R0, s: {tabla['flujo_r0']}")
    print(f"WIP medio R0: {tabla['wip_r0']}")
    print("Utilización de reloj R0, con llenado y vaciado:")
    for recurso, valor in tabla["utilizacion_r0"].items():
        print(f"  {recurso} {valor:.6f}")
    print(
        "Réplicas S1 y S2: "
        f"{tabla['replicas']}, por la estancia de {tabla['familia_diseno']}."
    )
    if tabla["precision_alcanzada"]:
        print("La semiamplitud de diseño de S2 cabe en el 5 % de la media del piloto.")
    else:
        print(
            "Precisión no alcanzada con "
            f"{tabla['replicas']} réplicas. Semiamplitud de S2: "
            f"{tabla['semiamplitud_s2']}."
        )
    print(f"Estancia S1: {tabla['estimacion_s1']}")
    print(f"Estancia S2: {tabla['estimacion_s2']}")
    print(
        "Proporción de réplicas cuya estancia media no supera R0. "
        f"S1 {tabla['proporcion_s1']}. S2 {tabla['proporcion_s2']}."
    )
    fallo = tabla["fallo"]
    print(
        f"S3 para centro_culata unidad 0 en [{fallo.inicio_s:.3f}, "
        f"{fallo.inicio_s + fallo.reparacion_s:.3f}) s. "
        f"Reparación acumulada {tabla['s3'].reparacion_s:.3f} s. "
        f"Fallos {tabla['s3'].fallos}."
    )
    for familia, ritmo in tabla["recuperacion"].items():
        print(
            f"Recuperación {familia}: absorción {ritmo.absorcion_s}, "
            f"ritmo {ritmo.ritmo_s}, déficit {ritmo.deficit_final}. "
            "Un ritmo nulo no afirma que la planta no recupere el ritmo."
        )
    print(
        "Los coeficientes 0,10 y 0,30 y este fallo son hipótesis. "
        "No miden la planta ni repiten la disponibilidad 0,85."
    )


def main():
    informar()


if __name__ == "__main__":
    main()
