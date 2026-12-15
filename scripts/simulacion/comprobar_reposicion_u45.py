"""Balance de bastidores de preforma en ALM-ENT con citas, muelles y cola real.

Cruza las colas horarias de las trayectorias anuales con las entregas del DES de
muelles y la liberación de calidad. Con ``--rehacer`` repite las trayectorias.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_reposicion_u45.py
"""

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste
import dimensionar_muelles_des_u45 as muelles
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/reposicion-u45.json"
# Tramo ALM-ENT -> primera máquina de cada familia en el piloto.
COLAS = {"culata": ("CUL", 1, 1), "tapa": ("TAP", 1, 1), "cigüeñal": ("CIG", 1, 1)}
MIN_DIA = muelles.JORNADA_MIN
REPLICAS = muelles.REPLICAS_BASE
PIEZAS = plazo.espacio()["piezas_por_bastidor"]
CARGA_MAX = 22
PLAZAS_CAMION = 26
# Plazo supuesto entre autorizar un envío y su cita, y entre descargarlo y liberarlo.
AVISO_H = 8
LIBERACION_H = 4
# Tras un corte, cada familia descarga un camión retenido cada 3 h además de sus citas:
# 8 retenidos y 5 citados por cada 8 h caben en dos puertas con unos 70 min por visita.
PASO_RETENIDOS_MIN = 180
PRIMERA_DESCARGA_MIN = 60
# Cortes de admisión sin recuperar, después de agosto, para contrastar el margen de plazo.
DIA_CORTE_PLAZO = 200
CORTES_PLAZO_H = (24, 36)
CORTES_H = range(20, 29)


class MotorConCola(ajuste.piloto.MotorPiloto):
    """Registra el máximo horario de piezas en espera en ALM-ENT, sin alterar el flujo."""

    ultimo = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cola_hora = {clave: {} for clave in COLAS.values()}
        MotorConCola.ultimo = self

    def _anotar(self, clave, antes):
        if clave in self.cola_hora:
            # El valor anterior cubre también las horas sin cambios desde el último registro.
            registro, hora = self.cola_hora[clave], int(self.ahora // 3600)
            for h in range(max(registro, default=hora) + 1, hora + 1):
                registro[h] = antes
            registro[hora] = max(registro.get(hora, 0), antes, len(self.colas[clave]))

    def _encolar_tramo(self, clave, identificador, instante):
        antes = len(self.colas[clave])
        super()._encolar_tramo(clave, identificador, instante)
        self._anotar(clave, antes)

    def _despachar(self, clave, carga):
        antes = len(self.colas[clave])
        super()._despachar(clave, carga)
        self._anotar(clave, antes)


def trayectoria(tarea):
    """Repite una trayectoria y devuelve sus colas por hora productiva y su duración."""
    ajuste.piloto.MotorPiloto = MotorConCola
    inicio = time.perf_counter()
    clave, fila = plazo.simular(tarea)
    publicado = datos.load(plazo.DESTINO, pointer=f"/casos/{clave}")
    if any(publicado[k] != fila[k] for k in ("espera_alm_ent_max", "margen_h", "h_liberacion_cupo")):
        raise RuntimeError(f"{clave} no reproduce el resultado publicado")
    ci, re = (int(s / 3600) for s in ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"])
    colas = {}
    for familia, tramo in COLAS.items():
        serie = [0] * int(ajuste.HORAS)
        for h, piezas in MotorConCola.ultimo.cola_hora[tramo].items():
            # El vaciado de agosto se suma a la última hora productiva previa.
            h = h if h < ci else max(ci - 1, h - (re - ci))
            if h < len(serie):
                serie[h] = max(serie[h], piezas)
        # Texto único por serie: como lista ocuparía una fila del almacén por hora.
        colas[familia] = " ".join(map(str, serie))
    return clave, {"duracion_s": time.perf_counter() - inicio, "cola_horaria_piezas": colas}


def rehacer():
    tareas = [(r, s, False, False) for r in ajuste.REPARTOS_MEC for s in ajuste.SEMILLAS]
    tareas += [(r, s, True, False) for r, s in zip(ajuste.REPARTOS_MEC, ajuste.SEMILLAS, strict=False)]
    cortes = [(r, s, h) for r, s, bajas, _ in tareas if bajas for h in CORTES_PLAZO_H]
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        inicio = time.perf_counter()
        casos = dict(pool.map(trayectoria, tareas))
        duracion = time.perf_counter() - inicio
        desabastecidos = dict(pool.map(con_desabastecimiento, cortes))
    return {
        "procesos": ajuste.PROCESOS_MAX,
        "duracion_total_s": duracion,
        "casos": casos,
        "desabastecimiento": desabastecidos,
    }


def margen_criterio(fines, takt, pausa_s, vaciado_h, corte_s):
    """Margen del criterio con entradas desplazadas por el corte ``(inicio_s, duración_s)``.

    Replica el desplazamiento del motor: primero el corte y después la pausa de agosto.
    """
    (inicio_corte, duracion), (inicio, fin) = corte_s, pausa_s
    horas = []
    for liberaciones in fines.values():
        entradas = []
        for k in range(len(liberaciones)):
            t = k * takt + (duracion if k * takt >= inicio_corte else 0.0)
            entradas.append(ajuste.horas_de_presencia(t + (fin - inicio if t >= inicio else 0.0), pausa_s, vaciado_h))
        salidas = [ajuste.horas_de_presencia(t, pausa_s, vaciado_h) for t in liberaciones]
        retrasos = sorted(s - e for s, e in zip(salidas, entradas, strict=True))
        cuantil = retrasos[math.ceil(ajuste.CUANTIL_PLAZO * len(retrasos)) - 1]
        horas.append(max(salidas[-1], entradas[-1] + cuantil))
    return ajuste.HORAS - max(horas)


def con_desabastecimiento(tarea):
    """Margen anual si las tres familias dejan de admitir preformas unas horas y no las recuperan."""
    reparto, semilla, horas = tarea
    corte = (DIA_CORTE_PLAZO * 24 * 3600.0, horas * 3600.0)
    correr, capturado = ajuste.piloto._correr, {}

    def espiar(entradas, *args, **kwargs):
        resultado = correr(
            entradas, *args, interrupcion_suministro=dict.fromkeys(("CUL", "TAP", "CIG"), (*corte, True)), **kwargs
        )
        capturado.update(fines=resultado[1], takt=entradas[2], pausa=kwargs["pausa_calendario"])
        return resultado

    ajuste.piloto._correr = espiar
    try:
        clave, fila = plazo.simular((reparto, semilla, True, False))
    finally:
        ajuste.piloto._correr = correr
    return f"{clave}_{horas}h", {
        "margen_sobre_cierre_h": ajuste.HORAS - fila["h_liberacion_cupo"],
        "margen_criterio_h": margen_criterio(
            capturado["fines"], capturado["takt"], capturado["pausa"], fila["vaciado_agosto_h"], corte
        ),
        "deficit_liberadas": fila["deficit_liberadas"],
    }


def retrasos_descarga():
    """Minutos entre la cita y el fin de descarga de cada entrega, del DES de muelles 2+2."""
    carga = muelles.leer_entradas_repositorio()["carga_residual_agv"]
    dias = muelles.DIAS_WARMUP + muelles.DIAS_MEDICION
    hijos = np.random.SeedSequence(muelles.SEMILLA).spawn(len(muelles.ESCENARIOS))
    salida = {}
    for esc, hijo in zip(muelles.ESCENARIOS, hijos, strict=True):
        for replica, semilla in enumerate(hijo.spawn(REPLICAS)):
            lleg, serv, man, averia = semilla.spawn(4)
            camiones = muelles.generar_camiones_campana(
                esc, dias, *(np.random.default_rng(s) for s in (lleg, serv, man))
            )
            muelles.simular_muelles(
                camiones,
                n_in=2,
                n_out=2,
                n_operarios=esc.n_operarios,
                carga_s01_por_camion_min=carga["s01_min_por_lote_camion_out"],
                carga_s02_por_camion_min=carga["s02_min_por_lote_camion_in"],
                carga_aux_planta_dia_min=carga["carga_auxiliar_planta_min_por_jornada"],
                dias_warmup=muelles.DIAS_WARMUP,
                dias_medicion=muelles.DIAS_MEDICION,
                mttf_muelle_min=esc.mttf_muelle_min,
                mttr_muelle_min=esc.mttr_muelle_min,
                cv_mttr=esc.cv_mttr,
                rng_averia=np.random.default_rng(averia),
            )
            for familia in COLAS:
                entregas = sorted(
                    (c.cita_min - muelles.DIAS_WARMUP * MIN_DIA, c.inicio_manip_min + c.t_manip - c.cita_min)
                    for c in camiones
                    if c.flujo == "IN" and c.familia == familia and not c.es_sin_cita
                    and c.cita_min >= muelles.DIAS_WARMUP * MIN_DIA
                )
                salida[esc.id, replica, familia] = np.array(entregas)
    return salida


def balance(entregas, cola_h, nivel, aviso_h, *, inicial=None):
    """Sigue los bastidores de una familia minuto a minuto durante el año productivo.

    Cada envío repone, hasta ``CARGA_MAX``, lo que falta para que las existencias sin
    admitir más lo comprometido lleguen a ``nivel``.
    """
    n = len(cola_h) * 60
    inicial = nivel if inicial is None else inicial
    admitidos = (np.arange(n) / (60 * PIEZAS / diseno.CADENCIA)).astype(int) + 1
    espera = np.repeat(-(-np.asarray(cola_h) // PIEZAS), 60)
    citas, descargas = entregas[:, 0], entregas.sum(axis=1)
    pedido, cantidades = 0, []
    for t in (citas - aviso_h * 60).astype(int):
        posicion = inicial + pedido - (admitidos[t] if t >= 0 else 0)
        cantidades.append(int(np.clip(nivel - posicion, 0, CARGA_MAX)))
        pedido += cantidades[-1]

    def acumular(instantes, valores):
        serie = np.zeros(n + 1, dtype=int)
        np.add.at(serie, np.clip(np.ceil(instantes), 0, n).astype(int), valores)
        return np.cumsum(serie)[:n]

    vaciados = admitidos - espera
    # Cada camión devuelve tantos vacíos como llenos trae y los que quedaron pendientes.
    devueltos, debidos, retirados = 0, 0, []
    orden = np.argsort(descargas, kind="stable")
    for i in orden:
        debidos += cantidades[i]
        listos = vaciados[int(descargas[i])] if descargas[i] < n else 0
        retirados.append(max(0, min(PLAZAS_CAMION, debidos - devueltos, int(listos) - devueltos)))
        devueltos += retirados[-1]
    llenos = inicial + acumular(descargas, cantidades) - admitidos + espera
    return {
        "liberados": inicial + acumular(descargas + LIBERACION_H * 60, cantidades) - admitidos,
        "llenos": llenos,
        "cantidades": np.array(cantidades),
        "ocupados": llenos + vaciados - acumular(descargas[orden], retirados),
    }


def liberados_con_corte(entregas, base, horas):
    """Mínimo liberado si las descargas se detienen ``horas``, empezando a cualquier hora del año.

    Los envíos autorizados no cambian: solo se retrasa la liberación de los retenidos.
    """
    descargas, liberados = entregas.sum(axis=1), base["liberados"]
    orden = np.argsort(descargas)
    descargas, cantidades = descargas[orden], base["cantidades"][orden]
    n, minimo = len(liberados), int(liberados.min())
    for inicio in range(0, n - (horas + 48) * 60, 60):
        fin = inicio + horas * 60
        retenidos = slice(*np.searchsorted(descargas, (inicio, fin)))
        antes = np.ceil(descargas[retenidos] + LIBERACION_H * 60).astype(int)
        despues = fin + PRIMERA_DESCARGA_MIN + LIBERACION_H * 60 + PASO_RETENIDOS_MIN * np.arange(len(antes))
        if len(antes):
            # Lo liberado solo baja entre reposiciones: basta mirar justo antes de cada una.
            tramo = liberados[inicio : min(n, int(max(antes.max(), despues.max())) + 1)].copy()
            for a, d, q in zip(antes, np.maximum(antes, despues), cantidades[retenidos], strict=True):
                tramo[a - inicio : d - inicio] -= q
            minimo = min(minimo, int(tramo.min()))
    return minimo


def analizar(trayectorias):
    """Cruza las colas anuales con los muelles y barre el plazo de reposición."""
    reserva = datos.load(plazo.DESTINO, pointer="/reserva_culata")
    corrientes = {
        c["id"]: c["bastidores"]
        for c in datos.load(
            "data/fabricacion/resultados/validacion-tapa.json",
            pointer="/entrada_y_vacios_con_rechazo_hipotetico/escenarios/hipotesis_adoptada/corrientes",
        )
    }
    proteccion = reserva["proteccion_24h_bastidores"]
    niveles = {
        "culata": proteccion + reserva["ciclo_max_bastidores"],
        "tapa": corrientes["preformas_tapa"],
        "cigüeñal": corrientes["preformas_ciguenal"],
    }
    huecos = datos.load(plazo.DESTINO, pointer="/alm_ent/huecos_netos") - sum(
        n for c, n in corrientes.items() if c.startswith("vacios_terminado")
    )
    descargas = retrasos_descarga()
    colas = {
        k: {f: [int(x) for x in serie.split()] for f, serie in c["cola_horaria_piezas"].items()}
        for k, c in trayectorias["casos"].items()
    }

    def conjunto(cola, aviso_h):
        """Extremos de las tres familias a la vez en todas las réplicas de muelles."""
        filas = []
        for esc in muelles.ESCENARIOS:
            for r in range(REPLICAS):
                familias = {
                    f: balance(descargas[esc.id, r, f], cola[f], niveles[f], aviso_h) for f in COLAS
                }
                filas.append(
                    {f"liberados_min_{f}": int(b["liberados"].min()) for f, b in familias.items()}
                    | {f"ocupados_max_{f}": int(b["ocupados"].max()) for f, b in familias.items()}
                    | {
                        "llenos_max_conjunto": int(sum(b["llenos"] for b in familias.values()).max()),
                        "ocupados_max_conjunto": int(sum(b["ocupados"] for b in familias.values()).max()),
                    }
                )
        return {k: (min if "min" in k else max)(f[k] for f in filas) for k in filas[0]}

    # Las mismas semillas con bajas contienen los picos de cola de culata y cigüeñal.
    critica = max(colas, key=lambda k: sum(max(serie) for serie in colas[k].values()))
    cola_culata, nivel = colas[critica]["culata"], niveles["culata"]
    barrido = {
        esc.id: {
            str(aviso + LIBERACION_H): min(
                int(balance(descargas[esc.id, r, "culata"], cola_culata, nivel, aviso)["liberados"].min())
                for r in range(REPLICAS)
            )
            for aviso in range(45)
        }
        for esc in muelles.ESCENARIOS
    }
    estres = muelles.ESCENARIOS[-1].id
    cortes, rearranque = {}, {}
    for f in COLAS:
        entregas = [descargas[estres, r, f] for r in range(REPLICAS)]
        bases = [balance(e, colas[critica][f], niveles[f], AVISO_H) for e in entregas]
        cortes[f] = {
            str(h): min(liberados_con_corte(e, b, h) for e, b in zip(entregas, bases, strict=True))
            for h in CORTES_H
        }
        series = [
            balance(e, colas[critica][f], niveles[f], AVISO_H, inicial=proteccion)["liberados"] for e in entregas
        ]
        rearranque[f] = {
            "liberados_min": int(min(x.min() for x in series)),
            "dias_hasta_recuperar_proteccion": max(
                int(np.flatnonzero(x < proteccion)[-1]) // MIN_DIA + 1 for x in series
            ),
        }
    # Último minuto productivo antes del cierre de agosto, con la trayectoria crítica.
    parada = int(ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0] / 3600) * 60 - 1
    existencias_al_parar = {
        f: min(
            int(balance(descargas[esc.id, r, f], colas[critica][f], niveles[f], AVISO_H)["liberados"][parada])
            for esc in muelles.ESCENARIOS
            for r in range(REPLICAS)
        )
        for f in COLAS
    }
    return {
        "hipotesis": {
            "aviso_h": AVISO_H,
            "liberacion_h": LIBERACION_H,
            "carga_max_bastidores": CARGA_MAX,
            "replicas_muelles": REPLICAS,
            "nivel_bastidores": niveles,
            "huecos_para_preformas": huecos,
        },
        "cola_max_bastidores": {
            k: {f: -(-max(serie) // PIEZAS) for f, serie in cola.items()} for k, cola in colas.items()
        },
        "plan": {k: conjunto(cola, AVISO_H) for k, cola in colas.items()},
        "trayectoria_critica": critica,
        "ocupacion_por_aviso_h": {
            str(a): conjunto(colas[critica], a)["ocupados_max_conjunto"] for a in (0, 2, 4, 6, 8, 9, 12, 24)
        },
        "liberados_min_por_plazo_h": barrido,
        "plazo_max_h": {
            esc: {
                nombre: max((int(h) for h, v in fila.items() if v >= minimo), default=None)
                for nombre, minimo in (("conserva_proteccion", proteccion), ("sin_rotura", 0))
            }
            for esc, fila in barrido.items()
        },
        "liberados_min_por_corte_h": cortes,
        "rearranque_con_proteccion": rearranque,
        "existencias_al_parar_en_agosto": existencias_al_parar,
        "trayectorias": trayectorias,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehacer", action="store_true")
    trayectorias = (
        rehacer() if parser.parse_args().rehacer else datos.load(DESTINO, pointer="/trayectorias")
    )
    datos.save(DESTINO, analizar(trayectorias), ensure_ascii=False)
