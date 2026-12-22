"""Resuelve el Bloque D (SUP-08, aparcamiento y servicios diurnos) sin ampliar envolvente.

Reutiliza las entradas de P02, P03, P04, P05 y P07 y publica
`data/distribucion-planta/resultados/bloque-d-sup08-u45.json` en SQLite.
"""

from __future__ import annotations

import heapq
import math
import random
import sys
from collections import Counter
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

MANDOS_REF = 10
ALT_REF = "tripulado_3_residuales_4_almacen"
ALT_LISTA = (
    "automatico_2_residuales",
    "automatico_3_residuales",
    "tripulado_2_residuales_4_almacen",
    ALT_REF,
)

CONFIGS_GRUPOS = {
    "ocho_actual_paso10": tuple(range(-35, 36, 10)),
    "ocho_sin_solape_paso8": tuple(range(-28, 29, 8)),
    "ocho_sin_solape_paso9": (-31, -22, -13, -4, 5, 14, 23, 32),
    "diez_sin_espera_sexo": (-65, -31, -22, -13, -4, 5, 14, 23, 32, 65),
}

RETRASOS_SALIDA_MIN = (0, 10, 15, 20, 30, 45)
COMEDOR_MENU_MIN = 45
HORIZONTE_COMEDOR_MIN = 720  # 06:00 a 18:00 (cubre pausas de mañana, tarde y comidas salientes)

REPLICAS_DIURNO = 500
SEMILLA_DIURNO = 202612
HUELLA_TAQUILLA_M2 = 0.40 * 0.50
TAQUILLAS_POR_COLUMNA_SIMPLE = 2
OFERTA_PLAZAS_BASE = 274
OFERTA_PLAZAS_CON_ACERA = 273
OFERTA_PLAZAS_AMPLIADA = 334


def _fmt_hhmm(min_desde_0600: int) -> str:
    return f"{6 + min_desde_0600 // 60:02d}:{min_desde_0600 % 60:02d}"


def _intervalos_pausa_grupo(grupo: dict) -> list[tuple[int, int]]:
    tit = [
        tuple(r["pausa_titular"])
        for f in grupo["secuencia_min_desde_inicio"]
        for r in f["rondas"]
    ]
    relev = [tuple(p["pausa"]) for r in grupo["pausas_relevista"] for p in r]
    return tit + relev


def _intervalos_pausa_secuencia(sec: dict) -> list[tuple[int, int]]:
    tit = [tuple(r["pausa_titular"]) for f in sec["titulares"] for r in f["rondas"]]
    relev = [tuple(p["pausa"]) for r in sec["relevistas"] for p in r]
    return tit + relev


def _relevistas_turno(p02: dict, man_caso: dict) -> list[int]:
    p02_rel = [
        g["relevistas_por_turno"] for k, g in p02["grupos"].items() if k != "conductores"
    ]
    m_rel = [g["relevistas_por_turno"] for g in man_caso["grupos"].values()]
    return rel.desfases_turno(p02_rel + m_rel)


def _entradas_salidas_con_cola_duchas(
    n: int,
    desf: tuple[int, ...],
    rel_desf: list[int],
    entrega_n: int,
    frac_hombres: float,
    cap_h: int,
    cap_m: int,
    extra_post_ducha_min: int = 0,
) -> tuple[list[int], list[int], list[int]]:
    """Entradas al aparcamiento, salidas de vestuario (tras cola de duchas) y salidas al aparcamiento."""
    f = sup.FASES_MIN
    h_n = math.ceil(n * frac_hombres)
    m_n = n - h_n
    rel_h = round(len(rel_desf) * h_n / n)
    ent_h = round(entrega_n * h_n / n)
    ph = sup.desfases_personas(h_n, desf, rel_desf[:rel_h])
    pm = sup.desfases_personas(m_n, desf, rel_desf[rel_h:])

    arr_parking: list[int] = []
    salidas_vestuario: list[int] = []
    dep_parking: list[int] = []
    for pers, ent, cap in ((ph, ent_h, cap_h), (pm, entrega_n - ent_h, cap_m)):
        libres = [-1000] * cap
        heapq.heapify(libres)
        for i in sorted(range(len(pers)), key=lambda x: pers[x]):
            d = pers[i]
            llegada = d + f["marcha_vestuario_puesto"] + f["vestuario_antes_ducha"]
            ini = max(llegada, heapq.heappop(libres))
            fin = ini + f["ducha"]
            heapq.heappush(libres, fin)
            t_vest = fin + f["vestuario_despues_ducha"]
            salidas_vestuario.append(t_vest)
            dep_parking.append(t_vest + extra_post_ducha_min + f["vestuario_a_aparcamiento"])
        for i, d in enumerate(pers):
            puesto = d - (10 if i < ent else 0)
            arr_parking.append(
                puesto
                - f["marcha_vestuario_puesto"]
                - f["vestuario_entrada"]
                - f["aparcamiento_a_vestuario"]
            )
    return arr_parking, sorted(salidas_vestuario), dep_parking


def _apoyo_sup08_programa() -> dict:
    """Extrae el desglose de SUP-08 desde encaje-espacial-iu.json."""
    apoyos = datos.load(sup.ENCAJE_ESPACIAL, pointer="/programa_espacial/apoyos")
    return next(a for a in apoyos if a["id"] == "SUP-08")


def _comedor() -> dict:
    """Construye la línea temporal continua minuto a minuto (06:00-18:00) del comedor SUP-08."""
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

    base_p02 = (
        p02["hipotesis"]["puestos_directos"]
        + p02["hipotesis"]["puestos_indirectos_cov4"]
        + p02["totales"]["relevistas_por_turno"]
    )
    cond_p02 = (
        p02["grupos"]["conductores"]["titulares_por_turno"]
        + p02["grupos"]["conductores"]["relevistas_por_turno"]
    )
    primero_man_base = sum(
        g["relevistas_por_turno"] for k, g in p02["grupos"].items() if k != "conductores"
    )
    entrega_n = sum(sup.ENTREGA_PRESENCIAL.values())
    dot_exist = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)
    cap_h = dot_exist["duchas_h"] + 1
    cap_m = dot_exist["duchas_m"] + 1
    desf_8 = CONFIGS_GRUPOS["ocho_sin_solape_paso8"]

    aseos_taller = datos.load(sup.ENCAJE_COMERCIAL, pointer="/aseos_taller")
    ida_max_sup08_s = max(r["antes"]["ida_s"] for r in aseos_taller["rutas"])

    alternativas = {}
    for alt in ALT_LISTA:
        en_pausa = [0] * HORIZONTE_COMEDOR_MIN
        en_larga = [0] * HORIZONTE_COMEDOR_MIN

        def sumar_pausa(a: int, b: int, base: int) -> None:
            for t in range(max(0, a + base), min(HORIZONTE_COMEDOR_MIN, b + base)):
                en_pausa[t] += 1
                if b - a == max(rel.PAUSAS):
                    en_larga[t] += 1

        # Combina las pausas reales del turno de mañana (base 0) y del turno de tarde (base 480)
        # sin reiniciar a 0 el índice de relevistas de manutención.
        for shift_base in (0, rel.TURNO):
            for k, g in p02["grupos"].items():
                if k == "conductores":
                    continue
                for a, b in _intervalos_pausa_grupo(g):
                    sumar_pausa(a, b, shift_base)
            primero = primero_man_base
            for g in man_casos[alt]["grupos"].values():
                sec = rel.secuencia(g["titulares_por_turno"], rel.PAUSAS, primero)
                primero += g["relevistas_por_turno"]
                for a, b in _intervalos_pausa_secuencia(sec):
                    sumar_pausa(a, b, shift_base)
            for par in mandos_org["parejas_suplentes"]:
                for pm in par["pausas"]:
                    ini = pm["intervalo_min"][0] + rel.VIAJE + rel.ENTREGA + rel.VIAJE_TITULAR
                    fin = ini + pm["pausa_min"]
                    sumar_pausa(ini, fin, shift_base)

        turnos_man = sum(
            g["titulares_por_turno"] + g["relevistas_por_turno"]
            for g in man_casos[alt]["grupos"].values()
        )
        n_turno = base_p02 - cond_p02 + turnos_man + MANDOS_REF + limpieza_m
        rel_desf = _relevistas_turno(p02, man_casos[alt])

        # Llegadas individuales al comedor tras fin de puesto + marcha + vestuario + ducha (cola 70/30)
        _, salidas_vest, _ = _entradas_salidas_con_cola_duchas(
            n_turno,
            desf_8,
            rel_desf,
            entrega_n,
            sup.FRACCIONES_HOMBRES["70H_30M_industrial"],
            cap_h,
            cap_m,
        )
        llegadas_comedor = [rel.TURNO + sv for sv in salidas_vest]

        # Línea temporal continua FIFO (06:00-18:00): visitas 12:00-12:45, oficina 13:00-13:45,
        # y cada saliente entra en el primer minuto >= salida de vestuario con asiento los 45 min.
        occ_fifo = list(en_pausa)
        for t in range(360, 360 + COMEDOR_MENU_MIN):  # 12:00-12:45 visitas
            occ_fifo[t] += visitas
        for t in range(420, 420 + COMEDOR_MENU_MIN):  # 13:00-13:45 oficina arranque
            occ_fifo[t] += oficina_arr
        esperas_fifo = []
        fines_fifo = []
        for ex in llegadas_comedor:
            t = ex
            while t + COMEDOR_MENU_MIN < HORIZONTE_COMEDOR_MIN and any(
                occ_fifo[u] + 1 > aforo for u in range(t, t + COMEDOR_MENU_MIN)
            ):
                t += 1
            assert t + COMEDOR_MENU_MIN < HORIZONTE_COMEDOR_MIN
            for u in range(t, t + COMEDOR_MENU_MIN):
                occ_fifo[u] += 1
            esperas_fifo.append(t - ex)
            fines_fifo.append(t + COMEDOR_MENU_MIN)

        # Tandas discretas de 45 min factibles (pausas mañana+tarde + llegadas tras ducha <= 84)
        occ_tandas = list(en_pausa)
        for t in range(360, 360 + COMEDOR_MENU_MIN):
            occ_tandas[t] += visitas
        for t in range(420, 420 + COMEDOR_MENU_MIN):
            occ_tandas[t] += oficina_arr
        tandas_salientes = []
        pendientes = list(llegadas_comedor)
        ts = rel.TURNO  # 14:00
        while pendientes:
            assert ts + COMEDOR_MENU_MIN < HORIZONTE_COMEDOR_MIN
            max_pausa_win = max(occ_tandas[ts : ts + COMEDOR_MENU_MIN])
            libres_win = aforo - max_pausa_win
            listos = [x for x in pendientes if x <= ts]
            toma = min(len(listos), max(0, libres_win))
            if toma > 0:
                for x in listos[:toma]:
                    pendientes.remove(x)
                for u in range(ts, ts + COMEDOR_MENU_MIN):
                    occ_tandas[u] += toma
                tandas_salientes.append(
                    {
                        "franja_hhmm": f"{_fmt_hhmm(ts)}-{_fmt_hhmm(ts + COMEDOR_MENU_MIN)}",
                        "personas": toma,
                        "pausas_max_en_franja": max_pausa_win,
                        "ocupacion_max": max(occ_tandas[ts : ts + COMEDOR_MENU_MIN]),
                        "aforo": aforo,
                        "cabe": max(occ_tandas[ts : ts + COMEDOR_MENU_MIN]) <= aforo,
                    }
                )
            ts += COMEDOR_MENU_MIN

        tramos_30 = [
            {
                "franja_hhmm": f"{_fmt_hhmm(t0)}-{_fmt_hhmm(t0 + 30)}",
                "max_en_pausa": max(en_pausa[t0 : t0 + 30]),
                "max_en_pausa_larga": max(en_larga[t0 : t0 + 30]),
            }
            for t0 in range(0, 630, 30)  # 06:00-16:30
        ]

        demanda_op = n_turno + oficina_op
        demanda_arr = n_turno + oficina_arr
        punta_manana = max(en_pausa[: rel.TURNO])
        min_punta_manana = en_pausa[: rel.TURNO].index(punta_manana)
        punta_larga_manana = max(en_larga[: rel.TURNO])
        min_punta_larga_manana = en_larga[: rel.TURNO].index(punta_larga_manana)

        alternativas[alt] = {
            "turno_manana": n_turno,
            "oficina_operacion": oficina_op,
            "oficina_arranque": oficina_arr,
            "limpieza_manana_incluida_en_turno": limpieza_m,
            "demanda_operacion_sin_visitas": demanda_op,
            "demanda_arranque_sin_visitas": demanda_arr,
            "demanda_arranque_con_visitas": demanda_arr + visitas,
            "margen_2_sentadas_operacion": capacidad_2 - demanda_op,
            "margen_2_sentadas_arranque": capacidad_2 - demanda_arr,
            "margen_3_sentadas_operacion": capacidad_3 - demanda_op,
            "margen_3_sentadas_arranque": capacidad_3 - demanda_arr,
            "margen_3_sentadas_arranque_con_visitas": capacidad_3 - (demanda_arr + visitas),
            "punta_pausa_taller_y_mandos": punta_manana,
            "minuto_punta_pausa": min_punta_manana,
            "punta_pausa_larga": punta_larga_manana,
            "minuto_punta_pausa_larga": min_punta_larga_manana,
            "punta_pausa_tarde_1400_1600": max(en_pausa[rel.TURNO : 600]),
            "asientos_libres_punta_larga": aforo - punta_larga_manana,
            "asientos_libres_punta_total": aforo - punta_manana,
            "primera_salida_vestuario_hhmm": _fmt_hhmm(llegadas_comedor[0]),
            "ultima_salida_vestuario_hhmm": _fmt_hhmm(llegadas_comedor[-1]),
            "linea_continua_fifo": {
                "duracion_comida_min": COMEDOR_MENU_MIN,
                "max_ocupacion_simultanea": max(occ_fifo),
                "aforo": aforo,
                "cabe": max(occ_fifo) <= aforo,
                "espera_max_comedor_min": max(esperas_fifo),
                "ultimo_fin_comida_hhmm": _fmt_hhmm(max(fines_fifo)),
            },
            "tandas_factibles_45min": {
                "visitas_1200_1245": {
                    "personas": visitas,
                    "pausas_max_en_franja": max(en_pausa[360 : 360 + COMEDOR_MENU_MIN]),
                    "ocupacion_max": max(occ_tandas[360 : 360 + COMEDOR_MENU_MIN]),
                    "aforo": aforo,
                    "cabe": max(occ_tandas[360 : 360 + COMEDOR_MENU_MIN]) <= aforo,
                },
                "oficina_1300_1345": {
                    "operacion": oficina_op,
                    "arranque": oficina_arr,
                    "pausas_max_en_franja": max(en_pausa[420 : 420 + COMEDOR_MENU_MIN]),
                    "ocupacion_max_arranque": max(occ_tandas[420 : 420 + COMEDOR_MENU_MIN]),
                    "aforo": aforo,
                    "cabe": max(occ_tandas[420 : 420 + COMEDOR_MENU_MIN]) <= aforo,
                },
                "salientes_turno_manana": tandas_salientes,
                "num_tandas_salientes": len(tandas_salientes),
                "personas_salientes_asignadas": sum(t["personas"] for t in tandas_salientes),
                "max_ocupacion_simultanea": max(occ_tandas),
                "cabe_todo": max(occ_tandas) <= aforo,
            },
            "tramos_30_min": tramos_30,
        }

    return {
        "aforo_sentada": aforo,
        "capacidad_2_sentadas": capacidad_2,
        "capacidad_3_sentadas": capacidad_3,
        "duracion_comida_min": COMEDOR_MENU_MIN,
        "punta_p02_referencia": p02["punta_sup08"]["personas"],
        "ida_max_puesto_a_sup08_s": ida_max_sup08_s,
        "viaje_titular_reservado_s": rel.VIAJE_TITULAR * 60,
        "alternativas": alternativas,
        "condiciones_y_limites": [
            "Las pausas de los 2 operarios de limpieza no están en rel.secuencia; si se sitúan en 11:30-14:00 ocupan como máximo 2 plazas adicionales (aun caben en 13:00-13:45).",
            "Se excluye al vigilante de garita (necesita relevo puntual en su puesto).",
            "El horario de catering/office (P <= 20 kW) debe cubrir desde 08:30 hasta el cierre de la última tanda saliente (16:15).",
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


def _asignacion_ocho_grupos(
    desfases_8: tuple[int, ...],
    relevistas_desf: list[int],
    p02: dict,
    man_caso: dict,
    limpieza_m: int,
    titulares_esperados: int,
) -> dict:
    """Asigna los titulares y relevistas de la referencia tripulada a 8 grupos y desfases."""
    grupos_tit = [
        {"grupo": f"G{i + 1}", "desfase_min": d, "personas": []}
        for i, d in enumerate(desfases_8)
    ]
    d_p02 = {k: g["titulares_por_turno"] for k, g in p02["grupos"].items()}
    turnos_man = sum(g["titulares_por_turno"] for g in man_caso["grupos"].values())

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
        ("Mando de turno M1..M10", "mandos_p03", MANDOS_REF),
        ("Limpieza PB/P2/P3/aseos", "limpieza", limpieza_m),
        ("Muelle/auxiliares P05", "muelles_auxiliares_p05", man_caso["grupos"]["muelles_auxiliares"]["titulares_por_turno"]),
        ("Almacén ENT/PT P05", "almacen_ent_pt_p05", turnos_man - man_caso["grupos"]["muelles_auxiliares"]["titulares_por_turno"]),
        ("Mantenimiento mecánico/polivalente", "mantenimiento_resto", d_p02["mantenimiento_multiespecialidad"] - 1),
        ("Utillaje SUP-04", "utillaje_sup04", d_p02["utillaje_coordinacion"] - 1),
        ("Recepción Al (REC-AL)", "recepcion_al", d_p02["recepcion_al"]),
        ("Culata y lavado (sin CUL-03)", "culata_lavado_resto", d_p02["culata_lavado"] - 2),
        ("Tapa (TAP-01..04)", "tapa", d_p02["tapa"]),
        ("Cigüeñal OP-20/60/110", "cig_op20_60_110", d_p02["cig_op20_60_110"]),
        ("Cigüeñal OP-10/120/130/140", "cig_op10_120_130_140", d_p02["cig_op10_120_130_140"]),
        ("Cigüeñal OP-30/50/100", "cig_op30_50_100", d_p02["cig_op30_50_100"]),
        ("Cigüeñal OP-90", "cig_op90", d_p02["cig_op70_80_90"] - 1),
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

    assert total_tit == titulares_esperados
    assert total_pres == sum(sup.ENTREGA_PRESENCIAL.values())
    assert max(g["entrega_presencial"] for g in resumen_grupos) == 1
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
            "Las 5 parejas de mandos se alternan entre grupos para evitar relevos simultáneos de la misma pareja.",
            "Los relevistas conservan sus desfases sin solaparse con los titulares reespaciados en [-28, +28].",
        ],
    }


def _duchas_y_taquillas() -> dict:
    """Analiza duchas por reparto/competencias y envolvente de vestuarios max(H)+max(M)."""
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    man_casos = man.calcular()["casos"]
    p07_casos = p07.calcular()["casos"][str(MANDOS_REF)]["alternativas"]
    dot_existente = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)
    duchas_exist = dot_existente["duchas_total"]
    cap_duchas_h = dot_existente["duchas_h"] + 1
    cap_duchas_m = dot_existente["duchas_m"] + 1
    entrega_n = sum(sup.ENTREGA_PRESENCIAL.values())
    cap_tornos = sup.TORNOS_POR_SENTIDO * sup.PERSONAS_POR_TORNO_MIN
    limpieza_m = serv_mod.calcular()["limpieza"]["presencia_por_turno"][0]

    resultados_alt = {}
    for alt in ALT_LISTA:
        rel_desf = _relevistas_turno(p02, man_casos[alt])
        n = p07_casos[alt]["turno_taquilla_asumido"]
        dot_req = sup.dotacion_fija(n)
        huella_comp = round(p07_casos[alt]["taquillas"]["demanda"] * HUELLA_TAQUILLA_M2, 1)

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
                    "punta_vestuario_h": ch["punta_vestuario_total"],
                    "punta_vestuario_m": cm["punta_vestuario_total"],
                    "vestuario_total_plazas": ch["punta_vestuario_total"]
                    + cm["punta_vestuario_total"],
                    "recinto_suma_puntas": ch["punta_recinto_con_aparcamiento"]
                    + cm["punta_recinto_con_aparcamiento"],
                }

            # Envolvente por sexo independiente: max(H_70, H_50) + max(M_70, M_50).
            max_h = max(v["punta_vestuario_h"] for v in por_sexo.values())
            max_m = max(v["punta_vestuario_m"] for v in por_sexo.values())
            vest_plazas = max_h + max_m
            vest_cola_m2 = round(vest_plazas * sup.M2_VESTUARIO_PERSONA, 1)
            comparativa_grupos[cfg_name] = {
                "num_grupos_titulares": len(desf),
                "desfases_min": list(desf),
                "punta_duchas_unisex": punta["ducha"],
                "deficit_duchas_unisex": max(0, punta["ducha"] - duchas_exist),
                "punta_vestuario_sin_cola": punta["vestuario"],
                "espera_opt_16_duchas_min": cola_opt["espera_max_min"],
                "tornos_margen_entrada": cap_tornos - punta["entradas_por_minuto"],
                "tornos_margen_salida_opt": cap_tornos - cola_opt["salidas_min_max"],
                "por_sexo_sobre_16_duchas": por_sexo,
                "vestuario_plazas_envolvente_sexos": {
                    "max_h": max_h,
                    "max_m": max_m,
                    "total": vest_plazas,
                },
                "vestuario_con_cola_y_taquillas_completas_m2": round(
                    vest_cola_m2 + huella_comp, 1
                ),
                "margen_vestuario_sobre_230_m2": round(
                    sup.AREA_VESTUARIOS_M2 - (vest_cola_m2 + huella_comp), 1
                ),
            }

        resultados_alt[alt] = {
            "turno": n,
            "relevistas": len(rel_desf),
            "titulares": n - len(rel_desf),
            "dotacion_estatica_referencia": {
                "duchas": dot_req["duchas_total"],
                "duchas_m2": dot_req["superficie_duchas_requerida_m2"],
                "aseos_pb_con_visitas_m2": sup.superficie_aseos_pb(dot_req),
                "inodoros_taller": dot_req["inodoros_total"],
                "urinarios": dot_req["urinarios_total"],
                "lavabos": dot_req["lavabos_total"],
            },
            "escenarios_grupos": comparativa_grupos,
        }

    rel_desf_ref = _relevistas_turno(p02, man_casos[ALT_REF])
    n_ref = p07_casos[ALT_REF]["turno_taquilla_asumido"]
    asignacion_ref = _asignacion_ocho_grupos(
        CONFIGS_GRUPOS["ocho_sin_solape_paso8"],
        rel_desf_ref,
        p02,
        man_casos[ALT_REF],
        limpieza_m,
        n_ref - len(rel_desf_ref),
    )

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
    margen_paso8_dobles = resultados_alt[ALT_REF]["escenarios_grupos"][
        "ocho_sin_solape_paso8"
    ]["margen_vestuario_sobre_230_m2"]
    ahorro_mixta_m2 = round(huella_todas_dobles_m2 - huella_mixta_m2, 1)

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
            "requiere_vestuario_taller": False,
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
            "ahorro_huella_si_2_alturas_m2": ahorro_mixta_m2,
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
            "margen_vestuario_mixta_paso8_m2": round(margen_paso8_dobles + ahorro_mixta_m2, 1),
            "cabe_mobiliario_en_230_m2_con_8g_sin_solape": margen_paso8_dobles >= 0,
        },
    }


def _aparcamiento() -> dict:
    """Contrasta la regla estática frente al análisis minuto a minuto con cola de duchas."""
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

    rel_desf = _relevistas_turno(p02, man_casos[ALT_REF])
    n_ref = p07_casos[ALT_REF]["turno_taquilla_asumido"]
    entrega_n = sum(sup.ENTREGA_PRESENCIAL.values())
    dot_exist = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)
    cap_h = dot_exist["duchas_h"] + 1
    cap_m = dot_exist["duchas_m"] + 1
    frac_h = sup.FRACCIONES_HOMBRES["70H_30M_industrial"]

    retrasos = {}
    primer_deficit = {}
    comida_post_turno = {}
    for cfg_name in ("ocho_actual_paso10", "ocho_sin_solape_paso8"):
        desf = CONFIGS_GRUPOS[cfg_name]
        arr, _, dep_base = _entradas_salidas_con_cola_duchas(
            n_ref, desf, rel_desf, entrega_n, frac_h, cap_h, cap_m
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

        # Primer minuto exacto de retraso uniforme (0..60) que provoca déficit sobre 273 en arranque
        primero_cfg = {}
        for alpha in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR):
            hallado = None
            for delay in range(61):
                dep = [b + delay for b in dep_base]
                pk = max(
                    sum(t >= a for a in arr) + sum(t < b for b in dep)
                    for t in range(min(arr), max(dep) + 1)
                )
                dem_arr = math.ceil((pk + oficina_arr + vigilancia) * alpha)
                if dem_arr > OFERTA_PLAZAS_CON_ACERA:
                    hallado = {
                        "retraso_min": delay,
                        "punta_recinto": pk,
                        "demanda_arranque": dem_arr,
                        "deficit_sobre_273": OFERTA_PLAZAS_CON_ACERA - dem_arr,
                    }
                    break
            primero_cfg[str(alpha)] = hallado
        primer_deficit[cfg_name] = primero_cfg

        # Sensibilidad: todo el turno saliente permanece +45 min en SUP-08 para comer
        arr_c, _, dep_c = _entradas_salidas_con_cola_duchas(
            n_ref, desf, rel_desf, entrega_n, frac_h, cap_h, cap_m, extra_post_ducha_min=COMEDOR_MENU_MIN
        )
        pk_c = max(
            sum(t >= a for a in arr_c) + sum(t < b for b in dep_c)
            for t in range(min(arr_c), max(dep_c) + 1)
        )
        comida_post_turno[cfg_name] = {
            "punta_recinto": pk_c,
            "0.85": {
                "demanda_arranque": math.ceil((pk_c + oficina_arr + vigilancia) * parking.ALPHA_OPERATIVO),
                "margen_273_arr": OFERTA_PLAZAS_CON_ACERA - math.ceil((pk_c + oficina_arr + vigilancia) * parking.ALPHA_OPERATIVO),
            },
            "1.0": {
                "demanda_arranque": pk_c + oficina_arr + vigilancia,
                "margen_273_arr": OFERTA_PLAZAS_CON_ACERA - (pk_c + oficina_arr + vigilancia),
            },
        }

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
        "cola_duchas_incluida": True,
        "regla_estatica_dos_turnos_completos": resumen_estatico,
        "sensibilidad_retrasos_salida_14h_tripulado": retrasos,
        "primer_retraso_deficit_273_arranque_min": primer_deficit,
        "sensibilidad_comida_post_turno_45min": comida_post_turno,
        "condiciones_operativas": [
            "Mantener los 8 grupos de cambio de turno y el desfase de relevistas en los tres turnos.",
            "Separar las citas de visitas externas (09:00-13:00) del relevo de las 14:00 (sin solape en 13:30-14:30).",
            "A alpha=1,00 en arranque, el menú post-turno no puede retener a todo el turno saliente en el aparcamiento durante el solape con entrantes.",
        ],
    }


def _servicios_diurnos() -> dict:
    """Construye el cuadrante anual de recepción (<= jornada anual) y evalúa anfitriones."""
    cal = prog.construir_calendario_anual_2025()
    fechas = cal["fechas_abiertas"]
    n_dias = len(fechas)
    serv = serv_mod.calcular()
    ing = ing_mod.calcular()
    ausencia = serv["parametros"]["ausencia"]
    jornada_h = serv["parametros"]["jornada_h"]
    h_dia = 8.0
    # Redondeo al alza para garantizar horas anuales <= jornada_h (14 días libres -> 1.768 h <= 1.774 h).
    dias_ajuste_extra = math.ceil(n_dias - jornada_h / h_dia)
    horas_anuales_por_persona = (n_dias - dias_ajuste_extra) * h_dia
    assert horas_anuales_por_persona <= jornada_h

    paso = n_dias // dias_ajuste_extra
    desfase = paso // 2
    dias_libres_r1 = {fechas[i * paso] for i in range(dias_ajuste_extra)}
    dias_libres_r2 = {fechas[desfase + i * paso] for i in range(dias_ajuste_extra)}
    assert not (dias_libres_r1 & dias_libres_r2)

    cuadrante_resumen = {
        "dias_ajuste_por_recepcionista": dias_ajuste_extra,
        "horas_anuales_por_recepcionista": horas_anuales_por_persona,
        "pb_cubierto_por_r1": 0,
        "pb_cubierto_por_r2": 0,
        "dias_ambas_presentes_apoyo_p3": 0,
        "dias_descubiertos_sin_ausencia": 0,
    }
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

    assert cuadrante_resumen["dias_descubiertos_sin_ausencia"] == 0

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
                # Presencia diaria efectiva de administración P3 (incluye días de ajuste y ausencia).
                if rng.random() < p_pres_diaria or rng.random() < p_pres_diaria:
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

    sup08 = _apoyo_sup08_programa()
    p2_info = sup08["desglose_plantas"]["P2_oficina_ingenieros_y_rrhh"]
    puestos_p2 = p2_info["puestos_diseno"]
    sup_reuniones_p2 = p2_info["usos_y_m2"]["salas_reuniones_grandes"]
    sup_aseos_p2 = p2_info["usos_y_m2"]["banos_hombres_mujeres_separados_y_pmr_p2"]
    aseos_p2_con_4_anf = sup.aseos_oficinas({"P2": puestos_p2 + 4})["P2"]

    return {
        "calendario_referencia": cal["anio"],
        "dias_abiertos": n_dias,
        "recepcion_pb": {
            "personas_nomina": 2,
            "jornada_anual_max_h": jornada_h,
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
                "superficie_reuniones_m2": sup_reuniones_p2,
                "m2_por_persona_informativo": round(sup_reuniones_p2 / 24, 2),
            },
            "aseos_p2_con_arranque_y_4_anfitriones_de_p3": {
                "personas": aseos_p2_con_4_anf["personas"],
                "inodoros": aseos_p2_con_4_anf["inodoros"],
                "urinarios": aseos_p2_con_4_anf["urinarios"],
                "lavabos": aseos_p2_con_4_anf["lavabos"],
                "superficie_requerida_m2": aseos_p2_con_4_anf[
                    "superficie_requerida_m2"
                ],
                "superficie_disponible_m2": sup_aseos_p2,
                "cabe": aseos_p2_con_4_anf["superficie_requerida_m2"] <= sup_aseos_p2,
            },
        },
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
