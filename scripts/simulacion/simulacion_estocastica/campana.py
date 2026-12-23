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
from dataclasses import dataclass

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


@dataclass(frozen=True)
class PerfilPersonal:
    """Perfil candidato de dotación, fases y agrupación de personal."""

    nombre: str
    puestos: int | None
    dotacion: dict[str, int] | None
    fases: dict | None
    grupo_por_recurso: dict[str, str] | None = None
    regla_fases: str = ""


def llegadas_de(caso):
    """Genera las llegadas de la ventana de referencia."""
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
    """Define el fallo explícito S3 sobre la unidad 0 de ``centro_culata``."""
    return FalloExplicito(
        "centro_culata",
        0,
        residencia_serie_culata(caso),
        caso["carga_modelo_s"]["centro_culata"],
    )


def politica_de(caso, escenario: str) -> Politica:
    """Devuelve la política estocástica asociada a un identificador de escenario."""
    if escenario == "R0":
        return Politica()
    if escenario == "S1":
        return Politica(cv_proceso=HIPOTESIS_CV_CICLO_BAJA)
    if escenario == "S2":
        return Politica(cv_proceso=HIPOTESIS_CV_CICLO_ALTA)
    if escenario == "S3":
        return Politica(fallos=(fallo_centro_culata(caso),))
    raise ValueError("escenario")


def _lanzar(caso, escenario: str, **opciones):
    """Ejecuta la ventana de referencia en un escenario con la semilla de campaña."""
    return ejecutar(
        caso["rutas"],
        caso["parque"],
        llegadas_de(caso),
        politica=politica_de(caso, escenario),
        semilla=SEMILLA,
        **opciones,
    )


def tiempo_flujo_medio(fines: list[float], intervalo_s: float, piezas: int) -> float:
    """Media de estancia. No empareja cada salida con su llegada."""
    if len(fines) != piezas or piezas < 1 or intervalo_s < 0:
        raise ValueError("flujo")
    return statistics.fmean(fines) - intervalo_s * (piezas - 1) / 2


def flujos_por_familia(resultado, intervalo_s: float) -> dict[str, float]:
    """Calcula la estancia media por familia en la ventana de referencia."""
    return {
        familia: tiempo_flujo_medio(
            fines_de(resultado.base.intervalos, familia), intervalo_s, PIEZAS_POR_FAMILIA
        )
        for familia in determinista.FAMILIAS
    }


def wip_por_familia(resultado, intervalo_s: float) -> dict[str, float]:
    """Calcula el WIP medio por familia con la ley de Little sobre la ventana."""
    makespan_s = resultado.base.makespan_s
    if not makespan_s > 0:
        raise ValueError("wip")
    return {
        familia: PIEZAS_POR_FAMILIA * flujo / makespan_s
        for familia, flujo in flujos_por_familia(resultado, intervalo_s).items()
    }


def utilizacion(resultado, parque) -> dict[str, float]:
    """Calcula la utilización de reloj (proceso + preparación) por recurso."""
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


def _estimar_flujos(replicas, intervalo_s: float) -> dict:
    """Estima la estancia media por familia entre réplicas de la ventana."""
    flujos = [flujos_por_familia(replica, intervalo_s) for replica in replicas]
    return {
        familia: estimar([flujo[familia] for flujo in flujos])
        for familia in determinista.FAMILIAS
    }


def _proporcion_no_mayor(replicas, intervalo_s: float, referencia: dict) -> dict:
    """Calcula la proporción de réplicas cuya estancia no supera ``referencia``."""
    flujos = [flujos_por_familia(replica, intervalo_s) for replica in replicas]
    return {
        familia: proporcion(
            sum(flujo[familia] <= referencia[familia] for flujo in flujos), len(flujos)
        )
        for familia in determinista.FAMILIAS
    }


def correr_perfiles(caso, perfiles: tuple[PerfilPersonal, ...]) -> dict:
    """Evalúa perfiles de personal en R0, S1, S2 y S3 con cierre secuencial en S2."""

    def lanzar(perfil, escenario, desde, hasta):
        """Solo el tramo que empieza en la réplica 0 comprueba el balance y guarda la traza."""
        return _lanzar(
            caso,
            escenario,
            desde=desde,
            replicas=hasta,
            comprobar=desde == 0,
            registrar_traza=desde == 0,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
        )

    n = PILOTO
    s2 = {p.nombre: lanzar(p, "S2", 0, 1) + lanzar(p, "S2", 1, n) for p in perfiles}
    while True:
        evaluaciones = []
        for nombre, replicas in s2.items():
            for familia, est in _estimar_flujos(replicas, caso["intervalo_s"]).items():
                semiamplitud = (est.ic95_sup - est.ic95_inf) / 2
                relativa = semiamplitud / est.media if est.media > 0 else 0.0
                evaluaciones.append((relativa, semiamplitud, est, nombre, familia))
        precision = all(
            semiamplitud <= FRACCION_PRECISION * est.media
            for _, semiamplitud, est, _, _ in evaluaciones
        )
        if precision or n >= MAX_REPLICAS:
            break
        necesarias = max(
            replicas_necesarias(est.desviacion, est.media)
            for _, _, est, _, _ in evaluaciones
        )
        ampliada = min(MAX_REPLICAS, max(n + 1, necesarias))
        for perfil in perfiles:
            s2[perfil.nombre] += lanzar(perfil, "S2", n, ampliada)
        n = ampliada

    relativa, semiamplitud, _, perfil_cuello, familia_cuello = max(
        evaluaciones, key=lambda evaluacion: evaluacion[0]
    )
    return {
        "perfiles": perfiles,
        "fallo_s3": fallo_centro_culata(caso),
        "replicas_comunes": n,
        "precision_alcanzada_global": precision,
        "perfil_cuello_precision": perfil_cuello,
        "familia_cuello_precision": familia_cuello,
        "semiamplitud_relativa_max_s2": relativa,
        "semiamplitud_s_cuello_s2": semiamplitud,
        "resultados": {
            perfil.nombre: {
                "R0": lanzar(perfil, "R0", 0, 1)[0],
                "S1": lanzar(perfil, "S1", 0, 1) + lanzar(perfil, "S1", 1, n),
                "S2": s2[perfil.nombre],
                "S3": lanzar(perfil, "S3", 0, 1)[0],
            }
            for perfil in perfiles
        },
    }


def correr():
    """Ejecuta R0, el piloto de S2, S1, S2 y el fallo S3."""
    caso = determinista.construir_referencia()
    intervalo = caso["intervalo_s"]
    r0 = _lanzar(caso, "R0", comprobar=True)[0]
    s2 = _lanzar(caso, "S2", replicas=PILOTO)
    piloto = _estimar_flujos(s2, intervalo)
    # La estancia que más varía entre las réplicas del piloto fija el tamaño de muestra.
    familia = max(piloto, key=lambda f: piloto[f].desviacion)
    media = piloto[familia].media
    copias = replicas_necesarias(piloto[familia].desviacion, media)
    if copias > PILOTO:
        s2 = _lanzar(caso, "S2", replicas=copias)
    s1 = _lanzar(caso, "S1", replicas=copias)
    s3 = _lanzar(caso, "S3", comprobar=True)[0]
    fallo = fallo_centro_culata(caso)
    referencia = flujos_por_familia(r0, intervalo)
    estimacion_s2 = _estimar_flujos(s2, intervalo)
    objetivo = estimacion_s2[familia]
    semiamplitud = (objetivo.ic95_sup - objetivo.ic95_inf) / 2
    return {
        "r0": r0,
        "s3": s3,
        "replicas": copias,
        "familia_diseno": familia,
        "flujo_r0": referencia,
        "wip_r0": wip_por_familia(r0, intervalo),
        "utilizacion_r0": utilizacion(r0, caso["parque"]),
        "estimacion_s1": _estimar_flujos(s1, intervalo),
        "estimacion_s2": estimacion_s2,
        "proporcion_s1": _proporcion_no_mayor(s1, intervalo, referencia),
        "proporcion_s2": _proporcion_no_mayor(s2, intervalo, referencia),
        "semiamplitud_s2": semiamplitud,
        "precision_alcanzada": semiamplitud <= FRACCION_PRECISION * media,
        "recuperacion": {
            nombre: recuperacion(
                fines_de(r0.base.intervalos, nombre),
                fines_de(s3.base.intervalos, nombre),
                t_reparacion=fallo.inicio_s + fallo.reparacion_s,
                intervalo_s=intervalo,
            )
            for nombre in determinista.FAMILIAS
        },
        "fallo": fallo,
    }


def informar() -> None:
    """Imprime por pantalla un resumen de la ventana de referencia."""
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


if __name__ == "__main__":
    informar()
