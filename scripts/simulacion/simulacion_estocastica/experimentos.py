"""Réplicas con semilla común y una línea sintética de contraste.

La línea sintética no es la planta. Sirve para ver, por separado, la
variación de ciclo, un fallo, el buffer y el transporte. Las rutas publicadas
se pueden leer, pero este módulo no las simula con las 9.000 entradas: el
parque condicionado ya incluye calidad y disponibilidad, y no se vuelve a
descontar.
"""

from __future__ import annotations

from simulacion_determinista import simulacion_determinista as determinista

from .escenarios import (
    HIPOTESIS_CV_CICLO_BAJA,
    LIMITE_EVENTOS_DEFECTO,
    FalloExplicito,
    Politica,
    validate_run_limits,
)
from .motor import MotorEstocastico, ResultadoEstocastico
from .muestreo import flujos
from .resultados import estimar, fines_de, proporcion, recuperacion


def iterar_replicas(
    rutas,
    parque,
    llegadas,
    *,
    paradas=(),
    cola_max=None,
    politica: Politica | None = None,
    horizonte_s: float | None = None,
    semilla: int = 20261116,
    replicas: int = 1,
    comprobar: bool = False,
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO,
    dotacion: dict[str, int] | None = None,
    fases=None,
    grupo_por_recurso: dict[str, str] | None = None,
    registrar_traza: bool = True,
    cortes_s=None,
    conservar_intervalos: bool = True,
):
    """Genera réplicas independientes una a una para resumir y liberar memoria."""
    politica = Politica() if politica is None else politica
    if not llegadas:
        raise ValueError("llegadas")
    piezas = sum(llegada.piezas for llegada in llegadas)
    validate_run_limits(
        replicas=replicas,
        piezas=piezas,
        horizonte_s=horizonte_s,
        limite_eventos=limite_eventos,
    )
    for indice, (rng_ciclos, rng_fallos, _rng_transporte) in enumerate(
        flujos(semilla, replicas)
    ):
        motor = MotorEstocastico(
            rutas,
            parque,
            cola_max,
            politica,
            rng_ciclos=rng_ciclos,
            rng_fallos=rng_fallos,
            horizonte_s=horizonte_s,
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupo_por_recurso,
            registrar_traza=registrar_traza,
            cortes_s=cortes_s,
            conservar_intervalos=conservar_intervalos,
        )
        yield (
            indice,
            motor.correr(
                llegadas,
                paradas,
                comprobar=comprobar,
                limite_eventos=limite_eventos,
            ),
        )


def ejecutar(
    rutas,
    parque,
    llegadas,
    *,
    paradas=(),
    cola_max=None,
    politica: Politica | None = None,
    horizonte_s: float | None = None,
    semilla: int = 20261116,
    replicas: int = 1,
    comprobar: bool = False,
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO,
    dotacion: dict[str, int] | None = None,
    fases=None,
    grupo_por_recurso: dict[str, str] | None = None,
    registrar_traza: bool = True,
    cortes_s=None,
    conservar_intervalos: bool = True,
) -> list[ResultadoEstocastico]:
    """Ejecuta réplicas independientes del modelo estocástico con semilla común."""
    return [
        resultado
        for _indice, resultado in iterar_replicas(
            rutas,
            parque,
            llegadas,
            paradas=paradas,
            cola_max=cola_max,
            politica=politica,
            horizonte_s=horizonte_s,
            semilla=semilla,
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
    ]


def rutas_publicadas():
    """Lee el parque y las rutas ya condicionados. No simula el año."""
    return determinista.construir_referencia()


def _paso(recurso, proceso, piezas=1):
    """Crea un paso del contraste sintético con una operación sin preparación."""
    return determinista.Paso(
        recurso,
        piezas,
        (determinista.Suboperacion("op", proceso, 0.0, 1, f"{recurso}:g"),),
    )


def linea_vacia():
    """Una máquina, servicio 8 s y llegada cada 10 s. Siete piezas."""
    rutas = {"CUL": (_paso("m", 8),)}
    parque = {"m": 1}
    llegadas = [determinista.Llegadas("CUL", 7, 10)]
    return rutas, parque, llegadas


def contraste_sintetico(semilla: int = 20261116):
    """Efectos separados sobre casos pequeños, más una combinación declarada.

    El coeficiente 0,10, el fallo de 10 s, el buffer de cuatro piezas y el
    transporte de 7 s son hipótesis. El resultado no dice qué factor manda
    en la planta.
    """
    rutas, parque, llegadas = linea_vacia()
    base = ejecutar(
        rutas, parque, llegadas, semilla=semilla, replicas=5, comprobar=True
    )
    variable = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(cv_proceso=HIPOTESIS_CV_CICLO_BAJA),
        semilla=semilla,
        replicas=5,
        comprobar=True,
    )
    con_fallo = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(
            fallos=(FalloExplicito("m", 0, 10.0, 10.0),),
            mantenedores=1,
        ),
        semilla=semilla,
        replicas=1,
        comprobar=True,
    )
    dos_pasos = {"CUL": (_paso("a", 5), _paso("b", 10))}
    parque_dos = {"a": 1, "b": 1}
    juntas = [determinista.Llegadas("CUL", 2, 0)]
    buffer_cero = ejecutar(
        dos_pasos,
        parque_dos,
        juntas,
        cola_max={"b": 0},
        semilla=semilla,
        comprobar=True,
    )
    buffer_cuatro = ejecutar(
        dos_pasos,
        parque_dos,
        juntas,
        cola_max={"b": 4},
        semilla=semilla,
        comprobar=True,
    )
    con_transporte = ejecutar(
        dos_pasos,
        parque_dos,
        [determinista.Llegadas("CUL", 1, 0)],
        politica=Politica(transporte_s=7.0, medios=1),
        semilla=semilla,
        comprobar=True,
    )
    return {
        "base_makespan": estimar([item.base.makespan_s for item in base]),
        "cv_bajo_proceso": estimar([item.base.proceso_s["m"] for item in variable]),
        "fallo_makespan": con_fallo[0].base.makespan_s,
        "fallo_reparacion_s": con_fallo[0].reparacion_s,
        "buffer_0": buffer_cero[0].base.makespan_s,
        "buffer_0_bloqueo": buffer_cero[0].base.bloqueo_s["a"],
        "buffer_4": buffer_cuatro[0].base.makespan_s,
        "buffer_4_bloqueo": buffer_cuatro[0].base.bloqueo_s["a"],
        "transporte_7s": con_transporte[0].base.makespan_s,
        "fines_fallo": fines_de(con_fallo[0].base.intervalos, "CUL"),
        "fines_base": fines_de(base[0].base.intervalos, "CUL"),
    }


def recuperacion_sintetica():
    """Compara las salidas sintéticas con y sin avería para medir la recuperación."""
    tabla = contraste_sintetico()
    return recuperacion(
        tabla["fines_base"],
        tabla["fines_fallo"],
        t_reparacion=20.0,
        intervalo_s=10.0,
    )


def informar() -> None:
    """Imprime los contrastes sintéticos de ciclos, averías, buffers y transporte."""
    tabla = contraste_sintetico()
    ritmo = recuperacion_sintetica()
    print("Linea sintetica. No es produccion de planta ni calibracion.")
    print(
        f"Base makespan {tabla['base_makespan'].media:.0f} s. "
        f"Fallo {tabla['fallo_makespan']:.0f} s. "
        f"Buffer 0 bloquea {tabla['buffer_0_bloqueo']:.0f} s. "
        f"Buffer 4 bloquea {tabla['buffer_4_bloqueo']:.0f} s. "
        f"Transporte 7 s {tabla['transporte_7s']:.0f} s."
    )
    print(
        "CV de ciclo 0,10, hipotesis: media de proceso "
        f"{tabla['cv_bajo_proceso'].media:.3f} s "
        f"en {tabla['cv_bajo_proceso'].n} replicas."
    )
    print(
        f"Absorcion del atraso: {ritmo.absorcion_s}. "
        f"Retorno sostenido del ritmo: {ritmo.ritmo_s}."
    )
    print(
        "Proporcion de replicas base que terminan al menos una pieza: "
        f"{proporcion(tabla['base_makespan'].n, tabla['base_makespan'].n):.0%}."
    )


def main():
    """Ejecuta e imprime la demostración estocástica sintética."""
    informar()


if __name__ == "__main__":
    main()
