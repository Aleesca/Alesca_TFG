"""Simula la cobertura real por turno sobre U-45 comercial con desplazamientos,
habilitaciones, pausas escalonadas, relevos y servicios indirectos parametrizados.

Publica `data/fabricacion/resultados/cobertura-turno-u45.json` en el almacén SQLite.
"""

from __future__ import annotations

import heapq
import math
import random
from collections import defaultdict

import almacen_datos as datos
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import (
    adaptar_fases,
    clave_polivalente,
    nombre_polivalente_con_relevo,
)
from simulacion_determinista import simulacion_determinista as det

DESTINO = "data/fabricacion/resultados/cobertura-turno-u45.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
CONTRASTE_MANUT = "data/fabricacion/resultados/contraste-manutencion-comercial-iu.json"
CONTRASTE_PERS = "data/fabricacion/resultados/contraste-personal-estocastico.json"
METODO_SUP03 = "data/fabricacion/resultados/metodo-humano-sup03.json"
INTRALOGISTICA_AUTO = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"

VELOCIDAD_PEATON_M_S = 1.2
TURNO_S = 8 * 3600.0
# Antecedente de 20 min / ocho oleadas para el bloque histórico de directos y la sensibilidad
# antecedente_sin_relevistas_20min de mantenimiento en cobertura-turno-u45.json.
PAUSA_S = 20 * 60.0  # por persona y turno en el calendario de oleadas y sensibilidad 20 min
SOLAPE_RELEVO_S = 10 * 60.0  # relevo en puesto
OLEADAS_PAUSA = 8
# Régimen vigente: 40 min/turno en tres pausas (10+20+10) fuera de los 40 min extremos.
PAUSAS_TURNO_MIN = (10, 20, 10)
PAUSA_TOTAL_S = sum(PAUSAS_TURNO_MIN) * 60.0
INICIOS_PAUSAS_10_20_10_S = (2.0 * 3600.0, 3.5 * 3600.0, 6.0 * 3600.0)
REGIMEN_PAUSAS_MANT_VIGENTE = "continua"
ENTRADAS_TURNO_VENTANA = 540  # ~10,03 h (> 1 turno completo con todas las oleadas)
HORAS_ANUALES = 5640.0
ENTRADAS_ANUALES = 303461
CAUDAL_OBJETIVO_PZ_H = ENTRADAS_ANUALES / HORAS_ANUALES
TURNOS_ANUALES = HORAS_ANUALES / 8.0

# Sustitución por competencia (hipótesis): polivalencia intrafamilia y recepción
# común de Al. La célula Fe no admite relevo desde Al ni a la inversa.
SUSTITUTOS = {
    "recepcion_comun": ("CUL", "TAP"),
    "CUL": ("recepcion_comun",),
    "LAV": ("CUL",),
    "TAP": ("recepcion_comun",),
    "CIG": (),
}
# Las rutas al aseo del centro de culata se nombran por zona del encaje
ORIGENES_ASEO = {"centro_culata": ("CUL-A-", "CUL-BRUTO", "CUL-CIERRES")}
LAVADO_DEDICADOS = 2  # CUL-03, igual que el reparto 39+2 del piloto integrado

# Mantenimiento: respuestas del apoyo externo ensayadas sin valor adoptado
RESPUESTAS_EXTERNAS_H = (1.0, 4.0)
# Pausa de cada técnico, escalonada para que solo falte uno (inicio desde el turno, s)
PAUSA_MANT_S = {"mec": 2.0 * 3600.0, "elec": 2.0 * 3600.0 + PAUSA_S, "poli": 2.0 * 3600.0 + 2 * PAUSA_S}

# Mapeo recurso DES -> prefijos/ids de bloque en encaje-comercial U-45
MAPEO_BLOQUE_U45 = {
    "recepcion": ("REC-AL",),
    "centro_culata": ("CUL-01",),
    "banco_culata": ("CUL-02",),
    "lavadora_culata": ("CUL-03",),
    "metrologia_culata": ("CUL-04",),
    "centro_tapa": ("TAP-01",),
    "banco_tapa": ("TAP-02",),
    "lavadora_tapa": ("TAP-03",),
    "control_tapa": ("TAP-04",),
    "recepcion_ciguenal": ("OP-10",),
    "torno_pistas_OP20": ("OP-20-1",),
    "turn_mill_OP30_40_50": ("OP-30", "OP-40", "OP-50"),
    "centro_taladrado_OP60_110": ("OP-60", "OP-110"),
    "celda_induccion_OP70": ("OP-70",),
    "horno_revenido_OP80": ("OP-80",),
    "rectificadora_cbn_OP90": ("OP-90",),
    "torno_extremos_OP100": ("OP-100",),
    "desbarbado_lavado_OP120": ("OP-120",),
    "equilibradora_OP130": ("OP-130",),
    "control_final_OP140": ("OP-140",),
}

RECURSOS_MANUALES = frozenset(
    {
        "recepcion",
        "banco_culata",
        "metrologia_culata",
        "banco_tapa",
        "control_tapa",
        "recepcion_ciguenal",
        "control_final_OP140",
    }
)


def _extraer_centroides_u45(encaje_comercial: dict) -> dict[str, tuple[float, float]]:
    """Calcula el centroide medio (x, y) en U-45 para cada recurso productivo y SUP-01."""
    elementos = encaje_comercial["layouts"]["U-45"]["layout"]["elementos"]
    centroides: dict[str, tuple[float, float]] = {}
    for recurso, prefijos in MAPEO_BLOQUE_U45.items():
        pts = [
            (e["x_m"] + e["ancho_m"] / 2.0, e["y_m"] + e["alto_m"] / 2.0)
            for e in elementos
            if any(
                e["id"].startswith(p) or e.get("canonical_id", "").startswith(p)
                for p in prefijos
            )
            and not e["id"].endswith("-RES")
        ]
        if not pts:
            raise ValueError(f"No se encontraron bloques en U-45 para {recurso}")
        centroides[recurso] = (
            sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts),
        )
    sup01_pts = [
        (e["x_m"] + e["ancho_m"] / 2.0, e["y_m"] + e["alto_m"] / 2.0)
        for e in elementos
        if e["id"].startswith("SUP-01")
    ]
    centroides["SUP-01"] = (
        sum(p[0] for p in sup01_pts) / len(sup01_pts),
        sum(p[1] for p in sup01_pts) / len(sup01_pts),
    )
    return centroides


def _matriz_desplazamientos_s(
    centroides: dict[str, tuple[float, float]],
    parque: dict[str, int],
    factor_subzona: float = 0.5,
) -> dict:
    """Calcula tiempos de desplazamiento peatonal (Manhattan / 1,2 m/s) en U-45."""
    # Distancia media entre máquinas adyacentes de una misma celda/recurso (m)
    dist_intra_m = {
        "centro_culata": 8.0,
        "metrologia_culata": 6.0,
        "banco_culata": 5.0,
        "lavadora_culata": 6.0,
        "centro_tapa": 7.0,
        "rectificadora_cbn_OP90": 7.0,
    }
    tiempos_intra = {
        r: round(dist_intra_m.get(r, 4.5) / VELOCIDAD_PEATON_M_S, 3)
        for r in MAPEO_BLOQUE_U45
    }

    # Distancias Manhattan entre centroides de recursos dentro de la misma familia
    inter_m: dict[str, dict[str, float]] = {}
    for r1 in MAPEO_BLOQUE_U45:
        inter_m[r1] = {}
        x1, y1 = centroides[r1]
        for r2 in MAPEO_BLOQUE_U45:
            x2, y2 = centroides[r2]
            if r1 == r2:
                inter_m[r1][r2] = dist_intra_m.get(r1, 4.5)
            else:
                # Factor 0,5 porque en polivalencia cada operario se asigna a subzona contigua
                inter_m[r1][r2] = round(factor_subzona * (abs(x1 - x2) + abs(y1 - y2)), 2)

    # Distancia media de mantenimiento desde SUP-01 ponderada por las 79 máquinas electromecánicas
    x0, y0 = centroides["SUP-01"]
    recursos_elec = [r for r in MAPEO_BLOQUE_U45 if r not in RECURSOS_MANUALES]
    total_maquinas_elec = sum(parque[r] for r in recursos_elec)
    dist_media_mant_m = (
        sum(
            (abs(centroides[r][0] - x0) + abs(centroides[r][1] - y0)) * parque[r]
            for r in recursos_elec
        )
        / total_maquinas_elec
    )

    return {
        "velocidad_peaton_m_s": VELOCIDAD_PEATON_M_S,
        "tiempos_intra_celda_s": tiempos_intra,
        "distancias_entre_recursos_m": inter_m,
        "distancia_media_sup01_a_maquinas_m": round(dist_media_mant_m, 2),
        "tiempo_desplazamiento_mantenedor_ida_vuelta_s": round(
            2.0 * dist_media_mant_m / VELOCIDAD_PEATON_M_S, 1
        ),
    }


def _simular_turno_directo(
    caso: dict,
    fases_por_sub: dict,
    dotacion: dict[str, int],
    grupo_por_recurso: dict[str, str],
    desplazamientos: dict,
    *,
    con_pausas: bool = True,
    con_desplazamientos: bool = True,
    salida_aseo_s: dict[str, float] | None = None,
    relevo_lavado: bool = False,
) -> dict:
    """Simulación DES cronológica fase a fase con desplazamientos y pausas escalonadas."""
    rutas = caso["rutas"]
    parque = caso["parque"]
    intervalo = caso["intervalo_s"]

    # Ventana de pausas escalonadas en 8 oleadas de 20 min (entre t=2,0h y t=4,67h de cada turno)
    def ventana_pausa(indice_persona: int, turno_idx: int) -> tuple[float, float]:
        oleada = indice_persona % OLEADAS_PAUSA
        inicio = turno_idx * TURNO_S + 2.0 * 3600.0 + oleada * PAUSA_S
        return inicio, inicio + PAUSA_S

    # Operarios por grupo: [libre_en_s, ultimo_recurso, ultima_maquina, idx_persona]
    operarios: dict[str, list[list]] = {
        grupo: [[0.0, None, -1, i] for i in range(n)] for grupo, n in dotacion.items()
    }
    # Máquinas libres por recurso (pool de índices disponibles) y colas FIFO de espera de máquina
    maquinas_libres: dict[str, list[int]] = {r: list(range(u)) for r, u in parque.items()}
    cola_maquina: dict[str, list[tuple]] = defaultdict(list)
    # Colas FIFO de espera de operario por grupo: (t_req, seq, trabajo_dict)
    cola_operario: dict[str, list[tuple]] = defaultdict(list)
    contadores_lote: dict[str, int] = defaultdict(int)
    cestas: dict[tuple[str, int], list[tuple[int, float]]] = defaultdict(list)

    espera_personal_total_s = 0.0
    espera_personal_por_grupo: dict[str, float] = defaultdict(float)
    trabajo_humano_por_grupo: dict[str, float] = defaultdict(float)
    desplazamiento_por_grupo: dict[str, float] = defaultdict(float)
    peticiones_demoradas = 0
    fines_por_familia: dict[str, list[float]] = defaultdict(list)
    llegadas_pieza: dict[tuple[str, int], float] = {}

    # Tipos de evento:
    # 0 = LIBERAR_OPERARIO, 1 = FIN_FASE, 2 = LLEGADA_PASO
    eventos: list[tuple[float, int, int, dict]] = []
    seq = 0

    def push_ev(t: float, tipo: int, payload: dict) -> None:
        nonlocal seq
        seq += 1
        heapq.heappush(eventos, (t, tipo, seq, payload))

    def tiempo_desp(op: list, recurso: str, idx_maq: int) -> float:
        if not con_desplazamientos or op[1] is None:
            return 0.0
        if op[1] == recurso and op[2] == idx_maq:
            return 0.0
        if op[1] == recurso:
            return desplazamientos["tiempos_intra_celda_s"][recurso]
        return desplazamientos["distancias_entre_recursos_m"][op[1]][recurso] / VELOCIDAD_PEATON_M_S

    def operario_en_pausa(op: list, grupo: str, t: float) -> float:
        """Devuelve fin de la ausencia (pausa o aseo) activa en t; 0.0 si no hay."""
        turno_idx = int(t // TURNO_S)
        if relevo_lavado:
            # Los dos de CUL-03 no dejan el puesto: una persona de CUL cubre sus dos oleadas.
            ini = turno_idx * TURNO_S + 2.0 * 3600.0
            fin = ini + LAVADO_DEDICADOS * PAUSA_S
            if grupo == "LAV":
                return 0.0
            if grupo == "CUL" and op[3] == LAVADO_DEDICADOS and ini <= t < fin:
                return fin
        if con_pausas:
            p_ini, p_fin = ventana_pausa(op[3], turno_idx)
            if p_ini <= t < p_fin:
                return p_fin
        if salida_aseo_s:
            # Un trayecto por persona y turno, fuera de la pausa y escalonado cada 15 min.
            ini = turno_idx * TURNO_S + 5.0 * 3600.0 + (op[3] % OLEADAS_PAUSA) * 900.0
            if ini <= t < ini + salida_aseo_s[grupo]:
                return ini + salida_aseo_s[grupo]
        return 0.0

    def intentar_asignar_operario(grupo: str, t_actual: float) -> None:
        nonlocal espera_personal_total_s, peticiones_demoradas
        cola = cola_operario[grupo]
        while cola:
            req_t, _, job = cola[0]
            recurso = job["recurso"]
            idx_maq = job["idx_maq"]
            candidatos = []
            prox_pausa_fin = math.inf
            for i, op in enumerate(operarios[grupo]):
                if op[0] <= t_actual + 1e-9:
                    p_fin = operario_en_pausa(op, grupo, t_actual)
                    if p_fin > 0.0:
                        prox_pausa_fin = min(prox_pausa_fin, p_fin)
                    else:
                        candidatos.append((tiempo_desp(op, recurso, idx_maq), op[0], i))
            if not candidatos:
                if prox_pausa_fin < math.inf:
                    # El evento de liberación reintenta la petición cuando acaba la primera pausa.
                    push_ev(prox_pausa_fin, 0, {"grupo": grupo})
                return
            candidatos.sort()
            t_desp, _, op_i = candidatos[0]
            cola.pop(0)
            op = operarios[grupo][op_i]
            t_ini = t_actual + t_desp
            dur = job["dur_actual"]
            t_fin = t_ini + dur
            espera = max(0.0, t_ini - req_t)
            if espera > 1e-6:
                espera_personal_total_s += espera
                espera_personal_por_grupo[grupo] += espera
                peticiones_demoradas += 1
            op[0] = t_fin
            op[1] = recurso
            op[2] = idx_maq
            trabajo_humano_por_grupo[grupo] += dur
            desplazamiento_por_grupo[grupo] += t_desp
            push_ev(t_fin, 0, {"grupo": grupo})
            push_ev(t_fin, 1, job)

    def avanzar_job(job: dict, t_actual: float) -> None:
        recurso = job["recurso"]
        grupo = grupo_por_recurso[recurso]
        cola_fases = job["fases_pendientes"]
        if not cola_fases:
            maquinas_libres[recurso].append(job["idx_maq"])
            if cola_maquina[recurso]:
                sig_job = cola_maquina[recurso].pop(0)
                iniciar_en_maquina(sig_job, t_actual)
            for pid in job["ids_salida"]:
                push_ev(
                    t_actual,
                    2,
                    {"fam": job["fam"], "pid": pid, "idx_paso": job["idx_paso"] + 1},
                )
            return
        dur, es_manual = cola_fases.pop(0)
        if es_manual:
            job["dur_actual"] = dur
            cola_operario[grupo].append((t_actual, seq, job))
            intentar_asignar_operario(grupo, t_actual)
        else:
            push_ev(t_actual + dur, 1, job)

    def iniciar_en_maquina(job: dict, t_actual: float) -> None:
        recurso = job["recurso"]
        idx_maq = maquinas_libres[recurso].pop(0)
        job["idx_maq"] = idx_maq
        paso = job["paso"]
        fases_pendientes: list[tuple[float, bool]] = []
        for sub in paso.suboperaciones:
            if sub.preparacion_s > 0:
                if contadores_lote[sub.id] % sub.lote_preparacion == 0:
                    fases_pendientes.append((sub.preparacion_s, True))
                contadores_lote[sub.id] += paso.piezas_ciclo
            for f in fases_por_sub[sub.id]:
                fases_pendientes.append((f.duracion_s, bool(f.manual)))
        job["fases_pendientes"] = fases_pendientes
        avanzar_job(job, t_actual)

    for fam in det.FAMILIAS:
        for i in range(ENTRADAS_TURNO_VENTANA):
            llegadas_pieza[(fam, i)] = i * intervalo
            push_ev(i * intervalo, 2, {"fam": fam, "pid": i, "idx_paso": 0})

    while eventos:
        t_actual, tipo, _, payload = heapq.heappop(eventos)
        if tipo == 0:
            intentar_asignar_operario(payload["grupo"], t_actual)
        elif tipo == 1:
            avanzar_job(payload, t_actual)
        else:
            fam = payload["fam"]
            pid = payload["pid"]
            idx_paso = payload["idx_paso"]
            ruta = rutas[fam]
            if idx_paso >= len(ruta):
                fines_por_familia[fam].append(t_actual)
                continue
            paso = ruta[idx_paso]
            if paso.piezas_ciclo > 1:
                clave = (fam, idx_paso)
                cestas[clave].append((pid, t_actual))
                if len(cestas[clave]) < paso.piezas_ciclo:
                    continue
                lote = cestas.pop(clave)
                ids_salida = [p for p, _ in lote]
            else:
                ids_salida = [pid]
            job = {
                "fam": fam,
                "idx_paso": idx_paso,
                "paso": paso,
                "recurso": paso.recurso,
                "ids_salida": ids_salida,
            }
            if maquinas_libres[paso.recurso]:
                iniciar_en_maquina(job, t_actual)
            else:
                cola_maquina[paso.recurso].append(job)

    if any(cestas.values()):
        raise ValueError("Quedaron cestas incompletas en la ventana de 540 piezas")

    makespan_s = max(max(v) for v in fines_por_familia.values())
    corte_llegadas_s = (ENTRADAS_TURNO_VENTANA - 1) * intervalo
    caudal_por_familia = {
        fam: round(
            ENTRADAS_TURNO_VENTANA
            / ((max(fines_por_familia[fam]) - min(fines_por_familia[fam])) / 3600.0),
            3,
        )
        for fam in det.FAMILIAS
    }
    estancia_media_s = {
        fam: round(
            sum(
                fines_por_familia[fam][i] - llegadas_pieza[(fam, i)]
                for i in range(ENTRADAS_TURNO_VENTANA)
            )
            / ENTRADAS_TURNO_VENTANA,
            2,
        )
        for fam in det.FAMILIAS
    }
    utilizacion_por_grupo = {}
    for grupo, n in dotacion.items():
        cap_s = n * makespan_s
        act_s = trabajo_humano_por_grupo[grupo] + desplazamiento_por_grupo[grupo]
        utilizacion_por_grupo[grupo] = round(100.0 * act_s / cap_s, 2)

    return {
        "puestos_directos": sum(dotacion.values()),
        "dotacion_por_grupo": dict(dotacion),
        "terminadas_por_familia": {f: len(fines_por_familia[f]) for f in det.FAMILIAS},
        "makespan_s": round(makespan_s, 2),
        "corte_llegadas_s": round(corte_llegadas_s, 2),
        "caudal_realizado_pz_h": caudal_por_familia,
        "caudal_objetivo_pz_h": round(CAUDAL_OBJETIVO_PZ_H, 3),
        "estancia_media_s": estancia_media_s,
        "espera_personal_total_s": round(espera_personal_total_s, 2),
        "espera_personal_media_s_pieza": round(
            espera_personal_total_s / (3 * ENTRADAS_TURNO_VENTANA), 3
        ),
        "peticiones_demoradas": peticiones_demoradas,
        "espera_personal_por_grupo_s": {
            g: round(espera_personal_por_grupo[g], 2) for g in dotacion
        },
        "desplazamiento_total_h_persona": round(
            sum(desplazamiento_por_grupo.values()) / 3600.0, 3
        ),
        "utilizacion_humana_pct_por_grupo": utilizacion_por_grupo,
    }


PLAN_PREVENTIVO_FAMILIAS = (
    ("CNC Aluminio (CUL-01, TAP-01)", 50, 40.0, 56.0, "proceso"),
    ("CNC y CBN Acero (OP-20..60/110, OP-90, OP-100)", 14, 57.0, 72.0, "proceso"),
    ("Lavadoras acuosas (CUL-03, TAP-03, OP-120)", 8, 74.5, 40.0, "proceso"),
    ("Inducción (OP-70, sin análisis térmico/TUS)", 2, 98.0, 48.0, "proceso"),
    ("Hornos de revenido (OP-80, sin TUS ni CFD)", 3, 34.5, 24.0, "proceso"),
    ("Equilibradoras (OP-130, ISO 21940-21)", 2, 40.0, 24.0, "proceso"),
)


def _construir_plan_preventivo(medios_agv: int, medios_tripulados: int) -> dict:
    """Consolida la estimación de preventivo para el parque físico."""
    equipos = (
        *PLAN_PREVENTIVO_FAMILIAS,
        ("AGV/AMR intralogística 5N y taller", medios_agv, 15.0, 20.0, "manutencion"),
        ("Equipos tripulados residuales", medios_tripulados, 15.0, 20.0, "manutencion"),
    )
    familias = []
    for nombre, uds, lv_u, fuera_u, bloque in equipos:
        lv_h = round(uds * lv_u, 1)
        fuera_h = round(uds * fuera_u, 1)
        familias.append(
            {
                "familia": nombre,
                "bloque": bloque,
                "unidades": uds,
                "horas_lv_por_unidad_anuales": lv_u,
                "horas_fuera_turno_por_unidad_anuales": fuera_u,
                "horas_lv_anuales": lv_h,
                "horas_fuera_turno_anuales": fuera_h,
                "horas_totales_anuales": round(lv_h + fuera_h, 1),
            }
        )
    proc_lv = round(sum(f["horas_lv_anuales"] for f in familias if f["bloque"] == "proceso"), 1)
    proc_fuera = round(
        sum(f["horas_fuera_turno_anuales"] for f in familias if f["bloque"] == "proceso"), 1
    )
    total_lv = round(sum(f["horas_lv_anuales"] for f in familias), 1)
    total_fuera = round(sum(f["horas_fuera_turno_anuales"] for f in familias), 1)
    return {
        "activos_totales": sum(f["unidades"] for f in familias),
        "maquinas_proceso": sum(f["unidades"] for f in familias if f["bloque"] == "proceso"),
        "medios_manutencion": sum(
            f["unidades"] for f in familias if f["bloque"] == "manutencion"
        ),
        "horas_proceso_lv_anuales": proc_lv,
        "horas_proceso_fuera_turno_anuales": proc_fuera,
        "horas_lv_anuales": total_lv,
        "horas_fuera_turno_anuales": total_fuera,
        "horas_totales_anuales": round(total_lv + total_fuera, 1),
        "puestos_equivalentes_lv": round(total_lv / HORAS_ANUALES, 4),
        "puestos_equivalentes_totales": round((total_lv + total_fuera) / HORAS_ANUALES, 4),
        "alcance": (
            "Estimación bottom-up por familia de equipo en 3 turnos (5.640 h/año L-V). "
            "Excluye mantenimiento autónomo diario de nivel 1 (operarios directos) y análisis térmico/TUS/CFD de OP-70/OP-80. "
            "El bloque fuera de turno corresponde a sábados, parada de agosto y campañas OEM/FEM 4.004."
        ),
        "familias": familias,
    }


def _disponibilidad(mttf_op_h: float, esperas_s: list[float], reparaciones_s: list[float]) -> dict:
    """Disponibilidad con espera y desplazamiento, sobre el mismo MTTF de entrada.

    La reparación activa ya está en la disponibilidad que usa producción: solo la
    espera y el desplazamiento añaden parada. El preventivo no se suma como parada.
    """
    if not reparaciones_s:
        return {"parada_media_por_fallo_min": 0.0, "disponibilidad_resultante_pct": 100.0}
    parada_h = (sum(esperas_s) + sum(reparaciones_s)) / len(reparaciones_s) / 3600.0
    return {
        "parada_media_por_fallo_min": round(parada_h * 60.0, 2),
        "disponibilidad_resultante_pct": round(100.0 * mttf_op_h / (mttf_op_h + parada_h), 3),
    }


def _ventanas_pausa_mantenimiento(
    servs_todos: list[tuple[str, int]], modo_pausas: str
) -> dict[tuple[str, int], tuple[tuple[float, float], ...]]:
    """Ventanas de pausa dentro del turno (s) según régimen de mantenimiento."""
    if modo_pausas == "continua":
        return {sv: () for sv in servs_todos}
    if modo_pausas == "10_20_10":
        return {
            sv: tuple(
                (ini + idx * (dur_min * 60.0), ini + (idx + 1) * (dur_min * 60.0))
                for ini, dur_min in zip(INICIOS_PAUSAS_10_20_10_S, PAUSAS_TURNO_MIN, strict=True)
            )
            for idx, sv in enumerate(servs_todos)
        }
    if modo_pausas == "20min":
        pausa_srv: dict[tuple[str, int], float] = {
            ("mec", 0): PAUSA_MANT_S["mec"],
            ("elec", 0): PAUSA_MANT_S["elec"],
            ("poli", 0): PAUSA_MANT_S["poli"],
        }
        extra_idx = 0
        for sv in servs_todos:
            if sv not in pausa_srv:
                pausa_srv[sv] = 2.0 * 3600.0 + ((3 + extra_idx) % OLEADAS_PAUSA) * PAUSA_S
                extra_idx += 1
        return {sv: ((ini, ini + PAUSA_S),) for sv, ini in pausa_srv.items()}
    raise ValueError(f"modo_pausas desconocido: {modo_pausas}")


def _simular_misma_cola_especialidades(
    eventos_corr: list[tuple[float, float, float]],
    preventivo_lv_h: float,
    p_mec: float,
    politica: str,
    horizonte_s: float,
    mttf_op_h: float,
    respuesta_externa_s: float | None = None,
    *,
    n_mec: int = 1,
    n_elec: int = 1,
    n_poli: int = 1,
    modo_pausas: str = REGIMEN_PAUSAS_MANT_VIGENTE,
) -> dict:
    """Simula n_mec mecánicos, n_elec eléctricos/CNC y n_poli polivalentes en cola con preventivo L-V.

    `preventivo_compartido` reparte el preventivo entre todos cuando no tienen
    correctivo de su especialidad y aplica `modo_pausas` (`continua`: cobertura
    de los 2 relevistas de P02 sin descontar pausas; `10_20_10`: 40 min/turno
    en tres pausas escalonadas sin relevistas; `20min`: antecedente de una
    pausa de 20 min). Con apoyo externo, el correctivo que sigue en cola tras
    `respuesta_externa_s` pasa al proveedor.
    """
    bloques_por_turno = 4
    n_turnos = round(HORAS_ANUALES / 8.0)
    n_bloques_prev = n_turnos * bloques_por_turno
    espaciado_prev_s = TURNO_S / bloques_por_turno
    dur_prev_s = (preventivo_lv_h * 3600.0) / n_bloques_prev if preventivo_lv_h > 0.0 else 0.0

    servs_mec = [("mec", i) for i in range(n_mec)]
    servs_elec = [("elec", i) for i in range(n_elec)]
    servs_poli = [("poli", i) for i in range(n_poli)]
    servs_todos = servs_mec + servs_elec + servs_poli
    ventanas_pausa = _ventanas_pausa_mantenimiento(servs_todos, modo_pausas)

    # Cola de eventos: (t, tipo, seq, payload)
    # tipo: -1=INICIO_PAUSA, 0=FIN_SERVICIO, 1=LLEGADA_CORR, 2=LLEGADA_PREV, 3=AVISO_EXTERNO, 4=FIN_PAUSA
    # Una pausa que llega con el técnico ocupado espera a que acabe y se disfruta entera (no se absorbe).
    ev: list[tuple[float, int, int, tuple]] = []
    seq = 0
    for t_lleg, dur_s, u_esp in eventos_corr:
        seq += 1
        esp = "mec" if u_esp < p_mec else "elec"
        heapq.heappush(ev, (t_lleg, 1, seq, (esp, dur_s)))
    if preventivo_lv_h > 0.0:
        for k in range(n_bloques_prev):
            seq += 1
            heapq.heappush(ev, (k * espaciado_prev_s, 2, seq, (dur_prev_s,)))
    con_pausas = politica == "preventivo_compartido" and modo_pausas != "continua"
    if con_pausas:
        for turno in range(n_turnos):
            for sv, ventanas in ventanas_pausa.items():
                for ini, fin in ventanas:
                    seq += 1
                    heapq.heappush(ev, (turno * TURNO_S + ini, -1, seq, (sv, fin - ini)))

    ocupado: dict[tuple[str, int], bool] = {sv: False for sv in servs_todos}
    pausando: dict[tuple[str, int], bool] = {sv: False for sv in servs_todos}
    pausas_pendientes: dict[tuple[str, int], list[float]] = {sv: [] for sv in servs_todos}
    uso_s = {"mec": 0.0, "elec": 0.0, "poli_corr": 0.0, "poli_prev": 0.0}
    cola_mec: list[tuple[float, float]] = []
    cola_elec: list[tuple[float, float]] = []
    cola_prev: list[tuple[float, float]] = []
    esperas_corr: list[float] = []
    esperas_mec: list[float] = []
    esperas_elec: list[float] = []
    reparaciones_s: list[float] = []
    externas_s: list[float] = []
    prev_ejec_s = 0.0

    def asignar(servidor: tuple[str, int], t_now: float, tipo_trab: str, t_lleg: float, dur: float) -> None:
        nonlocal seq, prev_ejec_s
        ocupado[servidor] = True
        fin = t_now + dur
        efectivo = max(0.0, min(fin, horizonte_s) - t_now)
        esp_srv = servidor[0]
        if tipo_trab == "prev":
            uso_s["poli_prev" if esp_srv == "poli" else esp_srv] += efectivo
            prev_ejec_s += efectivo
        else:
            esp_s = t_now - t_lleg
            esperas_corr.append(esp_s)
            reparaciones_s.append(dur)
            if tipo_trab == "mec":
                esperas_mec.append(esp_s)
            else:
                esperas_elec.append(esp_s)
            if esp_srv == "poli":
                uso_s["poli_corr"] += efectivo
            else:
                uso_s[esp_srv] += efectivo
        if fin < horizonte_s:
            seq += 1
            heapq.heappush(ev, (fin, 0, seq, (servidor,)))

    def reanudar_pausa(servidor: tuple[str, int], t_now: float) -> None:
        """Si el técnico queda libre con una pausa pendiente, la empieza ya y entera."""
        nonlocal seq
        if pausas_pendientes[servidor] and not ocupado[servidor] and not pausando[servidor]:
            pausando[servidor] = True
            seq += 1
            heapq.heappush(ev, (t_now + pausas_pendientes[servidor].pop(0), 4, seq, (servidor,)))

    def libre(servidor: tuple[str, int], t_now: float) -> bool:
        return not ocupado[servidor] and not pausando[servidor]

    def despachar(t_now: float) -> None:
        for sv in servs_mec:
            if libre(sv, t_now) and cola_mec:
                t_l, d = cola_mec.pop(0)
                asignar(sv, t_now, "mec", t_l, d)
        for sv in servs_elec:
            if libre(sv, t_now) and cola_elec:
                t_l, d = cola_elec.pop(0)
                asignar(sv, t_now, "elec", t_l, d)
        for sv in servs_poli:
            if libre(sv, t_now):
                if politica == "preventivo_protegido" and cola_prev:
                    t_l, d = cola_prev.pop(0)
                    asignar(sv, t_now, "prev", t_l, d)
                else:
                    cand_m = cola_mec[0][0] if cola_mec else math.inf
                    cand_e = cola_elec[0][0] if cola_elec else math.inf
                    if cand_m <= cand_e and cand_m < math.inf:
                        t_l, d = cola_mec.pop(0)
                        asignar(sv, t_now, "mec", t_l, d)
                    elif cand_e < math.inf:
                        t_l, d = cola_elec.pop(0)
                        asignar(sv, t_now, "elec", t_l, d)
                    elif cola_prev:
                        t_l, d = cola_prev.pop(0)
                        asignar(sv, t_now, "prev", t_l, d)
        if politica == "preventivo_compartido":
            for sv in servs_mec + servs_elec:
                if libre(sv, t_now) and cola_prev:
                    t_l, d = cola_prev.pop(0)
                    asignar(sv, t_now, "prev", t_l, d)

    while ev:
        t_now, tipo, _, payload = heapq.heappop(ev)
        if t_now >= horizonte_s:
            break
        if tipo == -1:
            pausas_pendientes[payload[0]].append(payload[1])
            reanudar_pausa(payload[0], t_now)
        elif tipo == 0:
            ocupado[payload[0]] = False
            reanudar_pausa(payload[0], t_now)
        elif tipo == 4:
            pausando[payload[0]] = False
            reanudar_pausa(payload[0], t_now)
        elif tipo == 1:
            esp, dur = payload
            cola = cola_mec if esp == "mec" else cola_elec
            trabajo = (t_now, dur)
            cola.append(trabajo)
            if respuesta_externa_s is not None:
                seq += 1
                heapq.heappush(ev, (t_now + respuesta_externa_s, 3, seq, (esp, trabajo)))
        elif tipo == 2:
            cola_prev.append((t_now, payload[0]))
        elif tipo == 3:
            esp, trabajo = payload
            cola = cola_mec if esp == "mec" else cola_elec
            if trabajo in cola:
                cola.remove(trabajo)
                esperas_corr.append(respuesta_externa_s)
                (esperas_mec if esp == "mec" else esperas_elec).append(respuesta_externa_s)
                reparaciones_s.append(trabajo[1])
                externas_s.append(trabajo[1])
        despachar(t_now)

    # Incluye en la espera de cierre los fallos aún en cola al terminar el horizonte
    pendientes = len(cola_mec) + len(cola_elec)
    for t_l, d in cola_mec:
        w = horizonte_s - t_l
        esperas_corr.append(w)
        esperas_mec.append(w)
        reparaciones_s.append(d)
    for t_l, d in cola_elec:
        w = horizonte_s - t_l
        esperas_corr.append(w)
        esperas_elec.append(w)
        reparaciones_s.append(d)

    def p95(vals: list[float]) -> float:
        if not vals:
            return 0.0
        s = sorted(vals)
        idx = min(len(s) - 1, int(0.95 * (len(s) - 1)))
        return s[idx] / 60.0

    prev_ejec_h = prev_ejec_s / 3600.0
    prev_dif_h = max(0.0, preventivo_lv_h - prev_ejec_h)
    cump_prev = 100.0 if preventivo_lv_h <= 0.0 else round(100.0 * prev_ejec_h / preventivo_lv_h, 2)
    return {
        "reparto_mecanico_pct": round(100.0 * p_mec, 1),
        "reparto_electrico_pct": round(100.0 * (1.0 - p_mec), 1),
        "fallos_atendidos": len(eventos_corr) - pendientes,
        "fallos_pendientes_cierre": pendientes,
        "intervenciones_externas": len(externas_s),
        "horas_externas": round(sum(externas_s) / 3600.0, 1),
        **_disponibilidad(mttf_op_h, esperas_corr, reparaciones_s),
        "espera_media_correctivo_min": round(
            (sum(esperas_corr) / len(esperas_corr)) / 60.0, 2
        )
        if esperas_corr
        else 0.0,
        "espera_p95_correctivo_min": round(p95(esperas_corr), 2),
        "espera_media_mecanico_min": round(
            (sum(esperas_mec) / len(esperas_mec)) / 60.0, 2
        )
        if esperas_mec
        else 0.0,
        "espera_media_electrico_min": round(
            (sum(esperas_elec) / len(esperas_elec)) / 60.0, 2
        )
        if esperas_elec
        else 0.0,
        "preventivo_ejecutado_h": round(prev_ejec_h, 1),
        "preventivo_diferido_h": round(prev_dif_h, 1),
        "cumplimiento_preventivo_pct": cump_prev,
        "utilizacion_mecanico_pct": round(100.0 * uso_s["mec"] / (n_mec * horizonte_s), 2),
        "utilizacion_electrico_pct": round(100.0 * uso_s["elec"] / (n_elec * horizonte_s), 2),
        "utilizacion_polivalente_pct": round(
            100.0 * (uso_s["poli_corr"] + uso_s["poli_prev"]) / (n_poli * horizonte_s), 2
        ),
        "utilizacion_polivalente_correctivo_pct": round(
            100.0 * uso_s["poli_corr"] / (n_poli * horizonte_s), 2
        ),
        "utilizacion_polivalente_preventivo_pct": round(
            100.0 * uso_s["poli_prev"] / (n_poli * horizonte_s), 2
        ),
    }


def _pausas_anuales_3_tecnicos_h(turnos_ano: int, modo_pausas: str) -> float:
    """Horas anuales descontadas por pausas en una dotación de 3 técnicos/turno."""
    if modo_pausas == "continua":
        return 0.0
    if modo_pausas == "10_20_10":
        return 3.0 * turnos_ano * (PAUSA_TOTAL_S / 3600.0)
    if modo_pausas == "20min":
        return 3.0 * turnos_ano * (PAUSA_S / 3600.0)
    raise ValueError(f"modo_pausas desconocido: {modo_pausas}")


def _conciliacion_y_refuerzo_mantenimiento(
    ev_a996: list[tuple[float, float, float]],
    ev_a980: list[tuple[float, float, float]],
    base_a996: dict,
    base_a980: dict,
    tiempo_desp_s: float,
    plan_prev: dict,
    horizonte_s: float,
    repartos: tuple[tuple[str, float], ...],
    *,
    modo_pausas: str = REGIMEN_PAUSAS_MANT_VIGENTE,
) -> dict:
    """Concilia calendario, preventivo y correctivo, y cuantifica refuerzos hacia >= 98 %."""
    turnos_ano = round(HORAS_ANUALES / 8.0)
    dias_ano = turnos_ano // 3
    cap_bruta_h = 3.0 * HORAS_ANUALES
    pausas_h = _pausas_anuales_3_tecnicos_h(turnos_ano, modo_pausas)
    cap_neta_h = cap_bruta_h - pausas_h
    prev_lv_h = plan_prev["horas_lv_anuales"]
    prev_fuera_h = plan_prev["horas_fuera_turno_anuales"]
    desp_a996_h = len(ev_a996) * tiempo_desp_s / 3600.0
    desp_a980_h = len(ev_a980) * tiempo_desp_s / 3600.0

    conciliacion_calendario = {
        "regimen_pausas_mantenimiento": modo_pausas,
        "dias_productivos_anuales": dias_ano,
        "turnos_anuales": turnos_ano,
        "horas_productivas_lv_h": HORAS_ANUALES,
        "horas_calendario_no_productivas_h": round(8760.0 - HORAS_ANUALES, 1),
        "capacidad_interna_3_tecnicos_bruta_h": cap_bruta_h,
        "pausas_internas_h": pausas_h,
        "capacidad_interna_3_tecnicos_neta_h": cap_neta_h,
        "preventivo_total_activos_h": plan_prev["horas_totales_anuales"],
        "preventivo_interno_lv_h": prev_lv_h,
        "preventivo_fuera_turno_bloque_4_4_h": prev_fuera_h,
        "correctivo_a996_h": base_a996["carga_correctiva_h_anuales"],
        "correctivo_a996_desplazamiento_h": round(desp_a996_h, 1),
        "carga_total_lv_a996_h": round(base_a996["carga_correctiva_h_anuales"] + prev_lv_h, 1),
        "ocupacion_neta_a996_pct": round(
            100.0 * (base_a996["carga_correctiva_h_anuales"] + prev_lv_h) / cap_neta_h, 2
        ),
        "correctivo_a980_h": base_a980["carga_correctiva_h_anuales"],
        "correctivo_a980_reparacion_activa_h": round(
            base_a980["carga_correctiva_h_anuales"] - desp_a980_h, 1
        ),
        "correctivo_a980_desplazamiento_h": round(desp_a980_h, 1),
        "carga_total_lv_a980_h": round(base_a980["carga_correctiva_h_anuales"] + prev_lv_h, 1),
        "ocupacion_neta_a980_pct": round(
            100.0 * (base_a980["carga_correctiva_h_anuales"] + prev_lv_h) / cap_neta_h, 2
        ),
        "nota_pausas": (
            "Con cobertura continua (2 relevistas de mantenimiento de P02, capaces de cubrir "
            "hasta 6 titulares en 10+20+10), las pausas no detraen horas de los puestos abiertos."
        ),
        "nota_fuera_turno": (
            f"Las {prev_fuera_h:,.1f}".replace(",", " ").replace(".", ",").replace(" ", ".")
            + " h fuera de turno se ejecutan en fines de semana, festivos y cierre "
            "de agosto vía Bloque 4.4 para no rebasar las 80 h/año de horas extra (ET art. 35.2)."
        ),
    }

    # Serie sin desplazamiento adicional (criterio homogéneo con MotorEstocastico donde MTTR=45 min ya incluye el total)
    ev_a980_sin_desp_extra = [(t, d - tiempo_desp_s, u) for t, d, u in ev_a980]
    mttf_a980 = 36.75
    techo_con_desp = _disponibilidad(mttf_a980, [0.0] * len(ev_a980), [d for _, d, _ in ev_a980])
    techo_sin_desp = _disponibilidad(
        mttf_a980, [0.0] * len(ev_a980_sin_desp_extra), [d for _, d, _ in ev_a980_sin_desp_extra]
    )

    opciones_specs = (
        ("actual_3_tecnicos_prev_interno", 1, 1, 1, prev_lv_h, None),
        ("actual_3_tecnicos_prev_externo_1h", 1, 1, 1, prev_lv_h, 3600.0),
        ("actual_3_tecnicos_traslado_prev_fuera_turno", 1, 1, 1, 0.0, None),
        ("refuerzo_4_tecnicos_1_1_2_prev_interno", 1, 1, 2, prev_lv_h, None),
        ("refuerzo_4_tecnicos_1_1_2_prev_fuera_turno", 1, 1, 2, 0.0, None),
        ("refuerzo_5_tecnicos_1_1_3_prev_interno", 1, 1, 3, prev_lv_h, None),
        ("refuerzo_5_tecnicos_1_1_3_prev_fuera_turno", 1, 1, 3, 0.0, None),
        ("refuerzo_6_tecnicos_1_1_4_prev_interno", 1, 1, 4, prev_lv_h, None),
        ("contrato_externo_correctivo_15min_prev_interno", 1, 1, 1, prev_lv_h, 900.0),
        ("contrato_externo_correctivo_15min_prev_fuera_turno", 1, 1, 1, 0.0, 900.0),
    )
    escenarios_refuerzo = {}
    for nombre, nm, ne, np_, ph, resp_s in opciones_specs:
        con_desp = {
            etq: _simular_misma_cola_especialidades(
                ev_a980, ph, p_mec, "preventivo_compartido", horizonte_s, mttf_a980, resp_s,
                n_mec=nm, n_elec=ne, n_poli=np_, modo_pausas=modo_pausas,
            )
            for etq, p_mec in repartos
        }
        sin_desp = {
            etq: _simular_misma_cola_especialidades(
                ev_a980_sin_desp_extra, ph, p_mec, "preventivo_compartido", horizonte_s, mttf_a980, resp_s,
                n_mec=nm, n_elec=ne, n_poli=np_, modo_pausas=modo_pausas,
            )
            for etq, p_mec in repartos
        }
        min_cd = min(v["disponibilidad_resultante_pct"] for v in con_desp.values())
        max_cd = max(v["disponibilidad_resultante_pct"] for v in con_desp.values())
        min_sd = min(v["disponibilidad_resultante_pct"] for v in sin_desp.values())
        max_sd = max(v["disponibilidad_resultante_pct"] for v in sin_desp.values())
        max_ext_h = max(v["horas_externas"] for v in con_desp.values())
        delta_tecnicos_turno = (nm + ne + np_) - 3
        escenarios_refuerzo[nombre] = {
            "tecnicos_turno": {"mec": nm, "elec": ne, "poli": np_, "total": nm + ne + np_},
            "delta_tecnicos_turno": delta_tecnicos_turno,
            "preventivo_interno_lv_h": ph,
            "preventivo_trasladado_fuera_turno_h": round(prev_lv_h - ph, 1),
            "respuesta_externa_min": None if resp_s is None else round(resp_s / 60.0, 1),
            "horas_externas_correctivo_max_h": max_ext_h,
            "con_desplazamiento_extra_pct": {
                "min": min_cd,
                "max": max_cd,
                "por_reparto": {k: v["disponibilidad_resultante_pct"] for k, v in con_desp.items()},
                "espera_media_min_por_reparto": {
                    k: v["espera_media_correctivo_min"] for k, v in con_desp.items()
                },
            },
            "con_mttr_45m_incluye_desp_pct": {
                "min": min_sd,
                "max": max_sd,
                "por_reparto": {k: v["disponibilidad_resultante_pct"] for k, v in sin_desp.items()},
                "alcanza_98pct_en_todos_repartos": min_sd >= 97.95,
            },
        }

    return {
        "conciliacion_calendario_y_cargas": conciliacion_calendario,
        "techo_matematico_a980": {
            "mttf_op_h": mttf_a980,
            "mttr_entrada_min": 45.0,
            "desplazamiento_ida_vuelta_min": round(tiempo_desp_s / 60.0, 2),
            "techo_teorico_con_desp_pct": round(
                100.0 * mttf_a980 / (mttf_a980 + 0.75 + tiempo_desp_s / 3600.0), 3
            ),
            "techo_muestra_con_desp_pct": techo_con_desp["disponibilidad_resultante_pct"],
            "techo_teorico_mttr_45m_total_pct": 98.0,
            "techo_muestra_mttr_45m_total_pct": techo_sin_desp["disponibilidad_resultante_pct"],
            "conclusion_techo": (
                "Si los 3,21 min de desplazamiento se suman sobre los 45,0 min de MTTR, el límite "
                "físico con espera nula es 97,86 % (97,88 % muestral): ningún refuerzo alcanza 98,00 % "
                "sin incluir el desplazamiento en el MTTR contractual o mejorar MTTF/MTTR. Bajo el "
                "criterio homogéneo del motor (MTTR=45 min total, techo 98,00 %), el mínimo para "
                "acreditar ~98,0 % en todos los repartos es +2 polivalentes (5/turno) con traslado "
                "de las 4.148,5 h de preventivo o +3 polivalentes (6/turno) manteniendo el preventivo interno."
            ),
        },
        "refuerzo_para_98pct": escenarios_refuerzo,
    }


def _simular_mantenimiento_anual(
    parque: dict[str, int],
    tiempo_desp_s: float,
    plan_prev: dict,
) -> dict:
    """Simula cola DES de mantenimiento (79 máquinas, 5.640 h) y contraste con especialidades."""
    maquinas_elec = sum(
        u for r, u in parque.items() if r not in RECURSOS_MANUALES
    )
    horizonte_s = HORAS_ANUALES * 3600.0
    uso_medio_maquina = 0.85
    preventivo_lv_h = plan_prev["horas_lv_anuales"]

    def correr_escenario(
        nombre: str, mttf_op_h: float, mttr_activo_s: float, mantenedores: int, semilla: int
    ) -> tuple[dict, list[tuple[float, float, float]]]:
        rng = random.Random(semilla)
        rng_esp = random.Random(semilla + 1000)
        tasa_fallo_s = uso_medio_maquina / (mttf_op_h * 3600.0)
        llegadas: list[float] = []
        for _ in range(maquinas_elec):
            t = 0.0
            while True:
                t += rng.expovariate(tasa_fallo_s)
                if t >= horizonte_s:
                    break
                llegadas.append(t)
        llegadas.sort()

        libres = [0.0] * mantenedores
        esperas_s = []
        servicio_total_s = 0.0
        eventos_crn: list[tuple[float, float, float]] = []
        for t_llegada in llegadas:
            idx = min(range(mantenedores), key=lambda i: libres[i])
            t_ini = max(t_llegada, libres[idx])
            esperas_s.append(t_ini - t_llegada)
            dur = rng.expovariate(1.0 / mttr_activo_s) + tiempo_desp_s
            eventos_crn.append((t_llegada, dur, rng_esp.random()))
            libres[idx] = t_ini + dur
            servicio_total_s += dur

        correctivo_h = servicio_total_s / 3600.0
        uso_total_pct = (
            100.0 * (correctivo_h + preventivo_lv_h) / (mantenedores * HORAS_ANUALES)
        )
        resumen = {
            "escenario": nombre,
            "maquinas_electromecanicas": maquinas_elec,
            "mantenedores_por_turno": mantenedores,
            "fallos_anuales_simulados": len(llegadas),
            "fallos_medios_por_turno": round(len(llegadas) / (HORAS_ANUALES / 8.0), 2),
            "carga_correctiva_h_anuales": round(correctivo_h, 1),
            "carga_preventiva_h_anuales": preventivo_lv_h,
            "espera_media_atencion_min": round(
                (sum(esperas_s) / len(esperas_s)) / 60.0, 2
            )
            if esperas_s
            else 0.0,
            "utilizacion_total_pct": round(uso_total_pct, 2),
            "disponibilidad_entrada_pct": round(
                100.0 * mttf_op_h / (mttf_op_h + mttr_activo_s / 3600.0), 3
            ),
            **_disponibilidad(mttf_op_h, esperas_s, [e[1] for e in eventos_crn]),
        }
        return resumen, eventos_crn

    base_a996, ev_a996 = correr_escenario("A996_base", 124.5, 1800.0, 3, 202601)
    base_a980, ev_a980 = correr_escenario("A980_ZF", 36.75, 2700.0, 3, 202602)

    repartos = (("50_50", 0.50), ("70_30", 0.70), ("100_0", 1.00))
    politicas = ("correctivo_prioritario_np", "preventivo_protegido", "preventivo_compartido")
    contraste_esc = {}
    apoyo_externo = {}
    for esc_id, evs, mttf_h in (("A996_base", ev_a996, 124.5), ("A980_ZF", ev_a980, 36.75)):
        contraste_esc[esc_id] = {
            pol: {
                etq: _simular_misma_cola_especialidades(
                    evs, preventivo_lv_h, p_mec, pol, horizonte_s, mttf_h
                )
                for etq, p_mec in repartos
            }
            for pol in politicas
        }
        apoyo_externo[esc_id] = {
            f"respuesta_{respuesta_h:g}_h": {
                etq: _simular_misma_cola_especialidades(
                    evs, preventivo_lv_h, p_mec, "preventivo_compartido", horizonte_s,
                    mttf_h, respuesta_h * 3600.0,
                )
                for etq, p_mec in repartos
            }
            for respuesta_h in RESPUESTAS_EXTERNAS_H
        }

    conciliacion_refuerzo = _conciliacion_y_refuerzo_mantenimiento(
        ev_a996, ev_a980, base_a996, base_a980, tiempo_desp_s, plan_prev, horizonte_s, repartos,
        modo_pausas=REGIMEN_PAUSAS_MANT_VIGENTE,
    )

    ev_a980_sin_desp_extra = [(t, d - tiempo_desp_s, u) for t, d, u in ev_a980]
    turnos_ano = round(HORAS_ANUALES / 8.0)
    cap_bruta_3 = 3.0 * HORAS_ANUALES
    carga_a996 = base_a996["carga_correctiva_h_anuales"] + preventivo_lv_h
    carga_a980 = base_a980["carga_correctiva_h_anuales"] + preventivo_lv_h
    casos_ref = (
        ("actual_3_tecnicos_prev_interno", 1, 1, 1, preventivo_lv_h),
        ("refuerzo_4_tecnicos_1_1_2_prev_interno", 1, 1, 2, preventivo_lv_h),
        ("refuerzo_4_tecnicos_1_1_2_prev_fuera_turno", 1, 1, 2, 0.0),
        ("refuerzo_5_tecnicos_1_1_3_prev_fuera_turno", 1, 1, 3, 0.0),
        ("refuerzo_6_tecnicos_1_1_4_prev_interno", 1, 1, 4, preventivo_lv_h),
    )
    comparativa_regimen = {}
    for etq_modo, modo in (
        ("cobertura_continua_2_relevistas", "continua"),
        ("sin_relevistas_10_20_10", "10_20_10"),
        ("antecedente_sin_relevistas_20min", "20min"),
    ):
        pausas_h = _pausas_anuales_3_tecnicos_h(turnos_ano, modo)
        cap_neta_h = cap_bruta_3 - pausas_h
        prev_comp = {
            etq: {
                k: v
                for k, v in _simular_misma_cola_especialidades(
                    ev_a980, preventivo_lv_h, p_mec, "preventivo_compartido",
                    horizonte_s, 36.75, modo_pausas=modo,
                ).items()
                if k in (
                    "disponibilidad_resultante_pct",
                    "espera_media_correctivo_min",
                    "preventivo_diferido_h",
                )
            }
            for etq, p_mec in repartos
        }
        ref_sd = {}
        for nom_ref, nm, ne, np_, ph in casos_ref:
            disps = [
                _simular_misma_cola_especialidades(
                    ev_a980_sin_desp_extra, ph, p_mec, "preventivo_compartido",
                    horizonte_s, 36.75, n_mec=nm, n_elec=ne, n_poli=np_, modo_pausas=modo,
                )["disponibilidad_resultante_pct"]
                for _, p_mec in repartos
            ]
            ref_sd[nom_ref] = {
                "min_pct": min(disps),
                "max_pct": max(disps),
                "alcanza_98pct_en_todos_repartos": min(disps) >= 97.95,
            }
        comparativa_regimen[etq_modo] = {
            "pausas_3_tecnicos_h": pausas_h,
            "capacidad_neta_3_tecnicos_h": cap_neta_h,
            "ocupacion_neta_a996_pct": round(100.0 * carga_a996 / cap_neta_h, 2),
            "ocupacion_neta_a980_pct": round(100.0 * carga_a980 / cap_neta_h, 2),
            "preventivo_compartido_3_tecnicos": prev_comp,
            "opciones_refuerzo_mttr_45m_total": ref_sd,
        }

    return {
        "especialidades_por_turno": {
            "mecanico_hidraulico_neumatico": 1,
            "electrico_electronico_cnc": 1,
            "polivalente_preventivo_correctivo": 1,
            "total": 3,
        },
        "desplazamiento_medio_ida_vuelta_s": tiempo_desp_s,
        "plan_preventivo_estimado": plan_prev,
        "escenarios": {
            "A996_base": base_a996,
            "A980_ZF": base_a980,
        },
        "contraste_misma_cola_especialidades_preventivo": {
            "hipotesis_sensibilidad": {
                "bloques_preventivo_por_turno": 4,
                "duracion_bloque_preventivo_h": round(
                    preventivo_lv_h / ((HORAS_ANUALES / 8.0) * 4), 4
                ),
                "preventivo_programado_lv_h_anuales": preventivo_lv_h,
                "repartos_mecanico_electrico": [etq for etq, _ in repartos],
                "politicas": list(politicas),
                "nota": (
                    "Sensibilidad paramétrica con CRN sobre las mismas llegadas y duraciones "
                    "que la cola común; los repartos 50/50-100/0 no sustituyen un catálogo "
                    "empírico de fallos por especialidad ni de tareas OEM cerradas."
                ),
            },
            "escenarios": contraste_esc,
        },
        "apoyo_externo_correctivo": {
            "criterio": (
                "Sensibilidad sin proveedor adoptado: preventivo compartido y, si un fallo sigue "
                "en cola al cumplirse la respuesta, lo repara un externo con la misma duración."
            ),
            "respuestas_h": list(RESPUESTAS_EXTERNAS_H),
            "escenarios": apoyo_externo,
        },
        "conciliacion_y_refuerzo_disponibilidad": conciliacion_refuerzo,
        "comparativa_regimen_pausas_a980": comparativa_regimen,
    }


def _con_lavado_dedicado(dotacion: dict[str, int], grupos: dict[str, str]) -> tuple[dict, dict]:
    """Separa de CUL las dos personas fijas en CUL-03."""
    dot = {**dotacion, "CUL": dotacion["CUL"] - LAVADO_DEDICADOS, "LAV": LAVADO_DEDICADOS}
    return dot, {**grupos, "lavadora_culata": "LAV"}


def _resumen_turno(sim: dict) -> dict:
    """Reduce un ensayo a caudal, holgura frente al objetivo y espera."""
    caudal = sim["caudal_realizado_pz_h"]
    return {
        "puestos_directos": sim["puestos_directos"],
        "dotacion_por_grupo": sim["dotacion_por_grupo"],
        "caudal_realizado_pz_h": caudal,
        "margen_minimo_pct": round(100.0 * (min(caudal.values()) / CAUDAL_OBJETIVO_PZ_H - 1.0), 2),
        "cumple": min(caudal.values()) >= CAUDAL_OBJETIVO_PZ_H,
        "espera_personal_media_s_pieza": sim["espera_personal_media_s_pieza"],
    }


def _ensayar_ausencias(caso: dict, fases: dict, desplazamientos: dict, bases: dict) -> dict:
    """Retira una persona de cada grupo y contrasta la mejor sustitución competente.

    Cubrir la ausencia de un grupo desde otro equivale a dejar el hueco en el donante.
    """
    salida = {}
    variantes = {
        f"{nombre}{sufijo}": (dotacion, grupos, relevo)
        for nombre, (dotacion, grupos) in bases.items()
        for sufijo, relevo in (("", False), ("_con_relevo_lavado", True))
    }
    for nombre, (dotacion, grupos, relevo) in variantes.items():
        def correr(dot: dict, grupos=grupos, relevo=relevo) -> dict:
            return _resumen_turno(
                _simular_turno_directo(
                    caso, fases, dot, grupos, desplazamientos, relevo_lavado=relevo
                )
            )

        sin_uno = {g: correr({**dotacion, g: dotacion[g] - 1}) for g in dotacion}
        dobles = {
            "recepcion_comun_y_LAV": correr(
                {**dotacion, "recepcion_comun": dotacion["recepcion_comun"] - 1, "LAV": dotacion["LAV"] - 1}
            )
        }
        mejores = {}
        for grupo in dotacion:
            opciones = (grupo, *SUSTITUTOS[grupo])
            hueco = max(opciones, key=lambda g: sin_uno[g]["margen_minimo_pct"])
            mejores[grupo] = {
                "sustituto_desde": None if hueco == grupo else hueco,
                "cumple": sin_uno[hueco]["cumple"],
                "margen_minimo_pct": sin_uno[hueco]["margen_minimo_pct"],
            }
        salida[nombre] = {
            "completa": correr(dotacion),
            "una_ausencia_sin_sustituir": sin_uno,
            "mejor_cobertura_por_competencia": mejores,
            "dos_ausencias_sin_sustituir": dobles,
        }
    return salida


def _trayectos_aseo(rutas_aseo: list[dict], parque: dict[str, int], grupos: dict[str, str], clave: str) -> dict:
    """Ida y vuelta media al aseo por grupo, ponderada por el parque de cada recurso."""
    suma: dict[str, float] = defaultdict(float)
    peso: dict[str, int] = defaultdict(int)
    for recurso, prefijos in MAPEO_BLOQUE_U45.items():
        tiempos = [
            r[clave]["ida_vuelta_s"]
            for r in rutas_aseo
            if any(r["origen"].startswith(p) for p in ORIGENES_ASEO.get(recurso, prefijos))
        ]
        if not tiempos:
            raise ValueError(f"Sin ruta al aseo para {recurso}")
        grupo = grupos[recurso]
        suma[grupo] += sum(tiempos) / len(tiempos) * parque[recurso]
        peso[grupo] += parque[recurso]
    return {g: round(suma[g] / peso[g], 1) for g in suma}


def _ensayar_recorridos(
    caso: dict, fases: dict, centroides: dict, encaje: dict, bases: dict
) -> dict:
    """Contrasta la subzona supuesta y el trayecto al aseo con y sin los núcleos de taller."""
    parque = caso["parque"]
    enteros = _matriz_desplazamientos_s(centroides, parque, factor_subzona=1.0)
    base = _matriz_desplazamientos_s(centroides, parque)
    rutas = encaje["aseos_taller"]["rutas"]
    casos = {}
    for nombre, (dotacion, grupos) in bases.items():
        def correr(
            despl: dict, aseo: dict | None = None, dotacion=dotacion, grupos=grupos
        ) -> dict:
            return _resumen_turno(
                _simular_turno_directo(
                    caso, fases, dotacion, grupos, despl,
                    salida_aseo_s=aseo, relevo_lavado=True,
                )
            )

        antes = _trayectos_aseo(rutas, parque, grupos, "antes")
        despues = _trayectos_aseo(rutas, parque, grupos, "despues")
        casos[nombre] = {
            "recorrido_entero_entre_puestos": correr(enteros),
            "aseo": {
                etiqueta: {
                    "ida_vuelta_media_por_grupo_s": tiempos,
                    "horas_anuales_trayecto_directos": round(
                        sum(dotacion[g] * tiempos[g] for g in dotacion) * TURNOS_ANUALES / 3600.0, 1
                    ),
                    "ensayo": correr(base, tiempos),
                }
                for etiqueta, tiempos in (("solo_sup08", antes), ("con_nucleos_taller", despues))
            },
        }
    return {
        "hipotesis": (
            "Con relevo de pausa en lavado. Un trayecto de ida y vuelta por persona y turno, "
            "fuera de la pausa y sin tiempo de uso. "
            "El recorrido entero usa la distancia Manhattan completa entre centroides."
        ),
        "casos": casos,
    }


def calcular() -> dict:
    """Ejecuta las simulaciones de cobertura real por turno y consolida indirectos."""
    catalogo = leer_catalogo()
    caso = det.construir_referencia()
    fases = adaptar_fases(catalogo, caso["rutas"])
    encaje_comercial = datos.load(ENCAJE_COMERCIAL)
    contraste_manut = datos.load(CONTRASTE_MANUT)
    contraste_pers = datos.load(CONTRASTE_PERS)
    metodo_sup03 = datos.load(METODO_SUP03)
    intra_auto = datos.load(INTRALOGISTICA_AUTO)

    centroides = _extraer_centroides_u45(encaje_comercial)
    desplazamientos = _matriz_desplazamientos_s(centroides, caso["parque"])

    # Grupos dedicados (1 grupo por recurso) vs polivalentes por familia
    dot_ded_86 = dict(contraste_pers["perfiles"]["dedicado_86"]["dotacion"])
    grupo_ded = {r: r for r in dot_ded_86}

    perfiles_pers = contraste_pers["perfiles"]
    clave_pol = clave_polivalente(perfiles_pers)
    dot_pol = dict(perfiles_pers[clave_pol]["dotacion"])
    grupo_pol = {"recepcion": "recepcion_comun"}
    for fam, ruta in caso["rutas"].items():
        for paso in ruta:
            if paso.recurso != "recepcion":
                grupo_pol[paso.recurso] = fam

    # Compensación de pausas escalonadas y desplazamientos en U-45
    dot_ded_91 = dict(dot_ded_86)
    for rec in ("recepcion", "centro_culata", "metrologia_culata", "centro_tapa", "rectificadora_cbn_OP90"):
        dot_ded_91[rec] += 1

    dot_pol_relevo = {
        "recepcion_comun": dot_pol["recepcion_comun"] + 1,
        "CUL": dot_pol["CUL"] + 3,
        "TAP": dot_pol["TAP"] + 1,
        "CIG": dot_pol["CIG"] + 1,
    }

    sim_ded_86 = _simular_turno_directo(
        caso, fases, dot_ded_86, grupo_ded, desplazamientos, con_pausas=True, con_desplazamientos=True
    )
    sim_ded_91 = _simular_turno_directo(
        caso, fases, dot_ded_91, grupo_ded, desplazamientos, con_pausas=True, con_desplazamientos=True
    )
    sim_pol_continuo = _simular_turno_directo(
        caso, fases, dot_pol, grupo_pol, desplazamientos, con_pausas=True, con_desplazamientos=True
    )
    n_pol_relevo = sum(dot_pol_relevo.values())
    id_pol_relevo = nombre_polivalente_con_relevo(n_pol_relevo)
    sim_pol_relevo = _simular_turno_directo(
        caso, fases, dot_pol_relevo, grupo_pol, desplazamientos, con_pausas=True, con_desplazamientos=True
    )

    bases = {
        "directos_79": _con_lavado_dedicado(dot_pol_relevo, grupo_pol),
        "directos_73": _con_lavado_dedicado(dot_pol, grupo_pol),
    }
    ausencias = _ensayar_ausencias(caso, fases, desplazamientos, bases)
    recorridos = _ensayar_recorridos(caso, fases, centroides, encaje_comercial, bases)

    # Conciliación expresa de intralogística automatizada (AGV/AMR + residual tripulado vs 16 tripulados previos)
    manut_u45 = contraste_manut["layouts"]["U-45"]
    resumen_auto = intra_auto["resumen_parque_unico_3_turnos"]
    residual_auto = intra_auto["operacion_tripulada_residual"]
    conductores_residuales = int(residual_auto["dotacion_residual_base_por_turno"])
    conductores_sens = int(residual_auto["sensibilidad_dotacion_residual_por_turno"])
    parque_agv = resumen_auto["agv_amr_parque_fisico_total"]
    tripulado_anterior = resumen_auto["antecedente_conductores_turno_tripulado"]
    intralogistica = {
        "modelo_vigente": "intralogistica_automatizada_agv_amr_con_residual_tripulado",
        "fuente_intralogistica": INTRALOGISTICA_AUTO,
        "parque_unico_agv_amr_3_turnos": {
            "subflotas": resumen_auto["subflotas_automatizadas"],
            "activos_base": resumen_auto["agv_amr_activos_base"],
            "standby_fisico": resumen_auto["agv_amr_standby_fisico"],
            "fisicos_totales": parque_agv,
            "por_subflota": {
                s["id"]: {
                    "activos": s["activos_base"],
                    "standby": s["standby_fisico_n_mas_1"],
                    "fisicos": s["parque_fisico_total"],
                }
                for s in intra_auto["subflotas_agv_amr"]
            },
        },
        "servicios_tripulados_residuales": {
            "muelle_in_y_retornables_s02": 1,
            "muelle_out_residuos_consumibles_incidencias": 1,
            "conductores_residuales_base": conductores_residuales,
            "conductores_residuales_sensibilidad": conductores_sens,
        },
        "antecedente_tripulado": {
            "pares_linea_base": int(manut_u45["flota_total_con_cul01_local"]["flota_base_total"]),
            "pares_linea_minima": int(manut_u45["flota_total_con_cul01_local"]["flota_minima_total"]),
            "conductores_muelles_almacen_residuos": 3,
            "total_conductores_turno_anterior": tripulado_anterior,
            "total_conductores_turno_minima_anterior": 15,
            "reduccion_puestos_turno_vs_anterior": tripulado_anterior - conductores_residuales,
        },
        "criterio_conciliacion": (
            f"El caso de estudio asigna los flujos de almacén 5N y suministro a línea a {parque_agv} "
            "AGV/AMR en un parque común a los tres turnos. El Bloque 2 recoge "
            f"{conductores_residuales} conductores residuales por turno para muelles, residuos, "
            f"consumibles e incidencias, frente a los {tripulado_anterior} del antecedente tripulado."
        ),
        "total_conductores_turno_base": conductores_residuales,
        "total_conductores_turno_sensibilidad_residual": conductores_sens,
    }

    mantenimiento = _simular_mantenimiento_anual(
        caso["parque"],
        desplazamientos["tiempo_desplazamiento_mantenedor_ida_vuelta_s"],
        _construir_plan_preventivo(
            parque_agv,
            resumen_auto["equipos_tripulados_residuales_en_servicio"],
        ),
    )

    calidad_y_utillaje = {
        "calidad_por_turno": {
            "tecnico_laboratorio_sup03": int(
                metodo_sup03["laboratorio_sup03"]["carga_humana_total"]["dotacion_recomendada_sup03_por_turno"]
            ),
            "verificador_calidad_planta": 1,
            "total": 2,
        },
        "utillaje_y_coordinacion_por_turno": {
            "tecnico_utillaje_preajuste_sup04": 1,
            "coordinador_jefe_turno": 1,
            "total": 2,
        },
    }

    indirectos_base = (
        intralogistica["total_conductores_turno_base"]
        + mantenimiento["especialidades_por_turno"]["total"]
        + calidad_y_utillaje["calidad_por_turno"]["total"]
        + calidad_y_utillaje["utillaje_y_coordinacion_por_turno"]["total"]
    )

    indirectos_sens = (
        intralogistica["total_conductores_turno_sensibilidad_residual"]
        + mantenimiento["especialidades_por_turno"]["total"]
        + calidad_y_utillaje["calidad_por_turno"]["total"]
        + calidad_y_utillaje["utillaje_y_coordinacion_por_turno"]["total"]
    )

    resumen_plantilla_turno = {
        "perfil_operativo_recomendado": {
            "id": id_pol_relevo,
            "directos_por_turno": n_pol_relevo,
            "indirectos_por_turno": indirectos_base,
            "total_taller_por_turno": n_pol_relevo + indirectos_base,
            "encaja_en_sup08_108": (n_pol_relevo + indirectos_base) <= 108,
            "holgura_frente_a_108": 108 - (n_pol_relevo + indirectos_base),
            "antecedente_tripulado_total_turno": (
                n_pol_relevo + indirectos_base - conductores_residuales + tripulado_anterior
            ),
            "justificacion": (
                "Cubre las 3 familias con polivalencia por familia, desplazamientos reales en U-45, "
                "pausas 10+20+10 min (cobertura continua en la referencia vigente) e indirectos conciliados "
                "(9/turno con intralogística automatizada AGV/AMR y 2 conductores residuales) dentro de "
                "108 plazas/turno de SUP-08. Con cobertura continua los relevistas absorben las pausas "
                "de CUL-03; en el antecedente de ocho oleadas se cubrían desde CUL (ausencias_y_sustituciones)."
            ),
        },
        "sensibilidad_dedicado": {
            "id": "dedicado_91_con_relevo_pausas",
            "directos_por_turno": 91,
            "indirectos_por_turno": indirectos_base,
            "total_taller_por_turno": 91 + indirectos_base,
            "encaja_en_sup08_108": (91 + indirectos_base) <= 108,
            "exceso_frente_a_108": max(0, (91 + indirectos_base) - 108),
        },
        "sensibilidad_residual_3_conductores": {
            "directos_por_turno": n_pol_relevo,
            "indirectos_por_turno": indirectos_sens,
            "total_taller_por_turno": n_pol_relevo + indirectos_sens,
        },
        "desglose_indirectos_base": {
            "intralogistica_total": intralogistica["total_conductores_turno_base"],
            "mantenimiento": mantenimiento["especialidades_por_turno"]["total"],
            "calidad": calidad_y_utillaje["calidad_por_turno"]["total"],
            "utillaje_y_coordinacion": calidad_y_utillaje["utillaje_y_coordinacion_por_turno"]["total"],
            "total": indirectos_base,
        },
    }

    return {
        "estado": "cobertura_real_turno_u45_simulada",
        "layout_referencia": "U-45 comercial (193,0 x 125,2 m)",
        "reglas_turno": {
            "duracion_turno_h": 8.0,
            "turnos_dia": 3,
            "regimen_pausas": {
                "/mantenimiento": (
                    "cobertura continua con relevistas (régimen vigente); sensibilidad sin relevistas "
                    "10+20+10 min (40 min/turno, la pausa se aplaza hasta acabar la reparación en curso)"
                ),
                "/simulaciones_directos, /ausencias_y_sustituciones, /recorridos": (
                    f"ensayo histórico de {OLEADAS_PAUSA} oleadas de {int(PAUSA_S // 60)} min (PAUSA_S), "
                    "no recalculado con 10+20+10"
                ),
            },
            "pausas_turno_min": list(PAUSAS_TURNO_MIN),
            "pausa_reglamentaria_min": sum(PAUSAS_TURNO_MIN),
            "oleadas_pausa_antecedente": OLEADAS_PAUSA,
            "pausa_oleada_antecedente_min": int(PAUSA_S // 60),
            "solape_relevo_min": 10,
            "velocidad_peaton_m_s": VELOCIDAD_PEATON_M_S,
            "entradas_simuladas_por_familia": ENTRADAS_TURNO_VENTANA,
        },
        "desplazamientos_u45": desplazamientos,
        "simulaciones_directos": {
            "dedicado_86_turno_real": sim_ded_86,
            "dedicado_91_con_relevo_pausas": sim_ded_91,
            f"{clave_pol}_turno_real": sim_pol_continuo,
            id_pol_relevo: sim_pol_relevo,
        },
        "ausencias_y_sustituciones": {
            "competencias_hipotesis": {g: list(v) for g, v in SUSTITUTOS.items()},
            "casos": ausencias,
        },
        "recorridos": recorridos,
        "intralogistica_conciliada": intralogistica,
        "mantenimiento": mantenimiento,
        "calidad_y_utillaje": calidad_y_utillaje,
        "resumen_plantilla_turno": resumen_plantilla_turno,
    }


def main() -> None:
    """Ejecuta la simulación de cobertura por turno de U-45 y la publica en SQLite."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    for k, s in res["simulaciones_directos"].items():
        print(
            f"{k}: {s['puestos_directos']} dir | caudal={s['caudal_realizado_pz_h']} | "
            f"espera_media={s['espera_personal_media_s_pieza']} s/pz | desp={s['desplazamiento_total_h_persona']} h"
        )
    r = res["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    print(
        f"Perfil operativo: {r['directos_por_turno']} dir + {r['indirectos_por_turno']} ind = "
        f"{r['total_taller_por_turno']} personas/turno (encaja SUP-08 108: {r['encaja_en_sup08_108']})"
    )


if __name__ == "__main__":
    main()
