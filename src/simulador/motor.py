"""Motor de eventos discretos de la planta y su puente con C++.

``simular`` recibe rutas, máquinas, llegadas y las ``Opciones`` del caso, valida, cambia los
nombres por números y ejecuta una réplica completa en ``nucleo/``. Sin variación ni averías,
la corrida es determinista. NumPy genera los sorteos y el núcleo los pide por bloques: un
generador queda adelantado hasta el final de su último bloque y no debe reutilizarse en otra
corrida.
"""

from __future__ import annotations

import ctypes
import hashlib
import math
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from itertools import batched
from pathlib import Path

import numpy as np

FAMILIAS = ("CUL", "TAP", "CIG")
RELOJ_PARED = "pared"
RELOJ_OPERATIVO = "operativo"
LIMITE_EVENTOS_DEFECTO = 2_000_000
MAX_HORIZONTE_S = 400 * 24 * 3600
MAX_CV = 2.0
MAX_FALLOS_POR_UNIDAD = 2_000
MAX_MANTENEDORES = 32
_MAX_ENTERO_CPP = np.iinfo(np.intc).max

TECNICOS = ("mec", "elec", "poli")
# Orden en que cada petición de mantenimiento prueba los técnicos libres, con las claves en el
# orden de ``Especialidad`` en ``motor.hpp``. ``cualquiera``
# (paradas fijadas que no son preventivo) empieza por ``elec``: con reparto mecánico del
# 100 % queda ocioso frente a las averías y ``poli`` respalda a ``mec``. Todo preventivo,
# pare o no la máquina, mezcla tareas mecánicas y eléctricas y va antes a ``poli``; lo
# respalda ``elec``, menos cargado de averías, y ``mec`` queda para las más frecuentes.
ORDEN_TECNICOS = {
    "mec": ("mec", "poli"),
    "elec": ("elec", "poli"),
    "cualquiera": ("elec", "mec", "poli"),
    "preventivo": ("poli", "elec", "mec"),
}
CMM = "CMM"  # Único equipo de laboratorio con calibraciones, averías y repeticiones.
LUGARES_WIP = (
    "formando",
    "cola_recurso",
    "en_maquina_ocupada",
    "en_maquina_bloqueada",
    "en_maquina_averiada",
    "cola_transporte",
    "en_vuelo",
)


# Proceso.


@dataclass(frozen=True)
class Suboperacion:
    """Tramo que no suelta la unidad. El proceso es el del ciclo publicado."""

    id: str
    proceso_s: float
    preparacion_s: float
    lote_preparacion: int
    grupo: str  # Cuenta las piezas de cada lote de preparación, para toda la planta.


@dataclass(frozen=True)
class Paso:
    """Identifica el recurso, el tamaño de lote y las suboperaciones de un paso."""

    recurso: str
    piezas_ciclo: int
    suboperaciones: tuple[Suboperacion, ...]


@dataclass(frozen=True)
class Llegadas:
    """Define una secuencia regular de entradas de una familia."""

    familia: str
    piezas: int
    intervalo_s: float
    inicio_s: float = 0.0


@dataclass(frozen=True)
class FaseAtencion:
    """Describe una fase temporizada con su reserva humana y su fundamento."""

    duracion_s: float
    manual: bool
    fundamento: str


# Variación y averías.


@dataclass(frozen=True, eq=False)
class FalloExplicito:
    """Ventana de fallo decidida por el escenario, no extraída al azar.

    ``inicio_s`` es tiempo de reloj. ``reparacion_s`` empieza cuando hay un
    mantenedor libre; la espera anterior se cuenta aparte.
    """

    recurso: str
    unidad: int
    inicio_s: float
    reparacion_s: float


@dataclass(frozen=True)
class TipoAveria:
    """Clase de avería de una ley, con su frecuencia, su duración y lo que exige al técnico.

    ``peso`` es la parte de las averías que son de este tipo y ``mecanica``, la probabilidad de que
    la repare un mecánico; sin ella vale la de toda la planta. Sin ``trabajo_inicial_s`` el técnico
    está toda la reparación. Con él, hace primero ese trabajo, queda libre mientras llega el
    repuesto o se enfría la máquina y vuelve para ``trabajo_final_s``; ``rearranque_s`` es lo que
    tarda después la máquina en producir, sin técnico. La duración sorteada abarca todo. Con
    ``apartado_s``, la pieza no espera dentro de la máquina: sale cuando se va el técnico y, pasado
    ese tiempo, repite el paso entero en cualquier unidad libre. ``fija_s`` es la parte de la media
    que dura siempre; solo se sortea el resto.
    """

    nombre: str
    peso: float
    media_reparacion_s: float
    sigma_reparacion: float | None = None
    mecanica: float | None = None
    trabajo_inicial_s: float | None = None
    trabajo_final_s: float = 0.0
    rearranque_s: float = 0.0
    apartado_s: float | None = None
    fija_s: float = 0.0


@dataclass(frozen=True, eq=False)
class LeyFallo:
    """Hipótesis de fallo exponencial sobre reloj de pared u operativo (busy-time).

    ``reloj='pared'`` cuenta el tiempo transcurrido. ``reloj='operativo'`` acumula la
    exposición solo mientras la unidad permanece ocupada y la congela en espera, bloqueo,
    parada o reparación (Chwif, Banks y Vieira, 2014; Michaloski et al., 2010). Sin
    ``sigma_reparacion`` la reparación es exponencial; con ella es lognormal con media
    ``media_reparacion_s`` y parámetro de forma ``sigma_reparacion``. Con ``tipos``, cada avería
    es de uno de ellos y ``media_reparacion_s`` es la media de todos.
    """

    media_ttf_s: float
    media_reparacion_s: float
    max_fallos_por_unidad: int = 20
    reloj: str = RELOJ_PARED
    sigma_reparacion: float | None = None
    tipos: tuple[TipoAveria, ...] = ()


@dataclass(frozen=True, eq=False)
class Politica:
    """Variación de proceso y preparación, fijos con 0, y averías."""

    cv_proceso: float = 0.0
    cv_preparacion: float = 0.0  # De cada cambio de lote o de amarre.
    mantenedores: int = 1
    fallos: tuple[FalloExplicito, ...] = ()
    ley: LeyFallo | None = None
    leyes_por_recurso: dict[str, LeyFallo] | None = None


# Manutención, laboratorio y calidad.


@dataclass(frozen=True)
class Tramo:
    """Tramo de manutención entre dos nodos físicos, con retorno vacío o devolución obligatoria."""

    origen: str
    destino: str
    grupo: str
    carga: int
    ida_s: float
    retorno_s: float
    recogida_s: float = 15
    deposito_s: float = 15
    espera_destino_s: float = 0
    devolucion_vacio_s: float = 0.0
    pila_vacios: int = 0
    nodo_fin_vacio: str | None = None


@dataclass(frozen=True)
class Auditoria:
    """Frecuencia y duraciones del ensayo en equipo y con atención técnica."""

    equipo: str
    cada: int
    equipo_s: float
    tecnico_s: float


@dataclass(frozen=True)
class RetornoCalidad:
    """Regla de retorno y segunda pasada en ruta sin duplicar la reserva estadística."""

    familia: str
    paso_deteccion: int
    paso_destino: int
    cada: int
    cuarentena_s: float
    tiempo_extra_s: float = 0.0
    por_lote: bool = False


@dataclass(kw_only=True)
class Opciones:
    """Todo lo que puede cambiar en una corrida, aparte de rutas, máquinas y llegadas."""

    politica: Politica = field(default_factory=Politica)
    # Sin ``cadenas`` acota la cola de un recurso y bloquea al paso anterior; con ellas
    # limita las cargas que se le envían.
    cola_max: Mapping[str, int] | None = None
    # Recursos con un amarre por paso, y piezas mínimas entre cambios. Las primeras unidades
    # tienen un paso fijo cada una; las demás cambian de paso pagando su preparación. La cola
    # máxima se aplica entonces a cada paso.
    campanas: Mapping[str, int] = field(default_factory=dict)
    # Piezas que caben en una cuna junto a esos recursos. Si una unidad no puede descargar y otro
    # paso reúne una campaña, deja ahí su pieza y cambia, para que la línea no se cierre sobre ella.
    cuna_cambio: Mapping[str, int] = field(default_factory=dict)
    horizonte_s: float | None = None
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO
    comprobar: bool = False  # Concilia piezas, personal y plazas tras cada evento.
    cortes_s: Sequence[float] = ()
    conservar_intervalos: bool = True
    # Sorteos. Los generadores por clave sustituyen al común.
    rng_ciclos: np.random.Generator | None = None
    rng_fallos: np.random.Generator | None = None
    rng_ciclos_por_clave: Mapping[tuple[str, str], np.random.Generator] | None = None
    rng_fallos_por_unidad: Mapping[tuple[str, int], np.random.Generator] | None = None

    # Personal, si se da la dotación por grupo.
    dotacion: Mapping[str, int] | None = None
    fases: Mapping[str, Sequence[FaseAtencion]] | None = None
    grupo_por_recurso: Mapping[str, str] | None = None
    # Recurso que atiende cada persona del grupo mientras no falta nadie; el resto se reparte.
    puestos_fijos: Mapping[str, Sequence[str]] = field(default_factory=dict)
    registrar_traza: bool = True
    # Demora fija hacia cada ``(familia, paso)``, sin medios de transporte.
    traslados: Mapping[tuple[str, int], float] | None = None

    # Manutención por cargas, si se dan las cadenas hacia cada ``(familia, paso)``.
    # Con ``paso == 0`` la pieza admitida espera en el origen de la cadena y con
    # ``paso == len(ruta)`` la cadena saca la pieza terminada de la última máquina.
    cadenas: Mapping[tuple[str, int], Sequence[Tramo]] | None = None
    flota: Mapping[str, int | None] = field(default_factory=dict)
    plazas: Mapping[str, int] = field(default_factory=dict)  # El resto no tiene límite.
    ventana: tuple[float, float] | None = None  # Intervalo de medida.
    permitir_ultima_carga_parcial: bool = False
    recarga_flota_pct: Mapping[str, float] | None = None
    duracion_recarga_s: float = 600.0
    # Cargadores de cada subflota con posición; sin dato, no limitan.
    cargadores_flota: Mapping[str, int] = field(default_factory=dict)
    # Matriz de aproximación vacía ``t_vacio(nodo_a, nodo_b)`` en segundos por subflota con posición.
    matriz_vacio_flota_s: Mapping[str, Mapping[tuple[str, str], float]] | None = None
    # Mapa opcional de nodo lógico (p. ej. ``OP-60:entrada``) a nodo físico del grafo.
    nodo_fisico_por_nodo: Mapping[str, str] | None = None
    # Antigüedad máxima (s) tras la cual una carga lista tiene prioridad frente a aproximación corta.
    espera_max_despacho_s: float | None = None
    # Averías explícitas de vehículos ``(grupo, vehiculo_idx, inicio_s, duracion_s)``.
    averias_flota: Sequence[tuple[str, int, float, float]] = ()
    # Averías sorteadas por subflota. Su reloj operativo son las horas en misión de todos sus
    # vehículos, y cada avería empieza al acabar la misión.
    leyes_flota: Mapping[str, LeyFallo] = field(default_factory=dict)
    rng_flota: Mapping[str, np.random.Generator] = field(default_factory=dict)
    # ``(vehículos, cambio_s)`` de reserva por subflota: uno sustituye al averiado tras ese cambio
    # si la reparación va a durar más.
    reservas_flota: Mapping[str, tuple[int, float]] = field(default_factory=dict)
    nodos_medidos: Iterable[str] = ()  # Ocupación que se mide aunque no tengan límite.
    # Cola ``(familia, paso, tramo)`` con máximo horario y, si procede, la máquina cuya
    # espera se le suma.
    colas_horarias: Mapping[tuple[str, int, int], str | None] = field(
        default_factory=dict
    )

    # Espera tras la que sale una carga incompleta hacia ``(familia, paso)``, que la máquina
    # procesa sin esperar a completar su lote.
    espera_carga_max_s: Mapping[tuple[str, int], float] = field(default_factory=dict)
    # Piezas que admite ``(familia, paso)`` desde que salen hacia él hasta que un vehículo las
    # retira de su salida: hasta entonces no se le lleva otra carga.
    tope_en_paso: Mapping[tuple[str, int], int] = field(default_factory=dict)

    # Calendario por turnos, si se da su duración. Exige personal y manutención.
    turno_s: float | None = None
    solape_relevo_s: float = 0.0
    tiempos_a_pie_s: Mapping[tuple[str, str], float] = field(default_factory=dict)
    # Bajas de cada turno por grupo de personal o por técnico.
    bajas_turnos: Sequence[Mapping[str, int]] = ()
    # Personas por grupo y turno sin nadie que les releve en la pausa: faltan de una en una,
    # durante ``pausa_sin_relevo_s`` cada una, desde que ha pasado la mitad de ese tiempo.
    pausas_sin_relevo: Sequence[Mapping[str, int]] = ()
    pausa_sin_relevo_s: float = 0.0
    # Cierre en el que la planta se vacía y no admite piezas.
    pausa_calendario: tuple[float, float] | None = None
    # La admisión para con esta antelación para que la planta cierre ya vacía.
    antelacion_cierre_s: float = 0.0
    # Cortes ``(inicio_s, duracion_s, desplaza)`` por familia, ordenados por inicio.
    interrupcion_suministro: Mapping[str, Sequence[tuple]] | None = None

    # Mantenimiento por especialidades, si se dan los técnicos por turno.
    tecnicos: Mapping[str, int] | None = None
    reparto_mecanico: float = 0.0
    rng_mantenimiento: np.random.Generator | None = None
    desplazamiento_mantenedor_s: float = 0.0
    # ``(bloques por turno, duración_s, reloj hasta el que se programan)``.
    preventivo: tuple[int, float, float] | None = None
    # ``(recurso, unidad, inicio_s, duracion_s[, preventivo])``, además de las averías. Un
    # preventivo espera al fin de ciclo y al técnico, y hasta un turno a que no haya cola.
    paradas_fijadas: Sequence[tuple] = ()
    # ``(inicio_s, duracion_s)``: las paradas fijadas en ese instante acaban a la vez y sin
    # técnico.
    corte_electrico: tuple[float, float] | None = None
    # Vuelta a producción, por recurso. La primera pieza tras cada apertura y tras una parada
    # fijada no preventiva se comprueba en el puesto; en averías no eléctricas actúa como suelo
    # dentro de la reparación. Al abrir, la máquina se calienta antes.
    aperturas_s: Sequence[float] = ()  # Reloj productivo, sin la pausa.
    verificacion_s: Mapping[str, float] = field(default_factory=dict)
    calentamiento_s: Mapping[str, float] = field(default_factory=dict)
    # Recursos cuyo ciclo automático no se retoma si una parada lo corta: el lote pasa este
    # tiempo en cuarentena y repite el paso.
    cuarentena_interrumpidos_s: Mapping[str, float] = field(default_factory=dict)
    # ``(cambio_s, parte)`` o ``(cambio_s, parte, flota_reserva)`` por recurso de una sola unidad:
    # tras una avería, otra máquina hace esa parte de su flujo desde ``cambio_s`` hasta que acaba
    # la reparación. Tras una segunda avería, no entra antes de que acabe la primera reparación.
    # Con ``flota_reserva``, el respaldo comparte un vehículo de reserva de esa flota y no entra si
    # está ocupado cubriendo otra avería.
    respaldos: Mapping[str, tuple[float, float] | tuple[float, float, str]] = field(
        default_factory=dict
    )

    # Laboratorio, retención de fin de línea y calidad.
    auditorias: Mapping[tuple[str, int], Sequence[Auditoria]] = field(
        default_factory=dict
    )
    retencion_max: Mapping[str, int] | None = None
    agrupacion_traslado_lab: int = 1
    tiempo_traslado_grupo_lab_s: float = 0.0
    atencion_cierre_lab_s: float = 0.0
    calibracion_cmm_cada_s: float | None = None
    calibracion_cmm_duracion_s: float = 0.0
    averia_cmm_inicio_s: float | None = None
    averia_cmm_duracion_s: float = 0.0
    tasa_repeticion_lab: float = 0.0
    rng_lab: np.random.Generator | None = None
    retornos_calidad: Sequence[RetornoCalidad] = ()
    desecho_cada: Mapping[str, int] | None = None


# Opciones sin efecto si no se dan ``cadenas`` o ``turno_s``.
_DE_MANUTENCION = (
    "flota",
    "plazas",
    "ventana",
    "permitir_ultima_carga_parcial",
    "recarga_flota_pct",
    "cargadores_flota",
    "matriz_vacio_flota_s",
    "nodo_fisico_por_nodo",
    "espera_max_despacho_s",
    "averias_flota",
    "leyes_flota",
    "reservas_flota",
    "nodos_medidos",
    "colas_horarias",
    "espera_carga_max_s",
    "tope_en_paso",
)
_DE_TURNOS = (
    "bajas_turnos",
    "pausas_sin_relevo",
    "pausa_calendario",
    "antelacion_cierre_s",
    "interrupcion_suministro",
    "tecnicos",
    "desplazamiento_mantenedor_s",
    "preventivo",
    "paradas_fijadas",
    "corte_electrico",
    "aperturas_s",
    "verificacion_s",
    "calentamiento_s",
    "cuarentena_interrumpidos_s",
    "auditorias",
    "retencion_max",
    "retornos_calidad",
    "desecho_cada",
)


# Resultados.


@dataclass(frozen=True)
class InstantaneaCorte:
    """Estado acumulado e instantáneo de la planta justo antes de los eventos de un corte."""

    instante_s: float
    entradas_por_familia: dict[str, int]
    terminadas_por_familia: dict[str, int]
    wip_por_familia: dict[str, int]
    fallos: int
    reparacion_s: float
    espera_mantenimiento_s: float
    en_reparacion: int
    en_espera_mantenimiento: int
    proceso_s: dict[str, float]
    preparacion_s: dict[str, float]
    bloqueo_s: dict[str, float]
    reparacion_por_recurso_s: dict[str, float]
    espera_mantenimiento_por_recurso_s: dict[str, float]
    fallos_por_recurso: dict[str, int]
    espera_personal_s: dict[str, float]
    reserva_personal_s: dict[str, float]
    peticiones_demoradas: dict[str, int]
    colas: dict  # Lo que espera en cada sitio, plazas, relevos y curso por etapa.


@dataclass
class Resultado:
    """Medidas de una réplica.

    El tiempo que una pieza pasa retenida sobre una máquina averiada va a
    ``averia_pieza_s`` y se excluye de ``espera_media_s`` (espera fuera de recurso) y de
    ``sobre_recurso_s`` (preparación, proceso y bloqueo). Las medias por familia solo
    cuentan piezas terminadas; con horizonte, ``espera_personal_pieza_s`` y
    ``averia_pieza_s`` incluyen también las que siguen en curso.
    """

    terminadas: dict[str, int]
    en_curso: int
    makespan_s: float
    eventos_procesados: int
    proceso_s: dict[str, float]
    preparacion_s: dict[str, float]
    bloqueo_s: dict[str, float]
    espera_media_s: dict[str, float]
    formacion_media_s: dict[str, float]
    sobre_recurso_s: dict[str, float]
    salidas_piezas: dict[str, tuple[tuple[int, float, float], ...]]
    intervalos: dict[tuple[str, int], tuple[tuple[str, float, float, int], ...]]
    instantaneas_cortes: tuple[InstantaneaCorte, ...]
    # Averías y mantenimiento.
    fallos: int
    reparacion_s: float
    espera_mantenimiento_s: float
    fallos_por_recurso: dict[str, int]
    reparacion_por_recurso_s: dict[str, float]
    espera_mantenimiento_por_recurso_s: dict[str, float]
    averia_pieza_s: dict[tuple[str, int], float]
    inicios_reparacion_s: list[float]
    fines_reparacion_s: list[float]
    max_fallos_por_unidad_observado: int
    unidades_en_tope_fallos_por_recurso: dict[str, int]
    fallos_por_tipo: dict[str, dict[str, int]]  # De los recursos cuya ley distingue tipos.
    pico_cola_mantenimiento: int
    fallos_por_especialidad: dict[str, int]
    espera_mant_por_especialidad_s: dict[str, float]
    preventivo_ejecutado_s: float
    preventivo_fijado_por_recurso_s: dict[str, float]
    ocupado_por_recurso_s: dict[str, float]  # Lo que cuenta el reloj operativo de averías.
    paradas_hechas: list[tuple[str, int, float, float, float, bool]]
    # Personal; vacío sin dotación.
    espera_personal_s: dict[str, float]
    espera_personal_pieza_s: dict[tuple[str, int], float]
    reserva_personal_s: dict[str, float]
    peticiones_demoradas: dict[str, int]
    traza_personal: tuple[dict, ...]
    pico_cola_personal: dict[str, int]
    caminata_s: float
    caminata_por_grupo_s: dict[str, float]
    # Manutención; None sin cadenas.
    manutencion: dict | None
    averias_por_flota: dict[str, dict[str, int]]  # Sorteadas, por subflota y tipo.
    flotas_en_tope_fallos: tuple[str, ...]
    recargas_flota: dict[str, int]
    tiempo_recarga_flota_s: dict[str, float]
    pico_nodos_medidos: dict[str, int]
    pico_cola_transporte: dict[tuple[str, int, int], int]
    cola_horaria: dict[tuple[str, int, int], dict[int, int]]
    pico_wip: dict[str, int]
    pico_cola_recurso: dict[str, int]
    # Laboratorio, retención y calidad.
    fines_proceso: dict[str, list[float]]
    pico_lab: int
    pico_lab_por_equipo: dict[str, int]
    ocupacion_equipo_lab_s: dict[str, float]
    trabajo_tecnico_lab_s: float
    espera_lab_s: list[float]
    espera_agrupacion_lab_s: list[float]
    tiempo_liberacion_lote_s: list[float]
    viajes_lab: int
    traslado_lab_s: float
    calibraciones_cmm: int
    lotes_repetidos: int
    pico_retencion: dict[str, int]
    bloqueos_retencion: dict[str, int]
    bloqueo_retencion_s: dict[str, float]
    retrabajos_por_puerta: dict[str, int]
    pico_cuarentena: int
    desechadas_por_familia: dict[str, int]
    desechadas_al_corte: dict[str, int]
    # Calendario.
    fin_vaciado_pausa_s: float | None
    fin_vaciado_s: float | None
    pendiente: dict[str, int]  # Lo que queda sin vaciar al acabar.

    @property
    def tope_fallos_alcanzado(self) -> bool:
        """Indica si alguna unidad o subflota agotó los fallos que admite su ley."""
        return bool(self.unidades_en_tope_fallos_por_recurso or self.flotas_en_tope_fallos)

    def segundos_por_pieza(self, recurso: str, piezas: int) -> float:
        """Divide el proceso y la preparación acumulados entre las piezas indicadas."""
        return (self.proceso_s[recurso] + self.preparacion_s[recurso]) / piezas


# Llegadas.


def instante_con_cortes(instante, cortes):
    """Instante de una admisión tras los cortes ``(inicio_s, duración_s, desplaza)``, en reloj productivo.

    Los cortes van ordenados y cada uno se aplica sobre el instante ya desplazado por los
    anteriores. Con ``desplaza`` las admisiones posteriores se retrasan la duración del corte;
    sin él, las que caen dentro se admiten al terminar.
    """
    for t_ini, dur, desplaza in cortes:
        if desplaza:
            if instante >= t_ini:
                instante += dur
        elif t_ini <= instante < t_ini + dur:
            instante = t_ini + dur
    return instante


def aplicar_pausa(instante, pausa):
    """Traslada al calendario el tiempo productivo desde el inicio de la pausa."""
    if pausa is not None and instante >= pausa[0]:
        return instante + (pausa[1] - pausa[0])
    return instante


def pausa_admision(pausa, antelacion_s):
    """Intervalo sin admisión: el de cierre, adelantado para vaciar antes la planta."""
    return pausa and (max(0.0, pausa[0] - antelacion_s), pausa[1])


def _instantes(llegada, o: Opciones):
    """Instante de cada entrada, con los cortes de suministro y después la pausa."""
    cortes = (o.interrupcion_suministro or {}).get(llegada.familia, ())
    pausa = pausa_admision(o.pausa_calendario, o.antelacion_cierre_s)
    return [
        aplicar_pausa(
            instante_con_cortes(llegada.inicio_s + i * llegada.intervalo_s, cortes),
            pausa,
        )
        for i in range(llegada.piezas)
    ]


# Validación.


def _exigir(condicion, mensaje: str) -> None:
    if not condicion:
        raise ValueError(mensaje)


def _finito_no_negativo(valor: float, nombre: str) -> None:
    """Exige un número finito y no negativo y rechaza booleanos."""
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise TypeError(nombre)
    _exigir(math.isfinite(valor) and valor >= 0, nombre)


def _entero_no_negativo(n) -> bool:
    # El núcleo identifica piezas, personas y unidades con enteros de C.
    return isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= _MAX_ENTERO_CPP


def _entero_positivo(n) -> bool:
    return _entero_no_negativo(n) and n > 0


def _validar_ley(ley: LeyFallo) -> None:
    """Valida medias, tope de fallos, reloj, dispersión de reparación y tipos de una ``LeyFallo``."""
    tipos = _tipos(ley)
    for media in (ley.media_ttf_s, ley.media_reparacion_s, *(t.media_reparacion_s for t in tipos)):
        _exigir(math.isfinite(media) and media > 0, "media de fallo")
    tope = ley.max_fallos_por_unidad
    _exigir(_entero_positivo(tope) and tope <= MAX_FALLOS_POR_UNIDAD, "tope de fallos")
    _exigir(ley.reloj in (RELOJ_PARED, RELOJ_OPERATIVO), "reloj de fallo")
    _exigir(not ley.tipos or ley.sigma_reparacion is None, "la dispersión va en cada tipo")
    for tipo in tipos:
        if tipo.sigma_reparacion is not None:
            _finito_no_negativo(tipo.sigma_reparacion, "sigma de reparacion")
            _exigir(tipo.sigma_reparacion > 0, "sigma de reparacion")
        variable_s = tipo.media_reparacion_s - tipo.fija_s
        _exigir(
            tipo.fija_s >= 0 and (variable_s > 0 or variable_s == 0 and tipo.sigma_reparacion is None),
            "parte fija de la reparación",
        )
        _exigir(tipo.mecanica is None or 0 <= tipo.mecanica <= 1, "reparto mecánico de un tipo")
        for tiempo in (
            tipo.trabajo_inicial_s or 0.0,
            tipo.trabajo_final_s,
            tipo.rearranque_s,
            tipo.apartado_s or 0.0,
        ):
            _finito_no_negativo(tiempo, "trabajo de un tipo de avería")
        _exigir(
            tipo.trabajo_inicial_s is not None
            or not (tipo.trabajo_final_s or tipo.rearranque_s or tipo.apartado_s is not None),
            "montaje, rearranque o pieza apartada sin trabajo inicial",
        )
    _exigir(all(t.peso > 0 for t in tipos), "peso de un tipo de avería")
    _exigir(math.isclose(sum(t.peso for t in tipos), 1.0), "los pesos de los tipos no suman 1")
    _exigir(
        math.isclose(sum(t.peso * t.media_reparacion_s for t in tipos), ley.media_reparacion_s),
        "la reparación media no es la de sus tipos",
    )


def _tipos(ley: LeyFallo) -> tuple[TipoAveria, ...]:
    """Tipos de avería de la ley, o el único que describen sus medias."""
    return ley.tipos or (
        TipoAveria("avería", 1.0, ley.media_reparacion_s, ley.sigma_reparacion),
    )


def _validar_politica(politica: Politica) -> None:
    """Comprueba los límites de variabilidad y averías del escenario."""
    _finito_no_negativo(politica.cv_proceso, "cv de proceso")
    _finito_no_negativo(politica.cv_preparacion, "cv de preparacion")
    _exigir(
        max(politica.cv_proceso, politica.cv_preparacion) <= MAX_CV,
        "cv fuera de la sensibilidad admitida",
    )
    _exigir(
        _entero_positivo(politica.mantenedores)
        and politica.mantenedores <= MAX_MANTENEDORES,
        "mantenedores",
    )
    leyes = politica.leyes_por_recurso or {}
    _exigir(
        not (politica.fallos and (politica.ley is not None or leyes)),
        "la ley de fallo y los fallos explicitos no se mezclan",
    )
    _exigir(
        politica.ley is None or not leyes, "no mezclar ley global y leyes_por_recurso"
    )
    for fallo in politica.fallos:
        _finito_no_negativo(fallo.inicio_s, "inicio de fallo")
        _exigir(0 < fallo.reparacion_s <= MAX_HORIZONTE_S, "reparacion")
        _exigir(_entero_no_negativo(fallo.unidad), "unidad")
    for ley in (politica.ley, *leyes.values()):
        if ley is not None:
            _validar_ley(ley)
            _exigir(
                all(t.trabajo_inicial_s is None or t.trabajo_inicial_s > 0 for t in ley.tipos),
                "una máquina averiada empieza siempre por el técnico",
            )


def _validar_rutas(rutas, parque, llegadas):
    """Exige familias conocidas y pasos con recurso, lote y duraciones válidos."""
    _exigir(rutas.keys() <= set(FAMILIAS), "familia desconocida")
    familias = [llegada.familia for llegada in llegadas]
    _exigir(len(set(familias)) == len(familias), "familia con dos series de llegadas")
    _exigir(rutas.keys() >= set(familias), "llegadas sin ruta")
    for llegada in llegadas:
        _exigir(_entero_no_negativo(llegada.piezas), "piezas de la serie")
        _finito_no_negativo(llegada.inicio_s, "inicio de llegadas")
        _finito_no_negativo(llegada.intervalo_s, "intervalo de llegadas")
    _exigir(all(map(_entero_positivo, parque.values())), "parque")
    for paso in (p for ruta in rutas.values() for p in ruta):
        if paso.recurso not in parque:
            raise KeyError(paso.recurso)
        _exigir(_entero_positivo(paso.piezas_ciclo), paso.recurso)
        for sub in paso.suboperaciones:
            _exigir(_entero_no_negativo(sub.lote_preparacion), "lote de preparación")
            _finito_no_negativo(sub.proceso_s, "duracion")
            _finito_no_negativo(sub.preparacion_s, "duracion")


def _validar_personal(rutas, parque, o: Opciones) -> dict[str, str]:
    """Valida dotación y fases, y devuelve el grupo que atiende cada recurso."""
    if o.dotacion is None:
        _exigir(
            o.fases is None and o.grupo_por_recurso is None,
            "fases y grupo_por_recurso requieren dotacion",
        )
        return {}
    grupos = o.grupo_por_recurso
    grupos = {r: r for r in parque} if grupos is None else dict(grupos)
    _exigir(o.fases is not None, "faltan fases")
    _exigir(
        set(grupos) == set(parque) and set(o.dotacion) == set(grupos.values()),
        "dotacion incompleta",
    )
    _exigir(
        all(map(_entero_positivo, o.dotacion.values())),
        "dotacion entera positiva obligatoria",
    )
    for grupo, puestos in o.puestos_fijos.items():
        _exigir(
            len(puestos) == o.dotacion.get(grupo)
            and set(puestos) == {r for r, g in grupos.items() if g == grupo},
            "puestos fijos que no cubren los recursos del grupo",
        )
    for tiempo in o.tiempos_a_pie_s.values():
        _finito_no_negativo(tiempo, "tiempo a pie")
    for sub in (s for r in rutas.values() for p in r for s in p.suboperaciones):
        fases = o.fases.get(sub.id)
        _exigir(fases, f"faltan fases: {sub.id}")
        for fase in fases:
            _finito_no_negativo(fase.duracion_s, "duración de fase")
            _exigir(
                isinstance(fase.manual, bool)
                and isinstance(fase.fundamento, str)
                and fase.fundamento.strip(),
                "fase incompleta",
            )
        total = sum(f.duracion_s for f in fases)
        _exigir(
            math.isclose(total, sub.proceso_s, rel_tol=1e-9, abs_tol=1e-6),
            f"fases no concilian ciclo: {sub.id}",
        )
    return grupos


def _validar_cadena(ruta, paso, cadena, o: Opciones) -> None:
    """Exige tramos seguidos hacia un paso de la ruta y nodos en los que quepan sus cargas."""
    plazas = o.plazas
    _exigir(
        _entero_no_negativo(paso) and paso <= len(ruta) and cadena,
        "cadena sin transición válida",
    )
    _exigir(
        paso or cadena[0].origen not in plazas,
        "la admisión no espera a que haya plaza en el origen de una cadena de entrada",
    )
    anterior = cadena[0].origen
    for t in cadena:
        _exigir(
            t.grupo in o.flota and _entero_positivo(t.carga), "grupo o carga inválidos"
        )
        for duracion_s in (
            t.ida_s,
            t.retorno_s,
            t.recogida_s,
            t.deposito_s,
            t.espera_destino_s,
            t.devolucion_vacio_s,
        ):
            _finito_no_negativo(duracion_s, "duración de un tramo")
        _exigir(_entero_no_negativo(t.pila_vacios), "pila_vacios de un tramo")
        _exigir(anterior == t.origen, "cadena discontinua")
        anterior = t.destino
        _exigir(
            all(plazas.get(n, t.carga) >= t.carga for n in (t.origen, t.destino)),
            "capacidad inferior a carga",
        )
    lotes = []
    if paso:
        lotes.append((cadena[0].origen, ruta[paso - 1].piezas_ciclo, "salida"))
    if paso < len(ruta):  # La cadena final no acaba en una máquina.
        lotes.append((cadena[-1].destino, ruta[paso].piezas_ciclo, "proceso"))
    for nodo, lote, nombre in lotes:
        _exigir(
            plazas.get(nodo, lote) >= lote, f"capacidad inferior al lote de {nombre}"
        )


def _validar_manutencion(rutas, parque, o: Opciones) -> None:
    """Rechaza ventanas, capacidades y cadenas incoherentes con las rutas."""
    ventana = o.ventana
    _exigir(
        ventana is not None and len(ventana) == 2 and 0 <= ventana[0] < ventana[1],
        "ventana inválida",
    )
    _exigir(
        all(map(_entero_positivo, o.plazas.values())),
        "plazas debe contener capacidades enteras positivas",
    )
    _exigir(
        all(n is None or _entero_positivo(n) for n in o.flota.values()),
        "flota debe contener enteros positivos o None",
    )
    for (familia, paso), cadena in o.cadenas.items():
        _exigir(familia in rutas, "cadena sin transición válida")
        _validar_cadena(rutas[familia], paso, cadena, o)
    _exigir(o.espera_carga_max_s.keys() <= o.cadenas.keys(), "espera sin cadena")
    _exigir(
        all(
            len(o.cadenas.get((f, p), ())) >= 1
            and p + 1 < len(rutas[f])
            and tope >= o.cadenas[f, p][-1].carga
            for (f, p), tope in o.tope_en_paso.items()
        ),
        "tope de un paso sin cadena o menor que su carga",
    )
    if o.espera_max_despacho_s is not None:
        _finito_no_negativo(o.espera_max_despacho_s, "espera_max_despacho_s")
    matrices = o.matriz_vacio_flota_s or {}
    for grupo, matriz in matrices.items():
        _exigir(grupo in o.flota and _entero_positivo(o.flota[grupo]), "matriz de vacío para flota inválida")
        for par, tiempo_s in matriz.items():
            _exigir(isinstance(par, tuple) and len(par) == 2, "clave de matriz de vacío inválida")
            _finito_no_negativo(tiempo_s, "tiempo de aproximación vacía")
    for grupo, cargadores in o.cargadores_flota.items():
        _exigir(grupo in matrices and _entero_positivo(cargadores), "cargadores de flota inválidos")
    for grupo, vehiculo, inicio_s, duracion_s in o.averias_flota:
        _exigir(
            grupo in matrices
            and _entero_no_negativo(vehiculo)
            and vehiculo < (o.flota.get(grupo) or 0),
            "avería de flota fuera de rango o sin posición",
        )
        _finito_no_negativo(inicio_s, "inicio de avería de flota")
        _exigir(math.isfinite(duracion_s) and duracion_s > 0.0, "duración de avería de flota")
    for grupo, ley in o.leyes_flota.items():
        _validar_ley(ley)
        _exigir(
            o.flota.get(grupo) and ley.reloj == RELOJ_OPERATIVO and grupo in o.rng_flota,
            "ley de una subflota sin vehículos contados, sin horas de misión o sin generador",
        )
    for grupo, (vehiculos, cambio_s) in o.reservas_flota.items():
        _exigir(grupo in o.leyes_flota and _entero_no_negativo(vehiculos), "reserva sin averías")
        _finito_no_negativo(cambio_s, "cambio al vehículo de reserva")
    for (familia, paso, tramo), maquina in o.colas_horarias.items():
        _exigir(
            tramo in range(len(o.cadenas.get((familia, paso), ())))
            and (maquina is None or maquina in parque),
            "cola horaria sin tramo o sin máquina",
        )


def _validar_turnos(rutas, parque, o: Opciones) -> None:
    """Rechaza turnos y frecuencias de calidad que el motor no puede aplicar."""
    _exigir(
        o.cadenas is not None and o.dotacion is not None,
        "los turnos exigen personal y manutención",
    )
    _exigir(math.isfinite(o.turno_s) and o.turno_s > 0, "turno")
    _exigir(0 <= o.solape_relevo_s <= o.turno_s, "solape fuera del turno")
    _exigir(math.isfinite(o.ventana[1]), "fin de ventana de turnos")
    _exigir(
        all(
            f in rutas and _entero_no_negativo(p) and p <= len(rutas[f])
            for f, p in o.auditorias
        ),
        "auditoría fuera de la ruta",
    )
    _exigir(
        all(list(c) == sorted(c) for c in (o.interrupcion_suministro or {}).values()),
        "Los cortes de suministro deben ir ordenados por inicio",
    )
    pausas = max((n for t in o.pausas_sin_relevo for n in t.values()), default=0)
    _exigir((pausas + 0.5) * o.pausa_sin_relevo_s <= o.turno_s, "las pausas sin relevo no caben en el turno")
    frecuencias = [a.cada for lista in o.auditorias.values() for a in lista]
    frecuencias += [r.cada for r in o.retornos_calidad]
    _exigir(
        all(map(_entero_positivo, (*frecuencias, o.agrupacion_traslado_lab))),
        "las frecuencias y agrupaciones de calidad deben ser enteras positivas",
    )
    _exigir((o.calibracion_cmm_cada_s or 0) >= 0, "calibración")
    _exigir(
        all(
            r.familia in rutas
            and _entero_no_negativo(r.paso_destino)
            and _entero_no_negativo(r.paso_deteccion)
            and r.paso_destino <= r.paso_deteccion < len(rutas[r.familia])
            for r in o.retornos_calidad
        ),
        "retorno de calidad fuera de la ruta",
    )
    # Tras la cadena de entrada está la recepción del bruto. Calidad devuelve la pieza a una
    # operación que pueda recuperarla, no a recepción.
    _exigir(
        all(r.paso_destino or (r.familia, 0) not in o.cadenas for r in o.retornos_calidad),
        "un retorno al primer paso no puede volver a pasar por el almacén",
    )
    for nombre in ("verificacion_s", "calentamiento_s", "cuarentena_interrumpidos_s"):
        por_recurso = getattr(o, nombre)
        _exigir(por_recurso.keys() <= parque.keys(), f"{nombre} fuera de parque")
        for segundos in por_recurso.values():
            _finito_no_negativo(segundos, nombre)


def _validar(rutas, parque, llegadas, o: Opciones) -> dict[str, str]:
    """Valida el caso completo y devuelve el grupo de personal de cada recurso."""
    _validar_rutas(rutas, parque, llegadas)
    if o.horizonte_s is not None:
        _finito_no_negativo(o.horizonte_s, "horizonte")
    _exigir(_entero_positivo(o.limite_eventos), "límite de eventos")
    politica = o.politica
    _validar_politica(politica)
    _exigir(
        not (politica.cv_proceso or politica.cv_preparacion)
        or o.rng_ciclos or o.rng_ciclos_por_clave,
        "falta el generador de ciclo",
    )
    leyes = politica.leyes_por_recurso or {}
    _exigir(
        not (politica.ley or leyes) or o.rng_fallos or o.rng_fallos_por_unidad,
        "falta el generador de fallo",
    )
    _exigir(parque.keys() >= leyes.keys(), "ley de fallo fuera de parque")
    _exigir(
        all(0 <= f.unidad < parque.get(f.recurso, 0) for f in politica.fallos)
        and all(
            _entero_no_negativo(p[1]) and p[1] < parque.get(p[0], 0)
            for p in o.paradas_fijadas
        ),
        "fallo fuera de parque",
    )
    for recurso, respaldo in o.respaldos.items():
        _exigir(len(respaldo) in (2, 3), "respaldo de una sola máquina")
        cambio_s, parte, *resto = respaldo
        _finito_no_negativo(cambio_s, "cambio al respaldo")
        _exigir(parque.get(recurso) == 1 and 0 < parte <= 1, "respaldo de una sola máquina")
        if resto:
            _exigir(
                o.cadenas is not None and resto[0] in o.flota,
                "flota de reserva del respaldo desconocida",
            )
    _exigir(all(math.isfinite(t) and t >= 0 for t in o.cortes_s), "corte")
    pasos = [paso.recurso for ruta in rutas.values() for paso in ruta]
    _exigir(
        all(
            _entero_positivo(piezas) and parque.get(recurso, 0) >= pasos.count(recurso)
            for recurso, piezas in o.campanas.items()
        ),
        "un recurso con campañas necesita una unidad por paso",
    )
    _exigir(
        o.cuna_cambio.keys() <= o.campanas.keys()
        and all(_entero_positivo(n) for n in o.cuna_cambio.values()),
        "cuna de cambio en un recurso sin campañas",
    )
    grupos = _validar_personal(rutas, parque, o)
    for base, nombres in (("cadenas", _DE_MANUTENCION), ("turno_s", _DE_TURNOS)):
        sobran = [n for n in nombres if getattr(o, base) is None and getattr(o, n)]
        _exigir(not sobran, f"opciones sin efecto si falta {base}: {sobran}")
    if o.cadenas is not None:
        _validar_manutencion(rutas, parque, o)
    if o.turno_s is not None:
        _validar_turnos(rutas, parque, o)
    return grupos


# Codificación del caso.

# Cambiar junto con VERSION_FORMATO en caso.cpp si cambia el caso o el resultado.
_VERSION_FORMATO = 14


def _normalizar_nodo_fisico(nodo: str, mapa: Mapping[str, str] | None) -> str:
    """Normaliza un nodo lógico a su nodo físico del grafo."""
    if mapa and nodo in mapa:
        return mapa[nodo]
    base = nodo.split(":", 1)[0]
    if base in ("OP-60", "OP-110"):
        return "OP-60-110"
    return base


class _Caso:
    """Escribe el caso como lista de números, en el orden en que lo lee ``caso.cpp``."""

    def __init__(self, rutas, parque, llegadas, grupos, o: Opciones):
        """Numera los nombres y codifica cada bloque de datos."""
        self.rutas, self.parque, self.grupos, self.o = rutas, parque, grupos, o
        self.familias = [f for f in FAMILIAS if f in rutas]
        self.instantes = {ll.familia: _instantes(ll, o) for ll in llegadas}
        self.recurso = {nombre: i for i, nombre in enumerate(parque)}
        self.primera_unidad = {}
        self.unidades = []
        for nombre, n in parque.items():
            self.primera_unidad[nombre] = len(self.unidades)
            self.unidades += [(nombre, i) for i in range(n)]
        self.grupo = {nombre: i for i, nombre in enumerate(o.dotacion or ())}
        self.operaciones: list[str] = []
        self.sorteos: list[Callable] = []
        self._flujos: dict[tuple[int, str], int] = {}
        self.cadenas = o.cadenas or {}
        self.colas = [
            (f, paso, i) for (f, paso), c in self.cadenas.items() for i in range(len(c))
        ]
        extremos = [
            n for c in self.cadenas.values() for t in c for n in (t.origen, t.destino)
        ]
        self.nodos = list(dict.fromkeys((*o.plazas, *extremos, *o.nodos_medidos)))
        matrices = o.matriz_vacio_flota_s or {}
        nodos_fis: list[str] = []
        if matrices:
            for m in matrices.values():
                for a, b in m:
                    nodos_fis.extend((a, b))
            for cadena in self.cadenas.values():
                for t in cadena:
                    if t.grupo in matrices:
                        nodos_fis.append(_normalizar_nodo_fisico(t.origen, o.nodo_fisico_por_nodo))
                        nodos_fis.append(_normalizar_nodo_fisico(t.destino, o.nodo_fisico_por_nodo))
                        if t.pila_vacios > 0:
                            fin_v = t.nodo_fin_vacio or t.origen
                            nodos_fis.append(_normalizar_nodo_fisico(fin_v, o.nodo_fisico_por_nodo))
        self.nodos_fisicos = list(dict.fromkeys(nodos_fis))
        self.auditorias, self.equipos, self.por_etapa = self._numerar_auditorias()

        cuerpo = self._plantilla() + self._rutas() + self._averias()
        if o.cadenas is not None:
            cuerpo += self._manutencion()
        if o.turno_s is not None:
            cuerpo += self._laboratorio() + self._calendario()
        politica = o.politica
        self.datos = [
            _VERSION_FORMATO,
            math.inf if o.horizonte_s is None else o.horizonte_s,
            o.limite_eventos,
            o.comprobar,
            o.conservar_intervalos,
            o.registrar_traza,
            o.dotacion is not None,
            o.cadenas is not None,
            o.turno_s is not None,
            politica.mantenedores,
            len(self.sorteos),
            *_lista(sorted(o.cortes_s)),
            *cuerpo,
        ]

    def _flujo(self, generador, distribucion: str) -> int:
        """Numera el flujo de sorteos de un generador, o -1 si no hay."""
        if generador is None:
            return -1
        clave = id(generador), distribucion
        if clave not in self._flujos:
            self._flujos[clave] = len(self.sorteos)
            self.sorteos.append(getattr(generador, distribucion))
        return self._flujos[clave]

    def ley(self, recurso: str) -> LeyFallo | None:
        politica = self.o.politica
        leyes = politica.leyes_por_recurso
        return politica.ley if leyes is None else leyes.get(recurso)

    def _flujos_averia(self, generador, ley: LeyFallo | None) -> list[int]:
        """Flujos de tiempo hasta el fallo, reparación lognormal y tipo, si hacen falta."""
        tipos = _tipos(ley) if ley else ()
        lognormal = any(t.sigma_reparacion is not None for t in tipos)
        return [
            self._flujo(generador, "standard_exponential"),
            self._flujo(generador, "standard_normal") if lognormal else -1,
            self._flujo(generador, "random") if len(tipos) > 1 else -1,
        ]

    def _plantilla(self) -> list:
        """Grupos de personal, recursos con sus unidades y tiempos a pie."""
        o = self.o
        datos = [len(self.grupo)]
        for g in self.grupo:
            datos.append(o.dotacion[g])
        datos.append(len(self.parque))
        for nombre, n in self.parque.items():
            datos += [
                n,
                self.grupo.get(self.grupos.get(nombre), -1),
                _entero((o.cola_max or {}).get(nombre)),
                _entero(o.campanas.get(nombre)),
                o.cuna_cambio.get(nombre, 0),
            ]
            for i in range(n):
                generador = (
                    o.rng_fallos
                    if o.rng_fallos_por_unidad is None
                    else o.rng_fallos_por_unidad.get((nombre, i))
                )
                datos += self._flujos_averia(generador, self.ley(nombre))
        if self.grupo:
            datos += [
                o.tiempos_a_pie_s.get((origen, destino), 0.0)
                for destino in self.parque
                for origen in self.parque
            ]
            recursos = list(self.parque)
            for g in self.grupo:
                puestos = o.puestos_fijos.get(g, ())
                datos += [len(puestos), *map(recursos.index, puestos)]
        return datos

    def _rutas(self) -> list:
        """Llegadas, pasos, suboperaciones y fases de cada familia."""
        o, politica = self.o, self.o.politica
        contadores: dict[tuple[str, str], int] = {}
        orden = sorted(self.familias)
        datos: list = [len(self.familias)]
        for familia in self.familias:
            datos += [orden.index(familia), *_lista(self.instantes.get(familia, ()))]
            datos.append(len(self.rutas[familia]))
            for i, paso in enumerate(self.rutas[familia]):
                generador = (
                    o.rng_ciclos
                    if o.rng_ciclos_por_clave is None
                    else o.rng_ciclos_por_clave.get((familia, paso.recurso))
                )
                datos += [
                    self.recurso[paso.recurso],
                    paso.piezas_ciclo,
                    self._flujo(generador, "standard_normal"),
                    (o.traslados or {}).get((familia, i), 0.0),
                    len(paso.suboperaciones),
                ]
                for sub in paso.suboperaciones:
                    contador = contadores.setdefault(
                        (paso.recurso, sub.grupo), len(contadores)
                    )
                    fases = self.o.fases[sub.id] if self.grupo else ()
                    datos += [
                        len(self.operaciones),
                        contador,
                        sub.lote_preparacion,
                        *_tiempo(sub.preparacion_s, politica.cv_preparacion),
                        *_tiempo(sub.proceso_s, politica.cv_proceso),
                        len(fases),
                    ]
                    for fase in fases:
                        datos += [fase.duracion_s, fase.manual]
                    self.operaciones.append(sub.id)
        return [len(contadores), *datos]

    def _averias(self) -> list:
        """Leyes de fallo por recurso y fallos explícitos."""
        politica = self.o.politica
        datos = _lista(self.recurso[r] for r in sorted(self.parque))
        for recurso in self.parque:
            datos += _codificar_ley(self.ley(recurso))
        flota = {grupo: i for i, grupo in enumerate(self.o.flota)}
        for recurso in self.parque:
            respaldo = self.o.respaldos.get(recurso)
            if respaldo is None:
                datos.append(math.nan)
            else:
                cambio_s, parte, *resto = respaldo
                datos += [cambio_s, parte, flota[resto[0]] if resto else -1]
        datos.append(len(politica.fallos))
        for f in politica.fallos:
            unidad = self.primera_unidad[f.recurso] + f.unidad
            datos += [unidad, f.inicio_s, f.reparacion_s]
        return datos

    def _manutencion(self) -> list:
        """Ventana, plazas, flota, tramos, matriz de vacío y registros horarios."""
        o = self.o
        matrices = o.matriz_vacio_flota_s or {}
        datos = [
            *o.ventana,
            o.permitir_ultima_carga_parcial,
            o.duracion_recarga_s,
            _real(o.espera_max_despacho_s),
            len(self.nodos_fisicos),
        ]
        medidos = set(o.nodos_medidos)
        datos.append(len(self.nodos))
        for nodo in self.nodos:
            datos += [_entero(o.plazas.get(nodo)), nodo in medidos]
        idx_fis = {nodo: i for i, nodo in enumerate(self.nodos_fisicos)}
        origenes_por_flota: dict[str, list[int]] = {g: [] for g in o.flota}
        for familia, paso, i in self.colas:
            t = self.cadenas[familia, paso][i]
            if t.grupo in matrices:
                nf = idx_fis[_normalizar_nodo_fisico(t.origen, o.nodo_fisico_por_nodo)]
                if nf not in origenes_por_flota[t.grupo]:
                    origenes_por_flota[t.grupo].append(nf)
        datos.append(len(o.flota))
        for grupo, medios in o.flota.items():
            pct = (o.recarga_flota_pct or {}).get(grupo, 0.0)
            umbral = math.nan
            if pct > 0.0:
                # El núcleo acumula trabajo de toda la flota (sin posición) o por vehículo (con
                # posición); en ambos casos el umbral es duracion * (1 - p) / p.
                umbral = o.duracion_recarga_s * (1.0 - pct) / pct
            con_posicion = grupo in matrices
            datos += [_entero(medios), umbral, con_posicion]
            datos.append(_entero(o.cargadores_flota.get(grupo)))
            if con_posicion:
                origenes = origenes_por_flota[grupo] or [0]
                for vid in range(medios):
                    datos.append(origenes[vid % len(origenes)])
                matriz = matrices[grupo]
                for a in self.nodos_fisicos:
                    for b in self.nodos_fisicos:
                        if a == b:
                            datos.append(matriz.get((a, b), 0.0))
                        else:
                            if (a, b) in matriz:
                                datos.append(matriz[a, b])
                            else:
                                datos.append(0.0)
        numero = {nodo: i for i, nodo in enumerate(self.nodos)}
        flota = {grupo: i for i, grupo in enumerate(self.o.flota)}
        datos.append(len(self.colas))
        for familia, paso, i in self.colas:
            cadena = self.cadenas[familia, paso]
            t = cadena[i]
            con_pos = t.grupo in matrices
            if con_pos:
                orig_fis = idx_fis[_normalizar_nodo_fisico(t.origen, o.nodo_fisico_por_nodo)]
                dest_fis = idx_fis[_normalizar_nodo_fisico(t.destino, o.nodo_fisico_por_nodo)]
                fin_v = (
                    idx_fis[_normalizar_nodo_fisico(t.nodo_fin_vacio or t.origen, o.nodo_fisico_por_nodo)]
                    if t.pila_vacios > 0
                    else -1
                )
                # Verificar que todos los pares necesarios existen si la flota tiene matriz.
                matriz = matrices[t.grupo]
                for nodo_a in (self.nodos_fisicos[dest_fis], *( [self.nodos_fisicos[fin_v]] if fin_v >= 0 else [])):
                    for orig_b in origenes_por_flota[t.grupo]:
                        nodo_b = self.nodos_fisicos[orig_b]
                        if nodo_a != nodo_b and (nodo_a, nodo_b) not in matriz:
                            raise ValueError(
                                f"Falta tiempo de aproximación vacía ({nodo_a}, {nodo_b}) en flota {t.grupo}"
                            )
            else:
                orig_fis = dest_fis = fin_v = -1
            datos += [
                self.familias.index(familia),
                paso,
                i,
                i + 1 == len(cadena),
                numero[t.origen],
                numero[t.destino],
                flota[t.grupo],
                t.carga,
                t.ida_s,
                t.retorno_s,
                t.recogida_s,
                t.deposito_s,
                t.espera_destino_s,
                _real(o.espera_carga_max_s.get((familia, paso))),
                _entero(o.tope_en_paso.get((familia, paso))),
                orig_fis,
                dest_fis,
                fin_v,
                t.devolucion_vacio_s,
                t.pila_vacios,
            ]
        datos.append(len(o.averias_flota))
        for grupo, vehiculo, inicio_s, duracion_s in o.averias_flota:
            datos += [flota[grupo], vehiculo, inicio_s, duracion_s]
        for grupo in o.flota:
            ley = o.leyes_flota.get(grupo)
            datos += self._flujos_averia(o.rng_flota.get(grupo), ley)
            datos += _codificar_ley(ley)
            datos += o.reservas_flota.get(grupo, (0, 0.0))
        datos.append(len(o.colas_horarias))
        for cola, maquina in o.colas_horarias.items():
            datos += [self.colas.index(cola), _entero(self.recurso.get(maquina))]
        return datos

    def _numerar_auditorias(self):
        """Numera auditorías y equipos. Las iguales de una familia comparten contador."""
        auditorias: dict[tuple[str, Auditoria], int] = {}
        por_etapa = {
            (familia, paso): [
                auditorias.setdefault((familia, a), len(auditorias)) for a in lista
            ]
            for (familia, paso), lista in self.o.auditorias.items()
        }
        equipos = list(dict.fromkeys((CMM, *(a.equipo for _, a in auditorias))))
        return auditorias, equipos, por_etapa

    def _laboratorio(self) -> list:
        """Laboratorio, retención de fin de línea y calidad."""
        o = self.o
        con_calibracion = o.calibracion_cmm_cada_s and o.calibracion_cmm_duracion_s > 0
        datos = [
            self._flujo(o.rng_lab, "random"),
            o.agrupacion_traslado_lab,
            o.tiempo_traslado_grupo_lab_s,
            o.atencion_cierre_lab_s,
            o.tasa_repeticion_lab,
            o.calibracion_cmm_cada_s if con_calibracion else math.nan,
            o.calibracion_cmm_duracion_s,
            _real(o.averia_cmm_inicio_s),
            o.averia_cmm_duracion_s,
            len(self.equipos),
            len(self.auditorias),
        ]
        for familia, a in self.auditorias:
            equipo = self.equipos.index(a.equipo)
            datos += [
                self.familias.index(familia),
                equipo,
                a.cada,
                a.equipo_s,
                a.tecnico_s,
            ]
        for familia in self.familias:
            datos += [
                _entero((o.retencion_max or {}).get(familia)),
                (o.desecho_cada or {}).get(familia, 0),
            ]
            for paso in range(len(self.rutas[familia]) + 1):
                datos += _lista(self.por_etapa.get((familia, paso), ()))
        datos.append(len(o.retornos_calidad))
        for r in o.retornos_calidad:
            datos += [
                self.familias.index(r.familia),
                r.paso_deteccion,
                r.paso_destino,
                r.cada,
                r.cuarentena_s + r.tiempo_extra_s,
                r.por_lote,
            ]
        return datos

    def _calendario(self) -> list:
        """Turnos, pausa, técnicos, preventivo, bajas y paradas fijadas."""
        o = self.o
        cierre_s, reapertura_s = o.pausa_calendario or (math.nan, math.nan)
        sin_admision = pausa_admision(o.pausa_calendario, o.antelacion_cierre_s)
        datos = [
            o.turno_s,
            o.solape_relevo_s,
            sin_admision[0] if sin_admision else math.nan,
            cierre_s,
            reapertura_s,
            bool(o.tecnicos),
            self._flujo(o.rng_mantenimiento, "random"),
            o.reparto_mecanico,
            o.desplazamiento_mantenedor_s,
        ]
        bloques, duracion_s, fin_s = o.preventivo or (0, 0.0, o.ventana[1])
        datos += [fin_s, duracion_s, bloques]
        datos += [(o.tecnicos or {}).get(t, 0) for t in TECNICOS]
        for orden in ORDEN_TECNICOS.values():
            datos += _lista(map(TECNICOS.index, orden))
        datos += [o.pausa_sin_relevo_s, len(o.bajas_turnos)]
        for bajas, pausas in zip(
            o.bajas_turnos, o.pausas_sin_relevo or [{}] * len(o.bajas_turnos), strict=True
        ):
            datos += _lista(bajas.get(g, 0) for g in self.grupo)
            datos += _lista(bajas.get(t, 0) for t in TECNICOS)
            datos += _lista(pausas.get(g, 0) for g in self.grupo)
        datos.append(len(o.paradas_fijadas))
        for recurso, unidad, inicio_s, parada_s, *preventiva in o.paradas_fijadas:
            datos += [
                self.primera_unidad[recurso] + unidad,
                inicio_s,
                parada_s,
                bool(preventiva and preventiva[0]),
            ]
        datos += o.corte_electrico or (math.nan, 0.0)
        datos += _lista(aplicar_pausa(t, o.pausa_calendario) for t in o.aperturas_s)
        for recurso in self.parque:
            datos += [
                o.verificacion_s.get(recurso, 0.0),
                o.calentamiento_s.get(recurso, 0.0),
                o.cuarentena_interrumpidos_s.get(recurso, math.nan),
            ]
        return datos


def _codificar_ley(ley: LeyFallo | None) -> list:
    """Ley y sus tipos en el orden en que los lee ``leer_ley``."""
    if ley is None:
        return [math.nan]
    tipos = _tipos(ley)
    datos = [
        ley.media_ttf_s,
        ley.max_fallos_por_unidad,
        ley.reloj == RELOJ_OPERATIVO,
        len(tipos),
    ]
    acumulada = 0.0
    for i, t in enumerate(tipos, 1):
        acumulada += t.peso
        sigma, variable_s = t.sigma_reparacion, t.media_reparacion_s - t.fija_s
        datos += [
            t.fija_s,
            variable_s,
            math.nan if sigma is None else math.log(variable_s) - 0.5 * sigma * sigma,
            _real(sigma),
            1.0 if i == len(tipos) else acumulada,
            _real(t.mecanica),
            _real(t.trabajo_inicial_s),
            t.trabajo_final_s,
            t.rearranque_s,
            _real(t.apartado_s),
        ]
    return datos


def _entero(n: int | None) -> int:
    return -1 if n is None else n


def _real(x: float | None) -> float:
    return math.nan if x is None else x


def _lista(valores) -> list:
    valores = list(valores)
    return [len(valores), *valores]


def _tiempo(media: float, cv: float) -> tuple[float, float, float]:
    """Media y parámetros ``(centro, sigma)`` de la lognormal; sin sigma no se sortea."""
    if media == 0 or cv == 0:
        return media, math.nan, math.nan
    varianza = math.log1p(cv * cv)
    return media, math.log(media) - 0.5 * varianza, math.sqrt(varianza)


# Lectura del resultado.


class _Lector:
    """Recorre el resultado en el orden en que lo escribe ``medida.cpp``."""

    def __init__(self, datos: list[float]):
        if not datos or datos[0] != _VERSION_FORMATO:
            raise RuntimeError("Versión incompatible del resultado")
        self.datos, self.leidos = datos, 1

    def reales(self, n: int) -> list[float]:
        desde = self.leidos
        if n < 0 or n > len(self.datos) - desde:
            raise RuntimeError("Longitud inválida o resultado incompleto")
        self.leidos += n
        return self.datos[desde : self.leidos]

    def enteros(self, n: int) -> list[int]:
        return [_entero_resultado(x) for x in self.reales(n)]

    def cantidad(self) -> int:
        (n,) = self.enteros(1)
        if n < 0 or n > len(self.datos) - self.leidos:
            raise RuntimeError("Longitud inválida en el resultado")
        return n

    def lista(self) -> list[float]:
        return self.reales(self.cantidad())

    def tabla(self, claves, columnas: int, leer) -> list[dict]:
        """Lee una fila por clave y devuelve un diccionario por columna."""
        filas = [leer(columnas) for _ in claves]
        return [
            dict(zip(claves, c, strict=True)) for c in zip(*filas, strict=True)
        ] or [{} for _ in range(columnas)]


def _entero_resultado(x: float) -> int:
    if not x.is_integer():
        raise RuntimeError("Entero inválido en el resultado")
    return int(x)


def _presentes(tabla: dict, minimo: int = 1) -> dict:
    """Deja solo las claves que llegaron a registrarse."""
    return {k: v for k, v in tabla.items() if v >= minimo}


def _leer(datos: list[float], caso: _Caso, o: Opciones) -> Resultado:
    """Devuelve los nombres al resultado del núcleo."""
    e, r = _Lector(datos), {}
    pendiente = _leer_totales(e, r)
    _leer_recursos(e, caso, r)
    _leer_laboratorio(e, caso, o, r)
    for campo in (
        "inicios_reparacion_s",
        "fines_reparacion_s",
        "espera_agrupacion_lab_s",
        "espera_lab_s",
        "tiempo_liberacion_lote_s",
    ):
        r[campo] = e.lista()
    r["paradas_hechas"] = []
    for _ in range(e.cantidad()):
        unidad, pedida, fin, dur, preventiva = e.reales(5)
        r["paradas_hechas"].append(
            (*caso.unidades[int(unidad)], pedida, fin, dur, bool(preventiva))
        )
    _leer_familias(e, caso, r)
    recursos, grupos = list(caso.parque), list(caso.grupo)
    r["traza_personal"] = tuple(
        _leer_traza(e, caso, recursos, grupos) for _ in range(e.cantidad())
    )
    medios = _leer_manutencion(e, caso, o, r)
    r["instantaneas_cortes"] = tuple(
        _leer_corte(e, caso, o) for _ in range(e.cantidad())
    )
    r["pendiente"] = {"en curso": r["en_curso"], "medios": medios, **pendiente}
    if e.leidos != len(datos):
        raise RuntimeError("Sobran datos del resultado")
    return Resultado(**r)


def _leer_totales(e: _Lector, r: dict) -> dict[str, int]:
    """Totales de la réplica. Devuelve lo que queda pendiente en laboratorio y mantenimiento."""
    (
        r["makespan_s"],
        r["reparacion_s"],
        r["espera_mantenimiento_s"],
        r["caminata_s"],
        r["preventivo_ejecutado_s"],
        r["traslado_lab_s"],
        r["trabajo_tecnico_lab_s"],
        *vaciados,
    ) = e.reales(9)
    r["fin_vaciado_pausa_s"], r["fin_vaciado_s"] = (
        None if math.isnan(t) else t for t in vaciados
    )
    (
        r["eventos_procesados"],
        r["fallos"],
        r["pico_cola_mantenimiento"],
        sin_tecnico,
        r["pico_lab"],
        r["viajes_lab"],
        r["calibraciones_cmm"],
        r["lotes_repetidos"],
        en_ensayo,
        cola_lab,
        sin_agrupar,
        traslados,
        r["pico_cuarentena"],
        r["max_fallos_por_unidad_observado"],
    ) = e.enteros(14)
    return {
        "lotes en ensayo": en_ensayo,
        "cola de laboratorio": cola_lab,
        "muestras sin agrupar": sin_agrupar,
        "traslados de laboratorio": traslados,
        "cola de mantenimiento": sin_tecnico,
    }


# Campos de ``Resultado`` y ``InstantaneaCorte`` en el orden de ``Acumulados`` en ``motor.hpp``.
_ACUMULADOS = (
    "preparacion_s",
    "proceso_s",
    "bloqueo_s",
    "reparacion_por_recurso_s",
    "espera_mantenimiento_por_recurso_s",
    "espera_personal_s",
    "reserva_personal_s",
)


def _leer_acumulados(e: _Lector, caso: _Caso) -> dict[str, dict[str, float]]:
    """Tiempos por recurso; los de personal, vacíos sin dotación."""
    tablas = e.tabla(list(caso.parque), len(_ACUMULADOS), e.reales)
    acumulados = dict(zip(_ACUMULADOS, tablas, strict=True))
    if not caso.grupo:
        acumulados |= {"espera_personal_s": {}, "reserva_personal_s": {}}
    return acumulados


def _leer_recursos(e: _Lector, caso: _Caso, r: dict) -> None:
    """Acumulados por recurso, por grupo de personal y por especialidad."""
    recursos = list(caso.parque)
    r |= _leer_acumulados(e, caso)
    r["preventivo_fijado_por_recurso_s"], r["ocupado_por_recurso_s"] = e.tabla(recursos, 2, e.reales)
    r["fallos_por_recurso"], demoradas, pico_cola, en_tope = e.tabla(
        recursos, 4, e.enteros
    )
    r["peticiones_demoradas"] = demoradas if caso.grupo else {}
    r["pico_cola_recurso"] = _presentes(pico_cola)
    r["unidades_en_tope_fallos_por_recurso"] = _presentes(en_tope)
    leyes = {recurso: caso.ley(recurso) for recurso in recursos}
    por_tipo = {recurso: _leer_tipos(e, ley) for recurso, ley in leyes.items() if ley}
    r["fallos_por_tipo"] = {q: n for q, n in por_tipo.items() if leyes[q].tipos}
    r["caminata_por_grupo_s"], pico_personal = e.tabla(caso.grupo, 2, e.reales)
    r["pico_cola_personal"] = {
        g: int(n) for g, n in _presentes(pico_personal, minimo=0).items()
    }
    esperas, averias = e.tabla(ORDEN_TECNICOS, 2, e.reales)
    r["espera_mant_por_especialidad_s"] = _presentes(esperas, minimo=0)
    r["fallos_por_especialidad"] = {t: int(n) for t, n in _presentes(averias).items()}


def _leer_tipos(e: _Lector, ley: LeyFallo) -> dict[str, int]:
    tipos = _tipos(ley)
    return dict(zip((t.nombre for t in tipos), e.enteros(len(tipos)), strict=True))


def _leer_laboratorio(e: _Lector, caso: _Caso, o: Opciones, r: dict) -> None:
    """Uso de los equipos de laboratorio y piezas devueltas en cada puerta de calidad."""
    equipos = caso.equipos if o.turno_s is not None else ()
    ocupacion, pico_equipo = e.tabla(equipos, 2, e.reales)
    r["ocupacion_equipo_lab_s"] = _presentes(ocupacion, minimo=0)
    r["pico_lab_por_equipo"] = {q: int(n) for q, n in _presentes(pico_equipo).items()}
    puertas = r["retrabajos_por_puerta"] = {}
    for regla in o.retornos_calidad:
        (piezas,) = e.enteros(1)
        if piezas:
            sufijo = "(lote)" if regla.por_lote else ""
            puerta = (
                f"{regla.familia}:{regla.paso_deteccion}->{regla.paso_destino}{sufijo}"
            )
            puertas[puerta] = puertas.get(puerta, 0) + piezas


def _leer_familias(e: _Lector, caso: _Caso, r: dict) -> None:
    """Medias, salidas y picos por familia, con cero en las que no tienen ruta."""
    for campo in ("espera_media_s", "formacion_media_s", "sobre_recurso_s"):
        r[campo] = dict.fromkeys(FAMILIAS, 0.0)
    r["bloqueo_retencion_s"] = dict.fromkeys(FAMILIAS, 0.0)
    enteros = ("terminadas", "pico_wip", "pico_retencion", "desechadas_al_corte")
    for campo in enteros:
        r[campo] = dict.fromkeys(FAMILIAS, 0)
    r["bloqueos_retencion"], r["desechadas_por_familia"] = {}, {}
    r["salidas_piezas"] = dict.fromkeys(FAMILIAS, ())
    r["fines_proceso"] = {f: [] for f in FAMILIAS}
    r["espera_personal_pieza_s"], r["averia_pieza_s"], r["intervalos"] = {}, {}, {}
    creadas = 0
    for f in caso.familias:
        (
            r["espera_media_s"][f],
            r["formacion_media_s"][f],
            r["sobre_recurso_s"][f],
            r["bloqueo_retencion_s"][f],
        ) = e.reales(4)
        (
            creadas_familia,
            r["terminadas"][f],
            r["pico_wip"][f],
            r["pico_retencion"][f],
            bloqueos,
            desechadas,
            r["desechadas_al_corte"][f],
        ) = e.enteros(7)
        creadas += creadas_familia
        if bloqueos:
            r["bloqueos_retencion"][f] = bloqueos
        if desechadas:
            r["desechadas_por_familia"][f] = desechadas
        r["salidas_piezas"][f] = tuple(
            (int(i), llegada, fin)
            for i, llegada, fin in batched(e.lista(), 3, strict=True)
        )
        for campo in ("espera_personal_pieza_s", "averia_pieza_s"):
            r[campo].update(
                ((f, int(i)), t) for i, t in batched(e.lista(), 2, strict=True)
            )
        r["fines_proceso"][f] = e.lista()
        operaciones: dict[tuple[str, int], list] = {}
        for i, op, inicio, fin, unidad in batched(e.lista(), 5, strict=True):
            operaciones.setdefault((f, int(i)), []).append(
                (caso.operaciones[int(op)], inicio, fin, int(unidad))
            )
        r["intervalos"].update((k, tuple(v)) for k, v in operaciones.items())
    r["en_curso"] = creadas - sum(r["terminadas"].values())


def _leer_traza(e: _Lector, caso: _Caso, recursos, grupos) -> dict:
    """Fase manual atendida, con su solicitud, inicio y fin."""
    recurso, unidad, grupo, persona, operacion, es_prep = e.enteros(6)
    solicitud, inicio, fin = e.reales(3)
    return {
        "recurso": recursos[recurso],
        "grupo": grupos[grupo],
        "persona": persona,
        "unidad": unidad,
        "operacion": caso.operaciones[operacion] + (":prep" if es_prep else ""),
        "solicitud_s": solicitud,
        "inicio_s": inicio,
        "fin_s": fin,
    }


def _leer_manutencion(e: _Lector, caso: _Caso, o: Opciones, r: dict) -> int:
    """Viajes, esperas y nodos en la ventana de medida. Devuelve los medios en marcha."""
    (en_transito,) = e.enteros(1)
    bloqueo, inactividad, sin_medio = e.tabla(list(caso.parque), 3, e.reales)
    uso, recarga = e.tabla(o.flota, 2, e.reales)
    recargas, ocupados = e.tabla(o.flota, 2, e.enteros)
    reservado, entregado, final, medido = e.tabla(caso.nodos, 4, e.enteros)
    esperas = e.tabla(caso.colas, 4, e.reales)
    viajes, pico = e.tabla(caso.colas, 2, e.enteros)
    r["recargas_flota"] = _presentes(recargas)
    r["tiempo_recarga_flota_s"] = {g: recarga[g] for g in r["recargas_flota"]}
    r["pico_nodos_medidos"] = _presentes(medido, minimo=0)
    r["pico_cola_transporte"] = _presentes(pico)
    r["cola_horaria"] = {}
    for cola in o.colas_horarias:
        (primera,) = e.enteros(1)
        r["cola_horaria"][cola] = {primera + i: int(n) for i, n in enumerate(e.lista())}
    flota_desglose = {}
    aproximacion_od = {}
    r["averias_por_flota"], en_tope = {}, []
    for g in o.flota:
        if e.enteros(1)[0]:
            en_tope.append(g)
        if g in o.leyes_flota:
            r["averias_por_flota"][g] = _leer_tipos(e, o.leyes_flota[g])
        cargado, dev_vacio, aprox_vacia, averia, espera_cargador = e.reales(5)
        (pico_rec,) = e.enteros(1)
        (n_pares,) = e.enteros(1)
        conteos = {}
        for _ in range(n_pares):
            a, b, cnt = e.enteros(3)
            conteos[f"{caso.nodos_fisicos[a]}->{caso.nodos_fisicos[b]}"] = cnt
        flota_desglose[g] = {
            "cargado_s": cargado,
            "devolucion_vacio_s": dev_vacio,
            "aproximacion_vacia_s": aprox_vacia,
            "recarga_s": recarga[g],
            "espera_cargador_s": espera_cargador,
            "averia_s": averia,
            "pico_recargas_simultaneas": pico_rec,
        }
        if conteos:
            aproximacion_od[g] = conteos
    r["flotas_en_tope_fallos"] = tuple(en_tope)
    r["manutencion"] = None
    if o.cadenas is None:
        return 0
    duracion = o.ventana[1] - o.ventana[0]
    nombres = (
        "espera_agrupacion_s",
        "sin_medio_s",
        "sin_destino_s",
        "sin_medio_ni_destino_s",
    )
    r["manutencion"] = {
        "tramos": {
            c: {
                **{n: t[c] for n, t in zip(nombres, esperas, strict=True)},
                "viajes": viajes[c],
            }
            for c in caso.colas
        },
        "bloqueo_s": bloqueo,
        "inactividad_sin_lote_s": inactividad,
        "inactividad_con_carga_sin_medio_s": sin_medio,
        "flota_ocupacion_s": uso,
        "flota_utilizacion": {
            g: None if n is None else uso[g] / (n * duracion) for g, n in o.flota.items()
        },
        "flota_desglose": flota_desglose,
        "aproximacion_vacia_od": aproximacion_od,
        "pico_reservado": {n: reservado[n] for n in o.plazas},
        "pico_entregado": {n: entregado[n] for n in o.plazas},
        "ocupacion_final": {n: final[n] for n in o.plazas},
        "piezas_transporte_final": en_transito,
    }
    return sum(ocupados.values())


def _leer_corte(e: _Lector, caso: _Caso, o: Opciones) -> InstantaneaCorte:
    """Acumulados y colas a la izquierda de un corte."""
    recursos = list(caso.parque)
    instante, reparacion, espera = e.reales(3)
    fallos, en_reparacion, en_espera, sin_tecnico, cola_lab, relevos = e.enteros(6)
    creadas = dict.fromkeys(FAMILIAS, 0)
    terminadas = dict.fromkeys(FAMILIAS, 0)
    for f in caso.familias:
        creadas[f], terminadas[f] = e.enteros(2)
    acumulados = _leer_acumulados(e, caso)
    fallos_recurso, demoradas, esperando = e.tabla(recursos, 3, e.enteros)
    peticiones = dict(zip(caso.grupo, e.enteros(len(caso.grupo)), strict=True))
    reservado = dict(zip(caso.nodos, e.enteros(len(caso.nodos)), strict=True))
    wip = {f: _leer_wip(e, caso.rutas[f]) for f in caso.familias}
    return InstantaneaCorte(
        instante_s=instante,
        entradas_por_familia=creadas,
        terminadas_por_familia=terminadas,
        wip_por_familia={f: n - terminadas[f] for f, n in creadas.items()},
        fallos=fallos,
        reparacion_s=reparacion,
        espera_mantenimiento_s=espera,
        en_reparacion=en_reparacion,
        en_espera_mantenimiento=en_espera,
        **acumulados,
        fallos_por_recurso=fallos_recurso,
        peticiones_demoradas=demoradas if caso.grupo else {},
        colas={
            "recurso": esperando,
            "personal": peticiones,
            "mantenimiento": sin_tecnico,
            "laboratorio": cola_lab,
            "retenidas": {
                f: w["retenidas_fin_linea"]
                for f, w in wip.items()
                if w["retenidas_fin_linea"]
            },
            "plazas_reservadas": {n: reservado[n] for n in o.plazas},
            "relevos": relevos,
            "wip_etapas": wip,
        },
    )


def _leer_wip(e: _Lector, ruta) -> dict:
    """Existencias en curso y caudales acumulados por etapa de una familia."""
    retenidas, directas, tras_retencion, cuarentena, final = e.enteros(5)
    etapas = []
    for i, paso in enumerate(ruta):
        entradas, salidas, *lugares = e.enteros(2 + len(LUGARES_WIP))
        etapas.append(
            {
                "paso": i + 1,
                "recurso": paso.recurso,
                "entradas": entradas,
                "salidas": salidas,
                **dict(zip(LUGARES_WIP, lugares, strict=True)),
                "wip_total": sum(lugares),
            }
        )
    return {
        "etapas": etapas,
        "retenidas_fin_linea": retenidas,
        "liberadas_directas": directas,
        "liberadas_retencion": tras_retencion,
        "cuarentena": cuarentena,
        "transporte_final": final,
    }


# Compilación y llamada.

_RAIZ = Path(__file__).resolve().parents[2]
_NUCLEO = Path(__file__).resolve().parent / "nucleo"
# Sin contracción de productos y sumas, los decimales no dependen del procesador.
_OPCIONES_CPP = ("-std=c++20", "-O3", "-g0", "-shared", "-ffp-contract=off")
_PEDIR = ctypes.CFUNCTYPE(
    ctypes.c_bool, ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.c_int
)
_EXP = ctypes.CFUNCTYPE(ctypes.c_double, ctypes.c_double)


def _compilar() -> Path:
    """Compila el núcleo en ``build/`` si no está ya para estas fuentes."""
    fuentes = sorted(_NUCLEO.glob("*.cpp"))
    huella = hashlib.sha256(" ".join(_OPCIONES_CPP).encode())
    for fuente in (*fuentes, _NUCLEO / "motor.hpp"):
        huella.update(fuente.read_bytes())
    sufijo = ".dll" if sys.platform == "win32" else ".so"
    destino = _RAIZ / "build" / f"motor-{huella.hexdigest()[:16]}{sufijo}"
    if destino.exists():
        return destino
    destino.parent.mkdir(exist_ok=True)
    # Varias corridas pueden compilar a la vez: cada una en su carpeta, y gana la primera.
    with tempfile.TemporaryDirectory(prefix="compilando-", dir=destino.parent) as carpeta:
        provisional = Path(carpeta) / destino.name
        orden = [sys.executable, "-m", "ziglang", "c++", *_OPCIONES_CPP]
        proceso = subprocess.run(
            [*orden, "-o", str(provisional), *map(str, fuentes)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proceso.returncode:
            raise RuntimeError(f"No se pudo compilar el motor:\n{proceso.stderr}")
        try:
            provisional.replace(destino)
        except PermissionError:
            if not destino.exists():  # En Windows no se sustituye una biblioteca en uso.
                raise
    return destino


@cache
def _biblioteca():
    """Carga el núcleo y la exponencial con la que NumPy sortea la lognormal."""
    nucleo = ctypes.CDLL(str(_compilar()))
    nucleo.simular.restype = ctypes.c_int
    nucleo.simular.argtypes = [
        ctypes.c_void_p,
        ctypes.c_size_t,
        _PEDIR,
        _EXP,
        ctypes.POINTER(ctypes.POINTER(ctypes.c_double)),
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_char_p,
        ctypes.c_size_t,
    ]
    nucleo.soltar.restype = None
    nucleo.soltar.argtypes = [ctypes.POINTER(ctypes.c_double)]
    matematica = ctypes.CDLL("ucrtbase" if sys.platform == "win32" else None)
    return nucleo, ctypes.cast(matematica.exp, _EXP)


def simular(rutas, parque, llegadas, **opciones) -> Resultado:
    """Simula una réplica con las ``Opciones`` dadas.

    ``rutas`` da los pasos de cada familia y ``parque``, las unidades de cada recurso.
    """
    o = Opciones(**opciones)
    # La validación y la codificación recorren estas entradas más de una vez.
    llegadas = tuple(llegadas)
    o.nodos_medidos = tuple(o.nodos_medidos)
    grupos = _validar(rutas, parque, llegadas, o)
    caso = _Caso(rutas, parque, llegadas, grupos, o)
    return _leer(_ejecutar(caso), caso, o)


def _ejecutar(caso: _Caso) -> list[float]:
    """Ejecuta el caso codificado y libera el resultado nativo tras copiarlo."""
    nucleo, exponencial = _biblioteca()
    fallo_sorteo = None

    def pedir(flujo, destino, bloque):
        # ctypes no propaga excepciones. El núcleo se detiene antes de usar el bloque.
        nonlocal fallo_sorteo
        try:
            caso.sorteos[flujo](out=np.ctypeslib.as_array(destino, (bloque,)))
        except BaseException as fallo:  # noqa: BLE001 - también se relanza KeyboardInterrupt
            fallo_sorteo = fallo
            return False
        return True

    datos = np.array(caso.datos, dtype=np.float64)
    salida = ctypes.POINTER(ctypes.c_double)()
    n = ctypes.c_size_t()
    error = ctypes.create_string_buffer(512)
    estado = nucleo.simular(
        datos.ctypes.data,
        len(datos),
        _PEDIR(pedir),
        exponencial,
        salida,
        n,
        error,
        len(error),
    )
    if estado:
        if fallo_sorteo is not None:
            raise fallo_sorteo
        excepcion = ValueError if estado == 1 else RuntimeError
        raise excepcion(error.value.decode(errors="replace"))
    try:
        return np.ctypeslib.as_array(salida, (n.value,)).tolist()
    finally:
        nucleo.soltar(salida)
