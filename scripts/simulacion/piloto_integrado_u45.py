"""Piloto DES de U-45-COM con turnos, manutención y liberación de auditorías."""

from __future__ import annotations

import argparse
import json
import math
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, replace
from functools import partial
from itertools import pairwise

import numpy as np

import almacen_datos as datos
import modelo_rechazo_produccion as rechazo
from catalogar_fases_atencion import leer_catalogo
from contrastar_continuidad_fabricacion import _recuperacion
from contrastar_disponibilidad_estocastica import (
    ESCENARIOS_DISPONIBILIDAD,
    HORAS_ANUALES,
    _politica_u45_disponibilidad,
    parques_comerciales_dedicados,
    rutas_comerciales_dedicadas,
)
from contrastar_fases_atencion import adaptar_fases
from contrastar_manutencion_comercial_iu import (
    ENFRIAMIENTO_BASE_S,
    TOLERANCIA_BANDA_PIEZAS,
)
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import MAX_EVENTOS, MAX_PIEZAS, MAX_REPLICAS
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.resultados import estimar
from simulador.motor import (
    Auditoria,
    FalloExplicito,
    Politica,
    RetornoCalidad,
    Tramo,
    aplicar_pausa,
    simular,
)
from simular_cobertura_turno_u45 import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    METODO_SUP03,
    SOLAPE_RELEVO_S,
    TURNO_S,
    VELOCIDAD_PEATON_M_S,
)
from simular_cobertura_turno_u45 import (
    DESTINO as COBERTURA_TURNO,
)
from simular_reparto_local_culata import (
    PIEZAS_CUNA,
    PLAZAS_EXTREMO,
    _tiempos_enlace_desde_distancias,
)

SEMILLA = 20261130
CASOS_ALEATORIOS = ESCENARIOS_DISPONIBILIDAD[1:3]
BLOQUE = 180
CICLO_H = 21 * 8
CIERRE_AGOSTO_H = 21 * 24
HORAS_RETORNO = 24
MUESTRA_DESTRUCTIVA_CIG_CADA = 1000
LOTE_LIBERACION = {"CUL": 20, "TAP": 4, "CIG": 20}
COLA_MAX_ABIERTAS = {
    "lavadora_culata": 12,
    "banco_tapa": 12,
    "centro_taladrado_OP60_110": 12,
}


ROL_TECNICO = {
    "mant_mecanico": "mec",
    "mant_electrico_cnc": "elec",
    "mant_polivalente": "poli",
}
# Nodos cuya ocupación se mide aunque no tengan capacidad limitada.
NODOS_CULATA = {"CUL-01-BRUTO:entrada", "CUL-01-CIERRES:salida", "CUL-02:salida"}
DESTINO_PILOTO = "data/fabricacion/resultados/piloto-integrado-u45.json"
ENCAJE_INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
RETENCION_MAX_BASE = {"CUL": 63, "TAP": 72, "CIG": 62}
SOPORTES_LOCALES_CUL01 = 2


# Caso comercial completo de U-45 para las opciones de ``_entradas``.
CASO_U45 = {
    "lavado_dedicado": True,
    "enlaces_cul01_completos": True,
    "flota_cul01_pool": True,
    "con_retencion_max": True,
    "agrupacion_traslado_lab": 4,
    "permitir_ultima_carga_parcial": True,
}


# Cola de ALM-ENT ante la primera máquina de cada familia, con máximo horario. La entrada de
# TAP-01 no tiene plazas en el modelo: lo que espera ante ella sigue en ALM-ENT.
COLAS_ALM_ENT = {("CUL", 1, 1): None, ("TAP", 1, 1): "centro_tapa", ("CIG", 1, 1): None}


def _entradas(
    *,
    lavado_dedicado=False,
    enlaces_cul01_completos=False,
    flota_cul01_pool=False,
    con_retencion_max=False,
    retencion_q_tap_bastidores=None,
    cola_max_extra=None,
    plazas_extra=None,
    agrupacion_traslado_lab=1,
    sin_desplazamientos=False,
    parque_extra=None,
    dotacion_extra=None,
    **opciones_motor,
):
    """Carga el caso comercial; ``opciones_motor`` se añade tal cual a las del caso."""
    caso = det.construir_referencia()
    rutas = rutas_comerciales_dedicadas(caso)
    parque = dict(parques_comerciales_dedicados(caso)["U45_COM"])
    for recurso, unidades in (parque_extra or {}).items():
        parque[recurso] = parque.get(recurso, 0) + unidades
    id_perfil = datos.load(
        COBERTURA_TURNO,
        pointer="/resumen_plantilla_turno/perfil_operativo_recomendado/id",
    )
    dotacion = dict(
        datos.load(
            COBERTURA_TURNO,
            pointer=f"/simulaciones_directos/{id_perfil}/dotacion_por_grupo",
        )
    )
    for grupo, personas in (dotacion_extra or {}).items():
        dotacion[grupo] = dotacion.get(grupo, 0) + personas
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos["recepcion"] = "recepcion_comun"
    if lavado_dedicado:
        # Dos personas de la misma dotación cubren el lavado. El parque y las plazas no cambian.
        dotacion["CUL"] -= 2
        dotacion["lavado_culata"] = 2
        grupos["lavadora_culata"] = "lavado_culata"

    manut = datos.load(CONTRASTE_MANUT, pointer="/layouts/U-45")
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
    flota = dict(manut["flota_base_85"])
    _enlazar_cul01(
        cadenas,
        plazas,
        flota,
        parque,
        caso["intervalo_s"],
        completos=enlaces_cul01_completos,
        pool=enlaces_cul01_completos and flota_cul01_pool,
    )
    plazas.update(plazas_extra or {})

    desplazamientos = dict(datos.load(COBERTURA_TURNO, pointer="/desplazamientos_u45"))
    if sin_desplazamientos:
        desplazamientos["tiempos_intra_celda_s"] = dict.fromkeys(
            desplazamientos["tiempos_intra_celda_s"], 0.0
        )
        desplazamientos["distancias_entre_recursos_m"] = {
            r: dict.fromkeys(d, 0.0)
            for r, d in desplazamientos["distancias_entre_recursos_m"].items()
        }

    retencion_max = None
    if con_retencion_max or retencion_q_tap_bastidores is not None:
        q_tap = datos.load(ENCAJE_COMERCIAL, pointer="/retencion_q_tap")
        bastidores = retencion_q_tap_bastidores
        if bastidores is None:
            bastidores = q_tap["capacidad_bastidores"]
        retencion_max = {
            **RETENCION_MAX_BASE,
            "TAP": int(bastidores) * int(q_tap["piezas_por_bastidor"]),
        }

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

    return (
        rutas,
        parque,
        caso["intervalo_s"],
        {
            "dotacion": dotacion,
            "fases": adaptar_fases(leer_catalogo(), rutas),
            "grupo_por_recurso": grupos,
            "desplazamientos": desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": {**COLA_MAX_ABIERTAS, **(cola_max_extra or {})},
            "colas_horarias": COLAS_ALM_ENT,
            "auditorias": _auditorias(rutas),
            "retencion_max": retencion_max,
            "agrupacion_traslado_lab": agrupacion_traslado_lab,
            "tiempo_traslado_grupo_lab_s": traslado_lab_s,
            **opciones_motor,
        },
    )


def _enlazar_cul01(cadenas, plazas, flota, parque, takt, *, completos, pool):
    """Añade los dos enlaces internos de CUL-01, solos o con sus traspasos a máquina.

    Con ``pool`` una flota común de la celda hace todos los tramos; sin ella, cada tramo
    tiene su propio medio.
    """
    encaje = datos.load(ENCAJE_COMERCIAL, pointer="/layouts/U-45")
    distancias = encaje["geometria_local_cul01"]["distancias_traspaso"]
    utilizacion = encaje["revalidacion_local_cul01"]["utilizacion_reparto_local_pct"]
    enlaces = distancias["L1_BRUTO_A"], distancias["L2_A_CIERRES"]
    if pool:
        flota["CUL01_CELDA"] = 6
    else:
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


def _flujos_crn(rutas, parque, rng):
    """Deriva un flujo CRN por (familia, recurso) y otro por (recurso, unidad)."""
    if rng is None:
        return None, None
    claves = (
        sorted({(f, p.recurso) for f, ruta in rutas.items() for p in ruta}),
        sorted((r, i) for r, unidades in parque.items() for i in range(unidades)),
    )
    return tuple(
        {
            clave: np.random.default_rng(hijo)
            for clave, hijo in zip(
                grupo, flujo.bit_generator.seed_seq.spawn(len(grupo)), strict=True
            )
        }
        for grupo, flujo in zip(claves, rng[:2], strict=True)
    )


def _inicio_regimen(horas, horas_llegadas):
    """Hora de inicio del último ciclo semanal completo de cortes, tras dos turnos de arranque."""
    ultimo = max(h for h in horas if h <= horas_llegadas + 1e-9)
    return 16 + max(0, (ultimo - 160) // CICLO_H) * CICLO_H


def _horas(segundos, decimales=3):
    """Pasa a horas redondeadas un tiempo o cada valor de un diccionario de tiempos."""
    if isinstance(segundos, dict):
        return {k: _horas(v, decimales) for k, v in segundos.items()}
    return round(segundos / 3600.0, decimales)


def _media(valores):
    """Media de una lista, cero si está vacía."""
    return sum(valores) / len(valores) if valores else 0.0


def _resumen_regimen_ventana(instantaneas, horas_llegadas, parque, opciones, horas_caminata):
    """Resume horas y utilización reales en la ventana de régimen para alimentar costes (Bloque 7)."""
    cortes_turno = [
        s
        for s in instantaneas
        if math.isclose(s.instante_s / TURNO_S, round(s.instante_s / TURNO_S), abs_tol=1e-6)
    ]
    por_hora = {round(s.instante_s / 3600): s for s in cortes_turno}
    if not por_hora:
        return None
    inicio_h = _inicio_regimen(por_hora, horas_llegadas)
    fin_h = inicio_h + 144
    if inicio_h in por_hora and fin_h in por_hora:
        s_ini, s_fin = por_hora[inicio_h], por_hora[fin_h]
    else:
        if len(cortes_turno) >= 3:
            n_turnos = max(2, ((len(cortes_turno) - 3) // 2) * 2)
            s_ini, s_fin = cortes_turno[-(n_turnos + 1)], cortes_turno[-1]
        else:
            s_ini, s_fin = instantaneas[0], instantaneas[-1]
        inicio_h, fin_h = s_ini.instante_s / 3600, s_fin.instante_s / 3600
    dur_s = s_fin.instante_s - s_ini.instante_s
    dur_h = dur_s / 3600.0
    if dur_h <= 0:
        return None

    def en_ventana(campo, recurso):
        return getattr(s_fin, campo).get(recurso, 0.0) - getattr(s_ini, campo).get(
            recurso, 0.0
        )

    dotacion = opciones["dotacion"]
    por_grupo = {
        g: {"dotacion": n, "horas_reserva_manual_h": 0.0, "horas_espera_h": 0.0}
        for g, n in dotacion.items()
    }
    totales = Counter()
    por_recurso = {}
    for rec, uds in parque.items():
        tiempos = {
            "proceso": en_ventana("proceso_s", rec),
            "preparacion": en_ventana("preparacion_s", rec),
            "bloqueo": en_ventana("bloqueo_s", rec),
            "reparacion": en_ventana("reparacion_por_recurso_s", rec),
            "espera_mantenimiento": en_ventana("espera_mantenimiento_por_recurso_s", rec),
        }
        for nombre, segundos in tiempos.items():
            totales[nombre] += segundos
        grupo = por_grupo[opciones["grupo_por_recurso"][rec]]
        grupo["horas_reserva_manual_h"] += en_ventana("reserva_personal_s", rec) / 3600.0
        grupo["horas_espera_h"] += en_ventana("espera_personal_s", rec) / 3600.0
        trabajo = tiempos["proceso"] + tiempos["preparacion"]
        averia = tiempos["reparacion"] + tiempos["espera_mantenimiento"]
        por_recurso[rec] = {
            "unidades": uds,
            "horas_trabajo_h": _horas(trabajo),
            "horas_bloqueo_h": _horas(tiempos["bloqueo"]),
            "horas_reparacion_h": _horas(tiempos["reparacion"]),
            "horas_espera_mant_h": _horas(tiempos["espera_mantenimiento"]),
            "utilizacion_reloj_pct": round(100.0 * trabajo / (uds * dur_s), 2),
            "disponibilidad_vdi3423_pct": round(100.0 * trabajo / (trabajo + averia), 3)
            if trabajo + averia > 0
            else 100.0,
        }

    for d in por_grupo.values():
        d["horas_reserva_manual_h"] = round(d["horas_reserva_manual_h"], 3)
        d["horas_espera_h"] = round(d["horas_espera_h"], 3)
        d["utilizacion_manual_sobre_turno_pct"] = round(
            100.0 * d["horas_reserva_manual_h"] / (d["dotacion"] * dur_h), 2
        )

    directos = sum(dotacion.values())
    manual_h = sum(d["horas_reserva_manual_h"] for d in por_grupo.values())
    marcha_h = horas_caminata * (dur_h / max(1e-9, horas_llegadas))
    return {
        "ventana_inicio_h": round(inicio_h, 3),
        "ventana_fin_h": round(fin_h, 3),
        "duracion_h": round(dur_h, 3),
        "salidas_ventana": {
            f: s_fin.terminadas_por_familia[f] - s_ini.terminadas_por_familia[f]
            for f in det.FAMILIAS
        },
        "maquinas": {
            **{f"{nombre}_total_h": _horas(s) for nombre, s in totales.items()},
            "fallos_total": sum(en_ventana("fallos_por_recurso", rec) for rec in parque),
            "por_recurso": por_recurso,
        },
        "personal": {
            "directos_por_turno": directos,
            "horas_reserva_manual_h_persona": round(manual_h, 3),
            "horas_espera_h_persona": round(
                sum(d["horas_espera_h"] for d in por_grupo.values()), 3
            ),
            "horas_desplazamiento_est_h_persona": round(marcha_h, 3),
            "utilizacion_manual_directos_pct": round(
                100.0 * manual_h / (directos * dur_h), 2
            ),
            "utilizacion_con_desplazamiento_pct": round(
                100.0 * (manual_h + marcha_h) / (directos * dur_h), 2
            ),
            "por_grupo": por_grupo,
        },
    }


def _opciones_motor(
    rutas,
    parque,
    *,
    desplazamientos,
    cobertura_mantenimiento=None,
    bajas_turnos=(),
    rng_lab=None,
    **opciones,
):
    """Traduce a las opciones del motor los recorridos, el mantenimiento y las bajas del caso."""
    distancias = desplazamientos.get("distancias_entre_recursos_m", {})
    intra = desplazamientos.get("tiempos_intra_celda_s", {})

    def zona(nombre):
        """Las estaciones de CUL-01 comparten zona si los recorridos no las separan."""
        if nombre not in distancias and nombre.startswith("CUL-01-"):
            return "centro_culata"
        return nombre

    def viaje(origen, destino):
        a, b = zona(origen), zona(destino)
        if origen == destino:
            comun = "centro_culata" if destino.startswith("CUL-01-") else b
            return intra.get(b, intra.get(comun, 0.0))
        return distancias.get(a, {}).get(b, 0.0) / VELOCIDAD_PEATON_M_S

    traducidas = {
        **opciones,
        "turno_s": TURNO_S,
        "solape_relevo_s": SOLAPE_RELEVO_S,
        "nodos_medidos": NODOS_CULATA,
        "registrar_traza": False,
        "tiempos_a_pie_s": {(a, b): viaje(a, b) for a in parque for b in parque},
        "bajas_turnos": [
            {ROL_TECNICO.get(g, g): n for g, n in t["bajas_con_polivalencia"].items()}
            for t in bajas_turnos
        ],
        "rng_lab": rng_lab or np.random.default_rng(SEMILLA + 77),
    }
    cobertura = cobertura_mantenimiento or {}
    traducidas["desplazamiento_mantenedor_s"] = (
        0.0
        if cobertura.get("incluir_desp_en_mttr")
        else desplazamientos.get("tiempo_desplazamiento_mantenedor_ida_vuelta_s", 0.0)
    )
    if not cobertura:
        return traducidas
    preventivo_s = cobertura.get("preventivo_lv_h", 0.0) * 3600.0
    bloques = cobertura.get("bloques_turno", 4) if preventivo_s > 0 else 0
    turnos = cobertura.get("horas_anuales", HORAS_ANUALES) / 8.0
    hasta_h, fin = cobertura.get("preventivo_hasta_h"), opciones["ventana"][1]
    if hasta_h is not None:
        fin = aplicar_pausa(hasta_h * 3600.0, opciones.get("pausa_calendario"))
    return {
        **traducidas,
        "tecnicos": cobertura.get("especialidades", {}),
        "reparto_mecanico": cobertura.get("reparto_mec", 0.70),
        "rng_mantenimiento": np.random.default_rng(
            cobertura.get("semilla_mant", SEMILLA + 91)
        ),
        "preventivo": (bloques, preventivo_s / (turnos * bloques) if bloques else 0.0, fin),
    }


def _correr(
    entradas,
    piezas,
    politica,
    rng=None,
    *,
    comprobar=False,
    corte_eval_s=None,
    interrupcion_suministro=None,
    pausa_calendario=None,
    limite_eventos=None,
):
    """Ejecuta una trayectoria, verifica su balance y resume las ventanas."""
    rutas, parque, takt, opciones = entradas
    if not isinstance(piezas, dict):
        piezas = dict.fromkeys(det.FAMILIAS, piezas)
    piezas = {f: int(piezas[f]) for f in det.FAMILIAS}
    max_piezas = max(piezas.values())
    fin_llegadas = max_piezas * takt
    if interrupcion_suministro:
        fin_llegadas += max(
            sum(dur for _, dur, desplaza in cortes if desplaza)
            for cortes in interrupcion_suministro.values()
        )
    fin_llegadas = aplicar_pausa(fin_llegadas, pausa_calendario)
    corte_s = fin_llegadas if corte_eval_s is None else float(corte_eval_s)
    fin = max(fin_llegadas, corte_s)
    paso_bloque = max(1, max_piezas // 400 // BLOQUE) * BLOQUE
    bloques = {0, *piezas.values(), *range(paso_bloque, max_piezas, paso_bloque)}
    cortes_s = sorted(
        {
            *(aplicar_pausa(i * takt, pausa_calendario) for i in bloques),
            *(i * TURNO_S for i in range(1, math.floor(fin / TURNO_S) + 1)),
            *(pausa_calendario or ()),
            fin_llegadas,
            corte_s,
        }
    )
    cortes_s = [t for t in cortes_s if t <= fin + 1e-9]
    rng_ciclos, rng_fallos = rng[:2] if rng else (None, None)
    rng_ciclos_por_clave, rng_fallos_por_unidad = _flujos_crn(rutas, parque, rng)
    if limite_eventos is None:
        limite_eventos = max(MAX_EVENTOS, 120 * sum(piezas.values()))
    opciones_motor = _opciones_motor(
        rutas,
        parque,
        ventana=(0, corte_s),
        cortes_s=cortes_s,
        conservar_intervalos=False,
        rng_ciclos=rng_ciclos,
        rng_fallos=rng_fallos,
        rng_ciclos_por_clave=rng_ciclos_por_clave,
        rng_fallos_por_unidad=rng_fallos_por_unidad,
        interrupcion_suministro=interrupcion_suministro,
        pausa_calendario=pausa_calendario,
        **opciones,
    )
    res = simular(
        rutas,
        parque,
        [det.Llegadas(f, piezas[f], takt) for f in det.FAMILIAS],
        politica=politica,
        comprobar=comprobar,
        limite_eventos=int(limite_eventos),
        **opciones_motor,
    )
    pendiente = {
        **res.pendiente,
        "plazas": sum(res.manutencion["ocupacion_final"].values()),
        "tope de fallos": res.tope_fallos_alcanzado,
    }
    if any(pendiente.values()):
        raise RuntimeError(
            "La corrida no vació el sistema o alcanzó un tope: "
            f"{ {k: v for k, v in pendiente.items() if v} }. Terminadas: {res.terminadas}."
        )
    fines = {
        f: sorted(fin_p for _, _, fin_p in res.salidas_piezas[f]) for f in det.FAMILIAS
    }
    if any(len(fines[f]) != n for f, n in piezas.items()):
        raise RuntimeError("El vaciado no liberó todos los identificadores por familia")

    def instantanea(instante):
        return next(s for s in res.instantaneas_cortes if abs(s.instante_s - instante) <= 1e-6)

    corte_fin = next(
        s for s in reversed(res.instantaneas_cortes) if abs(s.instante_s - corte_s) <= 1e-6
    )
    if corte_s >= fin_llegadas - 1e-6 and corte_fin.entradas_por_familia != piezas:
        raise RuntimeError("El último corte no contiene todas las entradas")
    series = [
        {
            "hora": s.instante_s / 3600,
            "entradas": s.entradas_por_familia,
            "salidas": s.terminadas_por_familia,
            "wip": s.wip_por_familia,
            "fallos": s.fallos,
            "espera_mantenimiento_s": s.espera_mantenimiento_s,
            "colas": s.colas,
        }
        for s in res.instantaneas_cortes
    ]
    for a, b in pairwise(series):
        for f in det.FAMILIAS:
            if b["wip"][f] - a["wip"][f] != (
                b["entradas"][f] - a["entradas"][f] - b["salidas"][f] + a["salidas"][f]
            ):
                raise RuntimeError(
                    "No se concilian entradas, WIP y salidas entre cortes"
                )
    subida = {
        f: {
            "primera_salida_h": fines[f][0] / 3600,
            "salidas_24h": sum(t < HORAS_RETORNO * 3600 for t in fines[f]),
            "salidas_vaciado": n - corte_fin.terminadas_por_familia[f],
            "vaciado_desde_corte_h": max(
                0.0, fines[f][-1] - aplicar_pausa(n * takt, pausa_calendario)
            )
            / 3600,
        }
        for f, n in piezas.items()
    }
    manutencion = dict(res.manutencion)
    manutencion["tramos"] = {
        "/".join(map(str, k)): v for k, v in manutencion["tramos"].items()
    }
    regimen = _resumen_regimen_ventana(
        res.instantaneas_cortes,
        fin_llegadas / 3600,
        parque,
        opciones,
        res.caminata_s / 3600,
    )
    if regimen is not None:
        regimen["manutencion_flota_utilizacion_pct"] = {
            g: None if u is None else round(100.0 * u, 2)
            for g, u in manutencion["flota_utilizacion"].items()
        }
    cola_eval = corte_fin.colas
    agosto = None
    if pausa_calendario is not None:
        cierre, reapertura = pausa_calendario
        al_cierre, al_reabrir = map(instantanea, pausa_calendario)
        vaciado = res.fin_vaciado_pausa_s
        agosto = {
            "cierre_agosto_h": _horas(cierre),
            "reapertura_agosto_h": _horas(reapertura),
            "horas_cierre": _horas(reapertura - cierre),
            "entradas_pre_agosto": al_cierre.entradas_por_familia,
            "salidas_al_cierre_agosto": al_cierre.terminadas_por_familia,
            "wip_al_cierre_agosto": al_cierre.wip_por_familia,
            "wip_etapas_al_cierre_agosto": al_cierre.colas["wip_etapas"],
            "wip_al_reabrir_agosto": al_reabrir.wip_por_familia,
            "duracion_vaciado_agosto_h": (
                None if vaciado is None else _horas(vaciado - cierre, 4)
            ),
        }
    ultima_salida_s = max(t[-1] for t in fines.values())
    fin_vaciado_s = res.fin_vaciado_s
    resumen = {
        "regimen_pausas": "cobertura_continua",
        "paradas_fijadas_hechas": res.paradas_hechas,
        "horas_llegadas": fin_llegadas / 3600,
        "hora_corte_evaluacion": corte_s / 3600,
        "entradas_por_familia": corte_fin.entradas_por_familia,
        "salidas_al_corte": corte_fin.terminadas_por_familia,
        "conformes_al_corte": {
            f: n - res.desechadas_al_corte[f]
            for f, n in corte_fin.terminadas_por_familia.items()
        },
        "wip_al_corte": corte_fin.wip_por_familia,
        "wip_etapas_al_corte": cola_eval["wip_etapas"],
        "transicion_agosto": agosto,
        "retenidas_al_corte": cola_eval["retenidas"],
        "mantenimiento_detalle": {
            "preventivo_ejecutado_h": _horas(res.preventivo_ejecutado_s),
            "fallos_por_especialidad": res.fallos_por_especialidad,
            "espera_mant_por_especialidad_h": _horas(res.espera_mant_por_especialidad_s),
            "reparacion_por_recurso_h": _horas(res.reparacion_por_recurso_s),
            "espera_mant_por_recurso_h": _horas(res.espera_mantenimiento_por_recurso_s),
            "fallos_por_recurso": res.fallos_por_recurso,
            "bloqueo_por_recurso_h": _horas(corte_fin.bloqueo_s),
            "espera_personal_por_recurso_h": _horas(corte_fin.espera_personal_s),
        },
        "salidas_tras_vaciado": res.terminadas,
        "relevos_durante_llegadas": cola_eval["relevos"],
        "horas_hasta_ultima_salida": ultima_salida_s / 3600,
        "horas_hasta_vaciado_operativo": (
            ultima_salida_s if fin_vaciado_s is None else fin_vaciado_s
        )
        / 3600,
        "arranque_y_vaciado": subida,
        "fallos_antes_corte": corte_fin.fallos,
        "fallos_incluido_vaciado": res.fallos,
        "reparaciones_finalizadas_h": [t / 3600 for t in res.fines_reparacion_s],
        "espera_mantenimiento_total_h": res.espera_mantenimiento_s / 3600,
        "espera_personal_h": sum(res.espera_personal_s.values()) / 3600,
        "desplazamientos_personal_h": res.caminata_s / 3600,
        # Trayectoria completa, vaciado incluido.
        "personal_por_grupo": {
            g: {
                "dotacion": n,
                "manual_h": sum(
                    t
                    for r, t in res.reserva_personal_s.items()
                    if opciones["grupo_por_recurso"][r] == g
                )
                / 3600,
                "marcha_h": res.caminata_por_grupo_s[g] / 3600,
            }
            for g, n in opciones["dotacion"].items()
        },
        "manutencion": manutencion,
        "recarga_flota": {
            "recargas": res.recargas_flota,
            "tiempo_total_h": _horas(res.tiempo_recarga_flota_s),
        },
        "picos": {
            "nodos_culata_piezas": res.pico_nodos_medidos,
            "wip_familia_piezas": res.pico_wip,
            "cola_recurso_piezas": res.pico_cola_recurso,
            "cola_personal_peticiones": res.pico_cola_personal,
            "cola_transporte_piezas": {
                "/".join(map(str, k)): n for k, n in res.pico_cola_transporte.items()
            },
            "cola_mantenimiento_unidades": res.pico_cola_mantenimiento,
            "cola_lab_muestras": res.pico_lab,
            "cola_laboratorio_por_equipo": res.pico_lab_por_equipo,
            "retencion_auditoria_piezas": res.pico_retencion,
            "retencion_auditoria_bastidores": {
                f: math.ceil(n / 12) for f, n in res.pico_retencion.items()
            },
            "bloqueo_retencion_eventos": res.bloqueos_retencion,
            "bloqueo_retencion_h": _horas(res.bloqueo_retencion_s, 4),
        },
        "laboratorio": {
            "auditorias_completadas": len(res.espera_lab_s),
            "espera_cola_media_s": _media(res.espera_lab_s),
            "espera_maxima_s": max(res.espera_lab_s, default=0),
            "agrupacion_traslado": opciones.get("agrupacion_traslado_lab", 1),
            "viajes_muestras": res.viajes_lab,
            "traslado_muestras_h": _horas(res.traslado_lab_s, 4),
            "espera_agrupacion_media_s": _media(res.espera_agrupacion_lab_s),
            "espera_agrupacion_max_s": max(res.espera_agrupacion_lab_s, default=0.0),
            "tiempo_liberacion_lote_media_s": _media(res.tiempo_liberacion_lote_s),
            "tiempo_liberacion_lote_max_s": max(
                res.tiempo_liberacion_lote_s, default=0.0
            ),
            "calibraciones_cmm": res.calibraciones_cmm,
            "lotes_repetidos": res.lotes_repetidos,
            "ocupacion_equipo_h": _horas(res.ocupacion_equipo_lab_s, 4),
            "trabajo_tecnico_h": _horas(res.trabajo_tecnico_lab_s, 4),
        },
        "calidad": {
            "retrabajos_por_puerta": res.retrabajos_por_puerta,
            "cuarentena_max_piezas": res.pico_cuarentena,
            "desechadas_por_familia": res.desechadas_por_familia,
        },
        "regimen_39_2": regimen,
        "cortes": series,
    }
    return resumen, fines, res


@contextmanager
def capturar(**cambios):
    """Guarda las corridas de ``_correr`` dentro del bloque y les añade ``cambios``.

    Da un diccionario con el resumen, los fines, el resultado completo, el takt y la pausa de
    la última.
    """
    correr, corrida = _correr, {}

    def espiar(entradas, *args, **opciones):
        salida = correr(entradas, *args, **opciones, **cambios)
        corrida.update(zip(("resumen", "fines", "resultado"), salida, strict=True))
        corrida.update(takt=entradas[2], pausa=opciones["pausa_calendario"])
        return salida

    globals()["_correr"] = espiar
    try:
        yield corrida
    finally:
        globals()["_correr"] = correr


def _tramos(resumen):
    """Mide dos mitades del ciclo de régimen (16/88/160 h o 184/256/328 h) y la pendiente OLS del WIP."""
    cortes_turno = [s for s in resumen["cortes"] if (s["hora"] / 8).is_integer()]
    por_hora = {round(s["hora"]): s for s in cortes_turno}
    inicio_h = _inicio_regimen(por_hora, resumen["horas_llegadas"])
    limites = [por_hora.get(inicio_h + h) for h in (0, 72, 144)]
    if None in limites:
        medio_ciclo = (len(cortes_turno) - 3) // 2
        limites = [cortes_turno[-(i * medio_ciclo + 1)] for i in (2, 1, 0)]
    inicio, medio, fin = limites
    ventana = [
        s
        for s in cortes_turno
        if inicio["hora"] - 1e-9 <= s["hora"] <= fin["hora"] + 1e-9
    ]
    horas = [s["hora"] for s in ventana]
    n = len(horas)
    sh = math.fsum(horas)
    denom = n * math.fsum(h * h for h in horas) - sh * sh

    def pendiente_wip(familia):
        if n < 2 or denom == 0:
            return 0.0
        w = [s["wip"][familia] for s in ventana]
        shw = math.fsum(h * wi for h, wi in zip(horas, w, strict=True))
        return (n * shw - sh * math.fsum(w)) / denom

    return {
        f: {
            "tramos": [
                {
                    "inicio_h": a["hora"],
                    "fin_h": b["hora"],
                    "caudal_pz_h": (b["salidas"][f] - a["salidas"][f])
                    / (b["hora"] - a["hora"]),
                    "wip_inicio": a["wip"][f],
                    "wip_fin": b["wip"][f],
                }
                for a, b in ((inicio, medio), (medio, fin))
            ],
            "pendiente_wip_pz_h": pendiente_wip(f),
        }
        for f in det.FAMILIAS
    }


VENTANA_PERMANENCIA_S = 2 * 3600


def _absorcion_banda(
    fines_nominal,
    fines_paro,
    inicio_paro,
    reparacion,
    cierre,
    takt,
    lote=1,
    ventana_permanencia_s=VENTANA_PERMANENCIA_S,
):
    """Mide retorno sostenido a la banda de 4 pz tras el pico y saldo al corte."""
    saldo_corte = bisect_right(fines_nominal, cierre) - bisect_right(fines_paro, cierre)
    if saldo_corte > TOLERANCIA_BANDA_PIEZAS:
        return None, saldo_corte
    indices = range(lote - 1, min(len(fines_nominal), len(fines_paro)), lote)
    puntos = [
        (fines_nominal[i], (fines_paro[i] - fines_nominal[i]) / takt)
        for i in indices
        if inicio_paro <= fines_nominal[i] < cierre
    ]
    if len(puntos) < 2:
        return None, saldo_corte
    idx_pico = max(range(len(puntos)), key=lambda i: puntos[i][1])
    if puntos[idx_pico][1] <= TOLERANCIA_BANDA_PIEZAS:
        return 0.0, saldo_corte
    # Al recorrer hacia atrás basta conocer la primera salida de banda posterior.
    # Cada ventana válida sustituye a la anterior hasta hallar la más temprana.
    siguiente_exceso = math.inf
    candidato = None
    for idx in range(len(puntos) - 1, idx_pico, -1):
        t_ini, lag = puntos[idx]
        if t_ini < reparacion:
            break
        if lag > TOLERANCIA_BANDA_PIEZAS:
            siguiente_exceso = t_ini
            continue
        t_fin = min(cierre, t_ini + ventana_permanencia_s) + 1e-9
        if idx + 1 < len(puntos) and puntos[idx + 1][0] <= t_fin < siguiente_exceso:
            candidato = t_ini - reparacion
    return candidato, saldo_corte


def _recuperacion_por_familia(fallos, piezas, takt, nominal, paro, *, en_horas=False):
    """Recuperación y absorción de las paradas ``fallos`` frente al mismo nominal."""
    resumen, liberadas_paro, res_paro = paro
    _, liberadas_nominal, res_nominal = nominal
    inicio_paro = min(f.inicio_s for f in fallos)
    fin_reparacion = max(resumen["reparaciones_finalizadas_h"]) * 3600
    cierre = piezas * takt
    recuperacion = {}
    for f in det.FAMILIAS:
        r = recuperacion[f] = _recuperacion(
            liberadas_nominal[f],
            liberadas_paro[f],
            intervalo=takt,
            cortes=[*range(0, piezas, round(15 * 60 / takt)), piezas],
            inicio_fallo=inicio_paro,
            fin_reparacion=fin_reparacion,
        )
        for absorcion, saldo, antes, despues, lote in (
            ("proceso", "proceso", res_nominal.fines_proceso, res_paro.fines_proceso, 1),
            ("liberada", "liberado", liberadas_nominal, liberadas_paro, LOTE_LIBERACION[f]),
        ):
            tiempo, falta = _absorcion_banda(
                antes[f], despues[f], inicio_paro, fin_reparacion, cierre, takt, lote
            )
            if en_horas:
                r[f"absorcion_{absorcion}_h"] = None if tiempo is None else _horas(tiempo)
            else:
                r[f"absorcion_{absorcion}_s"] = tiempo
            r[f"saldo_{saldo}_al_corte"] = falta
    return recuperacion


def _parada_puntual(entradas, piezas, nominal, recurso):
    """Compara la parada aislada de una unidad con el mismo nominal."""
    fallo = FalloExplicito(recurso, 0, 4 * TURNO_S, 45 * 60)
    paro = _correr(entradas, piezas, Politica(fallos=(fallo,)))
    puntual = paro[0]
    puntual["fallo"] = asdict(fallo)
    puntual["recuperacion"] = _recuperacion_por_familia(
        (fallo,), piezas, entradas[2], nominal, paro
    )
    return puntual


def muestras_destructivas(familia, entradas):
    """Piezas que consume la metalografía del cigüeñal para un número de entradas."""
    if familia != "CIG":
        return 0
    return math.ceil(entradas / MUESTRA_DESTRUCTIVA_CIG_CADA)


def _perdida_transicion(nominal, reinicio, takt):
    """Piezas que faltan frente al takt al vaciar y reabrir 24 h, por familia."""
    return {
        f: (nominal["arranque_y_vaciado"][f]["vaciado_desde_corte_h"] + HORAS_RETORNO)
        * 3600
        / takt
        - nominal["arranque_y_vaciado"][f]["salidas_vaciado"]
        - reinicio["arranque_y_vaciado"][f]["salidas_24h"]
        for f in det.FAMILIAS
    }


def _corrida_medida(tarea):
    """Ejecuta ``(entradas, piezas, politica, rng, opciones)`` y mide las mitades del régimen."""
    entradas, piezas, politica, rng, opciones = tarea
    corrida = _correr(entradas, piezas, politica, rng, **opciones)
    corrida[0]["estabilidad"] = _tramos(corrida[0])
    return corrida


def _mapear(funcion, tareas, procesos):
    """Aplica la función a cada tarea, en paralelo si se pide más de un proceso."""
    procesos = min(procesos, len(tareas))
    if procesos <= 1:
        return list(map(funcion, tareas))
    with ProcessPoolExecutor(max_workers=procesos) as executor:
        return list(executor.map(funcion, tareas))


def _estadistica_caudal(corridas):
    """Aplica el IC entre réplicas a cada mitad, a la ventana y a la pendiente OLS del WIP."""
    por_familia = {}
    for familia in det.FAMILIAS:
        caudales = [
            [
                tramo["caudal_pz_h"]
                for tramo in corrida["estabilidad"][familia]["tramos"]
            ]
            for corrida in corridas
        ]
        pendientes = [
            corrida["estabilidad"][familia]["pendiente_wip_pz_h"]
            for corrida in corridas
        ]
        por_familia[familia] = {
            "mitades": [
                asdict(estimar(list(mitad))) for mitad in zip(*caudales, strict=True)
            ],
            "ventana": asdict(estimar([(a + b) / 2 for a, b in caudales])),
            "pendiente_wip_pz_h": asdict(estimar(pendientes)),
        }
    return por_familia


def calcular(
    *,
    piezas=9000,
    replicas=4,
    procesos=1,
    comprobar=False,
    lavado="base",
    solo_nominal=False,
    solo_paradas_lavado=False,
):
    """Contrasta el nominal con paradas, rearranque y sensibilidades de avería."""
    entradas = _entradas(lavado_dedicado=lavado == "dedicado")
    rutas, parque, takt, opciones = entradas
    if not 1800 <= piezas <= MAX_PIEZAS // len(det.FAMILIAS) or any(
        piezas % n
        for n in (
            BLOQUE,
            *(p.piezas_ciclo for r in rutas.values() for p in r),
            *(t.carga for c in opciones["cadenas"].values() for t in c),
        )
    ):
        raise ValueError(
            "La campaña necesita al menos 1.800 entradas y cargas completas"
        )
    corrida_nominal = _corrida_medida(
        (entradas, piezas, Politica(), None, {"comprobar": comprobar})
    )
    nominal = corrida_nominal[0]
    informe = {
        "objetivo_pz_h": 3600 / takt,
        "entradas_pz_h": 3600 / takt,
        "lavado": lavado,
        "horas_calendario_anual": HORAS_ANUALES,
        "semilla": SEMILLA,
        "nominal": nominal,
    }
    if solo_nominal:
        return informe
    parada = partial(_parada_puntual, entradas, piezas, corrida_nominal)
    if solo_paradas_lavado:
        recursos = ("lavadora_culata", "lavadora_tapa")
        paradas = _mapear(parada, recursos, procesos)
        return {**informe, "paradas_lavado": dict(zip(recursos, paradas, strict=True))}
    puntual = parada("torno_pistas_OP20")

    # Se cierra tras liberar el último lote y devolver el último medio.
    # El turno tras el cierre parte con otro motor y arranca sobre su propio reloj.
    reinicio, _, _ = _correr(entradas, 1800, Politica())
    vacio = nominal["horas_hasta_vaciado_operativo"]
    calidad = rechazo.calcular()
    eta = calidad["calidad_estimada"]
    p_u = calidad["rechazo_limite_superior"]
    reserva = calidad["entradas_planificadas_por_familia"]
    por_familia = {}
    for f, deficit in _perdida_transicion(nominal, reinicio, takt).items():
        brutas = math.floor(HORAS_ANUALES * 3600 / takt - deficit)
        buenas = math.floor(brutas * eta)
        muestras = muestras_destructivas(f, brutas)
        vaciado = nominal["arranque_y_vaciado"][f]
        arranque = reinicio["arranque_y_vaciado"][f]
        por_familia[f] = {
            "vaciado_desde_corte_h": vaciado["vaciado_desde_corte_h"],
            "salidas_en_vaciado": vaciado["salidas_vaciado"],
            "primera_salida_tras_reabrir_h": arranque["primera_salida_h"],
            "salidas_primeras_24h_tras_reabrir": arranque["salidas_24h"],
            "deficit_frente_al_takt_en_transicion_piezas": deficit,
            "brutas_calendario_menos_transicion_floor": brutas,
            "buenas_esperadas_eta_floor": buenas,
            "muestras_destructivas_anuales": muestras,
            "entregables_tras_muestras_eta_floor": buenas - muestras,
            "brutas_pendientes_sobre_reserva": reserva - brutas,
        }
    rearranque = {
        "corte_llegadas_h": nominal["horas_llegadas"],
        "vaciado_previo_h": vacio,
        "fin_cierre_horas_sobre_reloj_civil": vacio + CIERRE_AGOSTO_H,
        "horas_cerrado_calendario": CIERRE_AGOSTO_H,
        "regla_entera": "floor",
        "calidad_referencia": {
            "eta_puntual": eta,
            "p_U_cota_superior": p_u,
            "rendimiento_cota_1_menos_p_U": 1 - p_u,
            "entradas_reserva_anual_por_familia": reserva,
            "muestras_destructivas_metalografia_cig": muestras_destructivas(
                "CIG", reserva
            ),
        },
        "por_familia": por_familia,
    }

    casos = [
        (esc["id"], (entradas, piezas, _politica_u45_disponibilidad(parque, esc), rng, {}))
        for esc in CASOS_ALEATORIOS
        for rng in flujos(SEMILLA, replicas)
    ]
    grupos = defaultdict(list)
    corridas = _mapear(_corrida_medida, [tarea for _, tarea in casos], procesos)
    for (nombre, _), (resumen, _, _) in zip(casos, corridas, strict=True):
        grupos[nombre].append(resumen)
    return {
        **informe,
        "parada_op20": puntual,
        "rearranque_nominal": rearranque,
        "variabilidad": dict(grupos),
        "estadistica_caudal": {
            nombre: _estadistica_caudal(corridas) for nombre, corridas in grupos.items()
        },
    }


def _caudal_regimen(resumen, familia):
    """Caudal medio de las dos mitades del régimen."""
    tramos = resumen["estabilidad"][familia]["tramos"]
    return round(sum(t["caudal_pz_h"] for t in tramos) / 2, 3)


def ensayar_riesgos_p2(*, piezas=3600, replicas_q_tap=4, procesos=1):
    """Ejecuta los ensayos integrados de los riesgos P2 (06, 09, 10, 11, 12, 16, 17, 18)."""
    if piezas < 1800 or piezas % BLOQUE:
        raise ValueError("piezas debe ser >= 1800 y múltiplo de 180")
    dedicado = partial(_entradas, lavado_dedicado=True)
    base = dedicado()
    _, parque, takt, _ = base
    pol_996, pol_980 = (_politica_u45_disponibilidad(parque, e) for e in CASOS_ALEATORIOS)
    rng_comun = next(flujos(SEMILLA, 1))
    tareas = {}

    def ensayar(riesgo, caso, entradas=base, politica=pol_996, rng=rng_comun, **opciones):
        tareas[riesgo, caso] = entradas, piezas, politica, rng, opciones

    # 1. Riesgo 06: Q-TAP a 6 bastidores (72 pz) vs 5 bastidores (60 pz) en A996 y A980
    for bast in (6, 5):
        entradas = dedicado(retencion_q_tap_bastidores=bast)
        for esc, politica in (("A996_base", pol_996), ("A980_ZF", pol_980)):
            for i, rng in enumerate(flujos(SEMILLA, replicas_q_tap)):
                ensayar("qtap", (bast, esc, i), entradas, politica, rng)

    # 2. Riesgo 09: CUL-02 a +4% variando cota de cola, dotación, desplazamientos y puestos
    cota = {"cola_max_extra": {"banco_culata": 32}}
    for caso, opciones in (
        ("abierta_mas4", {}),
        ("acotada_32_mas4", cota),
        ("acotada_32_mas2_op_cul", {**cota, "dotacion_extra": {"CUL": 2}}),
        ("acotada_32_sin_desplaz", {**cota, "sin_desplazamientos": True}),
        ("acotada_32_mas1_cul02", {**cota, "parque_extra": {"banco_culata": 1}}),
    ):
        rutas, maquinas, _, resto = dedicado(**opciones)
        ensayar("cul02", caso, (rutas, maquinas, takt / 1.04, resto))

    # 3. Riesgo 11: Interrupción de suministro (con recuperación y desplazando cola)
    t_corte = min(40 * 3600.0, 0.45 * piezas * takt)
    for caso, desplaza, opciones in (
        ("bache_4h_recuperable", False, {}),
        ("retraso_4h_no_recuperado", True, {"corte_eval_s": piezas * takt}),
    ):
        cortes = {f: [(t_corte, 4 * 3600.0, desplaza)] for f in ("CUL", "CIG")}
        ensayar(
            "suministro",
            caso,
            politica=Politica(),
            rng=None,
            interrupcion_suministro=cortes,
            **opciones,
        )

    # 4. Riesgo 12: Retornos de calidad (segunda pasada + cuarentena + desecho sin duplicar reserva)
    entradas = dedicado(
        retornos_calidad=(
            RetornoCalidad("TAP", 3, 2, 100, 1800.0),
            RetornoCalidad("TAP", 4, 3, 40, 1800.0, por_lote=True),
            RetornoCalidad("CIG", 7, 6, 100, 1800.0, tiempo_extra_s=40.0),
            RetornoCalidad("CIG", 10, 9, 150, 1800.0),
        ),
        desecho_cada={"CUL": 106, "TAP": 106, "CIG": 106},
    )
    ensayar("calidad", "nominal_retornos", entradas, Politica(), None)
    ensayar("calidad", "a996_retornos", entradas)

    # 5. Riesgos 16 & 17: Laboratorio CMM + traslado agrupado de 4 + calibración/avería/repetición
    agrupado = {
        "con_retencion_max": True,
        "agrupacion_traslado_lab": 4,
        "atencion_cierre_lab_s": 15.0,
    }
    incidencias = {
        "calibracion_cmm_cada_s": TURNO_S,
        "calibracion_cmm_duracion_s": 600.0,
        "averia_cmm_inicio_s": 32 * 3600.0,
        "averia_cmm_duracion_s": 2700.0,
        "tasa_repeticion_lab": 0.02,
    }
    ensayar("lab", "base_inmediato")
    ensayar("lab", "agrupado_4", dedicado(**agrupado))
    ensayar("lab", "agrupado_4_incidencias", dedicado(**agrupado, **incidencias))

    # 6. Riesgo 18: 6 enlaces de culata (dedicado vs pool 6) con recarga 10%
    ensayar("cul01_6", "2_enlaces_previo")
    for caso, pool in (
        ("6_enlaces_dedicados_recarga", False),
        ("6_enlaces_pool6_recarga", True),
    ):
        entradas = dedicado(enlaces_cul01_completos=True, flota_cul01_pool=pool)
        entradas[3]["recarga_flota_pct"] = dict.fromkeys(entradas[3]["flota"], 0.10)
        ensayar("cul01_6", caso, entradas)

    # 7. Riesgo 10: Paradas múltiples/próximas, cambio de turno y lotes pendientes
    paradas = {
        "proximas_op20_y_cul03": (
            FalloExplicito("torno_pistas_OP20", 0, 4 * TURNO_S, 45 * 60),
            FalloExplicito("lavadora_culata", 0, 4 * TURNO_S + 2 * 3600, 45 * 60),
        ),
        "cruce_relevo_cul03": (
            FalloExplicito("lavadora_culata", 0, 4 * TURNO_S - 15 * 60, 45 * 60),
        ),
        "tardia_lotes_pendientes_op20": (
            FalloExplicito(
                "torno_pistas_OP20", 0, max(1.0, piezas * takt - 8 * 3600), 45 * 60
            ),
        ),
    }
    for caso, fallos in (("nominal", ()), *paradas.items()):
        ensayar("paradas", caso, politica=Politica(fallos=fallos), rng=None)

    corridas = defaultdict(dict)
    resultados = _mapear(_corrida_medida, list(tareas.values()), procesos)
    for (riesgo, caso), corrida in zip(tareas, resultados, strict=True):
        corridas[riesgo][caso] = corrida

    def resumir(riesgo, campos):
        return {caso: campos(resumen) for caso, (resumen, _, _) in corridas[riesgo].items()}

    def resumir_qtap(bast, esc):
        replicas = [corridas["qtap"][bast, esc, i][0] for i in range(replicas_q_tap)]
        picos = [res["picos"] for res in replicas]
        bloqueo_h = sum(p["bloqueo_retencion_h"].get("TAP", 0.0) for p in picos)
        salidas = sum(res["salidas_al_corte"]["TAP"] for res in replicas)
        return {
            "pico_retencion_tap_pz": max(
                p["retencion_auditoria_piezas"]["TAP"] for p in picos
            ),
            "bloqueos_retencion_tap_eventos": sum(
                p["bloqueo_retencion_eventos"].get("TAP", 0) for p in picos
            ),
            "bloqueo_retencion_tap_h_media": round(bloqueo_h / replicas_q_tap, 4),
            "salidas_tap_al_corte_media": round(salidas / replicas_q_tap, 2),
        }

    paradas_compuestas = []
    for caso, fallos in paradas.items():
        resumen = corridas["paradas"][caso][0]
        recuperacion = _recuperacion_por_familia(
            fallos,
            piezas,
            takt,
            corridas["paradas"]["nominal"],
            corridas["paradas"][caso],
            en_horas=True,
        )
        for f, fila in recuperacion.items():
            fila["vaciado_desde_corte_h"] = round(
                resumen["arranque_y_vaciado"][f]["vaciado_desde_corte_h"], 3
            )
        paradas_compuestas.append(
            {
                "escenario": caso,
                "fallos": [asdict(f) for f in fallos],
                "horas_hasta_vaciado_operativo": round(
                    resumen["horas_hasta_vaciado_operativo"], 3
                ),
                "recuperacion": recuperacion,
            }
        )

    return {
        "piezas_ensayo": piezas,
        "riesgo_06_qtap_retencion": {
            f"{bast}_bastidores_{bast * 12}_pz": {
                esc: resumir_qtap(bast, esc) for esc in ("A996_base", "A980_ZF")
            }
            for bast in (6, 5)
        },
        "riesgo_09_cul02_acotada": resumir(
            "cul02",
            lambda res: {
                "caudal_cul_pz_h": _caudal_regimen(res, "CUL"),
                "pico_cola_cul02_pz": res["picos"]["cola_recurso_piezas"].get(
                    "banco_culata", 0
                ),
                "pico_cola_cul01_cierres_pz": res["picos"]["cola_recurso_piezas"].get(
                    "CUL-01-CIERRES", 0
                ),
                "salidas_cul_al_corte": res["salidas_al_corte"]["CUL"],
            },
        ),
        "riesgo_10_paradas_multiples": paradas_compuestas,
        "riesgo_11_calendario_y_suministro": {
            "horas_civiles_ano": 8760.0,
            "horas_cierre_agosto_civiles": float(CIERRE_AGOSTO_H),
            "horas_no_productivas_turnos_festivos": 8760.0 - CIERRE_AGOSTO_H - HORAS_ANUALES,
            "horas_productivas_base": float(HORAS_ANUALES),
            "estado_almacenes_inicial_final": "Ensayo arranca vacío con preformas disponibles; vaciado operativo completo al final.",
            "escenarios": resumir(
                "suministro",
                lambda res: {
                    "entradas_al_corte": res["entradas_por_familia"],
                    "salidas_al_corte": res["salidas_al_corte"],
                    "wip_al_corte": res["wip_al_corte"],
                    "horas_hasta_vaciado_operativo": round(
                        res["horas_hasta_vaciado_operativo"], 3
                    ),
                },
            ),
        },
        "riesgo_12_calidad_retornos": resumir(
            "calidad",
            lambda res: {
                "salidas_al_corte": res["salidas_al_corte"],
                "conformes_al_corte": res["conformes_al_corte"],
                "retrabajos_por_puerta": res["calidad"]["retrabajos_por_puerta"],
                "cuarentena_max_piezas": res["calidad"]["cuarentena_max_piezas"],
                "desechadas_en_ruta": res["calidad"]["desechadas_por_familia"],
                "caudal_regimen_pz_h": {f: _caudal_regimen(res, f) for f in det.FAMILIAS},
            },
        ),
        "riesgos_16_17_laboratorio_agrupado": resumir(
            "lab",
            lambda res: {
                "laboratorio": res["laboratorio"],
                "pico_retencion_piezas": res["picos"]["retencion_auditoria_piezas"],
                "pico_retencion_bastidores": res["picos"]["retencion_auditoria_bastidores"],
                "salidas_al_corte": res["salidas_al_corte"],
            },
        ),
        "riesgo_18_cul01_seis_enlaces": resumir(
            "cul01_6",
            lambda res: {
                "caudal_cul_pz_h": _caudal_regimen(res, "CUL"),
                "salidas_cul_al_corte": res["salidas_al_corte"]["CUL"],
                "vaciado_cul_h": round(
                    res["arranque_y_vaciado"]["CUL"]["vaciado_desde_corte_h"], 3
                ),
                "flota_utilizacion_pct": {
                    g: round(100.0 * u, 2)
                    for g, u in res["manutencion"]["flota_utilizacion"].items()
                    if u is not None
                },
                "recargas_flota": res["recarga_flota"],
                "bloqueo_maquinas_h": _horas(sum(res["manutencion"]["bloqueo_s"].values())),
            },
        ),
    }


def main():
    """Emite el informe en la salida estándar y opcionalmente publica en SQLite."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--piezas", default=9000, type=int)
    p.add_argument("--replicas", default=4, type=int)
    p.add_argument("--procesos", default=1, type=int)
    p.add_argument(
        "--lavado",
        choices=("base", "dedicado"),
        default="base",
        help="dedicado pasa dos personas de culata al lavado, sin cambiar parque ni takt",
    )
    modo = p.add_mutually_exclusive_group()
    modo.add_argument(
        "--nominal",
        action="store_true",
        help="emite solo la trayectoria nominal",
    )
    modo.add_argument(
        "--solo-paradas-lavado",
        action="store_true",
        help="contrasta el nominal con paradas aisladas de CUL-03 y TAP-03",
    )
    modo.add_argument(
        "--riesgos-p2",
        action="store_true",
        help="ejecuta solo la batería integrada de riesgos P2",
    )
    p.add_argument(
        "--incluir-p2",
        action="store_true",
        help="añade los ensayos P2 al informe completo y publica en SQLite",
    )
    p.add_argument(
        "--publicar",
        action="store_true",
        help="guarda el resultado en SQLite (piloto-integrado-u45.json)",
    )
    p.add_argument(
        "--comprobar",
        action="store_true",
        help="verifica el balance nominal en cada evento",
    )
    a = p.parse_args()
    if not 0 <= a.replicas <= MAX_REPLICAS or a.procesos < 1:
        p.error(f"se requieren de 0 a {MAX_REPLICAS} réplicas y al menos un proceso")
    if a.riesgos_p2:
        informe = ensayar_riesgos_p2(piezas=a.piezas, procesos=a.procesos)
    else:
        informe = calcular(
            piezas=a.piezas,
            replicas=a.replicas,
            procesos=a.procesos,
            comprobar=a.comprobar,
            lavado=a.lavado,
            solo_nominal=a.nominal,
            solo_paradas_lavado=a.solo_paradas_lavado,
        )
        if a.incluir_p2 and not a.nominal and not a.solo_paradas_lavado:
            informe["riesgos_p2"] = ensayar_riesgos_p2(
                piezas=min(3600, a.piezas), procesos=a.procesos
            )
    if a.publicar or a.incluir_p2:
        datos.save(DESTINO_PILOTO, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
