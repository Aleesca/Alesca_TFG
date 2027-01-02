"""Exporta el segundo turno del piloto o, con ``--jornada``, un día productivo entero con su logística."""

import argparse
import gzip
import hashlib
import json
import math
import subprocess
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import almacen_datos as datos
import calcular_ciclo_tapa as ciclo
import contrastar_disponibilidad_estocastica as disponibilidad
import distribucion_elegida
import energia_plantasim
import escenarios_plantasim as escenarios
import jornada_logistica as logistica
import piloto_integrado as piloto
import recorridos_camion as recorridos
import util_tap01
from _encaje_iu_grafo import construir_red
from dimensionar_intralogistica import _trazar_ruta_corta
from monitorizacion import resumen
from programacion_turnos import construir_calendario_anual_2025
from simulador import motor, planta

DESTINO = datos.ROOT / "build/plantasim/recursos"
DIA_S = logistica.DIA_S
# Día productivo que se exporta, interior a una semana, y margen para que salgan los camiones que quedan dentro.
DIA_JORNADA = 8
MARGEN_S = 5 * logistica.HORA_S


@dataclass(frozen=True)
class Ventana:
    """Piezas que entran por familia, intervalo ``[inicio_s, fin_s)`` que se guarda y versión del paquete."""

    piezas: int
    inicio_s: float
    fin_s: float
    version: int = 1


TURNO = Ventana(1080, piloto.TURNO_S, 2 * piloto.TURNO_S)


def jornada(dia, takt):
    """Día productivo ``dia``, contado desde 0, con entradas hasta seis horas después de su cierre."""
    fin = (dia + 1) * DIA_S
    return Ventana(math.ceil((fin + 6 * 3600) / takt), dia * DIA_S, fin, 2)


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
    for familia, pasos in rutas.items():
        for paso in pasos:
            for sub in paso.suboperaciones:
                ruta[sub.id] = {
                    "familia": familia,
                    "recurso": paso.recurso,
                    "capacidad": paso.piezas_ciclo,
                    "fases": [
                        {"nombre": f.fundamento, "manual": f.manual, "s": f.duracion_s}
                        for f in opciones["fases"][sub.id]
                    ],
                }
    unidades = [
        {
            **{k: p[k] for k in ("recurso", "unidad", "bloque", "maquina")},
            "grupo": opciones["grupo_por_recurso"][p["recurso"]],
        }
        for p in datos.load(planta.RECORRIDOS_A_PIE, pointer="/puestos")
        if p["unidad"] < parque[p["recurso"]]
    ]
    return {
        "plano": plano,
        "tapa": receta_tapa(),
        "unidades": unidades,
        "ruta": ruta,
        "dotacion": opciones["dotacion"],
        "flota": opciones["flota"],
        "plazas": opciones["plazas"],
    }


def piezas_turno(res, ventana, cantidades):
    """Los cortes del núcleo se toman antes de los eventos del instante de corte."""
    if res.en_curso:
        raise ValueError("Se necesita vaciado completo")
    clasificaciones = res.eventos.pop("clasificaciones")
    calidad = {(e["familia"], e["pieza"]): e for e in clasificaciones}
    if len(calidad) != len(clasificaciones) or len(calidad) != sum(cantidades.values()):
        raise ValueError("Clasificaciones incompletas o duplicadas")
    piezas = []
    balance = {}
    a_s, b_s = ventana.inicio_s, ventana.fin_s
    apertura, cierre = res.instantaneas_cortes
    for f, filas in res.salidas_piezas.items():
        n = cantidades[f]
        if len(filas) != n or len({i for i, _, _ in filas}) != n:
            raise ValueError(f"Faltan salidas únicas de {f}")
        for corte in (apertura, cierre):
            if (
                sum(a < corte.instante_s for _, a, _ in filas) != corte.entradas_por_familia[f]
                or sum(b < corte.instante_s for _, _, b in filas) != corte.terminadas_por_familia[f]
            ):
                raise ValueError(f"Los tiempos de {f} no concuerdan con el corte")
        inicial = apertura.wip_por_familia[f]
        final = cierre.wip_por_familia[f]
        entradas = sum(a_s <= a < b_s for _, a, _ in filas)
        if any(not a <= calidad[f, i]["clasificacion_s"] <= b for i, a, b in filas):
            raise ValueError(f"Clasificación fuera del recorrido de {f}")
        descartes = [b for i, _, b in filas if calidad[f, i]["rechazo"]]
        if len(descartes) != res.desechadas_por_familia.get(f, 0):
            raise ValueError(f"No concuerdan los rechazos de {f}")
        rechazos = sum(a_s <= b < b_s for b in descartes)
        buenas = cierre.terminadas_por_familia[f] - apertura.terminadas_por_familia[f] - rechazos
        if inicial + entradas != buenas + rechazos + final:
            raise ValueError(f"No se conserva el inventario de {f}")
        balance[f] = {
            "inicial": inicial,
            "entradas": entradas,
            "buenas": buenas,
            "rechazos": rechazos,
            "final": final,
        }
        piezas.extend(
            {**calidad[f, i], "inicio_s": a, "fin_s": b}
            for i, a, b in filas
            if a < b_s and b >= a_s
        )
    return piezas, balance


def sin_solapes(filas, clave):
    fin = {}
    for e in sorted(filas, key=lambda e: e["inicio_s"]):
        k = clave(e)
        if e["inicio_s"] < fin.get(k, 0) - 1e-7:
            raise ValueError(f"Solape en {k} a {e['inicio_s']}")
        fin[k] = e["fin_s"]


def recortar(res, estatico, ventana, fin_medida):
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
    interrumpidas = eventos.get("esperas_personal", [])
    for e in sorted(eventos["fases"] + interrumpidas, key=lambda e: e["inicio_s"]):
        op = e["operacion"]
        clave = (op, e["ciclo"])
        if clave not in vistos:
            for i in e["piezas"]:
                visitas[op, i] += 1
            vistos[clave] = [visitas[op, i] for i in e["piezas"]]
        e["visitas"] = vistos[clave]
    ocupacion = eventos["fases"] + eventos["bloqueos"] + eventos["incidentes"]
    esperas = interrumpidas
    for e in manuales:
        if e["solicitud_s"] < e["inicio_s"]:
            esperas.append(
                {**e, "inicio_s": e["solicitud_s"], "fin_s": e["inicio_s"], "persona": None}
            )
    sin_solapes(ocupacion + esperas, lambda e: (e["recurso"], e["unidad"]))
    sin_solapes(eventos["ensayos"], lambda e: e["equipo"])
    sin_solapes([{**e, "fin_s": e["libre_s"]} for e in eventos["ensayos"]], lambda _: "técnico")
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
    eventos["retenciones"] += reingresos_en_espera(eventos)
    conciliar_recorridos(res.salidas_piezas, eventos)
    return {
        tipo: [e for e in filas if e["inicio_s"] < ventana.fin_s and e["fin_s"] > ventana.inicio_s]
        for tipo, filas in eventos.items()
    }


def reingresos_en_espera(eventos):
    """El motor cierra la retención al cumplirse su plazo, aunque la pieza siga apartada sin sitio donde entrar."""
    retenidas = {(e["familia"], i) for e in eventos["retenciones"] for i in e["piezas"]}
    inicios = defaultdict(list)
    for filas in eventos.values():
        for e in filas:
            for i in e["piezas"]:
                if (e["familia"], i) in retenidas:
                    inicios[e["familia"], i].append(e["inicio_s"])
    esperas = []
    for e in eventos["retenciones"]:
        for i in e["piezas"]:
            entra = min((t for t in inicios[e["familia"], i] if t >= e["fin_s"] - 1e-7), default=0)
            if entra > e["fin_s"] + 1e-7:
                esperas.append({**e, "piezas": [i], "inicio_s": e["fin_s"], "fin_s": entra})
    return esperas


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


def programa(ventana, planta_elegida, intervalos):
    rutas, _, takt, _ = planta_elegida
    fin = ventana.piezas * takt
    pasos = dict.fromkeys(rutas, takt) | (intervalos or {})
    if pasos.keys() != rutas.keys() or any(not math.isfinite(t) or t <= 0 for t in pasos.values()):
        raise ValueError("Se necesita un intervalo positivo en segundos por familia")
    cantidades = {f: ventana.piezas if t == takt else math.ceil(fin / t) for f, t in pasos.items()}
    if sum(cantidades.values()) > 50_000_000:
        raise ValueError("Las admisiones superan el límite de eventos")
    return pasos, cantidades


def caso_motor(
    fallo, ventana, planta_elegida, *, intervalos=None, a996=False, cambios=None, replica=0
):
    """Corrida del piloto con sus eventos y los de la avería, si la hay."""
    rutas, parque, takt, opciones = planta_elegida
    fin = ventana.piezas * takt
    if fin <= ventana.fin_s:
        raise ValueError("El turno debe ser interior a las llegadas")
    pasos, cantidades = programa(ventana, planta_elegida, intervalos)
    if fallo and (
        a996
        or fallo.recurso in disponibilidad.RECURSOS_MANUALES
        or not 0 <= fallo.unidad < parque.get(fallo.recurso, 0)
        or not ventana.inicio_s <= fallo.inicio_s < ventana.fin_s
    ):
        raise ValueError("Avería incompatible con la máquina, la ventana o A996_base")
    politica = motor.Politica(fallos=(fallo,) if fallo else ())
    if a996:
        politica = escenarios.politica_a996(parque, cambios or {})
    kw = piloto._opciones_motor(
        ventana=(0, fin),
        cortes_s=[ventana.inicio_s, ventana.fin_s],
        conservar_intervalos=False,
        **(escenarios.flujos(rutas, parque, replica) if a996 else {}),
        **opciones,
    )
    kw.update(politica=politica, limite_eventos=50_000_000)
    return rutas, parque, [motor.Llegadas(f, cantidades[f], pasos[f]) for f in rutas], kw


def simular(fallo, ventana, planta_elegida, **parametros):
    rutas, parque, llegadas, kw = caso_motor(fallo, ventana, planta_elegida, **parametros)
    res = motor.simular(rutas, parque, llegadas, registrar_eventos=True, **kw)
    if fallo and not any(not i["parada"] for i in res.eventos["incidentes"]):
        raise ValueError("El centro ya estaba parado. Elige otro instante para la avería.")
    return res


def entradas_logistica(res, takt):
    """Misiones con un bastidor entero, consumo de preformas en la primera máquina, caminos y cadencia."""
    misiones = [
        m
        for m in res.eventos["misiones"]
        if len(m["piezas"]) == logistica.PIEZAS and m["flota"] != "termico"
    ]
    entra = {}
    for e in res.eventos["fases"]:
        if e["operacion"] == logistica.CONSUMO[e["familia"]]:
            for i in e["piezas"]:
                clave = e["familia"], i
                entra[clave] = min(e["inicio_s"], entra.get(clave, math.inf))
    red = caminos(distribucion_elegida.cargar()["layout"], misiones)
    return misiones, sorted((t, f) for (f, _), t in entra.items()), red, takt


def historia_logistica(res, ventana, takt):
    """Bastidores, carretillas y camiones de la ventana, reconstruidos desde el arranque de la planta."""
    fin = ventana.fin_s + MARGEN_S
    historia = logistica.Jornada(*entradas_logistica(res, takt), fin).correr()
    dura = {k: r["poses"][-1][0] for k, r in recorridos.exportar().items()}
    return logistica.tablas(historia, ventana.inicio_s, ventana.fin_s, dura)


def origen_calendario(ventana):
    """Fecha y hora de presencia en que empieza la ventana. El día productivo abre a las 22:00 del anterior."""
    dia = construir_calendario_anual_2025()["fechas_abiertas"][int(ventana.inicio_s // DIA_S)]
    inicio = datetime.fromisoformat(dia) - timedelta(hours=2)
    return {
        "calendario": {"inicio": inicio.isoformat(), "dia_productivo": dia},
        "muelles": {
            "escenario": logistica.muelles.ESCENARIOS[0].id,
            "semilla": logistica.muelles.SEMILLA,
            "replica": 0,
        },
    }


def calcular(
    fallo=None,
    ventana=TURNO,
    planta_elegida=None,
    *,
    intervalos=None,
    a996=False,
    cambios=None,
    replica=0,
):
    if cambios is not None:
        planta_elegida = escenarios.preparar(cambios)
        intervalos = cambios.get("intervalos_s")
        a996 = True
    planta_elegida = planta_elegida or planta.entradas()
    rutas, parque, takt, opciones = planta_elegida
    pasos, cantidades = programa(ventana, planta_elegida, intervalos)
    res = simular(
        fallo,
        ventana,
        planta_elegida,
        intervalos=pasos,
        a996=a996,
        cambios=cambios,
        replica=replica,
    )
    estatico = modelo(rutas, parque, opciones)
    for m in res.eventos["misiones"]:
        familia, paso, i = m["tramo"]
        m["deposito_s"] = opciones["cadenas"][familia, paso][i].deposito_s
    piezas, balance = piezas_turno(res, ventana, cantidades)
    # ``recortar`` se queda solo con los eventos de la ventana y la jornada necesita los anteriores.
    con_logistica = ventana.version == 2 and {"logistica": historia_logistica(res, ventana, pasos)}
    fin_medida = ventana.piezas * takt
    causas = res.eventos.pop("causas")
    eventos = recortar(res, estatico, ventana, fin_medida)
    return {
        "tipo_ventana": "jornada" if con_logistica else "turno",
        "procedencia": {
            "simulado": ["eventos", "piezas", "resumen_motor.corrida"],
            "calculado": ["balance", "resumen_motor.ventana"],
            "estimado_comparable": ["energia_parcial"],
            "ilustrativo": ["animacion"],
        },
        "resumen_motor": resumen(res, parque, balance, fin_medida),
        "causas": [
            e for e in causas if e["inicio_s"] < ventana.fin_s and e["fin_s"] > ventana.inicio_s
        ],
        "energia_parcial": energia_plantasim.estimar(estatico, eventos["fases"], ventana, balance),
        "modelo": estatico,
        "piezas": piezas,
        "balance": balance,
        "eventos": eventos,
        "config": {
            "inicio_s": ventana.inicio_s,
            "fin_s": ventana.fin_s,
            "intervalos_s": pasos,
            "nominal_s": takt,
            "n": cantidades,
            "desecho_cada": opciones.get("desecho_cada", {}),
            "escenario": "A996_base" if a996 else "Referencia reproducible",
            "maquinas": sorted(set(parque) - disponibilidad.RECURSOS_MANUALES),
            "semilla_crn": piloto.SEMILLA if a996 else None,
            "replica": replica if a996 else None,
            "cambios": cambios or {},
            "tecnicos": opciones["cobertura_mantenimiento"]["especialidades"],
            "puestos_fijos": opciones["puestos_fijos"],
            "semilla_mantenimiento": opciones["cobertura_mantenimiento"].get(
                "semilla_mant", piloto.SEMILLA + 91
            ),
            "semilla_lab": piloto.SEMILLA + 77,
            "fallo": vars(fallo) if fallo else None,
            "origen": "planta.entradas",
        }
        | (origen_calendario(ventana) if con_logistica else {}),
    } | (con_logistica or {})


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


def guardar(turno, destino, *, referencia=False):
    # Cada tabla lleva sus columnas una sola vez. Las marcas conservan la precisión del motor.
    tablas = {}
    for k, v in turno["eventos"].items():
        if not v:
            tablas[k] = [[]]
        else:
            cols = list(dict.fromkeys(c for e in v for c in e))
            tablas[k] = [cols, *([e.get(c) for c in cols] for e in v)]
    contenido = json.dumps(
        {**turno, "eventos": tablas}, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()
    huella = hashlib.sha256(contenido).hexdigest()
    paquete = {
        "schemaVersion": 3,
        "runId": huella[:16],
        "sha256": huella,
        "units": ["s", "m"],
        "fecha": datetime.now(UTC).isoformat(),
        "revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=datos.ROOT, text=True
        ).strip(),
    }
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / f"{paquete['runId']}.jsonl.gz"
    with (
        tempfile.NamedTemporaryFile(dir=destino, delete=False) as temporal,
        gzip.GzipFile(fileobj=temporal, mode="wb", compresslevel=3) as archivo,
    ):
        archivo.write(json.dumps(paquete).encode() + b"\n")
        archivo.write(contenido)
    tmp = Path(temporal.name)
    try:
        ruta.hardlink_to(tmp)
    except FileExistsError:
        with gzip.open(ruta) as existente:
            if (
                json.loads(existente.readline())["sha256"] != huella
                or existente.read() != contenido
            ):
                raise ValueError("Conflicto de ejecución") from None
    finally:
        tmp.unlink()
    if referencia:
        red = caminos(turno["modelo"]["plano"], turno["eventos"]["misiones"])
        (destino / "pasillos.json").write_text(json.dumps(red), encoding="utf-8")
        alias = destino / f"{turno['tipo_ventana']}.jsonl.gz"
        alias.write_bytes(ruta.read_bytes())
    print(ruta.name, flush=True)
    return ruta


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fallo", nargs=3, type=int, metavar=("UNIDAD", "INICIO_S", "REPARACION_S"))
    cli.add_argument("--jornada", action="store_true", help="un día productivo con su logística")
    cli.add_argument(
        "--referencia", action="store_true", help="preparar recursos iniciales del visor"
    )
    cli.add_argument("--recurso", default="centro_tapa")
    cli.add_argument("--a996", action="store_true")
    cli.add_argument("--intervalos", nargs=3, type=float, metavar=("CIG", "CUL", "TAP"))
    cli.add_argument("--desecho-cada", nargs=3, type=int, metavar=("CIG", "CUL", "TAP"))
    cli.add_argument("--escenario", type=Path)
    cli.add_argument("--replica", type=int, default=0)
    args = cli.parse_args()
    if args.escenario and (args.fallo or args.intervalos or args.referencia):
        cli.error("El escenario ya especifica las condiciones de la réplica")
    cambios = json.loads(args.escenario.read_text(encoding="utf-8-sig")) if args.escenario else None
    if args.referencia and (args.fallo or args.a996 or args.intervalos):
        cli.error("La referencia inicial requiere los parámetros nominales")
    intervalos = (
        dict(zip(("CIG", "CUL", "TAP"), args.intervalos, strict=True)) if args.intervalos else None
    )
    planta_elegida = planta.entradas()
    if args.desecho_cada:
        if args.referencia or args.escenario or args.jornada or min(args.desecho_cada) < 0:
            cli.error(
                "El desecho periódico solo se aplica al turno independiente. Usa 0 para desactivarlo."
            )
        planta_elegida[3]["desecho_cada"] = dict(
            zip(("CIG", "CUL", "TAP"), args.desecho_cada, strict=True)
        )
    ventana = jornada(DIA_JORNADA, planta_elegida[2]) if args.jornada else TURNO
    fallo = motor.FalloExplicito(args.recurso, *args.fallo) if args.fallo else None
    if fallo and not ventana.inicio_s <= fallo.inicio_s < ventana.fin_s:
        cli.error("El fallo debe empezar dentro de la ventana")
    print("Simulando", flush=True)
    turno = calcular(
        fallo,
        ventana,
        planta_elegida,
        intervalos=intervalos,
        a996=args.a996,
        cambios=cambios,
        replica=args.replica,
    )
    print("Comprimiendo", flush=True)
    guardar(turno, DESTINO, referencia=args.referencia)
