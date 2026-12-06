"""Compara caudal, inventario y recuperación de las tres rutas en I-45."""

from __future__ import annotations

import argparse
import math
from bisect import bisect_left, bisect_right
from dataclasses import asdict, replace
from itertools import pairwise
from pathlib import Path

import almacen_datos as datos
from calcular_encaje_espacial_iu import build_aisle_graph_and_distances
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import DESTINO as CONTRASTE_PERSONAL
from contrastar_fases_atencion import adaptar_fases
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.motor import MotorEstocastico
from simulacion_estocastica.resultados import fines_de
from simular_reparto_local_culata import DESTINO as REPARTO_CULATA
from simular_reparto_local_culata import VELOCIDAD_REF_M_S

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-continuidad-fabricacion.json"
ENCAJE = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
CATALOGO = "data/fabricacion/resultados/fases-atencion.json"
LAYOUT = "I-45"
BLOQUE = 180  # Múltiplo del cesto de 36, la cesta de 4 y la preparación de 20.
INICIO_MEDIDA = 1080
INICIO_FALLO = 1800
RECURSOS_FALLO = {
    "CUL": "metrologia_culata",
    "TAP": "lavadora_tapa",
    "CIG": "torno_pistas_OP20",
}

# Los pulmones intermedios determinan el recorrido aunque el motor no limite
# aquí las plazas. Los dos enlaces internos de culata se completan aparte.
TRAMOS = {
    "CUL": (
        ("REC-AL", "ALM-ENT", "CUL-01-BRUTO"),
        ("ESP-CUL-B-OUT", "ESP-CUL-A-IN"),
        ("ESP-CUL-A-OUT", "ESP-CUL-C-IN"),
        ("CUL-01-CIERRES", "WIP-CUL-1", "CUL-02"),
        ("CUL-02", "CUL-03"),
        ("CUL-03", "CUL-04"),
    ),
    "TAP": (
        ("REC-AL", "ALM-ENT", "TAP-01"),
        ("TAP-01", "TAP-02"),
        ("TAP-02", "WIP-TAP-1", "TAP-03"),
        ("TAP-03", "TAP-04"),
    ),
    "CIG": (
        ("OP-10", "ALM-ENT", "WIP-CIG-1", "OP-20"),
        ("OP-20", "OP-30-50"),
        ("OP-30-50", "OP-60-110"),
        ("OP-60-110", "OP-70"),
        ("OP-70", "WIP-CIG-2A", "OP-80"),
        ("OP-80", "WIP-CIG-2B", "OP-90"),
        ("OP-90", "OP-100"),
        ("OP-100", "OP-60-110"),
        ("OP-60-110", "WIP-CIG-3", "OP-120"),
        ("OP-120", "OP-130"),
        ("OP-130", "OP-140"),
    ),
}


class MotorConRecorridos(MotorEstocastico):
    """Usa el tiempo de ida por transición productiva del encaje de estudio."""

    def __init__(self, *args, traslados, **kwargs):
        """Inicializa el motor con una tabla de segundos por familia y paso."""
        super().__init__(*args, **kwargs)
        self.traslados = traslados

    def _duracion_traslado(self, familia, paso):
        """Recupera el retardo de la transición hacia el paso de destino."""
        return self.traslados.get((familia, paso), 0.0)


def _recorridos():
    """Mide los tramos de I-45 y recupera los enlaces locales de culata."""
    encaje = datos.load(ROOT / ENCAJE, pointer="/solucion_cul01_dedicado_45")
    distancia = build_aisle_graph_and_distances(encaje["layouts"][LAYOUT])[
        "distancia_fn"
    ]
    internos = encaje["analisis"][LAYOUT]["distancias_traspaso"]
    locales = datos.load(
        ROOT / REPARTO_CULATA,
        pointer=f"/geometria_modulos_y_distancias/{LAYOUT}_45/resumen_distancias_locales_m",
    )
    medidas = {
        familia: [
            sum(distancia(origen, destino) for origen, destino in pairwise(tramo))
            for tramo in tramos
        ]
        for familia, tramos in TRAMOS.items()
    }
    for paso, enlace, salida, entrada in (
        (1, "L1_BRUTO_A", "CUL-BRUTO_a_ESP-CUL-B-OUT", "ESP-CUL-A-IN_a_CUL-A"),
        (2, "L2_A_CIERRES", "CUL-A_a_ESP-CUL-A-OUT", "ESP-CUL-C-IN_a_CUL-CIERRES"),
    ):
        medidas["CUL"][paso] = (
            locales[salida]["borde_media_m"]
            + internos[enlace]["borde_a_borde_m"]["ida"]
            + locales[entrada]["borde_media_m"]
        )
    return medidas


def _configuracion(caso):
    """Adapta la referencia al parque dedicado y al perfil de atención publicado."""
    rutas = dict(caso["rutas"])
    parque = dict(caso["parque"])
    parque.pop("centro_culata")
    grupos = {recurso: recurso for recurso in parque}
    centros = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
    parque.update(centros)
    grupos.update(dict.fromkeys(centros, "centro_culata"))
    ruta = list(rutas["CUL"])
    for paso, recurso in enumerate(centros, 1):
        ruta[paso] = replace(ruta[paso], recurso=recurso)
    rutas["CUL"] = tuple(ruta)
    dotacion = datos.load(
        ROOT / CONTRASTE_PERSONAL, pointer="/escenarios/fases_grupos_dedicados/dotacion"
    )
    fases = adaptar_fases(leer_catalogo(), rutas)
    return rutas, parque, grupos, dotacion, fases


def _flujo(fines, intervalo, cortes):
    """Mide salidas e inventario a la izquierda de cada corte de reloj."""
    acumuladas = [bisect_left(fines, corte * intervalo) for corte in cortes]
    inventario = [
        entradas - salidas for entradas, salidas in zip(cortes, acumuladas, strict=True)
    ]
    return {
        "salidas_por_bloque": [b - a for a, b in pairwise(acumuladas)],
        "wip_en_cortes": inventario,
        "salidas": acumuladas[-1] - acumuladas[0],
        "delta_wip": inventario[-1] - inventario[0],
        "caudal_piezas_h": (acumuladas[-1] - acumuladas[0])
        * 3600
        / ((cortes[-1] - cortes[0]) * intervalo),
    }


def _recuperacion(
    fines_base, fines, *, intervalo, cortes, fin_reparacion, inicio_fallo
):
    """Mide el atraso contra el nominal sin admitir el vaciado como recuperación."""
    t_fin = cortes[-1] * intervalo
    instantes = {t for t in (*fines_base, *fines) if inicio_fallo <= t < t_fin}
    # Incluir salidas simultáneas en ambos casos antes de leer el déficit.
    acumuladas_base = [bisect_left(fines_base, t * intervalo) for t in cortes]
    acumuladas = [bisect_left(fines, t * intervalo) for t in cortes]
    deficit = [a - b for a, b in zip(acumuladas_base, acumuladas, strict=True)]
    maximo = max(
        (bisect_right(fines_base, t) - bisect_right(fines, t) for t in instantes),
        default=0,
    )
    ultimo_deficit = max((i for i, d in enumerate(deficit) if d > 0), default=-1)
    ritmo = absorcion = None
    if ultimo_deficit >= 0:
        ritmos = [
            inicio * intervalo >= fin_reparacion and final <= inicial
            for inicio, (inicial, final) in zip(
                cortes[:-1], pairwise(deficit), strict=True
            )
        ]
        ritmo = next(
            (
                cortes[i + 2] * intervalo - fin_reparacion
                for i, (a, b) in enumerate(pairwise(ritmos))
                if a and b
            ),
            None,
        )
        # Se exige otro corte sin atraso para observar la persistencia.
        absorcion = next(
            (
                corte * intervalo - fin_reparacion
                for i, corte in enumerate(cortes[:-1])
                if i > ultimo_deficit and corte * intervalo >= fin_reparacion
            ),
            None,
        )
    return {
        "deficit_maximo_piezas": max(0, maximo, deficit[-1]),
        "deficit_en_cortes": deficit,
        "saldo_piezas_pendientes_al_cierre": deficit[-1],
        "retorno_ritmo_desde_reparacion_s": ritmo,
        "absorcion_desde_reparacion_s": absorcion,
    }


def calcular(*, comprobar=False):
    """Ejecuta dos referencias y un fallo común en un recurso de cada familia."""
    caso = det.construir_referencia()
    rutas, parque, grupos, dotacion, fases = _configuracion(caso)
    medidas = _recorridos()
    traslados = {}
    for familia, tramos in medidas.items():
        if len(tramos) != len(rutas[familia]) - 1 or not all(d > 0 for d in tramos):
            raise ValueError(f"Recorridos incompletos para {familia}")
        traslados.update(
            ((familia, i), distancia / VELOCIDAD_REF_M_S)
            for i, distancia in enumerate(tramos, 1)
        )
    intervalo = caso["intervalo_s"]
    piezas = det.ENTRADAS_CONTRASTE
    cortes = list(range(INICIO_MEDIDA, piezas + 1, BLOQUE))
    llegadas = [det.Llegadas(familia, piezas, intervalo) for familia in det.FAMILIAS]
    # Reutiliza la magnitud S3 como estímulo común, con otro instante de inicio.
    duracion = fallo_centro_culata(caso).reparacion_s

    def correr(demoras, fallo=None):
        """Ejecuta una corrida y verifica sus salidas y la duración de la parada."""
        politica = Politica(fallos=(fallo,) if fallo else ())
        resultado = MotorConRecorridos(
            rutas,
            parque,
            None,
            politica,
            traslados=demoras,
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupos,
            registrar_traza=False,
        ).correr(llegadas, comprobar=comprobar)
        base = resultado.base
        if base.en_curso or base.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError("La corrida no cierra el balance de piezas")
        if resultado.fallos != int(fallo is not None) or not math.isclose(
            resultado.reparacion_s, fallo.reparacion_s if fallo else 0, abs_tol=1e-8
        ):
            raise RuntimeError("El fallo solicitado no se ejecutó íntegramente")
        fines = {
            familia: fines_de(base.intervalos, familia) for familia in det.FAMILIAS
        }
        return fines, {
            "salidas_totales_verificadas": base.terminadas,
            "fin_vaciado_s": base.makespan_s,
            "familias": {f: _flujo(fines[f], intervalo, cortes) for f in det.FAMILIAS},
        }

    _, sin_traslados = correr({})
    fines_base, con_traslados = correr(traslados)
    averias = {}
    for familia, recurso in RECURSOS_FALLO.items():
        fallo = FalloExplicito(recurso, 0, INICIO_FALLO * intervalo, duracion)
        fines, resumen = correr(traslados, fallo)
        averias[familia] = {
            "fallo": asdict(fallo),
            **resumen,
            "recuperacion": _recuperacion(
                fines_base[familia],
                fines[familia],
                intervalo=intervalo,
                cortes=cortes,
                inicio_fallo=fallo.inicio_s,
                fin_reparacion=fallo.inicio_s + fallo.reparacion_s,
            ),
        }
    fuentes = (
        det.CUL,
        det.TAP,
        det.CIG,
        det.RECUENTO,
        ENCAJE,
        REPARTO_CULATA,
        CONTRASTE_PERSONAL,
        CATALOGO,
        "scripts/distribucion_planta/calcular_encaje_espacial_iu.py",
        "scripts/plantilla/catalogar_fases_atencion.py",
        "scripts/simulacion/contrastar_continuidad_fabricacion.py",
        "scripts/plantilla/contrastar_fases_atencion.py",
        "scripts/simulacion/simulacion_determinista/simulacion_determinista.py",
        "scripts/simulacion/simulacion_estocastica/campana.py",
        "scripts/simulacion/simulacion_estocastica/escenarios.py",
        "scripts/simulacion/simulacion_estocastica/motor.py",
        "scripts/simulacion/simulacion_estocastica/resultados.py",
        "scripts/simulacion/simular_reparto_local_culata.py",
    )
    return {
        "estado": "contraste_determinista_de_continuidad_tres_familias",
        "alcance": (
            "Desde recepción hasta control final, con parque dedicado de 45 CNC de "
            "culata y rutas y dotación de estudio de las tres familias. Traslados de ida "
            "por I-45 como retardos por pieza, sin competencia por flota, agrupación de "
            "viajes, retorno de vacíos ni capacidad finita de buffers. Los lotes de "
            "proceso se conservan. La espera de enfriamiento exterior de OP-80 carece "
            "de tiempo asignado. Una avería adicional por caso sobre el reloj efectivo."
        ),
        "condiciones": {
            "layout": LAYOUT,
            "piezas_por_familia": piezas,
            "intervalo_s": intervalo,
            "cortes_entradas": cortes,
            "parque": parque,
            "dotacion_directa": dotacion,
            "velocidad_m_s": VELOCIDAD_REF_M_S,
            "distancias_por_paso_m": medidas,
        },
        "sin_traslados": sin_traslados,
        "nominal_con_traslados": con_traslados,
        "averias_con_traslados": averias,
        "fuentes_sha256": {ruta: datos.digest(ROOT / ruta) for ruta in fuentes},
    }


def main():
    """Comprueba el contraste y, salvo consulta local, lo publica en SQLite."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--comprobar",
        action="store_true",
        help="Verifica la conservación y las asignaciones en cada evento",
    )
    args = parser.parse_args()
    resultado = calcular(comprobar=args.comprobar)
    datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    for familia, caso in resultado["averias_con_traslados"].items():
        nominal = resultado["nominal_con_traslados"]["familias"][familia]
        flujo = caso["familias"][familia]
        rec = caso["recuperacion"]
        print(
            f"{familia} — nominal {nominal['salidas']}, fallo {flujo['salidas']}, "
            f"ΔWIP nominal/fallo {nominal['delta_wip']}/{flujo['delta_wip']}, "
            f"déficit máximo {rec['deficit_maximo_piezas']}, "
            f"saldo {rec['saldo_piezas_pendientes_al_cierre']}, "
            f"retorno {rec['retorno_ritmo_desde_reparacion_s']}, "
            f"absorción {rec['absorcion_desde_reparacion_s']} s"
        )


if __name__ == "__main__":
    main()
