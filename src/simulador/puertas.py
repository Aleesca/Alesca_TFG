"""Cortes de suministro sobre los camiones de un año, evaluados en ``nucleo/puertas.cpp``.

Los camiones, los consumos y el saldo sin cortes llegan ya calculados. Un corte ``(desde, hasta)``,
en minutos, retiene los camiones hasta su fin o anula sus citas.
"""

import ctypes
from dataclasses import dataclass
from functools import cache, cached_property

import numpy as np

from simulador.motor import compilar

# Columnas de ``Puertas.camiones``, en el orden de ``Camion`` en puertas.cpp: minutos de llegada y
# de fin de la descarga, bastidores, familia, minutos de la entrada al fin de la descarga y de
# ocupación de la puerta, y minuto de la cita.
LLEGADA, FIN, CANTIDAD, FAMILIA, HASTA_FIN, OCUPA, CITA = range(7)


class _Puertas(ctypes.Structure):
    _fields_ = [
        ("camiones", ctypes.c_void_p),
        ("n_camiones", ctypes.c_int64),
        ("nivel", ctypes.c_void_p),
        ("minimo", ctypes.c_void_p),
        ("consumidos", ctypes.c_void_p),
        ("familias", ctypes.c_int64),
        ("minutos", ctypes.c_int64),
        ("descarga_extra", ctypes.c_void_p),
        ("liberacion", ctypes.c_double),
        ("aviso", ctypes.c_double),
        ("puertas", ctypes.c_int64),
        ("carga_max", ctypes.c_int64),
        ("por_bastidor", ctypes.c_double),
        ("margen_suelo", ctypes.c_double),
    ]


@cache
def _nucleo():
    nucleo = ctypes.CDLL(str(compilar()))
    nucleo.evaluar_cortes.restype = None
    nucleo.evaluar_cortes.argtypes = [
        ctypes.POINTER(_Puertas),
        ctypes.c_void_p,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_bool,
        ctypes.c_double,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    nucleo.visitas_retenidos.restype = ctypes.c_int64
    nucleo.visitas_retenidos.argtypes = [
        ctypes.POINTER(_Puertas),
        ctypes.c_void_p,
        ctypes.c_int64,
        ctypes.c_void_p,
    ]
    return nucleo


@dataclass(frozen=True)
class Puertas:
    """Camiones de un año ante las puertas de entrada y reglas con que se atienden.

    ``camiones`` va en orden de llegada; ``consumidos``, por familia y minuto. ``descarga_extra`` da
    los minutos que añade cada tamaño de carga, y un viaje de ``carga_max`` espera a que quepa entre
    los ``posiciones`` del suelo, que se vacían a un bastidor cada ``por_bastidor_min``.
    """

    camiones: np.ndarray
    nivel: np.ndarray
    minimo: np.ndarray
    consumidos: np.ndarray
    descarga_extra: np.ndarray
    liberacion_min: float
    aviso_min: float
    puertas: int
    carga_max: int
    posiciones: int
    por_bastidor_min: float

    @property
    def minutos(self):
        return self.consumidos.shape[1]

    @cached_property
    def _entrada(self):
        matrices = {
            "camiones": np.float64,
            "nivel": np.int64,
            "minimo": np.int64,
            "consumidos": np.int64,
            "descarga_extra": np.float64,
        }
        for nombre, tipo in matrices.items():
            matriz = getattr(self, nombre)
            if matriz.dtype != tipo or not matriz.flags.c_contiguous:
                raise TypeError(f"{nombre} debe ser una matriz contigua de {tipo.__name__}")
        # El núcleo busca los consumos de esos minutos sin comprobar los límites.
        if (
            self.camiones[:, CITA].max() - self.aviso_min >= self.minutos
            or self.camiones[:, FIN].min() + self.liberacion_min <= 0
        ):
            raise ValueError("Hay camiones fuera del periodo con consumos")
        return _Puertas(
            **{nombre: getattr(self, nombre).ctypes.data for nombre in matrices},
            n_camiones=len(self.camiones),
            familias=len(self.nivel),
            minutos=self.minutos,
            liberacion=self.liberacion_min,
            aviso=self.aviso_min,
            puertas=self.puertas,
            carga_max=self.carga_max,
            por_bastidor=self.por_bastidor_min,
            margen_suelo=(self.posiciones - self.carga_max) * self.por_bastidor_min,
        )

    @staticmethod
    def _cortes(planes):
        planes = np.ascontiguousarray(planes, dtype=np.float64)
        if planes.ndim != 3 or not planes.shape[1] or planes.shape[2] != 2 or (planes < 0).any():
            raise ValueError("Cada plan necesita algún corte (desde, hasta) dentro del año")
        return planes

    def evaluar(self, planes, *, cancelados=False, firme_h=0):
        """Menor liberado por plan y familia, y horas de cada plan hasta absorber la cola.

        ``planes`` tiene forma ``(planes, cortes, 2)``. Con ``cancelados`` se anulan las citas de los
        cortes, los pedidos siguientes reponen lo que falta y no hay cola; los citados en las
        ``firme_h`` horas posteriores a un corte ya eran firmes y traen lo previsto.
        """
        planes = self._cortes(planes)
        n, cortes, _ = planes.shape
        saldos = np.empty((n, len(self.nivel)), dtype=np.int64)
        retrasos = np.empty(n)
        _nucleo().evaluar_cortes(
            self._entrada,
            planes.ctypes.data,
            n,
            cortes,
            cancelados,
            firme_h * 60,
            saldos.ctypes.data,
            retrasos.ctypes.data,
        )
        return saldos, retrasos / 60

    def visitas_retenidos(self, cortes):
        """Visitas desde el primer corte hasta que no queda cola, con los camiones retenidos.

        Da ``(llegada, entrada, camion, descargado_antes, quedan_esperando)``.
        """
        cortes = self._cortes([cortes])
        visitas = np.empty((len(self.camiones), 5))
        n = _nucleo().visitas_retenidos(
            self._entrada, cortes.ctypes.data, cortes.shape[1], visitas.ctypes.data
        )
        return [
            (llegada, entrada, self.camiones[int(k)], int(antes), bool(quedan))
            for llegada, entrada, k, antes, quedan in visitas[:n].tolist()
        ]
