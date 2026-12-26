"""Funciones auxiliares para contrastar plazo y espacio del reparto."""

import math
import random
from functools import cache

import almacen_datos as datos
import cuadrante_anual as cuadrante
import dimensionar_ajuste_minimo as ajuste
import dimensionar_intralogistica as logistica
import dimensionar_relevistas as relevistas
import programacion_turnos as prog
import reparto as diseno
from simulador import planta

DESTINO = "data/fabricacion/resultados/plazo-reparto.json"
# Cuadrante con las bajas ampliadas de cada equipo de mantenimiento; ``cov4`` es el adoptado.
ESCENARIOS = {
    "cov3": cuadrante.ESCENARIOS_AUSENCIA[-1],
    "cov4": cuadrante.escenario_cov4(cuadrante.ESCENARIOS_AUSENCIA[-1]),
    "cov4_vent": cuadrante.escenario_cov4(cuadrante.ESCENARIOS_AUSENCIA[-1]),
}
ESCENARIO = ESCENARIOS["cov4"]


def espacio():
    ent = datos.load(
        logistica.DESTINO, pointer="/desglose_cargas_y_flujos/almacenes_5n/alm_ent"
    )
    piezas = datos.load(
        logistica.ALMACENAMIENTO_PRELIM,
        pointer="/politica_entrada_y_retornables/piezas_por_bastidor_preformas",
    )
    return {
        "piezas_por_bastidor": piezas,
        "huecos_netos": ent["huecos_netos_tras_pd_nivel1"],
        "bruto_piezas": ent["margen_huecos_sobre_minimo"] * piezas,
        "neto_piezas": (
            ent["huecos_netos_tras_pd_nivel1"] - ent["huecos_minimos_requeridos"]
        )
        * piezas,
    }


@cache
def _cuadrante(escenario=ESCENARIO):
    """Generador de bajas de un cuadrante, su tasa y lo que tolera cada zona."""
    cal = prog.construir_calendario_anual_2025()
    cuad = cuadrante.construir_cuadrante_escenario(escenario, cal)
    ensayo = prog.ensayo_ausencias()
    return (
        prog._preparar_generador(cuad, cal, ensayo),
        datos.load(cuadrante.DESTINO, pointer=f"/escenarios/{escenario}/ausencia"),
        ensayo["tolerancia_individual_bajas"],
    )


def tolerancia_bajas():
    """Personas que pueden faltar en cada zona sin bajar de la admisión."""
    return _cuadrante()[2]


def bajas_turnos(semilla, mantenimiento="cov4", **escenario):
    """Bajas de cada turno tras las reservas, las cesiones y los relevistas de cigüeñal.

    Los relevistas se sortean aparte para no desplazar el sorteo de los titulares. También los
    técnicos de un equipo distinto del adoptado, así que las bajas de producción no cambian con él.
    """
    generar, tasa, tolerancia = _cuadrante()
    turnos = generar(tasa, random.Random(semilla), **escenario)
    if mantenimiento not in ("cov4", "cov4_vent"):
        otro, tasa_otro, _ = _cuadrante(ESCENARIOS[mantenimiento])
        turnos = map(
            _con_tecnicos_de, turnos, otro(tasa_otro, random.Random(f"{semilla}:{mantenimiento}"), **escenario), strict=True
        )
    rng = random.Random(f"{semilla}:relevistas")
    return list(relevistas.cubrir_puestos_ciguenal(turnos, tolerancia, tasa, rng))


def _con_tecnicos_de(turno, otro):
    """El turno con las bajas de técnicos de ``otro``."""
    return {
        **turno,
        **{
            clave: {g: n for g, n in turno[clave].items() if not g.startswith("mant_")}
            | {g: n for g, n in otro[clave].items() if g.startswith("mant_")}
            for clave in ("bajas_sin_polivalencia", "bajas_con_polivalencia")
        },
    }


def comprobar_espacio(
    pico, capacidad, pico_simultaneo=None, pico_simultaneo_bastidores=None
):
    """Cota para culata y registro de bastidores simultáneos (sin juzgar ALM-ENT frente al sobrante estático)."""
    piezas = capacidad["piezas_por_bastidor"]
    cola_bastidores = math.ceil(pico / piezas)
    res = {
        "cabe_culata_alm_ent": pico <= capacidad["neto_piezas"],
        "espera_bastidores": cola_bastidores,
        "max_otros_bastidores": capacidad["huecos_netos"] - cola_bastidores,
    }
    if pico_simultaneo_bastidores is not None:
        res["espera_alm_ent_simultanea_bastidores"] = pico_simultaneo_bastidores
    elif pico_simultaneo is not None:
        res["espera_alm_ent_simultanea_bastidores"] = math.ceil(
            pico_simultaneo / piezas
        )
    return res


def reserva_culata(casos, capacidad, cadencia):
    """Protege 24 h de admisión con la cola máxima y las otras corrientes completas."""
    corrientes = datos.load(
        "data/fabricacion/resultados/validacion-tapa.json",
        pointer="/entrada_y_vacios_con_rechazo_hipotetico/escenarios/hipotesis_adoptada/corrientes",
    )
    otros = sum(c["bastidores"] for c in corrientes if c["id"] != "preformas_culata")
    disponibles = min(c["max_otros_bastidores"] for c in casos.values()) - otros
    proteccion = math.ceil(24 * cadencia / capacidad["piezas_por_bastidor"])
    return {
        "otras_corrientes_bastidores": otros,
        "proteccion_24h_bastidores": proteccion,
        "ciclo_max_bastidores": disponibles - proteccion,
    }


def clave_caso(reparto, semilla, bajas, mantenimiento="cov4"):
    return ajuste.clave_de((diseno.CADENCIA, mantenimiento, reparto, semilla)) + (
        "_bajas" if bajas else ""
    )


def tareas(nivel0=False):
    lista = [
        (r, s, bajas, nivel0)
        for bajas in (False, True)
        for r in ajuste.REPARTOS_MEC
        for s in ajuste.SEMILLAS
    ]
    return [lista[0], lista[-1]] if nivel0 else lista


def simular(tarea, dotacion=None, zonas=None, *, bajas_escenario=None, **cambios):
    """Simula un año de la planta elegida con ``cambios`` de ``planta.entradas``.

    ``bajas_escenario`` pasa bajas largas o de causa común a ``programacion_turnos.Ausencias``.
    """
    reparto, semilla, bajas, nivel0 = tarea
    especificacion = (diseno.CADENCIA, "cov4", reparto, semilla)
    rutas, parque, takt, opciones = planta.entradas(
        dotacion=dotacion, zonas=zonas, reparto_mec=reparto, semilla=semilla, **cambios
    )
    if bajas:
        opciones["bajas_turnos"] = bajas_turnos(semilla, **(bajas_escenario or {}))
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
    if nivel0:
        cupos = dict.fromkeys(cupos, 1800)
        pausa = (24 * 3600, 96 * 3600)
        opciones["cobertura_mantenimiento"]["preventivo_hasta_h"] = 40
    trayectoria = ajuste.correr_calendario(
        especificacion,
        (rutas, parque, takt, opciones),
        ajuste.politica_nominal(parque),
        cupos,
        pausa,
    )
    clave = clave_caso(reparto, semilla, bajas)
    fila = ajuste.resumir_trayectoria(trayectoria)
    fila["preventivo_ejecutado_h"] = trayectoria["preventivo_ejecutado_h"]
    fila["espera_mantenimiento_h"] = trayectoria["espera_mantenimiento_h"]
    fila["con_bajas"] = bajas
    if bajas:
        # Las horas nominales de ocupación no descuentan las bajas.
        del fila["ocupacion"]
        filas = opciones["bajas_turnos"]
        fila["turnos_con_bajas_mantenimiento"] = sum(
            any(g.startswith("mant_") for g in t["bajas_con_polivalencia"])
            for t in filas
        )
    print(clave, round(fila["margen_h"], 2), fila["espera_alm_ent_max"], flush=True)
    return clave, fila


def guardar(casos, nuevos, *, nivel0=False, destino=None):
    if destino is None or destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite escritura con cobertura continua"
        )
    capacidad = espacio()
    for caso in nuevos.values():
        caso.update(
            comprobar_espacio(
                caso["espera_alm_ent_max"],
                capacidad,
                caso.get("espera_alm_ent_simultanea_max"),
                caso.get("espera_alm_ent_simultanea_max_bastidores"),
            )
        )
    casos = {**casos, **nuevos}
    resultado = {
        "cadencia_pz_h": diseno.CADENCIA,
        "dotacion": diseno.DOTACION,
        "escenario_bajas": ESCENARIO,
        "alm_ent": capacidad,
        "reserva_culata": reserva_culata(casos, capacidad, diseno.CADENCIA),
        "casos": casos,
    }
    datos.save(destino, resultado, ensure_ascii=False, indent=2)
    if nivel0:
        assert datos.load(destino) == resultado
        datos.unlink(destino)
    return resultado
