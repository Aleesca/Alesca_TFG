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
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from itertools import batched, cycle, islice, pairwise, product
from pathlib import Path

import numpy as np

FAMILIAS = ("CUL", "TAP", "CIG")
RELOJ_PARED = "pared"
RELOJ_OPERATIVO = "operativo"
LIMITE_EVENTOS_DEFECTO = 2_000_000
MAX_CV = 2.0
MAX_FALLOS_POR_UNIDAD = 2_000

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

    @property
    def preparacion_por_pieza_s(self) -> float:
        """Solo el prorrateo periódico. Los cambios de amarre se cobran al intervenir."""
        return self.preparacion_s / self.lote_preparacion if self.lote_preparacion else 0.0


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


@dataclass(frozen=True, slots=True)
class Cuadrillas:
    """Reparto de un grupo en cuadrillas, cada una con su tramo de máquinas.

    ``personas`` son las de cada cuadrilla con el grupo completo. Por cada una que falte (o sobre)
    en el turno, pierde (o gana) una la siguiente de ``ajuste``, que se recorre en círculo.
    ``maquinas`` da por recurso la cuadrilla que atiende a partir de cada unidad.
    """

    personas: Mapping[str, int]
    ajuste: Sequence[str]
    maquinas: Mapping[str, Sequence[tuple[int, str]]]

    def repartir(self, presentes: int) -> dict[str, int]:
        diferencia = presentes - sum(self.personas.values())
        cambios = Counter(islice(cycle(self.ajuste), abs(diferencia)))
        signo = 1 if diferencia > 0 else -1
        return {c: n + signo * cambios[c] for c, n in self.personas.items()}

    def de(self, recurso: str, unidad: int) -> str:
        return next(c for desde, c in reversed(self.maquinas[recurso]) if desde <= unidad)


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
    reparto_rotativo: bool = False
    reglaje_por_unidad: bool = False
    # Recursos con un amarre por paso, y piezas mínimas entre cambios. Las primeras unidades
    # tienen un paso fijo cada una; las demás cambian de paso pagando su preparación. La cola
    # máxima se aplica entonces a cada paso.
    campanas: Mapping[str, int] = field(default_factory=dict)
    escalonar_herramientas: bool = False
    recargas_preajustadas: tuple[str, ...] = ()
    # Suboperación -> (piezas por herramienta, segundos manuales de sustitución).
    reposicion_herramienta: Mapping[str, tuple[int, float]] = field(default_factory=dict)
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
    # Grupos cuyas personas solo atienden el tramo de su cuadrilla; el resto trabaja en común.
    cuadrillas: Mapping[str, Cuadrillas] = field(default_factory=dict)
    registrar_traza: bool = True
    registrar_eventos: bool = False  # Detalle para reproducir corridas completas.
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
    colas_horarias: Mapping[tuple[str, int, int], str | None] = field(default_factory=dict)

    # Espera tras la que sale una carga incompleta hacia ``(familia, paso)``, que la máquina
    # procesa sin esperar a completar su lote.
    espera_carga_max_s: Mapping[tuple[str, int], float] = field(default_factory=dict)
    # Piezas que admite ``(familia, paso)`` desde que salen hacia él hasta que un vehículo las
    # retira de su salida: hasta entonces no se le lleva otra carga.
    tope_en_paso: Mapping[tuple[str, int], int] = field(default_factory=dict)

    # Calendario por turnos, si se da su duración. Exige personal y manutención.
    turno_s: float | None = None
    solape_relevo_s: float = 0.0
    # Entre cada dos máquinas, dadas como ``(recurso, unidad)``.
    tiempos_a_pie_s: Mapping[tuple[tuple[str, int], tuple[str, int]], float] = field(
        default_factory=dict
    )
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
    corte_cmm: bool = False  # Suspende nuevos ensayos durante el corte común.
    # Vuelta a producción, por recurso. La primera pieza tras cada apertura y tras una parada
    # fijada no preventiva se comprueba en el puesto; en averías no eléctricas actúa como suelo
    # dentro de la reparación. Al abrir, la máquina se calienta antes.
    aperturas_s: Sequence[float] = ()  # Reloj productivo, sin la pausa.
    verificar_reglaje: bool = True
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
    auditorias: Mapping[tuple[str, int], Sequence[Auditoria]] = field(default_factory=dict)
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
    "corte_cmm",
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
    eventos: dict[str, list[dict]]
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


# Validación. Solo lo que daría un resultado falso sin avisar o dejaría la planta parada: un
# nombre desconocido falla al codificar el caso y ``caso.cpp`` comprueba enteros e índices.


def _exigir(condicion, mensaje: str) -> None:
    if not condicion:
        raise ValueError(mensaje)


def _exigir_tiempos(nombre: str, *tiempos: float | None) -> None:
    _exigir(all(t is None or 0 <= t < math.inf for t in tiempos), nombre)


def _tipos(ley: LeyFallo) -> tuple[TipoAveria, ...]:
    """Tipos de avería de la ley, o el único que describen sus medias."""
    return ley.tipos or (TipoAveria("avería", 1.0, ley.media_reparacion_s, ley.sigma_reparacion),)


def _validar_ley(ley: LeyFallo) -> None:
    """Exige medias positivas y que los tipos de avería concilien con su ley."""
    tipos = _tipos(ley)
    _exigir(0 < ley.media_ttf_s < math.inf and ley.media_reparacion_s > 0, "media de fallo")
    _exigir(ley.max_fallos_por_unidad <= MAX_FALLOS_POR_UNIDAD, "tope de fallos")
    _exigir(ley.reloj in (RELOJ_PARED, RELOJ_OPERATIVO), "reloj de fallo")
    _exigir(not ley.tipos or ley.sigma_reparacion is None, "la dispersión va en cada tipo")
    for t in tipos:
        _exigir(t.sigma_reparacion is None or t.sigma_reparacion > 0, "sigma de reparacion")
        _exigir_tiempos(
            "trabajo de un tipo de avería",
            *(t.fija_s, t.trabajo_inicial_s, t.trabajo_final_s, t.rearranque_s, t.apartado_s),
        )
        variable_s = t.media_reparacion_s - t.fija_s
        _exigir(
            variable_s > 0 or variable_s == 0 and t.sigma_reparacion is None,
            "parte fija de la reparación",
        )
        _exigir(
            t.trabajo_inicial_s is not None
            or not (t.trabajo_final_s or t.rearranque_s or t.apartado_s is not None),
            "montaje, rearranque o pieza apartada sin trabajo inicial",
        )
    _exigir(math.isclose(sum(t.peso for t in tipos), 1.0), "los pesos de los tipos no suman 1")
    _exigir(
        math.isclose(sum(t.peso * t.media_reparacion_s for t in tipos), ley.media_reparacion_s),
        "la reparación media no es la de sus tipos",
    )


def _validar_politica(parque, o: Opciones) -> None:
    """Comprueba la variabilidad y las averías, y que haya generadores para sortearlas."""
    politica = o.politica
    cvs = politica.cv_proceso, politica.cv_preparacion
    _exigir(all(0 <= cv <= MAX_CV for cv in cvs), "cv fuera de la sensibilidad admitida")
    _exigir(not any(cvs) or o.rng_ciclos or o.rng_ciclos_por_clave, "falta el generador de ciclo")
    leyes = politica.leyes_por_recurso or {}
    _exigir(
        bool(politica.fallos) + (politica.ley is not None) + bool(leyes) <= 1,
        "fallos explícitos, ley común y leyes por recurso no se mezclan",
    )
    _exigir(parque.keys() >= leyes.keys(), "ley de fallo fuera de parque")
    for ley in (politica.ley, *leyes.values()):
        if ley is not None:
            _validar_ley(ley)
            _exigir(o.rng_fallos or o.rng_fallos_por_unidad, "falta el generador de fallo")
            _exigir(
                all(t.trabajo_inicial_s != 0 for t in ley.tipos),
                "una máquina averiada empieza siempre por el técnico",
            )
    _exigir(all(f.reparacion_s > 0 for f in politica.fallos), "reparacion")
    paradas = [(f.recurso, f.unidad) for f in politica.fallos]
    paradas += [parada[:2] for parada in o.paradas_fijadas]
    _exigir(all(0 <= i < parque.get(r, 0) for r, i in paradas), "fallo fuera de parque")
    for recurso, (_, parte, *_) in o.respaldos.items():
        _exigir(parque.get(recurso) == 1 and 0 < parte <= 1, "respaldo de una sola máquina")


def _validar_rutas(rutas, parque, llegadas, o: Opciones) -> None:
    """Exige familias conocidas, duraciones válidas y unidades para cada campaña."""
    _exigir(rutas.keys() <= set(FAMILIAS), "familia desconocida")
    familias = [llegada.familia for llegada in llegadas]
    _exigir(len(set(familias)) == len(familias), "familia con dos series de llegadas")
    _exigir(rutas.keys() >= set(familias), "llegadas sin ruta")
    _exigir(all(serie.piezas >= 0 for serie in llegadas), "piezas de la serie")
    pasos = [paso for ruta in rutas.values() for paso in ruta]
    for sub in (s for paso in pasos for s in paso.suboperaciones):
        _exigir_tiempos(f"duración de {sub.id}", sub.proceso_s, sub.preparacion_s)
    _exigir(
        not o.escalonar_herramientas or o.reposicion_herramienta, "escalonamiento sin reposición"
    )
    _exigir(
        set(o.recargas_preajustadas) <= o.reposicion_herramienta.keys(),
        "recarga preajustada sin reposición",
    )
    for nombre, (vida, cambio) in o.reposicion_herramienta.items():
        ciclos = [p.piezas_ciclo for p in pasos for sub in p.suboperaciones if sub.id == nombre]
        _exigir(ciclos == [1], "la herramienta requiere una suboperación unitaria inequívoca")
        _exigir(
            type(vida) is int and vida > 0 and math.isfinite(cambio) and cambio > 0,
            "reposición inválida",
        )
    recursos = [paso.recurso for paso in pasos]
    _exigir(
        all(parque.get(r, 0) >= recursos.count(r) for r in o.campanas),
        "un recurso con campañas necesita una unidad por paso",
    )
    _exigir(o.cuna_cambio.keys() <= o.campanas.keys(), "cuna de cambio sin campañas")


def _validar_personal(rutas, parque, o: Opciones) -> dict[str, str]:
    """Valida dotación y fases, y devuelve el grupo que atiende cada recurso."""
    if o.dotacion is None:
        _exigir(o.fases is None and o.grupo_por_recurso is None, "faltan las personas por grupo")
        return {}
    grupos = dict(o.grupo_por_recurso or {r: r for r in parque})
    _exigir(
        set(grupos) == set(parque) and set(o.dotacion) == set(grupos.values()),
        "dotacion incompleta",
    )
    for grupo, puestos in o.puestos_fijos.items():
        _exigir(
            len(puestos) == o.dotacion.get(grupo)
            and set(puestos) == {r for r, g in grupos.items() if g == grupo},
            "puestos fijos que no cubren los recursos del grupo",
        )
    for grupo, cuadrillas in o.cuadrillas.items():
        _exigir(
            grupo not in o.puestos_fijos
            and set(cuadrillas.maquinas) == {r for r, g in grupos.items() if g == grupo}
            and not any(pausas.get(grupo) for pausas in o.pausas_sin_relevo),
            "cuadrillas que no cubren los recursos del grupo o con pausas sin relevo",
        )
    for sub in (s for r in rutas.values() for p in r for s in p.suboperaciones):
        total = sum(f.duracion_s for f in o.fases[sub.id])
        _exigir(
            math.isclose(total, sub.proceso_s, rel_tol=1e-9, abs_tol=1e-6),
            f"fases no concilian ciclo: {sub.id}",
        )
    return grupos


def _validar_cadena(ruta, paso, cadena, o: Opciones) -> None:
    """Exige tramos seguidos y nodos en los que quepan sus cargas."""
    plazas = o.plazas
    _exigir(
        paso or cadena[0].origen not in plazas,
        "la admisión no espera a que haya plaza en el origen de una cadena de entrada",
    )
    _exigir(all(a.destino == b.origen for a, b in pairwise(cadena)), "cadena discontinua")
    cargas = [(nodo, t.carga) for t in cadena for nodo in (t.origen, t.destino)]
    if paso:
        cargas.append((cadena[0].origen, ruta[paso - 1].piezas_ciclo))
    if paso < len(ruta):  # La cadena final no acaba en una máquina.
        cargas.append((cadena[-1].destino, ruta[paso].piezas_ciclo))
    for nodo, piezas in cargas:
        _exigir(plazas.get(nodo, piezas) >= piezas, f"en {nodo} no caben {piezas} piezas")
    for t in cadena:
        _exigir_tiempos(
            "duración de un tramo",
            *(t.ida_s, t.retorno_s, t.recogida_s, t.deposito_s),
            *(t.espera_destino_s, t.devolucion_vacio_s),
        )


def _validar_manutencion(rutas, o: Opciones) -> None:
    """Rechaza ventanas, flotas y cadenas incoherentes con las rutas."""
    _exigir(0 <= o.ventana[0] < o.ventana[1], "ventana inválida")
    _exigir(all(n is None or n > 0 for n in o.flota.values()), "flota sin vehículos")
    for (familia, paso), cadena in o.cadenas.items():
        _validar_cadena(rutas[familia], paso, cadena, o)
    _exigir(o.espera_carga_max_s.keys() <= o.cadenas.keys(), "espera sin cadena")
    _exigir(
        all(tope >= o.cadenas[paso][-1].carga for paso, tope in o.tope_en_paso.items()),
        "tope de un paso menor que su carga",
    )
    con_posicion = (o.matriz_vacio_flota_s or {}).keys()
    _exigir(
        o.flota.keys() >= con_posicion >= o.cargadores_flota.keys(),
        "matriz de vacío o cargadores de una flota sin posición",
    )
    _exigir(all(duracion_s > 0 for *_, duracion_s in o.averias_flota), "avería de flota")
    for grupo, ley in o.leyes_flota.items():
        _validar_ley(ley)
        _exigir(
            o.flota.get(grupo) and ley.reloj == RELOJ_OPERATIVO and grupo in o.rng_flota,
            "ley de una subflota sin vehículos contados, sin horas de misión o sin generador",
        )


def _validar_turnos(rutas, parque, o: Opciones) -> None:
    """Rechaza turnos y reglas de calidad que el motor no puede aplicar."""
    _exigir(
        o.cadenas is not None and o.dotacion is not None,
        "los turnos exigen personal y manutención",
    )
    _exigir(o.turno_s > 0 and o.ventana[1] < math.inf, "turno o fin de ventana")
    _exigir(0 <= o.solape_relevo_s <= o.turno_s, "solape fuera del turno")
    _exigir((o.calibracion_cmm_cada_s or 0) >= 0, "calibración")
    _exigir(
        all(f in rutas and 0 <= p <= len(rutas[f]) for f, p in o.auditorias),
        "auditoría fuera de la ruta",
    )
    _exigir(
        all(list(c) == sorted(c) for c in (o.interrupcion_suministro or {}).values()),
        "Los cortes de suministro deben ir ordenados por inicio",
    )
    pausas = max((n for t in o.pausas_sin_relevo for n in t.values()), default=0)
    _exigir(
        (pausas + 0.5) * o.pausa_sin_relevo_s <= o.turno_s,
        "las pausas sin relevo no caben en el turno",
    )
    # Tras la cadena de entrada está la recepción del bruto. Calidad devuelve la pieza a una
    # operación que pueda recuperarla, no a recepción.
    _exigir(
        all(r.paso_destino or (r.familia, 0) not in o.cadenas for r in o.retornos_calidad),
        "un retorno al primer paso no puede volver a pasar por el almacén",
    )
    _exigir(not o.corte_cmm or o.corte_electrico, "falta el intervalo del corte común")
    for por_recurso in (o.verificacion_s, o.calentamiento_s, o.cuarentena_interrumpidos_s):
        _exigir(por_recurso.keys() <= parque.keys(), "vuelta a producción fuera de parque")


def _validar(rutas, parque, llegadas, o: Opciones) -> dict[str, str]:
    """Valida el caso completo y devuelve el grupo de personal de cada recurso."""
    _validar_rutas(rutas, parque, llegadas, o)
    _validar_politica(parque, o)
    grupos = _validar_personal(rutas, parque, o)
    for base, nombres in (("cadenas", _DE_MANUTENCION), ("turno_s", _DE_TURNOS)):
        sobran = [n for n in nombres if getattr(o, base) is None and getattr(o, n)]
        _exigir(not sobran, f"opciones sin efecto si falta {base}: {sobran}")
    if o.cadenas is not None:
        _validar_manutencion(rutas, o)
    if o.turno_s is not None:
        _validar_turnos(rutas, parque, o)
    return grupos


# Codificación del caso.

# Cambiar junto con VERSION_FORMATO en caso.cpp si cambia el caso o el resultado.
_VERSION_FORMATO = 24
_FORMATO_EVENTOS = 25  # Mismo caso, resultado ampliado solo para reproducción.
_FORMATO_DESGASTE = 26
_FORMATO_DESGASTE_EVENTOS = 27


def _nodo_fisico(nodo: str) -> str:
    """Punto del plano donde para el vehículo. OP-60 y OP-110 comparten máquinas."""
    base = nodo.split(":", 1)[0]
    return "OP-60-110" if base in ("OP-60", "OP-110") else base


def _nodos_fisicos(t: Tramo) -> list[str]:
    """Recogida, entrega y, si devuelve vacíos, dónde los deja."""
    vacios = [t.nodo_fin_vacio or t.origen] if t.pila_vacios > 0 else []
    return [_nodo_fisico(nodo) for nodo in (t.origen, t.destino, *vacios)]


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
        # El núcleo trata cada cuadrilla como un grupo; las personas se numeran seguidas.
        dotacion = self._por_cuadrilla(o.dotacion or {})
        self.grupo = {clave: i for i, clave in enumerate(dotacion)}
        self.dotacion = list(dotacion.values())
        self.primera_persona = [
            sum(n for (h, _), n in list(dotacion.items())[:i] if h == g)
            for i, (g, _) in enumerate(dotacion)
        ]
        self.operaciones: list[str] = []
        self.sorteos: list[Callable] = []
        self._flujos: dict[tuple[int, str], int] = {}
        self.cadenas = o.cadenas or {}
        self.colas = [(f, paso, i) for (f, paso), c in self.cadenas.items() for i in range(len(c))]
        extremos = [n for c in self.cadenas.values() for t in c for n in (t.origen, t.destino)]
        self.nodos = list(dict.fromkeys((*o.plazas, *extremos, *o.nodos_medidos)))
        matrices = o.matriz_vacio_flota_s or {}
        nodos_fisicos = [nodo for matriz in matrices.values() for par in matriz for nodo in par]
        for t in (t for c in self.cadenas.values() for t in c if t.grupo in matrices):
            nodos_fisicos += _nodos_fisicos(t)
        self.nodos_fisicos = list(dict.fromkeys(nodos_fisicos))
        self.auditorias, self.equipos, self.por_etapa = self._numerar_auditorias()

        cuerpo = self._plantilla() + self._rutas() + self._averias()
        if o.cadenas is not None:
            cuerpo += self._manutencion()
        if o.turno_s is not None:
            cuerpo += self._laboratorio() + self._calendario()
        politica = o.politica
        formato = _FORMATO_EVENTOS if o.registrar_eventos else _VERSION_FORMATO
        if o.reposicion_herramienta:
            formato = _FORMATO_DESGASTE_EVENTOS if o.registrar_eventos else _FORMATO_DESGASTE
        self.datos = [
            formato,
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

    def _por_cuadrilla(self, personas: Mapping[str, int]) -> dict[tuple[str, str | None], int]:
        """Personas de cada ``(grupo, cuadrilla)``, sin cuadrilla en los grupos comunes."""
        return {
            (g, c): m
            for g, n in personas.items()
            for c, m in (
                self.o.cuadrillas[g].repartir(n) if g in self.o.cuadrillas else {None: n}
            ).items()
        }

    def grupo_de(self, recurso: str, unidad: int) -> int:
        """Índice en el núcleo del grupo que atiende la máquina, o -1 sin personal."""
        g = self.grupos.get(recurso)
        cuadrillas = self.o.cuadrillas.get(g)
        return self.grupo.get((g, cuadrillas and cuadrillas.de(recurso, unidad)), -1)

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
        datos = _lista(self.dotacion)
        datos.append(len(self.parque))
        for nombre, n in self.parque.items():
            datos += [
                n,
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
                datos.append(self.grupo_de(nombre, i))
                datos += self._flujos_averia(generador, self.ley(nombre))
        if self.grupo:
            datos += [
                o.tiempos_a_pie_s.get((origen, destino), 0.0)
                for destino in self.unidades
                for origen in self.unidades
            ]
            recursos = list(self.parque)
            for g, _ in self.grupo:
                puestos = o.puestos_fijos.get(g, ())
                datos += [len(puestos), *map(recursos.index, puestos)]
        return datos

    def _rutas(self) -> list:
        """Llegadas, pasos, suboperaciones y fases de cada familia."""
        o, politica = self.o, self.o.politica
        contadores: dict[tuple[str, str], int] = {}
        orden = sorted(self.familias)
        datos: list = [len(self.familias)]
        cabecera = [o.reparto_rotativo, o.reglaje_por_unidad]
        herramientas = {}
        sin_cambio = (0, 0.0)
        if o.reposicion_herramienta:
            cabecera.append(o.escalonar_herramientas)
            sin_cambio = (0, 0.0, False)
            herramientas = {
                op: (vida, cambio, op not in o.recargas_preajustadas)
                for op, (vida, cambio) in o.reposicion_herramienta.items()
            }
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
                    contador = contadores.setdefault((paso.recurso, sub.grupo), len(contadores))
                    fases = self.o.fases[sub.id] if self.grupo else ()
                    datos += [
                        len(self.operaciones),
                        contador,
                        sub.lote_preparacion,
                        *herramientas.get(sub.id, sin_cambio),
                        *_tiempo(sub.preparacion_s, politica.cv_preparacion),
                        *_tiempo(sub.proceso_s, politica.cv_proceso),
                        len(fases),
                    ]
                    for fase in fases:
                        datos += [fase.duracion_s, fase.manual]
                    self.operaciones.append(sub.id)
        return [*cabecera, len(contadores), *datos]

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
        tramos = [self.cadenas[familia, paso][i] for familia, paso, i in self.colas]
        # Los vehículos con posición empiezan repartidos entre los puntos de recogida.
        recogidas = {
            grupo: list(dict.fromkeys(_nodo_fisico(t.origen) for t in tramos if t.grupo == grupo))
            for grupo in matrices
        }
        datos.append(len(o.flota))
        for grupo, medios in o.flota.items():
            # Trabajo tras el que toca recargar para pasar esa parte del tiempo recargando.
            pct = (o.recarga_flota_pct or {}).get(grupo, 0.0)
            umbral = o.duracion_recarga_s * (1.0 - pct) / pct if pct > 0.0 else math.nan
            con_posicion = grupo in matrices
            datos += [_entero(medios), umbral, con_posicion, _entero(o.cargadores_flota.get(grupo))]
            if con_posicion:
                origenes = [self.nodos_fisicos.index(nodo) for nodo in recogidas[grupo]] or [0]
                datos += [origenes[i % len(origenes)] for i in range(medios)]
                datos += [
                    matrices[grupo].get((a, b), 0.0)
                    for a in self.nodos_fisicos
                    for b in self.nodos_fisicos
                ]
        numero = {nodo: i for i, nodo in enumerate(self.nodos)}
        flota = {grupo: i for i, grupo in enumerate(o.flota)}
        datos.append(len(self.colas))
        for (familia, paso, i), t in zip(self.colas, tramos, strict=True):
            fisicos = [-1, -1, -1]
            if t.grupo in matrices:
                nodos = _nodos_fisicos(t)
                for desde, hasta in product(nodos[1:], recogidas[t.grupo]):
                    _exigir(
                        desde == hasta or (desde, hasta) in matrices[t.grupo],
                        f"falta el tiempo en vacío de {desde} a {hasta} en {t.grupo}",
                    )
                fisicos[: len(nodos)] = map(self.nodos_fisicos.index, nodos)
            datos += [
                self.familias.index(familia),
                paso,
                i,
                i + 1 == len(self.cadenas[familia, paso]),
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
                *fisicos,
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
            datos += [self.colas.index(cola), -1 if maquina is None else self.recurso[maquina]]
        return datos

    def _numerar_auditorias(self):
        """Numera auditorías y equipos. Las iguales de una familia comparten contador."""
        auditorias: dict[tuple[str, Auditoria], int] = {}
        por_etapa = {
            (familia, paso): [auditorias.setdefault((familia, a), len(auditorias)) for a in lista]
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
            presentes = self._por_cuadrilla({g: n - bajas.get(g, 0) for g, n in o.dotacion.items()})
            datos += _lista(
                n - presentes[c] for c, n in zip(self.grupo, self.dotacion, strict=True)
            )
            datos += _lista(bajas.get(t, 0) for t in TECNICOS)
            datos += _lista(pausas.get(g, 0) for g, _ in self.grupo)
        datos.append(len(o.paradas_fijadas))
        for recurso, unidad, inicio_s, parada_s, *preventiva in o.paradas_fijadas:
            datos += [
                self.primera_unidad[recurso] + unidad,
                inicio_s,
                parada_s,
                bool(preventiva and preventiva[0]),
            ]
        datos += [o.verificar_reglaje, o.corte_cmm]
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

    def __init__(self, datos: list[float], formato: int):
        if not datos or datos[0] != formato:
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
        return [dict(zip(claves, c, strict=True)) for c in zip(*filas, strict=True)] or [
            {} for _ in range(columnas)
        ]


def _entero_resultado(x: float) -> int:
    if not x.is_integer():
        raise RuntimeError("Entero inválido en el resultado")
    return int(x)


def _presentes(tabla: dict, minimo: int = 1) -> dict:
    """Deja solo las claves que llegaron a registrarse."""
    return {k: v for k, v in tabla.items() if v >= minimo}


def _leer(datos: list[float], caso: _Caso, o: Opciones) -> Resultado:
    """Devuelve los nombres al resultado del núcleo."""
    e, r = _Lector(datos, caso.datos[0]), {}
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
    recursos, grupos = list(caso.parque), [g for g, _ in caso.grupo]
    r["traza_personal"] = tuple(_leer_traza(e, caso, recursos, grupos) for _ in range(e.cantidad()))
    r["eventos"] = _leer_eventos(e, caso) if o.registrar_eventos else {}
    medios = _leer_manutencion(e, caso, o, r)
    r["instantaneas_cortes"] = tuple(_leer_corte(e, caso, o) for _ in range(e.cantidad()))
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
    r["fin_vaciado_pausa_s"], r["fin_vaciado_s"] = (None if math.isnan(t) else t for t in vaciados)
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
    r["preventivo_fijado_por_recurso_s"], r["ocupado_por_recurso_s"] = e.tabla(
        recursos, 2, e.reales
    )
    r["fallos_por_recurso"], demoradas, pico_cola, en_tope = e.tabla(recursos, 4, e.enteros)
    r["peticiones_demoradas"] = demoradas if caso.grupo else {}
    r["pico_cola_recurso"] = _presentes(pico_cola)
    r["unidades_en_tope_fallos_por_recurso"] = _presentes(en_tope)
    leyes = {recurso: caso.ley(recurso) for recurso in recursos}
    por_tipo = {recurso: _leer_tipos(e, ley) for recurso, ley in leyes.items() if ley}
    r["fallos_por_tipo"] = {q: n for q, n in por_tipo.items() if leyes[q].tipos}
    caminata, pico = e.tabla(caso.grupo, 2, e.reales)
    r["caminata_por_grupo_s"], r["pico_cola_personal"] = {}, {}
    for (g, c), s in caminata.items():
        r["caminata_por_grupo_s"][g] = r["caminata_por_grupo_s"].get(g, 0.0) + s
        # Entre cuadrillas cuenta la cola más larga.
        r["pico_cola_personal"][g] = max(r["pico_cola_personal"].get(g, 0), int(pico[g, c]))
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
            puerta = f"{regla.familia}:{regla.paso_deteccion}->{regla.paso_destino}{sufijo}"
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
            (int(i), llegada, fin) for i, llegada, fin in batched(e.lista(), 3, strict=True)
        )
        for campo in ("espera_personal_pieza_s", "averia_pieza_s"):
            r[campo].update(((f, int(i)), t) for i, t in batched(e.lista(), 2, strict=True))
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
        "persona": caso.primera_persona[grupo] + persona,
        "unidad": unidad,
        "operacion": caso.operaciones[operacion] + (":prep" if es_prep else ""),
        "solicitud_s": solicitud,
        "inicio_s": inicio,
        "fin_s": fin,
    }


def _leer_mision(lector, caso):
    cola, vehiculo = lector.enteros(2)
    familia, paso, i = caso.colas[cola]
    t = caso.cadenas[familia, paso][i]
    a, recogida, entrega, retorno, b = lector.reales(5)
    fila = {
        "tramo": (familia, paso, i),
        "flota": t.grupo,
        "origen": t.origen,
        "destino": t.destino,
        "vehiculo": None if vehiculo < 0 else vehiculo,
        "recogida_s": recogida,
        "entrega_s": entrega,
        "listo_s": entrega + t.espera_destino_s,
        "retorno_s": retorno,
    }
    return fila, familia, a, b


def _leer_puesto(lector, caso, tipo):
    unidad, f = lector.enteros(2)
    recurso, u = caso.unidades[unidad]
    familia = caso.familias[f] if f >= 0 else None
    fila = {"recurso": recurso, "unidad": u}
    (ciclo,) = lector.enteros(1)
    fila["ciclo"] = ciclo if ciclo >= 0 else None
    if tipo == "fases":
        op, fase, persona = lector.enteros(3)
        (solicitud,) = lector.reales(1)
        fila.update(
            operacion=caso.operaciones[op],
            fase=fase,
            solicitud_s=solicitud,
            persona=None
            if persona < 0
            else caso.primera_persona[caso.grupo_de(recurso, u)] + persona,
        )
    elif tipo == "incidentes":
        op, parada, preventiva, tecnico = lector.enteros(4)
        aviso, a, reparacion, b, retencion, repetir = lector.reales(6)
        fila.update(
            operacion=caso.operaciones[op] if op >= 0 else None,
            parada=bool(parada),
            preventiva=bool(preventiva),
            tecnico=TECNICOS[tecnico] if tecnico >= 0 else None,
            aviso_s=aviso,
            reparacion_s=reparacion,
            retencion_s=retencion,
            decision="repetir" if repetir else "reanudar" if familia else "liberar",
        )
    if tipo != "incidentes":
        a, b = lector.reales(2)
    return fila, familia, a, b


def _leer_eventos(lector: _Lector, caso: _Caso) -> dict[str, list[dict]]:
    """Decodifica registros de longitud variable, uno por lote, salvo la espera individual."""
    eventos = {}
    for tipo in ("fases", "misiones", "incidentes", "bloqueos", "colas"):
        filas = eventos[tipo] = []
        fin = lector.cantidad() + lector.leidos
        while lector.leidos < fin:
            if tipo == "misiones":
                fila, familia, a, b = _leer_mision(lector, caso)
            else:
                fila, familia, a, b = _leer_puesto(lector, caso, tipo)
            ids = lector.enteros(lector.cantidad())
            filas.append(
                dict(fila, id=len(filas), familia=familia, piezas=ids, inicio_s=a, fin_s=b)
            )
        if lector.leidos != fin:
            raise RuntimeError(f"Registro incompleto de {tipo}")
    retenciones = eventos["retenciones"] = []
    fin = lector.cantidad() + lector.leidos
    while lector.leidos < fin:
        f, paso = lector.enteros(2)
        a, b = lector.reales(2)
        retenciones.append(
            {
                "familia": caso.familias[f],
                "paso": paso,
                "inicio_s": a,
                "fin_s": b,
                "piezas": lector.enteros(lector.cantidad()),
            }
        )
    esperas = eventos["esperas_transporte"] = []
    for cola, pieza, a, b in batched(lector.lista(), 4, strict=True):
        familia, paso, i = caso.colas[int(cola)]
        esperas.append(
            {
                "familia": familia,
                "piezas": [int(pieza)],
                "inicio_s": a,
                "fin_s": b,
                "origen": caso.cadenas[familia, paso][i].origen,
            }
        )
    eventos["laboratorio"] = [
        {"familia": caso.familias[int(f)], "piezas": [int(i)], "inicio_s": a, "fin_s": b}
        for f, i, a, b in batched(lector.lista(), 4, strict=True)
    ]
    # El técnico atiende hasta ``libre_s`` y el equipo sigue solo. Sin equipo, recoge muestras.
    eventos["ensayos"] = [
        {
            "familia": caso.familias[int(f)],
            "equipo": caso.equipos[int(equipo)] if equipo >= 0 else None,
            "piezas": [],
            "inicio_s": a,
            "libre_s": libre,
            "fin_s": b,
        }
        for f, equipo, a, libre, b in batched(lector.lista(), 5, strict=True)
    ]
    eventos["preventivos"] = [
        {"tecnico": TECNICOS[int(tecnico)], "piezas": [], "inicio_s": a, "fin_s": b}
        for tecnico, a, b in batched(lector.lista(), 3, strict=True)
    ]
    return eventos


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
    peticiones = dict.fromkeys(o.dotacion or (), 0)
    for (g, _), n in zip(caso.grupo, e.enteros(len(caso.grupo)), strict=True):
        peticiones[g] += n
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
                f: w["retenidas_fin_linea"] for f, w in wip.items() if w["retenidas_fin_linea"]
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
_CACHE_DIR_DEFECTO = _RAIZ / "build" / "cache-des"
_CACHE_UMBRAL_DATOS = 50_000  # ~réplicas anuales; evita escribir caché en micropruebas.
_CACHE_MAX_BYTES = 4 * 1024**3  # 4 GiB por defecto; podado por antigüedad.
_PEDIR = ctypes.CFUNCTYPE(
    ctypes.c_bool, ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.c_int
)
_PEDIR_LOTE = ctypes.CFUNCTYPE(
    ctypes.c_bool, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.c_int
)
_EXP = ctypes.CFUNCTYPE(ctypes.c_double, ctypes.c_double)
_HILOS_MAX = 8
_CAMPOS_RNG = frozenset(
    {
        "rng_ciclos",
        "rng_fallos",
        "rng_ciclos_por_clave",
        "rng_fallos_por_unidad",
        "rng_mantenimiento",
        "rng_lab",
        "rng_flota",
    }
)


@cache
def _huella_nucleo() -> str:
    """SHA-256 completo de las opciones de compilación y de todas las fuentes C++."""
    fuentes = sorted(_NUCLEO.glob("*.cpp"))
    huella = hashlib.sha256(" ".join(_OPCIONES_CPP).encode())
    for fuente in (*fuentes, _NUCLEO / "motor.hpp"):
        huella.update(fuente.read_bytes())
    return huella.hexdigest()


def compilar() -> Path:
    """Compila el núcleo en ``build/`` si no está ya para estas fuentes."""
    fuentes = sorted(_NUCLEO.glob("*.cpp"))
    sufijo = ".dll" if sys.platform == "win32" else ".so"
    destino = _RAIZ / "build" / f"motor-{_huella_nucleo()[:16]}{sufijo}"
    if destino.exists():
        return destino
    destino.parent.mkdir(exist_ok=True)
    # Varias corridas pueden compilar a la vez: cada una en su carpeta, y gana la primera.
    # Los módulos del motor se compilan en una sola unidad (unity build) para inlining entre TUs.
    with tempfile.TemporaryDirectory(prefix="compilando-", dir=destino.parent) as carpeta:
        provisional = Path(carpeta) / destino.name
        motor_cpp = [f for f in fuentes if f.stem not in ("muelles", "puertas")]
        otras_cpp = [f for f in fuentes if f.stem in ("muelles", "puertas")]
        unidad = Path(carpeta) / "motor_unity.cpp"
        unidad.write_text(
            "\n".join(f'#include "{f.as_posix()}"' for f in motor_cpp) + "\n", encoding="utf-8"
        )
        orden = [sys.executable, "-m", "ziglang", "c++", *_OPCIONES_CPP, f"-I{_NUCLEO}"]
        proceso = subprocess.run(
            [*orden, "-o", str(provisional), str(unidad), *map(str, otras_cpp)],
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
    nucleo = ctypes.CDLL(str(compilar()))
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
    nucleo.simular_lote.restype = ctypes.c_int
    nucleo.simular_lote.argtypes = [
        ctypes.POINTER(ctypes.POINTER(ctypes.c_double)),
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_size_t,
        ctypes.c_int,
        _PEDIR_LOTE,
        _EXP,
        ctypes.POINTER(ctypes.POINTER(ctypes.c_double)),
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_char_p,
        ctypes.c_size_t,
    ]
    matematica = ctypes.CDLL("ucrtbase" if sys.platform == "win32" else None)
    return nucleo, ctypes.cast(matematica.exp, _EXP)


@cache
def _fijar_nucleos_rendimiento() -> None:
    """En Windows limita el proceso a un hilo por núcleo de rendimiento (8 P-cores)."""
    if os.name != "nt":
        return
    kernel = ctypes.WinDLL("kernel32")
    largo = ctypes.c_ulong()
    kernel.GetSystemCpuSetInformation(None, 0, ctypes.byref(largo), None, 0)
    if not largo.value:
        return
    memoria = ctypes.create_string_buffer(largo.value)
    kernel.GetSystemCpuSetInformation(memoria, largo, ctypes.byref(largo), None, 0)
    registros = [memoria.raw[i : i + 32] for i in range(0, largo.value, 32)]
    rapida = max(r[18] for r in registros)
    hilos = {r[15]: r[14] for r in registros if r[18] == rapida}
    mascara = sum(1 << hilo for hilo in hilos.values())
    kernel.SetProcessAffinityMask(ctypes.c_void_p(-1), ctypes.c_size_t(mascara))


def _limite_hilos(hilos: int | None) -> int:
    """Presupuesto efectivo de hilos nativos, acotado por ``TFG_PROCESOS_MAX`` y ``_HILOS_MAX``."""
    env = os.environ.get("TFG_PROCESOS_MAX")
    techo = _HILOS_MAX if not env else max(1, min(_HILOS_MAX, int(env)))
    if hilos is None:
        return techo
    if hilos < 1:
        raise ValueError("hilos debe ser positivo")
    return min(hilos, techo)


def _sorteos_de_variante(caso_base: _Caso, o: Opciones) -> list[Callable]:
    """Reconstruye la lista de flujos de sorteo con la misma numeración que ``caso_base``."""
    sorteos: list[Callable] = []
    flujos: dict[tuple[int, str], int] = {}

    def flujo(generador, distribucion: str) -> int:
        if generador is None:
            return -1
        clave = id(generador), distribucion
        if clave not in flujos:
            flujos[clave] = len(sorteos)
            sorteos.append(getattr(generador, distribucion))
        return flujos[clave]

    def flujos_averia(generador, ley: LeyFallo | None) -> None:
        tipos = _tipos(ley) if ley else ()
        lognormal = any(t.sigma_reparacion is not None for t in tipos)
        flujo(generador, "standard_exponential")
        if lognormal:
            flujo(generador, "standard_normal")
        if len(tipos) > 1:
            flujo(generador, "random")

    # Mismo orden de registro que _Caso.__init__: plantilla, rutas, manutención, laboratorio, calendario.
    for nombre, n in caso_base.parque.items():
        ley = caso_base.ley(nombre)
        for i in range(n):
            gen = (
                o.rng_fallos
                if o.rng_fallos_por_unidad is None
                else o.rng_fallos_por_unidad.get((nombre, i))
            )
            flujos_averia(gen, ley)
    for familia in caso_base.familias:
        for paso in caso_base.rutas[familia]:
            gen = (
                o.rng_ciclos
                if o.rng_ciclos_por_clave is None
                else o.rng_ciclos_por_clave.get((familia, paso.recurso))
            )
            flujo(gen, "standard_normal")
    if o.cadenas is not None:
        for grupo in o.flota:
            flujos_averia(o.rng_flota.get(grupo), o.leyes_flota.get(grupo))
    if o.turno_s is not None:
        flujo(o.rng_lab, "random")
        flujo(o.rng_mantenimiento, "random")
    return sorteos


def _cache_activa(usar_cache: bool | None, longitud_datos: int) -> bool:
    """Activa la caché para réplicas grandes salvo desactivación explícita."""
    if usar_cache is False:
        return False
    env = os.environ.get("TFG_CACHE_DES", "").strip().lower()
    if env in ("0", "false", "no", "off"):
        return False
    if usar_cache is True:
        return True
    return longitud_datos >= _CACHE_UMBRAL_DATOS


def _directorio_cache() -> Path:
    return Path(os.environ.get("TFG_CACHE_DES_DIR") or _CACHE_DIR_DEFECTO)


def _clave_cache(datos: np.ndarray, sorteos: Sequence[Callable]) -> str | None:
    """SHA-256 exacto de (binario C++, payload del caso, estructura y estado inicial de los RNG).

    Devuelve ``None`` si algún flujo de sorteo no proviene de ``numpy.random.Generator``.
    """
    h = hashlib.sha256()
    h.update(_huella_nucleo().encode("ascii"))
    h.update(b"\0")
    h.update(memoryview(datos).cast("B"))
    h.update(b"\0")
    alias_gen: dict[int, int] = {}
    estados_gen: list[str] = []
    flujos_desc: list[tuple[int, str]] = []
    for fn in sorteos:
        gen = getattr(fn, "__self__", None)
        if not isinstance(gen, np.random.Generator):
            return None
        gid = id(gen)
        if gid not in alias_gen:
            alias_gen[gid] = len(alias_gen)
            estados_gen.append(json.dumps(gen.bit_generator.state, sort_keys=True))
        flujos_desc.append((alias_gen[gid], fn.__name__))
    h.update(json.dumps([flujos_desc, estados_gen], separators=(",", ":")).encode("utf-8"))
    return h.hexdigest()


def _ruta_cache(clave: str) -> Path:
    return _directorio_cache() / clave[:2] / f"{clave}.f64"


def _leer_cache(clave: str) -> list[float] | None:
    ruta = _ruta_cache(clave)
    if not ruta.is_file():
        return None
    try:
        return np.fromfile(ruta, dtype=np.float64).tolist()
    except OSError:
        return None


def _escribir_cache(clave: str, datos_salida: np.ndarray) -> None:
    ruta = _ruta_cache(clave)
    if ruta.exists():
        return
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
        datos_salida.tofile(tmp)
        try:
            os.replace(tmp, ruta)
        except PermissionError:
            tmp.unlink(missing_ok=True)
        _podar_cache_si_excede()
    except OSError:
        return


def _podar_cache_si_excede() -> None:
    """Si la caché local supera el límite configurado, elimina las entradas más antiguas."""
    raiz = _directorio_cache()
    if not raiz.is_dir():
        return
    limite_gb = os.environ.get("TFG_CACHE_DES_MAX_GB")
    limite = int(float(limite_gb) * 1024**3) if limite_gb else _CACHE_MAX_BYTES
    archivos = []
    total = 0
    for p in raiz.rglob("*.f64"):
        try:
            st = p.stat()
            archivos.append((st.st_mtime, st.st_size, p))
            total += st.st_size
        except OSError:
            continue
    if total <= limite:
        return
    archivos.sort()
    objetivo = int(limite * 0.8)
    for _, tam, p in archivos:
        if total <= objetivo:
            break
        try:
            p.unlink(missing_ok=True)
            total -= tam
        except OSError:
            continue


def simular_lote(
    rutas,
    parque,
    llegadas,
    variantes: Sequence[Mapping[str, object]],
    *,
    hilos: int | None = None,
    usar_cache: bool | None = None,
    **opciones_comunes,
) -> list[Resultado]:
    """Simula un lote de réplicas en C++ con ``std::thread`` respetando el límite de P-cores.

    Cuando una variante solo cambia generadores aleatorios, reutiliza la serialización binaria
    del caso base sin volver a codificar la planta. Reutiliza entradas exactas de ``build/cache-des/``.
    """
    if not variantes:
        return []
    llegadas = tuple(llegadas)
    n_hilos = _limite_hilos(hilos)
    if n_hilos > 1:
        _fijar_nucleos_rendimiento()

    solo_rng = all(set(v).issubset(_CAMPOS_RNG) for v in variantes)
    casos: list[_Caso] = []
    opciones_lista: list[Opciones] = []
    arrays: list[np.ndarray] = []
    sorteos_lista: list[list[Callable]] = []

    if solo_rng:
        o0 = Opciones(**{**opciones_comunes, **variantes[0]})
        o0.nodos_medidos = tuple(o0.nodos_medidos)
        grupos0 = _validar(rutas, parque, llegadas, o0)
        caso_base = _Caso(rutas, parque, llegadas, grupos0, o0)
        arr_base = np.array(caso_base.datos, dtype=np.float64)
        for idx, var in enumerate(variantes):
            if idx == 0:
                o_i, sorteos_i = o0, caso_base.sorteos
            else:
                o_i = Opciones(**{**opciones_comunes, **var})
                o_i.nodos_medidos = tuple(o_i.nodos_medidos)
                _validar_politica(parque, o_i)
                sorteos_i = _sorteos_de_variante(caso_base, o_i)
                if len(sorteos_i) != len(caso_base.sorteos):
                    # Distinta estructura de generadores (p. ej. compartido vs por unidad): serializa aparte.
                    grupos_i = _validar(rutas, parque, llegadas, o_i)
                    caso_i = _Caso(rutas, parque, llegadas, grupos_i, o_i)
                    casos.append(caso_i)
                    opciones_lista.append(o_i)
                    arrays.append(np.array(caso_i.datos, dtype=np.float64))
                    sorteos_lista.append(caso_i.sorteos)
                    continue
            casos.append(caso_base)
            opciones_lista.append(o_i)
            arrays.append(arr_base)
            sorteos_lista.append(sorteos_i)
    else:
        for var in variantes:
            o_i = Opciones(**{**opciones_comunes, **var})
            o_i.nodos_medidos = tuple(o_i.nodos_medidos)
            grupos_i = _validar(rutas, parque, llegadas, o_i)
            caso_i = _Caso(rutas, parque, llegadas, grupos_i, o_i)
            casos.append(caso_i)
            opciones_lista.append(o_i)
            arrays.append(np.array(caso_i.datos, dtype=np.float64))
            sorteos_lista.append(caso_i.sorteos)

    salidas: list[list[float] | None] = [None] * len(arrays)
    pendientes_idx: list[int] = []
    claves_pendientes: list[str | None] = []
    for i, (arr, sorteos) in enumerate(zip(arrays, sorteos_lista, strict=True)):
        clave = _clave_cache(arr, sorteos) if _cache_activa(usar_cache, len(arr)) else None
        if clave is not None and (cacheada := _leer_cache(clave)) is not None:
            salidas[i] = cacheada
        else:
            pendientes_idx.append(i)
            claves_pendientes.append(clave)

    if pendientes_idx:
        calculadas = _ejecutar_lote(
            [arrays[i] for i in pendientes_idx],
            [sorteos_lista[i] for i in pendientes_idx],
            min(n_hilos, len(pendientes_idx)),
            claves_pendientes,
        )
        for i, salida in zip(pendientes_idx, calculadas, strict=True):
            salidas[i] = salida

    return [
        _leer(salida, caso, o)
        for salida, caso, o in zip(salidas, casos, opciones_lista, strict=True)
    ]


def _ejecutar_lote(
    arrays: Sequence[np.ndarray],
    sorteos_lista: Sequence[Sequence[Callable]],
    hilos: int,
    claves_cache: Sequence[str | None] = (),
) -> list[list[float]]:
    """Ejecuta un lote en paralelo en C++ y libera todos los buffers nativos al terminar."""
    nucleo, exponencial = _biblioteca()
    n_rep = len(arrays)
    fallo_sorteo = None

    def pedir(replica, flujo, destino, bloque):
        nonlocal fallo_sorteo
        try:
            sorteos_lista[replica][flujo](out=np.ctypeslib.as_array(destino, (bloque,)))
        except BaseException as fallo:  # noqa: BLE001
            fallo_sorteo = fallo
            return False
        return True

    ptr_tipo = ctypes.POINTER(ctypes.c_double)
    casos_ptrs = (ptr_tipo * n_rep)(*(a.ctypes.data_as(ptr_tipo) for a in arrays))
    longitudes = (ctypes.c_size_t * n_rep)(*(len(a) for a in arrays))
    resultados = (ptr_tipo * n_rep)()
    longitudes_salida = (ctypes.c_size_t * n_rep)()
    error = ctypes.create_string_buffer(512)

    estado = nucleo.simular_lote(
        casos_ptrs,
        longitudes,
        n_rep,
        hilos,
        _PEDIR_LOTE(pedir),
        exponencial,
        resultados,
        longitudes_salida,
        error,
        len(error),
    )
    if estado:
        if fallo_sorteo is not None:
            raise fallo_sorteo
        excepcion = ValueError if estado == 1 else RuntimeError
        raise excepcion(error.value.decode(errors="replace"))
    try:
        salidas = []
        for i in range(n_rep):
            vista = np.ctypeslib.as_array(resultados[i], (longitudes_salida[i],))
            if i < len(claves_cache) and claves_cache[i] is not None:
                _escribir_cache(claves_cache[i], vista)
            salidas.append(vista.tolist())
        return salidas
    finally:
        for i in range(n_rep):
            if resultados[i]:
                nucleo.soltar(resultados[i])


def simular(rutas, parque, llegadas, *, usar_cache: bool | None = None, **opciones) -> Resultado:
    """Simula una réplica con las ``Opciones`` dadas.

    ``rutas`` da los pasos de cada familia y ``parque``, las unidades de cada recurso.
    """
    o = Opciones(**opciones)
    # La validación y la codificación recorren estas entradas más de una vez.
    llegadas = tuple(llegadas)
    o.nodos_medidos = tuple(o.nodos_medidos)
    grupos = _validar(rutas, parque, llegadas, o)
    caso = _Caso(rutas, parque, llegadas, grupos, o)
    return _leer(_ejecutar(caso, usar_cache=usar_cache), caso, o)


def _ejecutar(caso: _Caso, *, usar_cache: bool | None = None) -> list[float]:
    """Ejecuta el caso codificado y libera el resultado nativo tras copiarlo."""
    datos = np.array(caso.datos, dtype=np.float64)
    clave = _clave_cache(datos, caso.sorteos) if _cache_activa(usar_cache, len(datos)) else None
    if clave is not None and (cacheada := _leer_cache(clave)) is not None:
        return cacheada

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
        vista = np.ctypeslib.as_array(salida, (n.value,))
        if clave is not None:
            _escribir_cache(clave, vista)
        return vista.tolist()
    finally:
        nucleo.soltar(salida)
