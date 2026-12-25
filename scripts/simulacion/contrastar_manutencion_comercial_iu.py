"""Contraste de continuidad y manutención."""

from __future__ import annotations

import argparse
import copy
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, fields, replace
from itertools import pairwise
from pathlib import Path

import almacen_datos as datos
import replantear_op_in as op_in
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
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.personal_planta import pico_reserva
from simulacion_estocastica.resultados import fines_de
from simulador import planta
from simulador.motor import FalloExplicito, Politica, Tramo, simular

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-manutencion-comercial-iu.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
CATALOGO = "data/fabricacion/resultados/fases-atencion.json"

MANIOBRA_S = 15.0
# Toma y depósito de los AGV de taller (Al y Fe): máximos del fabricante con entrada frontal.
RECOGIDA_AGV_S = 40.0
DEPOSITO_AGV_S = 30.0
# Aceleración máxima del MiR1200 sin carga; la ficha no la da con carga.
ACELERACION_AGV_M_S2 = 0.3
# Criterio de flota: ocupación máxima por la disponibilidad técnica de los vehículos.
TOPE_OCUPACION_BASE = 0.85
DISPONIBILIDAD_TEC_BASE = 0.98
COBERTURA = TOPE_OCUPACION_BASE * DISPONIBILIDAD_TEC_BASE
MASA_TERMICA = {"G-06B", "G-07", "G-08"}
CARGAS = {"bastidor_12": 12, "bandeja_4": 4, "cuna_no_abrasiva_4": 4, "cesta_36": 36}
# Recorrido de cada familia, desde la entrada en la primera estación hasta ALM-PT. El lote aceptado al
# descargar espera en ALM-ENT y cada pieza se comprueba en recepción al abastecer la línea.
NODOS = {
    "CUL": (("ALM-ENT", "REC-AL"), ("REC-AL", "CUL-01-BRUTO"), *TRAMOS["CUL"][1:], ("CUL-04", "ALM-PT")),
    "TAP": (("ALM-ENT", "REC-AL"), ("REC-AL", "TAP-01"), *TRAMOS["TAP"][1:], ("TAP-04", "ALM-PT")),
    "CIG": (("ALM-ENT", "OP-10"), ("OP-10", "WIP-CIG-1", "OP-20"), *TRAMOS["CIG"][1:], ("OP-140", "ALM-PT")),
}
# La matriz O-D mide estos tramos con la recepción antes de ALM-ENT: son los mismos viajes en otro orden.
RECEPCION = {"L-02", "L-03B", "L-04", "L-05", "L-06"}
# El portapiezas acompaña a la pieza: el que se vacía a la entrada de una máquina se llena a su salida.
# Solo viaja vacío para cerrar su circuito, desde el flujo que lo deja hasta donde se vuelve a llenar, y
# lo lleva el vehículo que entrega el último lleno. Lo sucio y lo lavado no comparten portapiezas.
CIRCUITOS = {
    "L-04": op_in.OP_IN,
    "L-05": op_in.OP_IN,
    "L-06": op_in.OP_IN,
    "C-03": "CUL-01-CIERRES",
    "C-04": "CUL-03",
    "C-05": "CUL-04",
    "T-03": "TAP-01",
    "T-04": "TAP-03",
    "T-05": "TAP-04",
    "G-06A": "WIP-CIG-1",
    "G-08": "WIP-CIG-2A",
    "G-12": "OP-90",
    "G-14": "OP-120",
    "G-15": "OP-140",
}
# Portapiezas vacíos por viaje: bandejas y cunas encajadas en pilas de tres; bastidores y cestas, sueltos.
PILA_VACIOS = {"bastidor_12": 1, "bandeja_4": 3, "cuna_no_abrasiva_4": 3, "cesta_36": 1}
PARES_OD = {
    "CUL": (("L-02",), ("L-04",), (), (), ("C-01", "C-02"), ("C-03",), ("C-04",), ("C-05",)),
    "TAP": (("L-02",), ("L-05",), ("T-01",), ("T-02", "T-03"), ("T-04",), ("T-05",)),
    "CIG": (
        ("L-03B",),
        ("L-06", "G-02"),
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
        ("G-15",),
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
    ref = simular(
        rutas,
        parque_dedicado,
        llegadas,
        dotacion=parque_agrupado,
        fases=fases,
        grupo_por_recurso=grupos,
        comprobar=True,
    )
    if any(ref.espera_personal_s.values()):
        raise RuntimeError("El parque comercial completo presenta espera de personal")
    traza_agrupada = [
        dict(fila, recurso=grupos.get(fila["recurso"], fila["recurso"]))
        for fila in ref.traza_personal
    ]
    dotacion = pico_reserva(traza_agrupada, parque_agrupado)
    res_dot = simular(
        rutas,
        parque_dedicado,
        llegadas,
        dotacion=dotacion,
        fases=fases,
        grupo_por_recurso=grupos,
        comprobar=True,
    )
    if (
        any(res_dot.espera_personal_s.values())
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
    rutas = planta.rutas_dedicadas(caso)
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
            "El parque base difiere del conjunto comercial (45 CUL, 4 lavadoras, 5 TAP, 1 OP-20, 4 OP-30-50, 3 OP-60-110)"
        )

    parque_dedicado = dict(parque_agrupado)
    parque_dedicado.pop("centro_culata")
    grupos = {rec: rec for rec in parque_dedicado}
    parque_dedicado.update(planta.ESTACIONES_CUL01)
    grupos.update(dict.fromkeys(planta.ESTACIONES_CUL01, "centro_culata"))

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
        "ciclo_tap01_e1_s": rutas["TAP"][1].suboperaciones[0].proceso_s,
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
        for paso, (nodos, ids) in enumerate(zip(NODOS[familia], enlaces, strict=True)):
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
                if identificador not in RECEPCION and extremos != extremos_matriz:
                    raise ValueError(
                        f"Extremos incompatibles con la matriz O-D en {identificador}"
                    )
                dist_ida = distancia(origen, destino)
                dist_ret = distancia(destino, origen)
                if not (dist_ida > 0 and dist_ret > 0):
                    raise ValueError(f"Recorrido sin distancia en {identificador}")
                grupo = (
                    "Al"
                    if familia != "CIG"
                    else "termico"
                    if identificador in MASA_TERMICA
                    else "Fe"
                )
                portapiezas = fila["unidad_transferencia"]
                carga = CARGAS[portapiezas]
                if grupo == "termico":
                    marcha_s = marcha_termico_s
                    recogida = deposito = MANIOBRA_S
                else:
                    marcha_s = marcha_agv_s
                    recogida, deposito = RECOGIDA_AGV_S, DEPOSITO_AGV_S
                ida, retorno_puro = marcha_s(dist_ida), marcha_s(dist_ret)
                retorno = retorno_puro
                devolucion_vacio = 0.0
                pila_vacios = 0
                if vacio := CIRCUITOS.get(identificador):
                    devolucion_vacio = (
                        recogida + marcha_s(distancia(destino, vacio)) + deposito
                    )
                    if vacio == op_in.OP_IN:
                        devolucion_vacio += 2 * marcha_s(op_in.entrada_media_carril_m())
                    con_vacio = devolucion_vacio
                    if vacio != origen:
                        con_vacio += marcha_s(distancia(vacio, origen))
                    pila_vacios = PILA_VACIOS[portapiezas]
                    # Media por viaje: los vacíos se apilan y vuelven en uno de cada tantos.
                    retorno += (con_vacio - retorno) / pila_vacios
                demanda[grupo] += (ida + retorno + recogida + deposito) / (carga * intervalo)
                cadena.append(
                    {
                        "origen": f"{origen}:salida" if n == 0 and paso else origen,
                        "destino": f"{destino}:entrada"
                        if n == len(ids) - 1 and destino != "ALM-PT"
                        else destino,
                        "grupo": grupo,
                        "carga": carga,
                        "distancia_ida_m": round(dist_ida, 2),
                        "ida_s": ida,
                        "retorno_s": retorno,
                        "retorno_puro_s": retorno_puro,
                        "devolucion_vacio_s": devolucion_vacio,
                        "pila_vacios": pila_vacios,
                        "nodo_fin_vacio": vacio,
                        "recogida_s": recogida,
                        "deposito_s": deposito,
                    }
                )
            cadenas[familia, paso] = tuple(cadena)
    traslados = {
        ("CUL", 2): distancias_cul01_m[1] / VELOCIDAD_REF_M_S,
        ("CUL", 3): distancias_cul01_m[2] / VELOCIDAD_REF_M_S,
    }
    return cadenas, demanda, traslados


def marcha_termico_s(longitud_m: float) -> float:
    """Segundos de un trayecto del eje térmico, a velocidad constante."""
    return longitud_m / VELOCIDAD_REF_M_S


def recorrido_agv_s(s_m: float, longitud_m: float, velocidad: float = VELOCIDAD_REF_M_S) -> float:
    """Segundos que tarda un AGV de taller en recorrer ``s_m`` de un trayecto que empieza y acaba parado."""
    pico = min(velocidad, math.sqrt(ACELERACION_AGV_M_S2 * longitud_m))
    arranque_m = pico**2 / (2 * ACELERACION_AGV_M_S2)
    if s_m <= arranque_m:
        return math.sqrt(2 * s_m / ACELERACION_AGV_M_S2)
    total = 2 * pico / ACELERACION_AGV_M_S2 + (longitud_m - 2 * arranque_m) / pico
    if s_m <= longitud_m - arranque_m:
        return pico / ACELERACION_AGV_M_S2 + (s_m - arranque_m) / pico
    return total - math.sqrt(2 * max(longitud_m - s_m, 0.0) / ACELERACION_AGV_M_S2)


def marcha_agv_s(longitud_m: float, velocidad: float = VELOCIDAD_REF_M_S) -> float:
    """Segundos de un trayecto completo de AGV de taller, con arranque y frenada."""
    return recorrido_agv_s(longitud_m, longitud_m, velocidad)


def _capacidad_wip(wip: dict[str, tuple[int, int]]) -> dict[str, int]:
    """Convierte plazas y carga unitaria en capacidad máxima en piezas por recinto."""
    return {nombre: plazas * carga for nombre, (plazas, carga) in wip.items()}


def _ensayos_comerciales(demanda: dict[str, float]) -> dict[str, tuple]:
    """Construye la batería de seis ensayos del layout comercial."""
    minimo = {grupo: math.ceil(carga) for grupo, carga in demanda.items()}
    base = {grupo: math.ceil(carga / COBERTURA) for grupo, carga in demanda.items()}
    abierto = dict.fromkeys(base)
    finito = _capacidad_wip(WIP_COM) | PUESTOS
    refuerzo = {grupo: base[grupo] + (grupo != "termico") for grupo in base}
    todos_fallos = tuple(FALLOS_COMERCIALES)
    return {
        "lotes_sin_limites": (abierto, {}, planta.ENFRIAMIENTO_BASE_S, ()),
        "solo_flota": (base, {}, planta.ENFRIAMIENTO_BASE_S, ()),
        "base": (base, finito, planta.ENFRIAMIENTO_BASE_S, todos_fallos),
        "flota_minima": (minimo, finito, planta.ENFRIAMIENTO_BASE_S, LIMITANTES_COMERCIALES),
        "refuerzo_flota": (refuerzo, finito, planta.ENFRIAMIENTO_BASE_S, LIMITANTES_COMERCIALES),
        "enfriamiento_dos_plazas": (
            base,
            finito | {"WIP-CIG-2B": 72},
            planta.ENFRIAMIENTO_BASE_S,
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


def _ejecutar_ensayo(argumentos: tuple) -> tuple[str, dict]:
    """Ejecuta un ensayo completo (nominal + averías)."""
    (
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
        resultado = simular(
            rutas,
            parque,
            llegadas,
            politica=Politica(fallos=(fallo,) if fallo else ()),
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupos,
            registrar_traza=False,
            cadenas=cadenas_corrida,
            flota=flota_corrida,
            plazas=plazas_corrida,
            ventana=ventana,
            traslados=traslados,
            comprobar=comprobar,
        )
        if resultado.en_curso or resultado.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError(
                f"{nombre}: la corrida no cierra balance: {resultado.terminadas}"
            )
        fines = {familia: fines_de(resultado.intervalos, familia) for familia in det.FAMILIAS}
        manutencion = dict(resultado.manutencion)
        if manutencion["piezas_transporte_final"] or any(
            manutencion["ocupacion_final"].values()
        ):
            raise RuntimeError(
                f"{nombre}: quedan plazas ocupadas al vaciar la serie"
            )
        manutencion["tramos"] = {
            f"{familia}/{paso}/{PARES_OD[familia][paso][indice]}": estado
            for (familia, paso, indice), estado in manutencion["tramos"].items()
        }
        espera_personal = resultado.espera_personal_s
        resumen = {
            "salidas_totales_verificadas": resultado.terminadas,
            "fin_vaciado_s": resultado.makespan_s,
            "familias": {f: _flujo(fines[f], intervalo, cortes) for f in det.FAMILIAS},
            "manutencion": manutencion,
            "espera_personal_s": espera_personal,
            "espera_personal_total_s": math.fsum(espera_personal.values()),
        }
        if fallo:
            if resultado.fallos != 1 or not math.isclose(
                resultado.reparacion_s, duracion, abs_tol=1e-8
            ):
                raise RuntimeError(
                    f"{nombre}: el fallo solicitado no se ejecutó íntegramente"
                )
            resumen["fallo"] = {
                **asdict(fallo),
                "inicio_reparacion_s": resultado.inicios_reparacion_s[0],
                "fin_reparacion_s": resultado.fines_reparacion_s[0],
            }
        return fines, resumen

    campos_tramo = {f.name for f in fields(Tramo)}
    cadenas = {
        clave: tuple(
            Tramo(
                **{k: v for k, v in tramo.items() if k in campos_tramo}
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
        f"{nombre}: salidas nominales "
        + "/".join(str(nominal["familias"][f]["salidas"]) for f in det.FAMILIAS),
        flush=True,
    )
    return nombre, {
        "flota": flota,
        "capacidad_piezas": plazas,
        "enfriamiento_s": enfriamiento,
        "nominal": nominal,
        "averias": averias,
    }


def calcular(
    *,
    comprobar: bool = False,
    ensayos: tuple[str, ...] = (),
    procesos: int = 1,
    piezas: int = det.ENTRADAS_CONTRASTE,
) -> dict:
    """Ejecuta el contraste de manutención y continuidad."""
    caso = det.construir_referencia()
    produccion = _configuracion_comercial(caso)
    enc_com = datos.load(ROOT / ENCAJE_COMERCIAL)
    matriz_base = datos.load(
        ROOT / ENCAJE, pointer="/intralogistica_y_distancias/matriz_origen_destino"
    )
    intervalo = caso["intervalo_s"]
    cortes = _cortes_medida(piezas)

    elegida = enc_com["configuracion_elegida"]
    distribucion = enc_com["layouts"][elegida]
    especificaciones, demanda, traslados = _parametros_layout(
        distribucion["layout"],
        distribucion["distancias_por_paso_m"]["CUL"],
        matriz_base,
        intervalo,
    )
    mapa_ensayos = _ensayos_comerciales(demanda)
    tareas = [
        (
            nom,
            mapa_ensayos[nom],
            especificaciones,
            caso,
            produccion,
            traslados,
            comprobar,
            piezas,
        )
        for nom in tuple(ensayos) or tuple(mapa_ensayos)
    ]

    if procesos == 1:
        resultados = dict(map(_ejecutar_ensayo, tareas))
    else:
        with ProcessPoolExecutor(max_workers=procesos) as executor:
            resultados = dict(executor.map(_ejecutar_ensayo, tareas))

    minimo = {g: math.ceil(c) for g, c in demanda.items()}
    base = {g: math.ceil(c / COBERTURA) for g, c in demanda.items()}
    contraste = {
        "layout_id": distribucion["layout"]["id"],
        "carga_media_en_pares": demanda,
        "flota_minima": minimo,
        "flota_base_85": base,
        "pares_locales_cul01": PARES_LOCALES_CUL01,
        "flota_total_con_cul01_local": {
            "flota_minima_total": sum(minimo.values()) + PARES_LOCALES_CUL01,
            "flota_base_total": sum(base.values()) + PARES_LOCALES_CUL01,
        },
        "traslados_internos_cul01_s": {
            f"CUL/{paso}": valor for (_, paso), valor in traslados.items()
        },
        "cadenas": {
            f"{familia}/{paso}": [
                dict(tramo, id_od=identificador)
                for tramo, identificador in zip(
                    cadena, PARES_OD[familia][paso], strict=True
                )
            ]
            for (familia, paso), cadena in especificaciones.items()
        },
        "ensayos": resultados,
    }

    return {
        "estado": "contraste_manutencion_comercial_iu_5n_5n",
        "alcance": (
            "Contraste con flota desde ALM-ENT, pasando por recepción, hasta ALM-PT y con la vuelta de "
            "los portapiezas vacíos al cerrar su circuito, sobre "
            "el parque comercial (116+OP-95, TAP-01 E1, 1 OP-20, 4 CUL-03, 4 GPM320, 3 OP-60/110, "
            "almacenes 5N/5N a 3,60 m, enfriamiento forzado de 60 min / 3.600 s, 4 plazas = 48 piezas en "
            "WIP-CIG-1, 3 plazas = 108 piezas en WIP-CIG-2B, dotación directa derivada por DES del parque "
            "comercial y traslados internos fijos de CUL-01). Sin posición dinámica de flota, "
            "interferencias de cruce en pasillo, relevos ni auxiliares."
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
            "maniobra_s": {"termico": MANIOBRA_S, "recogida_agv": RECOGIDA_AGV_S, "deposito_agv": DEPOSITO_AGV_S},
            "aceleracion_agv_m_s2": ACELERACION_AGV_M_S2,
            "circuitos_portapiezas_vacios": CIRCUITOS,
            "portapiezas_vacios_por_viaje": PILA_VACIOS,
            "cobertura_para_dotar": COBERTURA,
            "enfriamiento_base_s": planta.ENFRIAMIENTO_BASE_S,
            "wip_plazas_y_piezas_por_plaza": WIP_COM,
            "puestos_limites_piezas": PUESTOS,
            "fallos_equivalentes": FALLOS_COMERCIALES,
            "tolerancia_banda_piezas": TOLERANCIA_BANDA_PIEZAS,
        },
        "layouts": {elegida: contraste},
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
        ensayos=tuple(args.ensayo),
        procesos=args.procesos,
    )
    if not args.ensayo:
        datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
