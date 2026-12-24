"""Fase 2 de los huecos de la simulación: lista cerrada de 27 años simulados.

Parte de la planta elegida, con bajas y el reparto mecánico y el margen de la campaña de
fiabilidad (100 %). ``referencia`` es la base emparejada de las 3 semillas (para contrastar el
resto de ensayos y guardar series horarias y colas por familia); los demás casos cambian una
cosa: recorridos, una avería larga, el preventivo o la tasa de retrabajo. Sin opciones solo
lista los casos.

    ... ensayar_fase2_huecos.py            # lista los casos, no simula
    ... ensayar_fase2_huecos.py --lanzar   # años completos; reanuda los que falten

Con ``--preagosto`` lista (o lanza) aparte los dos años de avería de 24 h junto al cierre de agosto.
Con ``--cierre``, los ocho que confirman ``OP-20-RES``, la cola real en ALM-ENT y la asignación fija.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import comprobar_entregas_cliente as entregas
import comprobar_reposicion as reposicion
import dimensionar_ajuste_minimo as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import piloto_integrado as piloto
import reparto as diseno
from simulador import planta

DESTINO = "data/fabricacion/resultados/fase2-huecos.json"
DESTINO_PREAGOSTO = "data/fabricacion/resultados/averias-preagosto.json"
DESTINO_CIERRE = "data/fabricacion/resultados/cierre-limitaciones.json"
SEMILLAS = (20263041, 20263019, 20263021)
CRITICA = SEMILLAS[0]

OP20 = "torno_pistas_OP20"
OP60_110 = "centro_taladrado_OP60_110"
MAQUINAS_AVERIA = {"OP20": OP20, "TAP03": "lavadora_tapa"}
DURACIONES_H = (8, 24, 48)
# Instantes en horas productivas (reloj previo a la pausa de agosto).
# Con 54,5 pz/h, las entradas terminan en 5.568,28 h (CUL/TAP, 303.471 pz) y 5.573,93 h
# (CIG, 303.779 pz). «Cierre» se fija un turno (8 h, menor avería ensayada) antes del
# primer cierre de entradas (≈ 5.560,28 h) para que 8 h, 24 h y 48 h impacten de lleno
# sobre máquinas aún alimentadas (8,28 h restantes en TAP y 13,93 h en CIG).
FIN_LLEGADAS_MIN_H = (
    min(ajuste.criterio_riesgo()["cupos_liberadas"].values()) / fiab.diseno.CADENCIA
)
INSTANTES_H = {
    "mitad": ajuste.HORAS / 2,
    "cierre": round(FIN_LLEGADAS_MIN_H - DURACIONES_H[0], 2),
}
# Inicio (h productivas) de la avería de 24 h que menos margen deja según la respuesta medida en
# «mitad» desplazada a cada hora previa al cierre de agosto (3.480 h).
INICIO_PREAGOSTO_H = {"OP20": 3440.0, "TAP03": 3479.0}
DURACION_PREAGOSTO_H = 24
# Con OP-20-RES: avería de 48 h que acaba al cerrar en agosto con los dos tornos en marcha, y parada
# de un turno mientras la producción pasa a una reserva parada, con el mismo final que la de 24 h.
CASOS_OP20_RES = (
    {"nombre": "48h_con_reserva", "inicio_h": 3432.0, "duracion_h": 48, "tornos": 2},
    {"nombre": "cambio_8h", "inicio_h": 3456.0, "duracion_h": 8},
)
ZONA_FIJA = "CIG_OP30_50_100"
# Una persona en ``OP-30/40/50`` y otra en ``OP-100``, en el orden de la zona.
# El resto de la zona ayuda en los dos puestos.
TITULAR = {r: i for i, r in enumerate(diseno.ZONAS_CIG[ZONA_FIJA][1])}
# La planta elegida repasa el 2 %.
RETRABAJOS = (0.0, 0.005, 0.01)


def casos() -> list[dict]:
    """Los 27 casos, en orden de ejecución."""
    lista = [{"ensayo": "referencia", "clave": f"referencia_s{s}", "semilla": s} for s in SEMILLAS]
    lista += [
        {"ensayo": "recorridos", "clave": f"recorridos_{a}_s{s}", "semilla": s, "alcance": a}
        for a in ("media", "op20_op60")
        for s in SEMILLAS
    ]
    lista += [
        {
            "ensayo": "averia",
            "clave": f"averia_{m}_{d}h_{i}_s{CRITICA}",
            "semilla": CRITICA,
            "maquina": m,
            "duracion_h": d,
            "instante": i,
        }
        for m in MAQUINAS_AVERIA
        for d in DURACIONES_H
        for i in INSTANTES_H
    ]
    lista += [
        {"ensayo": "sin_preventivo", "clave": f"sin_preventivo_s{s}", "semilla": s} for s in SEMILLAS
    ]
    lista += [
        {"ensayo": "retrabajo", "clave": f"retrabajo_{t:g}_s{CRITICA}", "semilla": CRITICA, "tasa": t}
        for t in RETRABAJOS
    ]
    return lista


def casos_preagosto() -> list[dict]:
    """Los dos años de avería de 24 h junto al cierre de agosto, fuera de los 27 de la Fase 2."""
    return [
        {
            "ensayo": "averia",
            "clave": f"averia_{m}_{DURACION_PREAGOSTO_H}h_preagosto_s{CRITICA}",
            "semilla": CRITICA,
            "maquina": m,
            "duracion_h": DURACION_PREAGOSTO_H,
            "inicio_h": inicio,
        }
        for m, inicio in INICIO_PREAGOSTO_H.items()
    ]


def casos_cierre() -> list[dict]:
    """Ocho años: tres con la cola horaria de ALM-ENT, dos con ``OP-20-RES`` y tres con asignación fija."""
    return [
        *({"ensayo": "referencia", "clave": f"cola_alm_ent_s{s}", "semilla": s} for s in SEMILLAS),
        *(
            {
                "ensayo": "averia",
                "clave": f"averia_OP20_{c['nombre']}_preagosto_s{CRITICA}",
                "semilla": CRITICA,
                "maquina": "OP20",
                **{k: v for k, v in c.items() if k != "nombre"},
            }
            for c in CASOS_OP20_RES
        ),
        *(
            {
                "ensayo": "referencia",
                "clave": f"asignacion_fija_s{s}",
                "semilla": s,
                "asignacion_fija": True,
            }
            for s in SEMILLAS
        ),
    ]


def recorridos_op20_op60(desplazamientos: dict) -> dict:
    """Antecedente con enteros solo los recorridos entre ``OP-20`` y ``OP-60/110``."""
    par = {OP20, OP60_110}
    return {
        **desplazamientos,
        "distancias_entre_recursos_m": {
            a: {b: 2 * m if a != b and {a, b} == par else m for b, m in fila.items()}
            for a, fila in desplazamientos["distancias_entre_recursos_m"].items()
        },
    }


def cambios_caso(caso: dict) -> dict:
    """Cambios del caso sobre ``planta.entradas``; ``referencia`` no cambia nada."""
    ensayo = caso["ensayo"]
    cambios = {}
    if "tornos" in caso:
        cambios["parque_extra"] = {OP20: caso["tornos"] - 1}
    if ensayo == "recorridos":
        media = datos.load(planta.COBERTURA_TURNO, pointer="/desplazamientos")
        cambios["desplazamientos"] = (
            media if caso["alcance"] == "media" else recorridos_op20_op60(media)
        )
    elif ensayo == "averia":
        horas = caso["inicio_h"] if "inicio_h" in caso else INSTANTES_H[caso["instante"]]
        pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
        cambios["paradas_extra"] = (
            (
                MAQUINAS_AVERIA[caso["maquina"]],
                0,
                piloto.aplicar_pausa(horas * 3600.0, pausa),
                caso["duracion_h"] * 3600.0,
            ),
        )
    elif ensayo == "sin_preventivo":
        cambios["paradas_preventivo"] = False
    elif ensayo == "retrabajo":
        cambios["retrabajo"] = caso["tasa"]
    return cambios


def tiempo_parado_s(hechas) -> float:
    """De cada petición al fin de la parada, sin contar dos veces las que se encadenan."""
    tramos, fin_unidad = [], {}
    for recurso, unidad, pedida, fin, _ in sorted(hechas, key=lambda p: p[2]):
        tramos.append(fin - max(pedida, fin_unidad.get((recurso, unidad), pedida)))
        fin_unidad[recurso, unidad] = fin
    return math.fsum(tramos)


def huella_fase2() -> str:
    """SHA-256 de la campaña y de los parámetros propios de la Fase 2."""
    configuracion = {
        "campana": fiab.huella_configuracion(),
        "desplazamientos": datos.load(planta.COBERTURA_TURNO, pointer="/desplazamientos"),
        "maquinas_averia": MAQUINAS_AVERIA,
        "duraciones_h": DURACIONES_H,
        "instantes_h": INSTANTES_H,
        "semillas": SEMILLAS,
    }
    texto = json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def simular_caso(
    caso: dict, cambios: dict | None = None, opciones: dict | None = None, **tarea
) -> dict:
    """Un año con la simulación y el margen de la campaña.

    ``cambios`` sustituye a los del caso sobre la planta, ``opciones`` añade las del motor y
    ``tarea``, parámetros de la campaña.
    """
    if cambios is None:
        cambios = cambios_caso(caso)
    if caso.get("asignacion_fija"):
        opciones = {**(opciones or {}), "asignacion_fija": TITULAR}
    try:
        with piloto.capturar() as captura:
            fila = fiab._simular_tarea_worker(
                {
                    "bloque": "F2",
                    "clave": caso["clave"],
                    "reparto": fiab.REPARTO_NOMINAL,
                    "semilla": caso["semilla"],
                    "cambios": cambios,
                    "opciones": opciones or {},
                    **tarea,
                }
            )["fila"]
    except ajuste.ColapsoCierreAgostoError as exc:
        # Es un resultado del caso, no un fallo del programa: se guarda y no se reintenta.
        return {
            "colapso_agosto": True,
            "cumple": False,
            "margen_h": None,
            "deficit_liberadas": None,
            "error": str(exc),
        }
    fila["cola_horaria_piezas"] = reposicion.cola_horaria(captura["resultado"])
    # Texto único por serie: como lista ocuparía una fila del almacén por hora.
    fila["liberadas_por_hora_pz"] = {
        f: " ".join(map(str, entregas.serie_desde_fines(fines, captura["pausa"], fila["vaciado_agosto_h"])))
        for f, fines in captura["fines"].items()
    }
    pedidas = len(captura["opciones"]["paradas_fijadas"])
    if pedidas:
        hechas = captura["resumen"]["paradas_fijadas_hechas"]
        if len(hechas) != pedidas:
            raise RuntimeError(f"{caso['clave']}: {len(hechas)} paradas de {pedidas}")
        fila["paradas_fijadas"] = {
            "numero": pedidas,
            "reparacion_h": math.fsum(p[4] for p in hechas) / 3600,
            # Incluye la espera de técnico o de una avería en curso.
            "parada_h": tiempo_parado_s(hechas) / 3600,
        }
    fila["retrabajos_por_puerta"] = captura["resumen"]["calidad"]["retrabajos_por_puerta"]
    return fila


def ejecutar(
    lista: list[dict],
    destino: str,
    simular=simular_caso,
    huella: str | None = None,
    bloque: str | None = None,
) -> None:
    """Simula los casos de ``lista`` que falten en ``destino`` y guarda cada uno al terminar.

    Con ``bloque`` los guarda en ``/<bloque>/casos``, sin tocar los demás del documento.
    """
    huella = huella or huella_fase2()
    documento = datos.load(destino) if datos.exists(destino) else {}
    registro = documento.setdefault(bloque, {}) if bloque else documento
    registro.setdefault("casos", {})
    for clave, fila in registro["casos"].items():
        if fila["huella_config"] != huella:
            raise ValueError(f"{clave} se simuló con otra configuración; no se mezcla ni se sobrescribe")
    pendientes = [c for c in lista if c["clave"] not in registro["casos"]]
    print(f"Pendientes: {len(pendientes)}", flush=True)
    if not pendientes:
        return
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    contexto = multiprocessing.get_context("spawn")
    afinidad = (
        (nucleos, contexto.Array("b", [1] * len(nucleos)), contexto.Lock())
        if nucleos
        else (None, None, None)
    )
    errores = []
    with ProcessPoolExecutor(
        max_workers=len(nucleos) or ajuste.PROCESOS_MAX,
        mp_context=contexto,
        initializer=fiab._init_worker,
        initargs=afinidad,
    ) as pool:
        futuros = {pool.submit(simular, c): c for c in pendientes}
        for futuro in as_completed(futuros):
            caso = futuros[futuro]
            try:
                fila = futuro.result()
            except Exception as error:  # noqa: BLE001 - no perder los demás casos
                errores.append(f"{caso['clave']}: {error}")
                print("ERROR", errores[-1], flush=True)
                continue
            fila.update(caso=caso, huella_config=huella)
            registro["casos"][caso["clave"]] = fila
            datos.save(destino, documento, ensure_ascii=False, indent=2)
            if fila.get("colapso_agosto"):
                print(f"{caso['clave']}: colapso en agosto", flush=True)
            else:
                h_lib = fila.get("h_liberacion_cupo")
                lib_max_h = max(h_lib.values()) if isinstance(h_lib, dict) and h_lib else h_lib
                partes = [f"margen={fila['margen_h']:.2f} h"]
                if lib_max_h is not None:
                    partes.append(f"lib_max={lib_max_h:.2f} h")
                partes.append(f"sin_liberar={sum(fila['deficit_liberadas'].values())}")
                print(f"{caso['clave']}: {' '.join(partes)}", flush=True)
    if errores:
        raise SystemExit(f"{len(errores)} casos sin simular")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--lanzar", action="store_true", help="simula los años completos")
    parser.add_argument(
        "--preagosto", action="store_true", help="solo las averías de 24 h junto al cierre de agosto"
    )
    parser.add_argument(
        "--cierre", action="store_true", help="solo OP-20-RES, la cola en ALM-ENT y la asignación fija"
    )
    args = parser.parse_args()
    if args.cierre:
        lista, destino = casos_cierre(), DESTINO_CIERRE
    elif args.preagosto:
        lista, destino = casos_preagosto(), DESTINO_PREAGOSTO
    else:
        lista, destino = casos(), DESTINO
    if args.lanzar:
        ejecutar(lista, destino)
        return
    for i, caso in enumerate(lista, 1):
        print(f"{i:2d} {caso['clave']}")
    print(f"{len(lista)} casos; no se ha simulado nada (--lanzar)")


if __name__ == "__main__":
    main()
