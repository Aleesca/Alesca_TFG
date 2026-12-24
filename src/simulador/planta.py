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
from dataclasses import replace

import almacen_datos as datos
import distribucion_elegida
import reparto as diseno
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from programacion_turnos import calendario_con_agosto
from simulacion_determinista import simulacion_determinista as det
from simulador.motor import Auditoria, RetornoCalidad, Tramo, aplicar_pausa
from simular_cobertura_turno import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    HORAS_ANUALES,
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
    "centro_taladrado_OP60_110": 12,
}
# Refuerzo de mantenimiento: polivalentes añadidos por turno y si el preventivo
# de turno se traslada a los días sin producción.
MANTENIMIENTOS = {
    "cov3": {"tecnicos_adicionales": 0, "preventivo_trasladado": False},
    "cov3_vent": {"tecnicos_adicionales": 0, "preventivo_trasladado": True},
    "cov4": {"tecnicos_adicionales": 1, "preventivo_trasladado": False},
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
# Una puerta de calidad por familia, como (detección, destino) en índices de su ruta, coherente
# con ``docs/rutas-fabricacion.md``:
# - TAP (3 -> 2): PC-TAP-3 devuelve rebaba/defecto leve a TAP-02 (PC-TAP-2 sobre TAP-01 es
#   solo primera pieza tras reajuste, no una tasa continua de 0,5-2 %, por lo que TAP-01 no
#   se carga).
# - CIG (7 -> 6): PC-CIG-6 devuelve tras OP-90 a una segunda pasada en OP-90.
# - CUL (5 -> 4): sin lazo formal en ruta, sigue por analogía a TAP (tras CUL-02 vuelve a él).
PUERTAS = {"CUL": (5, 4), "TAP": (3, 2), "CIG": (7, 6)}
CUARENTENA_S = 1800.0
# Solo prolonga la cuarentena antes del reingreso (40 s = ciclo orientativo 35-45 s de OP-95
# condicional fuera del parque base); la carga de máquina y operario la pone la segunda pasada.
EXTRA_S = {"CIG": 40.0}
# Cola de ALM-ENT ante la primera máquina de cada familia, con máximo horario. La entrada de
# TAP-01 no tiene plazas en el modelo: lo que espera ante ella sigue en ALM-ENT.
COLAS_ALM_ENT = {("CUL", 1, 1): None, ("TAP", 1, 1): "centro_tapa", ("CIG", 1, 1): None}


def rutas_dedicadas(caso: dict) -> dict[str, tuple]:
    """Construye las rutas con bahías dedicadas en CUL-01 y TAP-01 E1 (ATC)."""
    rutas = dict(caso["rutas"])
    cul_ruta = list(rutas["CUL"])
    cul_ruta[1] = replace(cul_ruta[1], recurso="CUL-01-BRUTO")
    cul_ruta[2] = replace(cul_ruta[2], recurso="CUL-01-A")
    cul_ruta[3] = replace(cul_ruta[3], recurso="CUL-01-CIERRES")
    rutas["CUL"] = tuple(cul_ruta)

    tapa = datos.load(det.TAP)
    esc_e1 = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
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
    instalado = parque_instalado(caso)
    parque = dict(instalado)
    for recurso, unidades in (parque_extra or {}).items():
        parque[recurso] = parque.get(recurso, 0) + unidades
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos.update(recepcion="recepcion_comun", lavadora_culata="lavado_culata")
    grupos.update(diseno.ZONA_POR_RECURSO)
    grupos.update(zonas or {})

    manut = datos.load(CONTRASTE_MANUT, pointer=f"/layouts/{distribucion_elegida.identificador()}")
    cadenas = {}
    for clave, cadena in manut["cadenas"].items():
        familia, paso = clave.split("/")
        cadenas[familia, int(paso)] = tuple(
            Tramo(**{k: v for k, v in t.items() if k not in {"id_od", "distancia_ida_m"}})
            for t in cadena
        )
    termico, *resto = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(termico, espera_destino_s=ENFRIAMIENTO_BASE_S), *resto)
    plazas = dict(manut["ensayos"]["base"]["capacidad_piezas"])
    flota = flota_adoptada()
    _enlazar_cul01(
        cadenas,
        plazas,
        flota,
        parque,
        caso["intervalo_s"],
        completos=enlaces_cul01_completos,
        pool=enlaces_cul01_completos and flota_cul01_pool,
    )
    # Buffers finitos de la línea de culata. Los soportes van por máquina.
    plazas.update(
        {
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

    return (
        rutas,
        parque,
        3600.0 / (diseno.CADENCIA if cadencia is None else cadencia),
        {
            "dotacion": dict(diseno.DOTACION if dotacion is None else dotacion),
            "fases": adaptar_fases(leer_catalogo(), rutas),
            "grupo_por_recurso": grupos,
            "desplazamientos": recorridos_enteros() if desplazamientos is None else desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": {**COLA_MAX, **(cola_max_extra or {})},
            "colas_horarias": COLAS_ALM_ENT,
            "auditorias": _auditorias(rutas),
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
                "preventivo_hasta_h": HORAS_ANUALES,
                "semilla_mant": semilla + 91,
            },
            "paradas_fijadas": (*paradas, *paradas_extra),
            "retornos_calidad": tuple(
                RetornoCalidad(f, d, r, round(1 / retrabajo), CUARENTENA_S, EXTRA_S.get(f, 0.0))
                for f, (d, r) in PUERTAS.items()
                if retrabajo
            ),
            **opciones_motor,
        },
    )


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
            e
            for e in elementos
            if e.get("canonical_id") == bahia and not e["id"].endswith("-RES")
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
    margen = (
        1
        + laboratorio["carga_humana_total"]["margen_blancos_arranques_calibracion_pct"]
        / 100
    )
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
