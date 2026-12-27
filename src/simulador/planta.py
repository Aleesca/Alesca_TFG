"""Configuración de la planta: máquinas, rutas, personal, flota, plazas y laboratorio.

Es el único sitio donde se elige la configuración y todos los ensayos parten de ``entradas()``.
El reparto y la cadencia son los de ``reparto``; los tiempos, distancias y horas de
mantenimiento se leen del almacén SQLite; aquí quedan las unidades del parque y las reglas de
operación que la definen.
"""

from __future__ import annotations

import hashlib
import math
import re
from collections import defaultdict
from dataclasses import fields, replace
from datetime import date
from functools import cache

import almacen_datos as datos
import distribucion_elegida
import reparto as diseno
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from programa_anual import HORAS_ANUALES
from programacion_turnos import calendario_con_agosto, construir_calendario_anual_2025
from simulacion_determinista import simulacion_determinista as det
from simulador.motor import Auditoria, RetornoCalidad, Tramo, aplicar_pausa
from simular_cobertura_turno import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    METODO_SUP03,
    _extraer_centroides,
)
from simular_cobertura_turno import (
    DESTINO as COBERTURA_TURNO,
)
from simular_reparto_local_culata import (
    PIEZAS_CUNA,
    PLAZAS_EXTREMO,
    _tiempos_enlace_desde_distancias,
)

ENCAJE_INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada.json"

# Subflota adoptada que hace los tramos de cada grupo del motor.
SUBFLOTAS = {
    "Al": "TALLER_AL_HORIZ",
    "Fe": "TALLER_FE_HORIZ",
    "termico": "TERMICO_OP80",
    "CUL01_CELDA": "CUL01_CELDA",
}

RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"
# Tras una avería, consigna para que produzca la máquina de respaldo ya preparada: diagnóstico,
# calentamiento y primera pieza en ``OP-20-RES``, o montaje de la cuna de tapa en ``CUL-03``.
CAMBIO_RESPALDO_S = 3600.0
# Mínimo exigido por máquina. Con él se calcula lo que le sobra a ``CUL-03`` para lavar tapa.
DISPONIBILIDAD_MINIMA = 0.98
# Reglaje de CUL-03. Pasar a la cuna de tapa coincide con uno ya contado; volver a la de culata, no.
CAMBIO_CUNA_H = 600 / 3600
# Culatas que caben ante CUL-03 mientras una cámara lava tapas.
COLA_CUL03 = 12

# Cargadores de las subflotas de taller; las demás tienen uno y su recarga no lo satura.
CARGADORES = {"Al": 2, "Fe": 2}

# Centros de CUL-01 por estación.
ESTACIONES_CUL01 = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
ENFRIAMIENTO_BASE_S = 3600.0
RETENCION_MAX_BASE = {"CUL": 63, "TAP": 72, "CIG": 62}
SOPORTES_LOCALES_CUL01 = 2
# Cola ante cada máquina, en piezas.
COLA_MAX = {
    "banco_culata": PIEZAS_CUNA,
    "lavadora_culata": 12,
    "banco_tapa": 12,
    "centro_taladrado_OP60_110": 64,
}
# Portapiezas de 4 piezas por máquina y lado donde el contraste de manutención no fija plazas.
PLAZAS_JUNTO_A_MAQUINA = {
    "OP-30-50:salida": 16,
    "OP-60:salida": 12,
    "OP-110:salida": 12,
    "OP-70:entrada": 8,
    "OP-90:salida": 16,
    "OP-100:entrada": 8,
    "OP-100:salida": 8,
    "OP-120:entrada": 12,
    "OP-120:salida": 12,
    "OP-130:entrada": 8,
    "OP-130:salida": 8,
    "OP-140:entrada": 8,
    "TAP-01:salida": 20,
    "TAP-01:entrada": 60,  # Un bastidor de 12 por máquina.
}
# Piezas llamadas a recepción que ningún vehículo ha retirado aún hacia la línea: tres
# bastidores por familia, uno en comprobación, otro a la espera y otro de salida.
LLAMADAS_A_RECEPCION = 36
# Centros compartidos de OP-60 y OP-110: doce cunas por cambio de útil.
CAMPANAS = {"centro_taladrado_OP60_110": 48}
# Cuna libre junto al tercer centro, para que cubra al averiado aunque no pueda descargar. Solo la
# usan los escenarios de averías por tipo.
CUNA_CAMBIO = {"centro_taladrado_OP60_110": PIEZAS_CUNA}
# Del temple al revenido: una cesta formándose y otra ante los hornos. Con las dos ocupadas,
# OP-70 deja de templar. La cesta sale incompleta si su primera pieza agota la espera.
PLAZAS_TEMPLADAS = {"WIP-CIG-2A": 36, "OP-80:entrada": 36}
ESPERA_CESTA_S = 2700.0
# La admisión para dos turnos antes del cierre de agosto y la línea se vacía con la plantilla
# presente.
ANTELACION_CIERRE_S = 16 * 3600.0
# Piezas entre reglajes, iguales en las tres familias.
LOTE_REGLAJE = 1000
# Máquinas con husillo: calientan al abrir y, como las de receta o ajuste, sacan una primera
# pieza buena al abrir y tras una avería mecánica.
CON_HUSILLO = {
    "CUL": ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"),
    "TAP": ("centro_tapa",),
    "CIG": (
        "torno_pistas_OP20",
        "turn_mill_OP30_40_50",
        "centro_taladrado_OP60_110",
        "rectificadora_cbn_OP90",
        "torno_extremos_OP100",
    ),
}
CON_AJUSTE = {"CIG": ("celda_induccion_OP70", "equilibradora_OP130")}
CALENTAMIENTO_S = 1200.0
# Lo que se interrumpe en estos equipos se retiene y repite el ciclo.
CICLO_NO_REANUDABLE = (
    "celda_induccion_OP70",
    "horno_revenido_OP80",
    "lavadora_culata",
    "lavadora_tapa",
    "desbarbado_lavado_OP120",
)
# Refuerzo de mantenimiento: polivalentes añadidos por turno y si el preventivo
# de turno se traslada a los días sin producción.
MANTENIMIENTOS = {
    "cov3": {"tecnicos_adicionales": 0, "preventivo_trasladado": False},
    "cov3_vent": {"tecnicos_adicionales": 0, "preventivo_trasladado": True},
    "cov4": {"tecnicos_adicionales": 1, "preventivo_trasladado": False},
    "cov4_vent": {"tecnicos_adicionales": 1, "preventivo_trasladado": True},
}
SEMILLA = 20261130
# Familias del plan preventivo (en su orden) y recursos a los que corresponden sus máquinas.
RECURSOS_PREVENTIVO = (
    ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "centro_tapa"),
    (
        "torno_pistas_OP20",
        "turn_mill_OP30_40_50",
        "centro_taladrado_OP60_110",
        "rectificadora_cbn_OP90",
        "torno_extremos_OP100",
    ),
    ("lavadora_culata", "lavadora_tapa", "desbarbado_lavado_OP120"),
    ("celda_induccion_OP70",),
    ("horno_revenido_OP80",),
    ("equilibradora_OP130",),
)
BLOQUES_PREVENTIVO_TURNO = 4
# Puertas de calidad de ``docs/rutas-fabricacion.md`` como (familia, detección, destino,
# segundos añadidos a la cuarentena, si vuelve el lote), con los pasos en índices de su ruta:
# - CUL, tras CUL-02: retención hasta que Calidad libera; la ruta no tiene reparación.
# - TAP, tras TAP-02: la rebaba vuelve a TAP-02. Tras TAP-03 se relava la cesta entera.
# - CIG, tras OP-90: la rugosidad recuperable pasa por OP-95 (ciclo orientativo, fuera del
#   parque) y sigue a OP-100. Tras OP-120 se relava la pieza.
PUERTAS = (
    ("CUL", 5, 5, 0.0, False),
    ("TAP", 3, 2, 0.0, False),
    ("TAP", 4, 3, 0.0, True),
    ("CIG", 7, 7, 40.0, False),
    ("CIG", 10, 9, 0.0, False),
)
CUARENTENA_S = 1800.0
# Cola de cada familia en ALM-ENT, con máximo horario (tramo 1 tras la frontera OP-IN).
COLAS_ALM_ENT = {(f, 0, 1): None for f in ("CUL", "TAP", "CIG")}


def rutas_dedicadas(caso: dict) -> dict[str, tuple]:
    """Construye las rutas con bahías dedicadas en CUL-01 y TAP-01 E1 (ATC)."""
    rutas = dict(caso["rutas"])
    cul_ruta = list(rutas["CUL"])
    cul_ruta[1] = replace(cul_ruta[1], recurso="CUL-01-BRUTO")
    cul_ruta[2] = replace(cul_ruta[2], recurso="CUL-01-A")
    cul_ruta[3] = replace(cul_ruta[3], recurso="CUL-01-CIERRES")
    rutas["CUL"] = tuple(cul_ruta)

    tapa = datos.load(det.TAP)
    esc_e1 = next(item for item in tapa["comparativa_escenarios_TAP_01"] if item["escenario"] == 1)
    tap_ruta = list(rutas["TAP"])
    sub_tap01 = replace(tap_ruta[1].suboperaciones[0], proceso_s=esc_e1["ciclo_s"])
    tap_ruta[1] = replace(tap_ruta[1], suboperaciones=(sub_tap01,))
    rutas["TAP"] = tuple(tap_ruta)
    return rutas


def parque_instalado(caso: dict) -> dict[str, int]:
    """Unidades de cada recurso, con las estaciones de CUL-01 separadas."""
    return {
        **{k: v for k, v in caso["parque"].items() if k != "centro_culata"},
        "metrologia_culata": 12,
        **ESTACIONES_CUL01,
        "lavadora_culata": 4,
        "centro_tapa": 5,
        "torno_pistas_OP20": 1,
        "centro_taladrado_OP60_110": 3,
        "rectificadora_cbn_OP90": 4,
        "equilibradora_OP130": 2,
    }


def flota_adoptada() -> dict[str, int]:
    """Vehículos activos de cada grupo, sin la reserva."""
    subflotas = datos.load(ENCAJE_INTRALOGISTICA, pointer="/subflotas_agv_amr")
    activos = {s["id"]: s["activos_base"] for s in subflotas}
    return {grupo: activos[subflota] for grupo, subflota in SUBFLOTAS.items()}


def entradas(
    *,
    dotacion=None,
    zonas=None,
    cadencia=None,
    parque_extra=None,
    desplazamientos=None,
    mantenimiento="cov4",
    reparto_mec=0.70,
    semilla=SEMILLA,
    paradas_preventivo=True,
    paradas_extra=(),
    retrabajo=0.02,
    enlaces_cul01_completos=True,
    flota_cul01_pool=True,
    retencion_q_tap_bastidores=None,
    cola_max_extra=None,
    agrupacion_traslado_lab=4,
    modelo_agv_posiciones=True,
    despacho_agv="cercana",
    espera_max_despacho_s=1800.0,
    incluir_frontera_op_in=True,
    flota_extra=None,
    recarga_agv_pct=None,
    retencion_trafico_por_flujo_s=None,
    **opciones_motor,
):
    """Rutas, parque, intervalo entre entradas y opciones del motor.

    Sin argumentos es la planta elegida; cada argumento ensaya un cambio sobre ella.
    ``dotacion`` sustituye a la de ``reparto``; ``zonas`` cambia el grupo de algunos recursos y
    ``cadencia`` las piezas por hora y familia que se admiten. Con ``paradas_preventivo=False``
    el preventivo solo ocupa a los técnicos; ``paradas_extra`` añade paradas de máquina en el
    formato del motor. ``retrabajo`` es la fracción que repasa cada puerta, ``semilla`` la del
    mantenimiento y ``opciones_motor`` (bajas, cortes) se añade o sustituye tal cual.
    """
    caso = det.construir_referencia()
    rutas = rutas_dedicadas(caso)
    fases = adaptar_fases(leer_catalogo(), rutas)
    rutas = {
        familia: tuple(
            replace(
                paso,
                suboperaciones=tuple(
                    replace(s, lote_preparacion=LOTE_REGLAJE) for s in paso.suboperaciones
                ),
            )
            for paso in ruta
        )
        for familia, ruta in rutas.items()
    }
    instalado = parque_instalado(caso)
    parque = dict(instalado)
    for recurso, unidades in (parque_extra or {}).items():
        parque[recurso] = parque.get(recurso, 0) + unidades
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos.update(recepcion="recepcion_comun", lavadora_culata="lavado_culata")
    grupos.update(diseno.ZONA_POR_RECURSO)
    grupos.update(zonas or {})

    manut = datos.load(CONTRASTE_MANUT, pointer=f"/layouts/{distribucion_elegida.identificador()}")
    campos_tramo = {f.name for f in fields(Tramo)}
    ret_flujo = retencion_trafico_por_flujo_s or {}
    cadenas = {}
    id_od_por_tramo: dict[tuple[str, int, int], str] = {}
    for clave, cadena in manut["cadenas"].items():
        familia, paso = clave.split("/")
        paso_i = int(paso)
        tramos_paso = []
        for idx, t in enumerate(cadena):
            fid = t.get("id_od")
            if fid is not None:
                id_od_por_tramo[familia, paso_i, idx] = fid
            args = {k: v for k, v in t.items() if k in campos_tramo}
            if fid and fid in ret_flujo:
                args["ida_s"] = float(args["ida_s"]) + float(ret_flujo[fid])
            tramos_paso.append(Tramo(**args))
        cadenas[familia, paso_i] = tuple(tramos_paso)
    # Lo bruto y lo rectificado no comparten sitio ante los centros de OP-60 y OP-110.
    for paso, operacion in ((3, "OP-60"), (4, "OP-60"), (8, "OP-110"), (9, "OP-110")):
        cadenas["CIG", paso] = tuple(
            replace(
                t,
                origen=t.origen.replace("OP-60-110", operacion),
                destino=t.destino.replace("OP-60-110", operacion),
            )
            for t in cadenas["CIG", paso]
        )
    termico, *resto = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(termico, espera_destino_s=ENFRIAMIENTO_BASE_S), *resto)
    colas_horarias = dict(COLAS_ALM_ENT)
    if incluir_frontera_op_in:
        fronteras = _tramos_frontera_op_in(ret_flujo)
        for fam in ("CUL", "TAP", "CIG"):
            cadenas[fam, 0] = (fronteras[fam], *cadenas[fam, 0])
    else:
        colas_horarias = {(fam, 0, 0): val for (fam, _, _), val in colas_horarias.items()}
    plazas = dict(manut["ensayos"]["base"]["capacidad_piezas"])
    flota = flota_adoptada()
    for grupo, delta in (flota_extra or {}).items():
        flota[grupo] = flota.get(grupo, 0) + int(delta)
    _enlazar_cul01(
        cadenas,
        plazas,
        flota,
        parque,
        caso["intervalo_s"],
        completos=enlaces_cul01_completos,
        pool=enlaces_cul01_completos and flota_cul01_pool,
    )
    opciones_agv: dict = {}
    if modelo_agv_posiciones:
        if despacho_agv == "zonificada_al":
            al_total = flota.pop("Al")
            al_cul = al_total // 2
            al_tap = al_total - al_cul
            flota["Al_CUL"] = al_cul
            flota["Al_TAP"] = al_tap
            for (fam, paso_i), cadena in list(cadenas.items()):
                if fam in ("CUL", "TAP"):
                    sub = "Al_CUL" if fam == "CUL" else "Al_TAP"
                    cadenas[fam, paso_i] = tuple(
                        replace(t, grupo=sub) if t.grupo == "Al" else t for t in cadena
                    )
        grupos_pos = tuple(g for g in ("Al", "Al_CUL", "Al_TAP", "Fe") if g in flota)
        opciones_agv["matriz_vacio_flota_s"] = _matrices_vacio_agv(grupos_pos)
        if espera_max_despacho_s is not None:
            opciones_agv["espera_max_despacho_s"] = float(espera_max_despacho_s)
        pct = 0.10 if recarga_agv_pct is None else float(recarga_agv_pct)
        if pct > 0.0:
            opciones_agv["recarga_flota_pct"] = {g: pct for g in flota}
            opciones_agv["cargadores_flota"] = {g: n for g, n in CARGADORES.items() if g in flota}
    elif recarga_agv_pct:
        opciones_agv["recarga_flota_pct"] = {g: float(recarga_agv_pct) for g in flota}
    # Buffers finitos de la línea de culata. Los soportes van por máquina.
    plazas.update(
        {
            **PLAZAS_JUNTO_A_MAQUINA,
            **PLAZAS_TEMPLADAS,
            "CUL-01-CIERRES:salida": SOPORTES_LOCALES_CUL01 * parque["CUL-01-CIERRES"],
            "CUL-01-BRUTO:entrada": SOPORTES_LOCALES_CUL01 * parque["CUL-01-BRUTO"],
            "CUL-02:salida": plazas["CUL-03:salida"],
        }
    )

    q_tap = datos.load(ENCAJE_COMERCIAL, pointer="/retencion_q_tap")
    bastidores = retencion_q_tap_bastidores
    if bastidores is None:
        bastidores = q_tap["capacidad_bastidores"]

    traslado_lab_s = 0.0
    if agrupacion_traslado_lab > 1:
        reconc = datos.load(
            ENCAJE_INTRALOGISTICA,
            pointer="/operacion_tripulada_residual/reconciliacion_calidad_sup03",
        )
        muestras = sum(f["muestras_anuales_sup03"] for f in reconc["detalle_flujos_qs"])
        traslado_lab_s = round(
            reconc["horas_transporte_1_a_1_cota_superior"] * 3600.0 / muestras, 3
        )

    plan = datos.load(COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado")
    refuerzo = MANTENIMIENTOS[mantenimiento]
    # Horas de preventivo en turno que solo ocupan técnico; las de máquina van como paradas.
    preventivo_tecnico_h = plan["horas_lv_anuales"]
    paradas = ()
    if refuerzo["preventivo_trasladado"]:
        preventivo_tecnico_h = 0.0
    elif paradas_preventivo:
        preventivo_tecnico_h -= plan["horas_proceso_lv_anuales"]
        paradas = _paradas_preventivo(parque, instalado, plan)

    auditorias = _auditorias(rutas)
    # La primera pieza se comprueba en el puesto, con el tiempo de ensayo de su familia en CMM.
    ensayo_cmm = {
        f: a.equipo_s for (f, _), lista in auditorias.items() for a in lista if a.equipo == "CMM"
    }
    verificacion = {
        r: ensayo_cmm[f]
        for por_familia in (CON_HUSILLO, CON_AJUSTE)
        for f, recursos in por_familia.items()
        for r in recursos
    }

    dotacion = dict(diseno.DOTACION if dotacion is None else dotacion)
    # Con más o menos personas que máquinas, la zona se atiende en común.
    puestos_fijos = {
        g: recursos
        for g in diseno.ZONAS_PUESTO_FIJO
        if len(recursos := tuple(r for r in parque if grupos[r] == g)) == dotacion.get(g)
    }

    return (
        rutas,
        parque,
        3600.0 / (diseno.CADENCIA if cadencia is None else cadencia),
        {
            "dotacion": dotacion,
            "puestos_fijos": puestos_fijos,
            "fases": fases,
            "grupo_por_recurso": grupos,
            "desplazamientos": recorridos_enteros() if desplazamientos is None else desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": {**COLA_MAX, **(cola_max_extra or {})},
            "colas_horarias": colas_horarias,
            "tope_en_paso": {(f, 0): LLAMADAS_A_RECEPCION for f in rutas},
            "campanas": CAMPANAS,
            "espera_carga_max_s": {("CIG", 5): ESPERA_CESTA_S},
            "aperturas_s": aperturas(),
            "antelacion_cierre_s": ANTELACION_CIERRE_S,
            "verificacion_s": verificacion,
            "calentamiento_s": {r: CALENTAMIENTO_S for rs in CON_HUSILLO.values() for r in rs},
            "cuarentena_interrumpidos_s": dict.fromkeys(CICLO_NO_REANUDABLE, CUARENTENA_S),
            "respaldos": respaldos(parque),
            "auditorias": auditorias,
            "retencion_max": {
                **RETENCION_MAX_BASE,
                "TAP": int(bastidores) * int(q_tap["piezas_por_bastidor"]),
            },
            "agrupacion_traslado_lab": agrupacion_traslado_lab,
            "tiempo_traslado_grupo_lab_s": traslado_lab_s,
            "permitir_ultima_carga_parcial": True,
            "cobertura_mantenimiento": {
                "especialidades": {
                    "mec": 1,
                    "elec": 1,
                    "poli": 1 + refuerzo["tecnicos_adicionales"],
                },
                "reparto_mec": reparto_mec,
                "bloques_turno": BLOQUES_PREVENTIVO_TURNO,
                "preventivo_lv_h": preventivo_tecnico_h,
                "preventivo_hasta_h": float(HORAS_ANUALES),
                "semilla_mant": semilla + 91,
            },
            "paradas_fijadas": (*paradas, *paradas_extra),
            "retornos_calidad": tuple(
                RetornoCalidad(f, d, r, round(1 / retrabajo), CUARENTENA_S, extra, lote)
                for f, d, r, extra, lote in PUERTAS
                if retrabajo
            ),
            **opciones_agv,
            **opciones_motor,
        },
    )


def lavado_tapa_en_cul03(disponibilidad=None):
    """Parte de la tapa que lavan las cuatro CUL-03 con lo que les sobra al servir la culata.

    Una cámara alterna las dos cunas: lava tapas hasta que se llena la cola de culatas y vuelve.
    """
    recuento = datos.load(RECUENTO)
    puestos = {p["recurso"]: p for p in recuento["puestos"]}
    culata, tapa = puestos["lavadora_culata"], puestos["lavadora_tapa"]
    if disponibilidad is None:
        disponibilidad = recuento["disponibilidad_tecnica_maquina_vdi3423"]
    aspersion_s = datos.load(
        "data/fabricacion/soluciones-procesos-posteriores.json", pointer="/lavado/culata/tiempos_s"
    )["asperjado"]
    balance_tapa = datos.load("data/fabricacion/resultados/balance-tapa.json")
    lavado_s = next(
        o["desglose_s"]["lavado"]
        for o in balance_tapa["operaciones_finales_hipotesis"]
        if o["recurso"] == "lavadora_tapa"
    )
    # Las demás fases duran lo mismo en las dos lavadoras.
    tapa_s = (
        tapa["residencia_equivalente_s_pieza"]
        + (aspersion_s - lavado_s) / balance_tapa["respaldo_cul03_hipotesis"]["piezas_lote"]
    )
    culatas_h_camara = 3600 * disponibilidad / culata["residencia_equivalente_s_pieza"]
    camaras = culata["unidades_validadas_des"]
    bloque_h = COLA_CUL03 / (diseno.CADENCIA - (camaras - 1) * culatas_h_camara)
    sobrantes = (
        camaras * disponibilidad - diseno.CADENCIA * culata["residencia_equivalente_s_pieza"] / 3600
    )
    necesarias = diseno.CADENCIA * tapa_s / 3600
    return min(1.0, sobrantes * (1 - CAMBIO_CUNA_H / bloque_h) / necesarias)


def respaldos(parque, cambio_s=CAMBIO_RESPALDO_S) -> dict[str, tuple[float, float]]:
    """Máquinas únicas con respaldo: lo que tarda en entrar y la parte del flujo que cubre."""
    partes = {
        "torno_pistas_OP20": 1.0,
        "lavadora_tapa": lavado_tapa_en_cul03(DISPONIBILIDAD_MINIMA),
    }
    return {r: (cambio_s, parte) for r, parte in partes.items() if parque.get(r) == 1}


@cache
def _distancia_grafo_comercial():
    """Función de distancia sobre el grafo ortogonal del layout comercial elegido."""
    from calcular_encaje_espacial_iu import build_aisle_graph_and_distances

    layout = distribucion_elegida.cargar()["layout"]
    return build_aisle_graph_and_distances(layout)["distancia_fn"]


@cache
def _matrices_vacio_agv(grupos: tuple[str, ...]) -> dict[str, dict[tuple[str, str], float]]:
    """Matrices OD de aproximación vacía ``t_vacio(a, b)`` para las subflotas de nave Al y Fe."""
    import replantear_op_in as op_in
    from contrastar_manutencion_comercial_iu import marcha_agv_s

    dist_fn = _distancia_grafo_comercial()
    nodos_al = (
        op_in.OP_IN,
        "ALM-ENT",
        "REC-AL",
        "CUL-01-BRUTO",
        "CUL-01-CIERRES",
        "WIP-CUL-1",
        "CUL-02",
        "CUL-03",
        "CUL-04",
        "TAP-01",
        "WIP-TAP-1",
        "TAP-02",
        "TAP-03",
        "TAP-04",
        "ALM-PT",
    )
    nodos_fe = (
        op_in.OP_IN,
        "ALM-ENT",
        "OP-10",
        "WIP-CIG-1",
        "OP-20",
        "OP-30-50",
        "OP-60-110",
        "OP-70",
        "WIP-CIG-2A",
        "WIP-CIG-2B",
        "OP-90",
        "OP-100",
        "OP-120",
        "WIP-CIG-3",
        "OP-130",
        "OP-140",
        "ALM-PT",
    )

    def construir(nodos: tuple[str, ...]) -> dict[tuple[str, str], float]:
        matriz: dict[tuple[str, str], float] = {}
        for a in nodos:
            for b in nodos:
                if a == b:
                    matriz[a, b] = 0.0
                else:
                    d = float(dist_fn(a, b))
                    matriz[a, b] = marcha_agv_s(d) if d > 0.0 else 0.0
        return matriz

    m_al = construir(nodos_al)
    m_fe = construir(nodos_fe)
    return {g: (m_fe if g == "Fe" else m_al) for g in grupos}


def _tramos_frontera_op_in(ret_flujo: dict[str, float]) -> dict[str, Tramo]:
    """Misiones de frontera L-01 (Al) y L-03A (Fe) desde OP-IN hasta ALM-ENT."""
    import replantear_op_in as op_in
    from contrastar_manutencion_comercial_iu import (
        DEPOSITO_AGV_S,
        RECOGIDA_AGV_S,
        marcha_agv_s,
    )

    dist_fn = _distancia_grafo_comercial()
    entrada_llenos_s = 2.0 * marcha_agv_s(op_in.entrada_media_llenos_m())
    # L-01 (OP-IN -> REC-AL en matriz) y L-03A (OP-IN -> OP-10 en matriz) recorren TRUNK-DIV-W.
    d_l01 = float(dist_fn(op_in.OP_IN, "REC-AL"))
    d_l03a = float(dist_fn(op_in.OP_IN, "OP-10"))
    ida_l01 = marcha_agv_s(d_l01) + entrada_llenos_s + float(ret_flujo.get("L-01", 0.0))
    ida_l03a = marcha_agv_s(d_l03a) + entrada_llenos_s + float(ret_flujo.get("L-03A", 0.0))
    return {
        "CUL": Tramo(
            op_in.OP_IN,
            "ALM-ENT",
            "Al",
            12,
            ida_l01,
            marcha_agv_s(d_l01),
            RECOGIDA_AGV_S,
            DEPOSITO_AGV_S,
        ),
        "TAP": Tramo(
            op_in.OP_IN,
            "ALM-ENT",
            "Al",
            12,
            ida_l01,
            marcha_agv_s(d_l01),
            RECOGIDA_AGV_S,
            DEPOSITO_AGV_S,
        ),
        "CIG": Tramo(
            op_in.OP_IN,
            "ALM-ENT",
            "Fe",
            12,
            ida_l03a,
            marcha_agv_s(d_l03a),
            RECOGIDA_AGV_S,
            DEPOSITO_AGV_S,
        ),
    }


def aperturas() -> tuple[float, ...]:
    """Inicio de cada tramo de días abiertos seguidos, en el reloj productivo del año."""
    dias = [date.fromisoformat(iso) for iso in construir_calendario_anual_2025()["fechas_abiertas"]]
    return tuple(i * 86400.0 for i, dia in enumerate(dias) if not i or (dia - dias[i - 1]).days > 1)


def huella() -> str:
    """SHA-256 de la planta elegida: cambia con los datos o reglas que llegan a ``entradas()``."""
    return hashlib.sha256(repr(entradas()).encode("utf-8")).hexdigest()


def recorridos_enteros() -> dict:
    """Recorridos a pie de toda la planta, enteros y con las tres bahías de ``CUL-01`` separadas.

    La matriz guardada anda la mitad entre recursos y reúne ``CUL-01`` en ``centro_culata``.
    Aquí las distancias a cada bahía son Manhattan desde el encaje, sin factor 0,5, y dentro de
    una bahía se mantiene la diagonal de ``centro_culata``.
    """
    desplazamientos = datos.load(COBERTURA_TURNO, pointer="/desplazamientos")
    base = desplazamientos["distancias_entre_recursos_m"]
    centroides = _centroides_recorridos()
    diagonal = base["centro_culata"]["centro_culata"]
    recursos = [*(r for r in base if r != "centro_culata"), *ESTACIONES_CUL01]
    distancias = {}
    for a in recursos:
        fila = distancias[a] = {}
        for b in recursos:
            if a not in ESTACIONES_CUL01 and b not in ESTACIONES_CUL01:
                fila[b] = base[a][b] if a == b else 2 * base[a][b]
            elif a == b:
                fila[b] = diagonal
            else:
                (xa, ya), (xb, yb) = centroides[a], centroides[b]
                fila[b] = round(abs(xa - xb) + abs(ya - yb), 2)
    intra = dict(desplazamientos["tiempos_intra_celda_s"])
    intra.update(dict.fromkeys(ESTACIONES_CUL01, intra["centro_culata"]))
    return {
        **desplazamientos,
        "tiempos_intra_celda_s": intra,
        "distancias_entre_recursos_m": distancias,
    }


def _centroides_recorridos() -> dict[str, tuple[float, float]]:
    """Centroides reales desagregando ``centro_culata`` en sus tres bahías.

    Para cada bahía ``CUL-01-*`` pondera los bloques por área (equivalente al centroide
    exacto de las 8, 19 y 18 máquinas de 8x8 m en ``geometria_local_cul01.slots_meta``).
    """
    encaje = datos.load(ENCAJE_COMERCIAL)
    centroides = _extraer_centroides(encaje)
    elementos = distribucion_elegida.cargar(encaje)["layout"]["elementos"]
    for bahia in ESTACIONES_CUL01:
        bloques = [
            e for e in elementos if e.get("canonical_id") == bahia and not e["id"].endswith("-RES")
        ]
        if not bloques:
            raise ValueError(f"No se encontraron bloques para {bahia}")
        area = sum(e["ancho_m"] * e["alto_m"] for e in bloques)
        centroides[bahia] = (
            sum((e["x_m"] + e["ancho_m"] / 2.0) * e["ancho_m"] * e["alto_m"] for e in bloques)
            / area,
            sum((e["y_m"] + e["alto_m"] / 2.0) * e["ancho_m"] * e["alto_m"] for e in bloques)
            / area,
        )
    return centroides


def _paradas_preventivo(parque, instalado, plan):
    """Todas las horas de turno de cada máquina en paradas repartidas por el año.

    Cada bloque dura como los de los técnicos (horas de turno anuales / bloques del año). Las
    unidades de un recurso se desfasan entre sí por igual y ningún bloque pasa del fin de año ni
    cruza la pausa de agosto. Devuelve paradas aplazables en el formato del motor.
    """
    bloque_h = plan["horas_lv_anuales"] / (HORAS_ANUALES / 8 * BLOQUES_PREVENTIVO_TURNO)
    familias = [f for f in plan["familias"] if f["bloque"] == "proceso"]
    pausa_s = calendario_con_agosto()["pausa_calendario_s"]
    pausa_h = pausa_s[0] / 3600
    orden = [r for grupo in RECURSOS_PREVENTIVO for r in grupo]
    paradas = []
    for familia, recursos in zip(familias, RECURSOS_PREVENTIVO, strict=True):
        if sum(instalado[r] for r in recursos) != familia["unidades"]:
            raise ValueError(f"El parque no coincide con el plan preventivo: {familia['familia']}")
        horas = familia["horas_lv_por_unidad_anuales"]
        n = round(horas / bloque_h)
        intervalo, duracion = HORAS_ANUALES / n, horas / n
        for recurso in recursos:
            # Cada recurso empieza en un punto distinto para no apilar el parque.
            desfase = (orden.index(recurso) + 0.5) / len(orden)
            for unidad in range(parque[recurso]):
                fase = (unidad + desfase) / parque[recurso]
                for k in range(n):
                    inicio = k * intervalo + fase * (intervalo - duracion)
                    if inicio < pausa_h < inicio + duracion:
                        inicio = pausa_h - duracion
                    inicio_s = aplicar_pausa(inicio * 3600.0, pausa_s)
                    paradas.append((recurso, unidad, inicio_s, duracion * 3600.0, True))
    return tuple(paradas)


def _enlazar_cul01(cadenas, plazas, flota, parque, takt, *, completos, pool):
    """Añade los dos enlaces internos de CUL-01, solos o con sus traspasos a máquina.

    Con ``pool`` una flota común de la celda hace todos los tramos; sin ella, cada tramo
    tiene su propio medio.
    """
    encaje = distribucion_elegida.cargar()
    distancias = encaje["geometria_local_cul01"]["distancias_traspaso"]
    utilizacion = encaje["revalidacion_local_cul01"]["utilizacion_reparto_local_pct"]
    enlaces = distancias["L1_BRUTO_A"], distancias["L2_A_CIERRES"]
    if not pool:
        del flota["CUL01_CELDA"]
        flota.update((enlace["origen"], 1) for enlace in enlaces)

    def tramo_local(origen, destino, medio, recogida, deposito):
        ciclo = utilizacion[medio] / 100.0 * PIEZAS_CUNA * takt
        ida = max(2.0, ciclo - recogida - deposito) / 2.0
        if pool:
            medio = "CUL01_CELDA"
        else:
            flota[medio] = 1
        return Tramo(origen, destino, medio, PIEZAS_CUNA, ida, ida, recogida, deposito)

    if completos:
        plazas.update(
            (f"{maquina}:{lado}", SOPORTES_LOCALES_CUL01 * parque[maquina])
            for maquina, lado in (
                ("CUL-01-BRUTO", "salida"),
                ("CUL-01-A", "entrada"),
                ("CUL-01-A", "salida"),
                ("CUL-01-CIERRES", "entrada"),
            )
        )
    for paso, previa, siguiente, enlace, (recogida, entrega), retorno in zip(
        (2, 3),
        ("BRUTO", "A"),
        ("A", "CIERRES"),
        enlaces,
        *_tiempos_enlace_desde_distancias(distancias),
        strict=True,
    ):
        origen, destino = enlace["origen"], enlace["destino"]
        plazas.update(dict.fromkeys((origen, destino), PLAZAS_EXTREMO * PIEZAS_CUNA))
        cadena = (
            Tramo(
                origen,
                destino,
                "CUL01_CELDA" if pool else origen,
                PIEZAS_CUNA,
                entrega - recogida,
                math.fsum(retorno),
                recogida,
                0.0,
            ),
        )
        if completos:
            acopio = f"CUL-{previa}_a_{origen}"
            reparto = f"{destino}_a_CUL-{siguiente}"
            cadena = (
                tramo_local(f"CUL-01-{previa}:salida", origen, acopio, 60.0, 15.0),
                *cadena,
                tramo_local(destino, f"CUL-01-{siguiente}:entrada", reparto, 15.0, 60.0),
            )
        cadenas["CUL", paso] = cadena


def _auditorias(rutas):
    """Lee las auditorías de SUP-03 que siguen a cada paso de la ruta."""
    laboratorio = datos.load(METODO_SUP03, pointer="/laboratorio_sup03")
    margen = 1 + laboratorio["carga_humana_total"]["margen_blancos_arranques_calibracion_pct"] / 100
    auditorias = defaultdict(list)
    for fila in laboratorio["auditorias"]:
        familia = fila["familia"]
        origen = fila["operacion_origen"].split("/")[-1]
        paso = next(
            i + 1
            for i, p in enumerate(rutas[familia])
            if any(s.id == origen for s in p.suboperaciones)
        )
        cada = re.search(r"(?:cada|de) (\d[\d.]*)", fila["frecuencia"])[1]
        auditorias[familia, paso].append(
            Auditoria(
                fila["equipo"],
                int(cada.replace(".", "")),
                fila["ocupacion_equipo_s_muestra"],
                fila["atencion_humana_s_muestra"] * margen,
            )
        )
    return dict(auditorias)
