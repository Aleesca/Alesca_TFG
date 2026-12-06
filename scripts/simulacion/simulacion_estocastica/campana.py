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
from itertools import pairwise

from simulacion_determinista import simulacion_determinista as determinista

from .escenarios import (
    HIPOTESIS_CV_CICLO_ALTA,
    HIPOTESIS_CV_CICLO_BAJA,
    LIMITE_EVENTOS_DEFECTO,
    MAX_PIEZAS,
    MAX_REPLICAS,
    FalloExplicito,
    Politica,
    validate_run_limits,
)
from .experimentos import ejecutar
from .motor import MotorEstocastico, ResultadoEstocastico
from .muestreo import flujos_rango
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


@dataclass(frozen=True)
class PerfilPersonal:
    """Perfil candidato de dotación, fases y agrupación de personal."""

    nombre: str
    puestos: int | None
    dotacion: dict[str, int] | None
    fases: dict | None
    grupo_por_recurso: dict[str, str] | None = None
    regla_fases: str = ""


def caso_referencia():
    """Construye el caso de referencia determinista de la planta."""
    return determinista.construir_referencia()


def llegadas_de(
    caso,
    piezas_por_familia: int = PIEZAS_POR_FAMILIA,
    *,
    intervalo_s: float | None = None,
):
    """Genera las llegadas de la ventana parametrizada (540 entradas por defecto)."""
    if piezas_por_familia < 1 or piezas_por_familia % LOTE_CERRADO:
        raise ValueError("la ventana no cierra los lotes de 20, 4 y 36")
    if piezas_por_familia * len(determinista.FAMILIAS) > MAX_PIEZAS:
        raise ValueError("ventana")
    intervalo = caso["intervalo_s"] if intervalo_s is None else intervalo_s
    return [
        determinista.Llegadas(familia, piezas_por_familia, intervalo)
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


def lanzar(
    caso,
    politica: Politica,
    replicas: int,
    *,
    comprobar: bool = False,
    dotacion: dict[str, int] | None = None,
    fases=None,
    grupo_por_recurso: dict[str, str] | None = None,
    registrar_traza: bool = True,
    piezas_por_familia: int = PIEZAS_POR_FAMILIA,
    intervalo_s: float | None = None,
    cortes_s=None,
    conservar_intervalos: bool = True,
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO,
):
    """Ejecuta ``replicas`` réplicas desde el inicio con la semilla de campaña."""
    return ejecutar(
        caso["rutas"],
        caso["parque"],
        llegadas_de(caso, piezas_por_familia, intervalo_s=intervalo_s),
        politica=politica,
        semilla=SEMILLA,
        replicas=replicas,
        comprobar=comprobar,
        limite_eventos=limite_eventos,
        dotacion=dotacion,
        fases=fases,
        grupo_por_recurso=grupo_por_recurso,
        registrar_traza=registrar_traza,
        cortes_s=cortes_s,
        conservar_intervalos=conservar_intervalos,
    )


def lanzar_rango(
    caso,
    politica: Politica,
    desde: int,
    hasta: int,
    *,
    comprobar: bool = False,
    dotacion: dict[str, int] | None = None,
    fases=None,
    grupo_por_recurso: dict[str, str] | None = None,
    registrar_traza: bool = True,
    llegadas=None,
    cortes_s=None,
    conservar_intervalos: bool = True,
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO,
) -> list[ResultadoEstocastico]:
    """Ejecuta las réplicas ``[desde, hasta)`` conservando la semilla por ordinal."""
    if (
        isinstance(desde, bool)
        or not isinstance(desde, int)
        or isinstance(hasta, bool)
        or not isinstance(hasta, int)
        or not 0 <= desde < hasta
    ):
        raise ValueError("rango")
    llegadas_activas = llegadas_de(caso) if llegadas is None else llegadas
    if not llegadas_activas:
        raise ValueError("llegadas")
    piezas = sum(llegada.piezas for llegada in llegadas_activas)
    validate_run_limits(
        replicas=hasta,
        piezas=piezas,
        horizonte_s=None,
        limite_eventos=limite_eventos,
    )
    salidas: list[ResultadoEstocastico] = []
    for rng_ciclos, rng_fallos, _rng_transporte in flujos_rango(SEMILLA, desde, hasta):
        motor = MotorEstocastico(
            caso["rutas"],
            caso["parque"],
            None,
            politica,
            rng_ciclos=rng_ciclos,
            rng_fallos=rng_fallos,
            horizonte_s=None,
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupo_por_recurso,
            registrar_traza=registrar_traza,
            cortes_s=cortes_s,
            conservar_intervalos=conservar_intervalos,
        )
        salidas.append(
            motor.correr(
                llegadas_activas,
                (),
                comprobar=comprobar,
                limite_eventos=limite_eventos,
            )
        )
    return salidas


def tiempo_flujo_medio(fines: list[float], intervalo_s: float, piezas: int) -> float:
    """Media de estancia. No empareja cada salida con su llegada."""
    if len(fines) != piezas or piezas < 1 or intervalo_s < 0:
        raise ValueError("flujo")
    return statistics.fmean(fines) - intervalo_s * (piezas - 1) / 2


def wip_medio(
    fines: list[float], intervalo_s: float, piezas: int, makespan_s: float
) -> float:
    """Calcula el inventario medio en curso por la ley de Little sobre la ventana."""
    if not makespan_s > 0:
        raise ValueError("wip")
    return piezas * tiempo_flujo_medio(fines, intervalo_s, piezas) / makespan_s


def flujos_por_familia(
    resultado, intervalo_s: float, piezas_por_familia: int = PIEZAS_POR_FAMILIA
) -> dict[str, float]:
    """Calcula la estancia media por familia en la ventana de referencia."""
    return {
        familia: tiempo_flujo_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            piezas_por_familia,
        )
        for familia in determinista.FAMILIAS
    }


def wip_por_familia(
    resultado, intervalo_s: float, piezas_por_familia: int = PIEZAS_POR_FAMILIA
) -> dict[str, float]:
    """Calcula el WIP medio por familia en la ventana de referencia."""
    return {
        familia: wip_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            piezas_por_familia,
            resultado.base.makespan_s,
        )
        for familia in determinista.FAMILIAS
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


def familia_de_diseno(
    replicas, intervalo_s: float, piezas_por_familia: int = PIEZAS_POR_FAMILIA
):
    """Familia cuya estancia varía más entre las réplicas del piloto."""
    elegida = None
    for familia in determinista.FAMILIAS:
        valores = [
            tiempo_flujo_medio(
                fines_de(item.base.intervalos, familia),
                intervalo_s,
                piezas_por_familia,
            )
            for item in replicas
        ]
        dispersion = statistics.stdev(valores) if len(valores) > 1 else 0.0
        media = statistics.fmean(valores)
        if elegida is None or dispersion > elegida[1]:
            elegida = (familia, dispersion, media)
    return elegida


def ids_de(ruta) -> list[str]:
    """Devuelve la secuencia ordenada de identificadores de suboperación de ``ruta``."""
    return [sub.id for paso in ruta for sub in paso.suboperaciones]


def precedencias_cumplidas(resultado, rutas) -> bool:
    """Comprueba el orden y la no superposición de operaciones en todas las piezas."""
    for (familia, _identificador), tramos in resultado.base.intervalos.items():
        if [op for op, *_resto in tramos] != ids_de(rutas[familia]):
            return False
        if any(anterior[2] > actual[1] for anterior, actual in pairwise(tramos)):
            return False
    return True


def amarre_turnmill_continuo(resultado) -> bool:
    """Verifica que OP-30, OP-40 y OP-50 de cigüeñal compartan unidad sin huecos."""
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
    """Agrupa piezas que comparten tramo ``(inicio, fin, unidad)`` en ``operacion``."""
    grupos: dict[tuple, list] = {}
    for (clave, identificador), tramos in resultado.base.intervalos.items():
        if clave != familia:
            continue
        for op, inicio, fin, unidad in tramos:
            if op == operacion:
                grupos.setdefault((inicio, fin, unidad), []).append(identificador)
    return grupos


def _estimar_familia(
    replicas, intervalo_s: float, piezas_por_familia: int = PIEZAS_POR_FAMILIA
) -> dict:
    """Estima la estancia media por familia entre réplicas de la ventana."""
    return {
        familia: estimar(
            [
                tiempo_flujo_medio(
                    fines_de(item.base.intervalos, familia),
                    intervalo_s,
                    piezas_por_familia,
                )
                for item in replicas
            ]
        )
        for familia in determinista.FAMILIAS
    }


def _proporcion_no_mayor(
    replicas,
    intervalo_s: float,
    referencia: dict,
    piezas_por_familia: int = PIEZAS_POR_FAMILIA,
) -> dict:
    """Calcula la proporción de réplicas cuya estancia no supera ``referencia``."""
    return {
        familia: proporcion(
            sum(
                tiempo_flujo_medio(
                    fines_de(item.base.intervalos, familia),
                    intervalo_s,
                    piezas_por_familia,
                )
                <= referencia[familia]
                for item in replicas
            ),
            len(replicas),
        )
        for familia in determinista.FAMILIAS
    }


def correr_perfiles(
    caso,
    perfiles: tuple[PerfilPersonal, ...] | list[PerfilPersonal],
    *,
    cerrar_precision: bool = True,
    comprobar_muestra: bool = True,
    llegadas=None,
    fallo_s3: FalloExplicito | None = None,
) -> dict:
    """Evalúa perfiles de personal en R0, S1, S2 y S3 con cierre secuencial en S2."""
    if not perfiles:
        raise ValueError("perfiles")
    nombres = [perfil.nombre for perfil in perfiles]
    if len(set(nombres)) != len(nombres):
        raise ValueError("perfiles duplicados")
    llegadas_activas = llegadas_de(caso) if llegadas is None else list(llegadas)
    if not llegadas_activas:
        raise ValueError("llegadas")
    programa_familias: dict[str, tuple[int, float]] = {}
    for llegada in llegadas_activas:
        if llegada.familia in programa_familias:
            raise ValueError(f"familia duplicada en llegadas: {llegada.familia}")
        if getattr(llegada, "inicio_s", 0.0) != 0.0:
            raise ValueError(
                f"correr_perfiles requiere inicio_s == 0 (recibido {llegada.inicio_s})"
            )
        programa_familias[llegada.familia] = (llegada.piezas, llegada.intervalo_s)
    familias = tuple(programa_familias)

    pol_r0 = politica_de(caso, "R0")
    pol_s1 = politica_de(caso, "S1")
    pol_s2 = politica_de(caso, "S2")
    if fallo_s3 is None:
        fallo_objetivo = fallo_centro_culata(caso)
        pol_s3 = politica_de(caso, "S3")
    else:
        fallo_objetivo = fallo_s3
        pol_s3 = Politica(fallos=(fallo_objetivo,))

    r0_por_perfil: dict[str, ResultadoEstocastico] = {}
    s3_por_perfil: dict[str, ResultadoEstocastico] = {}
    s2_por_perfil: dict[str, list[ResultadoEstocastico]] = {}
    for perfil in perfiles:
        r0_por_perfil[perfil.nombre] = lanzar_rango(
            caso,
            pol_r0,
            0,
            1,
            comprobar=comprobar_muestra,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
            llegadas=llegadas_activas,
        )[0]
        s3_por_perfil[perfil.nombre] = lanzar_rango(
            caso,
            pol_s3,
            0,
            1,
            comprobar=comprobar_muestra,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
            llegadas=llegadas_activas,
        )[0]
        rep0 = lanzar_rango(
            caso,
            pol_s2,
            0,
            1,
            comprobar=comprobar_muestra,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
            llegadas=llegadas_activas,
        )
        resto = lanzar_rango(
            caso,
            pol_s2,
            1,
            PILOTO,
            comprobar=False,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=False,
            llegadas=llegadas_activas,
        )
        s2_por_perfil[perfil.nombre] = rep0 + resto

    n = PILOTO
    while True:
        evaluaciones = []
        for perfil in perfiles:
            reps = s2_por_perfil[perfil.nombre]
            for familia, (piezas, intervalo_s) in programa_familias.items():
                est = estimar(
                    [
                        tiempo_flujo_medio(
                            fines_de(item.base.intervalos, familia),
                            intervalo_s,
                            piezas,
                        )
                        for item in reps
                    ]
                )
                semiamplitud_s = (
                    (est.ic95_sup - est.ic95_inf) / 2
                    if est.ic95_sup is not None and est.ic95_inf is not None
                    else 0.0
                )
                semiamplitud_rel = semiamplitud_s / est.media if est.media > 0 else 0.0
                evaluaciones.append(
                    {
                        "perfil": perfil.nombre,
                        "familia": familia,
                        "estimacion": est,
                        "semiamplitud_s": semiamplitud_s,
                        "semiamplitud_relativa": semiamplitud_rel,
                    }
                )
        cuello = max(evaluaciones, key=lambda item: item["semiamplitud_relativa"])
        precision_global = all(
            item["semiamplitud_s"] <= FRACCION_PRECISION * item["estimacion"].media
            for item in evaluaciones
        )
        if precision_global or not cerrar_precision or n >= MAX_REPLICAS:
            break
        n_req = max(
            replicas_necesarias(item["estimacion"].desviacion, item["estimacion"].media)
            for item in evaluaciones
        )
        n_nuevo = min(MAX_REPLICAS, max(n + 1, n_req))
        for perfil in perfiles:
            s2_por_perfil[perfil.nombre].extend(
                lanzar_rango(
                    caso,
                    pol_s2,
                    n,
                    n_nuevo,
                    comprobar=False,
                    dotacion=perfil.dotacion,
                    fases=perfil.fases,
                    grupo_por_recurso=perfil.grupo_por_recurso,
                    registrar_traza=False,
                    llegadas=llegadas_activas,
                )
            )
        n = n_nuevo

    s1_por_perfil: dict[str, list[ResultadoEstocastico]] = {}
    for perfil in perfiles:
        rep0 = lanzar_rango(
            caso,
            pol_s1,
            0,
            1,
            comprobar=comprobar_muestra,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=True,
            llegadas=llegadas_activas,
        )
        resto = lanzar_rango(
            caso,
            pol_s1,
            1,
            n,
            comprobar=False,
            dotacion=perfil.dotacion,
            fases=perfil.fases,
            grupo_por_recurso=perfil.grupo_por_recurso,
            registrar_traza=False,
            llegadas=llegadas_activas,
        )
        s1_por_perfil[perfil.nombre] = rep0 + resto

    return {
        "caso": caso,
        "llegadas": tuple(llegadas_activas),
        "familias": familias,
        "perfiles": tuple(perfiles),
        "fallo_s3": fallo_objetivo,
        "replicas_comunes": n,
        "precision_alcanzada_global": precision_global,
        "perfil_cuello_precision": cuello["perfil"],
        "familia_cuello_precision": cuello["familia"],
        "semiamplitud_relativa_max_s2": cuello["semiamplitud_relativa"],
        "semiamplitud_s_cuello_s2": cuello["semiamplitud_s"],
        "resultados": {
            perfil.nombre: {
                "R0": r0_por_perfil[perfil.nombre],
                "S1": s1_por_perfil[perfil.nombre],
                "S2": s2_por_perfil[perfil.nombre],
                "S3": s3_por_perfil[perfil.nombre],
            }
            for perfil in perfiles
        },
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


def main():
    """Punto de entrada CLI de la campaña de referencia sin personal."""
    informar()


if __name__ == "__main__":
    main()
