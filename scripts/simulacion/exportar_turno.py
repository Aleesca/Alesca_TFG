"""Exporta el segundo turno del piloto U-45-COM tras vaciar las tres líneas."""

import argparse
import gzip
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from datetime import UTC, datetime

import almacen_datos as datos
import calcular_ciclo_tapa as ciclo
import distribucion_elegida
import piloto_integrado as piloto
import util_tap01
from _encaje_iu_grafo import construir_red
from dimensionar_intralogistica import _trazar_ruta_corta
from simulador import motor, planta

DESTINO = datos.ROOT / "build" / "u45" / "app" / "ui"
N = 1080
A, B = piloto.TURNO_S, 2 * piloto.TURNO_S
# Los demás recursos se identifican por su única operación o por el nombre de la celda.
COMPARTIDOS = {
    "recepcion": "REC-AL",
    "turn_mill_OP30_40_50": "OP-30-50",
    "centro_taladrado_OP60_110": "OP-60-110",
}


def receta_tapa():
    carpeta = datos.ROOT / "data/fabricacion/resultados"
    balance = datos.load(carpeta / "balance-tapa.json")
    base = balance["mecanizado_preliminar"]
    material = datos.load(
        carpeta / "presupuesto-reservas-tapa.json", pointer="/propiedades_fisicas_AC46000"
    )
    return {
        "recorrido": ciclo.recorrido_tap01(),
        "rapido_mm_min": ciclo.RAPIDO_MM_MIN,
        "junta_z_mm": ciclo.PLANO_CORTE,
        "diametros_mm": ciclo.DIAMETROS_MANDRINADO_MM,
        "ejes": base["ejes_xy_mm"],
        "fresa": base["corte_planeado"],
        "avance_s": balance["mecanizado_arco_abierto_R80"]["bloques_s"]["avance_planeado"],
        "brazos": util_tap01.brazos(),
        "carrera_mm": util_tap01.CARRERA_RETIRADA_MM,
        "volumen_step_cm3": material["preforma_entrada"]["volumen_cm3"]
        - material["pieza_entrega"]["volumen_cm3"],
    }


def modelo(rutas, parque, opciones):
    plano = distribucion_elegida.cargar()["layout"]
    ruta = {}
    nombres = {}
    for familia, pasos in rutas.items():
        for paso in pasos:
            for sub in paso.suboperaciones:
                r = paso.recurso
                nombres[r] = COMPARTIDOS.get(r, r if r.startswith("CUL-01-") else sub.id)
                ruta[sub.id] = {
                    "familia": familia,
                    "recurso": r,
                    "capacidad": paso.piezas_ciclo,
                    "fases": [
                        {"nombre": f.fundamento, "manual": f.manual, "s": f.duracion_s}
                        for f in opciones["fases"][sub.id]
                    ],
                }
    # Asignación visual estable dentro del bloque, en el orden de subbloques del plano.
    unidades = []
    for recurso, cantidad in parque.items():
        indice = 0
        for b in plano["elementos"]:
            if b["categoria"] != "prod" or b["canonical_id"] != nombres[recurso]:
                continue
            for _ in range(b["unidades_subbloque"] or cantidad):
                unidades.append(
                    {
                        "recurso": recurso,
                        "unidad": indice,
                        "bloque": b["id"],
                        "grupo": opciones["grupo_por_recurso"][recurso],
                    }
                )
                indice += 1
        if indice != cantidad:
            raise ValueError(f"{recurso}: {indice} puestos en plano y {cantidad} en el motor")
    return {
        "plano": plano,
        "tapa": receta_tapa(),
        "unidades": unidades,
        "ruta": ruta,
        "dotacion": opciones["dotacion"],
        "flota": opciones["flota"],
        "plazas": opciones["plazas"],
    }


def piezas_turno(res):
    """Los cortes del núcleo se toman antes de los eventos del instante de corte."""
    if res.en_curso or res.desechadas_por_familia:
        raise ValueError("Se necesita vaciado completo y clasificación individual de desechos")
    piezas = []
    balance = {}
    apertura, cierre = res.instantaneas_cortes
    for f, filas in res.salidas_piezas.items():
        if len(filas) != N or len({i for i, _, _ in filas}) != N:
            raise ValueError(f"Faltan salidas únicas de {f}")
        for corte in (apertura, cierre):
            if (
                sum(a < corte.instante_s for _, a, _ in filas) != corte.entradas_por_familia[f]
                or sum(b < corte.instante_s for _, _, b in filas) != corte.terminadas_por_familia[f]
            ):
                raise ValueError(f"Los tiempos de {f} no concuerdan con el corte")
        inicial = apertura.wip_por_familia[f]
        final = cierre.wip_por_familia[f]
        entradas = sum(A <= a < B for _, a, _ in filas)
        buenas = sum(A <= b < B for _, _, b in filas)
        if inicial + entradas != buenas + final:
            raise ValueError(f"No se conserva el inventario de {f}")
        balance[f] = {
            "inicial": inicial,
            "entradas": entradas,
            "buenas": buenas,
            "rechazos": 0,
            "final": final,
        }
        piezas.extend(
            {"familia": f, "pieza": i, "inicio_s": a, "fin_s": b}
            for i, a, b in filas
            if a < B and b >= A
        )
    return piezas, balance


def sin_solapes(filas, clave):
    fin = {}
    for e in sorted(filas, key=lambda e: e["inicio_s"]):
        k = clave(e)
        if e["inicio_s"] < fin.get(k, 0) - 1e-7:
            raise ValueError(f"Solape en {k} a {e['inicio_s']}")
        fin[k] = e["fin_s"]


def recortar(res, estatico, fin_medida):
    eventos = res.eventos
    viajes = Counter(m["tramo"] for m in eventos["misiones"] if m["inicio_s"] < fin_medida)
    if viajes != Counter({k: v["viajes"] for k, v in res.manutencion["tramos"].items()}):
        raise ValueError("Los viajes no concuerdan con el motor")
    grupos = {u["recurso"]: u["grupo"] for u in estatico["unidades"]}
    manuales = [e for e in eventos["fases"] if e["persona"] is not None]
    sin_solapes(manuales, lambda e: (grupos[e["recurso"]], e["persona"]))
    sin_solapes(
        [m for m in eventos["misiones"] if m["vehiculo"] is not None],
        lambda m: (m["flota"], m["vehiculo"]),
    )
    # Una sola fila por cesta. Una avería no incrementa la visita al reanudar.
    visitas = Counter()
    vistos = {}
    for e in eventos["fases"]:
        op = e["operacion"]
        clave = (op, e["ciclo"])
        if clave not in vistos:
            for i in e["piezas"]:
                visitas[op, i] += 1
            vistos[clave] = [visitas[op, i] for i in e["piezas"]]
        e["visitas"] = vistos[clave]
    ocupacion = eventos["fases"] + eventos["bloqueos"] + eventos["incidentes"]
    esperas = []
    for e in manuales:
        if e["solicitud_s"] < e["inicio_s"]:
            esperas.append(
                {**e, "inicio_s": e["solicitud_s"], "fin_s": e["inicio_s"], "persona": None}
            )
    sin_solapes(ocupacion + esperas, lambda e: (e["recurso"], e["unidad"]))
    eventos["esperas_personal"] = esperas
    # El vehículo puede volver antes de que la pieza enfriada quede disponible, o después.
    eventos["esperas_destino"] = [
        {
            "familia": m["familia"],
            "piezas": m["piezas"],
            "destino": m["destino"],
            "inicio_s": m["entrega_s"],
            "fin_s": m["listo_s"],
        }
        for m in eventos["misiones"]
        if m["entrega_s"] < m["listo_s"]
    ]
    conciliar_recorridos(res.salidas_piezas, eventos)
    return {
        tipo: [e for e in filas if e["inicio_s"] < B and e["fin_s"] > A]
        for tipo, filas in eventos.items()
    }


def conciliar_recorridos(salidas, eventos):
    """Cada pieza tiene un solo estado desde la admisión hasta la salida física."""
    recorridos = defaultdict(list)
    for tipo, filas in eventos.items():
        for e in filas:
            fin = e["entrega_s"] if tipo == "misiones" else e["fin_s"]
            for i in e["piezas"]:
                recorridos[e["familia"], i].append((e["inicio_s"], fin, tipo))
    for f, filas in salidas.items():
        for i, t, fin in filas:
            for a, b, tipo in sorted(recorridos.pop((f, i), [])):
                if abs(a - t) > 1e-7:
                    raise ValueError(f"{f} {i}, {tipo}: discontinuidad entre {t} y {a}")
                t = b
            if abs(fin - t) > 1e-7:
                raise ValueError(f"{f} {i}: final sin cubrir entre {t} y {fin}")
    if recorridos:
        raise ValueError("Hay piezas sin salida")


def calcular(fallo=None):
    rutas, parque, takt, opciones = planta.entradas()
    fin = N * takt
    if fin <= B:
        raise ValueError("El turno debe ser interior a las llegadas")
    kw = piloto._opciones_motor(
        parque,
        ventana=(0, fin),
        cortes_s=[A, B],
        conservar_intervalos=False,
        rng_ciclos=None,
        rng_fallos=None,
        **opciones,
    )
    kw["registrar_eventos"] = True
    res = motor.simular(
        rutas,
        parque,
        [motor.Llegadas(f, N, takt) for f in rutas],
        politica=motor.Politica(fallos=(fallo,) if fallo else ()),
        limite_eventos=5_000_000,
        **kw,
    )
    if fallo and not any(not i["parada"] for i in res.eventos["incidentes"]):
        raise ValueError("El centro ya estaba parado. Elige otro instante para la avería.")
    estatico = modelo(rutas, parque, opciones)
    piezas, balance = piezas_turno(res)
    return {
        "modelo": estatico,
        "piezas": piezas,
        "balance": balance,
        "eventos": recortar(res, estatico, fin),
        "config": {
            "inicio_s": A,
            "fin_s": B,
            "intervalo_s": takt,
            "n": N,
            "semilla_lab": piloto.SEMILLA + 77,
            "fallo": vars(fallo) if fallo else None,
            "origen": "planta.entradas",
        },
    }


def caminos(plano, misiones):
    """Una polilínea entre accesos por par de extremos, sin recalcular la duración."""
    red = construir_red(plano)

    def puerto(extremo):
        nombre = extremo.split(":")[0]
        return "OP-60-110" if nombre in {"OP-60", "OP-110"} else nombre

    return {
        f"{a}/{b}": _trazar_ruta_corta(red.grafo, red.puertos, red.puntos, puerto(a), puerto(b))[
            "nodos"
        ]
        for a, b in sorted({(m["origen"], m["destino"]) for m in misiones})
    }


def guardar(turno, destino):
    # Cada tabla lleva sus columnas una sola vez. Las marcas conservan la precisión del motor.
    tablas = {
        k: [list(v[0]), *[list(e.values()) for e in v]] if v else [[]]
        for k, v in turno["eventos"].items()
    }
    contenido = json.dumps(
        {**turno, "eventos": tablas}, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()
    huella = hashlib.sha256(contenido).hexdigest()
    paquete = {
        "schemaVersion": 1,
        "runId": huella[:16],
        "sha256": huella,
        "units": ["s", "m"],
        "fecha": datetime.now(UTC).isoformat(),
        "revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=datos.ROOT, text=True
        ).strip(),
    }
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / ("averia.jsonl.gz" if turno["config"]["fallo"] else "turno.jsonl.gz")
    temporal = ruta.with_suffix(".tmp")
    with gzip.open(temporal, "wb", compresslevel=3) as archivo:
        archivo.write(json.dumps(paquete).encode() + b"\n")
        archivo.write(contenido)
    if not turno["config"]["fallo"]:
        red = caminos(turno["modelo"]["plano"], turno["eventos"]["misiones"])
        (destino / "pasillos.json").write_text(json.dumps(red), encoding="utf-8")
    temporal.replace(ruta)
    print(paquete["runId"], turno["balance"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--fallo", nargs=3, type=int, metavar=("UNIDAD_TAP01", "INICIO_S", "REPARACION_S")
    )
    args = cli.parse_args()
    fallo = motor.FalloExplicito("centro_tapa", *args.fallo) if args.fallo else None
    if fallo and not A <= fallo.inicio_s < B:
        cli.error("El fallo debe empezar dentro del turno")
    guardar(calcular(fallo), DESTINO)
