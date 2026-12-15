"""Programación nominativa día a día (persona × fecha × turno) y polivalencia U-45.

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
from collections import defaultdict
from datetime import date, timedelta

import almacen_datos as datos

CALENDARIO_CANDIDATURAS = "data/emplazamiento/resultados/calendario-candidaturas-2025.json"
CALENDARIO_2025 = "data/emplazamiento/calendario-2025.json"

TURNOS = ("M", "T", "N")
INICIO_TURNO_H = {"M": 6.0, "T": 14.0, "N": 22.0}
TURNO_H = 8.0
SOLAPE_H = 10.0 / 60.0
JORNADA_MAX_H = 1774.0
DESCANSO_DIARIO_MIN_H = 12.0
DESCANSO_SEMANAL_MIN_H = 36.0
VACACIONES_MIN_DIAS = 22
# Día de ajuste de calendario de empresa (236 nominales de Tarancón -> 235 productivos)
# elegido el último laborable del año para preservar intactas las 504 h de cierre de agosto.
DIA_AJUSTE_EMPRESA = "2025-12-31"

# Puestos internos por rol en cada turno (88 en base; 89 con tercer conductor o con el
# segundo polivalente de cov4)
DESGLOSE_PUESTOS_ROL = {
    "culata": (
        ("CUL_LAV", 2, True, "LAV"),
        ("CUL_REC", 4, False, "REC-AL"),
        ("CUL_OP", 39, False, "CUL"),
    ),
    "tapa": (
        ("TAP_REC", 4, False, "REC-AL"),
        ("TAP_OP", 13, False, "TAP"),
    ),
    "ciguenal": (
        ("CIG_TERM", 1, True, "OP-70/80"),
        ("CIG_OP", 16, False, "CIG"),
    ),
    "manutencion": (
        ("MAN_IN", 1, False, "MAN_MUELLE"),
        ("MAN_OUT", 1, False, "MAN_MUELLE"),
    ),
    "mant_mecanico": (("MANT_MEC", 1, False, "MANT_MEC"),),
    "mant_electrico_cnc": (("MANT_ELEC", 1, True, "MANT_ELEC"),),
    "mant_polivalente": (("MANT_POLI", 1, False, "MANT_POLI"),),
    "calidad_lab_sup03": (("CAL_LAB", 1, True, "CAL_LAB"),),
    "calidad_verificador": (("CAL_VER", 1, True, "CAL_VER"),),
    "utillaje_sup04": (("UTI_SUP04", 1, False, "UTI_SUP04"),),
    "coordinador_turno": (("COORD", 1, True, "COORD"),),
}

# Umbrales de cobertura directa en U-45 (de simular_cobertura_turno_u45.py):
# nº máximo de ausencias no sustituidas toleradas por turno para mantener >= 53,805 pz/h
UMBRAL_DEFICIT_DIRECTO_SIN_SUST = {
    "LAV": 0,       # -1 cae a -32,85 %
    "CUL": 2,       # -2 mantiene +0,11 %; -3 cae a -3,65 %
    "REC-AL": 2,    # -2 mantiene +0,92 %; -3 cae a -12,63 %
    "TAP": 3,       # -3 mantiene +0,65 % (54,655 pz/h); -4 cae a -4,97 %
    "CIG": 4,       # -4 mantiene >58,4 pz/h; solo OP-70/80 es singular
}

# Puestos singulares de 1 por turno que bloquean la operación si quedan sin titular competente
PUESTOS_SINGULARES = (
    "CIG_TERM",
    "MANT_MEC",
    "MANT_ELEC",
    "MANT_POLI",
    "CAL_LAB",
    "CAL_VER",
    "UTI_SUP04",
    "COORD",
    "MAN_IN",
    "MAN_OUT",
)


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
    if rol == "manutencion" and n_puestos == 3:
        espec = DESGLOSE_PUESTOS_ROL["manutencion"] + (("MAN_AUX", 1, False, "MAN_MUELLE"),)
    elif rol == "mant_polivalente":
        # Todos los polivalentes tienen la misma competencia: cov4 lleva 2 por turno
        espec = (("MANT_POLI", n_puestos, False, "MANT_POLI"),)
    else:
        espec = DESGLOSE_PUESTOS_ROL[rol]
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
        # Cada grupo de 48 (o 52) personas por cohorte tiene especialistas dedicados a LAV y REC-AL;
        # al menos 4 por equipo en LAV (12+) y 7 por equipo en REC-AL (21+), con formación básica en CUL.
        # En base 144 (3x48) garantizamos >= 9 LAV y >= 9 REC-AL por cohorte (27 y 27 total)
        n_lav_eq = max(9, math.ceil(p_nomina * 2 / 45) + 6)
        n_rec_eq = max(9, math.ceil(p_nomina * 4 / 45) + 4)
        comps = []
        for idx in range(p_nomina):
            pos_coh = idx // 3
            c = {"CUL"}
            if pos_coh < n_lav_eq:
                c.add("LAV")
            elif pos_coh < n_lav_eq + n_rec_eq:
                c.add("REC-AL")
            comps.append(frozenset(c))
        return comps
    if rol == "tapa":
        n_rec_eq = 8  # >= 8 REC-AL por equipo (24 total para 4 puestos/turno)
        return [
            frozenset({"TAP", "REC-AL"} if (idx // 3) < n_rec_eq else {"TAP"})
            for idx in range(p_nomina)
        ]
    if rol == "ciguenal":
        n_term_eq = 5  # >= 5 OP-70/80 por equipo (15 total para 1 puesto/turno)
        return [
            frozenset({"CIG", "OP-70/80"} if (idx // 3) < n_term_eq else {"CIG"})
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
                    (ocupacion_esp[e][d] for e in esps_p for d in range(ini, ini + duracion_bloque)),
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
) -> tuple[list[dict], dict[str, dict]]:
    """Asigna persona × fecha × turno para un rol cumpliendo 1.774 h, descansos y competencias."""
    fechas = calendario["fechas_abiertas"]
    n_dias = len(fechas)
    semanas = calendario["_semanas_indices"]
    subpuestos = _subpuestos_rol(rol, n_puestos)
    comps = _competencias_base_rol(rol, p_nomina)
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
        # En tapa/ciguenal (tam_equipo=18, n_puestos=17), cap_off=1 por cohorte -> 18*10 = 180 <= 235 días.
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
            por_turno: dict[str, list[int]] = {"M": [], "T": [], "N": []}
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

                    def exceso_proyectado(p: int) -> tuple[float, float, int]:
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
                        extras_desc = sorted(
                            disponibles, key=exceso_proyectado, reverse=True
                        )[:sobra]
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
                    cands = [
                        p
                        for p in disponibles
                        if p not in usados and comp in comps[p]
                    ]
                    if not cands:
                        cands = [
                            p
                            for p in pool
                            if p not in usados and comp in comps[p]
                        ]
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
    """Calcula el mínimo descanso semanal en ventanas naturales lunes-domingo (168 h).

    epoch=2025-01-01 fue miércoles (+48 h desde lunes 2024-12-30); desplazando +48 h
    el límite semanal cae exactamente en lunes 00:00, capturando íntegro el fin de semana.
    Además verifica el descanso entre el último turno de cada semana y el primero de la siguiente.
    """
    if len(intervalos) < 2:
        return 168.0
    # Lunes 2024-12-30 00:00 está 48 h antes de 2025-01-01 00:00
    semana_de = lambda t: int((t + 48.0) // 168.0)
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
    pausas_mant = [oleada for sale, _, oleada in pausa_indirectos_cuadro if sale.startswith("mant_")]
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

    turnos_ordenados = [
        (fecha, turno) for fecha in cal["fechas_abiertas"] for turno in TURNOS
    ]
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
        n_cul_op = sum(1 for f in filas if f["puesto"].startswith("CUL_OP"))
        n_lav = sum(1 for f in filas if f["puesto"].startswith("CUL_LAV"))
        if n_lav == 2 and n_cul_op >= 1:
            pausas_lavado_cubiertas += 1
        # Pausas de indirectos: cada rol indirecto presente con todos sus puestos del turno
        if all(sum(1 for f in filas if f["rol"] == r) == puestos[r] for r in roles_indirectos_pausa):
            pausas_indirectos_cubiertas += 1
        presenciales_por_turno[ft] = {
            f["puesto"]: f for f in filas if f["relevo_presencial"]
        }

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
        "horas_relevo_verificadas_h": round(
            sum(f["horas_relevo"] for f in todas_asignaciones), 1
        ),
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
        "min_descanso_semanal_h": min(
            m["descanso_semanal_min_h"] for m in todas_personas.values()
        ),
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


def _capacidad_max_polivalencia_turnos(
    ausentes_por_rol: dict[str, int],
    puestos: dict[str, int],
    *,
    con_polivalencia: bool,
) -> dict[str, bool]:
    """Evalúa si en un turno concreto el bloque directo e indirecto cubre puestos sin bloquear."""
    # Directos de Al (62 puestos/turno: 2 LAV + 39 CUL + 8 REC-AL + 13 TAP)
    # y acero Fe (17 CIG: 1 OP-70/80 + 16 CIG)
    def_cul = ausentes_por_rol.get("culata", 0)
    def_tap = ausentes_por_rol.get("tapa", 0)
    def_cig = ausentes_por_rol.get("ciguenal", 0)

    if not con_polivalencia:
        # Sin polivalencia inter-rol: culata solo tolera 2 ausencias si ninguna cae en LAV (y con 156 en nómina
        # los ausentes se distribuyen aleatoriamente sobre LAV/REC/CUL); evaluamos la pérdida agregada:
        al_ok = (
            def_cul <= UMBRAL_DEFICIT_DIRECTO_SIN_SUST["CUL"]
            and def_tap <= UMBRAL_DEFICIT_DIRECTO_SIN_SUST["TAP"]
        )
        cig_ok = def_cig <= UMBRAL_DEFICIT_DIRECTO_SIN_SUST["CIG"]
    else:
        # Con polivalencia Al (LAV <- CUL <-> REC-AL <-> TAP):
        # El bloque de Aluminio tolera hasta 2 (CUL) + 2 (REC-AL) + 3 (TAP) = 7 ausencias en el turno
        # manteniendo >= 53,805 pz/h, siempre que LAV quede cubierto desde CUL (capacidad <= 7 en Al).
        al_ok = (def_cul + def_tap) <= 7
        cig_ok = def_cig <= UMBRAL_DEFICIT_DIRECTO_SIN_SUST["CIG"]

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
        ind_ok = def_man == 0 and all(
            ausentes_por_rol.get(r, 0) < puestos[r] for r in ind_roles_singulares
        )
    else:
        # Con polivalencia mínima de indirectos:
        # - Mantenimiento: el turno necesita una competencia mecánica y otra eléctrica/CNC, y el
        #   polivalente cubre cualquiera de las dos. Bastan 2 presentes de cualquier tipo, así que se
        #   toleran n - 2 ausencias combinadas (3/turno: 1; cov4, 4/turno: 2) con apoyo de nivel 1
        #   o traslado de preventivo; con 3 ausentes en cov4 queda 1 persona y falta una competencia.
        # - Calidad (2/turno): verificador <-> laboratorio SUP-03 (toleran 1 ausencia en el par).
        # - Utillaje/Coordinación (2/turno): coordinador <-> utillaje SUP-04 + líder de célula (toleran 1).
        # - Manutención (2 o 3/turno): IN <-> OUT + respaldo de carretillero REC-AL (toleran 1).
        def_mant = sum(
            ausentes_por_rol.get(r, 0)
            for r in ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")
        )
        def_cal = ausentes_por_rol.get("calidad_lab_sup03", 0) + ausentes_por_rol.get(
            "calidad_verificador", 0
        )
        def_uti = ausentes_por_rol.get("utillaje_sup04", 0) + ausentes_por_rol.get(
            "coordinador_turno", 0
        )
        n_mant = sum(puestos[r] for r in ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente"))
        ind_ok = def_mant <= n_mant - 2 and def_cal <= 1 and def_uti <= 1 and def_man <= 1

    return {"directos_ok": al_ok and cig_ok, "indirectos_ok": ind_ok}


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

    rng = random.Random(semilla)

    def evaluar_escenario(cuad: dict) -> dict:
        # Cada titular asignado y cada reserva faltan con probabilidad `ausencia_tasa`; las
        # reservas presentes del mismo rol cubren las bajas del día en un turno compatible.
        reservas = _reservas_por_rol_dia(cuad, calendario)

        turnos_def_dir_sin = 0
        turnos_def_ind_sin = 0
        turnos_def_dir_con = 0
        turnos_def_ind_con = 0
        turnos_lav_en_riesgo_sin = 0
        turnos_tot = replicas * turnos_anuales

        for _rep in range(replicas):
            # Último día y turno cubierto por cada reserva en esta réplica
            ultima_cobertura: dict[str, tuple[int, int]] = {}
            for fecha in calendario["fechas_abiertas"]:
                dia = date.fromisoformat(fecha).toordinal()
                ausentes_turno_rol: dict[str, dict[str, int]] = {t: {} for t in TURNOS}
                for rol, n_p in puestos.items():
                    bajas = [
                        sum(1 for _ in range(n_p) if rng.random() < ausencia_tasa) for _ in TURNOS
                    ]
                    for persona, primero, ultimo in reservas[rol, fecha]:
                        if rng.random() < ausencia_tasa:
                            continue
                        dia_ant, turno_ant = ultima_cobertura.get(persona, (0, 0))
                        if dia_ant == dia - 1:
                            primero = max(primero, turno_ant)
                        posibles = [i for i in range(primero, ultimo + 1) if bajas[i] > 0]
                        if posibles:
                            i = max(posibles, key=lambda i: (bajas[i], rng.random()))
                            bajas[i] -= 1
                            ultima_cobertura[persona] = (dia, i)
                    for t, d_t in zip(TURNOS, bajas, strict=True):
                        ausentes_turno_rol[t][rol] = d_t

                for t in TURNOS:
                    aus_t = ausentes_turno_rol[t]
                    # Sin polivalencia: si falta 1 en culata, prob 2/45 de caer en CUL-03 (LAV)
                    if aus_t.get("culata", 0) > 0 and rng.random() < (2.0 / 45.0) * aus_t["culata"]:
                        turnos_lav_en_riesgo_sin += 1
                    res_sin = _capacidad_max_polivalencia_turnos(aus_t, puestos, con_polivalencia=False)
                    res_con = _capacidad_max_polivalencia_turnos(aus_t, puestos, con_polivalencia=True)
                    if not res_sin["directos_ok"]:
                        turnos_def_dir_sin += 1
                    if not res_sin["indirectos_ok"]:
                        turnos_def_ind_sin += 1
                    if not res_con["directos_ok"]:
                        turnos_def_dir_con += 1
                    if not res_con["indirectos_ok"]:
                        turnos_def_ind_con += 1

        return {
            "replicas": replicas,
            "turnos_simulados": turnos_tot,
            "sin_polivalencia": {
                "turnos_riesgo_directos_pct": round(100.0 * turnos_def_dir_sin / turnos_tot, 3),
                "turnos_riesgo_lavado_cul03_pct": round(100.0 * turnos_lav_en_riesgo_sin / turnos_tot, 3),
                "turnos_bloqueo_indirectos_singulares_pct": round(
                    100.0 * turnos_def_ind_sin / turnos_tot, 3
                ),
            },
            "con_matriz_minima_polivalencia": {
                "turnos_riesgo_directos_pct": round(100.0 * turnos_def_dir_con / turnos_tot, 3),
                "turnos_bloqueo_indirectos_singulares_pct": round(
                    100.0 * turnos_def_ind_con / turnos_tot, 3
                ),
            },
        }

    matriz_minima = {
        "directos_aluminio": [
            {
                "origen": "CUL (39/turno)",
                "destino": "LAV CUL-03 (2/turno)",
                "minimo_habilitados_por_turno": 4,
                "regla": "Relevo de pausas (40 min/turno) y cobertura de ausencias en CUL-03; evita caída del -32,85 % en culata.",
            },
            {
                "origen": "REC-AL (8/turno)",
                "destino": "CUL (39/turno)",
                "minimo_habilitados_por_turno": 4,
                "regla": "REC-AL tolera hasta -2 sin perder caudal; cubre un tercer ausente en CUL antes de cruzar el umbral -3 (-3,65 %).",
            },
            {
                "origen": "TAP (13/turno)",
                "destino": "REC-AL (8/turno)",
                "minimo_habilitados_por_turno": 3,
                "regla": "TAP tolera hasta -3 (54,66 pz/h) y respalda REC-AL cuando REC-AL cede personal a CUL.",
            },
        ],
        "directos_acero": [
            {
                "origen": "CIG (16/turno)",
                "destino": "OP-70/OP-80 (1/turno, entrega presencial)",
                "minimo_habilitados_por_turno": 4,
                "regla": "Al menos 4 operarios certificados por cohorte (12 en nómina) para garantizar relevo presencial sin rebasar 1.774 h.",
            }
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
        "cuadrante_base_289_sin_reserva_ante_absentismo": evaluar_escenario(cuad_base),
        "cuadrante_absentismo_con_reserva": evaluar_escenario(cuad_abs),
        "matriz_minima_polivalencia": matriz_minima,
    }
