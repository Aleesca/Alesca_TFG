"""Balance de bastidores de preforma en ALM-ENT con citas, muelles y cola real.

Cruza las colas horarias de las trayectorias anuales en cobertura continua con las
entregas del DES de muelles y la liberación de calidad, comprobando cada año contra
``plazo-cobertura-continua-u45.json`` y publicando en
``reposicion-consumo-real-u45.json``. Con ``--rehacer`` repite trayectorias y
cortes; con ``--cortes``, solo los cortes de suministro. ``--criticas`` repite el balance con las
colas mayores de ``cierre-limitaciones-u45.json`` y con los respaldos de ``OP-20`` y ``TAP-03``,
en ``reposicion-colas-criticas-u45.json``. Los registros anteriores
``reposicion-u45.json`` (oleadas) y ``reposicion-cobertura-continua-u45.json`` (pedido al
takt, sin contar la cola) quedan congelados y no se escriben.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_reposicion_u45.py
"""

import argparse
import bisect
import math
import time
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste
import dimensionar_muelles_des_u45 as muelles
import reparto_u45 as diseno
import replantear_op_in_u45 as op_in
import validar_plazo_cobertura_continua_u45 as continua
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/reposicion-consumo-real-u45.json"
DESTINO_CRITICAS = "data/fabricacion/resultados/reposicion-colas-criticas-u45.json"
CIERRE = "data/fabricacion/resultados/cierre-limitaciones-u45.json"
# Tramo ALM-ENT -> primera máquina de cada familia en el piloto.
COLAS = {"culata": ("CUL", 1, 1), "tapa": ("TAP", 1, 1), "cigüeñal": ("CIG", 1, 1)}
# La entrada de TAP-01 no tiene plazas en el modelo: lo que espera ante ella sigue en ALM-ENT.
ESPERA_EN_MAQUINA = {("TAP", 1, 1): "centro_tapa"}
MIN_DIA = muelles.JORNADA_MIN
REPLICAS = muelles.REPLICAS_BASE
PIEZAS = plazo.espacio()["piezas_por_bastidor"]
# Una capa completa del semirremolque, también para los vacíos que se lleva.
CARGA_MAX = 26
# Bastidores por camión a los que corresponden los tiempos de cita del DES de muelles.
CARGA_DES = muelles.BASTIDORES_CITA
# Plazo supuesto entre autorizar un envío y su cita, y entre descargarlo y liberarlo.
AVISO_H = 8
LIBERACION_H = 4
PUERTAS_IN = 2
# Tras un corte, OP-IN se vacía al ritmo de todas las citas normales completas: por encima se satura la
# retráctil de ALM-ENT (salvaguardas-retractiles-u45.json). Un camión entra cuando cabe entero en el suelo.
RITMO_TRAS_CORTE_DIA = CARGA_MAX * sum(v.flujo == "IN" for v in muelles.citas_dia())
POSICIONES_LLENOS = op_in.replanteo()["posiciones_llenos"]
# Una recuperación termina cuando la diferencia con la trayectoria sin corte no supera estos bastidores.
TOLERANCIA_RECUPERACION = 2
# Cortes de admisión sin recuperar para contrastar el margen de plazo, siempre con bajas.
# La pausa de agosto empieza tras 145 jornadas productivas; ningún corte la cruza.
CORTE_PLAZO = ((30, 36),)
# Solo en la combinación con menor margen: el mismo corte en j200 y dos de 25 h (48 h sin camiones cada uno).
CORTES_PEOR = (((200, 36),), ((30, 25), (200, 25)))
# Horas sin camiones entre las que se busca la rotura; empieza por debajo de cualquiera para no recortar la autonomía.
HORAS_CORTE = range(10, 73)
HORAS_PUBLICADAS = (24, 36, 48, 60)
# Reserva de ALM-ENT: entregas canceladas por el proveedor y cortes de camiones repetidos.
# Cada caso da las horas del primer corte y, si hay segundo, las jornadas entre inicios y sus horas.
JORNADA_CANCELACION = 60
CANCELACIONES = ((12,), (24,), (24, 10, 24), (24, 30, 24), (24, 90, 24))
SEPARACIONES_RETENIDOS_H = (12, 24, 48)
# Paradas (h) de las máquinas únicas OP-20 y TAP-03 con las que se comprueba el espacio de ALM-ENT.
AVERIAS_H = (24, 48)
# Horas hasta que trabaja el respaldo: OP-20-RES o el lavado de tapa en CUL-03. Es un requisito.
CAMBIO_RESPALDO_H = 8
PLAZO_59 = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"
RUTA_CIG = "results/fabricacion/ruta-tiempos-ciguenal.json"
ESTRES = muelles.ESCENARIOS[-1]


class MotorConCola(ajuste.piloto.MotorPiloto):
    """Registra el máximo horario de piezas en espera en ALM-ENT, sin alterar el flujo."""

    ultimo = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cola_hora = {clave: {} for clave in COLAS.values()}
        MotorConCola.ultimo = self

    def _en_espera(self, clave):
        maquina = ESPERA_EN_MAQUINA.get(clave)
        return len(self.colas[clave]) + (self.recursos[maquina].esperando() if maquina else 0)

    def _anotar(self, clave, antes):
        if clave in self.cola_hora:
            # El valor anterior cubre también las horas sin cambios desde el último registro.
            registro, hora = self.cola_hora[clave], int(self.ahora // 3600)
            for h in range(max(registro, default=hora) + 1, hora + 1):
                registro[h] = antes
            registro[hora] = max(registro.get(hora, 0), antes, self._en_espera(clave))

    def _encolar_tramo(self, clave, identificador, instante):
        antes = self._en_espera(clave)
        super()._encolar_tramo(clave, identificador, instante)
        self._anotar(clave, antes)

    def _despachar(self, clave, carga):
        antes = self._en_espera(clave)
        super()._despachar(clave, carga)
        self._anotar(clave, antes)

    def _encolar(self, recurso, piezas_ciclo, familia, identificador, paso, lista_desde):
        clave = (familia, paso, 1)
        anotar = ESPERA_EN_MAQUINA.get(clave) == recurso.nombre
        antes = self._en_espera(clave) if anotar else 0
        super()._encolar(recurso, piezas_ciclo, familia, identificador, paso, lista_desde)
        if anotar:
            self._anotar(clave, antes)

    def _arrancar(self, nombre):
        claves = [c for c, maquina in ESPERA_EN_MAQUINA.items() if maquina == nombre]
        antes = [self._en_espera(c) for c in claves]
        super()._arrancar(nombre)
        for clave, n in zip(claves, antes, strict=True):
            self._anotar(clave, n)


def cola_horaria(motor):
    """Serie horaria productiva de piezas en espera en ALM-ENT por familia, como texto."""
    ci, re = (int(s / 3600) for s in ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"])
    colas = {}
    for familia, tramo in COLAS.items():
        serie = [0] * int(ajuste.HORAS)
        for h, piezas in motor.cola_hora[tramo].items():
            # El vaciado de agosto se suma a la última hora productiva previa.
            h = h if h < ci else max(ci - 1, h - (re - ci))
            if h < len(serie):
                serie[h] = max(serie[h], piezas)
        # Texto único por serie: como lista ocuparía una fila del almacén por hora.
        colas[familia] = " ".join(map(str, serie))
    return colas


def trayectoria(tarea, **cambios):
    """Simula una trayectoria una vez y devuelve su fila de plazo y su cola horaria."""
    motor = ajuste.piloto.MotorPiloto
    ajuste.piloto.MotorPiloto = MotorConCola
    inicio = time.perf_counter()
    try:
        clave, fila = plazo.simular(tarea, **cambios)
    finally:
        ajuste.piloto.MotorPiloto = motor
    colas = cola_horaria(MotorConCola.ultimo)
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
    """Repite trayectorias y cortes en cobertura continua sobre ``DESTINO``."""
    guardadas = datos.load(DESTINO, pointer="/trayectorias") if solo_cortes else None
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


def retrasos_descarga(ids=None):
    """Minutos entre la cita y el fin de descarga de cada entrega, del DES de muelles 2+2.

    ``ids`` limita los escenarios que se simulan, sin cambiar las semillas de ninguno.
    """
    carga = muelles.leer_entradas_repositorio()["carga_residual_agv"]
    dias = muelles.DIAS_WARMUP + muelles.DIAS_MEDICION
    hijos = np.random.SeedSequence(muelles.SEMILLA).spawn(len(muelles.ESCENARIOS))
    # Los llenos salen primero; el resto de la cita es la carga de vacíos.
    descarga = muelles.DESCARGA_IN_MIN / muelles.MANIP_MIN["IN"]
    salida = {}
    for esc, hijo in zip(muelles.ESCENARIOS, hijos, strict=True):
        if ids is not None and esc.id not in ids:
            continue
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
                carga_out_por_camion_min=carga["s01_s02_min_por_lote_camion_out"],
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
                    (c.cita_min - muelles.DIAS_WARMUP * MIN_DIA, c.inicio_manip_min + descarga * c.t_manip - c.cita_min)
                    for c in camiones
                    if c.flujo == "IN" and c.familia == familia and not c.es_sin_cita
                    and c.cita_min >= muelles.DIAS_WARMUP * MIN_DIA
                )
                salida[esc.id, replica, familia] = np.array(entregas)
    return salida


def _pedido(nivel, posicion, carga_max):
    """Bastidores que se autorizan: lo que falta hasta ``nivel``, sin pasar de un camión."""
    return int(max(0, min(nivel - posicion, carga_max)))


def _descarga_extra(cantidad, minutos=muelles.DESCARGA_IN_MIN):
    """Parte de ``minutos`` (por omisión, la descarga) que añaden los bastidores que pasan de ``CARGA_DES``.

    Se toma siempre el ritmo de servicio de ``ESTRES``, el más lento.
    """
    return max(0, cantidad - CARGA_DES) / CARGA_DES * minutos * ESTRES.factor_servicio


def balance(entregas, cola_h, nivel, aviso_h, *, inicial=None, carga_max=None, contar_cola=True, adelantar_vacios=False):
    """Sigue los bastidores de una familia minuto a minuto durante el año productivo.

    Cada envío repone, hasta ``carga_max`` (``CARGA_MAX`` por omisión), lo que falta para que
    las existencias sin admitir más lo comprometido lleguen a ``nivel``. Un envío de más de
    ``CARGA_DES`` bastidores alarga su descarga en proporción a ``DESCARGA_IN_MIN``.

    Se repone el consumo real: lo admitido que aún espera en ALM-ENT sigue contando como
    existencia. Sin ``contar_cola`` se pide al ritmo de admisión y una cola larga se suma a
    ``nivel``, como ocurre con los envíos que ya son firmes durante una avería.

    Cada camión se lleva los vacíos listos sin pasar de los llenos entregados; con ``adelantar_vacios``,
    todos los listos que caben.
    """
    carga_max = CARGA_MAX if carga_max is None else carga_max
    n = len(cola_h) * 60
    inicial = nivel if inicial is None else inicial
    admitidos = (np.arange(n) / (60 * PIEZAS / diseno.CADENCIA)).astype(int) + 1
    espera = np.repeat(-(-np.asarray(cola_h) // PIEZAS), 60)
    vaciados = admitidos - espera
    consumidos = vaciados if contar_cola else admitidos
    citas = entregas[:, 0]
    pedido, cantidades = 0, []
    for t in (citas - aviso_h * 60).astype(int):
        posicion = inicial + pedido - (consumidos[t] if t >= 0 else 0)
        cantidades.append(_pedido(nivel, posicion, carga_max))
        pedido += cantidades[-1]
    cantidades = np.array(cantidades)
    descargas = entregas.sum(axis=1) + np.array([_descarga_extra(c) for c in cantidades])

    def acumular(instantes, valores):
        serie = np.zeros(n + 1, dtype=int)
        np.add.at(serie, np.clip(np.ceil(instantes), 0, n).astype(int), valores)
        return np.cumsum(serie)[:n]

    devueltos, debidos, retirados = 0, 0, []
    orden = np.argsort(descargas, kind="stable")
    for i in orden:
        debidos += cantidades[i]
        listos = vaciados[int(descargas[i])] if descargas[i] < n else 0
        tope = CARGA_MAX if adelantar_vacios else min(CARGA_MAX, debidos - devueltos)
        retirados.append(max(0, min(tope, int(listos) - devueltos)))
        devueltos += retirados[-1]
    llenos = inicial + acumular(descargas, cantidades) - vaciados
    vacios = vaciados - acumular(descargas[orden], retirados)
    return {
        "liberados": inicial + acumular(descargas + LIBERACION_H * 60, cantidades) - consumidos,
        "consumidos": consumidos,
        "llenos": llenos,
        "cantidades": cantidades,
        "descargas": descargas,
        "vacios": vacios,
        "ocupados": llenos + vacios,
        "citas": citas,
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
    """Minutos que una visita de camión ocupa un muelle de entrada: maniobras, preparación, descarga, carga de vacíos y cierre."""
    servicio = muelles.SETUP_MUELLE_MIN + muelles.MANIP_MIN["IN"] + muelles.CIERRE_MUELLE_MIN
    return servicio * escenario.factor_servicio + 2 * escenario.maniobra_media_min


def preparar_puertas(bases, niveles, escenario=ESTRES):
    """Camiones de las tres familias de una réplica en orden de llegada a las puertas de entrada.

    ``bases`` da el ``balance`` sin corte de cada familia, que arranca en su nivel. Cada camión
    llega a tiempo para terminar su descarga cuando la terminaba sin corte.
    """
    hasta_descarga = escenario.maniobra_media_min + escenario.factor_servicio * (
        muelles.SETUP_MUELLE_MIN + muelles.DESCARGA_IN_MIN
    )
    visita = visita_dos_puertas_min(escenario)
    camiones = []
    for f, b in enumerate(bases.values()):
        for cita, fin, cantidad in zip(b["citas"], b["descargas"], b["cantidades"], strict=True):
            extra = _descarga_extra(cantidad)
            camiones.append(
                (float(fin) - hasta_descarga - extra, float(fin), int(cantidad), f, hasta_descarga + extra,
                 visita + _descarga_extra(cantidad, muelles.MANIP_MIN["IN"]), float(cita))
            )
    camiones.sort()
    # Bastidores descargados de cada familia antes de cada camión.
    entregado = [[0] * len(bases)]
    for _, _, cantidad, f, *_ in camiones:
        entregado.append(list(entregado[-1]))
        entregado[-1][f] += cantidad
    return {
        "camiones": camiones,
        "llegadas": [c[0] for c in camiones],
        "citas": sorted((c[6], k) for k, c in enumerate(camiones)),
        "entregado": entregado,
        "nivel": [niveles[f] for f in bases],
        "minimo": [int(b["liberados"].min()) for b in bases.values()],
        "consumidos": [b["consumidos"].tolist() for b in bases.values()],
        "n": len(next(iter(bases.values()))["liberados"]),
    }


def _liberados(puertas, f, entregado, fin):
    """Bastidores liberados de la familia justo antes de liberar una descarga que acaba en ``fin``."""
    minuto = min(math.ceil(fin + LIBERACION_H * 60), puertas["n"]) - 1
    return puertas["nivel"][f] + entregado - puertas["consumidos"][f][minuto]


def visitas_retenidos(puertas, cortes):
    """Visitas a las puertas de entrada con camiones retenidos por los ``cortes`` ``(inicio_min, fin_min)``.

    Los que iban a llegar en un corte llegan juntos a su fin y esperan con las citas normales a una
    de las ``PUERTAS_IN`` puertas; durante un corte no entra ninguno, cada visita ocupa la puerta su
    duración entera y entra primero la familia con menos bastidores descargados sin consumir. Un camión
    espera a que un viaje completo quepa en ``POSICIONES_LLENOS``, que se vacían a ``RITMO_TRAS_CORTE_DIA``. Da
    ``(llegada, entrada, camion, descargado_antes, quedan_esperando)`` hasta que no queda cola.
    """
    camiones, total = puertas["camiones"], len(puertas["camiones"])

    def sin_corte(t):
        for desde, hasta in cortes:
            if desde <= t < hasta:
                t = hasta
        return t

    def llegada(k):
        return sin_corte(camiones[k][0])

    i = bisect.bisect_left(puertas["llegadas"], cortes[0][0])
    entregado = list(puertas["entregado"][i])
    previos = [c[0] + c[5] for c in camiones[max(0, i - PUERTAS_IN) : i]]
    libres = sorted(previos + [0.0] * (PUERTAS_IN - len(previos)))
    por_bastidor = MIN_DIA / RITMO_TRAS_CORTE_DIA
    margen = (POSICIONES_LLENOS - CARGA_MAX) * por_bastidor
    # ``suelo_vacio``: minuto en que OP-IN quedaría sin llenos.
    espera, j, suelo_vacio = [], i, 0.0
    while j < total or espera:
        t = sin_corte(max(libres[0], suelo_vacio - margen, llegada(espera[0] if espera else j)))
        while j < total and llegada(j) <= t:
            espera.append(j)
            j += 1
        elegido = 0
        if len(espera) > 1:
            minuto = min(int(t), puertas["n"] - 1)
            existencias = [
                n + e - c[minuto] for n, e, c in zip(puertas["nivel"], entregado, puertas["consumidos"], strict=True)
            ]
            elegido = min(range(len(espera)), key=[existencias[camiones[k][3]] for k in espera].__getitem__)
        k = espera.pop(elegido)
        _, _, cantidad, f, _, ocupa, _ = camiones[k]
        libres[0] = t + ocupa
        suelo_vacio = max(suelo_vacio, t) + cantidad * por_bastidor
        libres.sort()
        yield llegada(k), t, camiones[k], entregado[f], bool(espera)
        entregado[f] += cantidad
        if j < total and not espera and llegada(j) >= max(libres[-1], cortes[-1][1]):
            return


def retener(puertas, cortes):
    """Mínimo liberado por familia y horas tras el último corte hasta absorber la cola de camiones."""
    minimo, ultimo_retraso = list(puertas["minimo"]), 0.0
    descargado, visitas = {}, []
    for _, entrada, camion, antes, quedan in visitas_retenidos(puertas, cortes):
        descargado.setdefault(camion[3], antes)
        visitas.append((entrada + camion[4], camion[3], camion[2], quedan))
    # Con dos puertas, un camión más cargado puede acabar después que otro que entró más tarde.
    for fin, f, cantidad, quedan in sorted(visitas):
        minimo[f] = min(minimo[f], _liberados(puertas, f, descargado[f], fin))
        descargado[f] += cantidad
        if quedan:
            ultimo_retraso = max(ultimo_retraso, fin + LIBERACION_H * 60 - cortes[-1][1])
    return {"liberados_min": minimo, "recuperacion_h": ultimo_retraso / 60}


def cancelar(puertas, cortes, firme_h=0):
    """Mínimo liberado por familia si se anulan las citas de los ``cortes``.

    Los pedidos siguientes reponen lo que falta y cada camión conserva su hora. Los citados en las
    ``firme_h`` horas posteriores a un corte ya eran firmes y traen lo previsto, sin reponer de más.
    """
    anuladas = set()
    for desde, hasta in cortes:
        primero, ultimo = (bisect.bisect_left(puertas["citas"], (t,)) for t in (desde, hasta))
        anuladas.update(k for _, k in puertas["citas"][primero:ultimo])
    minimo = list(puertas["minimo"])
    if not anuladas:
        return {"liberados_min": minimo}
    i, ultima = min(anuladas), max(anuladas)
    pedido = list(puertas["entregado"][i])
    for k in range(i, len(puertas["camiones"])):
        if k in anuladas:
            continue
        _, fin, base, f, _, _, cita = puertas["camiones"][k]
        aviso = cita - AVISO_H * 60
        posicion = puertas["nivel"][f] + pedido[f] - (puertas["consumidos"][f][int(aviso)] if aviso >= 0 else 0)
        if any(hasta <= cita < hasta + firme_h * 60 for _, hasta in cortes):
            cantidad = base
        else:
            cantidad = _pedido(puertas["nivel"][f], posicion, CARGA_MAX)
        fin += _descarga_extra(cantidad) - _descarga_extra(base)
        minimo[f] = min(minimo[f], _liberados(puertas, f, pedido[f], fin))
        pedido[f] += cantidad
        # Cuando lo pedido alcanza al plan sin corte, el resto del año ya no cambia.
        if k > ultima and pedido == puertas["entregado"][k + 1]:
            return {"liberados_min": minimo}
    # Sin más entregas antes de acabar el año: cuenta lo que queda al cerrar.
    for f, total in enumerate(puertas["entregado"][-1]):
        if pedido[f] < total:
            minimo[f] = min(minimo[f], puertas["nivel"][f] + pedido[f] - puertas["consumidos"][f][-1])
    return {"liberados_min": minimo}


def _peor(resultados):
    """Menor liberado de cada familia y, con camiones retenidos, mayor recuperación."""
    peor = {"liberados_min": [min(x) for x in zip(*(r["liberados_min"] for r in resultados), strict=True)]}
    if "recuperacion_h" in resultados[0]:
        peor["recuperacion_h"] = max(r["recuperacion_h"] for r in resultados)
    return peor


def barrer_cortes(puertas, horas, operacion=retener, *, tras=None):
    """Peor resultado de ``operacion`` con cortes de ``horas`` empezando a cualquier hora entera del año.

    ``tras=(separacion_h, horas)`` añade un segundo corte tras el fin del primero.
    """
    cortes = [(0, horas * 60)]
    if tras is not None:
        desde = (horas + tras[0]) * 60
        cortes.append((desde, desde + tras[1] * 60))
    inicios = range(0, puertas["n"] - cortes[-1][1] + 1, 60)
    return _peor([operacion(puertas, [(i + a, i + b) for a, b in cortes]) for i in inicios])


def _barrido_replica(entregas, cola, niveles, claves):
    """Los cortes pedidos ``(modo, horas)`` en una réplica de muelles."""
    puertas = preparar_puertas({f: balance(entregas[f], cola[f], niveles[f], AVISO_H) for f in COLAS}, niveles)
    return {
        (modo, h): barrer_cortes(puertas, 24, tras=(h, 24))
        if modo == "dos_cortes"
        else barrer_cortes(puertas, h, {"retenidos": retener, "canceladas": cancelar}[modo])
        for modo, h in claves
    }


def recuperacion_dos_puertas(descargas, cola, niveles, margen_h):
    """Horas sin camiones toleradas y admisión perdida en S4 con la trayectoria crítica.

    La admisión perdida es el peor déficit de bastidores liberados de cualquier familia en horas de
    línea; ``horas_equivalentes_margen`` es el primer corte en que iguala ``margen_h``.
    """
    horas_por_bastidor = PIEZAS / diseno.CADENCIA
    entregas = [{f: descargas[ESTRES.id, r, f] for f in COLAS} for r in range(REPLICAS)]
    filas = {}

    def medir(pool, claves):
        claves = [c for c in claves if c not in filas]
        replicas = list(pool.map(partial(_barrido_replica, cola=cola, niveles=niveles, claves=claves), entregas))
        for clave in claves:
            r = _peor([replica[clave] for replica in replicas])
            minimos = dict(zip(COLAS, r["liberados_min"], strict=True))
            filas[clave] = r | {
                "liberados_min": minimos,
                "admision_perdida_h": max(0, -min(minimos.values())) * horas_por_bastidor,
            }

    # La pérdida crece con la duración: cada búsqueda parte por la mitad las horas que quedan.
    cumple = {
        "rotura": lambda x: min(x["liberados_min"].values()) < 0,
        "margen": lambda x: x["admision_perdida_h"] >= margen_h,
    }
    limites = {(m, c): [HORAS_CORTE.start, HORAS_CORTE.stop] for m in ("retenidos", "canceladas") for c in cumple}
    claves = [(m, h) for m in ("retenidos", "canceladas") for h in HORAS_PUBLICADAS]
    claves += [("dos_cortes", sep) for sep in SEPARACIONES_RETENIDOS_H]
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        medir(pool, claves)
        while abiertas := {k: sum(x) // 2 for k, x in limites.items() if x[0] < x[1]}:
            medir(pool, dict.fromkeys((modo, h) for (modo, _), h in abiertas.items()))
            for (modo, c), h in abiertas.items():
                if cumple[c](filas[modo, h]):
                    limites[modo, c][1] = h
                else:
                    limites[modo, c][0] = h + 1
    modos = {
        modo: {
            "autonomia_h": limites[modo, "rotura"][0] - 1,
            "horas_equivalentes_margen": h if (h := limites[modo, "margen"][0]) in HORAS_CORTE else None,
            "sin_camiones": {f"{h}h": filas[modo, h] for h in sorted(h for m, h in filas if m == modo)},
        }
        for modo in ("retenidos", "canceladas")
    }
    visita = visita_dos_puertas_min(ESTRES)
    escenario = {
        "visita_muelle_min": visita,
        "ocupacion_puertas_citas": sum(v.flujo == "IN" for v in muelles.citas_dia())
        * visita / (PUERTAS_IN * MIN_DIA),
        **modos,
        "dos_cortes_24h_retenidos": {f"{sep}h": filas["dos_cortes", sep] for sep in SEPARACIONES_RETENIDOS_H},
    }
    return {"puertas_entrada": PUERTAS_IN, "margen_semilla_critica_h": margen_h, "escenarios": {ESTRES.id: escenario}}


def reserva_con_carga(descargas, colas, critica, niveles, carga, conjunto):
    """Reserva de ALM-ENT con ``carga`` bastidores por camión ante entregas canceladas, en S4."""
    cola = colas[critica]
    bases = {
        f: [
            balance(descargas[ESTRES.id, r, f], cola[f], niveles[f], AVISO_H, carga_max=carga)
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
                c = balance(cancelar_entregas(descargas[ESTRES.id, r, f], cortes), cola[f], niveles[f], AVISO_H, carga_max=carga)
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
        "visita_muelle_min": visita_dos_puertas_min(ESTRES),
        "plan_ocupados_max_conjunto": max(
            conjunto(cola_k, AVISO_H, carga)["ocupados_max_conjunto"] for cola_k in colas.values()
        ),
        "entregas_canceladas": canceladas,
    }


def lavado_tapa_en_cul03(disponibilidad=None):
    """Parte de la tapa que lavan las cuatro CUL-03 con lo que les sobra al servir la culata.

    Sin ``disponibilidad`` se usa la técnica de máquina del recuento de puestos.
    """
    recuento = datos.load(RECUENTO)
    puestos = {p["recurso"]: p for p in recuento["puestos"]}
    culata, tapa = puestos["lavadora_culata"], puestos["lavadora_tapa"]
    if disponibilidad is None:
        disponibilidad = recuento["disponibilidad_tecnica_maquina_vdi3423"]
    ocupadas = diseno.CADENCIA * culata["residencia_equivalente_s_pieza"] / 3600
    disponibles = culata["unidades_validadas_des"] * disponibilidad
    necesarias = diseno.CADENCIA * tapa["residencia_equivalente_s_pieza"] / 3600
    return min(1.0, (disponibles - ocupadas) / necesarias)


def horas_perdidas(horas, respaldo):
    """Producción perdida, en horas, si el respaldo cubre esa parte del flujo tras el cambio."""
    return min(horas, CAMBIO_RESPALDO_H) + max(0, horas - CAMBIO_RESPALDO_H) * (1 - respaldo)


def cola_averia(horas, residencia_s, respaldo=None):
    """Cola horaria (pz) de una parada a mitad de año: crece al ritmo de admisión y se vacía con la capacidad sobrante."""
    ritmo, inicio = diseno.CADENCIA, int(ajuste.HORAS / 2)
    subida = ritmo * np.array([h if respaldo is None else horas_perdidas(h, respaldo) for h in range(1, horas + 1)])
    pico = subida[-1]
    baja = math.ceil(pico / (3600 / residencia_s - ritmo))
    cola = np.zeros(int(ajuste.HORAS), dtype=int)
    cola[inicio : inicio + horas] = subida
    cola[inicio + horas : inicio + horas + baja] = np.linspace(pico, 0, baja)
    return cola


def averia_maquina_unica(descargas, niveles, huecos, respaldos=None):
    """Posiciones de ALM-ENT en S4 con OP-20 o TAP-03 parados, según se reponga el consumo o ya sea firme.

    ``respaldos`` da, por familia, la parte del flujo que cubre la máquina de respaldo.
    """
    puestos = {p["recurso"]: p for p in datos.load(RECUENTO, pointer="/puestos")}
    operaciones = datos.load(RUTA_CIG, pointer="/operaciones")
    residencias = {
        "cigüeñal": next(o["ocupacion_maquina_s_pieza"] for o in operaciones if o["op"] == "OP-20"),
        # La cola de tapa se forma ante TAP-01, que es más lento que TAP-03.
        "tapa": puestos["centro_tapa"]["residencia_equivalente_s_pieza"]
        / puestos["centro_tapa"]["unidades_validadas_des"],
    }
    vacia = np.zeros(int(ajuste.HORAS), dtype=int)
    salida = {}
    for familia, residencia in residencias.items():
        for horas in AVERIAS_H:
            averia = cola_averia(horas, residencia, respaldos[familia] if respaldos else None)
            colas = {f: averia if f == familia else vacia for f in COLAS}
            fila = {}
            for modo, contar in (("consumo_real", True), ("envios_firmes", False)):
                filas = [
                    [
                        balance(descargas[ESTRES.id, r, f], colas[f], niveles[f], AVISO_H, contar_cola=contar)
                        for f in COLAS
                    ]
                    for r in range(REPLICAS)
                ]
                ocupados = max(int(sum(b["ocupados"] for b in x).max()) for x in filas)
                fila[modo] = {
                    "ocupados_max_conjunto": ocupados,
                    "bastidores_sin_hueco": max(0, ocupados - huecos),
                    "remolques_sin_hueco": math.ceil(max(0, ocupados - huecos) / CARGA_MAX),
                    "llenos_min_familia": min(int(x[list(COLAS).index(familia)]["llenos"].min()) for x in filas),
                }
            salida[f"{familia}_{horas}h"] = fila
    return salida


def niveles_y_huecos(origen):
    """Nivel de reposición por familia, posiciones de ALM-ENT para preformas y bastidores protegidos."""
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
    return niveles, huecos, proteccion


def leer_colas(caso):
    """Colas horarias de un caso guardado, en piezas."""
    return {f: [int(x) for x in serie.split()] for f, serie in caso["cola_horaria_piezas"].items()}


def extremos_conjuntos(descargas, niveles, cola, aviso_h, carga_max=None):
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


def analizar(trayectorias, origen=plazo.DESTINO):
    """Cruza las colas anuales con los muelles y barre el plazo de reposición."""
    niveles, huecos, proteccion = niveles_y_huecos(origen)
    descargas = retrasos_descarga()
    conjunto = partial(extremos_conjuntos, descargas, niveles)
    colas = {k: leer_colas(c) for k, c in trayectorias["casos"].items()}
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
        "averia_maquina_unica": averia_maquina_unica(descargas, niveles, huecos),
        "por_carga_camion": {
            str(carga): reserva_con_carga(descargas, colas, critica, niveles, carga, conjunto)
            for carga in (CARGA_DES, CARGA_MAX)
        },
        "margen_por_corte": resumir_cortes(trayectorias.get("desabastecimiento", {})),
        "rearranque_con_proteccion": rearranque,
        "existencias_al_parar_en_agosto": existencias_al_parar,
        "trayectorias": trayectorias,
    }


def analizar_criticas():
    """Balance con las tres semillas de menos margen y averías con los respaldos adoptados."""
    casos = {
        clave: {"cola_horaria_piezas": c["cola_horaria_piezas"]}
        for clave, c in datos.load(CIERRE, pointer="/casos").items()
        if c["caso"]["ensayo"] == "referencia"
    }
    resultado = analizar({"casos": casos}, continua.DESTINO)
    del resultado["trayectorias"]  # Las colas ya están en CIERRE.
    hipotesis = resultado["hipotesis"]
    respaldos = {"cigüeñal": 1.0, "tapa": lavado_tapa_en_cul03()}
    resultado["averia_con_respaldo"] = {
        "cambio_h": CAMBIO_RESPALDO_H,
        "parte_cubierta": respaldos,
        "horas_perdidas": {
            f: {f"{h}h": horas_perdidas(h, parte) for h in AVERIAS_H} for f, parte in respaldos.items()
        },
        "casos": averia_maquina_unica(
            retrasos_descarga(), hipotesis["nivel_bastidores"], hipotesis["huecos_para_preformas"], respaldos
        ),
    }
    return resultado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--rehacer", action="store_true")
    grupo.add_argument("--cortes", action="store_true")
    grupo.add_argument("--criticas", action="store_true")
    parser.add_argument(
        "--continua",
        action="store_true",
        help="alias compatible; el régimen vigente opera siempre en cobertura continua",
    )
    args = parser.parse_args()
    if args.criticas:
        datos.save(DESTINO_CRITICAS, analizar_criticas(), ensure_ascii=False)
        raise SystemExit
    if args.rehacer or args.cortes or args.continua:
        trayectorias = rehacer(solo_cortes=args.cortes and not args.continua)
    else:
        trayectorias = datos.load(DESTINO, pointer="/trayectorias")
    datos.save(DESTINO, analizar(trayectorias, continua.DESTINO), ensure_ascii=False)
