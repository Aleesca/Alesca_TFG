"""Leyes de avería por tipo, rutinaria o mayor, de cada máquina y de los vehículos.

Las fuentes y los supuestos están en ``docs/criterio-modelado-evaluacion.md``, en «Averías por
tipo». En la planta adoptada (``A996_medidas``) la frecuencia común se fija al 99,6 % con entrega
en 24 h en todas las máquinas y los conjuntos en planta acortan las mayores sin variar esa
frecuencia. En los escalones degradados (``A990_medidas`` y ``A980_medidas``) la frecuencia común
se calibra sobre la planta ya equipada para que su disponibilidad media ponderada por parque sea
el 99,0 % y el 98,0 % efectivos manteniendo las mismas estrategias de taller. En los vehículos se
sigue el mismo criterio: frecuencia fijada al 95 % contractual con entrega en 24 h y espera
acortada con el paquete de repuestos críticos en planta.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/calcular_leyes_averia.py
"""

from __future__ import annotations

import math
from statistics import NormalDist

import almacen_datos as datos
from contrastar_disponibilidad_estocastica import (
    CONJUNTOS_EN_PLANTA,
    ENTREGA_CONTRATADA_H,
    ESCENARIOS_POR_TIPO,
    LEYES_AVERIA,
    RECURSOS_MANUALES,
    TRAER_CONJUNTO_H,
    escenario_disponibilidad,
)
from simulador import planta

BASE = escenario_disponibilidad("A996_base")

# Centros de mecanizado publicados: porcentaje de las averías (si se publica), reparación media y
# desviación en horas, y escala y forma de su intensidad de fallos. Aportan la fracción de averías
# mayores, los conjuntos críticos de los centros y el contraste de frecuencia frente al 99,6 %.
PARTES_CENTRO = {
    "hidráulica": (18.0, 1.73, 2.54, 1.68e-5, 1.27),
    "almacén de herramientas": (12.9, 1.66, 3.35, 4.08e-3, 0.72),
    "eléctrica": (12.6, 0.93, 0.68, 3.43e-5, 1.17),
    "amarre": (10.55, 1.27, 1.33, 2.35e-5, 1.19),
    "protecciones": (10.4, 1.28, 1.29, 6.40e-5, 1.11),
    "husillo": (9.4, 2.65, 5.17, 1.22e-4, 1.02),
    "refrigerante": (None, 2.29, 7.68, 1.71e-4, 1.00),
    "husillos de bolas y guías": (None, 4.04, 13.44, 1.73e-4, 0.90),
    "viruta": (None, 0.98, 0.80, 7.65e-6, 1.27),
    "CNC": (None, 1.37, 1.75, 9.09e-9, 1.77),
    "lubricación": (None, 0.92, 0.28, 7.55e-6, 1.24),
    "neumática": (None, 0.86, 0.14, 2.01e-7, 1.43),
    "mesa": (None, 0.80, 0.45, 1.53e-8, 1.63),
    "servo": (None, 1.41, 0.28, 1.63e-10, 2.00),
}
FALLOS_HIDRAULICOS, CENTROS_SEGUIDOS = 144, 12
SEGUIMIENTO_CENTRO_H = 44_728  # Horas naturales, no de trabajo.
HORAS_NATURALES = 8760  # De un año.
LIMITE_MAYOR_H = 8.0  # Una avería mayor para la máquina más de un turno.

SIN_MAYORES = frozenset({"control_final_OP140"})
MAYOR_ELECTRICA = frozenset({"celda_induccion_OP70"})  # El generador.

# Trabajo del técnico en una avería mayor, en horas: antes y después de esperar el repuesto. En el
# horno se añade una hora de enfriado y después hay que calentarlo. Mientras tanto la pieza sale y,
# tras el mismo apartado que un ciclo cortado, repite la operación en otra máquina.
APARTADO_H = planta.CUARENTENA_S / 3600
ENFRIADO_HORNO_H = 1.0
TRABAJO_MAYOR = {
    "trabajo_inicial_h": 3.0,
    "trabajo_final_h": 5.0,
    "rearranque_h": 0.0,
    "apartado_h": APARTADO_H,
}
TRABAJO_MAYOR_HORNO = {
    "trabajo_inicial_h": 0.5,
    "trabajo_final_h": 5.0,
    "rearranque_h": 1.5,
    "apartado_h": APARTADO_H,
}

# Vehículos: pesos relativos por subsistema, minutos de reparación rutinaria y si la hace un
# mecánico. La frecuencia se fija con la disponibilidad contratada (95 %) bajo entrega en 24 h; el
# paquete de repuestos críticos en planta acorta la espera de las mayores a ``TRAER_CONJUNTO_H``
# sin variar su frecuencia.
DISPONIBILIDAD_VEHICULOS = 0.95
PARTES_VEHICULO = {
    "software": (6.0, 30, False),
    "accesorios de carga": (2.0, 30, True),
    "batería": (1.25, 60, False),
    "navegación": (0.875, 60, False),
    "seguridad": (0.375, 40, False),
}
PARTES_VEHICULO_MAYORES = {"tracción": 1.5, "dirección": 0.25, "freno": 0.2}
TRABAJO_MAYOR_VEHICULO = {"trabajo_inicial_h": 1.0, "trabajo_final_h": 3.0}
RESERVAS_POR_SUBFLOTA = 1
CAMBIO_RESERVA_H = 0.5


def _momentos_cola(media, desviacion, limite):
    """Probabilidad, media y segundo momento parciales de una lognormal por encima del límite."""
    varianza = math.log1p((desviacion / media) ** 2)
    sigma, centro = math.sqrt(varianza), math.log(media) - varianza / 2
    return [
        math.exp(k * centro + k * k * varianza / 2)
        * NormalDist().cdf((centro + k * varianza - math.log(limite)) / sigma)
        for k in range(3)
    ]


def calcular_centro():
    """Frecuencia anual, parte de averías mayores y reparto por conjunto de los centros."""
    intensidad = {
        p: escala * SEGUIMIENTO_CENTRO_H**forma
        for p, (pct, _, _, escala, forma) in PARTES_CENTRO.items()
        if pct is None
    }
    resto = 1 - sum(pct for pct, *_ in PARTES_CENTRO.values() if pct is not None) / 100
    por_conjunto = {}
    for parte, (pct, media, desviacion, _, _) in PARTES_CENTRO.items():
        peso = (
            resto * intensidad[parte] / sum(intensidad.values())
            if pct is None
            else pct / 100
        )
        por_conjunto[parte] = peso * _momentos_cola(media, desviacion, LIMITE_MAYOR_H)[0]
    parte_mayores = sum(por_conjunto.values())
    averias = FALLOS_HIDRAULICOS / (PARTES_CENTRO["hidráulica"][0] / 100)
    return {
        "averias_al_ano": averias
        / CENTROS_SEGUIDOS
        / (SEGUIMIENTO_CENTRO_H / HORAS_NATURALES),
        "parte_mayores": parte_mayores,
        "mayores_por_conjunto": {p: x / parte_mayores for p, x in por_conjunto.items()},
    }


def _ley(ttf_por_tipo_h, tipos):
    """Une los tipos, cada uno con su tiempo entre averías, en una sola ley."""
    ttf_h = 1 / sum(1 / t for t in ttf_por_tipo_h.values())
    media_h = sum(ttf_h / t * tipos[n]["media_h"] for n, t in ttf_por_tipo_h.items())
    return {
        "media_ttf_h": ttf_h,
        "media_reparacion_h": media_h,
        "disponibilidad": ttf_h / (ttf_h + media_h),
        "tipos": {
            n: {"peso": ttf_h / t, **tipos[n]} for n, t in ttf_por_tipo_h.items()
        },
    }


def parque_con_ley():
    """Unidades instaladas de cada máquina con ley de avería (las 79 máquinas y ``OP-140``)."""
    return {
        r: uds
        for r, uds in planta.entradas()[1].items()
        if r not in RECURSOS_MANUALES or r in SIN_MAYORES
    }


def _base_mayor_h(recurso):
    horno = recurso == "horno_revenido_OP80"
    trabajo = TRABAJO_MAYOR_HORNO if horno else TRABAJO_MAYOR
    return (
        trabajo["trabajo_inicial_h"]
        + (ENFRIADO_HORNO_H if horno else 0.0)
        + trabajo["trabajo_final_h"]
        + trabajo["rearranque_h"]
    ), trabajo


def calcular_maquinas(parte_mayores, disponibilidad, *, calibrar_adoptada=False):
    """Ley común para todas las máquinas a una disponibilidad objetivo.

    Por defecto (``A996_medidas``), la frecuencia común se fija con ``ENTREGA_CONTRATADA_H`` en
    todas las máquinas y los recursos de ``CONJUNTOS_EN_PLANTA`` acortan después su avería mayor a
    ``TRAER_CONJUNTO_H`` sin variar su frecuencia. Con ``calibrar_adoptada=True`` (``A990_medidas``
    y ``A980_medidas``), la frecuencia común de las 79 máquinas con mayores se calibra con la
    reparación media ponderada por parque ya equipada, para que la disponibilidad resultante de la
    planta coincida con el objetivo sin penalizar la frecuencia de las máquinas con repuestos.
    """
    parque = parque_con_ley()
    rutinaria = {
        "media_h": BASE["mttr_s"] / 3600,
        "sigma": BASE["sigma_reparacion"],
    }
    en_planta = frozenset(CONJUNTOS_EN_PLANTA)
    partes = {"rutinaria": 1 - parte_mayores, "mayor": parte_mayores}

    medias_ref = {}
    for recurso in parque:
        if recurso in SIN_MAYORES:
            continue
        base_mayor_h, _ = _base_mayor_h(recurso)
        espera_ref_h = (
            TRAER_CONJUNTO_H
            if calibrar_adoptada and recurso in en_planta
            else ENTREGA_CONTRATADA_H
        )
        medias_ref[recurso] = (
            partes["rutinaria"] * rutinaria["media_h"]
            + partes["mayor"] * (base_mayor_h + espera_ref_h)
        )
    if calibrar_adoptada:
        total_uds = sum(parque[r] for r in medias_ref)
        media_comun_h = sum(parque[r] * m for r, m in medias_ref.items()) / total_uds
    else:
        media_comun_h = next(iter(medias_ref.values()))
    ttf_comun_h = media_comun_h * disponibilidad / (1 - disponibilidad)
    entre_averias_comun = {n: ttf_comun_h / p for n, p in partes.items()}

    leyes = {}
    for recurso in parque:
        tipos = {"rutinaria": dict(rutinaria)}
        if recurso in SIN_MAYORES:
            ttf_h = rutinaria["media_h"] * disponibilidad / (1 - disponibilidad)
            leyes[recurso] = _ley({"rutinaria": ttf_h}, tipos)
            continue
        base_mayor_h, trabajo = _base_mayor_h(recurso)
        espera_h = TRAER_CONJUNTO_H if recurso in en_planta else ENTREGA_CONTRATADA_H
        duracion_mayor_h = base_mayor_h + espera_h
        mayor = {
            "media_h": duracion_mayor_h,
            "fija_h": duracion_mayor_h,
            "sigma": None,
            **trabajo,
        }
        if recurso in MAYOR_ELECTRICA:
            mayor["mecanica"] = 0.0
        tipos["mayor"] = mayor
        leyes[recurso] = _ley(entre_averias_comun, tipos)
    return leyes


def calcular_vehiculos():
    """Ley de un vehículo por hora en misión: frecuencia al 95 % con entrega 24 h y kit en planta."""
    rutinarias = sum(n for n, *_ in PARTES_VEHICULO.values())
    mayores = sum(PARTES_VEHICULO_MAYORES.values())
    total = rutinarias + mayores
    partes = {"rutinaria": rutinarias / total, "mayor": mayores / total}
    menor = {
        "media_h": sum(n * minutos for n, minutos, _ in PARTES_VEHICULO.values())
        / rutinarias
        / 60,
        "sigma": None,
        "mecanica": sum(n for n, _, mecanica in PARTES_VEHICULO.values() if mecanica)
        / rutinarias,
    }
    menor["fija_h"] = menor["media_h"]
    trabajo_mayor_h = sum(TRABAJO_MAYOR_VEHICULO.values())
    media_ref_h = (
        partes["rutinaria"] * menor["media_h"]
        + partes["mayor"] * (trabajo_mayor_h + ENTREGA_CONTRATADA_H)
    )
    ttf_h = media_ref_h * DISPONIBILIDAD_VEHICULOS / (1 - DISPONIBILIDAD_VEHICULOS)
    duracion_mayor_h = trabajo_mayor_h + TRAER_CONJUNTO_H
    mayor = {
        "media_h": duracion_mayor_h,
        "fija_h": duracion_mayor_h,
        "sigma": None,
        "mecanica": 1.0,
        "trabajo_inicial_h": TRABAJO_MAYOR_VEHICULO["trabajo_inicial_h"],
        "trabajo_final_h": TRABAJO_MAYOR_VEHICULO["trabajo_final_h"],
        "rearranque_h": 0.0,
    }
    ley = _ley({n: ttf_h / p for n, p in partes.items()}, {"rutinaria": menor, "mayor": mayor})
    return {
        "ley": ley,
        "reservas": RESERVAS_POR_SUBFLOTA,
        "cambio_reserva_h": CAMBIO_RESERVA_H,
    }


def calcular():
    centro = calcular_centro()
    return {
        "centros_publicados": centro,
        "maquinas": {
            esc["id"]: calcular_maquinas(
                centro["parte_mayores"],
                esc["disponibilidad_objetivo"],
                calibrar_adoptada=esc["id"] != "A996_medidas",
            )
            for esc in ESCENARIOS_POR_TIPO
        },
        "vehiculos": calcular_vehiculos(),
    }


if __name__ == "__main__":
    registro = calcular()
    datos.save(LEYES_AVERIA, registro, ensure_ascii=False, indent=2)
    print(registro["centros_publicados"])
    for escenario, leyes in registro["maquinas"].items():
        for recurso, ley in leyes.items():
            print(
                f"{escenario} {recurso:26} {ley['media_ttf_h']:7.1f} h entre averías, "
                f"{ley['media_reparacion_h']:5.2f} h, {ley['disponibilidad']:.2%}"
            )
    print(registro["vehiculos"])
