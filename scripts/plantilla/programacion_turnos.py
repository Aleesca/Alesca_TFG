"""Programación nominativa día a día (persona × fecha × turno) y polivalencia.

Construye la asignación anual sobre el calendario de 235 días abiertos de Tarancón
(ESP-CLM-01 con un día de ajuste de calendario de empresa para 5.640 h/año),
verifica los 7 relevos presenciales de 10 min, las pausas de lavado e indirectos,
los límites del Convenio del Metal de Cuenca (1.774 h/año, 22 días de vacaciones) y
del Estatuto de los Trabajadores (12 h entre jornadas y 36 h semanales), y contrasta
la plantilla ante absentismo real (7,71 %) con y sin matriz mínima de polivalencia.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from functools import cache

import almacen_datos as datos
import reparto as diseno

CALENDARIO_CANDIDATURAS = "data/emplazamiento/resultados/calendario-candidaturas-2025.json"
CALENDARIO_2025 = "data/emplazamiento/calendario-2025.json"

# Cada día productivo empieza a las 22:00 de la víspera con su noche (semana de domingo 22 h a
# viernes 22 h). TURNOS va en orden cronológico; las horas cuentan desde las 00:00 de la fecha.
TURNOS = ("N", "M", "T")
INICIO_TURNO_H = {"N": -2.0, "M": 6.0, "T": 14.0}
TURNO_H = 8.0
SOLAPE_H = 10.0 / 60.0
JORNADA_MAX_H = 1774.0
DESCANSO_DIARIO_MIN_H = 12.0
DESCANSO_SEMANAL_MIN_H = 36.0
VACACIONES_MIN_DIAS = 22
# Día de ajuste de calendario de empresa (236 nominales de Tarancón -> 235 productivos)
# elegido el último laborable del año para preservar intactas las 504 h de cierre de agosto.
DIA_AJUSTE_EMPRESA = "2025-12-31"

# Puestos internos por rol en cada turno. Los de ROLES_INTERCAMBIABLES se repiten tantas
# veces como fije la dotación.
DESGLOSE_PUESTOS_ROL = {
    **diseno.subpuestos_directos(),
    "manutencion": (("MAN_MUELLE", 1, False, "MAN_MUELLE"),),
    "mant_mecanico": (("MANT_MEC", 1, False, "MANT_MEC"),),
    "mant_electrico_cnc": (("MANT_ELEC", 1, True, "MANT_ELEC"),),
    "mant_polivalente": (("MANT_POLI", 1, False, "MANT_POLI"),),
    "calidad_lab_sup03": (("CAL_LAB", 1, True, "CAL_LAB"),),
    "calidad_verificador": (("CAL_VER", 1, True, "CAL_VER"),),
    "utillaje_sup04": (("UTI_SUP04", 1, False, "UTI_SUP04"),),
    "coordinador_turno": (("COORD", 1, True, "COORD"),),
}

ROLES_INTERCAMBIABLES = ("manutencion", "mant_polivalente")

ENSAYO_AUSENCIAS = "data/fabricacion/resultados/ensayo-ausencias.json"
PERSONAL_CIGUENAL = "data/fabricacion/resultados/personal-ciguenal.json"
ROLES_MANTENIMIENTO = ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")
MAX_TRASLADOS_CUL_A_CIG = 2
# 5 operarios por equipo (15 en 3 equipos): habilitar todo solo-CUL solo gana un turno en una de 3 semillas.
EQUIPOS_CUL_A_CIG = 5
# Zonas de cigüeñal que ceden una persona si están completas.
CEDENTES_CIG = ("CIG_OP20_60_110", "CIG_OP90_100")
ZONA_TERMICA = "CIG_OP70_80"
# Personas de cigüeñal por equipo habilitadas en la zona térmica OP-70/80.
EQUIPOS_TERMICA = 5


def calendario_con_agosto() -> dict:
    """Hitos del calendario Tarancón 2025 antes, durante y después del cierre de agosto."""
    cal = construir_calendario_anual_2025()
    dias = [date.fromisoformat(iso) for iso in cal["fechas_abiertas"]]
    pre_agosto = sum(1 for d in dias if d < date(2025, 8, 1))
    post_agosto = sum(1 for d in dias if d >= date(2025, 8, 22))
    dias_agosto = (date(2025, 8, 22) - date(2025, 8, 1)).days
    if pre_agosto + post_agosto != len(dias):
        raise ValueError("El calendario contiene días productivos dentro del cierre de agosto")
    h_pre = float(pre_agosto * 24)
    h_agosto = float(dias_agosto * 24)
    h_post = float(post_agosto * 24)
    return {
        "dias_productivos_anuales": len(dias),
        "dias_pre_agosto": pre_agosto,
        "dias_cierre_agosto": dias_agosto,
        "dias_post_agosto": post_agosto,
        "horas_pre_agosto": h_pre,
        "horas_cierre_agosto": h_agosto,
        "horas_post_agosto": h_post,
        "corte_civil_h": h_pre + h_agosto + h_post,
        "pausa_calendario_s": (h_pre * 3600.0, (h_pre + h_agosto) * 3600.0),
    }


def construir_calendario_anual_2025() -> dict:
    """Deriva los 235 días productivos de 2025 desde Tarancón (ESP-CLM-01 BASE)."""
    cal_cand = datos.load(CALENDARIO_CANDIDATURAS)
    cal_base = datos.load(CALENDARIO_2025)
    tarancon = next(
        c
        for c in cal_cand["calendarios"]
        if c["espacio_id"] == "ESP-CLM-01" and c["escenario_calendario"] == "BASE"
    )
    cierre_ini, cierre_fin = map(date.fromisoformat, cal_base["cierres"]["BASE"])
    sin_apertura = set(tarancon["sin_apertura_laborables"])
    ajuste = date.fromisoformat(DIA_AJUSTE_EMPRESA)

    fechas_abiertas: list[str] = []
    vacaciones_agosto: list[str] = []
    festivos_laborables: list[str] = []
    d = date(2025, 1, 1)
    while d.year == 2025:
        if d.weekday() < 5:
            iso = d.isoformat()
            if iso in sin_apertura:
                if cierre_ini <= d <= cierre_fin and iso != "2025-08-15":
                    vacaciones_agosto.append(iso)
                else:
                    festivos_laborables.append(iso)
            elif d == ajuste:
                pass
            else:
                fechas_abiertas.append(iso)
        d += timedelta(days=1)

    if len(fechas_abiertas) != 235:
        raise ValueError(f"Se esperaban 235 días abiertos; hay {len(fechas_abiertas)}")

    semanas: list[list[int]] = []
    clave_ant = None
    for idx, iso in enumerate(fechas_abiertas):
        clave = date.fromisoformat(iso).isocalendar()[:2]
        if clave != clave_ant:
            semanas.append([])
            clave_ant = clave
        semanas[-1].append(idx)

    return {
        "anio": 2025,
        "municipio_referencia": "Tarancón (ESP-CLM-01 BASE)",
        "dias_laborables_brutos": tarancon["laborables_brutos"],
        "dias_cierre_agosto_no_festivos": len(vacaciones_agosto),
        "dias_festivos_en_laborables": len(festivos_laborables),
        "dia_ajuste_empresa": DIA_AJUSTE_EMPRESA,
        "dias_abiertos": len(fechas_abiertas),
        "turnos_anuales": len(fechas_abiertas) * 3,
        "apertura_h_anuales": float(len(fechas_abiertas) * 24),
        "semanas_operativas": len(semanas),
        "fechas_abiertas": fechas_abiertas,
        "vacaciones_comunes_agosto": vacaciones_agosto,
        "festivos_laborables": festivos_laborables,
        "_semanas_indices": semanas,
    }


def _subpuestos_rol(rol: str, n_puestos: int) -> list[tuple[str, bool, str]]:
    """Lista de (id_puesto, relevo_presencial, competencia) para un rol en un turno."""
    espec = DESGLOSE_PUESTOS_ROL[rol]
    if rol in ROLES_INTERCAMBIABLES:
        ((prefijo, _, relevo, comp),) = espec
        espec = ((prefijo, n_puestos, relevo, comp),)
    if sum(n for _, n, _, _ in espec) != n_puestos:
        raise ValueError(f"Desglose incompatible para {rol}: {n_puestos}")
    puestos: list[tuple[str, bool, str]] = []
    for prefijo, count, relevo, comp in espec:
        for i in range(1, count + 1):
            pid = f"{prefijo}_{i:02d}" if count > 1 else prefijo
            puestos.append((pid, relevo, comp))
    return puestos


def _competencias_base_rol(rol: str, p_nomina: int) -> list[frozenset[str]]:
    """Asigna competencias base por persona dentro de cada rol (sin polivalencia inter-rol)."""
    if rol == "culata":
        # Los especialistas de lavado, recepción y respaldo de cigüeñal también pueden trabajar en CUL.
        n_cul = diseno.PUESTOS_DIRECTOS[rol]
        n_lav_eq = max(9, math.ceil(p_nomina * diseno.DOTACION["lavado_culata"] / n_cul) + 6)
        n_rec_eq = max(9, math.ceil(p_nomina * diseno.REC_POR_ROL / n_cul) + 4)
        comps = []
        for idx in range(p_nomina):
            pos_coh = idx // 3
            c = {"CUL"}
            if pos_coh < n_lav_eq:
                c.add("LAV")
            elif pos_coh < n_lav_eq + n_rec_eq:
                c.add("REC-AL")
            elif pos_coh < n_lav_eq + n_rec_eq + EQUIPOS_CUL_A_CIG:
                c.add("CIG")
            comps.append(frozenset(c))
        return comps
    if rol == "tapa":
        n_rec_eq = 8  # >= 8 REC-AL por equipo (24 total para 4 puestos/turno)
        return [
            frozenset({"TAP", "REC-AL"} if (idx // 3) < n_rec_eq else {"TAP"})
            for idx in range(p_nomina)
        ]
    if rol == "ciguenal":
        # «CIG» incluye OP-20 y OP-60/110; la zona térmica queda restringida.
        return [
            frozenset({"CIG", "OP-70/80"} if (idx // 3) < EQUIPOS_TERMICA else {"CIG"})
            for idx in range(p_nomina)
        ]
    comp_unica = DESGLOSE_PUESTOS_ROL[rol][0][3]
    return [frozenset({comp_unica}) for _ in range(p_nomina)]


def _asignar_vacaciones_bloque(
    miembros: list[int],
    n_dias: int,
    cap_off_por_dia: int,
    duracion_bloque: int,
    comps: list[frozenset[str]] | None = None,
) -> dict[int, set[int]]:
    """Asigna un bloque continuo de vacaciones fuera de agosto a cada persona.

    Escala los bloques uniformemente en el año y evita coincidir en el mismo día
    a varios titulares de la misma competencia singular (p. ej. LAV u OP-70/80).
    """
    vacaciones: dict[int, set[int]] = {p: set() for p in miembros}
    if cap_off_por_dia <= 0 or not miembros:
        return vacaciones
    ocupacion_off = [0] * n_dias
    ocupacion_esp: dict[str, list[int]] = defaultdict(lambda: [0] * n_dias)
    n_m = len(miembros)
    # Ordena primero especialistas para repartir sus bloques antes de rellenar huecos
    orden_m = (
        sorted(miembros, key=lambda p: (0 if len(comps[p]) > 1 else 1, p))
        if comps
        else list(miembros)
    )
    max_ini = max(1, n_dias - duracion_bloque + 1)
    for idx_m, p in enumerate(orden_m):
        preferido = (idx_m * max_ini) // max(1, n_m)
        esps_p = [c for c in comps[p] if c not in ("CUL", "TAP", "CIG")] if comps else []
        mejor_ini = None
        mejor_score = math.inf
        for offset in range(max_ini):
            ini = (preferido + offset) % max_ini
            if all(ocupacion_off[d] < cap_off_por_dia for d in range(ini, ini + duracion_bloque)):
                pico_esp = max(
                    (
                        ocupacion_esp[e][d]
                        for e in esps_p
                        for d in range(ini, ini + duracion_bloque)
                    ),
                    default=0,
                )
                carga_media = sum(ocupacion_off[d] for d in range(ini, ini + duracion_bloque))
                score = pico_esp * 1000 + carga_media
                if score < mejor_score:
                    mejor_score = score
                    mejor_ini = ini
                    if pico_esp == 0 and carga_media == 0:
                        break
        if mejor_ini is not None:
            for d in range(mejor_ini, mejor_ini + duracion_bloque):
                ocupacion_off[d] += 1
                vacaciones[p].add(d)
                for e in esps_p:
                    ocupacion_esp[e][d] += 1
        else:
            orden = sorted(range(n_dias), key=lambda d: (ocupacion_off[d], d))
            for d in orden[:duracion_bloque]:
                ocupacion_off[d] += 1
                vacaciones[p].add(d)
    return vacaciones


def _programar_rol(
    rol: str,
    n_puestos: int,
    p_nomina: int,
    calendario: dict,
    *,
    subpuestos=None,
    competencias=None,
) -> tuple[list[dict], dict[str, dict]]:
    """Asigna persona × fecha × turno para un rol cumpliendo 1.774 h, descansos y competencias."""
    fechas = calendario["fechas_abiertas"]
    n_dias = len(fechas)
    semanas = calendario["_semanas_indices"]
    subpuestos = _subpuestos_rol(rol, n_puestos) if subpuestos is None else subpuestos
    comps = _competencias_base_rol(rol, p_nomina) if competencias is None else competencias
    ids = [f"{rol}_{i + 1:03d}" for i in range(p_nomina)]

    # Estado acumulado por persona
    horas_totales = [0.0] * p_nomina
    horas_relevo = [0.0] * p_nomina
    noches = [0] * p_nomina
    dias_trabajados: list[set[int]] = [set() for _ in range(p_nomina)]
    turnos_persona: list[list[tuple[float, float]]] = [[] for _ in range(p_nomina)]

    # Para puestos de 1-3 por turno usamos rotación semanal cíclica exacta con semanas LIBRE;
    # para grupos grandes (culata/tapa/ciguenal) usamos 3 equipos semanales M->T->N + correturnos.
    turno_semanal: dict[tuple[int, int], str | None] = {}
    vacaciones_fuera_agosto: dict[int, set[int]] = {i: set() for i in range(p_nomina)}

    if n_puestos <= 3:
        patron = (
            ["M"] * n_puestos
            + ["T"] * n_puestos
            + ["N"] * n_puestos
            + [None] * (p_nomina - 3 * n_puestos)
        )
        for w_idx, dias_sem in enumerate(semanas):
            for p_idx in range(p_nomina):
                t_sem = patron[(p_idx + w_idx) % p_nomina]
                turno_semanal[(w_idx, p_idx)] = t_sem
                if t_sem is None:
                    vacaciones_fuera_agosto[p_idx].update(dias_sem)
    else:
        tam_equipo = p_nomina // 3
        extras = p_nomina - 3 * tam_equipo
        for w_idx in range(len(semanas)):
            for p_idx in range(3 * tam_equipo):
                equipo = p_idx % 3
                turno_semanal[(w_idx, p_idx)] = TURNOS[(equipo + w_idx) % 3]
            for q in range(extras):
                p_idx = 3 * tam_equipo + q
                # Ciclo de 2 semanas por turno (M,M,T,T,N,N) para repartir el refuerzo entre los 3 equipos
                turno_semanal[(w_idx, p_idx)] = TURNOS[(q + w_idx // 2) % 3]
        # Asigna un bloque continuo de 10 días (2 semanas) por persona respetando holgura por cohorte.
        for cohorte in range(3):
            miembros = [p for p in range(3 * tam_equipo) if p % 3 == cohorte]
            cap_off = tam_equipo - n_puestos
            vac = _asignar_vacaciones_bloque(miembros, n_dias, cap_off, 10, comps)
            for p, ds in vac.items():
                vacaciones_fuera_agosto[p].update(ds)
        # Los extras (1 o 2) descansan un bloque de 10 días cuando no chocan con los otros
        for q in range(extras):
            p_idx = 3 * tam_equipo + q
            ini_q = 190 + q * 15
            vacaciones_fuera_agosto[p_idx].update(range(ini_q, min(n_dias, ini_q + 10)))

    # Objetivo exacto de días de trabajo por persona (prioriza menos días base a quienes hacen relevo)
    total_puestos_dia = 3 * n_puestos * n_dias
    base_dias_trab = total_puestos_dia // p_nomina
    sobran_dias = total_puestos_dia % p_nomina
    orden_carga = sorted(
        range(p_nomina),
        key=lambda p: (
            0 if any(c in ("LAV", "OP-70/80") for c in comps[p]) else 1,
            p,
        ),
    )
    objetivo_trab = [base_dias_trab] * p_nomina
    for p in orden_carga[p_nomina - sobran_dias :]:
        objetivo_trab[p] += 1
    vacaciones_ord = {p: sorted(vacaciones_fuera_agosto[p]) for p in range(p_nomina)}
    # Subpuestos mínimos requeridos por turno según competencia
    min_comp_turno: dict[str, int] = defaultdict(int)
    for _pid, _rel, comp in subpuestos:
        min_comp_turno[comp] += 1

    asignaciones: list[dict] = []
    epoch = date(2025, 1, 1)

    for w_idx, dias_sem in enumerate(semanas):
        for d_idx in dias_sem:
            fecha_iso = fechas[d_idx]
            dia_abs = (date.fromisoformat(fecha_iso) - epoch).days
            por_turno: dict[str, list[int]] = {t: [] for t in TURNOS}
            for p_idx in range(p_nomina):
                t_sem = turno_semanal[(w_idx, p_idx)]
                if t_sem is not None:
                    por_turno[t_sem].append(p_idx)

            for turno in TURNOS:
                pool = por_turno[turno]
                en_vac = [p for p in pool if d_idx in vacaciones_fuera_agosto[p]]
                no_vac = [p for p in pool if d_idx not in vacaciones_fuera_agosto[p]]
                if len(no_vac) < n_puestos:
                    faltan = n_puestos - len(no_vac)
                    en_vac_orden = sorted(en_vac, key=lambda p: (horas_totales[p], p))
                    no_vac.extend(en_vac_orden[:faltan])

                # Si hay holgura en no_vac (> n_puestos), elige quién descansa hoy sin dejar
                # descubierta ninguna competencia especial y equilibrando la proyección anual frente al objetivo.
                n_desc = len(no_vac) - n_puestos
                if n_desc > 0 and n_puestos > 3:
                    conteo_comp = {
                        c: sum(1 for p in no_vac if c in comps[p]) for c in min_comp_turno
                    }
                    descansan: set[int] = set()

                    def exceso_proyectado(p: int, d_idx: int = d_idx) -> tuple[float, float, int]:
                        rem_vac = sum(1 for v in vacaciones_ord[p] if v >= d_idx)
                        proy = len(dias_trabajados[p]) + (n_dias - d_idx) - rem_vac
                        return (proy - objetivo_trab[p], horas_totales[p], -p)

                    cand_desc = sorted(no_vac, key=exceso_proyectado, reverse=True)
                    for p in cand_desc:
                        if len(descansan) >= n_desc:
                            break
                        ok = all(
                            conteo_comp[c] - (1 if c in comps[p] else 0) >= req
                            for c, req in min_comp_turno.items()
                        )
                        if ok:
                            descansan.add(p)
                            for c in comps[p]:
                                if c in conteo_comp:
                                    conteo_comp[c] -= 1
                    disponibles = [p for p in no_vac if p not in descansan]
                    if len(disponibles) > n_puestos:
                        sobra = len(disponibles) - n_puestos
                        extras_desc = sorted(disponibles, key=exceso_proyectado, reverse=True)[
                            :sobra
                        ]
                        disponibles = [p for p in disponibles if p not in set(extras_desc)]
                else:
                    disponibles = no_vac

                # Ordenar subpuestos: primero los más restrictivos (relevo presencial / competencia especial)
                sub_orden = sorted(
                    enumerate(subpuestos),
                    key=lambda item: (
                        0 if item[1][1] else 1,
                        0 if item[1][2] not in ("CUL", "TAP", "CIG") else 1,
                        item[0],
                    ),
                )
                usados: set[int] = set()
                asign_sub: dict[int, int] = {}
                for sub_i, (_pid_sub, relevo, comp) in sub_orden:
                    h_req = TURNO_H + (SOLAPE_H if relevo else 0.0)
                    cands = [p for p in disponibles if p not in usados and comp in comps[p]]
                    if not cands:
                        cands = [p for p in pool if p not in usados and comp in comps[p]]
                    if not cands:
                        raise ValueError(
                            f"Sin candidato competente en {rol} {fecha_iso} {turno} para {comp}"
                        )
                    cands.sort(
                        key=lambda p: (
                            1 if horas_totales[p] + h_req > JORNADA_MAX_H + 1e-6 else 0,
                            horas_relevo[p] if relevo else 0.0,
                            horas_totales[p],
                            p,
                        )
                    )
                    p_sel = cands[0]
                    usados.add(p_sel)
                    asign_sub[sub_i] = p_sel

                for sub_i, (puesto_id, relevo, comp) in enumerate(subpuestos):
                    p_idx = asign_sub[sub_i]
                    h_rel = SOLAPE_H if relevo else 0.0
                    h_dia = TURNO_H + h_rel
                    ini_abs_h = dia_abs * 24.0 + INICIO_TURNO_H[turno] - h_rel
                    fin_abs_h = dia_abs * 24.0 + INICIO_TURNO_H[turno] + TURNO_H
                    horas_totales[p_idx] += h_dia
                    horas_relevo[p_idx] += h_rel
                    if turno == "N":
                        noches[p_idx] += 1
                    dias_trabajados[p_idx].add(d_idx)
                    turnos_persona[p_idx].append((ini_abs_h, fin_abs_h))
                    asignaciones.append(
                        {
                            "fecha": fecha_iso,
                            "turno": turno,
                            "rol": rol,
                            "puesto": puesto_id,
                            "competencia": comp,
                            "relevo_presencial": relevo,
                            "persona": ids[p_idx],
                            "horas_turno": TURNO_H,
                            "horas_relevo": h_rel,
                        }
                    )

    personas_meta: dict[str, dict] = {}
    agosto_n = len(calendario["vacaciones_comunes_agosto"])
    for p_idx, pid in enumerate(ids):
        intervalos = sorted(turnos_persona[p_idx])
        desc_min = min(
            (intervalos[i + 1][0] - intervalos[i][1] for i in range(len(intervalos) - 1)),
            default=168.0,
        )
        # Descanso semanal mínimo: mayor hueco en cada ventana de 7 días naturales (168 h)
        # Como la planta cierra sábados y domingos (48 h), verificamos cada transición inter-semanal
        desc_sem_min = _descanso_semanal_minimo_h(intervalos)
        no_trab_abiertos = n_dias - len(dias_trabajados[p_idx])
        max_bloque_abierto = _max_bloque_consecutivo(set(range(n_dias)) - dias_trabajados[p_idx])
        personas_meta[pid] = {
            "rol": rol,
            "competencias": sorted(comps[p_idx]),
            "jornadas_trabajadas": len(dias_trabajados[p_idx]),
            "horas_efectivas_h": round(horas_totales[p_idx], 2),
            "horas_relevo_h": round(horas_relevo[p_idx], 2),
            "noches": noches[p_idx],
            "dias_libres_en_abiertos": no_trab_abiertos,
            "dias_vacaciones_totales": agosto_n + no_trab_abiertos,
            "max_bloque_vacaciones_fuera_agosto_dias": max_bloque_abierto,
            "descanso_min_entre_jornadas_h": round(desc_min, 2),
            "descanso_semanal_min_h": round(desc_sem_min, 2),
        }

    return asignaciones, personas_meta


def _max_bloque_consecutivo(indices: set[int]) -> int:
    """Longitud del mayor tramo de índices consecutivos."""
    if not indices:
        return 0
    s = sorted(indices)
    mejor = actual = 1
    for i in range(1, len(s)):
        if s[i] == s[i - 1] + 1:
            actual += 1
            mejor = max(mejor, actual)
        else:
            actual = 1
    return mejor


def _descanso_semanal_minimo_h(intervalos: list[tuple[float, float]]) -> float:
    """Calcula el mínimo descanso entre el último turno de una semana y el primero de la siguiente.

    La semana cambia el domingo a las 00:00, dentro del cierre de viernes 22 h a domingo 22 h,
    así que la noche del lunes (y su relevo de las 21:50 del domingo) abre la semana nueva.
    """
    if len(intervalos) < 2:
        return 168.0
    # El domingo 2024-12-29 00:00 está 72 h antes de 2025-01-01 00:00
    semana_de = lambda t: int((t + 72.0) // 168.0)
    descansos_semanales: list[float] = []
    por_sem: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for ini, fin in intervalos:
        por_sem[semana_de(ini)].append((ini, fin))
    sems = sorted(por_sem)
    for i in range(len(sems) - 1):
        s_act, s_sig = sems[i], sems[i + 1]
        fin_ult = por_sem[s_act][-1][1]
        ini_prim = por_sem[s_sig][0][0]
        descansos_semanales.append(ini_prim - fin_ult)
    return min(descansos_semanales) if descansos_semanales else 168.0


def construir_y_verificar_cuadrante(
    puestos: dict[str, int],
    personas_por_rol: dict[str, int],
    pausa_indirectos_cuadro: tuple[tuple[str, str, int], ...],
    calendario: dict | None = None,
) -> dict:
    """Genera el cuadrante persona × fecha × turno completo y verifica todas las reglas."""
    cal = calendario or construir_calendario_anual_2025()
    # Los mantenedores salen a pausa de uno en uno, cada uno en su oleada
    pausas_mant = [
        oleada for sale, _, oleada in pausa_indirectos_cuadro if sale.startswith("mant_")
    ]
    n_mant = sum(n for rol, n in puestos.items() if rol.startswith("mant_"))
    if len(pausas_mant) != n_mant or len(set(pausas_mant)) != n_mant:
        raise ValueError("Cada mantenedor del turno necesita su propia oleada de pausa")
    todas_asignaciones: list[dict] = []
    todas_personas: dict[str, dict] = {}
    resumen_roles: dict[str, dict] = {}

    for rol, n_puestos in puestos.items():
        p_nom = personas_por_rol[rol]
        asig_rol, meta_rol = _programar_rol(rol, n_puestos, p_nom, cal)
        todas_asignaciones.extend(asig_rol)
        todas_personas.update(meta_rol)
        hs = [m["horas_efectivas_h"] for m in meta_rol.values()]
        ns = [m["noches"] for m in meta_rol.values()]
        vs = [m["dias_vacaciones_totales"] for m in meta_rol.values()]
        blqs = [m["max_bloque_vacaciones_fuera_agosto_dias"] for m in meta_rol.values()]
        d_diarios = [m["descanso_min_entre_jornadas_h"] for m in meta_rol.values()]
        d_sems = [m["descanso_semanal_min_h"] for m in meta_rol.values()]
        resumen_roles[rol] = {
            "puestos_turno": n_puestos,
            "personas_nomina": p_nom,
            "horas_efectivas_min_h": min(hs),
            "horas_efectivas_media_h": round(sum(hs) / len(hs), 2),
            "horas_efectivas_max_h": max(hs),
            "noches_min": min(ns),
            "noches_media": round(sum(ns) / len(ns), 1),
            "noches_max": max(ns),
            "vacaciones_min_dias": min(vs),
            "bloque_vacaciones_fuera_agosto_min_dias": min(blqs),
            "descanso_diario_min_h": min(d_diarios),
            "descanso_semanal_min_h": min(d_sems),
        }

    # Verificación independiente sobre la matriz completa persona × fecha × turno
    por_fecha_turno: dict[tuple[str, str], list[dict]] = defaultdict(list)
    por_persona_fecha: set[tuple[str, str]] = set()
    dobles_turnos = 0
    for fila in todas_asignaciones:
        clave_pf = (fila["persona"], fila["fecha"])
        if clave_pf in por_persona_fecha:
            dobles_turnos += 1
        por_persona_fecha.add(clave_pf)
        por_fecha_turno[(fila["fecha"], fila["turno"])].append(fila)

    turnos_ordenados = [(fecha, turno) for fecha in cal["fechas_abiertas"] for turno in TURNOS]
    esperado_puestos_turno = sum(puestos.values())
    turnos_incompletos = 0
    relevos_totales = 0
    relevos_verificados = 0
    pausas_lavado_cubiertas = 0
    pausas_indirectos_cubiertas = 0
    roles_indirectos_pausa = {
        "manutencion",
        "mant_mecanico",
        "mant_electrico_cnc",
        "mant_polivalente",
        "calidad_lab_sup03",
        "calidad_verificador",
        "utillaje_sup04",
        "coordinador_turno",
    }

    # Preindexa puestos con entrega presencial por (fecha, turno)
    presenciales_por_turno: dict[tuple[str, str], dict[str, dict]] = {}
    for ft in turnos_ordenados:
        filas = por_fecha_turno[ft]
        if len(filas) != esperado_puestos_turno:
            turnos_incompletos += 1
        # Pausas de lavado: al menos un operario CUL en el turno para cubrir los 40 min de CUL-03
        relevo_lav = any(
            f["puesto"].startswith("CUL_OP")
            and "LAV" in todas_personas[f["persona"]]["competencias"]
            for f in filas
        )
        n_lav = sum(1 for f in filas if f["puesto"].startswith("CUL_LAV"))
        if n_lav == diseno.DOTACION["lavado_culata"] and relevo_lav:
            pausas_lavado_cubiertas += 1
        # Pausas de indirectos: cada rol indirecto presente con todos sus puestos del turno
        if all(
            sum(1 for f in filas if f["rol"] == r) == puestos[r] for r in roles_indirectos_pausa
        ):
            pausas_indirectos_cubiertas += 1
        presenciales_por_turno[ft] = {f["puesto"]: f for f in filas if f["relevo_presencial"]}

    for idx in range(len(turnos_ordenados)):
        ft_act = turnos_ordenados[idx]
        ft_sig = turnos_ordenados[(idx + 1) % len(turnos_ordenados)]
        puestos_act = presenciales_por_turno[ft_act]
        puestos_sig = presenciales_por_turno[ft_sig]
        for pid, saliente in puestos_act.items():
            relevos_totales += 1
            entrante = puestos_sig.get(pid)
            if (
                entrante is not None
                and saliente["competencia"] in todas_personas[saliente["persona"]]["competencias"]
                and entrante["competencia"] in todas_personas[entrante["persona"]]["competencias"]
            ):
                relevos_verificados += 1

    excesos_jornada = sum(
        1 for m in todas_personas.values() if m["horas_efectivas_h"] > JORNADA_MAX_H + 1e-6
    )
    incumplimientos_desc_diario = sum(
        1
        for m in todas_personas.values()
        if m["descanso_min_entre_jornadas_h"] < DESCANSO_DIARIO_MIN_H - 1e-6
    )
    incumplimientos_desc_semanal = sum(
        1
        for m in todas_personas.values()
        if m["descanso_semanal_min_h"] < DESCANSO_SEMANAL_MIN_H - 1e-6
    )
    incumplimientos_vacaciones = sum(
        1 for m in todas_personas.values() if m["dias_vacaciones_totales"] < VACACIONES_MIN_DIAS
    )

    verificacion = {
        "turnos_totales": len(turnos_ordenados),
        "puestos_por_turno": esperado_puestos_turno,
        "asignaciones_persona_fecha_turno": len(todas_asignaciones),
        "turnos_incompletos": turnos_incompletos,
        "dobles_turnos_mismo_dia": dobles_turnos,
        "relevos_presenciales_esperados": relevos_totales,
        "relevos_presenciales_cubiertos_por_competencia": relevos_verificados,
        "horas_relevo_verificadas_h": round(sum(f["horas_relevo"] for f in todas_asignaciones), 1),
        "pausas_lavado_cul03_cubiertas_turnos": pausas_lavado_cubiertas,
        "pausas_indirectos_cubiertas_turnos": pausas_indirectos_cubiertas,
        "parejas_pausa_indirectos": len(pausa_indirectos_cuadro),
        "max_horas_efectivas_persona_h": max(
            m["horas_efectivas_h"] for m in todas_personas.values()
        ),
        "min_horas_efectivas_persona_h": min(
            m["horas_efectivas_h"] for m in todas_personas.values()
        ),
        "min_descanso_entre_jornadas_h": min(
            m["descanso_min_entre_jornadas_h"] for m in todas_personas.values()
        ),
        "min_descanso_semanal_h": min(m["descanso_semanal_min_h"] for m in todas_personas.values()),
        "min_dias_vacaciones_persona": min(
            m["dias_vacaciones_totales"] for m in todas_personas.values()
        ),
        "incumplimientos_legales_totales": (
            dobles_turnos
            + turnos_incompletos
            + (relevos_totales - relevos_verificados)
            + excesos_jornada
            + incumplimientos_desc_diario
            + incumplimientos_desc_semanal
            + incumplimientos_vacaciones
        ),
    }
    return {
        "asignaciones": todas_asignaciones,
        "personas": todas_personas,
        "resumen_por_rol": resumen_roles,
        "verificacion": verificacion,
    }


def _indirectos_ok(
    ausentes_por_rol: dict[str, int],
    puestos: dict[str, int],
    *,
    con_polivalencia: bool,
) -> bool:
    """Evalúa la disponibilidad de competencias indirectas en un turno."""
    # Indirectos: cada rol bloquea si el turno se queda sin nadie con su competencia
    # (un rol de 1/turno, con que falte 1; los 2 polivalentes de cov4, con que falten los 2).
    ind_roles_singulares = (
        "mant_mecanico",
        "mant_electrico_cnc",
        "mant_polivalente",
        "calidad_lab_sup03",
        "calidad_verificador",
        "utillaje_sup04",
        "coordinador_turno",
    )
    def_man = ausentes_por_rol.get("manutencion", 0)
    if not con_polivalencia:
        return def_man == 0 and all(
            ausentes_por_rol.get(r, 0) < puestos[r] for r in ind_roles_singulares
        )
    # Un polivalente puede atender cualquiera de las dos especialidades. Las bajas
    # conservan el rol de origen para que el simulador anual mantenga ese despacho.
    presentes_mant = sum(puestos[r] - ausentes_por_rol.get(r, 0) for r in ROLES_MANTENIMIENTO)
    def_cal = ausentes_por_rol.get("calidad_lab_sup03", 0) + ausentes_por_rol.get(
        "calidad_verificador", 0
    )
    def_uti = ausentes_por_rol.get("utillaje_sup04", 0) + ausentes_por_rol.get(
        "coordinador_turno", 0
    )
    return presentes_mant >= 2 and def_cal <= 1 and def_uti <= 1 and def_man <= 1


def _reservas_por_rol_dia(
    cuad: dict, calendario: dict
) -> dict[tuple[str, str], list[tuple[str, int, int]]]:
    """Reservas (persona, primer y último turno posibles) de cada rol y fecha del cuadrante.

    Cada persona aporta solo las jornadas que le quedan hasta 1.774 h, en sus días libres con
    menos reserva del rol y sin tocar su bloque libre más largo. En días naturales seguidos no
    puede pasar a un turno anterior, porque el descanso bajaría de 12 h.
    """
    fechas = calendario["fechas_abiertas"]
    ordinales = [date.fromisoformat(f).toordinal() for f in fechas]
    turno_de: dict[str, dict[int, int]] = defaultdict(dict)
    for a in cuad["asignaciones"]:
        dia = date.fromisoformat(a["fecha"]).toordinal()
        turno_de[a["persona"]][dia] = TURNOS.index(a["turno"])

    reservas: dict[tuple[str, str], list[tuple[str, int, int]]] = defaultdict(list)
    cobertura: dict[tuple[str, int, int], float] = defaultdict(float)  # (rol, día, turno)
    for persona, meta in cuad["personas"].items():
        rol = meta["rol"]
        asignado = turno_de[persona]
        bloques: list[list[int]] = [[]]
        for i, dia in enumerate(ordinales):
            if dia in asignado:
                bloques.append([])
            else:
                bloques[-1].append(i)
        bloques.remove(max(bloques, key=len))
        opciones = []
        for i in (i for bloque in bloques for i in bloque):
            primero = asignado.get(ordinales[i] - 1, 0)
            ultimo = asignado.get(ordinales[i] + 1, len(TURNOS) - 1)
            turnos = range(primero, ultimo + 1)
            if turnos:
                opciones.append((min(cobertura[rol, i, t] for t in turnos), i, turnos))
        # Se cuenta el solape de relevo en todas las jornadas, aunque no todos los puestos lo exigen
        n_reserva = int((JORNADA_MAX_H - meta["horas_efectivas_h"]) // (TURNO_H + SOLAPE_H))
        for _, i, turnos in sorted(opciones, key=lambda o: o[:2])[:n_reserva]:
            reservas[rol, fechas[i]].append((persona, turnos[0], turnos[-1]))
            for t in turnos:
                cobertura[rol, i, t] += 1 / len(turnos)
    return reservas


def _opciones_cobertura_al(bajas, cul_lav, cul_rec, rec_cul, rec_tap, tap_rec):
    """Mueve personal habilitado a lavado y entre CUL, REC y TAP."""
    for lav in range(min(bajas["lavado_culata"], cul_lav) + 1):
        # Cada pareja intercambia personal en un solo sentido. El signo positivo
        # indica un traslado desde TAP hacia REC o desde REC hacia CUL.
        for hacia_cul in range(
            -min(cul_rec, bajas["recepcion_comun"] + bajas["TAP"]),
            min(rec_cul, bajas["CUL"] + lav) + 1,
        ):
            falta_rec = bajas["recepcion_comun"] + hacia_cul
            for hacia_rec in range(-min(rec_tap, bajas["TAP"]), min(tap_rec, falta_rec) + 1):
                yield (
                    abs(hacia_cul) + abs(hacia_rec) + lav,
                    (
                        bajas["CUL"] + lav - hacia_cul,
                        bajas["TAP"] + hacia_rec,
                        falta_rec - hacia_rec,
                        bajas["lavado_culata"] - lav,
                    ),
                    True,
                )


def _opciones_cobertura_cig(bajas, cedentes=CEDENTES_CIG, sin_termica=()):
    """Puede desplazarse una persona de una zona cedente que esté completa.

    Las zonas de ``sin_termica`` no tienen a nadie habilitado para ceder a OP-70/80.
    """
    yield 0, tuple(bajas[g] for g in diseno.GRUPOS_CIG), True
    for cedente in cedentes:
        if bajas[cedente]:
            continue
        for destino in diseno.GRUPOS_CIG:
            if destino == cedente or not bajas[destino]:
                continue
            if destino == ZONA_TERMICA and cedente in sin_termica:
                continue
            yield (
                1,
                tuple(bajas[g] + int(g == cedente) - int(g == destino) for g in diseno.GRUPOS_CIG),
                True,
            )


def _opciones_cobertura_cul_a_cig(cig, excedentes, max_k):
    """Reduce hasta ``max_k`` bajas de cigüeñal en zonas por debajo de su tolerancia."""
    yield 0, cig, True
    if max_k >= 1:
        for i, exc in enumerate(excedentes):
            if exc > 0:
                yield 1, tuple(n - int(k == i) for k, n in enumerate(cig)), True
    if max_k >= 2:
        for i, exc_i in enumerate(excedentes):
            if exc_i <= 0:
                continue
            for j in range(i, len(excedentes)):
                if excedentes[j] >= (2 if i == j else 1):
                    yield 2, tuple(n - int(k == i) - int(k == j) for k, n in enumerate(cig)), True


def _grupo_baja(fila: dict) -> str:
    if fila["rol"] not in diseno.PUESTOS_DIRECTOS:
        return fila["rol"]
    puesto = fila["puesto"]
    if puesto not in diseno.GRUPO_POR_SUBPUESTO:
        puesto = puesto.rsplit("_", 1)[0]
    return diseno.GRUPO_POR_SUBPUESTO[puesto]


class Ausencias:
    """Sorteo de bajas por persona y día: independiente, con bajas largas y con causa común.

    La tasa marginal ``tasa`` de ausencia por persona y día se conserva exactamente: una fracción
    ``parte_larga`` de ella viene de bajas de ``duracion_larga`` días abiertos (con las bajas en curso
    al empezar el año) y el resto de bajas cortas independientes. Al ser el sorteo independiente del
    cuadrante, la tasa sobre los días trabajados es la misma. ``evento = (n, duracion, fraccion)`` añade
    n episodios al año en los que cada persona falta además con esa probabilidad. Sin ambos, el orden de
    sorteos es el de un sorteo independiente por persona y día. ``rng_evento`` (por defecto ``rng``) sortea
    los días de evento: con la misma semilla en varias poblaciones, comparten los mismos días de causa común.
    """

    def __init__(
        self, tasa, rng, *, parte_larga=0.0, duracion_larga=0, evento=None, rng_evento=None
    ):
        self.rng, self.evento, self.rng_evento = rng, evento, rng_evento or rng
        self.tasa = tasa * (1 - parte_larga)
        p_larga = (tasa - self.tasa) / (1 - self.tasa)
        self.inicio_larga = 1 - (1 - p_larga) ** (1 / duracion_larga) if parte_larga else 0.0
        self.duracion_larga = duracion_larga
        self.largas, self.tasa_dia = set(), []

    def replica(self, personas, n_dias):
        """Sortea las bajas largas y los días de evento de una réplica anual."""
        self.largas = set()
        if self.inicio_larga:
            for persona in personas:
                # Las bajas que empiezan antes del año y siguen en curso entran en la réplica.
                for i in range(1 - self.duracion_larga, n_dias):
                    if self.rng.random() < self.inicio_larga:
                        self.largas.update(
                            (persona, d)
                            for d in range(max(0, i), min(n_dias, i + self.duracion_larga))
                        )
        self.tasa_dia = [self.tasa] * n_dias
        if self.evento:
            n, duracion, fraccion = self.evento
            for _ in range(n):
                ini = self.rng_evento.randrange(n_dias - duracion + 1)
                for d in range(ini, ini + duracion):
                    self.tasa_dia[d] = 1 - (1 - self.tasa) * (1 - fraccion)

    def __call__(self, persona, dia):
        sorteo = self.rng.random()
        return (persona, dia) in self.largas or sorteo < self.tasa_dia[dia]


def bajas_ensayadas_cig():
    """Una baja en cada zona de cigüeñal, dos en las que ceden con más de dos personas y una en cada cedente."""
    return (
        {},
        *({g: 1} for g in diseno.GRUPOS_CIG),
        *({g: 2} for g in CEDENTES_CIG if diseno.DOTACION[g] > 2),
        dict.fromkeys(CEDENTES_CIG, 1),
    )


def ensayo_ausencias(caudales=None):
    """Capacidad con bajas de la dotación de ``reparto``.

    El aluminio sale de ``ENSAYO_AUSENCIAS``, cuyos casos de cigüeñal son de otra dotación. En
    cigüeñal cuentan las personas que quedan en cada zona, con los ``caudales`` de
    ``PERSONAL_CIGUENAL``. Si esa dotación no se ha ensayado se usa el mayor caudal ensayado con
    menos personas; sin ninguno, la zona ha quedado vacía y no hay caudal.
    """
    aluminio = datos.load(ENSAYO_AUSENCIAS)
    caudales = caudales or datos.load(PERSONAL_CIGUENAL, pointer="/caudales")
    ensayados = {
        tuple(fila["caso"]["zonas"][g] for g in diseno.GRUPOS_CIG): fila["caudal_pz_h"]["CIG"]
        for bloque in ("matriz", "bajas")
        for fila in caudales[bloque].values()
        if fila["caso"]["tornos"] == 1
    }
    casos_cig = {}
    for b in bajas_ensayadas_cig():
        quedan = tuple(diseno.DOTACION[g] - b.get(g, 0) for g in diseno.GRUPOS_CIG)
        caudal = ensayados.get(quedan) or max(
            (
                v
                for k, v in ensayados.items()
                if all(x <= y for x, y in zip(k, quedan, strict=True))
            ),
            key=lambda v: v.get("ic95_inf", v["minimo"]),
            default={"media": 0.0, "minimo": 0.0, "ic95_inf": 0.0},
        )
        margen = caudal.get("ic95_inf", caudal["minimo"]) - diseno.CADENCIA
        casos_cig[diseno.clave_bajas(b)] = {
            "margen_minimo_sobre_admision_pz_h": margen,
            "sostiene_admision": margen >= 0,
            "alcanza_reserva": margen >= 0
            and caudal["media"]
            >= diseno.CADENCIA * (1 + aluminio["casos"]["referencia"]["reserva_comparacion"]),
        }
    tolerancia = {
        g: n for g, n in aluminio["tolerancia_individual_bajas"].items() if "CIG_" not in g
    }
    for g in diseno.GRUPOS_CIG:
        tolerancia[g] = 0
        while casos_cig.get(f"{g}={tolerancia[g] + 1}", {}).get("sostiene_admision"):
            tolerancia[g] += 1
    return {
        "tolerancia_individual_bajas": tolerancia,
        "casos": {
            **{k: v for k, v in aluminio["casos"].items() if "CIG_" not in k},
            **casos_cig,
        },
    }


def preparar_cesiones(ensayo, *, cedentes=CEDENTES_CIG, exigir_termica=True):
    """Devuelve ``cesiones(presentes, bajas_sin)``: cesiones entre grupos de un turno y su capacidad.

    ``presentes`` lista ``(grupo, habilidades)`` de quienes ocupan puesto y ``bajas_sin`` cuenta las
    bajas por grupo tras aplicar las reservas. Reutiliza coberturas para perfiles de bajas iguales.
    ``cedentes`` son las zonas de cigüeñal que ceden una persona; con ``exigir_termica`` solo llega a
    OP-70/80 quien tiene esa competencia.
    """
    casos = ensayo["casos"]

    @cache
    def capacidad(grupos, bajas):
        clave = diseno.clave_bajas(dict(zip(grupos, bajas, strict=True)))
        return casos.get(clave, {})

    def elegir(grupos, opciones):
        def prioridad(opcion):
            cambios, vector, relevo = opcion
            caso = capacidad(grupos, vector)
            margen = caso.get("margen_minimo_sobre_admision_pz_h", -math.inf)
            sostiene = relevo and caso.get("sostiene_admision", False)
            excedentes = sum(
                max(0, n - ensayo["tolerancia_individual_bajas"][g])
                for g, n in zip(grupos, vector, strict=True)
            )
            vacios = sum(n >= diseno.DOTACION[g] for g, n in zip(grupos, vector, strict=True))
            # Ante un caso sin contraste conjunto, prioriza que ninguna zona quede vacía y
            # remediar los déficits individuales, sin dar por demostrada la capacidad resultante.
            return (
                sostiene,
                relevo,
                -vacios,
                -cambios if sostiene else -excedentes,
                margen,
                -cambios,
            )

        return max(opciones, key=prioridad)

    @cache
    def cubrir_al(vector, habilitados):
        opciones = _opciones_cobertura_al(
            Counter(dict(zip(diseno.GRUPOS_AL, vector, strict=True))), *habilitados
        )
        return elegir(diseno.GRUPOS_AL, opciones)

    @cache
    def cubrir_cig(vector, sin_termica):
        bajas = Counter(dict(zip(diseno.GRUPOS_CIG, vector, strict=True)))
        return elegir(diseno.GRUPOS_CIG, _opciones_cobertura_cig(bajas, cedentes, sin_termica))

    idx_cul = diseno.GRUPOS_AL.index("CUL")

    @cache
    def cubrir_cig_desde_cul(al, cig, relevo, cul_cig):
        if not relevo or not cul_cig:
            return al, cig
        excedentes = tuple(
            # Los habilitados de CUL tienen «CIG», que no incluye la zona térmica.
            0
            if exigir_termica and g == ZONA_TERMICA
            else max(0, n - ensayo["tolerancia_individual_bajas"][g])
            for g, n in zip(diseno.GRUPOS_CIG, cig, strict=True)
        )
        if not any(excedentes):
            return al, cig
        max_k = 0
        for k in range(1, min(MAX_TRASLADOS_CUL_A_CIG, cul_cig, sum(excedentes)) + 1):
            al_k = tuple(n + (k if i == idx_cul else 0) for i, n in enumerate(al))
            if capacidad(diseno.GRUPOS_AL, al_k).get("sostiene_admision", False):
                max_k = k
            else:
                break
        if not max_k:
            return al, cig
        traslados, cig_con, _ = elegir(
            diseno.GRUPOS_CIG, _opciones_cobertura_cul_a_cig(cig, excedentes, max_k)
        )
        al_con = tuple(n + (traslados if i == idx_cul else 0) for i, n in enumerate(al))
        return al_con, cig_con

    def cesiones(presentes, bajas_sin):
        habilitados = Counter()
        for g, hab in presentes:
            if g == "CUL":
                # Las personas habilitadas para lavado se reservan para cubrir
                # ausencias de CUL-03, incluso si también saben recepción;
                # ni LAV ni REC-AL se ceden a cigüeñal.
                if "LAV" in hab:
                    habilitados[g, "LAV"] += 1
                elif "REC-AL" in hab:
                    habilitados[g, "REC-AL"] += 1
                elif "CIG" in hab:
                    habilitados[g, "CIG"] += 1
            elif g == "recepcion_comun":
                # REC-AL recibe personas de dos roles, con habilitación
                # para la familia de origen de cada una.
                habilitados[g, "CUL"] += "CUL" in hab
                habilitados[g, "TAP"] += "TAP" in hab
            elif g == "TAP":
                habilitados[g, "REC-AL"] += "REC-AL" in hab
        al_sin = tuple(bajas_sin[g] for g in diseno.GRUPOS_AL)
        cig_sin = tuple(bajas_sin[g] for g in diseno.GRUPOS_CIG)
        cul_lav = habilitados["CUL", "LAV"]
        _, al_con, relevo_con = cubrir_al(
            al_sin,
            (
                cul_lav,
                habilitados["CUL", "REC-AL"],
                habilitados["recepcion_comun", "CUL"],
                habilitados["recepcion_comun", "TAP"],
                habilitados["TAP", "REC-AL"],
            ),
        )
        sin_termica = (
            frozenset(cedentes) - {g for g, hab in presentes if "OP-70/80" in hab}
            if exigir_termica
            else frozenset()
        )
        _, cig_con, _ = cubrir_cig(cig_sin, sin_termica)
        al_con, cig_con = cubrir_cig_desde_cul(
            al_con, cig_con, relevo_con, habilitados["CUL", "CIG"]
        )
        bajas_con = dict(bajas_sin)  # Los roles indirectos conservan su especialidad.
        bajas_con.update(zip(diseno.GRUPOS_AL + diseno.GRUPOS_CIG, al_con + cig_con, strict=True))
        fila = {}
        for sufijo, bajas, al, cig, relevo in (
            ("sin_polivalencia", bajas_sin, al_sin, cig_sin, True),
            ("con_polivalencia", bajas_con, al_con, cig_con, relevo_con),
        ):
            contrastes = (capacidad(diseno.GRUPOS_AL, al), capacidad(diseno.GRUPOS_CIG, cig))
            fila[f"bajas_{sufijo}"] = {g: n for g, n in bajas.items() if n}
            fila[f"sostiene_admision_{sufijo}"] = relevo and all(
                c.get("sostiene_admision", False) for c in contrastes
            )
            fila[f"alcanza_reserva_{sufijo}"] = relevo and all(
                c.get("alcanza_reserva", False) for c in contrastes
            )
            fila[f"relevo_lavado_{sufijo}"] = relevo
        return fila

    return cesiones


def _preparar_generador(cuad, calendario, ensayo, **reglas):
    """Indexa el cuadrante y reutiliza coberturas para perfiles de bajas iguales.

    ``reglas`` pasa a ``preparar_cesiones`` las zonas cedentes y la exigencia de competencia térmica.
    """
    reservas = _reservas_por_rol_dia(cuad, calendario)
    competencias = {p: frozenset(m["competencias"]) for p, m in cuad["personas"].items()}
    asignados = defaultdict(list)
    for fila in cuad["asignaciones"]:
        asignados[fila["fecha"], fila["turno"]].append(
            (
                fila["rol"],
                _grupo_baja(fila),
                fila["competencia"],
                competencias[fila["persona"]],
                fila["persona"],
            )
        )
    dias = [
        (fecha, date.fromisoformat(fecha).toordinal(), [asignados[fecha, t] for t in TURNOS])
        for fecha in calendario["fechas_abiertas"]
    ]
    cesiones = preparar_cesiones(ensayo, **reglas)

    def generar(ausencia_tasa, rng, **escenario):
        """``rng`` es el generador de toda la plantilla o un diccionario con el de cada rol.

        Con uno por rol, cambiar la nómina de un rol no desplaza el sorteo de los demás.
        """
        if isinstance(rng, dict):
            if escenario:
                raise ValueError(
                    "Las bajas largas o de causa común no admiten un generador por rol"
                )
            ausentes = {rol: Ausencias(ausencia_tasa, r) for rol, r in rng.items()}
            for sorteo in ausentes.values():
                sorteo.replica((), len(dias))
        else:
            comun = Ausencias(ausencia_tasa, rng, **escenario)
            comun.replica(cuad["personas"], len(dias))
            ausentes = dict.fromkeys(DESGLOSE_PUESTOS_ROL, comun)
        ultima_cobertura = {}
        for i_dia, (fecha, dia, filas_por_turno) in enumerate(dias):
            faltan = defaultdict(list)
            presentes = defaultdict(list)
            for i, filas in enumerate(filas_por_turno):
                for rol, grupo, competencia, habilidades, titular in filas:
                    if ausentes[rol](titular, i_dia):
                        faltan[rol, i].append((grupo, competencia))
                    else:
                        presentes[i].append((grupo, habilidades))

            for rol in DESGLOSE_PUESTOS_ROL:
                for persona, primero, ultimo in reservas[rol, fecha]:
                    if ausentes[rol](persona, i_dia):
                        continue
                    dia_ant, turno_ant = ultima_cobertura.get(persona, (0, 0))
                    if dia_ant == dia - 1:
                        primero = max(primero, turno_ant)
                    habilidades = competencias[persona]
                    opciones = [
                        (i, j, grupo)
                        for i in range(primero, ultimo + 1)
                        for j, (grupo, competencia) in enumerate(faltan[rol, i])
                        if competencia in habilidades
                    ]
                    if opciones:
                        i, j, grupo = max(opciones, key=lambda x: (len(faltan[rol, x[0]]), -x[1]))
                        del faltan[rol, i][j]
                        presentes[i].append((grupo, habilidades))
                        ultima_cobertura[persona] = (dia, i)

            for i, turno in enumerate(TURNOS):
                bajas_sin = Counter(g for rol in DESGLOSE_PUESTOS_ROL for g, _ in faltan[rol, i])
                yield {"fecha": fecha, "turno": turno, **cesiones(presentes[i], bajas_sin)}

    return generar


def simular_absentismo_y_polivalencia(
    puestos: dict[str, int],
    personas_base: dict[str, int],
    personas_absentismo: dict[str, int],
    ausencia_tasa: float,
    pausa_indirectos_cuadro: tuple[tuple[str, str, int], ...],
    calendario: dict,
    *,
    replicas: int = 100,
    semilla: int = 202604,
) -> dict:
    """Contrasta la nómina sin reserva con la del absentismo (7,71 %), con y sin polivalencia."""
    turnos_anuales = calendario["turnos_anuales"]
    cuad_base = construir_y_verificar_cuadrante(
        puestos, personas_base, pausa_indirectos_cuadro, calendario
    )
    cuad_abs = construir_y_verificar_cuadrante(
        puestos, personas_absentismo, pausa_indirectos_cuadro, calendario
    )

    ensayo = ensayo_ausencias()

    def evaluar_escenario(cuad: dict) -> dict:
        generar = _preparar_generador(cuad, calendario, ensayo)
        rng = random.Random(semilla)
        modos = ("sin_polivalencia", "con_polivalencia")
        contadores = {modo: Counter() for modo in modos}
        turnos_tot = replicas * turnos_anuales
        for _rep in range(replicas):
            for fila in generar(ausencia_tasa, rng):
                for modo, contador in contadores.items():
                    bajas = fila[f"bajas_{modo}"]
                    contador["turnos_riesgo_directos_pct"] += not fila[f"sostiene_admision_{modo}"]
                    contador["turnos_fuera_reserva_comparacion_pct"] += not fila[
                        f"alcanza_reserva_{modo}"
                    ]
                    lavado = ensayo["casos"].get(
                        diseno.clave_bajas({"lavado_culata": bajas.get("lavado_culata", 0)}), {}
                    )
                    contador["turnos_riesgo_lavado_cul03_pct"] += not (
                        fila[f"relevo_lavado_{modo}"] and lavado.get("sostiene_admision", False)
                    )
                    contador["turnos_bloqueo_indirectos_singulares_pct"] += not _indirectos_ok(
                        bajas, puestos, con_polivalencia=modo == "con_polivalencia"
                    )

        return {
            "replicas": replicas,
            "turnos_simulados": turnos_tot,
            **{
                clave: {k: round(100.0 * n / turnos_tot, 3) for k, n in contadores[modo].items()}
                for clave, modo in zip(
                    ("sin_polivalencia", "con_matriz_minima_polivalencia"), modos, strict=True
                )
            },
        }

    matriz_minima = {
        "directos_aluminio": [
            {
                "origen": "CUL",
                "destino": "LAV CUL-03",
                "regla": "Cubre ausencias de lavado en cobertura continua (las pausas las cubren relevistas dedicados).",
            },
            {
                "origen": "REC-AL",
                "destino": "CUL",
                "regla": "Pueden desplazarse los habilitados en ambos sentidos manteniendo la cobertura de bajas de lavado.",
            },
            {
                "origen": "TAP",
                "destino": "REC-AL",
                "regla": "Pueden desplazarse los habilitados en ambos sentidos, incluido el traslado encadenado CUL a REC y REC a TAP.",
            },
        ],
        "directos_acero": [
            {
                "origen": "OP-20/60/110 y OP-90/100",
                "destino": "Una zona con bajas",
                "regla": (
                    "Se desplaza una sola persona, de una zona completa tras las reservas. "
                    "A OP-70/80 solo va quien tenga esa competencia."
                ),
            },
            {
                "origen": "CUL",
                "destino": "Zonas de cigüeñal en déficit",
                "regla": (
                    "Hasta 2 operarios presentes de CUL habilitados en CIG (sin LAV ni REC-AL; "
                    f"{EQUIPOS_CUL_A_CIG} por equipo, {EQUIPOS_CUL_A_CIG * 3} en total) cubren "
                    "zonas de cigüeñal por debajo de su tolerancia si la dotación resultante de "
                    "aluminio sostiene la admisión y mantiene el relevo de lavado."
                ),
            },
        ],
        "indirectos_singulares": [
            {
                "pareja_o_grupo": "calidad_lab_sup03 <-> calidad_verificador",
                "regla": "Formación mutua básica (CMM/VDA 19.1 puerta PC y ensayos de rutina) para cubrir pausas y bajas simultáneas.",
            },
            {
                "pareja_o_grupo": "mant_mecanico <-> mant_polivalente <-> mant_electrico_cnc",
                "regla": (
                    "Polivalente habilitado en primer nivel mecánico y eléctrico/CNC; ambos especialistas con apoyo mutuo "
                    "en diagnóstico. Bastan 2 presentes por turno, uno por competencia: la terna de 3 tolera 1 ausencia "
                    "combinada y cov4 (2 polivalentes, 4/turno) tolera 2."
                ),
            },
            {
                "pareja_o_grupo": "utillaje_sup04 <-> coordinador_turno (+ líder célula)",
                "regla": "Coordinador habilitado en preajuste básico SUP-04 y un líder de célula certificado como coordinador suplente.",
            },
            {
                "pareja_o_grupo": "manutencion IN <-> OUT (+ respaldo REC-AL)",
                "regla": "Conductores polivalentes entre muelles IN/OUT y 2 operarios de REC-AL por turno con carné de carretilla como reserva de emergencia.",
            },
        ],
    }

    return {
        "tasa_absentismo_referencia_pct": round(ausencia_tasa * 100.0, 2),
        "cuadrante_base_sin_reserva": evaluar_escenario(cuad_base),
        "cuadrante_absentismo_con_reserva": evaluar_escenario(cuad_abs),
        "matriz_minima_polivalencia": matriz_minima,
    }
