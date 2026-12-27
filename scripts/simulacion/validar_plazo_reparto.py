"""Un año de la planta elegida, con sus bajas, y su margen de plazo y de almacén."""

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
from contrastar_disponibilidad_estocastica import opciones_por_tipo
from simulador import planta

DESTINO = "data/fabricacion/resultados/plazo-reparto.json"
# Cuadrante con las bajas ampliadas de cada equipo de mantenimiento; ``cov4`` es el adoptado.
ESCENARIOS = {
    "cov3": cuadrante.ESCENARIOS_AUSENCIA[-1],
    "cov4": cuadrante.escenario_cov4(cuadrante.ESCENARIOS_AUSENCIA[-1]),
    "cov4_vent": cuadrante.escenario_cov4(cuadrante.ESCENARIOS_AUSENCIA[-1]),
}
ESCENARIO = ESCENARIOS["cov4"]


@cache
def espacio():
    ent = datos.load(logistica.DESTINO, pointer="/desglose_cargas_y_flujos/almacenes_5n/alm_ent")
    piezas = datos.load(
        logistica.ALMACENAMIENTO_PRELIM,
        pointer="/politica_entrada_y_retornables/piezas_por_bastidor_preformas",
    )
    return {
        "piezas_por_bastidor": piezas,
        "huecos_netos": ent["huecos_netos_tras_pd_nivel1"],
        "bruto_piezas": ent["margen_huecos_sobre_minimo"] * piezas,
        "neto_piezas": (ent["huecos_netos_tras_pd_nivel1"] - ent["huecos_minimos_requeridos"])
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
            _con_tecnicos_de,
            turnos,
            otro(tasa_otro, random.Random(f"{semilla}:{mantenimiento}"), **escenario),
            strict=True,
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


def comprobar_espacio(pico):
    """Cota para la cola de culata en ALM-ENT y bastidores que deja a las otras corrientes."""
    capacidad = espacio()
    cola_bastidores = math.ceil(pico / capacidad["piezas_por_bastidor"])
    return {
        "cabe_culata_alm_ent": pico <= capacidad["neto_piezas"],
        "espera_bastidores": cola_bastidores,
        "max_otros_bastidores": capacidad["huecos_netos"] - cola_bastidores,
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


def simular_ano(
    semilla,
    reparto,
    mantenimiento="cov4",
    *,
    averias=ajuste.piloto.CASO_BASE,
    cupos=None,
    bajas=True,
    fallan_vehiculos=False,
    nivel0=False,
    opciones=None,
    **cambios,
):
    """Simula un año de la planta elegida y resume su entrega.

    ``averias`` es un escenario de disponibilidad, ``cupos`` sustituye a las piezas que se liberan
    por familia, ``opciones`` a las del motor y ``cambios`` a los argumentos de ``planta.entradas``.
    Los vehículos fallan en los escenarios de averías por tipo y, con ``fallan_vehiculos``, en
    cualquiera. Con ``nivel0`` el año se queda en 1.800 piezas por familia.
    """
    fallan_vehiculos |= averias.get("por_tipo", False)
    rutas, parque, takt, motor = planta.entradas(
        mantenimiento=mantenimiento, reparto_mec=reparto, semilla=semilla, **cambios
    )
    opciones = opciones or {}
    if bajas and "bajas_turnos" not in opciones:
        motor["bajas_turnos"] = bajas_turnos(semilla, mantenimiento)
    motor |= opciones
    if fallan_vehiculos:
        motor |= opciones_por_tipo(motor["flota"], motor.get("respaldos")) | opciones
    criterio = ajuste.criterio_riesgo()
    criterio["cupos_liberadas"] = cupos or criterio["cupos_liberadas"]
    pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
    if nivel0:
        criterio["cupos_liberadas"] = dict.fromkeys(criterio["cupos_liberadas"], 1800)
        pausa = (24 * 3600, 96 * 3600)
        motor["cobertura_mantenimiento"]["preventivo_hasta_h"] = 40
    trayectoria = ajuste.correr_calendario(
        (diseno.CADENCIA, mantenimiento, reparto, semilla),
        (rutas, parque, takt, motor),
        ajuste.politica_nominal(parque, averias),
        criterio["cupos_liberadas"],
        pausa,
    )
    fila = ajuste.resumir_trayectoria(trayectoria, criterio)
    fila |= {"con_bajas": bajas, **comprobar_espacio(fila["espera_alm_ent_max"])}
    if fallan_vehiculos:
        fila |= {c: trayectoria[c] for c in ("fallos_por_tipo", "averias_por_flota")}
    if bajas:
        # Las horas nominales de ocupación no descuentan las bajas.
        del fila["ocupacion"]
        fila["turnos_con_bajas_mantenimiento"] = sum(
            any(g.startswith("mant_") for g in t["bajas_con_polivalencia"])
            for t in motor["bajas_turnos"]
        )
    return fila


def simular(tarea, **cambios):
    """Año de una de las ``tareas``, con su clave."""
    reparto, semilla, bajas, nivel0 = tarea
    clave = clave_caso(reparto, semilla, bajas)
    fila = simular_ano(semilla, reparto, bajas=bajas, nivel0=nivel0, **cambios)
    print(clave, round(fila["margen_h"], 2), fila["espera_alm_ent_max"], flush=True)
    return clave, fila
