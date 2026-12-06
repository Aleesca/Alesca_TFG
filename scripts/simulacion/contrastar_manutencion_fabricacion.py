"""Contrasta flota y plazas de manutención para las tres rutas en I-50."""

from __future__ import annotations

import argparse
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from itertools import pairwise
from pathlib import Path

import almacen_datos as datos
from calcular_encaje_espacial_iu import build_aisle_graph_and_distances
from contrastar_continuidad_fabricacion import (
    BLOQUE,
    ENCAJE,
    INICIO_FALLO,
    INICIO_MEDIDA,
    LAYOUT,
    RECURSOS_FALLO,
    TRAMOS,
    VELOCIDAD_REF_M_S,
    _configuracion,
    _flujo,
    _recorridos,
    _recuperacion,
)
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.resultados import fines_de

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-manutencion-fabricacion.json"
CONTINUIDAD = "data/fabricacion/resultados/contraste-continuidad-fabricacion.json"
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


def _parametros(intervalo):
    """Toma las unidades de la matriz O–D y mide los recorridos en el I-50 dedicado."""
    encaje = datos.load(
        ROOT / ENCAJE, pointer="/solucion_cul01_dedicado_50/layouts/I-50"
    )
    distancia = build_aisle_graph_and_distances(encaje)["distancia_fn"]
    matriz = datos.load(
        ROOT / ENCAJE, pointer="/intralogistica_y_distancias/matriz_origen_destino"
    )
    por_id = {fila["id"]: fila for fila in matriz}
    cadenas = {}
    demanda = dict.fromkeys(("Al", "Fe", "termico"), 0.0)
    for familia, enlaces in PARES_OD.items():
        for paso, (nodos, ids) in enumerate(
            zip(TRAMOS[familia], enlaces, strict=True), 1
        ):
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
                        f"Extremos incompatibles con la matriz O–D en {identificador}"
                    )
                ida = distancia(origen, destino) / VELOCIDAD_REF_M_S
                retorno = distancia(destino, origen) / VELOCIDAD_REF_M_S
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
                        "ida_s": ida,
                        "retorno_s": retorno,
                        "recogida_s": MANIOBRA_S,
                        "deposito_s": MANIOBRA_S,
                    }
                )
            cadenas[familia, paso] = tuple(cadena)
    return cadenas, demanda


def _capacidad_wip():
    """Expresa en piezas el límite de ocupación, incluidos los huecos reservados."""
    return {nombre: plazas * carga for nombre, (plazas, carga) in WIP.items()}


def _ensayos(demanda, intervalo):
    """Construye la referencia y las sensibilidades de una sola variable."""
    minimo = {grupo: math.ceil(carga) for grupo, carga in demanda.items()}
    base = {grupo: math.ceil(carga / COBERTURA) for grupo, carga in demanda.items()}
    abierto = dict.fromkeys(base)
    finito = _capacidad_wip() | PUESTOS
    exiguo = {nombre: carga for nombre, (_, carga) in WIP.items()}
    refuerzo = {grupo: base[grupo] + (grupo != "termico") for grupo in base}
    espera_termica = 36 * intervalo
    return {
        "lotes_sin_limites": (abierto, {}, 0.0, ()),
        "solo_flota": (base, {}, 0.0, ()),
        "base": (base, finito, 0.0, tuple(RECURSOS_FALLO)),
        "flota_minima": (minimo, finito, 0.0, tuple(RECURSOS_FALLO)),
        "refuerzo_flota": (refuerzo, finito, 0.0, tuple(RECURSOS_FALLO)),
        "plazas_reducidas": (base, finito | exiguo, 0.0, ()),
        "ampliar_antes_de_op20": (
            base,
            finito | {"WIP-CIG-1": 72, "OP-20:entrada": 24},
            0.0,
            ("CIG",),
        ),
        "enfriamiento_una_plaza": (
            base,
            finito | {"WIP-CIG-2B": 36},
            espera_termica,
            (),
        ),
        "enfriamiento_dos_plazas": (base, finito, espera_termica, ("CIG",)),
    }


def _ejecutar_ensayo(argumentos):
    """Compara un nominal con sus propias paradas en un proceso independiente."""
    from motor_manutencion import MotorManutencion, Tramo

    nombre, configuracion, especificaciones, caso, produccion, traslados, comprobar = (
        argumentos
    )
    flota, plazas, enfriamiento, fallos = configuracion
    rutas, parque, grupos, dotacion, fases = produccion

    class MotorConReparacion(MotorManutencion):
        """Observa la reparación efectiva, incluso si el fallo se difiere al descargar."""

        inicio_reparacion = None
        fin_reparacion = None

        def _iniciar_reparacion(self, nombre, indice):
            self.inicio_reparacion = self.ahora
            super()._iniciar_reparacion(nombre, indice)

        def _fin_reparacion(self, nombre, indice, duracion_rep):
            self.fin_reparacion = self.ahora
            super()._fin_reparacion(nombre, indice, duracion_rep)

    intervalo = caso["intervalo_s"]
    piezas = det.ENTRADAS_CONTRASTE
    cortes = list(range(INICIO_MEDIDA, piezas + 1, BLOQUE))
    ventana = cortes[0] * intervalo, cortes[-1] * intervalo
    llegadas = [det.Llegadas(familia, piezas, intervalo) for familia in det.FAMILIAS]
    duracion = fallo_centro_culata(caso).reparacion_s

    def correr(cadenas, flota, plazas, fallo=None):
        motor = MotorConReparacion(
            rutas,
            parque,
            Politica(fallos=(fallo,) if fallo else ()),
            dotacion=dotacion,
            fases=fases,
            grupo_por_recurso=grupos,
            registrar_traza=False,
            cadenas=cadenas,
            flota=flota,
            plazas=plazas,
            ventana=ventana,
            traslados=traslados,
        )
        resultado = motor.correr(llegadas, comprobar=comprobar)
        base = resultado.base
        if base.en_curso or base.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError(
                f"La corrida no cierra el balance de piezas: {base.terminadas}"
            )
        fines = {
            familia: fines_de(base.intervalos, familia) for familia in det.FAMILIAS
        }
        manutencion = motor.resumen_manutencion()
        if manutencion["piezas_transporte_final"] or any(
            manutencion["ocupacion_final"].values()
        ):
            raise RuntimeError("Quedan plazas ocupadas al vaciar la serie")
        manutencion["tramos"] = {
            f"{familia}/{paso}/{PARES_OD[familia][paso - 1][indice]}": estado
            for (familia, paso, indice), estado in manutencion["tramos"].items()
        }
        resumen = {
            "salidas_totales_verificadas": base.terminadas,
            "fin_vaciado_s": base.makespan_s,
            "familias": {f: _flujo(fines[f], intervalo, cortes) for f in det.FAMILIAS},
            "manutencion": manutencion,
        }
        if fallo:
            inicio, fin = motor.inicio_reparacion, motor.fin_reparacion
            if (
                resultado.fallos != 1
                or inicio is None
                or fin is None
                or not math.isclose(fin - inicio, duracion, abs_tol=1e-8)
            ):
                raise RuntimeError("El fallo solicitado no se ejecutó íntegramente")
            resumen["fallo"] = {
                **asdict(fallo),
                "inicio_reparacion_s": inicio,
                "fin_reparacion_s": fin,
            }
        return fines, resumen

    cadenas = {
        clave: tuple(Tramo(**tramo) for tramo in cadena)
        for clave, cadena in especificaciones.items()
    }
    cadena = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(cadena[0], espera_destino_s=enfriamiento), *cadena[1:])
    fines_base, nominal = correr(cadenas, flota, plazas)
    averias = {}
    for familia in fallos:
        fallo = FalloExplicito(
            RECURSOS_FALLO[familia], 0, INICIO_FALLO * intervalo, duracion
        )
        fines, resumen = correr(cadenas, flota, plazas, fallo)
        resumen["recuperacion"] = {
            f: _recuperacion(
                fines_base[f],
                fines[f],
                intervalo=intervalo,
                cortes=cortes,
                inicio_fallo=fallo.inicio_s,
                fin_reparacion=resumen["fallo"]["fin_reparacion_s"],
            )
            for f in det.FAMILIAS
        }
        averias[familia] = resumen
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


def calcular(*, comprobar=False, ensayos=(), procesos=1):
    """Ejecuta los contrastes y reúne condiciones, salidas y huellas de las fuentes."""
    caso = det.construir_referencia()
    produccion = _configuracion(caso)
    _, parque, _, dotacion, _ = produccion
    intervalo = caso["intervalo_s"]
    piezas = det.ENTRADAS_CONTRASTE
    cortes = list(range(INICIO_MEDIDA, piezas + 1, BLOQUE))
    especificaciones, demanda = _parametros(intervalo)
    recorridos = _recorridos()
    traslados = {
        ("CUL", paso): recorridos["CUL"][paso - 1] / VELOCIDAD_REF_M_S
        for paso in (2, 3)
    }
    configuraciones = _ensayos(demanda, intervalo)
    argumentos = [
        (
            nombre,
            configuraciones[nombre],
            especificaciones,
            caso,
            produccion,
            traslados,
            comprobar,
        )
        for nombre in ensayos or configuraciones
    ]
    if procesos == 1:
        resultados = dict(map(_ejecutar_ensayo, argumentos))
    else:
        with ProcessPoolExecutor(max_workers=procesos) as executor:
            resultados = dict(executor.map(_ejecutar_ensayo, argumentos))

    fuentes = (
        CONTINUIDAD,
        ENCAJE,
        *datos.load(ROOT / CONTINUIDAD, pointer="/fuentes_sha256"),
        "scripts/distribucion_planta/calcular_encaje_espacial_iu.py",
        "scripts/simulacion/contrastar_continuidad_fabricacion.py",
        "scripts/simulacion/motor_manutencion.py",
        "scripts/simulacion/contrastar_manutencion_fabricacion.py",
    )
    return {
        "estado": "contraste_determinista_de_manutencion_en_i_50",
        "alcance": "Recepción a control final. CUL-01 interior con demoras publicadas por pieza. "
        "Sin posición dinámica de flota, interferencias de pasillo, circuito de portapiezas, "
        "relevos ni cargas de servicios auxiliares. Plazas y enfriamiento paramétricos.",
        "condiciones": {
            "layout": LAYOUT,
            "piezas_por_familia": piezas,
            "intervalo_s": intervalo,
            "cortes_entradas": cortes,
            "parque": parque,
            "dotacion_directa": dotacion,
            "velocidad_m_s": VELOCIDAD_REF_M_S,
            "maniobra_s": MANIOBRA_S,
            "cobertura_para_dotar": COBERTURA,
            "carga_media_en_pares": demanda,
            "wip_plazas_y_piezas_por_plaza": WIP,
            "cadenas": {
                f"{familia}/{paso}": [
                    dict(tramo, id_od=identificador)
                    for tramo, identificador in zip(
                        cadena, PARES_OD[familia][paso - 1], strict=True
                    )
                ]
                for (familia, paso), cadena in especificaciones.items()
            },
        },
        "ensayos": resultados,
        "fuentes_sha256": {
            ruta: datos.digest(ROOT / ruta) for ruta in dict.fromkeys(fuentes)
        },
    }


def main():
    """Una selección de ensayos sirve para comprobaciones sin publicar."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--comprobar",
        action="store_true",
        help="comprueba las invariantes en cada evento",
    )
    parser.add_argument(
        "--ensayo",
        action="append",
        default=[],
        help="ejecuta solo el ensayo elegido, sin publicar",
    )
    parser.add_argument(
        "--procesos", type=int, default=1, help="máximo de ensayos simultáneos"
    )
    args = parser.parse_args()
    if args.procesos < 1:
        parser.error("--procesos debe ser positivo")
    resultado = calcular(
        comprobar=args.comprobar, ensayos=args.ensayo, procesos=args.procesos
    )
    if not args.ensayo:
        datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
