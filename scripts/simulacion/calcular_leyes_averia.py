"""Leyes de avería por tipo, rutinaria o mayor, de cada máquina y de los vehículos.

Las fuentes y los supuestos están en ``docs/criterio-modelado-evaluacion.md``, en «Averías por
tipo». Se calculan dos escenarios: la base, con la misma disponibilidad en todas las máquinas, y
la línea real, con la frecuencia publicada para cada operación.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/calcular_leyes_averia.py
"""

from __future__ import annotations

import math
from statistics import NormalDist

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import reparto
from contrastar_disponibilidad_estocastica import (
    HORAS_ANUALES,
    LEYES_AVERIA,
    escenario_disponibilidad,
)
from simulador import planta

BASE = escenario_disponibilidad("A996_base")

# Centros de mecanizado: porcentaje de las averías (si se publica), reparación media y desviación
# en horas, escala y forma de su intensidad de fallos, y si la repara un eléctrico.
PARTES_CENTRO = {
    "hidráulica": (18.0, 1.73, 2.54, 1.68e-5, 1.27, False),
    "almacén de herramientas": (12.9, 1.66, 3.35, 4.08e-3, 0.72, False),
    "eléctrica": (12.6, 0.93, 0.68, 3.43e-5, 1.17, True),
    "amarre": (10.55, 1.27, 1.33, 2.35e-5, 1.19, False),
    "protecciones": (10.4, 1.28, 1.29, 6.40e-5, 1.11, False),
    "husillo": (9.4, 2.65, 5.17, 1.22e-4, 1.02, False),
    "refrigerante": (None, 2.29, 7.68, 1.71e-4, 1.00, False),
    "husillos de bolas y guías": (None, 4.04, 13.44, 1.73e-4, 0.90, False),
    "viruta": (None, 0.98, 0.80, 7.65e-6, 1.27, False),
    "CNC": (None, 1.37, 1.75, 9.09e-9, 1.77, True),
    "lubricación": (None, 0.92, 0.28, 7.55e-6, 1.24, False),
    "neumática": (None, 0.86, 0.14, 2.01e-7, 1.43, False),
    "mesa": (None, 0.80, 0.45, 1.53e-8, 1.63, False),
    "servo": (None, 1.41, 0.28, 1.63e-10, 2.00, True),
}
FALLOS_HIDRAULICOS, CENTROS_SEGUIDOS = 144, 12
SEGUIMIENTO_CENTRO_H = 44_728  # Horas naturales, no de trabajo.
HORAS_NATURALES = 8760  # De un año.
LIMITE_MAYOR_H = 8.0  # Una avería mayor para la máquina más de un turno.

# Minutos entre averías, por tiempo transcurrido salvo ``EN_HORAS_DE_USO``, y de reparación de
# operaciones comparables.
OPERACIONES_REALES = {
    "torneado trasero": (3284.3, 43.3),
    "fresado de apoyos y muñequillas": (2896.8, 61.1),
    "ranurado de apoyos": (2903.4, 54.4),
    "ranurado y fresado de muñequillas": (1849.6, 51.9),
    "taladro de aceite": (3948.1, 45.0),
    "lavado intermedio": (1825.6, 75.9),
    "centrado y taladrado": (5631.9, 72.6),
    "torneado y rodillado de empuje": (2161.7, 56.7),
    "rectificado de apoyos": (1850.9, 50.6),
    "rectificado de muñequillas": (1852.2, 49.3),
    "equilibrado": (2619.6, 42.5),
    "desbarbado": (2167.1, 51.3),
    "lavado final": (2613.6, 48.5),
    "medición final": (3302.0, 25.6),
    "horno de inducción": (97.05 * 60, 1.44 * 60),
}
EN_HORAS_DE_USO = frozenset({"horno de inducción"})
CENTROS = ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "centro_tapa")
# Las demás máquinas. Con varias operaciones comparables se toma la de peor disponibilidad.
LAVADORA = ("lavado intermedio", "lavado final")
COMPARABLES = {
    "centro_taladrado_OP60_110": ("taladro de aceite", "centrado y taladrado"),
    "lavadora_culata": LAVADORA,
    "lavadora_tapa": LAVADORA,
    "torno_pistas_OP20": ("torneado trasero",),
    "turn_mill_OP30_40_50": (
        "fresado de apoyos y muñequillas",
        "ranurado de apoyos",
        "ranurado y fresado de muñequillas",
    ),
    "celda_induccion_OP70": ("horno de inducción",),
    "horno_revenido_OP80": ("lavado intermedio",),
    "rectificadora_cbn_OP90": ("rectificado de apoyos", "rectificado de muñequillas"),
    "torno_extremos_OP100": ("torneado y rodillado de empuje",),
    "desbarbado_lavado_OP120": ("desbarbado", "lavado final"),
    "equilibradora_OP130": ("equilibrado",),
    "control_final_OP140": ("medición final",),
}
SIN_MAYORES = frozenset({"control_final_OP140"})

# Trabajo del técnico en una avería mayor, en horas: antes y después de esperar el repuesto. En el
# horno se espera a que enfríe y después hay que calentarlo. Mientras tanto la pieza sale y, tras el
# mismo apartado que un ciclo cortado, repite la operación en otra máquina.
APARTADO_H = planta.CUARENTENA_S / 3600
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
MAYOR_ELECTRICA = frozenset({"celda_induccion_OP70"})  # El generador.
# Con el conjunto guardado en planta solo falta traerlo del almacén. Con la entrega contratada, la
# espera no pasa del plazo.
TRAER_CONJUNTO_H = 0.5
ENTREGA_CONTRATADA_H = 24.0

# Vehículos: averías al año, minutos de reparación y si la hace un mecánico. Todas duran la media de
# su tipo. Las mayores cambian el conjunto y sus minutos no se usan.
PARTES_VEHICULO = {
    "software": (6.0, 30, False),
    "accesorios de carga": (2.0, 30, True),
    "batería": (1.25, 60, False),
    "navegación": (0.875, 60, False),
    "seguridad": (0.375, 40, False),
}
PARTES_VEHICULO_MAYORES = {"tracción": 1.5, "dirección": 0.25, "freno": 0.2}
MAYOR_VEHICULO = {"trabajo_inicial_h": 1.0, "espera_h": 24.0, "trabajo_final_h": 3.0}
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


def _lognormal(probabilidad, primero, segundo):
    """Media y sigma de la lognormal con los mismos dos momentos que una parte de la mezcla."""
    media = primero / probabilidad
    return media, math.sqrt(math.log(segundo / probabilidad / media**2))


def calcular_medidas(mayor):
    """Lo que dura una avería mayor con el conjunto en planta y con su entrega contratada."""
    fija, media, sigma = mayor["fija_h"], mayor["media_h"], mayor["sigma"]
    espera = media - fija
    desviacion = espera * math.sqrt(math.exp(sigma**2) - 1)
    cola = _momentos_cola(espera, desviacion, ENTREGA_CONTRATADA_H)
    completos = (1.0, espera, espera**2 + desviacion**2)
    espera_24h, sigma_24h = _lognormal(
        *(
            m - c + ENTREGA_CONTRATADA_H**k * cola[0]
            for k, (m, c) in enumerate(zip(completos, cola, strict=True))
        )
    )
    # Con dispersión en las dos, cada año repite los mismos sorteos que sin medidas.
    return {
        "en_planta": {"media_h": fija + TRAER_CONJUNTO_H, "sigma": sigma},
        "entrega_24h": {"media_h": fija + espera_24h, "sigma": sigma_24h},
    }


def calcular_centro():
    """Reparte las averías de los centros en rutinarias y mayores según lo que duran."""
    intensidad = {
        p: escala * SEGUIMIENTO_CENTRO_H**forma
        for p, (pct, _, _, escala, forma, _) in PARTES_CENTRO.items()
        if pct is None
    }
    resto = 1 - sum(pct for pct, *_ in PARTES_CENTRO.values() if pct is not None) / 100
    todas, mayores, electricas = [0.0] * 3, [0.0] * 3, [0.0, 0.0]
    por_conjunto = {}
    duraciones = dict.fromkeys((0.5, 2.0, LIMITE_MAYOR_H), 0.0)
    for parte, (pct, media, desviacion, _, _, electrica) in PARTES_CENTRO.items():
        peso = (
            resto * intensidad[parte] / sum(intensidad.values())
            if pct is None
            else pct / 100
        )
        completos = (1.0, media, media**2 + desviacion**2)
        cola = _momentos_cola(media, desviacion, LIMITE_MAYOR_H)
        for k in range(3):
            todas[k] += peso * completos[k]
            mayores[k] += peso * cola[k]
        por_conjunto[parte] = peso * cola[0]
        if electrica:
            electricas[0] += peso * (1 - cola[0])
            electricas[1] += peso * cola[0]
        for limite in duraciones:
            duraciones[limite] += peso * _momentos_cola(media, desviacion, limite)[0]
    rutinarias = [a - b for a, b in zip(todas, mayores, strict=True)]
    media_rutinaria, sigma_rutinaria = _lognormal(*rutinarias)
    # Las mayores duran el límite y un exceso sorteado: así ninguna baja de él.
    probabilidad, primero, segundo = mayores
    exceso, sigma_exceso = _lognormal(
        probabilidad,
        primero - LIMITE_MAYOR_H * probabilidad,
        segundo - 2 * LIMITE_MAYOR_H * primero + LIMITE_MAYOR_H**2 * probabilidad,
    )
    averias = FALLOS_HIDRAULICOS / (PARTES_CENTRO["hidráulica"][0] / 100)
    return {
        "averias_al_ano": averias
        / CENTROS_SEGUIDOS
        / (SEGUIMIENTO_CENTRO_H / HORAS_NATURALES),
        "parte_mayores": mayores[0],
        "horas_de_mayores": mayores[1] / todas[1],
        "mayores_por_conjunto": {p: x / mayores[0] for p, x in por_conjunto.items()},
        "averias_que_superan_h": duraciones,
        "rutinaria": {
            "media_h": media_rutinaria,
            "sigma": sigma_rutinaria,
            "mecanica": 1 - electricas[0] / rutinarias[0],
        },
        "mayor": {
            "media_h": LIMITE_MAYOR_H + exceso,
            "fija_h": LIMITE_MAYOR_H,
            "sigma": sigma_exceso,
            "mecanica": 1 - electricas[1] / mayores[0],
        },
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


def _disponibilidad_real(operacion):
    entre_averias, reparacion = OPERACIONES_REALES[operacion]
    return entre_averias / (entre_averias + reparacion)


def calcular_ocupacion():
    """Parte del tiempo que cada máquina pasa ocupada en un año de la base."""
    ano = ajuste.simular_anual(
        (reparto.CADENCIA, fiab.MANTENIMIENTO, fiab.REPARTO_BASE, fiab.SEMILLA_INICIAL)
    )
    parque, horas = planta.entradas()[1], ajuste.horas_necesarias(ano)
    return {
        r: ano["ocupado_por_recurso_h"][r] / parque[r] / horas
        for r in (*CENTROS, *COMPARABLES)
    }


def calcular_maquinas(centro, ocupacion):
    """Leyes de cada máquina en los dos escenarios.

    La frecuencia de la línea real se publica por tiempo transcurrido y se pasa a horas ocupadas con
    la ``ocupacion`` de la base. Fuera de ``CENTROS`` solo se conoce la de las rutinarias, y las
    mayores llegan como en la base.
    """
    base, real, comparadas = {}, {}, {}
    for recurso in (*CENTROS, *COMPARABLES):
        if recurso in CENTROS:
            operacion, uso = "centros de automoción", ocupacion[recurso]
            real_h = HORAS_ANUALES / centro["averias_al_ano"] * uso
            tipos = {"rutinaria": centro["rutinaria"]}
        else:
            operacion = min(COMPARABLES[recurso], key=_disponibilidad_real)
            uso = 1.0 if operacion in EN_HORAS_DE_USO else ocupacion[recurso]
            entre_averias_min, reparacion_min = OPERACIONES_REALES[operacion]
            real_h = entre_averias_min / 60 * uso
            tipos = {
                "rutinaria": {
                    "media_h": reparacion_min / 60,
                    "sigma": BASE["sigma_reparacion"],
                }
            }
        comparadas[recurso] = {"operacion": operacion, "ocupacion": uso}
        partes = {"rutinaria": 1.0}
        if recurso not in SIN_MAYORES:
            horno = recurso == "horno_revenido_OP80"
            tipos["mayor"] = centro["mayor"] | (
                TRABAJO_MAYOR_HORNO if horno else TRABAJO_MAYOR
            )
            if recurso in MAYOR_ELECTRICA:
                tipos["mayor"]["mecanica"] = 0.0
            elif recurso not in CENTROS:
                del tipos["mayor"]["mecanica"]  # Vale el reparto de la planta.
            partes = {
                "rutinaria": 1 - centro["parte_mayores"],
                "mayor": centro["parte_mayores"],
            }
        a_t = BASE["disponibilidad_objetivo"]
        ttf_h = (
            sum(p * tipos[n]["media_h"] for n, p in partes.items()) * a_t / (1 - a_t)
        )
        entre_averias = {n: ttf_h / p for n, p in partes.items()}
        base[recurso] = _ley(entre_averias, tipos)
        if recurso in CENTROS:
            entre_averias = {n: real_h / p for n, p in partes.items()}
        else:
            entre_averias["rutinaria"] = real_h
        real[recurso] = _ley(entre_averias, tipos)
    return base, real, comparadas


def calcular_vehiculos():
    """Ley de un vehículo por hora en misión; la fuente reparte sus averías en el año natural."""
    al_ano = sum(n for n, *_ in PARTES_VEHICULO.values())
    menor = {
        "media_h": sum(n * minutos for n, minutos, _ in PARTES_VEHICULO.values())
        / al_ano
        / 60,
        "sigma": None,
        "mecanica": sum(n for n, _, mecanica in PARTES_VEHICULO.values() if mecanica)
        / al_ano,
    }
    menor["fija_h"] = menor["media_h"]
    mayor = {
        "media_h": sum(MAYOR_VEHICULO.values()),
        "fija_h": sum(MAYOR_VEHICULO.values()),
        "sigma": None,
        "mecanica": 1.0,
        "trabajo_inicial_h": MAYOR_VEHICULO["trabajo_inicial_h"],
        "trabajo_final_h": MAYOR_VEHICULO["trabajo_final_h"],
        "rearranque_h": 0.0,
    }
    ley = _ley(
        {
            "rutinaria": HORAS_NATURALES / al_ano,
            "mayor": HORAS_NATURALES / sum(PARTES_VEHICULO_MAYORES.values()),
        },
        {"rutinaria": menor, "mayor": mayor},
    )
    return {
        "ley": ley,
        "reservas": RESERVAS_POR_SUBFLOTA,
        "cambio_reserva_h": CAMBIO_RESERVA_H,
    }


def calcular():
    centro = calcular_centro()
    base, real, comparadas = calcular_maquinas(centro, calcular_ocupacion())
    return {
        "centros_publicados": centro,
        "comparables": comparadas,
        "maquinas": {"base": base, "real": real},
        "medidas": calcular_medidas(centro["mayor"]),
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
