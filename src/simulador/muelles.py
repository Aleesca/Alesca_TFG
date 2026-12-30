"""Jornada de los muelles por eventos, simulada en ``nucleo/muelles.cpp``.

Los tiempos van en minutos. Los sorteos de averías se piden al generador de Python en el orden en
que los necesita la simulación.
"""

import ctypes
import weakref
from functools import cache
from operator import attrgetter

import numpy as np

from simulador.motor import compilar

# Atributos de cada camión que lee el núcleo y que escribe, en el orden de ``Camion`` en
# muelles.cpp. ``flujo`` pasa como 0, entrada, o 1, salida.
ENTRADAS = (
    "flujo",
    "vid",
    "cita_min",
    "llegada_min",
    "elegible_min",
    "bastidores",
    "es_sin_cita",
    "t_setup",
    "t_manip",
    "t_cierre",
    "t_man_in",
    "t_man_out",
)
SALIDAS = (
    "entrada_playa_min",
    "atraque_min",
    "fin_setup_min",
    "inicio_manip_min",
    "listo_salida_min",
    "salida_min",
    "muelle_idx",
    "reintentos_externos",
)
_leer = attrgetter(*ENTRADAS[1:])


class Reglas(ctypes.Structure):
    """Puertas, conductores, ventana de medida y trabajos fijados de antemano."""

    _fields_ = [
        ("n_in", ctypes.c_int64),
        ("n_out", ctypes.c_int64),
        ("operarios", ctypes.c_int64),
        ("plazas_espera", ctypes.c_int64),
        ("dia_inicio", ctypes.c_int64),
        ("dia_fin", ctypes.c_int64),
        ("jornada", ctypes.c_double),
        ("reintento_externo", ctypes.c_double),
        ("carga_out", ctypes.c_double),
        ("lotes_dia", ctypes.c_int64),
        ("lote", ctypes.c_double),
        ("pausas_dia", ctypes.c_int64),
        ("turno", ctypes.c_double),
        ("inicio_pausa", ctypes.c_double),
        ("separacion_pausas", ctypes.c_double),
        ("pausa", ctypes.c_double),
        ("con_averias", ctypes.c_int64),
        ("muelle_puntual", ctypes.c_int64),
        ("t_puntual", ctypes.c_double),
        ("parada_puntual", ctypes.c_double),
    ]


class Medida(ctypes.Structure):
    """Minutos y máximos en la ventana de medida.

    ``Muelles.medida`` le añade copias de las series: ``por_muelle``, con los minutos ocupado,
    averiado y cerrado a entradas de cada puerta, ``cola_medianoche`` y ``esperas_auxiliares``.
    """

    _fields_ = [
        ("cola_elegible", ctypes.c_double),
        ("playa", ctypes.c_double),
        ("op_trabajo", ctypes.c_double),
        ("op_pausa", ctypes.c_double),
        ("fisica_max", ctypes.c_int64),
        ("externa_max", ctypes.c_int64),
        ("elegible_max", ctypes.c_int64),
        ("en_pausa_max", ctypes.c_int64),
        ("bastidores_max", ctypes.c_int64 * 2),
        ("averias_diferidas", ctypes.c_int64),
        ("hubo_puntual", ctypes.c_int64),
        ("puntual_diferida", ctypes.c_int64),
        ("cierre_puntual", ctypes.c_double),
        ("_por_muelle", ctypes.POINTER(ctypes.c_double)),
        ("_cola_medianoche", ctypes.POINTER(ctypes.c_int64)),
        ("_n_medianoches", ctypes.c_int64),
        ("_esperas_auxiliares", ctypes.POINTER(ctypes.c_double)),
        ("_n_esperas", ctypes.c_int64),
    ]


_SORTEAR = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.POINTER(ctypes.c_double))
_AVISAR = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_double, ctypes.c_int64)


@cache
def _nucleo():
    nucleo = ctypes.CDLL(str(compilar()))
    puntero, real = ctypes.c_void_p, ctypes.c_double
    for nombre, resultado, *argumentos in (
        ("crear", puntero, puntero, ctypes.c_int64, ctypes.POINTER(Reglas), _SORTEAR, _AVISAR),
        ("soltar", None, puntero),
        ("siguiente", real, puntero),
        ("avanzar", ctypes.c_bool, puntero, ctypes.c_bool),
        ("queda_conductor", ctypes.c_bool, puntero),
        ("trasladar", None, puntero, real),
        ("acabar", None, puntero, real, ctypes.c_int64),
        ("medida", None, puntero, ctypes.POINTER(Medida)),
    ):
        funcion = getattr(nucleo, f"muelles_{nombre}")
        funcion.restype, funcion.argtypes = resultado, argumentos
    return nucleo


class Muelles:
    """Una simulación en marcha sobre ``camiones``, que reciben los atributos ``SALIDAS``.

    ``sorteos`` da los minutos hasta el siguiente fallo de una puerta y los que está parada. Con
    ``avisos``, tres funciones de ``(t, vid)`` para cuando un camión llega al recinto, empieza su
    cita y se marcha, cada cita dura hasta que se llama a ``acabar``; sin ellos, ``t_manip``.
    """

    def __init__(self, camiones, reglas: Reglas, sorteos=None, avisos=None) -> None:
        self.camiones = camiones
        self._fila = {c.vid: k for k, c in enumerate(camiones)}
        self._n_muelles = reglas.n_in + reglas.n_out
        self._nucleo = _nucleo()
        self._fallos = fallos = []  # Excepciones de Python, que ctypes no propaga.
        self.tabla = np.zeros((len(camiones), len(ENTRADAS) + len(SALIDAS)))
        if camiones:
            self.tabla[:, : len(ENTRADAS)] = [(c.flujo == "OUT", *_leer(c)) for c in camiones]

        def sortear(que, valor):
            try:
                valor[0] = sorteos[que]()
            except BaseException as fallo:  # noqa: BLE001 - también se relanza KeyboardInterrupt
                fallos.append(fallo)
                return False
            return True

        def avisar(que, t, k):
            try:
                self._actualizar(k, k + 1)
                avisos[que](t, camiones[k].vid)
            except BaseException as fallo:  # noqa: BLE001 - también se relanza KeyboardInterrupt
                fallos.append(fallo)
                return False
            return True

        self._funciones = _SORTEAR(sortear), _AVISAR(avisar) if avisos else _AVISAR()
        self._sim = self._nucleo.muelles_crear(
            self.tabla.ctypes.data, len(camiones), reglas, *self._funciones
        )
        self._comprobar(self._sim)
        weakref.finalize(self, self._nucleo.muelles_soltar, self._sim)

    def _comprobar(self, bien) -> None:
        if not bien:
            raise self._fallos.pop()

    def _actualizar(self, desde: int, hasta: int) -> None:
        """Copia en los camiones lo que ha escrito el núcleo."""
        filas = self.tabla[desde:hasta, len(ENTRADAS) :].tolist()
        for camion, (*tiempos, muelle, reintentos) in zip(
            self.camiones[desde:hasta], filas, strict=True
        ):
            for nombre, valor in zip(
                SALIDAS, (*tiempos, int(muelle), int(reintentos)), strict=True
            ):
                setattr(camion, nombre, valor)

    def columna(self, nombre: str) -> np.ndarray:
        """Atributo de todos los camiones."""
        return self.tabla[:, (ENTRADAS + SALIDAS).index(nombre)]

    @property
    def siguiente_t(self) -> float:
        """Instante del siguiente evento, o infinito si no quedan."""
        return self._nucleo.muelles_siguiente(self._sim)

    def avanzar(self) -> None:
        """Procesa todos los eventos del siguiente instante."""
        self._comprobar(self._nucleo.muelles_avanzar(self._sim, False))

    def correr(self) -> None:
        """Procesa los eventos que quedan."""
        self._comprobar(self._nucleo.muelles_avanzar(self._sim, True))
        self._actualizar(0, len(self.camiones))

    def queda_conductor(self) -> bool:
        return self._nucleo.muelles_queda_conductor(self._sim)

    def trasladar(self, hasta: float) -> None:
        """Ocupa a un conductor en un traslado de almacén."""
        self._nucleo.muelles_trasladar(self._sim, hasta)

    def acabar(self, t: float, camion) -> None:
        """Acaba en ``t`` la manipulación de un camión que la tenía empezada."""
        camion.t_manip = t - camion.inicio_manip_min
        self._nucleo.muelles_acabar(self._sim, t, self._fila[camion.vid])

    def medida(self) -> Medida:
        """Lo medido hasta ahora en la ventana."""
        m = Medida()
        self._nucleo.muelles_medida(self._sim, m)

        def serie(puntero, n):
            return np.ctypeslib.as_array(puntero, (n,)).copy() if n else np.empty(0)

        m.por_muelle = serie(m._por_muelle, 3 * self._n_muelles).reshape(-1, 3)
        m.cola_medianoche = serie(m._cola_medianoche, m._n_medianoches)
        m.esperas_auxiliares = serie(m._esperas_auxiliares, m._n_esperas)
        return m
