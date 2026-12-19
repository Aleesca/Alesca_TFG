"""Balance de bastidores de preforma en ALM-ENT con citas, muelles y cola real.

Cruza las colas horarias de las trayectorias anuales con las entregas del DES de
muelles y la liberación de calidad. Con ``--rehacer`` repite trayectorias y cortes;
con ``--cortes``, solo los cortes de suministro; con ``--completar``, simula solo
las trayectorias y cortes ausentes en una misma tanda de procesos y actualiza
``plazo-reparto-u45.json`` y ``reposicion-u45.json`` sin repetir años base.
Con ``--continua`` rehace todo con cobertura continua de pausas, comprueba las
trayectorias contra ``plazo-cobertura-continua-u45.json`` y escribe
``reposicion-cobertura-continua-u45.json``; los registros de oleadas no se tocan.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_reposicion_u45.py
"""

import argparse
import math
import time
from functools import partial
from concurrent.futures import ProcessPoolExecutor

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
# Tras un corte, cada familia descarga un camión retenido cada 3 h además de sus citas:
# 8 retenidos y 5 citados por cada 8 h caben en dos puertas con unos 70 min por visita.
PASO_RETENIDOS_MIN = 180
PRIMERA_DESCARGA_MIN = 60
# Una recuperación termina cuando la diferencia con la trayectoria sin corte no supera estos bastidores.
TOLERANCIA_RECUPERACION = 2
# Cortes de admisión sin recuperar para contrastar el margen de plazo, siempre con bajas.
# La pausa de agosto empieza tras 145 jornadas productivas; ningún corte la cruza.
CORTE_PLAZO = ((30, 36),)
# Solo en la combinación con menor margen: el mismo corte en j200 y dos de 25 h (48 h sin camiones cada uno).
CORTES_PEOR = (((200, 36),), ((30, 25), (200, 25)))
CORTES_H = range(20, 29)
# Horas sin camiones cuya admisión perdida se publica con la trayectoria crítica en S4.
SIN_CAMIONES_H = (36, 48, 60)
# Reserva de ALM-ENT: entregas canceladas por el proveedor y cortes de camiones repetidos.
# Cada caso da las horas del primer corte y, si hay segundo, las jornadas entre inicios y sus horas.
JORNADA_CANCELACION = 60
CANCELACIONES = ((12,), (24,), (24, 10, 24), (24, 30, 24), (24, 90, 24))
SEPARACIONES_RETENIDOS_H = (12, 24, 48)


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


def rehacer(*, solo_cortes=False, completar=False, cobertura_continua=False):
    """Repite trayectorias y cortes; con ``completar``, solo añade lo pendiente."""
    guardadas = datos.load(DESTINO, pointer="/trayectorias") if completar or solo_cortes else None
    faltan = _tareas_trayectorias()
    if completar:
        faltan = [t for t in faltan if plazo.clave_caso(*t[:3]) not in guardadas["casos"]]
    elif solo_cortes:
        faltan = []
    inicio = time.perf_counter()
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        res_tray, cortes = _simular(
            pool, faltan, guardadas["desabastecimiento"] if completar else {}, cobertura_continua=cobertura_continua
        )
    nuevas_filas = {k: fila for k, fila, _ in res_tray}
    nuevas_tray = {k: info for k, _, info in res_tray}
    if completar:
        if nuevas_filas:
            plazo.guardar(datos.load(plazo.DESTINO, pointer="/casos"), nuevas_filas)
        return {**guardadas, "casos": {**guardadas["casos"], **nuevas_tray}, "desabastecimiento": cortes}
    if solo_cortes:
        return {**guardadas, "desabastecimiento": cortes}
    if cobertura_continua:
        _comprobar_continua(nuevas_filas)
    else:
        plazo.guardar({}, nuevas_filas)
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
        cantidades.append(int(np.clip(nivel - posicion, 0, carga_max)))
        pedido += cantidades[-1]
    cantidades = np.array(cantidades)
    descargas = entregas.sum(axis=1) + np.maximum(0, cantidades - CARGA_DES) / CARGA_DES * muelles.MANIP_IN_MIN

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
        retirados.append(max(0, min(CARGA_MAX, debidos - devueltos, int(listos) - devueltos)))
        devueltos += retirados[-1]
    llenos = inicial + acumular(descargas, cantidades) - admitidos + espera
    return {
        "liberados": inicial + acumular(descargas + LIBERACION_H * 60, cantidades) - admitidos,
        "llenos": llenos,
        "cantidades": cantidades,
        "descargas": descargas,
        "ocupados": llenos + vaciados - acumular(descargas[orden], retirados),
    }


def liberados_con_corte(base, horas, *, tras=None, primera_min=PRIMERA_DESCARGA_MIN):
    """Mínimo liberado si las descargas se detienen ``horas``, empezando a cualquier hora entera del año.

    ``tras=(separacion_h, horas)`` añade un segundo corte, ``separacion_h`` después del fin del primero.
    Los envíos autorizados no cambian: solo se retrasa la liberación de los retenidos, que
    descargan uno cada ``PASO_RETENIDOS_MIN``, el primero ``primera_min`` tras el corte. Los retenidos
    por el primer corte que caen en el segundo se vuelven a retener.
    """
    cortes = [(0, horas)] if tras is None else [(0, horas), (horas + tras[0], tras[1])]
    orden = np.argsort(base["descargas"])
    descargas, cantidades = base["descargas"][orden], base["cantidades"][orden]
    liberados = base["liberados"]
    n, minimo = len(liberados), int(liberados.min())
    largo = (cortes[-1][0] + cortes[-1][1]) * 60
    for inicio in range(0, n - largo + 1, 60):
        elegidos = slice(*np.searchsorted(descargas, (inicio, inicio + largo)))
        antes, retirados = descargas[elegidos], cantidades[elegidos]
        if not len(antes):
            continue
        despues = antes.copy()
        for desde, duracion in cortes:
            ini_c, fin_c = inicio + desde * 60, inicio + (desde + duracion) * 60
            retenidos = np.flatnonzero((despues >= ini_c) & (despues < fin_c))
            retenidos = retenidos[np.argsort(despues[retenidos], kind="stable")]
            despues[retenidos] = fin_c + primera_min + PASO_RETENIDOS_MIN * np.arange(len(retenidos))
        # Lo liberado solo baja entre reposiciones: basta mirar justo antes de cada una.
        fin = int(np.ceil(despues.max() + LIBERACION_H * 60)) + 1
        tramo = liberados[inicio : min(n, fin)].copy()
        cambio = np.zeros(len(tramo) + 1, dtype=int)
        for instantes, signo in ((antes, -1), (np.maximum(despues, antes), 1)):
            posicion = np.clip(np.ceil(instantes + LIBERACION_H * 60).astype(int) - inicio, 0, len(tramo))
            np.add.at(cambio, posicion, signo * retirados)
        minimo = min(minimo, int((tramo + np.cumsum(cambio)[: len(tramo)]).min()))
    return minimo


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


def _autonomia(bases, **opciones):
    """Mayor corte en horas sin rotura en ninguna familia y mínimo liberado de cada una hasta que se rompe."""
    minimos, autonomia = {}, None
    for horas in CORTES_H:
        minimos[str(horas)] = {f: min(liberados_con_corte(b, horas, **opciones) for b in bases[f]) for f in bases}
        if min(minimos[str(horas)].values()) < 0:
            break
        autonomia = horas
    return {"autonomia_h": autonomia, "liberados_min": minimos}


def reserva_con_carga(descargas, colas, critica, niveles, carga, conjunto):
    """Reserva de ALM-ENT con ``carga`` bastidores por camión como máximo, con las 24 réplicas de S4.

    Camiones retenidos (autonomía, dos cortes seguidos) y entregas canceladas por el proveedor.
    """
    estres = muelles.ESCENARIOS[-1]
    cola = colas[critica]
    bases = {
        f: [
            balance(descargas[estres.id, r, f], cola[f], niveles[f], AVISO_H, carga_max=carga)
            for r in range(REPLICAS)
        ]
        for f in COLAS
    }
    visita = visita_dos_puertas_min(estres)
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
        "visita_muelle_min": visita,
        "plan_ocupados_max_conjunto": max(
            conjunto(cola_k, AVISO_H, carga)["ocupados_max_conjunto"] for cola_k in colas.values()
        ),
        "puertas_libres": _autonomia(bases),
        "puertas_compartidas": _autonomia(bases, primera_min=PRIMERA_DESCARGA_MIN + visita),
        "dos_cortes_24h_retenidos_liberados_min": {
            f"{sep}h": {
                f: min(liberados_con_corte(b, 24, tras=(sep, 24)) for b in bases[f]) for f in COLAS
            }
            for sep in SEPARACIONES_RETENIDOS_H
        },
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
    cortes, rearranque, sin_camiones = {}, {}, {str(h): {} for h in SIN_CAMIONES_H}
    primera_min = PRIMERA_DESCARGA_MIN + visita_dos_puertas_min(muelles.ESCENARIOS[-1])
    horas_por_bastidor = PIEZAS / diseno.CADENCIA
    for f in COLAS:
        entregas = [descargas[estres, r, f] for r in range(REPLICAS)]
        bases = [balance(e, colas[critica][f], niveles[f], AVISO_H) for e in entregas]
        cortes[f] = {
            str(h): min(liberados_con_corte(b, h) for b in bases)
            for h in CORTES_H
        }
        for h in SIN_CAMIONES_H:
            retenidos = min(liberados_con_corte(b, h, primera_min=primera_min) for b in bases)
            canceladas = min(
                int(balance(cancelar_entregas(e, [(j, h)]), colas[critica][f], niveles[f], AVISO_H)["liberados"].min())
                for e in entregas
                for j in (CORTE_PLAZO[0][0], JORNADA_CANCELACION, CORTES_PEOR[0][0][0])
            )
            sin_camiones[str(h)][f] = {
                "retenidos_puertas_compartidas_h": max(0, -retenidos) * horas_por_bastidor,
                "entregas_canceladas_h": max(0, -canceladas) * horas_por_bastidor,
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
        "admision_perdida_sin_camiones_h": sin_camiones,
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
    grupo.add_argument(
        "--completar",
        action="store_true",
        help="simula solo las trayectorias y cortes ausentes y actualiza plazo y reposición",
    )
    parser.add_argument("--continua", action="store_true", help="rehace todo con cobertura continua de pausas")
    args = parser.parse_args()
    if args.continua:
        if args.cortes or args.completar:
            parser.error("--continua rehace trayectorias y cortes: no se combina con --cortes ni --completar")
        trayectorias = rehacer(cobertura_continua=True)
        datos.save(DESTINO_CONTINUA, analizar(trayectorias, continua.DESTINO), ensure_ascii=False)
    elif args.completar:
        # Solo añade los casos: el resto del análisis se rehace sin flags.
        guardado = datos.load(DESTINO)
        guardado["trayectorias"] = rehacer(completar=True)
        guardado["margen_por_corte"] = resumir_cortes(guardado["trayectorias"]["desabastecimiento"])
        datos.save(DESTINO, guardado, ensure_ascii=False)
    else:
        if args.rehacer or args.cortes:
            trayectorias = rehacer(solo_cortes=args.cortes)
        else:
            trayectorias = datos.load(DESTINO, pointer="/trayectorias")
        datos.save(DESTINO, analizar(trayectorias), ensure_ascii=False)
