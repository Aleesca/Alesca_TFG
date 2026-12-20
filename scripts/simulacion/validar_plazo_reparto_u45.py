"""Contrasta plazo y espacio del reparto U-45 con y sin bajas de turno."""

import argparse
import math
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import cuadrante_anual_u45 as cuadrante
import dimensionar_ajuste_minimo_u45 as ajuste
import dimensionar_intralogistica_u45 as logistica
import ensayar_capacidad_reparto_u45 as ensayo
import medir_cola_ocupacion_u45 as cola
import programacion_turnos_u45 as prog
import reparto_u45 as diseno

DESTINO = "data/fabricacion/resultados/plazo-reparto-u45.json"
ESCENARIO = cuadrante.escenario_cov4(cuadrante.ESCENARIOS_AUSENCIA[-1])


def espacio():
    ent = datos.load(
        logistica.DESTINO, pointer="/desglose_cargas_y_flujos_u45/almacenes_5n/alm_ent"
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


def bajas_turnos(semilla, **escenario):
    cal = prog.construir_calendario_anual_2025()
    cuad = cuadrante.construir_cuadrante_escenario(ESCENARIO, cal)
    tasa = datos.load(cuadrante.DESTINO, pointer=f"/escenarios/{ESCENARIO}/ausencia")
    return list(prog.generar_bajas_por_turno(cuad, cal, tasa, semilla=semilla, **escenario))


def comprobar_espacio(pico, capacidad):
    """Cota simultánea para todos los demás bastidores, incluidas recepciones comprometidas."""
    piezas = capacidad["piezas_por_bastidor"]
    cola_bastidores = math.ceil(pico / piezas)
    return {
        "cabe_alm_ent": pico <= capacidad["neto_piezas"],
        "espera_bastidores": cola_bastidores,
        "max_otros_bastidores": capacidad["huecos_netos"] - cola_bastidores,
    }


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


def clave_caso(reparto, semilla, bajas):
    return ajuste.clave_de((diseno.CADENCIA, "cov4", reparto, semilla)) + (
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


def simular(
    tarea,
    dotacion=diseno.DOTACION,
    zonas=diseno.ZONA_POR_RECURSO,
    *,
    paradas_h=None,
    bajas_escenario=None,
    **cambios,
):
    """Simula un año; ``paradas_h`` son horas anuales de parada por máquina de un recurso.

    ``bajas_escenario`` pasa bajas largas o de causa común a ``programacion_turnos_u45.Ausencias``.
    """
    reparto, semilla, bajas, nivel0 = tarea
    especificacion = (diseno.CADENCIA, "cov4", reparto, semilla)
    # El registro publicado corresponde a las ocho oleadas previas a P01.
    cambios.setdefault("cobertura_continua", False)
    rutas, parque, _, opciones = ensayo.configurar_entradas(
        dotacion,
        zonas,
        semilla=semilla,
        relevo_lavado=diseno.RELEVO_LAVADO,
        **cambios,
    )
    opciones["cobertura_mantenimiento"] = ajuste._cobertura("cov4", reparto, semilla)
    if bajas:
        opciones["bajas_turnos"] = bajas_turnos(semilla, **(bajas_escenario or {}))
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    pausa = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"]
    if nivel0:
        cupos = dict.fromkeys(cupos, 1800)
        pausa = (8 * 3600, 80 * 3600)
        opciones["cobertura_mantenimiento"]["preventivo_hasta_h"] = 40
    trayectoria = ajuste.correr_calendario(
        especificacion,
        (rutas, parque, 3600 / diseno.CADENCIA, opciones),
        ensayo._preparar_politica(parque, paradas_h),
        cupos,
        pausa,
    )
    clave = clave_caso(reparto, semilla, bajas)
    fila = cola.resumir(trayectoria, diseno.RELEVO_LAVADO)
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
    capacidad = espacio()
    for caso in nuevos.values():
        caso.update(comprobar_espacio(caso["espera_alm_ent_max"], capacidad))
    casos = {**casos, **nuevos}
    if destino is None:
        destino = DESTINO if not nivel0 else DESTINO.replace(".json", "-nivel0.json")
    if destino == DESTINO and any(
        caso.get("regimen_pausas") == "cobertura_continua" for caso in casos.values()
    ):
        raise ValueError("plazo-reparto-u45.json solo admite pausas en oleadas")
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


def ejecutar(nivel0=False):
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        nuevos = dict(pool.map(simular, tareas(nivel0)))
    guardar({}, nuevos, nivel0=nivel0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true")
    ejecutar(parser.parse_args().nivel0)
