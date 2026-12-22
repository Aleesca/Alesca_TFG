"""Balance de bastidores de preforma en ALM-ENT con citas, muelles y cola real.

Cruza las colas horarias de las trayectorias anuales en cobertura continua con las
entregas del DES de muelles y la liberación de calidad, comprobando cada año contra
``plazo-cobertura-continua-u45.json`` y publicando en
``reposicion-cobertura-continua-u45.json``. Con ``--rehacer`` repite trayectorias y
cortes; con ``--cortes``, solo los cortes de suministro. El registro histórico de
oleadas ``reposicion-u45.json`` permanece congelado y no admite escritura.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_reposicion_u45.py
"""

import argparse
import bisect
import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import partial

import numpy as np

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste
import dimensionar_muelles_des_u45 as muelles
import reparto_u45 as diseno
import validar_plazo_cobertura_continua_u45 as continua
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/reposicion-u45.json"
DESTINO_CONTINUA = "data/fabricacion/resultados/reposicion-cobertura-continua-u45.json"
# Tramo ALM-ENT -> primera máquina de cada familia en el piloto.
COLAS = {"culata": ("CUL", 1, 1), "tapa": ("TAP", 1, 1), "cigüeñal": ("CIG", 1, 1)}
MIN_DIA = muelles.JORNADA_MIN
REPLICAS = muelles.REPLICAS_BASE
PIEZAS = plazo.espacio()["piezas_por_bastidor"]
# Una capa completa del semirremolque, también para los vacíos que se lleva.
CARGA_MAX = 26
# Bastidores por camión a los que corresponde MANIP_IN_MIN en el DES de muelles.
CARGA_DES = 22
# Plazo supuesto entre autorizar un envío y su cita, y entre descargarlo y liberarlo.
AVISO_H = 8
LIBERACION_H = 4
PUERTAS_IN = 2
# Una recuperación termina cuando la diferencia con la trayectoria sin corte no supera estos bastidores.
TOLERANCIA_RECUPERACION = 2
# Cortes de admisión sin recuperar para contrastar el margen de plazo, siempre con bajas.
# La pausa de agosto empieza tras 145 jornadas productivas; ningún corte la cruza.
CORTE_PLAZO = ((30, 36),)
# Solo en la combinación con menor margen: el mismo corte en j200 y dos de 25 h (48 h sin camiones cada uno).
CORTES_PEOR = (((200, 36),), ((30, 25), (200, 25)))
# Horas sin camiones cuya admisión perdida se publica con la trayectoria crítica.
SIN_CAMIONES_H = (24, 36, 48, 60)
# Barridos para la autonomía y para las horas que consumen el margen de la semilla crítica.
AUTONOMIA_H = range(8, 31)
MARGEN_H = range(48, 73)
# Citas IN seguidas canceladas y jornadas enteras sin camiones de entrada.
CITAS_PERDIDAS = range(3, 22)
JORNADAS_PERDIDAS = (1, 2, 3)
# Reserva de ALM-ENT: entregas canceladas por el proveedor y cortes de camiones repetidos.
# Cada caso da las horas del primer corte y, si hay segundo, las jornadas entre inicios y sus horas.
JORNADA_CANCELACION = 60
CANCELACIONES = ((12,), (24,), (24, 10, 24), (24, 30, 24), (24, 90, 24))
SEPARACIONES_RETENIDOS_H = (12, 24, 48)
PLAZO_59 = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json"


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


def trayectoria(tarea, **cambios):
    """Simula una trayectoria una vez y devuelve su fila de plazo y su cola horaria."""
    motor = ajuste.piloto.MotorPiloto
    ajuste.piloto.MotorPiloto = MotorConCola
    inicio = time.perf_counter()
    try:
        clave, fila = plazo.simular(tarea, **cambios)
    finally:
        ajuste.piloto.MotorPiloto = motor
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
    return clave, fila, {"duracion_s": time.perf_counter() - inicio, "cola_horaria_piezas": colas}


def _tareas_trayectorias():
    return plazo.tareas()


def clave_desabastecimiento(tarea):
    """Clave guardada de un año con cortes ``(reparto, semilla, bajas, cortes)``."""
    return f"{plazo.clave_caso(*tarea[:3])}{clave_cortes(tarea[3])}"


def _tareas_cortes():
    """El corte de 36 h en j30 en las seis combinaciones con bajas."""
    return [(r, s, bajas, CORTE_PLAZO) for r, s, bajas, _ in _tareas_trayectorias() if bajas]


def _tareas_peor(desabastecimiento):
    """Cortes adicionales de la combinación que menos margen deja con el corte de j30."""
    peor = min(_tareas_cortes(), key=lambda t: desabastecimiento[clave_desabastecimiento(t)]["margen_criterio_h"])
    return [(*peor[:3], cortes) for cortes in CORTES_PEOR]


def _simular(pool, trayectorias, guardados, **cambios):
    """Simula las trayectorias pedidas y los cortes que no estén en ``guardados``."""
    def lanzar(tareas, hechos):
        return [
            pool.submit(partial(con_desabastecimiento, **cambios), t)
            for t in tareas
            if clave_desabastecimiento(t) not in hechos
        ]

    fut_j30 = lanzar(_tareas_cortes(), guardados)
    fut_tray = [pool.submit(partial(trayectoria, **cambios), t) for t in trayectorias]
    cortes = guardados | dict(f.result() for f in fut_j30)
    cortes |= dict(f.result() for f in lanzar(_tareas_peor(cortes), cortes))
    return [f.result() for f in fut_tray], cortes


def _comprobar_continua(filas):
    """Las trayectorias con cola horaria deben dar el margen y los déficits del registro de cobertura continua."""
    referencia = datos.load(continua.DESTINO, pointer="/casos")
    for clave, fila in filas.items():
        if any(fila[c] != referencia[clave][c] for c in ("margen_h", "deficit_liberadas")):
            raise ValueError(f"{clave} no coincide con {continua.DESTINO}")


def rehacer(*, solo_cortes=False):
    """Repite trayectorias y cortes en cobertura continua sobre ``DESTINO_CONTINUA``."""
    guardadas = datos.load(DESTINO_CONTINUA, pointer="/trayectorias") if solo_cortes else None
    faltan = [] if solo_cortes else _tareas_trayectorias()
    inicio = time.perf_counter()
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        res_tray, cortes = _simular(pool, faltan, {})
    if solo_cortes:
        return {**guardadas, "desabastecimiento": cortes}
    nuevas_filas = {k: fila for k, fila, _ in res_tray}
    nuevas_tray = {k: info for k, _, info in res_tray}
    _comprobar_continua(nuevas_filas)
    return {
        "procesos": ajuste.PROCESOS_MAX,
        "duracion_total_s": time.perf_counter() - inicio,
        "casos": nuevas_tray,
        "desabastecimiento": cortes,
    }


def _con_desplazamiento(cortes):
    return tuple((inicio, duracion, True) for inicio, duracion in cortes)


def margen_criterio(fines, takt, pausa_s, vaciado_h, cortes):
    """Margen del criterio con entradas desplazadas por los ``cortes`` ``(inicio_s, duración_s)``.

    Replica el desplazamiento del motor: primero los cortes y después la pausa de agosto.
    Empareja la entrada n-ésima con la salida n-ésima ordenada. Devuelve el margen por familia.
    """
    cortes, (inicio, fin) = _con_desplazamiento(cortes), pausa_s
    horas = {}
    for familia, liberaciones in fines.items():
        entradas = []
        for k in range(len(liberaciones)):
            t = ajuste.piloto.instante_con_cortes(k * takt, cortes)
            entradas.append(ajuste.horas_de_presencia(t + (fin - inicio if t >= inicio else 0.0), pausa_s, vaciado_h))
        salidas = [ajuste.horas_de_presencia(t, pausa_s, vaciado_h) for t in liberaciones]
        retrasos = sorted(s - e for s, e in zip(salidas, entradas, strict=True))
        cuantil = retrasos[math.ceil(ajuste.CUANTIL_PLAZO * len(retrasos)) - 1]
        horas[familia] = ajuste.HORAS - max(salidas[-1], entradas[-1] + cuantil)
    return horas


def margen_por_pieza(piezas, pausa_s, vaciado_h):
    """Margen del criterio con el retraso de flujo de cada pieza: su llegada y su fin reales.

    ``piezas`` da ``(identificador, llegada_s, fin_s)`` por familia. Devuelve el margen por familia.
    """
    horas = {}
    for familia, fichas in piezas.items():
        llegadas = [ajuste.horas_de_presencia(a, pausa_s, vaciado_h) for _, a, _ in fichas]
        salidas = [ajuste.horas_de_presencia(z, pausa_s, vaciado_h) for _, _, z in fichas]
        retrasos = sorted(s - e for s, e in zip(salidas, llegadas, strict=True))
        cuantil = retrasos[math.ceil(ajuste.CUANTIL_PLAZO * len(retrasos)) - 1]
        horas[familia] = ajuste.HORAS - max(max(salidas), max(llegadas) + cuantil)
    return horas


def clave_cortes(cortes):
    """Sufijo de un caso: ``_j30_36h`` por corte, unidos con ``+``; ``_sin_corte`` si no hay."""
    return "_" + "+".join(f"j{j}_{h}h" for j, h in cortes) if cortes else "_sin_corte"


def con_desabastecimiento(tarea, *diseno, **cambios):
    """Márgenes anuales si las tres familias dejan de admitir preformas en varios cortes sin recuperarlos."""
    reparto, semilla, bajas, jornadas_horas = tarea
    cortes = tuple((jornada * 24 * 3600.0, horas * 3600.0) for jornada, horas in jornadas_horas)
    suministro = dict.fromkeys(("CUL", "TAP", "CIG"), _con_desplazamiento(cortes)) if cortes else None
    correr, capturado = ajuste.piloto._correr, {}

    def espiar(entradas, *args, **kwargs):
        resultado = correr(entradas, *args, interrupcion_suministro=suministro, **kwargs)
        capturado.update(fines=resultado[1], takt=entradas[2], pausa=kwargs["pausa_calendario"])
        return resultado

    motor = ajuste.piloto.MotorPiloto
    ajuste.piloto._correr, ajuste.piloto.MotorPiloto = espiar, MotorConCola
    try:
        clave, fila = plazo.simular((reparto, semilla, bajas, False), *diseno, **cambios)
    finally:
        ajuste.piloto._correr, ajuste.piloto.MotorPiloto = correr, motor
    pausa, vaciado = capturado["pausa"], fila["vaciado_agosto_h"]
    pareado = margen_criterio(capturado["fines"], capturado["takt"], pausa, vaciado, cortes)
    por_pieza = margen_por_pieza(MotorConCola.ultimo._salidas_piezas, pausa, vaciado)
    return f"{clave}{clave_cortes(jornadas_horas)}", {
        "cortes": [list(c) for c in jornadas_horas],
        "horas_perdidas_h": sum(h for _, h in jornadas_horas),
        "margen_sobre_cierre_h": ajuste.HORAS - fila["h_liberacion_cupo"],
        "margen_criterio_h": min(pareado.values()),
        "margen_criterio_por_familia_h": pareado,
        "margen_por_pieza_h": min(por_pieza.values()),
        "margen_por_pieza_por_familia_h": por_pieza,
        "deficit_liberadas": fila["deficit_liberadas"],
    }


def resumir_cortes(desabastecimiento):
    """Intervalo del margen y cumplimiento de cupos por duración de corte, en los casos con bajas.

    Solo los casos con un corte; los de varios cortes se leen por su clave.
    """
    por_horas = {}
    for clave, caso in desabastecimiento.items():
        if len(caso["cortes"]) == 1:
            por_horas.setdefault(caso["cortes"][0][1], {})[clave] = caso
    resumen = {}
    for horas, casos in sorted(por_horas.items()):
        clave_crit, crit = min(casos.items(), key=lambda kv: kv[1]["margen_criterio_h"])
        clave_cierre, cierre = min(casos.items(), key=lambda kv: kv[1]["margen_sobre_cierre_h"])
        resumen[f"{horas}h"] = {
            "casos": len(casos),
            "margen_criterio_min_h": crit["margen_criterio_h"],
            "margen_criterio_max_h": max(v["margen_criterio_h"] for v in casos.values()),
            "caso_margen_criterio_min": clave_crit,
            "margen_sobre_cierre_min_h": cierre["margen_sobre_cierre_h"],
            "caso_margen_sobre_cierre_min": clave_cierre,
            "todas_liberan_cupos": all(
                not any(v["deficit_liberadas"].values()) for v in casos.values()
            ),
        }
    return resumen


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


def _retirada(debidos, devueltos, listos):
    """Vacíos que se lleva un camión: los que trae llenos y los pendientes, si ya están vacíos."""
    return max(0, min(CARGA_MAX, debidos - devueltos, int(listos) - devueltos))


def _pedido(nivel, posicion, carga_max):
    """Bastidores que se autorizan: lo que falta hasta ``nivel``, sin pasar de un camión."""
    return int(max(0, min(nivel - posicion, carga_max)))


def _descarga_extra(cantidad):
    """Minutos de descarga añadidos por los bastidores que pasan de ``CARGA_DES``."""
    return max(0, cantidad - CARGA_DES) / CARGA_DES * muelles.MANIP_IN_MIN


def balance(entregas, cola_h, nivel, aviso_h, *, inicial=None, carga_max=None):
    """Sigue los bastidores de una familia minuto a minuto durante el año productivo.

    Cada envío repone, hasta ``carga_max`` (``CARGA_MAX`` por omisión), lo que falta para que
    las existencias sin admitir más lo comprometido lleguen a ``nivel``. Un envío de más de
    ``CARGA_DES`` bastidores alarga su descarga en proporción a ``MANIP_IN_MIN``.
    """
    carga_max = CARGA_MAX if carga_max is None else carga_max
    n = len(cola_h) * 60
    inicial = nivel if inicial is None else inicial
    admitidos = (np.arange(n) / (60 * PIEZAS / diseno.CADENCIA)).astype(int) + 1
    espera = np.repeat(-(-np.asarray(cola_h) // PIEZAS), 60)
    citas = entregas[:, 0]
    pedido, cantidades = 0, []
    for t in (citas - aviso_h * 60).astype(int):
        posicion = inicial + pedido - (admitidos[t] if t >= 0 else 0)
        cantidades.append(_pedido(nivel, posicion, carga_max))
        pedido += cantidades[-1]
    cantidades = np.array(cantidades)
    descargas = entregas.sum(axis=1) + np.array([_descarga_extra(c) for c in cantidades])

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
        retirados.append(_retirada(debidos, devueltos, listos))
        devueltos += retirados[-1]
    llenos = inicial + acumular(descargas, cantidades) - admitidos + espera
    return {
        "liberados": inicial + acumular(descargas + LIBERACION_H * 60, cantidades) - admitidos,
        "llenos": llenos,
        "cantidades": cantidades,
        "descargas": descargas,
        "ocupados": llenos + vaciados - acumular(descargas[orden], retirados),
        "citas": citas,
        "vaciados": vaciados,
        "retirados": np.array(retirados)[np.argsort(orden)],
        "nivel": nivel,
        "inicial": inicial,
        "aviso_h": aviso_h,
        "carga_max": carga_max,
    }


def cancelar_entregas(entregas, cortes):
    """Quita las entregas cuya cita cae en un corte del proveedor ``(jornada, horas)``."""
    quedan = np.ones(len(entregas), dtype=bool)
    for jornada, horas in cortes:
        inicio = jornada * MIN_DIA
        quedan &= ~((entregas[:, 0] >= inicio) & (entregas[:, 0] < inicio + horas * 60))
    return entregas[quedan]


def _dias_hasta_recuperar(base, cancelado, fin_min):
    """Jornadas tras ``fin_min`` hasta que lo liberado vuelve, sin recaer, a la trayectoria sin corte."""
    pendiente = np.flatnonzero((base["liberados"] - cancelado["liberados"])[fin_min:] > TOLERANCIA_RECUPERACION)
    return int(pendiente[-1]) // MIN_DIA + 1 if len(pendiente) else 0


def visita_dos_puertas_min(escenario):
    """Minutos que una visita de camión ocupa un muelle de entrada: maniobras, preparación, descarga y cierre."""
    servicio = muelles.SETUP_MUELLE_MIN + muelles.MANIP_IN_MIN + muelles.CIERRE_MUELLE_MIN
    return servicio * escenario.factor_servicio + 2 * escenario.maniobra_media_min


def preparar_puertas(bases, escenario):
    """Camiones de las tres familias de una réplica en orden de llegada a las puertas de entrada.

    ``bases`` da el ``balance`` sin corte de cada familia. Cada camión llega a tiempo para terminar
    su descarga cuando la terminaba sin corte: maniobra, preparación y descarga antes de esa hora.
    """
    hasta_descarga = escenario.maniobra_media_min + escenario.factor_servicio * (
        muelles.SETUP_MUELLE_MIN + muelles.MANIP_IN_MIN
    )
    visita = visita_dos_puertas_min(escenario)
    camiones = []
    for f, b in enumerate(bases.values()):
        for cita, fin, cantidad, retirado in zip(
            b["citas"], b["descargas"], b["cantidades"], b["retirados"], strict=True
        ):
            extra = _descarga_extra(cantidad)
            camiones.append(
                (float(fin) - hasta_descarga - extra, float(fin), int(cantidad), f, hasta_descarga + extra,
                 visita + extra, float(cita), int(retirado))
            )
    camiones.sort()
    entregado, devuelto = [[0] * len(bases)], [[0] * len(bases)]
    for *_, cantidad, f, _lag, _occ, _cita, retirado in camiones:
        entregado.append(list(entregado[-1]))
        devuelto.append(list(devuelto[-1]))
        entregado[-1][f] += cantidad
        devuelto[-1][f] += retirado
    return {
        "citas": sorted((c[6], k) for k, c in enumerate(camiones)),
        # Resultado de cada tramo de citas ya cancelado, que muchos inicios y duraciones repiten.
        "canceladas": {},
        "familias": list(bases),
        "camiones": camiones,
        "llegadas": [c[0] for c in camiones],
        "entregado": entregado,
        "devuelto": devuelto,
        "vaciados": [b["vaciados"] for b in bases.values()],
        "inicial": [b["inicial"] for b in bases.values()],
        "nivel": [b["nivel"] for b in bases.values()],
        "aviso_min": next(iter(bases.values()))["aviso_h"] * 60,
        "carga_max": next(iter(bases.values()))["carga_max"],
        "minimo": [int(b["liberados"].min()) for b in bases.values()],
        "ocupados": int(sum(b["ocupados"] for b in bases.values()).max()),
        "n": len(next(iter(bases.values()))["liberados"]),
    }


def _admitidos(t):
    return int(t / (60 * PIEZAS / diseno.CADENCIA)) + 1


def recuperar(puertas, cortes, *, cancelar=False, visitas=None):
    """Recuperación de las tres familias tras los ``cortes`` ``(inicio_min, fin_min)`` sin camiones.

    Durante un corte no entra ningún camión en puerta, tampoco los que ya esperaban de otro corte.
    Con camiones retenidos, los que iban a llegar en un corte llegan juntos a su fin y esperan con
    las citas normales a una de las ``PUERTAS_IN`` puertas; cada visita la ocupa su duración entera
    y entra primero la familia con menos bastidores descargados sin admitir.
    Con ``cancelar`` se anulan las citas del corte y los pedidos siguientes reponen lo que
    falta. ``visitas`` recoge ``(llegada, entrada, fin_de_puerta, familia)``.
    """
    camiones, n = puertas["camiones"], puertas["n"]
    inicial, vaciados = puertas["inicial"], puertas["vaciados"]
    total, fin_cortes = len(camiones), cortes[-1][1]
    liberacion = LIBERACION_H * 60
    minimo = list(puertas["minimo"])
    ocupados_max, ultimo_retraso = puertas["ocupados"], 0.0

    def llegada(k):
        t = camiones[k][0]
        for desde, hasta in cortes:
            if desde <= t < hasta:
                t = hasta
        return t

    def entregar(f, fin, cantidad):
        nonlocal ocupados_max
        antes = inicial[f] + entregado[f] - _admitidos(min(math.ceil(fin + liberacion), n) - 1)
        minimo[f] = min(minimo[f], antes)
        entregado[f] += cantidad
        listos = vaciados[f][min(int(fin), n - 1)]
        devuelto[f] += _retirada(entregado[f], devuelto[f], listos)
        ocupado[f] = inicial[f] + entregado[f] - devuelto[f]
        ocupados_max = max(ocupados_max, sum(ocupado))

    if cancelar:
        anuladas = set()
        for desde, hasta in cortes:
            primero, ultimo = (bisect.bisect_left(puertas["citas"], (t,)) for t in (desde, hasta))
            anuladas.update(k for _, k in puertas["citas"][primero:ultimo])
        # Manda la cita: un camión retrasado sigue siendo de su corte aunque llegue después de otros.
        i, ultima = min(anuladas, default=total), max(anuladas, default=-1)
        entregado, devuelto = list(puertas["entregado"][i]), list(puertas["devuelto"][i])
        ocupado = [inicial[f] + entregado[f] - devuelto[f] for f in range(len(inicial))]
        pedido = list(entregado)
        agotado = bool(anuladas)
        for k in range(i, total):
            _, fin, base, f, _, _, cita, _ = camiones[k]
            if k in anuladas:
                continue
            aviso = cita - puertas["aviso_min"]
            posicion = inicial[f] + pedido[f] - (_admitidos(int(aviso)) if aviso >= 0 else 0)
            cantidad = _pedido(puertas["nivel"][f], posicion, puertas["carga_max"])
            pedido[f] += cantidad
            entregar(f, fin - _descarga_extra(base) + _descarga_extra(cantidad), cantidad)
            # Cuando lo pedido alcanza al plan sin corte, el resto del año ya no cambia.
            if k > ultima and pedido == puertas["entregado"][k + 1]:
                agotado = False
                break
    else:
        i = bisect.bisect_left(puertas["llegadas"], cortes[0][0])
        entregado, devuelto = list(puertas["entregado"][i]), list(puertas["devuelto"][i])
        ocupado = [inicial[f] + entregado[f] - devuelto[f] for f in range(len(inicial))]
        previos = [c[0] + c[5] for c in camiones[max(0, i - PUERTAS_IN) : i]]
        libres = sorted(previos + [0.0] * (PUERTAS_IN - len(previos)))
        espera, j = [], i
        while j < total or espera:
            t = max(libres[0], llegada(espera[0] if espera else j))
            for desde, hasta in cortes:
                if desde <= t < hasta:
                    t = hasta
            while j < total and llegada(j) <= t:
                espera.append(j)
                j += 1
            elegido = 0
            if len(espera) > 1:
                admitidos = _admitidos(t)
                elegido = min(
                    range(len(espera)),
                    key=lambda p: (inicial[camiones[espera[p]][3]] + entregado[camiones[espera[p]][3]] - admitidos, p),
                )
            k = espera.pop(elegido)
            _, _, cantidad, f, lag, ocupa, _, _ = camiones[k]
            fin = t + lag
            libres[0] = t + ocupa
            libres.sort()
            if visitas is not None:
                visitas.append((llegada(k), t, t + ocupa, puertas["familias"][f]))
            entregar(f, fin, cantidad)
            if espera:
                # Recuperación: mientras algún camión sigue esperando puerta.
                ultimo_retraso = max(ultimo_retraso, fin + liberacion - fin_cortes)
            if j < total and not espera and llegada(j) >= max(libres[-1], fin_cortes):
                break
        agotado = j >= total
    # Sin más entregas antes de acabar el año: cuenta lo que queda al cerrar.
    if agotado:
        for f in range(len(inicial)):
            if entregado[f] < puertas["entregado"][-1][f]:
                minimo[f] = min(minimo[f], inicial[f] + entregado[f] - _admitidos(n - 1))
    return {
        "liberados_min": minimo,
        "ocupados_max": ocupados_max,
        "recuperacion_h": ultimo_retraso / 60,
    }


def barrer(puertas, ventanas, **opciones):
    """Peor resultado de ``recuperar`` entre varias posiciones de los cortes."""
    peor = None
    for cortes in ventanas:
        if opciones.get("cancelar"):
            # Solo importa qué citas caen en cada corte.
            clave = tuple(bisect.bisect_left(puertas["citas"], (t,)) for corte in cortes for t in corte)
            if clave not in puertas["canceladas"]:
                puertas["canceladas"][clave] = recuperar(puertas, cortes, **opciones)
            r = puertas["canceladas"][clave]
        else:
            r = recuperar(puertas, cortes, **opciones)
        peor = r if peor is None else _peor(peor, r)
    return peor


def barrer_cortes(puertas, horas, *, tras=None, **opciones):
    """Cortes de ``horas`` empezando a cualquier hora entera del año.

    ``tras=(separacion_h, horas)`` añade un segundo corte tras el fin del primero.
    """
    cortes = [(0, horas * 60)]
    if tras is not None:
        desde = (horas + tras[0]) * 60
        cortes.append((desde, desde + tras[1] * 60))
    inicios = range(0, puertas["n"] - cortes[-1][1] + 1, 60)
    return barrer(puertas, ([(i + a, i + b) for a, b in cortes] for i in inicios), **opciones)


def barrer_citas(puertas, citas, **opciones):
    """``citas`` citas IN seguidas sin camión, empezando en cualquier cita del año."""
    horas = sorted(v.cita for v in muelles.citas_dia() if v.flujo == "IN")
    plantilla = [d * MIN_DIA + h for d in range(puertas["n"] // MIN_DIA) for h in horas]
    return barrer(
        puertas,
        ([(plantilla[i], plantilla[i + citas - 1] + 1)] for i in range(len(plantilla) - citas + 1)),
        **opciones,
    )


def barrer_jornadas(puertas, jornadas, **opciones):
    """``jornadas`` seguidas sin ningún camión de entrada, empezando cualquier día."""
    largo = jornadas * MIN_DIA
    inicios = range(0, puertas["n"] - largo + 1, MIN_DIA)
    return barrer(puertas, ([(i, i + largo)] for i in inicios), **opciones)


def _peor(a, b):
    return {
        "liberados_min": [min(x, y) for x, y in zip(a["liberados_min"], b["liberados_min"], strict=True)],
        **{k: max(a[k], b[k]) for k in ("ocupados_max", "recuperacion_h")},
    }


def _barrido_replica(escenario, entregas, cola, niveles):
    """Todos los barridos de una réplica de muelles, para repartirlos entre procesos."""
    puertas = preparar_puertas(
        {f: balance(entregas[f], cola[f], niveles[f], AVISO_H) for f in COLAS}, escenario
    )
    salida = {}
    for h in sorted(set(AUTONOMIA_H) | set(SIN_CAMIONES_H) | set(MARGEN_H)):
        salida["retenidos", h] = barrer_cortes(puertas, h)
        salida["canceladas", h] = barrer_cortes(puertas, h, cancelar=True)
    for j in JORNADAS_PERDIDAS:
        salida["jornadas_retenidos", j] = barrer_jornadas(puertas, j)
        salida["jornadas_canceladas", j] = barrer_jornadas(puertas, j, cancelar=True)
    for c in CITAS_PERDIDAS:
        salida["citas_canceladas", c] = barrer_citas(puertas, c, cancelar=True)
    if escenario.id == muelles.ESCENARIOS[-1].id:
        for sep in SEPARACIONES_RETENIDOS_H:
            salida["dos_cortes_24h", sep] = barrer_cortes(puertas, 24, tras=(sep, 24))
    return salida


def _tolerado(filas, valores):
    """Mayor valor hasta el que ninguno de los barridos deja una familia sin material."""
    ultimo = None
    for v in valores:
        if min(filas[v]["liberados_min"].values()) < 0:
            break
        ultimo = v
    return ultimo


def recuperacion_dos_puertas(descargas, cola, niveles, margen_h):
    """Horas sin camiones toleradas y admisión perdida con la trayectoria crítica en cada escenario.

    La admisión perdida es el peor déficit de bastidores liberados de cualquier familia en horas de
    línea; ``horas_equivalentes_margen`` es el primer corte en que iguala ``margen_h``.
    """
    horas_por_bastidor = PIEZAS / diseno.CADENCIA
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        futuros = {
            esc: [
                pool.submit(
                    _barrido_replica, esc, {f: descargas[esc.id, r, f] for f in COLAS}, cola, niveles
                )
                for r in range(REPLICAS)
            ]
            for esc in muelles.ESCENARIOS
        }
        pendientes = {f: esc for esc, lista in futuros.items() for f in lista}
        inicio = time.perf_counter()
        for hechas, futuro in enumerate(as_completed(pendientes), 1):
            futuro.result()
            print(
                f"réplica {hechas}/{len(pendientes)} ({pendientes[futuro].id}) a los "
                f"{(time.perf_counter() - inicio) / 60:.1f} min",
                flush=True,
            )
        salida = {}
        for esc, lista in futuros.items():
            replicas = [f.result() for f in lista]
            peor = {}
            for clave in replicas[0]:
                valor = replicas[0][clave]
                for otra in replicas[1:]:
                    valor = _peor(valor, otra[clave])
                peor[clave] = valor

            def fila(clave, peor=peor):
                r = peor[clave]
                minimos = dict(zip(COLAS, r["liberados_min"], strict=True))
                return {
                    "liberados_min": minimos,
                    "admision_perdida_h": max(0, -min(minimos.values())) * horas_por_bastidor,
                    **{k: r[k] for k in ("ocupados_max", "recuperacion_h")},
                }

            modos = {}
            for modo in ("retenidos", "canceladas"):
                filas = {h: fila((modo, h)) for m, h in peor if m == modo}
                modos[modo] = {
                    "autonomia_h": _tolerado(filas, AUTONOMIA_H),
                    "horas_equivalentes_margen": next(
                        (h for h in sorted(filas) if filas[h]["admision_perdida_h"] >= margen_h), None
                    ),
                    "sin_camiones": {f"{h}h": filas[h] for h in SIN_CAMIONES_H},
                    "barrido_liberados_min": {
                        f"{h}h": min(filas[h]["liberados_min"].values()) for h in sorted(filas)
                    },
                    "jornadas_sin_camiones": {
                        str(j): fila((f"jornadas_{modo}", j)) for j in JORNADAS_PERDIDAS
                    },
                }
            citas = {c: fila(("citas_canceladas", c)) for c in CITAS_PERDIDAS}
            modos["canceladas"]["citas_seguidas_toleradas"] = _tolerado(citas, CITAS_PERDIDAS)
            modos["canceladas"]["citas_liberados_min"] = {
                str(c): min(f["liberados_min"].values()) for c, f in citas.items()
            }
            visita = visita_dos_puertas_min(esc)
            salida[esc.id] = {
                "visita_muelle_min": visita,
                "ocupacion_puertas_citas": len([v for v in muelles.citas_dia() if v.flujo == "IN"])
                * visita / (PUERTAS_IN * MIN_DIA),
                **modos,
            }
            if ("dos_cortes_24h", SEPARACIONES_RETENIDOS_H[0]) in peor:
                salida[esc.id]["dos_cortes_24h_retenidos"] = {
                    f"{sep}h": fila(("dos_cortes_24h", sep)) for sep in SEPARACIONES_RETENIDOS_H
                }
    return {"puertas_entrada": PUERTAS_IN, "margen_semilla_critica_h": margen_h, "escenarios": salida}


def reserva_con_carga(descargas, colas, critica, niveles, carga, conjunto):
    """Reserva de ALM-ENT con ``carga`` bastidores por camión ante entregas canceladas, en S4."""
    estres = muelles.ESCENARIOS[-1]
    cola = colas[critica]
    bases = {
        f: [
            balance(descargas[estres.id, r, f], cola[f], niveles[f], AVISO_H, carga_max=carga)
            for r in range(REPLICAS)
        ]
        for f in COLAS
    }
    horas_por_bastidor = PIEZAS / diseno.CADENCIA
    canceladas = {}
    for horas, *segundo in CANCELACIONES:
        cortes = [(JORNADA_CANCELACION, horas)]
        if segundo:
            cortes.append((JORNADA_CANCELACION + segundo[0], segundo[1]))
        resultado = {f: {"liberados_min": [], "dias_recuperacion": [], "ocupados_max": []} for f in COLAS}
        conjunta = []
        for r in range(REPLICAS):
            familias = {}
            for f in COLAS:
                c = balance(cancelar_entregas(descargas[estres.id, r, f], cortes), cola[f], niveles[f], AVISO_H, carga_max=carga)
                familias[f] = c
                fin = int((cortes[-1][0] * MIN_DIA) + cortes[-1][1] * 60)
                resultado[f]["liberados_min"].append(int(c["liberados"].min()))
                resultado[f]["dias_recuperacion"].append(_dias_hasta_recuperar(bases[f][r], c, fin))
                resultado[f]["ocupados_max"].append(int(c["ocupados"].max()))
            conjunta.append(int(sum(c["ocupados"] for c in familias.values()).max()))
        clave = f"{horas}h" + (f"+{segundo[1]}h_inicios_a_{segundo[0]}d" if segundo else "")
        canceladas[clave] = {
            f: {
                "liberados_min": min(v["liberados_min"]),
                "horas_admision_perdidas": max(0, -min(v["liberados_min"])) * horas_por_bastidor,
                "dias_recuperacion_max": max(v["dias_recuperacion"]),
                "ocupados_max": max(v["ocupados_max"]),
            }
            for f, v in resultado.items()
        } | {"ocupados_max_conjunto": max(conjunta)}
    return {
        "visita_muelle_min": visita_dos_puertas_min(estres),
        "plan_ocupados_max_conjunto": max(
            conjunto(cola_k, AVISO_H, carga)["ocupados_max_conjunto"] for cola_k in colas.values()
        ),
        "entregas_canceladas": canceladas,
    }


def analizar(trayectorias, origen=plazo.DESTINO):
    """Cruza las colas anuales con los muelles y barre el plazo de reposición."""
    reserva = datos.load(origen, pointer="/reserva_culata")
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
    huecos = datos.load(origen, pointer="/alm_ent/huecos_netos") - sum(
        n for c, n in corrientes.items() if c.startswith("vacios_terminado")
    )
    descargas = retrasos_descarga()
    colas = {
        k: {f: [int(x) for x in serie.split()] for f, serie in c["cola_horaria_piezas"].items()}
        for k, c in trayectorias["casos"].items()
    }

    def conjunto(cola, aviso_h, carga_max=None):
        """Extremos de las tres familias a la vez en todas las réplicas de muelles."""
        filas = []
        for esc in muelles.ESCENARIOS:
            for r in range(REPLICAS):
                familias = {
                    f: balance(descargas[esc.id, r, f], cola[f], niveles[f], aviso_h, carga_max=carga_max)
                    for f in COLAS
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
    rearranque = {}
    for f in COLAS:
        entregas = [descargas[estres, r, f] for r in range(REPLICAS)]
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
        "recuperacion_dos_puertas": recuperacion_dos_puertas(
            descargas, colas[critica], niveles, datos.load(PLAZO_59, pointer="/bloque_a_nominal_59/margen_critico_h")
        ),
        "por_carga_camion": {
            str(carga): reserva_con_carga(descargas, colas, critica, niveles, carga, conjunto)
            for carga in (CARGA_DES, CARGA_MAX)
        },
        "margen_por_corte": resumir_cortes(trayectorias.get("desabastecimiento", {})),
        "rearranque_con_proteccion": rearranque,
        "existencias_al_parar_en_agosto": existencias_al_parar,
        "trayectorias": trayectorias,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--rehacer", action="store_true")
    grupo.add_argument("--cortes", action="store_true")
    parser.add_argument(
        "--continua",
        action="store_true",
        help="alias compatible; el régimen vigente opera siempre en cobertura continua",
    )
    args = parser.parse_args()
    if args.rehacer or args.cortes or args.continua:
        trayectorias = rehacer(solo_cortes=args.cortes and not args.continua)
    else:
        trayectorias = datos.load(DESTINO_CONTINUA, pointer="/trayectorias")
    datos.save(DESTINO_CONTINUA, analizar(trayectorias, continua.DESTINO), ensure_ascii=False)
