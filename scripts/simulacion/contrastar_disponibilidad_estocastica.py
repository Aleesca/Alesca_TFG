"""Contraste Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo operativa.

Sustituye la interpretación de 0,85 como disponibilidad de máquina por leyes
explícitas de avería en reloj operativo
y compara el parque de referencia (F_cap = 0,85, 124 puestos) frente al techo
estático al 99,6 % en equipos (111 puestos, manteniendo f = 0,85 en puestos
manuales). Publica métricas de flujo de planta (nivel de servicio, caudal,
estancia media y P95, WIP, cuello de botella) y KPI diagnósticos por estación
(disponibilidad y eficiencia técnica realizadas).

Ejecutar con:
    bash scripts/uv.sh run --locked python scripts/simulacion/contrastar_disponibilidad_estocastica.py
"""

from __future__ import annotations

import argparse
import math
import statistics
import time
import tracemalloc
from concurrent.futures import ProcessPoolExecutor
from decimal import ROUND_CEILING, Decimal
from functools import partial
from itertools import accumulate
from pathlib import Path

import almacen_datos as datos
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import PIEZAS_POR_FAMILIA, SEMILLA
from simulacion_estocastica.escenarios import MAX_FALLOS_CAMPANA_LARGA
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.resultados import deficit_maximo, estimar, fines_de
from simulacion_estocastica.ventanas import (
    BLOQUE_INTERVALOS,
    CICLO_PREPARACION,
    CORTE_CONTINUIDAD,
    PIEZAS_CAMPANA_LARGA,
    agregar_replicas_ventanas,
    cortes_campana,
    percentil,
    resumir_replica_ventanas,
)
from simulador import planta
from simulador.motor import (
    LIMITE_EVENTOS_DEFECTO,
    MAX_FALLOS_POR_UNIDAD,
    RELOJ_OPERATIVO,
    FalloExplicito,
    LeyFallo,
    Politica,
    TipoAveria,
)

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-disponibilidad-estocastica.json"
DESTINO_LARGO = (
    "data/fabricacion/resultados/contraste-disponibilidad-estocastica-largo.json"
)
LEYES_AVERIA = "data/fabricacion/resultados/leyes-averia.json"
PILOTO_LARGO = 8
MAX_REPLICAS_AMPLIACION = 24

HORAS_ANUALES = 5640
ENTRADAS_ANUALES = 303461
CALIDAD_ETA = 1.0 - 164.0 / 17441.0
TAKT_NOMINAL_ENTRADAS_S = HORAS_ANUALES * 3600.0 / ENTRADAS_ANUALES
TAKT_NOMINAL_BUENAS_S = HORAS_ANUALES * 3600.0 / 300000.0

REPLICAS = 12
MANTENEDORES = 3
CV_PROCESO_BASE = 0.05

# 7 puestos manuales/recepción/control sin avería mecánica CNC (conservan f = 0,85).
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

# Escenarios de disponibilidad técnica en reloj operativo (fuente única).
ESCENARIOS_DISPONIBILIDAD = (
    {
        "id": "R0_nominal",
        "descripcion": "Referencia determinista sobre reloj nominal (66,908 s/entrada), sin averías ni dispersión.",
        "disponibilidad_objetivo": 1.0,
        "mttr_s": 0.0,
        "mttf_op_s": None,
        "sigma_reparacion": None,
        "cv_proceso": 0.0,
        "replicas": 1,
    },
    {
        "id": "A996_base",
        "descripcion": "Hipótesis base: A_T = 99,6 %, MTTR = 45 min (lognormal, sigma = 0,95), MTTF_op = 186,75 h, CV ciclo = 0,05.",
        "disponibilidad_objetivo": 0.996,
        "mttr_s": 2700.0,
        "mttf_op_s": 2700.0 * 0.996 / 0.004,
        "sigma_reparacion": 0.95,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A996_largas",
        "descripcion": "Sensibilidad de averías largas: A_T = 99,6 %, MTTR = 4 h (lognormal, sigma = 1,0), MTTF_op = 996,0 h, CV ciclo = 0,05.",
        "disponibilidad_objetivo": 0.996,
        "mttr_s": 14400.0,
        "mttf_op_s": 14400.0 * 0.996 / 0.004,
        "sigma_reparacion": 1.0,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A980_ZF",
        "descripcion": "Sensibilidad de planta peor: A_T = 98,0 %, MTTR = 4 h (lognormal, sigma = 1,0), MTTF_op = 196,0 h, CV ciclo = 0,05.",
        "disponibilidad_objetivo": 0.980,
        "mttr_s": 14400.0,
        "mttf_op_s": 14400.0 * 0.980 / 0.020,
        "sigma_reparacion": 1.0,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
)


# Lo más que se espera el conjunto de una avería mayor: el plazo de entrega contratado o, en las
# máquinas que lo tienen en planta, lo que se tarda en traerlo del almacén.
ENTREGA_CONTRATADA_H = 24.0
TRAER_CONJUNTO_H = 0.5
# Máquinas con el conjunto de cambio guardado en planta.
CONJUNTOS_EN_PLANTA = (
    "CUL-01-BRUTO",
    "CUL-01-A",
    "CUL-01-CIERRES",
    "centro_tapa",
    "lavadora_tapa",
    "centro_taladrado_OP60_110",
    "celda_induccion_OP70",
    "horno_revenido_OP80",
    "desbarbado_lavado_OP120",
)


def _escenario_por_tipo(
    esc_id,
    leyes,
    descripcion,
    disponibilidad=None,
    en_planta=(),
    entrega_24h=False,
    preventivo_fuera_turno=False,
):
    """Averías rutinarias y mayores, con una ley por máquina y averías de los vehículos.

    ``leyes`` es la entrada de ``LEYES_AVERIA``, que calcula ``calcular_leyes_averia.py``. Dos medidas
    acortan las mayores: el conjunto en planta y su entrega contratada en las demás. La tercera lleva
    el preventivo de turno a días sin producción.
    """
    return {
        "id": esc_id,
        "descripcion": descripcion,
        "disponibilidad_objetivo": disponibilidad,
        "mttr_s": None,
        "mttf_op_s": None,
        "sigma_reparacion": None,
        "cv_proceso": CV_PROCESO_BASE,
        "por_tipo": True,
        "leyes": leyes,
        "en_planta": en_planta,
        "entrega_24h": entrega_24h,
        "cambios": {"preventivo_fuera_turno": preventivo_fuera_turno},
    }


BASE_POR_TIPO = _escenario_por_tipo(
    "A996_tipos", "base", "Base por tipos: 99,6 % en todas las máquinas.", 0.996
)
PLANTA_ADOPTADA = _escenario_por_tipo(
    "A996_medidas",
    "base",
    "Planta adoptada: base por tipos con conjuntos en planta y entrega contratada en las demás.",
    0.996,
    en_planta=CONJUNTOS_EN_PLANTA,
    entrega_24h=True,
)
LINEA_REAL = _escenario_por_tipo(
    "linea_real", "real", "Línea real: frecuencia publicada para cada operación."
)
MEDIDAS = (
    _escenario_por_tipo(
        "real_entrega_24h",
        "real",
        "Línea real con entrega contratada en todas.",
        entrega_24h=True,
    ),
    _escenario_por_tipo(
        "real_en_planta",
        "real",
        "Línea real con conjuntos en planta.",
        en_planta=CONJUNTOS_EN_PLANTA,
    ),
    _escenario_por_tipo(
        "real_medidas",
        "real",
        "Línea real con conjuntos en planta y entrega contratada en las demás.",
        en_planta=CONJUNTOS_EN_PLANTA,
        entrega_24h=True,
    ),
    _escenario_por_tipo(
        "real_preventivo",
        "real",
        "Línea real con el preventivo fuera de turno.",
        preventivo_fuera_turno=True,
    ),
    _escenario_por_tipo(
        "real_medidas_preventivo",
        "real",
        "Línea real con conjuntos, entrega contratada y preventivo fuera de turno.",
        en_planta=CONJUNTOS_EN_PLANTA,
        entrega_24h=True,
        preventivo_fuera_turno=True,
    ),
)
ESCENARIOS_POR_TIPO = (BASE_POR_TIPO, PLANTA_ADOPTADA, LINEA_REAL, *MEDIDAS)


def escenario_disponibilidad(esc_id: str) -> dict:
    """Devuelve el escenario con identificador ``esc_id``, distinga o no tipos de avería."""
    for esc in (*ESCENARIOS_DISPONIBILIDAD, *ESCENARIOS_POR_TIPO):
        if esc["id"] == esc_id:
            return esc
    raise KeyError(esc_id)


def _ley_por_tipos(fila: dict, espera_max_h: float | None = None) -> LeyFallo:
    """Ley del motor a partir de un registro de ``LEYES_AVERIA``.

    ``espera_max_h`` limita la espera del conjunto en las averías mayores.
    """
    tipos = fila["tipos"]
    return LeyFallo(
        media_ttf_s=fila["media_ttf_h"] * 3600,
        media_reparacion_s=sum(t["peso"] * t["media_h"] for t in tipos.values()) * 3600,
        max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD,
        reloj=RELOJ_OPERATIVO,
        tipos=tuple(
            TipoAveria(
                nombre=nombre,
                peso=t["peso"],
                media_reparacion_s=t["media_h"] * 3600,
                sigma_reparacion=t["sigma"],
                mecanica=t.get("mecanica"),
                trabajo_inicial_s=(
                    t["trabajo_inicial_h"] * 3600 if "trabajo_inicial_h" in t else None
                ),
                trabajo_final_s=t.get("trabajo_final_h", 0.0) * 3600,
                rearranque_s=t.get("rearranque_h", 0.0) * 3600,
                apartado_s=t["apartado_h"] * 3600 if "apartado_h" in t else None,
                fija_s=t.get("fija_h", 0.0) * 3600,
                tope_s=espera_max_h * 3600 if espera_max_h and nombre == "mayor" else None,
            )
            for nombre, t in tipos.items()
        ),
    )


def opciones_por_tipo(flota) -> dict:
    """Averías y reserva de cada subflota y cuna de cambio de los escenarios por tipos."""
    vehiculos = datos.load(LEYES_AVERIA, pointer="/vehiculos")
    ley = _ley_por_tipos(vehiculos["ley"])
    reserva = (vehiculos["reservas"], vehiculos["cambio_reserva_h"] * 3600)
    return {
        "leyes_flota": dict.fromkeys(flota, ley),
        "reservas_flota": dict.fromkeys(flota, reserva),
        "cuna_cambio": planta.CUNA_CAMBIO,
    }


def parque_estatico_maquinas(caso: dict, disponibilidad_maquina: float) -> dict[str, int]:
    """Calcula el techo estático de equipos para ``disponibilidad_maquina`` conservando f=0,85 en manuales."""
    if not 0 < disponibilidad_maquina <= 1.0:
        raise ValueError("disponibilidad_maquina fuera de (0, 1]")
    parque: dict[str, int] = {}
    takt = Decimal(str(TAKT_NOMINAL_ENTRADAS_S))
    disp = Decimal(str(disponibilidad_maquina))
    for recurso, unidades_base in caso["parque"].items():
        if recurso in RECURSOS_MANUALES:
            parque[recurso] = unidades_base
            continue
        carga = Decimal(str(caso["carga_modelo_s"][recurso]))
        parque[recurso] = int(
            (carga / (takt * disp)).to_integral_value(rounding=ROUND_CEILING)
        )
    return parque


def parques_comerciales_dedicados(caso: dict) -> dict[str, dict[str, int]]:
    """Define la matriz de parques dedicados: el instalado y sus sensibilidades."""
    instalado = planta.parque_instalado(caso)
    return {
        "U45_COM": instalado,
        "U45_COM_OP20_2": {**instalado, "torno_pistas_OP20": 2},
        "U45_COM_TAP01_6": {**instalado, "centro_tapa": 6},
        "U44_COM_CULA_18": {**instalado, "CUL-01-A": 18},
        "U42_compacto": {
            **instalado,
            "CUL-01-BRUTO": 7,
            "CUL-01-A": 18,
            "CUL-01-CIERRES": 17,
        },
    }


def _wip_max_buffer(intervalos: dict, familia: str, op_prev: str, op_next: str) -> int:
    """Calcula por barrido de eventos el pico exacto de piezas esperando entre dos operaciones."""
    eventos: list[tuple[float, int]] = []
    for (f_id, _idx), tramos in intervalos.items():
        if f_id == familia:
            # Una avería puede partir cada operación en varios tramos.
            entrada = max(fin for op, _, fin, _ in tramos if op == op_prev)
            salida = min(inicio for op, inicio, _, _ in tramos if op == op_next)
            if salida > entrada:
                eventos += [(entrada, 1), (salida, -1)]
    return max(accumulate((delta for _, delta in sorted(eventos)), initial=0))


def _politica_disponibilidad(parque: dict[str, int], esc: dict) -> Politica:
    """Construye la política estocástica con LeyFallo operativa solo en máquinas."""
    if esc.get("por_tipo"):
        registro = datos.load(LEYES_AVERIA)
        otras = ENTREGA_CONTRATADA_H if esc["entrega_24h"] else None
        return Politica(
            cv_proceso=esc["cv_proceso"],
            mantenedores=MANTENEDORES,
            leyes_por_recurso={
                r: _ley_por_tipos(f, TRAER_CONJUNTO_H if r in esc["en_planta"] else otras)
                for r, f in registro["maquinas"][esc["leyes"]].items()
                if r in parque
            },
        )
    if esc["mttf_op_s"] is None:
        return Politica(cv_proceso=esc["cv_proceso"], mantenedores=MANTENEDORES)
    ley = LeyFallo(
        media_ttf_s=esc["mttf_op_s"],
        media_reparacion_s=esc["mttr_s"],
        max_fallos_por_unidad=MAX_FALLOS_CAMPANA_LARGA,
        reloj=RELOJ_OPERATIVO,
        sigma_reparacion=esc.get("sigma_reparacion"),
    )
    leyes = {recurso: ley for recurso in parque if recurso not in RECURSOS_MANUALES}
    return Politica(
        cv_proceso=esc["cv_proceso"],
        mantenedores=MANTENEDORES,
        leyes_por_recurso=leyes,
    )


def programa_largo(piezas_por_familia: int) -> tuple[list, list[int], list[float]]:
    """Llegadas al takt nominal y cortes, en intervalos y en segundos, de la campaña larga."""
    llegadas = [
        det.Llegadas(familia, piezas_por_familia, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]
    medio = (CICLO_PREPARACION + piezas_por_familia) // 2
    return llegadas, *cortes_campana(
        piezas_por_familia,
        TAKT_NOMINAL_ENTRADAS_S,
        extra_cortes=(CORTE_CONTINUIDAD, CICLO_PREPARACION, medio),
    )


def _correr_replica_larga(
    rutas, parque, llegadas, politica, semilla, medir_memoria, opciones, indice
) -> dict:
    """Ejecuta y resume una réplica de la campaña larga sin conservar sus intervalos."""
    medir_memoria = medir_memoria and indice == 0
    if medir_memoria:
        tracemalloc.start()
    t0 = time.perf_counter()
    (res,) = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=politica,
        semilla=semilla,
        desde=indice,
        replicas=indice + 1,
        conservar_intervalos=False,
        **opciones,
    )
    duracion_wall_s = time.perf_counter() - t0
    memoria_pico_mb = None
    if medir_memoria:
        memoria_pico_mb = tracemalloc.get_traced_memory()[1] / 1e6
        tracemalloc.stop()
    if res.tope_fallos_alcanzado:
        raise RuntimeError(
            f"Se alcanzó max_fallos_por_unidad={MAX_FALLOS_CAMPANA_LARGA} en la réplica {indice}"
        )
    resumen = resumir_replica_ventanas(
        res,
        parque,
        intervalo_s=TAKT_NOMINAL_ENTRADAS_S,
        piezas_por_familia=llegadas[0].piezas,
        corte_ciclo2=CICLO_PREPARACION,
        recursos_manuales=RECURSOS_MANUALES,
        calidad_eta=CALIDAD_ETA,
    )
    resumen["coste_computo"] = {
        "tiempo_wall_s": duracion_wall_s,
        "memoria_pico_mb": memoria_pico_mb,
    }
    return resumen


def correr_replicas_largas(
    rutas,
    parque,
    llegadas,
    politica,
    semilla,
    indices,
    *,
    procesos: int,
    medir_memoria: bool = False,
    **opciones,
) -> list[dict]:
    """Resume cada réplica de ``indices`` antes de liberar su traza, en paralelo si se pide."""
    correr = partial(
        _correr_replica_larga,
        rutas,
        parque,
        llegadas,
        politica,
        semilla,
        medir_memoria,
        opciones,
    )
    procesos = min(procesos, len(indices))
    if procesos > 1:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            return list(pool.map(correr, indices))
    return [correr(indice) for indice in indices]


def _media(valores, decimales: int) -> float:
    """Media redondeada entre réplicas."""
    return round(statistics.fmean(valores), decimales)


def _semiamplitud(est) -> float:
    """Semiamplitud del intervalo redondeada; cero con una sola réplica."""
    return 0.0 if est.ic95_sup is None else round(est.ic95_sup - est.media, 3)


def _resumir_corrida(
    parque: dict[str, int],
    salidas: list,
    ref_makespan_s: float,
) -> dict:
    """Calcula métricas de flujo de planta y KPI diagnósticos VDI 3423 / ISO 22400-2."""
    makespans = [r.makespan_s for r in salidas]
    # Cumplimiento de ritmo: terminar las 540 entradas por familia con retraso <= 5 % del makespan nominal.
    cumple_plazo = sum(t <= ref_makespan_s * 1.05 for t in makespans)

    por_familia = {}
    for fam in det.FAMILIAS:
        # Estancia individual por pieza terminada desde los intervalos de operación.
        estancias = [
            [
                max(tramo[2] for tramo in ops) - idx * TAKT_NOMINAL_ENTRADAS_S
                for (f_id, idx), ops in r.intervalos.items()
                if f_id == fam
            ]
            for r in salidas
        ]
        est_media = estimar([statistics.fmean(piezas) for piezas in estancias])
        por_familia[fam] = {
            "estancia_media_s": round(est_media.media, 3),
            "estancia_ic95_semi_s": _semiamplitud(est_media),
            "estancia_p95_s": _media([percentil(p, 0.95) for p in estancias], 3),
            "wip_medio_piezas": _media(
                [sum(p) / t for p, t in zip(estancias, makespans, strict=True)], 3
            ),
            "caudal_medio_pzh": _media(
                [r.terminadas[fam] * 3600.0 / r.makespan_s for r in salidas], 3
            ),
        }

    # KPI diagnósticos por estación (ISO 22400-2 y VDI 3423 como salida del DES).
    estaciones = {}
    for recurso, uds in parque.items():
        utilizacion, vdi, iso = [], [], []
        for r in salidas:
            proceso = r.proceso_s[recurso]
            operativo = proceso + r.preparacion_s[recurso]
            averia = (
                r.reparacion_por_recurso_s[recurso]
                + r.espera_mantenimiento_por_recurso_s[recurso]
            )
            utilizacion.append(operativo / (r.makespan_s * uds))
            vdi.append(operativo / (operativo + averia) if operativo + averia > 0 else 1.0)
            iso.append(proceso / (proceso + averia) if proceso + averia > 0 else 1.0)
        estaciones[recurso] = {
            "unidades": uds,
            "es_maquina": recurso not in RECURSOS_MANUALES,
            "utilizacion_reloj_media": _media(utilizacion, 4),
            "disponibilidad_tecnica_vdi3423": _media(vdi, 5),
            "eficiencia_tecnica_iso22400": _media(iso, 5),
            "oee_diagnostico_estacion": _media([v * CALIDAD_ETA for v in vdi], 5),
            "fallos_medios": _media([r.fallos_por_recurso[recurso] for r in salidas], 3),
        }
    cuello = max(estaciones, key=lambda r: estaciones[r]["utilizacion_reloj_media"])

    buffers_wip_max = {}
    for buffer, familia, previa, siguiente in (
        ("WIP-CIG-1", "CIG", "OP-10", "OP-20"),
        ("WIP-TAP-1", "TAP", "TAP-02", "TAP-03"),
    ):
        picos = [
            _wip_max_buffer(r.intervalos, familia, previa, siguiente) for r in salidas
        ]
        buffers_wip_max[buffer] = {
            "media_max_piezas": _media(picos, 2),
            "max_global_piezas": max(picos),
        }

    est_ms = estimar(makespans)
    return {
        "replicas": len(salidas),
        "makespan_medio_s": round(est_ms.media, 3),
        "makespan_ic95_semi_s": _semiamplitud(est_ms),
        "makespan_max_s": round(max(makespans), 3),
        "cumplimiento_plazo_5pct": f"{cumple_plazo}/{len(salidas)}",
        "tasa_cumplimiento_plazo_5pct": round(cumple_plazo / len(salidas), 4),
        "fallos_medios_planta": _media([r.fallos for r in salidas], 3),
        "reparacion_media_h": _media([r.reparacion_s / 3600.0 for r in salidas], 4),
        "espera_mantenimiento_media_h": _media(
            [r.espera_mantenimiento_s / 3600.0 for r in salidas], 4
        ),
        "cuello_botella_reloj": {
            "recurso": cuello,
            "utilizacion_reloj_media": estaciones[cuello]["utilizacion_reloj_media"],
        },
        "buffers_wip_max": buffers_wip_max,
        "por_familia": por_familia,
        "estaciones": estaciones,
    }


def _evaluar_matriz_parques(
    rutas: dict,
    parques: dict[str, dict[str, int]],
    llegadas: list,
    semilla: int,
) -> dict:
    """Evalúa todos los parques de una matriz bajo R0 y los escenarios VDI 3423."""
    salida = {}
    for nombre_parque, parque in parques.items():
        escenarios = {}
        for esc in ESCENARIOS_DISPONIBILIDAD:
            corridas = ejecutar(
                rutas,
                parque,
                llegadas,
                politica=_politica_disponibilidad(parque, esc),
                semilla=semilla,
                replicas=esc["replicas"],
                comprobar=esc["id"] == "R0_nominal",
            )
            if esc["id"] == "R0_nominal":
                ref_makespan_s = corridas[0].makespan_s
            escenarios[esc["id"]] = _resumir_corrida(parque, corridas, ref_makespan_s)
        salida[nombre_parque] = {
            "total_puestos": sum(parque.values()),
            "parque": parque,
            "escenarios": escenarios,
        }
    return salida


def _ensayos_parada_puntual(
    caso: dict,
    rutas: dict,
    parques: dict[str, dict[str, int]],
    llegadas: list,
    semilla: int,
) -> dict:
    """Evalúa paradas explícitas en CUL-01-A (2.684,874 s) y OP-20 (30 y 45 min)."""
    inicio_s = 180.0 * TAKT_NOMINAL_ENTRADAS_S

    def correr(nombre, *fallos):
        politica = Politica(mantenedores=MANTENEDORES, fallos=fallos)
        (res,) = ejecutar(
            rutas,
            parques[nombre],
            llegadas,
            politica=politica,
            semilla=semilla,
            comprobar=True,
        )
        return res

    nominales = {
        nombre: correr(nombre)
        for nombre in ("U45_COM", "U44_COM_CULA_18", "U45_COM_OP20_2")
    }

    def comparar(nombre, recurso, familia, duracion_s):
        """Resume la parada frente al nominal del mismo parque y devuelve sus intervalos."""
        nominal = nominales[nombre]
        parada = correr(nombre, FalloExplicito(recurso, 0, inicio_s, duracion_s))
        delta_s = parada.makespan_s - nominal.makespan_s
        return parada.intervalos, {
            "inicio_s": round(inicio_s, 3),
            "duracion_s": round(duracion_s, 3),
            "makespan_nominal_s": round(nominal.makespan_s, 3),
            "makespan_parada_s": round(parada.makespan_s, 3),
            "delta_makespan_s": round(delta_s, 3),
            "delta_makespan_pct": round(100.0 * delta_s / nominal.makespan_s, 3),
            f"deficit_maximo_{familia.lower()}_piezas": deficit_maximo(
                fines_de(nominal.intervalos, familia),
                fines_de(parada.intervalos, familia),
                inicio_s,
            ),
        }

    cul_a = {}
    for nombre in ("U45_COM", "U44_COM_CULA_18"):
        intervalos, comparacion = comparar(
            nombre, "CUL-01-A", "CUL", caso["carga_modelo_s"]["centro_culata"]
        )
        cul_a[nombre] = {
            "recurso": "CUL-01-A",
            "unidades": parques[nombre]["CUL-01-A"],
            **comparacion,
            "wip_max_previo_cul_a_piezas": _wip_max_buffer(
                intervalos, "CUL", "CUL-01.1", "CUL-01.2+CUL-01.3+CUL-01.4"
            ),
        }
    op20 = {}
    for nombre in ("U45_COM", "U45_COM_OP20_2"):
        for minutos in (30, 45):
            intervalos, comparacion = comparar(
                nombre, "torno_pistas_OP20", "CIG", 60.0 * minutos
            )
            wip = _wip_max_buffer(intervalos, "CIG", "OP-10", "OP-20")
            op20[f"{nombre}_parada_{minutos}min"] = {
                "parque": nombre,
                "tornos_op20": parques[nombre]["torno_pistas_OP20"],
                **comparacion,
                "wip_cig_1_max_piezas": wip,
                "cabe_en_36": wip <= 36,
                "cabe_en_48": wip <= 48,
            }
    return {"cul_a": cul_a, "op20": op20}


def ejecutar_contraste(semilla: int = SEMILLA) -> dict:
    """Ejecuta la matriz comparativa parques × escenarios de disponibilidad."""
    caso = det.construir_referencia()
    llegadas = [
        det.Llegadas(familia, PIEZAS_POR_FAMILIA, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]

    parques = {
        "parque_base_F085": dict(caso["parque"]),
        "parque_estatico_996": parque_estatico_maquinas(caso, 0.996),
    }
    resultados_parques = _evaluar_matriz_parques(
        caso["rutas"], parques, llegadas, semilla
    )

    rutas_com = planta.rutas_dedicadas(caso)
    parques_com = parques_comerciales_dedicados(caso)
    resultados_comerciales = _evaluar_matriz_parques(
        rutas_com, parques_com, llegadas, semilla
    )
    ensayos_parada = _ensayos_parada_puntual(
        caso, rutas_com, parques_com, llegadas, semilla
    )

    diferencias_parque = {
        r: parques["parque_estatico_996"][r] - parques["parque_base_F085"][r]
        for r in parques["parque_base_F085"]
        if parques["parque_estatico_996"][r] != parques["parque_base_F085"][r]
    }

    return {
        "estado": "contraste_estocastico_disponibilidad_reloj_nominal",
        "criterio": (
            "Retirar 0,85 como disponibilidad de máquina, simular sobre reloj nominal de "
            "entradas (66,9081 s/entrada) con LeyFallo en reloj operativo (busy-time, "
            "VDI 3423) y validar la línea base comercial dedicada (116 puestos, "
            "con CUL-04 manual=12 y TAP-01 E1) frente a sus sensibilidades."
        ),
        "parametros_comunes": {
            "horas_anuales": HORAS_ANUALES,
            "demanda_buenas_por_familia": 300000,
            "entradas_anuales_por_familia": ENTRADAS_ANUALES,
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
            "takt_nominal_buenas_s": round(TAKT_NOMINAL_BUENAS_S, 6),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "piezas_por_familia_ventana": PIEZAS_POR_FAMILIA,
            "semilla": semilla,
            "replicas_estocasticas": REPLICAS,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "reloj_fallo": RELOJ_OPERATIVO,
            "politica_interrupcion": "preempt-resume",
            "recursos_manuales_sin_averia_cnc": sorted(RECURSOS_MANUALES),
        },
        "escenarios_definicion": list(ESCENARIOS_DISPONIBILIDAD),
        "diferencias_parque_estatico_996_vs_base": diferencias_parque,
        "resultados": resultados_parques,
        "resultados_comerciales_dedicados": resultados_comerciales,
        "ensayos_parada_puntual": ensayos_parada,
        "limites": [
            "Ventana de 540 entradas/familia con arranque en vacío y vaciado completo (misma ventana base de campana.py); compara comportamiento relativo de parques y escenarios, no sustituye una simulación anual de 5.640 h con turnos y manutención física.",
            "MTTR (45 min / 4 h), sigma lognormal (0,95 / 1,0) y MTTF_op son parámetros de escenario coherentes con A_T = 99,6 % (base y averías largas) y 98,0 % (planta peor, VDI 3423), no mediciones de taller.",
            "El OEE diagnóstico por estación se calcula como salida (A_T_real × η) sin factor P adicional, porque ATC, indexado y reglajes ya constan en la carga estándar (ISO 22400-2:2014).",
        ],
    }


def _imprimir_matriz(titulo: str, resultados: dict) -> None:
    """Imprime un resumen tabular por parque y escenario."""
    print(f"\n=== {titulo} ===")
    for nombre_p, bloque in resultados.items():
        print(f"\n--- {nombre_p} ({bloque['total_puestos']} puestos) ---")
        for esc_id, m in bloque["escenarios"].items():
            cul = m["por_familia"]["CUL"]
            tap = m["por_familia"]["TAP"]
            cig = m["por_familia"]["CIG"]
            b = m["buffers_wip_max"]
            print(
                f"  {esc_id:12s} | ms={m['makespan_medio_s']:9.1f}s (max {m['makespan_max_s']:9.1f}s) "
                f"| <=5%: {m['cumplimiento_plazo_5pct']:5s} "
                f"| fallos={m['fallos_medios_planta']:5.1f} "
                f"| cuello={m['cuello_botella_reloj']['recurso']}({m['cuello_botella_reloj']['utilizacion_reloj_media']*100:.1f}%) "
                f"| WIPmax(CIG1/TAP1)={b['WIP-CIG-1']['max_global_piezas']}/{b['WIP-TAP-1']['max_global_piezas']} "
                f"| P95(CUL/TAP/CIG)={cul['estancia_p95_s']:.0f}/{tap['estancia_p95_s']:.0f}/{cig['estancia_p95_s']:.0f}s"
            )


def ejecutar_contraste_largo(
    semilla: int = SEMILLA,
    piezas_por_familia: int = PIEZAS_CAMPANA_LARGA,
    replicas: int = REPLICAS,
    *,
    procesos: int = 1,
) -> dict:
    """Ejecuta la campaña larga de 18.000 entradas/familia (sin personal)."""
    caso = det.construir_referencia()
    rutas_com = planta.rutas_dedicadas(caso)
    instalado = planta.parque_instalado(caso)
    llegadas, cortes_idx, cortes_s = programa_largo(piezas_por_familia)

    # Comprobación exacta de R0 frente al motor determinista con las mismas entradas.
    det_r0 = det.simular(rutas_com, instalado, llegadas, comprobar=False)

    escenarios_out = {}
    for esc in ESCENARIOS_DISPONIBILIDAD:
        esc_id = esc["id"]
        correr = partial(
            correr_replicas_largas,
            rutas_com,
            instalado,
            llegadas,
            _politica_disponibilidad(instalado, esc),
            semilla,
            procesos=procesos,
            medir_memoria=esc_id in ("R0_nominal", "A980_ZF"),
            cortes_s=cortes_s,
        )
        n_inicial = 1 if esc_id == "R0_nominal" else replicas
        t_esc0 = time.perf_counter()
        resumenes = correr(range(n_inicial))
        agg = agregar_replicas_ventanas(resumenes)
        if esc_id == "R0_nominal":
            r0_v = resumenes[0]["vaciado"]
            if not math.isclose(
                r0_v["duracion_total_campana_s"], det_r0.makespan_s, rel_tol=0.0, abs_tol=1e-6
            ):
                raise ValueError("R0_nominal largo no coincide con el motor determinista")
            if r0_v["terminadas_final"] != det_r0.terminadas:
                raise ValueError("R0_nominal largo difiere en terminadas del determinista")
            criterio = "Escenario determinista unico"
            limite = 1
        else:
            criterio = (
                "Si la semiamplitud relativa IC95 del 5 % se supera en medias principales "
                "sin deriva en el segundo ciclo, ampliar hasta 24 réplicas; con deriva, "
                "mantener 12 réplicas como estrés de horizonte finito."
            )
            limite = MAX_REPLICAS_AMPLIACION
            estabilidad = agg["segundo_ciclo_9000_18000"]["diagnostico_estabilidad"]
            if not (
                estabilidad["deriva_detectada"]
                or agg["precision"]["final"]["precision_5pct_alcanzada"]
            ):
                resumenes += correr(range(n_inicial, limite))
                agg = agregar_replicas_ventanas(resumenes)
        ampliacion = {
            "aplicada": len(resumenes) > n_inicial,
            "n_inicial": n_inicial,
            "n_final": len(resumenes),
            "criterio": criterio,
            "limite_ampliacion": limite,
        }

        tiempo_esc_s = time.perf_counter() - t_esc0
        costes = [r["coste_computo"] for r in resumenes]
        pico_mb = costes[0]["memoria_pico_mb"]
        agg["ampliacion_muestra"] = ampliacion
        agg["coste_computo"] = {
            "tiempo_total_escenario_s": round(tiempo_esc_s, 3),
            "tiempo_replica_media_s": _media([c["tiempo_wall_s"] for c in costes], 3),
            "memoria_pico_replica0_mb": None if pico_mb is None else round(pico_mb, 2),
            "limite_eventos_por_replica": LIMITE_EVENTOS_DEFECTO,
            "eventos_procesados_max": agg["telemetria"]["eventos_procesados_max"],
            "eventos_procesados_media": round(
                agg["telemetria"]["eventos_procesados_media"], 1
            ),
        }
        escenarios_out[esc_id] = agg

    ventana_s = piezas_por_familia * TAKT_NOMINAL_ENTRADAS_S
    makespan_r0_s = escenarios_out["R0_nominal"]["vaciado"]["duracion_total_campana_s"][
        "media"
    ]
    return {
        "estado": "contraste_estocastico_disponibilidad_campana_larga_18000",
        "alcance": (
            "Campaña Monte Carlo continua de 18.000 entradas por familia (54.000 totales, "
            "334,54 h de llegadas sobre reloj continuo de apertura) para el parque instalado (116 puestos "
            "base) sin contención de personal directo, con tres mantenedores y LeyFallo en "
            "reloj operativo (preempt-resume). Quedan fuera turnos/relevos, manutención física, "
            "simulación anual y montaje de motor."
        ),
        "parque_nombre": "U45_COM",
        "total_puestos": sum(instalado.values()),
        "parque": instalado,
        "parametros_comunes": {
            "piezas_por_familia": piezas_por_familia,
            "piezas_totales": piezas_por_familia * len(det.FAMILIAS),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "ventana_llegadas_h": round(ventana_s / 3600.0, 4),
            "jornadas_24h": round(ventana_s / 86400.0, 4),
            "bloque_intervalos": BLOQUE_INTERVALOS,
            "corte_llenado_continuidad": CORTE_CONTINUIDAD,
            "corte_inicio_ciclo2": CICLO_PREPARACION,
            "cortes_intervalos": cortes_idx,
            "semilla": semilla,
            "piloto_n": PILOTO_LARGO,
            "replicas_base": replicas,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "max_fallos_por_unidad": MAX_FALLOS_CAMPANA_LARGA,
            "reloj_fallo": RELOJ_OPERATIVO,
            "politica_interrupcion": "preempt-resume",
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
            "recursos_manuales_sin_averia_cnc": sorted(RECURSOS_MANUALES),
            "limite_eventos_por_replica": LIMITE_EVENTOS_DEFECTO,
        },
        "verificacion_r0_vs_determinista": {
            "makespan_r0_s": makespan_r0_s,
            "makespan_det_s": det_r0.makespan_s,
            "diferencia_abs_s": abs(makespan_r0_s - det_r0.makespan_s),
            "terminadas_conciliadas": True,
        },
        "escenarios_definicion": list(ESCENARIOS_DISPONIBILIDAD),
        "escenarios": escenarios_out,
        "antecedente_campana_corta": DESTINO,
    }


def main() -> None:
    """Ejecuta el contraste corto o largo de disponibilidad y lo guarda en SQLite."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--modo",
        choices=("corto", "largo"),
        default="corto",
        help="Campaña corta (540 entradas, por defecto) o campaña larga (18.000 entradas).",
    )
    parser.add_argument(
        "--procesos",
        type=int,
        default=1,
        help="Número de procesos paralelos para las réplicas del modo largo.",
    )
    args = parser.parse_args()
    if args.modo == "largo":
        resultado = ejecutar_contraste_largo(procesos=max(1, args.procesos))
        datos.save(
            ROOT / DESTINO_LARGO,
            resultado,
            ensure_ascii=False,
            indent=2,
            encoding="utf-8",
            suffix="\n",
        )
        print(f"Guardado en {DESTINO_LARGO}")
        for esc_id, bloque in resultado["escenarios"].items():
            c2 = bloque["segundo_ciclo_9000_18000"]
            vac = bloque["vaciado"]
            prec = bloque["precision"]["final"]
            cost = bloque["coste_computo"]
            print(
                f"  {esc_id:12s} | n={bloque['replicas']:2d} | vac_h={vac['tiempo_vaciado_s']['media']/3600:.2f} "
                f"| esp_mant_c2={c2['espera_mantenimiento_h']['media']:.2f}h "
                f"| est_CIG_c2={c2['por_familia']['CIG']['estancia_cohorte_media_s']['media']:.1f}s "
                f"| P95_CIG_c2={c2['por_familia']['CIG']['estancia_cohorte_p95_s']['media']:.1f}s "
                f"| {c2['diagnostico_estabilidad']['clasificacion_regimen']} "
                f"| prec={prec.get('semiamplitud_relativa_max')} "
                f"| ev_max={cost['eventos_procesados_max']:,}"
            )
        return

    resultado = ejecutar_contraste()
    datos.save(
        ROOT / DESTINO,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print(f"Guardado en {DESTINO}")
    print(
        "Diferencias parque_estatico_996 vs parque_base_F085:",
        resultado["diferencias_parque_estatico_996_vs_base"],
    )
    _imprimir_matriz("Parques agregados (control)", resultado["resultados"])
    _imprimir_matriz(
        "Matriz comercial dedicada (VDI 3423)",
        resultado["resultados_comerciales_dedicados"],
    )
    print("\n=== Ensayos de parada puntual ===")
    for clave, v in resultado["ensayos_parada_puntual"]["cul_a"].items():
        print(
            f"  CUL-01-A {clave:16s} | uds={v['unidades']} | delta={v['delta_makespan_s']:+.1f}s ({v['delta_makespan_pct']:+.2f}%) "
            f"| deficit_max={v['deficit_maximo_cul_piezas']} pz | wip_prev={v['wip_max_previo_cul_a_piezas']} pz"
        )
    for clave, v in resultado["ensayos_parada_puntual"]["op20"].items():
        print(
            f"  OP-20    {clave:26s} | tornos={v['tornos_op20']} | delta={v['delta_makespan_s']:+.1f}s ({v['delta_makespan_pct']:+.2f}%) "
            f"| deficit_max={v['deficit_maximo_cig_piezas']} pz | WIP-CIG-1={v['wip_cig_1_max_piezas']} pz (<=36:{v['cabe_en_36']}, <=48:{v['cabe_en_48']})"
        )


if __name__ == "__main__":
    main()
