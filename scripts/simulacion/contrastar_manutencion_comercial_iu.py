"""Contraste simétrico de continuidad y manutención en I-45 y U-45 comerciales."""

from __future__ import annotations

import argparse
import copy
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from itertools import pairwise
from pathlib import Path

import almacen_datos as datos
from calcular_encaje_espacial_iu import build_aisle_graph_and_distances
from catalogar_fases_atencion import leer_catalogo
from contrastar_continuidad_fabricacion import (
    BLOQUE,
    ENCAJE,
    INICIO_FALLO,
    INICIO_MEDIDA,
    TRAMOS,
    VELOCIDAD_REF_M_S,
    _flujo,
    _recuperacion,
)
from contrastar_fases_atencion import ENTRADAS_VENTANA, adaptar_fases
from motor_manutencion import MotorManutencion, Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.personal_planta import MotorPersonal, pico_reserva
from simulacion_estocastica.resultados import fines_de

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-manutencion-comercial-iu.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
BALANCE_TAPA = "data/fabricacion/resultados/balance-tapa.json"
CATALOGO = "data/fabricacion/resultados/fases-atencion.json"

MANIOBRA_S = 15.0
COBERTURA = 0.85
MASA_TERMICA = {"G-06B", "G-07", "G-08"}
CARGAS = {"bastidor_12": 12, "bandeja_4": 4, "cuna_no_abrasiva_4": 4, "cesta_36": 36}
PARES_OD = {
    "CUL": (("L-02", "L-04"), (), (), ("C-01", "C-02"), ("C-03",), ("C-04",)),
    "TAP": (("L-02", "L-05"), ("T-01",), ("T-02", "T-03"), ("T-04",)),
    "CIG": (
        ("L-03B", "L-06", "G-02"),
        ("G-03",),
        ("G-04",),
        ("G-05",),
        ("G-06A", "G-06B"),
        ("G-07", "G-08"),
        ("G-09",),
        ("G-10",),
        ("G-11", "G-12"),
        ("G-13",),
        ("G-14",),
    ),
}

# Para los WIP, (plazas, piezas equivalentes por plaza). La matriz O–D
# fija la carga por viaje, no la capacidad física de los recintos.
WIP = {
    "WIP-CUL-1": (6, 4),
    "WIP-TAP-1": (6, 4),
    "WIP-CIG-1": (3, 12),
    "WIP-CIG-2A": (2, 36),
    "WIP-CIG-2B": (2, 36),
    "WIP-CIG-3": (6, 4),
}

# Pulmones inmediatos de estudio en las interfaces que propagan las tres
# paradas y en la zona térmica. Los demás extremos son colas abiertas.
PUESTOS = {
    "CUL-03:salida": 8,
    "CUL-04:entrada": 24,
    "TAP-02:salida": 8,
    "TAP-03:entrada": 8,
    "TAP-03:salida": 8,
    "TAP-04:entrada": 8,
    "OP-20:entrada": 12,
    "OP-20:salida": 8,
    "OP-30-50:entrada": 8,
    "OP-70:salida": 8,
    "OP-80:entrada": 72,
    "OP-80:salida": 72,
    "OP-90:entrada": 72,
}

WIP_COM = {**WIP, "WIP-CIG-1": (4, 12), "WIP-CIG-2B": (3, 36)}
ENFRIAMIENTO_BASE_S = 3600.0
TOLERANCIA_BANDA_PIEZAS = 4
PARES_LOCALES_CUL01 = 6

FALLOS_COMERCIALES = {
    "CUL_metrologia": ("CUL", "metrologia_culata"),
    "TAP_lavadora": ("TAP", "lavadora_tapa"),
    "CIG_OP30_50": ("CIG", "turn_mill_OP30_40_50"),
    "CIG_OP20": ("CIG", "torno_pistas_OP20"),
    "CIG_OP90": ("CIG", "rectificadora_cbn_OP90"),
}
LIMITANTES_COMERCIALES = ("CUL_metrologia", "TAP_lavadora", "CIG_OP30_50")


class MotorConReparacion(MotorManutencion):
    """Registra inicio y fin de reparación cuando una avería difiere la descarga."""

    inicio_reparacion: float | None = None
    fin_reparacion: float | None = None

    def _iniciar_reparacion(self, nombre: str, indice: int) -> None:
        """Anota el instante efectivo en que arranca la reparación del equipo."""
        self.inicio_reparacion = self.ahora
        super()._iniciar_reparacion(nombre, indice)

    def _fin_reparacion(self, nombre: str, indice: int, duracion_rep: float) -> None:
        """Anota el instante efectivo de reincorporación del equipo reparado."""
        self.fin_reparacion = self.ahora
        super()._fin_reparacion(nombre, indice, duracion_rep)


def _derivar_dotacion_comercial(
    rutas: dict,
    parque_dedicado: dict[str, int],
    parque_agrupado: dict[str, int],
    fases: dict,
    grupos: dict[str, str],
    intervalo: float,
) -> dict[str, int]:
    """Calcula y valida por DES la dotación directa mínima sin espera para el parque comercial."""
    llegadas = [det.Llegadas(f, ENTRADAS_VENTANA, intervalo) for f in det.FAMILIAS]
    motor_lleno = MotorPersonal(
        rutas, parque_dedicado, parque_agrupado, fases, grupo_por_recurso=grupos
    )
    ref = motor_lleno.correr(llegadas, comprobar=True)
    if any(motor_lleno.espera_personal_s.values()):
        raise RuntimeError("El parque comercial completo presenta espera de personal")
    traza_agrupada = [
        dict(fila, recurso=grupos.get(fila["recurso"], fila["recurso"]))
        for fila in motor_lleno.traza_personal
    ]
    dotacion = pico_reserva(traza_agrupada, parque_agrupado)
    motor_dot = MotorPersonal(
        rutas, parque_dedicado, dotacion, fases, grupo_por_recurso=grupos
    )
    res_dot = motor_dot.correr(llegadas, comprobar=True)
    if (
        any(motor_dot.espera_personal_s.values())
        or res_dot.intervalos != ref.intervalos
    ):
        raise RuntimeError(
            "La dotación derivada no reproduce los intervalos nominales sin demora"
        )
    return dotacion


def _calcular_ocupacion_estatica(
    rutas: dict,
    parque_dedicado: dict[str, int],
    parque_agrupado: dict[str, int],
    grupos: dict[str, str],
    intervalo: float,
) -> dict:
    """Calcula la utilización estática por recurso y deduce los limitantes por familia."""
    carga_grupo = dict.fromkeys(parque_agrupado, 0.0)
    carga_rec = dict.fromkeys(parque_dedicado, 0.0)
    familias_rec: dict[str, str] = {}
    for familia, ruta in rutas.items():
        for paso in ruta:
            grupo = grupos.get(paso.recurso, paso.recurso)
            familias_rec[grupo] = familia
            for sub in paso.suboperaciones:
                prep = (sub.preparacion_s / sub.lote_preparacion) if sub.preparacion_s else 0.0
                eq = (sub.proceso_s / paso.piezas_ciclo) + prep
                carga_rec[paso.recurso] += eq
                carga_grupo[grupo] += eq

    tabla_grupos = {
        rec: {
            "familia": familias_rec[rec],
            "unidades": uds,
            "carga_eq_s_pieza": round(carga_grupo[rec], 4),
            "utilizacion_pct": round(100.0 * carga_grupo[rec] / (uds * intervalo), 2),
        }
        for rec, uds in sorted(
            parque_agrupado.items(),
            key=lambda kv: -carga_grupo[kv[0]] / (kv[1] * intervalo),
        )
    }
    bahias_cul01 = {
        rec: {
            "unidades": parque_dedicado[rec],
            "carga_eq_s_pieza": round(carga_rec[rec], 4),
            "utilizacion_pct": round(
                100.0 * carga_rec[rec] / (parque_dedicado[rec] * intervalo), 2
            ),
        }
        for rec in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES")
    }
    limitantes = {}
    for fam in det.FAMILIAS:
        candidatos = [
            (datos_r["utilizacion_pct"], rec)
            for rec, datos_r in tabla_grupos.items()
            if datos_r["familia"] == fam
        ]
        util_max, rec_max = max(candidatos)
        limitantes[fam] = {"recurso": rec_max, "utilizacion_pct": util_max}
    return {
        "por_grupo_recurso": tabla_grupos,
        "bahias_cul01_dedicadas": bahias_cul01,
        "limitantes_por_familia": limitantes,
    }


def _configuracion_comercial(caso: dict) -> dict:
    """Adapta rutas, fases E1, parque comercial, dotación y ocupación estática."""
    rutas = dict(caso["rutas"])
    parque_agrupado = dict(caso["parque"])
    if (
        parque_agrupado["centro_culata"] != 45
        or parque_agrupado["lavadora_culata"] != 4
        or parque_agrupado["centro_tapa"] != 5
        or parque_agrupado["torno_pistas_OP20"] != 1
        or parque_agrupado["turn_mill_OP30_40_50"] != 4
        or parque_agrupado["centro_taladrado_OP60_110"] != 3
    ):
        raise ValueError(
            "El parque base difiere del conjunto comercial U-45-COM (45 CUL, 4 lavadoras, 5 TAP, 1 OP-20, 4 OP-30-50, 3 OP-60-110)"
        )

    parque_dedicado = dict(parque_agrupado)
    parque_dedicado.pop("centro_culata")
    grupos = {rec: rec for rec in parque_dedicado}
    centros_cul = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
    parque_dedicado.update(centros_cul)
    grupos.update(dict.fromkeys(centros_cul, "centro_culata"))

    ruta_cul = list(rutas["CUL"])
    for paso_idx, rec in enumerate(centros_cul, 1):
        ruta_cul[paso_idx] = replace(ruta_cul[paso_idx], recurso=rec)
    rutas["CUL"] = tuple(ruta_cul)

    bt_e1 = datos.load(
        ROOT / BALANCE_TAPA, pointer="/comparativa_escenarios_TAP_01/1"
    )
    ruta_tap = list(rutas["TAP"])
    sub_tap01 = replace(ruta_tap[1].suboperaciones[0], proceso_s=bt_e1["ciclo_s"])
    ruta_tap[1] = replace(
        ruta_tap[1], suboperaciones=(sub_tap01, *ruta_tap[1].suboperaciones[1:])
    )
    rutas["TAP"] = tuple(ruta_tap)

    catalogo = copy.deepcopy(leer_catalogo())
    catalogo["escenario_activo_tap01"] = "E1"
    fases = adaptar_fases(catalogo, rutas)
    dotacion = _derivar_dotacion_comercial(
        rutas, parque_dedicado, parque_agrupado, fases, grupos, caso["intervalo_s"]
    )
    estatica = _calcular_ocupacion_estatica(
        rutas, parque_dedicado, parque_agrupado, grupos, caso["intervalo_s"]
    )
    return {
        "rutas": rutas,
        "parque_dedicado": parque_dedicado,
        "parque_agrupado": parque_agrupado,
        "grupos": grupos,
        "fases": fases,
        "dotacion": dotacion,
        "ocupacion_estatica": estatica,
        "ciclo_tap01_e1_s": bt_e1["ciclo_s"],
    }


def _parametros_layout(
    layout: dict,
    distancias_cul01_m: list[float],
    matriz_base: list[dict],
    intervalo: float,
) -> tuple[dict, dict[str, float], dict[tuple[str, int], float]]:
    """Mide las cadenas O-D y traslados internos de CUL-01 sobre un layout comercial."""
    distancia = build_aisle_graph_and_distances(layout)["distancia_fn"]
    por_id = {fila["id"]: fila for fila in matriz_base}
    cadenas = {}
    demanda = dict.fromkeys(("Al", "Fe", "termico"), 0.0)
    for familia, enlaces in PARES_OD.items():
        for paso, (nodos, ids) in enumerate(zip(TRAMOS[familia], enlaces, strict=True), 1):
            if not ids:
                continue
            cadena = []
            for n, ((origen, destino), identificador) in enumerate(
                zip(pairwise(nodos), ids, strict=True)
            ):
                fila = por_id[identificador]
                extremos_matriz = (fila["origen"], fila["destino"])
                extremos = tuple(
                    "CUL-01" if nodo in ("CUL-01-BRUTO", "CUL-01-CIERRES") else nodo
                    for nodo in (origen, destino)
                )
                if extremos != extremos_matriz:
                    raise ValueError(
                        f"Extremos incompatibles con la matriz O-D en {identificador}"
                    )
                dist_ida = distancia(origen, destino)
                dist_ret = distancia(destino, origen)
                ida = dist_ida / VELOCIDAD_REF_M_S
                retorno = dist_ret / VELOCIDAD_REF_M_S
                if not (ida > 0 and retorno > 0):
                    raise ValueError(f"Recorrido sin distancia en {identificador}")
                grupo = (
                    "Al"
                    if familia != "CIG"
                    else "termico"
                    if identificador in MASA_TERMICA
                    else "Fe"
                )
                carga = CARGAS[fila["unidad_transferencia"]]
                demanda[grupo] += (ida + retorno + 2 * MANIOBRA_S) / (carga * intervalo)
                cadena.append(
                    {
                        "origen": f"{origen}:salida" if n == 0 else origen,
                        "destino": f"{destino}:entrada"
                        if n == len(ids) - 1
                        else destino,
                        "grupo": grupo,
                        "carga": carga,
                        "distancia_ida_m": round(dist_ida, 2),
                        "ida_s": ida,
                        "retorno_s": retorno,
                        "recogida_s": MANIOBRA_S,
                        "deposito_s": MANIOBRA_S,
                    }
                )
            cadenas[familia, paso] = tuple(cadena)
    traslados = {
        ("CUL", 2): distancias_cul01_m[1] / VELOCIDAD_REF_M_S,
        ("CUL", 3): distancias_cul01_m[2] / VELOCIDAD_REF_M_S,
    }
    return cadenas, demanda, traslados


def _capacidad_wip(wip: dict[str, tuple[int, int]]) -> dict[str, int]:
    """Convierte plazas y carga unitaria en capacidad máxima en piezas por recinto."""
    return {nombre: plazas * carga for nombre, (plazas, carga) in wip.items()}


def _ensayos_comerciales(demanda: dict[str, float]) -> dict[str, tuple]:
    """Construye la batería simétrica de seis ensayos por alternativa comercial."""
    minimo = {grupo: math.ceil(carga) for grupo, carga in demanda.items()}
    base = {grupo: math.ceil(carga / COBERTURA) for grupo, carga in demanda.items()}
    abierto = dict.fromkeys(base)
    finito = _capacidad_wip(WIP_COM) | PUESTOS
    refuerzo = {grupo: base[grupo] + (grupo != "termico") for grupo in base}
    todos_fallos = tuple(FALLOS_COMERCIALES)
    return {
        "lotes_sin_limites": (abierto, {}, ENFRIAMIENTO_BASE_S, ()),
        "solo_flota": (base, {}, ENFRIAMIENTO_BASE_S, ()),
        "base": (base, finito, ENFRIAMIENTO_BASE_S, todos_fallos),
        "flota_minima": (minimo, finito, ENFRIAMIENTO_BASE_S, LIMITANTES_COMERCIALES),
        "refuerzo_flota": (refuerzo, finito, ENFRIAMIENTO_BASE_S, LIMITANTES_COMERCIALES),
        "enfriamiento_dos_plazas": (
            base,
            finito | {"WIP-CIG-2B": 72},
            ENFRIAMIENTO_BASE_S,
            ("CIG_OP90",),
        ),
    }


def _absorcion_banda(
    deficit: list[int],
    *,
    cortes: list[int],
    intervalo: float,
    fin_reparacion: float,
    tolerancia_piezas: int = TOLERANCIA_BANDA_PIEZAS,
) -> float | None:
    """Devuelve segundos tras reparar desde que el atraso no supera la banda tolerada."""
    ultimo_exceso = max(
        (idx for idx, d in enumerate(deficit) if d > tolerancia_piezas), default=-1
    )
    if ultimo_exceso == -1:
        return 0.0
    if ultimo_exceso >= len(cortes) - 1:
        return None
    return next(
        (
            corte * intervalo - fin_reparacion
            for idx, corte in enumerate(cortes[:-1])
            if idx > ultimo_exceso and corte * intervalo >= fin_reparacion
        ),
        None,
    )


def _cortes_medida(piezas: int) -> list[int]:
    """Devuelve los cortes de entradas para la ventana nominal o una corrida corta de prueba."""
    if piezas == det.ENTRADAS_CONTRASTE:
        return list(range(INICIO_MEDIDA, piezas + 1, BLOQUE))
    return [BLOQUE, piezas] if piezas >= 2 * BLOQUE else [0, piezas]


def _ejecutar_ensayo(argumentos: tuple) -> tuple[tuple[str, str], dict]:
    """Ejecuta un ensayo completo (nominal + averías) para una combinación layout-ensayo."""
    (
        layout_key,
        nombre,
        configuracion,
        especificaciones,
        caso,
        produccion,
        traslados,
        comprobar,
        piezas,
    ) = argumentos
    flota, plazas, enfriamiento, claves_fallos = configuracion
    rutas = produccion["rutas"]
    parque = produccion["parque_dedicado"]
    grupos = produccion["grupos"]
    dotacion = produccion["dotacion"]
    fases = produccion["fases"]

    intervalo = caso["intervalo_s"]
    cortes = _cortes_medida(piezas)
    ventana = cortes[0] * intervalo, cortes[-1] * intervalo
    llegadas = [det.Llegadas(familia, piezas, intervalo) for familia in det.FAMILIAS]
    duracion = fallo_centro_culata(caso).reparacion_s

    def correr(
        cadenas_corrida: dict, flota_corrida: dict, plazas_corrida: dict, fallo=None
    ) -> tuple[dict, dict]:
        motor = MotorConReparacion(
            rutas,
            parque,
            Politica(fallos=(fallo,) if fallo else ()),
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupos,
            registrar_traza=False,
            cadenas=cadenas_corrida,
            flota=flota_corrida,
            plazas=plazas_corrida,
            ventana=ventana,
            traslados=traslados,
        )
        resultado = motor.correr(llegadas, comprobar=comprobar)
        base = resultado.base
        if base.en_curso or base.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError(
                f"{layout_key}/{nombre}: la corrida no cierra balance: {base.terminadas}"
            )
        fines = {familia: fines_de(base.intervalos, familia) for familia in det.FAMILIAS}
        manutencion = motor.resumen_manutencion()
        if manutencion["piezas_transporte_final"] or any(
            manutencion["ocupacion_final"].values()
        ):
            raise RuntimeError(
                f"{layout_key}/{nombre}: quedan plazas ocupadas al vaciar la serie"
            )
        manutencion["tramos"] = {
            f"{familia}/{paso}/{PARES_OD[familia][paso - 1][indice]}": estado
            for (familia, paso, indice), estado in manutencion["tramos"].items()
        }
        espera_personal = dict(motor.espera_personal_s)
        resumen = {
            "salidas_totales_verificadas": base.terminadas,
            "fin_vaciado_s": base.makespan_s,
            "familias": {f: _flujo(fines[f], intervalo, cortes) for f in det.FAMILIAS},
            "manutencion": manutencion,
            "espera_personal_s": espera_personal,
            "espera_personal_total_s": math.fsum(espera_personal.values()),
        }
        if fallo:
            inicio, fin = motor.inicio_reparacion, motor.fin_reparacion
            if (
                resultado.fallos != 1
                or inicio is None
                or fin is None
                or not math.isclose(fin - inicio, duracion, abs_tol=1e-8)
            ):
                raise RuntimeError(
                    f"{layout_key}/{nombre}: el fallo solicitado no se ejecutó íntegramente"
                )
            resumen["fallo"] = {
                **asdict(fallo),
                "inicio_reparacion_s": inicio,
                "fin_reparacion_s": fin,
            }
        return fines, resumen

    cadenas = {
        clave: tuple(
            Tramo(
                **{k: v for k, v in tramo.items() if k != "distancia_ida_m"}
            )
            for tramo in cadena
        )
        for clave, cadena in especificaciones.items()
    }
    cadena_g07 = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(cadena_g07[0], espera_destino_s=enfriamiento), *cadena_g07[1:])
    fines_base, nominal = correr(cadenas, flota, plazas)

    averias = {}
    inicio_fallo_pieza = (
        INICIO_FALLO if piezas == det.ENTRADAS_CONTRASTE else max(1, piezas // 2)
    )
    for clave_fallo in claves_fallos:
        fam_afectada, recurso_fallo = FALLOS_COMERCIALES[clave_fallo]
        fallo = FalloExplicito(
            recurso_fallo, 0, inicio_fallo_pieza * intervalo, duracion
        )
        fines, resumen = correr(cadenas, flota, plazas, fallo)
        rec_map = {}
        for fam in det.FAMILIAS:
            rec = _recuperacion(
                fines_base[fam],
                fines[fam],
                intervalo=intervalo,
                cortes=cortes,
                inicio_fallo=fallo.inicio_s,
                fin_reparacion=resumen["fallo"]["fin_reparacion_s"],
            )
            rec["absorcion_banda_4_piezas_s"] = _absorcion_banda(
                rec["deficit_en_cortes"],
                cortes=cortes,
                intervalo=intervalo,
                fin_reparacion=resumen["fallo"]["fin_reparacion_s"],
            )
            rec_map[fam] = rec
        resumen["familia_estimulo"] = fam_afectada
        resumen["recuperacion"] = rec_map
        averias[clave_fallo] = resumen

    print(
        f"{layout_key}/{nombre}: salidas nominales "
        + "/".join(str(nominal["familias"][f]["salidas"]) for f in det.FAMILIAS),
        flush=True,
    )
    return (layout_key, nombre), {
        "flota": flota,
        "capacidad_piezas": plazas,
        "enfriamiento_s": enfriamiento,
        "nominal": nominal,
        "averias": averias,
    }


def _resumir_comparativa_iu(layouts_out: dict) -> dict:
    """Construye una síntesis comparativa simétrica entre I-45 y U-45 comerciales."""
    resumen = {}
    for key, datos_l in layouts_out.items():
        base = datos_l["ensayos"]["base"]
        nom_man = base["nominal"]["manutencion"]
        averias_res = {}
        for clave_f, datos_f in base["averias"].items():
            fam = datos_f["familia_estimulo"]
            rec = datos_f["recuperacion"][fam]
            man_f = datos_f["manutencion"]
            averias_res[clave_f] = {
                "familia": fam,
                "recurso": datos_f["fallo"]["recurso"],
                "caudal_piezas_h": round(datos_f["familias"][fam]["caudal_piezas_h"], 3),
                "deficit_maximo_piezas": rec["deficit_maximo_piezas"],
                "saldo_cierre_piezas": rec["saldo_piezas_pendientes_al_cierre"],
                "retorno_ritmo_h": None
                if rec["retorno_ritmo_desde_reparacion_s"] is None
                else round(rec["retorno_ritmo_desde_reparacion_s"] / 3600.0, 2),
                "absorcion_estricta_h": None
                if rec["absorcion_desde_reparacion_s"] is None
                else round(rec["absorcion_desde_reparacion_s"] / 3600.0, 2),
                "absorcion_banda_4_h": None
                if rec["absorcion_banda_4_piezas_s"] is None
                else round(rec["absorcion_banda_4_piezas_s"] / 3600.0, 2),
                "bloqueo_total_h": round(sum(man_f["bloqueo_s"].values()) / 3600.0, 2),
                "flota_utilizacion_pct": {
                    g: round(100.0 * u, 2) if u is not None else None
                    for g, u in man_f["flota_utilizacion"].items()
                },
            }
        resumen[key] = {
            "flota_minima": datos_l["flota_minima"],
            "flota_base_85": datos_l["flota_base_85"],
            "flota_total_con_cul01_local": datos_l["flota_total_con_cul01_local"],
            "base_nominal_caudal_piezas_h": {
                f: round(base["nominal"]["familias"][f]["caudal_piezas_h"], 3)
                for f in det.FAMILIAS
            },
            "base_nominal_utilizacion_pct": {
                g: round(100.0 * u, 2)
                for g, u in nom_man["flota_utilizacion"].items()
            },
            "base_nominal_bloqueo_total_h": round(
                sum(nom_man["bloqueo_s"].values()) / 3600.0, 2
            ),
            "base_nominal_sin_medio_G02_h": round(
                nom_man["tramos"]["CIG/1/G-02"]["sin_medio_s"] / 3600.0, 2
            ),
            "base_nominal_sin_destino_G02_h": round(
                nom_man["tramos"]["CIG/1/G-02"]["sin_destino_s"] / 3600.0, 2
            ),
            "base_nominal_sin_destino_G07_h": round(
                nom_man["tramos"]["CIG/6/G-07"]["sin_destino_s"] / 3600.0, 2
            ),
            "averias_base": averias_res,
        }
    return resumen


def calcular(
    *,
    comprobar: bool = False,
    layouts: tuple[str, ...] = (),
    ensayos: tuple[str, ...] = (),
    procesos: int = 1,
    piezas: int = det.ENTRADAS_CONTRASTE,
) -> dict:
    """Ejecuta el contraste simétrico de manutención y continuidad en I-45 y U-45 comerciales."""
    caso = det.construir_referencia()
    produccion = _configuracion_comercial(caso)
    enc_com = datos.load(ROOT / ENCAJE_COMERCIAL)
    matriz_base = datos.load(
        ROOT / ENCAJE, pointer="/intralogistica_y_distancias/matriz_origen_destino"
    )
    intervalo = caso["intervalo_s"]
    cortes = _cortes_medida(piezas)

    layouts_objetivo = tuple(layouts) or ("I-45", "U-45")
    configs_por_layout = {}
    tareas = []
    for lkey in layouts_objetivo:
        info_l = enc_com["layouts"][lkey]
        especificaciones, demanda, traslados = _parametros_layout(
            info_l["layout"],
            info_l["distancias_por_paso_m"]["CUL"],
            matriz_base,
            intervalo,
        )
        mapa_ensayos = _ensayos_comerciales(demanda)
        seleccion = tuple(ensayos) or tuple(mapa_ensayos)
        configs_por_layout[lkey] = {
            "layout_id": info_l["layout"]["id"],
            "especificaciones": especificaciones,
            "demanda": demanda,
            "traslados": traslados,
            "mapa_ensayos": mapa_ensayos,
            "seleccion": seleccion,
        }
        for nom in seleccion:
            tareas.append(
                (
                    lkey,
                    nom,
                    mapa_ensayos[nom],
                    especificaciones,
                    caso,
                    produccion,
                    traslados,
                    comprobar,
                    piezas,
                )
            )

    if procesos == 1:
        pares_res = dict(map(_ejecutar_ensayo, tareas))
    else:
        with ProcessPoolExecutor(max_workers=procesos) as executor:
            pares_res = dict(executor.map(_ejecutar_ensayo, tareas))

    layouts_out = {}
    for lkey, cfg in configs_por_layout.items():
        demanda = cfg["demanda"]
        minimo = {g: math.ceil(c) for g, c in demanda.items()}
        base = {g: math.ceil(c / COBERTURA) for g, c in demanda.items()}
        layouts_out[lkey] = {
            "layout_id": cfg["layout_id"],
            "carga_media_en_pares": demanda,
            "flota_minima": minimo,
            "flota_base_85": base,
            "pares_locales_cul01": PARES_LOCALES_CUL01,
            "flota_total_con_cul01_local": {
                "flota_minima_total": sum(minimo.values()) + PARES_LOCALES_CUL01,
                "flota_base_total": sum(base.values()) + PARES_LOCALES_CUL01,
            },
            "traslados_internos_cul01_s": {
                f"CUL/{paso}": valor for (_, paso), valor in cfg["traslados"].items()
            },
            "cadenas": {
                f"{familia}/{paso}": [
                    dict(tramo, id_od=identificador)
                    for tramo, identificador in zip(
                        cadena, PARES_OD[familia][paso - 1], strict=True
                    )
                ]
                for (familia, paso), cadena in cfg["especificaciones"].items()
            },
            "ensayos": {nom: pares_res[(lkey, nom)] for nom in cfg["seleccion"]},
        }

    comparativa = (
        _resumir_comparativa_iu(layouts_out)
        if not layouts and not ensayos
        else None
    )

    return {
        "estado": "contraste_manutencion_comercial_iu_5n_5n",
        "alcance": (
            "Contraste simétrico con MotorManutencion desde recepción hasta control final sobre "
            "I-45-COM y U-45-COM (116+OP-95, TAP-01 E1, 1 OP-20, 4 CUL-03, 4 GPM320, 3 OP-60/110, "
            "almacenes 5N/5N a 3,60 m, enfriamiento forzado de 60 min / 3.600 s, 4 plazas = 48 piezas en "
            "WIP-CIG-1, 3 plazas = 108 piezas en WIP-CIG-2B, dotación directa derivada por DES del parque "
            "comercial y traslados internos fijos de CUL-01). Sin posición dinámica de flota, "
            "interferencias de cruce en pasillo, circuito de retorno de portapiezas, relevos ni auxiliares."
        ),
        "condiciones_comunes": {
            "piezas_por_familia": piezas,
            "intervalo_s": intervalo,
            "cortes_entradas": cortes,
            "parque_comercial_dedicado": produccion["parque_dedicado"],
            "parque_comercial_agrupado": produccion["parque_agrupado"],
            "ciclo_tap01_e1_s": produccion["ciclo_tap01_e1_s"],
            "dotacion_directa": produccion["dotacion"],
            "total_puestos_directos": sum(produccion["dotacion"].values()),
            "ocupacion_estatica": produccion["ocupacion_estatica"],
            "velocidad_m_s": VELOCIDAD_REF_M_S,
            "maniobra_s": MANIOBRA_S,
            "cobertura_para_dotar": COBERTURA,
            "enfriamiento_base_s": ENFRIAMIENTO_BASE_S,
            "wip_plazas_y_piezas_por_plaza": WIP_COM,
            "puestos_limites_piezas": PUESTOS,
            "fallos_equivalentes": FALLOS_COMERCIALES,
            "tolerancia_banda_piezas": TOLERANCIA_BANDA_PIEZAS,
        },
        "layouts": layouts_out,
        "comparativa_resumen_iu": comparativa,
    }


def main() -> None:
    """Ejecuta el contraste comercial y publica en SQLite cuando corre la batería completa."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--comprobar",
        action="store_true",
        help="comprueba las invariantes del motor en cada evento",
    )
    parser.add_argument(
        "--layout",
        action="append",
        choices=("I-45", "U-45"),
        default=[],
        help="limita la ejecución a un layout, sin publicar en SQLite",
    )
    parser.add_argument(
        "--ensayo",
        action="append",
        default=[],
        help="limita la ejecución a ensayos concretos, sin publicar en SQLite",
    )
    parser.add_argument(
        "--procesos",
        type=int,
        default=1,
        help="máximo de procesos en paralelo",
    )
    args = parser.parse_args()
    if args.procesos < 1:
        parser.error("--procesos debe ser positivo")
    resultado = calcular(
        comprobar=args.comprobar,
        layouts=tuple(args.layout),
        ensayos=tuple(args.ensayo),
        procesos=args.procesos,
    )
    if not args.layout and not args.ensayo:
        datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
