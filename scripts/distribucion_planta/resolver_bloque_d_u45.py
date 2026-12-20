"""Resuelve el Bloque D (SUP-08, aparcamiento y servicios diurnos) sin ampliar envolvente.

Reutiliza las entradas de P02, P03, P04, P05 y P07 y publica
`data/distribucion-planta/resultados/bloque-d-sup08-u45.json` en SQLite.
"""

from __future__ import annotations

import heapq
import json
import math
import random
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for carpeta in ("infra", "plantilla", "fabricacion", "distribucion_planta"):
    ruta = str(ROOT / carpeta)
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

import almacen_datos as datos
import calcular_aparcamiento_operativo as parking
import comprobar_mandos_u45 as mandos_u45
import contrastar_presencia_p07 as p07
import costes_manutencion_u45 as man
import dimensionar_relevistas_u45 as rel
import estructura_ingenieria_u45 as ing_mod
import estructura_servicios_u45 as serv_mod
import programacion_turnos_u45 as prog
import validar_sup08 as sup

DESTINO = "data/distribucion-planta/resultados/bloque-d-sup08-u45.json"

# Referencia de P07 más exigente (sin obra de envolvente)
MANDOS_REF = 10
ALT_REF = "tripulado_2_residuales_4_almacen"
ALT_LISTA = (
    "automatico_2_residuales",
    "automatico_3_residuales",
    "tripulado_2_residuales_4_almacen",
)

# Desfases de cambio de turno evaluados para titulares (min respecto a hora de referencia)
CONFIGS_GRUPOS = {
    "ocho_actual_paso10": tuple(range(-35, 36, 10)),
    "ocho_sin_solape_paso8": tuple(range(-28, 29, 8)),
    "ocho_sin_solape_paso9": (-31, -22, -13, -4, 5, 14, 23, 32),
    "diez_sin_espera_sexo": (-65, -31, -22, -13, -4, 5, 14, 23, 32, 65),
}

# Retrasos uniformes a la salida del turno saliente en el relevo de las 14:00 (min)
RETRASOS_SALIDA_MIN = (0, 10, 15, 20, 30, 45)

# Simulación de ausencias diarias en servicios diurnos (recepción y anfitriones)
REPLICAS_DIURNO = 500
SEMILLA_DIURNO = 202612
HUELLA_TAQUILLA_M2 = 0.40 * 0.50
TAQUILLAS_POR_COLUMNA_SIMPLE = 2
OFERTA_PLAZAS_BASE = 274
OFERTA_PLAZAS_CON_ACERA = 273
OFERTA_PLAZAS_AMPLIADA = 334


def _intervalos_pausa_grupo(grupo: dict) -> list[tuple[int, int]]:
    tit = [
        tuple(r["pausa_titular"])
        for f in grupo["secuencia_min_desde_inicio"]
        for r in f["rondas"]
    ]
    relev = [tuple(p["pausa"]) for r in grupo["pausas_relevista"] for p in r]
    return tit + relev


def _comedor() -> dict:
    """Construye las tandas de comedor desde las pausas 10+20+10 y la salida de turno."""
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    man_casos = man.calcular()["casos"]
    mandos_org = mandos_u45.calcular()["opciones"][str(MANDOS_REF)]["organigrama"]
    oficina_op = (
        ing_mod.calcular()["recomendacion"]["personas"]
        + serv_mod.calcular()["p07"]["puestos_oficina_propios"]
    )
    refuerzo = ing_mod.calcular()["arranque_unico"][
        "refuerzo_temporal_personas_si_un_ano"
    ]
    oficina_arr = oficina_op + refuerzo
    limpieza_m = serv_mod.calcular()["limpieza"]["presencia_por_turno"][0]
    visitas = serv_mod.calcular()["p07"]["visitantes_simultaneos_hipotesis"]
    aforo = sup.COMEDOR_PLAZAS_SENTADA
    capacidad_2 = sup.COMEDOR_SERVICIOS_MAX
    capacidad_3 = 3 * aforo

    aseos_taller = datos.load(sup.ENCAJE_COMERCIAL, pointer="/aseos_taller")
    ida_max_sup08_s = max(r["antes"]["ida_s"] for r in aseos_taller["rutas"])

    alternativas = {}
    for alt in ALT_LISTA:
        en_pausa = [0] * rel.TURNO
        en_larga = [0] * rel.TURNO
        for k, g in p02["grupos"].items():
            if k == "conductores":
                continue
            for a, b in _intervalos_pausa_grupo(g):
                for t in range(a, b):
                    en_pausa[t] += 1
                    if b - a == max(rel.PAUSAS):
                        en_larga[t] += 1
        for g in man_casos[alt]["grupos"].values():
            for a, b in _intervalos_pausa_grupo(g):
                for t in range(a, b):
                    en_pausa[t] += 1
                    if b - a == max(rel.PAUSAS):
                        en_larga[t] += 1
        for par in mandos_org["parejas_suplentes"]:
            for pm in par["pausas"]:
                ini = pm["intervalo_min"][0] + rel.VIAJE + rel.ENTREGA + rel.VIAJE_TITULAR
                fin = ini + pm["pausa_min"]
                for t in range(ini, fin):
                    en_pausa[t] += 1
                    if pm["pausa_min"] == max(rel.PAUSAS):
                        en_larga[t] += 1

        turnos_man = sum(
            g["titulares_por_turno"] + g["relevistas_por_turno"]
            for g in man_casos[alt]["grupos"].values()
        )
        n_turno = 89 - 2 - 1 + 35 + turnos_man + MANDOS_REF + limpieza_m
        n_taller_y_mandos = n_turno - limpieza_m

        # Perfil en tramos de 30 min (06:00 a 14:00)
        tramos_30 = []
        for t0 in range(0, rel.TURNO, 30):
            tramos_30.append(
                {
                    "franja_hhmm": f"{6 + t0 // 60:02d}:{t0 % 60:02d}-{6 + (t0 + 30) // 60:02d}:{(t0 + 30) % 60:02d}",
                    "max_en_pausa": max(en_pausa[t0 : t0 + 30]),
                    "max_en_pausa_larga": max(en_larga[t0 : t0 + 30]),
                }
            )

        # Franja 11:30-13:30 (t=330..450): si oficinas comen aquí, coinciden con pausas cortas de taller
        punta_corta_1130_1330 = max(en_pausa[330:450])
        # Franja 13:30-14:40 (t=450..520): taller en cierre sin pausas y turno de tarde aún en franja inicial sin pausa
        punta_1330_1440 = 0
        demanda_op = n_turno + oficina_op
        demanda_arr = n_turno + oficina_arr

        # Tres tandas de comida de 84 plazas para absorben todo el turno saliente + oficinas (+ visitas aparte)
        tanda_1 = oficina_arr  # 13:00-13:45 (o 12:30-13:15): oficinas (28 op / 40 arr) + 2 limpieza fuera de pico
        tanda_2 = math.ceil(n_taller_y_mandos / 2)  # 13:45-14:30: grupos 1-4 salientes
        tanda_3 = n_taller_y_mandos - tanda_2  # 14:30-15:15: grupos 5-8 salientes + relevistas tardíos

        alternativas[alt] = {
            "turno_manana": n_turno,
            "oficina_operacion": oficina_op,
            "oficina_arranque": oficina_arr,
            "demanda_operacion_sin_visitas": demanda_op,
            "demanda_arranque_sin_visitas": demanda_arr,
            "demanda_arranque_con_visitas": demanda_arr + visitas,
            "margen_2_sentadas_operacion": capacidad_2 - demanda_op,
            "margen_2_sentadas_arranque": capacidad_2 - demanda_arr,
            "margen_3_sentadas_operacion": capacidad_3 - demanda_op,
            "margen_3_sentadas_arranque": capacidad_3 - demanda_arr,
            "margen_3_sentadas_arranque_con_visitas": capacidad_3 - (demanda_arr + visitas),
            "punta_pausa_taller_y_mandos": max(en_pausa),
            "minuto_punta_pausa": en_pausa.index(max(en_pausa)),
            "punta_pausa_larga": max(en_larga),
            "minuto_punta_pausa_larga": en_larga.index(max(en_larga)),
            "asientos_libres_punta_larga": aforo - max(en_larga),
            "asientos_libres_punta_total": aforo - max(en_pausa),
            "punta_coincidencia_oficina_1130_1330_arranque": punta_corta_1130_1330 + oficina_arr,
            "punta_coincidencia_oficina_1330_1440_arranque": punta_1330_1440 + oficina_arr,
            "tandas_comida_3_servicios": {
                "tanda_1_1300_1345_oficina_y_limpieza": {
                    "operacion": oficina_op + limpieza_m,
                    "arranque": tanda_1 + limpieza_m,
                    "aforo": aforo,
                    "cabe": tanda_1 + limpieza_m <= aforo,
                },
                "tanda_2_1345_1430_salientes_grupos_1_4": {
                    "personas": tanda_2,
                    "aforo": aforo,
                    "cabe": tanda_2 <= aforo,
                },
                "tanda_3_1430_1515_salientes_grupos_5_8_y_rel": {
                    "personas": tanda_3,
                    "aforo": aforo,
                    "cabe": tanda_3 <= aforo,
                },
                "visitas_aparte_1200_1300": {
                    "personas": visitas,
                    "coincidencia_pausa_corta_taller": max(en_pausa[360:420]),
                    "total_max": visitas + max(en_pausa[360:420]),
                    "aforo": aforo,
                    "cabe": visitas + max(en_pausa[360:420]) <= aforo,
                },
            },
            "tramos_30_min": tramos_30,
        }

    return {
        "aforo_sentada": aforo,
        "capacidad_2_sentadas": capacidad_2,
        "capacidad_3_sentadas": capacidad_3,
        "punta_p02_referencia": p02["punta_sup08"]["personas"],
        "ida_max_puesto_a_sup08_s": ida_max_sup08_s,
        "viaje_titular_reservado_s": rel.VIAJE_TITULAR * 60,
        "alternativas": alternativas,
        "decision": (
            "No requiere obra en SUP-08-COM (84 plazas). La falta de 2 servicios en operación y 14 "
            "en arranque procedía de comparar contra 2 sentadas estáticas (168). Con la secuencia de "
            "pausas 10+20+10 la punta simultánea de taller+P05+10 mandos es <= 33 plazas (<= 29 en "
            "pausa larga), dejando >= 51 plazas libres; y con un tercer servicio de comida (3 x 84 = "
            "252) caben operación, arranque (+70) e incluso las 20 visitas aparte (+50)."
        ),
        "condiciones_y_limites": [
            "La pausa larga de taller es de 20 min (apto para bocadillo/menú rápido en ventana 08:30-11:30); si todos los salientes comen menú completo tras el turno, rigen las 3 tandas de 45 min entre 13:00 y 15:15.",
            "Se excluye al vigilante de garita (necesita relevo puntual en su puesto) y las 2 personas de limpieza de mañana ubican su pausa en 11:30-14:00 fuera de la punta.",
            "Falta confirmar el horario real de catering/office (P <= 20 kW) para cubrir de 08:30 a 15:15.",
        ],
    }


def _simular_relevo_amplio(
    n_turno: int, n_presencial: int, solape_min: int, desfases: list[int]
) -> dict:
    """Igual lógica que validar_sup08.simular_relevo pero con horizonte ampliado [-120, 120]."""
    desde, hasta = -120, 120
    ocupacion = {r: dict.fromkeys(range(desde, hasta), 0) for r in sup.RECINTOS}
    entradas = dict.fromkeys(range(desde, hasta), 0)
    salidas = dict.fromkeys(range(desde, hasta), 0)
    f = sup.FASES_MIN

    def tramo(recinto: str, inicio: int, fin: int) -> None:
        for minuto in range(max(inicio, desde), min(fin, hasta)):
            ocupacion[recinto][minuto] += 1

    for persona in range(n_turno):
        desfase = desfases[persona % len(desfases)]
        puesto = desfase - (solape_min if persona < n_presencial else 0)
        marcha = puesto - f["marcha_vestuario_puesto"]
        vestuario = marcha - f["vestuario_entrada"]
        llegada = vestuario - f["aparcamiento_a_vestuario"]
        tramo("aparcamiento", llegada, vestuario)
        tramo("vestuario", vestuario, marcha)
        tramo("marcha", marcha, puesto)
        tramo("puesto", puesto, hasta)
        entradas[vestuario] += 1

        t = desfase
        tramo("puesto", desde, t)
        for recinto, fase in (
            ("marcha", "marcha_vestuario_puesto"),
            ("vestuario", "vestuario_antes_ducha"),
            ("ducha", "ducha"),
            ("vestuario", "vestuario_despues_ducha"),
        ):
            tramo(recinto, t, t + f[fase])
            t += f[fase]
        salidas[t] += 1
        tramo("aparcamiento", t, t + f["vestuario_a_aparcamiento"])

    minutos = range(desde, hasta)
    punta = {r: max(ocupacion[r].values()) for r in sup.RECINTOS}
    punta["en_taller"] = max(
        ocupacion["puesto"][t] + ocupacion["marcha"][t] for t in minutos
    )
    punta["en_edificio"] = max(
        sum(ocupacion[r][t] for r in sup.RECINTOS if r != "aparcamiento")
        for t in minutos
    )
    punta["en_recinto_con_aparcamiento"] = max(
        sum(ocupacion[r][t] for r in sup.RECINTOS) for t in minutos
    )
    punta["entradas_por_minuto"] = max(entradas.values())
    punta["salidas_por_minuto"] = max(salidas.values())
    return punta


def _punta_duchas_directa(desfases: list[int]) -> int:
    f = sup.FASES_MIN
    ini_ducha = f["marcha_vestuario_puesto"] + f["vestuario_antes_ducha"]
    fin_ducha = ini_ducha + f["ducha"]
    return max(
        sum(d + ini_ducha <= t < d + fin_ducha for d in desfases)
        for t in range(-120, 120)
    )


def _asignacion_ocho_grupos(desfases_8: tuple[int, ...], relevistas_desf: list[int]) -> dict:
    """Asigna los 105 titulares y 37 relevistas (tripulado, 10 mandos) a grupos y desfases."""
    grupos_tit = [
        {"grupo": f"G{i + 1}", "desfase_min": d, "personas": []}
        for i, d in enumerate(desfases_8)
    ]

    # Pool ordenado por competencia/función; se reparte de forma cíclica para equilibrar
    # entregas presenciales, parejas de mandos, P05 y zonas críticas.
    entrega = [
        ("CUL-03 lavadora 1", "culata_lavado", True),
        ("OP-70/80 térmico", "cig_op70_80_90", True),
        ("Calidad laboratorio SUP-03", "calidad_lab_sup03", True),
        ("Calidad verificador", "calidad_verificador", True),
        ("Coordinador de turno", "coordinador_turno", True),
        ("Mantenimiento eléctrico/CNC", "mant_electrico_cnc", True),
        ("CUL-03 lavadora 2", "culata_lavado", True),
    ]
    resto_competencias = [
        ("Mando de turno M1..M10", "mandos_p03", 10),
        ("Limpieza PB/P2/P3/aseos", "limpieza", 2),
        ("Muelle/auxiliares P05", "muelles_auxiliares_p05", 2),
        ("Almacén ENT/PT P05", "almacen_ent_pt_p05", 4),
        ("Mantenimiento mecánico/polivalente", "mantenimiento_resto", 3),
        ("Utillaje SUP-04", "utillaje_sup04", 1),
        ("Recepción Al (REC-AL)", "recepcion_al", 8),
        ("Culata y lavado (sin CUL-03)", "culata_lavado_resto", 41),
        ("Tapa (TAP-01..04)", "tapa", 13),
        ("Cigüeñal OP-20/60/110", "cig_op20_60_110", 4),
        ("Cigüeñal OP-10/120/130/140", "cig_op10_120_130_140", 7),
        ("Cigüeñal OP-30/50/100", "cig_op30_50_100", 2),
        ("Cigüeñal OP-90", "cig_op90", 1),
    ]

    idx = 0
    for etiqueta, comp, es_presencial in entrega:
        grupos_tit[idx % 8]["personas"].append(
            {"rol": etiqueta, "competencia": comp, "entrega_presencial": es_presencial}
        )
        idx += 1
    for etiqueta, comp, cant in resto_competencias:
        for _ in range(cant):
            grupos_tit[idx % 8]["personas"].append(
                {"rol": etiqueta, "competencia": comp, "entrega_presencial": False}
            )
            idx += 1

    resumen_grupos = []
    total_tit = 0
    total_pres = 0
    for g in grupos_tit:
        conteo = Counter(p["competencia"] for p in g["personas"])
        pres = sum(p["entrega_presencial"] for p in g["personas"])
        total_tit += len(g["personas"])
        total_pres += pres
        resumen_grupos.append(
            {
                "grupo": g["grupo"],
                "desfase_min": g["desfase_min"],
                "total_personas": len(g["personas"]),
                "entrega_presencial": pres,
                "por_competencia": dict(sorted(conteo.items())),
            }
        )

    assert total_tit == 105
    assert total_pres == sum(sup.ENTREGA_PRESENCIAL.values())
    # Comprueba que las entregas presenciales quedan distribuidas (máximo 1 por grupo)
    assert max(g["entrega_presencial"] for g in resumen_grupos) == 1
    # Comprueba que las 5 parejas de mandos no concentran más de 2 mandos en un mismo grupo
    assert max(g["por_competencia"].get("mandos_p03", 0) for g in resumen_grupos) <= 2

    conteo_rel = Counter(relevistas_desf)
    return {
        "titulares_total": total_tit,
        "relevistas_total": len(relevistas_desf),
        "grupos_titulares": resumen_grupos,
        "relevistas_por_desfase_min": {
            str(d): conteo_rel[d] for d in sorted(conteo_rel)
        },
        "reglas_reparto": [
            "Las 7 entregas presenciales de 10 min quedan repartidas una por grupo (G1..G7).",
            "Las 5 parejas de mandos (M1-M2..M9-M10) se alternan entre grupos para evitar relevos simultáneos de la misma pareja.",
            "Los 37 relevistas conservan sus desfases [-56, -48, -40, +40, +48, +56] min sin solaparse con los titulares reespaciados en [-28, +28].",
        ],
    }


def _duchas_y_taquillas() -> dict:
    """Analiza duchas por reparto/competencias y taquillas según RD 486/1997."""
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    man_casos = man.calcular()["casos"]
    p07_casos = p07.calcular()["casos"][str(MANDOS_REF)]["alternativas"]
    dot_existente = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)
    duchas_exist = dot_existente["duchas_total"]
    cap_duchas_h = dot_existente["duchas_h"] + 1
    cap_duchas_m = dot_existente["duchas_m"] + 1
    entrega_n = sum(sup.ENTREGA_PRESENCIAL.values())
    cap_tornos = sup.TORNOS_POR_SENTIDO * sup.PERSONAS_POR_TORNO_MIN

    resultados_alt = {}
    for alt in ALT_LISTA:
        p02_rel = [
            g["relevistas_por_turno"]
            for k, g in p02["grupos"].items()
            if k != "conductores"
        ]
        m_rel = [g["relevistas_por_turno"] for g in man_casos[alt]["grupos"].values()]
        rel_desf = rel.desfases_turno(p02_rel + m_rel)
        n = p07_casos[alt]["turno_taquilla_asumido"]
        dot_req = sup.dotacion_fija(n)

        comparativa_grupos = {}
        for cfg_name, desf in CONFIGS_GRUPOS.items():
            pers = sup.desfases_personas(n, desf, rel_desf)
            punta = _simular_relevo_amplio(n, entrega_n, 10, pers)
            cola_opt = p07.cola_duchas(n, pers, entrega_n, capacidad=duchas_exist)
            por_sexo = {}
            for rep_name, frac in sup.FRACCIONES_HOMBRES.items():
                h_n = math.ceil(n * frac)
                m_n = n - h_n
                rel_h = round(len(rel_desf) * h_n / n)
                ent_h = round(entrega_n * h_n / n)
                ph = sup.desfases_personas(h_n, desf, rel_desf[:rel_h])
                pm = sup.desfases_personas(m_n, desf, rel_desf[rel_h:])
                ch = p07.cola_duchas(h_n, ph, ent_h, cap_duchas_h)
                cm = p07.cola_duchas(m_n, pm, entrega_n - ent_h, cap_duchas_m)
                por_sexo[rep_name] = {
                    "punta_duchas_h": _punta_duchas_directa(ph),
                    "punta_duchas_m": _punta_duchas_directa(pm),
                    "espera_max_h_min": ch["espera_max_min"],
                    "espera_max_m_min": cm["espera_max_min"],
                    "vestuario_total_plazas": ch["punta_vestuario_total"]
                    + cm["punta_vestuario_total"],
                    "recinto_suma_puntas": ch["punta_recinto_con_aparcamiento"]
                    + cm["punta_recinto_con_aparcamiento"],
                }

            vest_plazas = max(v["vestuario_total_plazas"] for v in por_sexo.values())
            vest_cola_m2 = round(vest_plazas * sup.M2_VESTUARIO_PERSONA, 1)
            huella_comp = round(p07_casos[alt]["taquillas"]["demanda"] * HUELLA_TAQUILLA_M2, 1)
            resultados_cfg = {
                "num_grupos_titulares": len(desf),
                "desfases_min": list(desf),
                "punta_duchas_unisex": punta["ducha"],
                "deficit_duchas_unisex": max(0, punta["ducha"] - duchas_exist),
                "punta_vestuario_sin_cola": punta["vestuario"],
                "espera_opt_16_duchas_min": cola_opt["espera_max_min"],
                "tornos_margen_entrada": cap_tornos - punta["entradas_por_minuto"],
                "tornos_margen_salida_opt": cap_tornos - cola_opt["salidas_min_max"],
                "por_sexo_sobre_16_duchas": por_sexo,
                "vestuario_con_cola_y_taquillas_completas_m2": round(
                    vest_cola_m2 + huella_comp, 1
                ),
                "margen_vestuario_sobre_230_m2": round(
                    sup.AREA_VESTUARIOS_M2 - (vest_cola_m2 + huella_comp), 1
                ),
            }
            comparativa_grupos[cfg_name] = resultados_cfg

        resultados_alt[alt] = {
            "turno": n,
            "relevistas": len(rel_desf),
            "titulares": n - len(rel_desf),
            "dotacion_insst_estatica": {
                "duchas": dot_req["duchas_total"],
                "duchas_m2": dot_req["superficie_duchas_requerida_m2"],
                "aseos_pb_con_visitas_m2": sup.superficie_aseos_pb(dot_req),
                "inodoros_taller": dot_req["inodoros_total"],
                "urinarios": dot_req["urinarios_total"],
                "lavabos": dot_req["lavabos_total"],
            },
            "escenarios_grupos": comparativa_grupos,
        }

    # Asignación explícita de personas y competencias en la referencia tripulada
    p02_rel_ref = [
        g["relevistas_por_turno"] for k, g in p02["grupos"].items() if k != "conductores"
    ]
    m_rel_ref = [
        g["relevistas_por_turno"] for g in man_casos[ALT_REF]["grupos"].values()
    ]
    rel_desf_ref = rel.desfases_turno(p02_rel_ref + m_rel_ref)
    asignacion_ref = _asignacion_ocho_grupos(
        CONFIGS_GRUPOS["ocho_sin_solape_paso8"], rel_desf_ref
    )

    # Revisión de taquillas por colectivo conforme a RD 486/1997 Anexo V-A.2 (sin doble cómputo)
    taq_ref = p07_casos[ALT_REF]["taquillas"]
    cuadro = datos.load(
        p02["base_nomina"]["clave"].split("#")[0],
        pointer=p02["base_nomina"]["clave"].split("#")[1],
    )
    directos_tit = sum(
        cuadro["roles"][r]["personas_nomina"] for r in ("culata", "tapa", "ciguenal")
    )
    directos_rel = sum(
        p02["grupos"][k]["nomina_reserva_ausencias"]["personas_nomina"]
        for k in (
            "recepcion_al",
            "culata_lavado",
            "tapa",
            "cig_op20_60_110",
            "cig_op10_120_130_140",
            "cig_op30_50_100",
            "cig_op70_80_90",
        )
    )
    mant_tit = sum(
        cuadro["roles"][r]["personas_nomina"]
        for r in ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")
    )
    mant_rel = p02["grupos"]["mantenimiento_multiespecialidad"][
        "nomina_reserva_ausencias"
    ]["personas_nomina"]
    calidad_tit = (
        cuadro["roles"]["calidad_lab_sup03"]["personas_nomina"]
        + cuadro["roles"]["calidad_verificador"]["personas_nomina"]
    )
    calidad_rel = p02["grupos"]["calidad_laboratorio_verificador"][
        "nomina_reserva_ausencias"
    ]["personas_nomina"]
    uti_tit = cuadro["roles"]["utillaje_sup04"]["personas_nomina"]
    coord_tit = cuadro["roles"]["coordinador_turno"]["personas_nomina"]
    uti_coord_rel = p02["grupos"]["utillaje_coordinacion"][
        "nomina_reserva_ausencias"
    ]["personas_nomina"]

    desglose_exacto = {
        "directos_titulares": directos_tit,
        "directos_relevistas": directos_rel,
        "mantenimiento_titulares": mant_tit,
        "mantenimiento_relevistas": mant_rel,
        "utillaje_sup04_titulares": uti_tit,
        "calidad_lab_verif_titulares": calidad_tit,
        "calidad_lab_verif_relevistas": calidad_rel,
        "coordinador_titulares": coord_tit,
        "utillaje_coord_relevistas": uti_coord_rel,
        "manutencion_p05_tripulado": taq_ref["manutencion_p05"],
        "mandos_p03": taq_ref["mandos"],
        "limpieza": taq_ref["limpieza"],
    }
    assert sum(desglose_exacto.values()) == taq_ref["demanda"]

    simples_posibles = taq_ref["mandos"] + calidad_tit + calidad_rel + coord_tit
    dobles_obligatorias = taq_ref["demanda"] - simples_posibles
    huella_todas_dobles_m2 = round(taq_ref["demanda"] * HUELLA_TAQUILLA_M2, 1)
    huella_mixta_m2 = round(
        (dobles_obligatorias + math.ceil(simples_posibles / TAQUILLAS_POR_COLUMNA_SIMPLE))
        * HUELLA_TAQUILLA_M2,
        1,
    )
    demanda_auto2 = p07_casos["automatico_2_residuales"]["taquillas"]["demanda"]

    obligatorias_dict = {
        "taller_directo_y_relevistas": directos_tit + directos_rel,
        "mantenimiento_y_relevistas": mant_tit + mant_rel,
        "utillaje_sup04": uti_tit,
        "utillaje_coord_relevistas": uti_coord_rel,
        "limpieza_propia_o_contrata_equivalente": taq_ref["limpieza"],
        "manutencion_p05_tripulado": taq_ref["manutencion_p05"],
    }
    assert sum(obligatorias_dict.values()) == dobles_obligatorias

    colectivos_ref = {
        "ya_excluidos_sin_ropa_especial_ni_vestuario_taller": {
            "oficinas_operacion": p07_casos[ALT_REF]["oficina"],
            "oficinas_arranque": p07_casos[ALT_REF]["oficina"]
            + ing_mod.calcular()["arranque_unico"][
                "refuerzo_temporal_personas_si_un_ano"
            ],
            "visitas_simultaneas": serv_mod.calcular()["p07"][
                "visitantes_simultaneos_hipotesis"
            ],
            "vigilancia_garita_rotacion": 5,
            "criterio_rd486": "Anexo V-A.2.3.º: sin ropa especial de trabajo bastan colgadores o armarios.",
        },
        "obligatoria_doble_en_vestuario_taller": {
            **obligatorias_dict,
            "subtotal": dobles_obligatorias,
        },
        "individual_obligatoria_posible_simple_si_sin_suciedad": {
            "mandos_p03": taq_ref["mandos"],
            "calidad_lab_y_verif_con_relevistas": calidad_tit + calidad_rel,
            "coordinacion_turno": coord_tit,
            "subtotal": simples_posibles,
            "ahorro_huella_si_2_alturas_m2": round(
                huella_todas_dobles_m2 - huella_mixta_m2, 1
            ),
        },
    }

    return {
        "duchas_existentes": duchas_exist,
        "cap_duchas_por_sexo_existente": {"H_mas_acc": cap_duchas_h, "M_mas_acc": cap_duchas_m},
        "alternativas": resultados_alt,
        "asignacion_referencia_tripulado_8g": asignacion_ref,
        "taquillas_auditoria_rd486": {
            "capacidad_diseno": taq_ref["capacidad"],
            "demanda_tripulado": taq_ref["demanda"],
            "deficit_tripulado_plazas": taq_ref["demanda"] - taq_ref["capacidad"],
            "demanda_auto_2_residuales": demanda_auto2,
            "deficit_auto_2_plazas": demanda_auto2 - taq_ref["capacidad"],
            "demanda_sin_simples_si_fuera_vestuario_sucio": dobles_obligatorias,
            "deficit_solo_dobles_en_taller": dobles_obligatorias - taq_ref["capacidad"],
            "desglose_exacto_tripulado": desglose_exacto,
            "colectivos": colectivos_ref,
            "huella_todas_dobles_m2": huella_todas_dobles_m2,
            "huella_mixta_dobles_y_simples_2_alturas_m2": huella_mixta_m2,
            "cabe_mobiliario_en_230_m2_con_8g_sin_solape": (
                resultados_alt[ALT_REF]["escenarios_grupos"]["ocho_sin_solape_paso8"][
                    "margen_vestuario_sobre_230_m2"
                ]
                >= 0
            ),
        },
        "decision": (
            "Reespaciar los ocho grupos titulares de [-35,+35] (paso 10) a [-28,+28] (paso 8) evita "
            "el choque con los relevistas de ±40 min y baja la punta simultánea de duchas de 20 a 14 "
            "(<= 16 existentes, déficit 0 unisex) y la de vestuario de 46 a 40. Con reparto 70H/30M "
            "quedan 10 H frente a 9 cabinas (8 min de espera para 1 persona/grupo); solo 10 grupos "
            "([-65,-31..+32,+65]) eliminan también esa espera en ambos sexos. En taquillas, RD 486/1997 "
            "exige taquilla individual con llave a toda la nómina física (499 en tripulado, 478 en "
            "auto-2): ya están excluidos oficinas, visitas y garita. El déficit de 126 es de mobiliario "
            "y no exige ampliar SUP-08: con 8 grupos sin solape las 499 taquillas dobles (99,8 m²) más "
            "el vestuario de cola (82 m²) dejan +48,2 m² en los 230 m² existentes (hasta +53,2 m² si "
            "los 51 puestos de mando/calidad/coordinación usan taquillas simples de dos alturas). "
            "Sigue siendo necesario reasignar 15,3 m² internos solo si se aplica el ratio estático "
            "INSST para n=142 (20 duchas, 11 inodoros, 18 lavabos) en lugar de la punta simultánea."
        ),
    }


def _aparcamiento() -> dict:
    """Contrasta la regla estática de 2 turnos completos frente al análisis minuto a minuto."""
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    man_casos = man.calcular()["casos"]
    p07_casos = p07.calcular()["casos"][str(MANDOS_REF)]["alternativas"]
    oficina_op = p07_casos[ALT_REF]["oficina"]
    refuerzo = ing_mod.calcular()["arranque_unico"][
        "refuerzo_temporal_personas_si_un_ano"
    ]
    oficina_arr = oficina_op + refuerzo
    vigilancia = serv_mod.calcular()["p07"]["vigilancia_simultanea"]
    visitas = serv_mod.calcular()["p07"]["visitantes_simultaneos_hipotesis"]

    p02_rel = [
        g["relevistas_por_turno"] for k, g in p02["grupos"].items() if k != "conductores"
    ]
    m_rel = [g["relevistas_por_turno"] for g in man_casos[ALT_REF]["grupos"].values()]
    rel_desf = rel.desfases_turno(p02_rel + m_rel)
    n_ref = p07_casos[ALT_REF]["turno_taquilla_asumido"]
    entrega_n = sum(sup.ENTREGA_PRESENCIAL.values())
    f = sup.FASES_MIN

    # Sensibilidad a retrasos uniformes de salida en el relevo de las 14:00
    retrasos = {}
    for cfg_name in ("ocho_actual_paso10", "ocho_sin_solape_paso8"):
        desf = CONFIGS_GRUPOS[cfg_name]
        pers = sup.desfases_personas(n_ref, desf, rel_desf)
        arr = []
        dep_base = []
        for i, d in enumerate(pers):
            puesto = d - (10 if i < entrega_n else 0)
            arr.append(
                puesto
                - f["marcha_vestuario_puesto"]
                - f["vestuario_entrada"]
                - f["aparcamiento_a_vestuario"]
            )
            dep_base.append(
                d
                + f["marcha_vestuario_puesto"]
                + f["vestuario_antes_ducha"]
                + f["ducha"]
                + f["vestuario_despues_ducha"]
                + f["vestuario_a_aparcamiento"]
            )
        filas = {}
        for delay in RETRASOS_SALIDA_MIN:
            dep = [b + delay for b in dep_base]
            pk = max(
                sum(t >= a for a in arr) + sum(t < b for b in dep)
                for t in range(min(arr), max(dep) + 1)
            )
            esc = {}
            for alpha in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR):
                dem_op = math.ceil((pk + oficina_op + vigilancia) * alpha)
                dem_arr = math.ceil((pk + oficina_arr + vigilancia) * alpha)
                esc[str(alpha)] = {
                    "operacion": dem_op,
                    "arranque": dem_arr,
                    "arranque_con_20_visitas": dem_arr + visitas,
                    "margen_273_op": OFERTA_PLAZAS_CON_ACERA - dem_op,
                    "margen_273_arr": OFERTA_PLAZAS_CON_ACERA - dem_arr,
                    "margen_273_arr_con_visitas": OFERTA_PLAZAS_CON_ACERA
                    - (dem_arr + visitas),
                }
            filas[str(delay)] = {"punta_recinto": pk, "demanda": esc}
        retrasos[cfg_name] = filas

    # Resumen estático frente a dinámico para las tres alternativas
    resumen_estatico = {
        alt: {
            "operacion_alpha_085": p07_casos[alt]["parking"]["0.85"]["demanda"],
            "margen_273_op_085": p07_casos[alt]["parking"]["0.85"]["margen_273"],
            "arranque_alpha_085": p07_casos[alt]["parking_arranque_12_temporales"]["0.85"],
            "margen_273_arr_085": OFERTA_PLAZAS_CON_ACERA
            - p07_casos[alt]["parking_arranque_12_temporales"]["0.85"],
            "arranque_alpha_100": p07_casos[alt]["parking_arranque_12_temporales"]["1.0"],
            "margen_334_arr_100": OFERTA_PLAZAS_AMPLIADA
            - p07_casos[alt]["parking_arranque_12_temporales"]["1.0"],
        }
        for alt in ALT_LISTA
    }

    return {
        "oferta_banda_sur_base": OFERTA_PLAZAS_BASE,
        "oferta_banda_sur_con_acera": OFERTA_PLAZAS_CON_ACERA,
        "oferta_banda_ampliada": OFERTA_PLAZAS_AMPLIADA,
        "regla_estatica_dos_turnos_completos": resumen_estatico,
        "sensibilidad_retrasos_salida_14h_tripulado": retrasos,
        "decision": (
            "Se sustituye la regla estática de dos turnos completos + visitas simultáneas como "
            "requisito de obra por la comprobación minuto a minuto con 8 grupos de relevo, "
            "relevistas desfasados y visitas fuera de la franja 13:30-14:30. Con ello caben las "
            "273 plazas actuales sin ampliar la parcela en operación y en arranque, incluso con "
            "retrasos uniformes de hasta +45 min a alpha=0,85 (margen +12 en arranque). A alpha=1,00 "
            "caben en arranque sin retraso (+10 con paso 8; +17 con paso 10, hasta +10 min de retraso). "
            "La banda ampliada de 334 plazas solo se activa "
            "como contingencia si el emplazamiento elegido exige urbanísticamente la cota "
            "estática o si no se mantiene el control de citas de visitas."
        ),
        "condiciones_operativas": [
            "Mantener los 8 grupos de cambio de turno y el desfase de relevistas en los tres turnos.",
            "Separar las citas de visitas externas (09:00-13:00) del relevo de las 14:00 (sin solape en 13:30-14:30).",
            "Ante retrasos colectivos >= 10 min (paso 8) o > 15 min (paso 10) con alpha=1,00 en arranque o coincidencia de contratas puntuales, aplicar control de acceso previo y descontar sus vehículos del margen de la franja.",
        ],
    }


def _servicios_diurnos() -> dict:
    """Construye el cuadrante anual de recepción y evalúa anfitriones para 4 grupos simultáneos."""
    cal = prog.construir_calendario_anual_2025()
    fechas = cal["fechas_abiertas"]
    n_dias = len(fechas)
    serv = serv_mod.calcular()
    ing = ing_mod.calcular()
    ausencia = serv["parametros"]["ausencia"]
    jornada_h = serv["parametros"]["jornada_h"]
    h_dia = 8.0
    dias_persona_sin_abs = jornada_h / h_dia  # 221,75 días/año (13,25 días libres extra sobre 235)
    dias_ajuste_extra = round(n_dias - dias_persona_sin_abs)  # 13 días laborables fuera de agosto

    # Asignación determinista de vacaciones/días de ajuste no solapados para las 2 recepcionistas
    # (R1 descansa en las primeras 13 fechas abiertas elegidas lejos de R2; ambas alternan PB y P3).
    dias_libres_r1 = set(fechas[i * 18] for i in range(dias_ajuste_extra))
    dias_libres_r2 = set(fechas[9 + i * 18] for i in range(dias_ajuste_extra))
    assert not (dias_libres_r1 & dias_libres_r2)

    cuadrante_resumen = {
        "pb_cubierto_por_r1": 0,
        "pb_cubierto_por_r2": 0,
        "dias_ambas_presentes_apoyo_p3": 0,
        "dias_descubiertos_sin_ausencia": 0,
    }
    turno_pb_plan = []
    for idx, f in enumerate(fechas):
        r1_disp = f not in dias_libres_r1
        r2_disp = f not in dias_libres_r2
        if r1_disp and r2_disp:
            en_pb = "R1" if idx % 2 == 0 else "R2"
            cuadrante_resumen["dias_ambas_presentes_apoyo_p3"] += 1
        elif r1_disp:
            en_pb = "R1"
        elif r2_disp:
            en_pb = "R2"
        else:
            en_pb = None
            cuadrante_resumen["dias_descubiertos_sin_ausencia"] += 1
        if en_pb == "R1":
            cuadrante_resumen["pb_cubierto_por_r1"] += 1
        elif en_pb == "R2":
            cuadrante_resumen["pb_cubierto_por_r2"] += 1
        turno_pb_plan.append(en_pb)

    assert cuadrante_resumen["dias_descubiertos_sin_ausencia"] == 0

    # Simulación de ausencias imprevistas (recepción + pools de anfitriones)
    pools = {
        "direccion_rrhh_ctrl_prev": 4,
        "servicios_sin_rec_ni_adm": 8,
        "servicios_sin_recepcion": 10,
        "ingenieria_base": ing["recomendacion"]["personas"],
        "servicios_sin_rec_mas_ing_base": 10 + ing["recomendacion"]["personas"],
        "servicios_sin_rec_mas_ing_arranque": 10
        + ing["recomendacion"]["personas"]
        + ing["arranque_unico"]["refuerzo_temporal_personas_si_un_ano"],
    }
    rng = random.Random(SEMILLA_DIURNO)
    p_baja_no_prog = ausencia
    p_pres_diaria = jornada_h * (1 - ausencia) / (n_dias * h_dia)
    dias_sin_rec_propia = []
    dias_con_apoyo_adm = 0
    for _ in range(REPLICAS_DIURNO):
        sin_rec = 0
        for f in fechas:
            r1 = (f not in dias_libres_r1) and (rng.random() >= p_baja_no_prog)
            r2 = (f not in dias_libres_r2) and (rng.random() >= p_baja_no_prog)
            if not (r1 or r2):
                sin_rec += 1
                if rng.random() >= p_baja_no_prog or rng.random() >= p_baja_no_prog:
                    dias_con_apoyo_adm += 1
        dias_sin_rec_propia.append(sin_rec)

    def prob_al_menos_k(n_pool: int, k: int, p: float) -> float:
        return sum(
            math.comb(n_pool, i) * (p**i) * ((1 - p) ** (n_pool - i))
            for i in range(k, n_pool + 1)
        )

    disponibilidad_anfitriones = {}
    horas_anf = serv["visitas"]["anfitrion_h_anuales"]
    cap_persona_h = serv["parametros"]["capacidad_h_persona"]
    for nombre, n_pool in pools.items():
        disponibilidad_anfitriones[nombre] = {
            "personas": n_pool,
            "prob_4_presentes_dia_pct": round(
                100 * prob_al_menos_k(n_pool, 4, p_pres_diaria), 3
            ),
            "carga_200h_sobre_capacidad_pct": round(
                100 * horas_anf / (n_pool * cap_persona_h), 2
            ),
        }

    # Impacto en P2 si los 4 anfitriones proceden de P3 con plantilla de arranque (22 puestos P2 + 20 visitas)
    aseos_p2_con_4_anf = sup.aseos_oficinas({"P2": 22 + 4})["P2"]

    return {
        "calendario_referencia": cal["anio"],
        "dias_abiertos": n_dias,
        "recepcion_pb": {
            "personas_nomina": 2,
            "horas_puesto_anual": n_dias * h_dia,
            "capacidad_1_persona_sin_ausencia_h": jornada_h,
            "capacidad_2_personas_con_ausencia_h": round(2 * cap_persona_h, 2),
            "margen_anual_h": round(2 * cap_persona_h - n_dias * h_dia, 2),
            "cuadrante_nominal_sin_ausencia": cuadrante_resumen,
            "simulacion_ausencias": {
                "replicas": REPLICAS_DIURNO,
                "dias_ambas_ausentes_media_ano": round(
                    sum(dias_sin_rec_propia) / REPLICAS_DIURNO, 2
                ),
                "dias_ambas_ausentes_max_ano": max(dias_sin_rec_propia),
                "cobertura_por_adm_p3_pct": round(
                    100
                    * dias_con_apoyo_adm
                    / max(1, sum(dias_sin_rec_propia)),
                    2,
                ),
            },
            "escalonamiento_grupos_mostrador": [
                "09:00-09:30",
                "09:30-10:00",
                "10:00-10:30",
                "10:30-11:00",
            ],
            "regla_pausa": "Alternancia entre R1 y R2 (o apoyo de administración P3 cuando solo hay una persona en planta).",
        },
        "anfitriones_4_grupos": {
            "grupos_anuales": serv["visitas"]["grupos_anuales_hipotesis"],
            "horas_anfitrion_anuales": horas_anf,
            "prob_presencia_individual_diaria": round(p_pres_diaria, 4),
            "pools": disponibilidad_anfitriones,
            "aforo_salas_reunion_p2": {
                "personas_4_grupos_con_anfitrion": 24,
                "superficie_reuniones_m2": 95.0,
                "m2_por_persona": round(95.0 / 24, 2),
            },
            "aseos_p2_con_arranque_y_4_anfitriones_de_p3": {
                "personas": aseos_p2_con_4_anf["personas"],
                "inodoros": aseos_p2_con_4_anf["inodoros"],
                "urinarios": aseos_p2_con_4_anf["urinarios"],
                "lavabos": aseos_p2_con_4_anf["lavabos"],
                "superficie_requerida_m2": aseos_p2_con_4_anf[
                    "superficie_requerida_m2"
                ],
                "superficie_disponible_m2": 50.0,
                "cabe": aseos_p2_con_4_anf["superficie_requerida_m2"] <= 50.0,
            },
        },
        "decision": (
            "Las dos personas de recepción cubren los 235 días laborables de 08:00 a 16:00 sin "
            "descubiertos nominales (con 13 días de ajuste escalonados fuera de agosto y alternancia "
            "PB/P3); ante ausencia simultánea imprevista (3,22 días/año de media en simulación, "
            "99,57 % cubiertos por administración P3). Para 4 grupos simultáneos de 5 visitantes se designa un pool "
            "mixto de servicios sin recepción (10) e ingeniería base (16): probabilidad >= 99,99 % "
            "de contar con 4 anfitriones presentes (solo el 0,47 % de su capacidad anual). Los "
            "grupos se reciben escalonados cada 30 min (09:00-11:00) y las 24 personas caben en "
            "los 95 m² de reuniones de P2 (3,96 m²/persona); los aseos de P2 siguen cabiendo "
            "(43,4 m² <= 50 m², +1 lavabo si los 4 anfitriones suben de P3 en arranque)."
        ),
    }


def calcular() -> dict:
    return {
        "comedor": _comedor(),
        "duchas_y_taquillas": _duchas_y_taquillas(),
        "aparcamiento": _aparcamiento(),
        "servicios_diurnos": _servicios_diurnos(),
    }


def main() -> None:
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO}")


if __name__ == "__main__":
    main()
