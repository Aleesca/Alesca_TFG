"""Replanteo en suelo de OP-IN y OP-OUT: acopios, vacíos, inspección y paso peatonal.

Da los recorridos de la contrapesada que usa el DES de muelles, los accesos de los AGV y las posiciones
que caben, y sigue la ocupación del carril de vacíos de OP-IN. Las fuentes de los anchos están en
``docs/distribucion-planta.md``.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/distribucion_planta/replantear_muelles.py
"""

import math
from dataclasses import dataclass
from functools import cache
from itertools import combinations

from shapely.geometry import box

import almacen_datos as datos
import distribucion_elegida

ENCAJE = "data/distribucion-planta/resultados/encaje-comercial.json"
INTRA = "data/fabricacion/resultados/intralogistica-automatizada.json"
DESTINO = "data/distribucion-planta/resultados/replanteo-op-in.json"
OP_IN = "SUP-01-07-OP-IN"
OP_OUT = "SUP-01-07-OP-OUT"
FAMILIAS = ("culata", "tapa", "cigüeñal")
VACIOS_POR_CAMION = 26
PUERTAS = 2
SEPARACION_PUERTAS_M = 6.0
LLENOS_POR_PUERTA = 26
# Bastidor de 1,2 × 1,0 m tomado por el lado de 1,0 m.
ANCHO_BASTIDOR_M, FONDO_BASTIDOR_M = 1.0, 1.2
# Separación lateral y de testero de un AGV con almacenamiento en bloque, y la del MiR1200 de referencia.
SEPARACION_M = (0.20, 0.10)
SEPARACION_MIR1200_M = (0.30, 0.25)
BANDA_PEATONAL_M = 1.2
PASILLO_TRABAJO_M = 3.6
FRENTE_PUERTAS_M = 4.0
FONDO_LLENOS = 4
FONDO_INSPECCION_M = 1.8
PUESTOS_INSPECCION = 6
ALTURAS_SI_SE_CERTIFICA = (2, 3)
COMPARADAS = ("posiciones_llenos", "posiciones_vacios", "ancho_pasillo_central_m")


@dataclass(frozen=True)
class Zona:
    """Rectángulo del replanteo, en coordenadas de la nave."""

    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def caja(self):
        return box(self.x0, self.y0, self.x1, self.y1)


@cache
def _elementos():
    return {e["id"]: e for e in distribucion_elegida.cargar()["layout"]["elementos"]}


def _enteros(largo, paso):
    return int(largo / paso + 1e-9)


@cache
def replanteo(separacion=SEPARACION_M):
    """Zonas y posiciones a una altura, con todo el fondo libre dedicado al carril de vacíos.

    Los llenos quedan en calles norte-sur que el AGV toma desde TRUNK-DIV-W. Los vacíos ocupan calles
    este-oeste: el AGV las llena desde TRUNK-MID1 y la contrapesada las vacía por el oeste, sin
    coincidir nunca los dos equipos en la misma calle.
    """
    paso_calle, paso_fondo = ANCHO_BASTIDOR_M + separacion[0], FONDO_BASTIDOR_M + separacion[1]
    e = _elementos()[OP_IN]
    x0, y0 = e["x_m"], e["y_m"]
    x1, y1 = x0 + e["ancho_m"], y0 + e["alto_m"]
    y_util = y1 - BANDA_PEATONAL_M
    calles_llenos = PUERTAS * -(-LLENOS_POR_PUERTA // FONDO_LLENOS)
    x_llenos = x0 + FRENTE_PUERTAS_M
    x_pasillo = x_llenos + calles_llenos * paso_calle
    y_llenos = y0 + FONDO_LLENOS * paso_fondo
    x_vacios = x_pasillo + PASILLO_TRABAJO_M
    calles = _enteros(y_util - y0, paso_calle)
    fondo = _enteros(x1 - x_vacios, paso_fondo)
    y_inspeccion = y_util - FONDO_INSPECCION_M
    zonas = {
        "frente_puertas": Zona(x0, y0, x_llenos, y_util),
        "llenos": Zona(x_llenos, y0, x_pasillo, y_llenos),
        "pasillo_central": Zona(x_llenos, y_llenos, x_pasillo, y_inspeccion),
        "inspeccion_y_danados": Zona(
            x_pasillo - PUESTOS_INSPECCION * paso_fondo, y_inspeccion, x_pasillo, y_util
        ),
        "pasillo_de_vacios": Zona(x_pasillo, y0, x_vacios, y_util),
        "carril_vacios": Zona(x1 - fondo * paso_fondo, y0, x1, y0 + calles * paso_calle),
        "paso_peatonal": Zona(x0, y_util, x1, y1),
    }
    return {
        "zonas": zonas,
        "contorno": Zona(x0, y0, x1, y1),
        "calles_vacios": calles,
        "fondo_vacios": fondo,
        "posiciones_vacios": calles * fondo,
        "posiciones_llenos": calles_llenos * FONDO_LLENOS,
        "ancho_pasillo_central_m": round(y_inspeccion - y_llenos, 2),
    }


def _recorridos_puertas(r, zonas_nombres):
    """Distancia media de ida, en ángulo recto, desde una puerta hasta cada zona indicada."""
    z, c = r["zonas"], r["contorno"]
    centro = (c.y0 + c.y1) / 2
    puertas = [centro + s * SEPARACION_PUERTAS_M / 2 for s in (-1, 1)]
    eje = (z["pasillo_central"].y0 + z["pasillo_central"].y1) / 2

    def _media_abs(zona, y):
        if not zona.y0 < eje < zona.y1:
            return abs(y - eje)
        return ((eje - zona.y0) ** 2 + (zona.y1 - eje) ** 2) / (2 * (zona.y1 - zona.y0))

    def media(zona):
        x = (zona.x0 + zona.x1) / 2
        y = (zona.y0 + zona.y1) / 2
        return sum(abs(p - eje) + x - c.x0 + _media_abs(zona, y) for p in puertas) / PUERTAS

    return {clave: round(media(z[nombre]), 2) for clave, nombre in zonas_nombres.items()}


def recorridos_m():
    """Distancia media de ida, en ángulo recto, desde una puerta hasta los llenos y los vacíos."""
    return _recorridos_puertas(replanteo(), {"llenos": "llenos", "vacios": "carril_vacios"})


@cache
def replanteo_out(separacion=SEPARACION_M):
    """Zonas y posiciones a una altura en OP-OUT, con pasillo sur libre de pilares junto a ALM-PT.

    ``pasillo_central`` corre al sur frente a la transferencia de ``ALM-PT``, libre de pilares.
    Al norte quedan ``pedido`` (producto terminado limpio) y, tras ``pasillo_segregacion``,
    ``retorno`` (vacíos del cliente), ambos en calles norte-sur de fondo 4 servidas desde el sur;
    la inspección y acondicionamiento ocupa la reserva este.
    """
    paso_calle, paso_fondo = ANCHO_BASTIDOR_M + separacion[0], FONDO_BASTIDOR_M + separacion[1]
    e = _elementos()[OP_OUT]
    x0, y0 = e["x_m"], e["y_m"]
    x1, y1 = x0 + e["ancho_m"], y0 + e["alto_m"]
    y_util = y1 - BANDA_PEATONAL_M
    calles_por_puerta = -(-LLENOS_POR_PUERTA // FONDO_LLENOS)
    calles_bloque = PUERTAS * calles_por_puerta
    ancho_bloque = calles_bloque * paso_calle
    y_inspeccion = y_util - FONDO_INSPECCION_M
    y_bloques = y_inspeccion - FONDO_LLENOS * paso_fondo
    x_pedido = x0 + FRENTE_PUERTAS_M
    x_segregacion = x_pedido + ancho_bloque
    x_retorno = x_segregacion + PASILLO_TRABAJO_M
    x_fin = x_retorno + ancho_bloque
    zonas = {
        "frente_puertas": Zona(x0, y0, x_pedido, y_util),
        "pasillo_central": Zona(x_pedido, y0, x_fin, y_bloques),
        "pedido": Zona(x_pedido, y_bloques, x_segregacion, y_inspeccion),
        "pasillo_segregacion": Zona(x_segregacion, y_bloques, x_retorno, y_inspeccion),
        "retorno": Zona(x_retorno, y_bloques, x_fin, y_inspeccion),
        "inspeccion_y_acondicionamiento": Zona(
            x_fin, y_inspeccion, x_fin + PUESTOS_INSPECCION * paso_fondo, y_util
        ),
        "paso_peatonal": Zona(x0, y_util, x1, y1),
    }
    posiciones = calles_bloque * FONDO_LLENOS
    return {
        "zonas": zonas,
        "contorno": Zona(x0, y0, x1, y1),
        "calles_por_puerta": calles_por_puerta,
        "posiciones_pedido": posiciones,
        "posiciones_retorno": posiciones,
        "ancho_pasillo_central_m": round(y_bloques - y0, 2),
        "ancho_segregacion_m": round(x_retorno - x_segregacion, 2),
        "reserva_este_m": round(x1 - x_fin, 2),
    }


def recorridos_out_m():
    """Distancia media de ida, en ángulo recto, desde una puerta hasta ``pedido`` y ``retorno``."""
    return _recorridos_puertas(replanteo_out(), {"pedido": "pedido", "retorno": "retorno"})


def recorridos_alm_pt_m():
    """Distancia media de ida desde el centro de transferencia de ALM-PT hasta cada bloque de OP-OUT."""
    z = replanteo_out()["zonas"]
    alm_pt = _elementos()["ALM-PT"]
    x_paso, y_paso = alm_pt["x_m"] + alm_pt["ancho_m"] / 2, z["pasillo_central"].y0
    eje = (z["pasillo_central"].y0 + z["pasillo_central"].y1) / 2

    def media(zona):
        return (
            abs(eje - y_paso)
            + abs((zona.x0 + zona.x1) / 2 - x_paso)
            + abs((zona.y0 + zona.y1) / 2 - eje)
        )

    return {"pedido": round(media(z["pedido"]), 2), "retorno": round(media(z["retorno"]), 2)}


def accesos_agv_m():
    """Puntos de los troncales donde el AGV entra al carril de vacíos y a los llenos."""
    z = replanteo()["zonas"]
    este, sur = (_elementos()[p] for p in ("TRUNK-MID1", "TRUNK-DIV-W"))
    vacios, llenos = z["carril_vacios"], z["llenos"]
    return {
        "vacios": (
            round(este["x_m"] + este["ancho_m"] / 2, 3),
            round((vacios.y0 + vacios.y1) / 2, 3),
        ),
        "llenos": (round((llenos.x0 + llenos.x1) / 2, 3), round(sur["y_m"] + sur["alto_m"] / 2, 3)),
    }


def entrada_media_carril_m():
    """Recorrido medio del AGV desde el eje de TRUNK-MID1 hasta el hueco de una calle de vacíos."""
    carril = replanteo()["zonas"]["carril_vacios"]
    return accesos_agv_m()["vacios"][0] - (carril.x0 + carril.x1) / 2


def entrada_media_llenos_m():
    """Recorrido medio del AGV desde el eje de TRUNK-DIV-W hasta el hueco de una calle de llenos."""
    llenos = replanteo()["zonas"]["llenos"]
    return (llenos.y0 + llenos.y1) / 2 - accesos_agv_m()["llenos"][1]


def ocupacion_carril(retraso_min=0.0, jornadas=10):
    """Mayor número de vacíos en suelo, por familia y en total, si un camión llega ``retraso_min`` tarde.

    Los vacíos se generan al ritmo de consumo. Cada camión empieza a cargarlos al terminar su descarga y
    se lleva los que haya, hasta ``VACIOS_POR_CAMION``. Se retrasa el que sigue al hueco entre jornadas.
    """
    import dimensionar_muelles_des as muelles

    intra = datos.load(INTRA)
    viajes = next(
        f["viajes_anuales"]
        for f in intra["desglose_cargas_y_flujos"]["flujos_od_medidos"]
        if f["id"] == "L-04"
    )
    ritmo = viajes / (intra["parametros_base"]["apertura_h_anuales"] * 60)
    hasta_carga = muelles.MANIOBRA_PLAYA_MIN + muelles.SETUP_MUELLE_MIN + muelles.DESCARGA_IN_MIN
    minutos = jornadas * muelles.JORNADA_MIN
    total, por_familia = [0.0] * minutos, {}
    for familia in FAMILIAS:
        citas = [v.cita for v in muelles.citas_dia() if v.flujo == "IN" and v.familia == familia]
        cargas = [j * muelles.JORNADA_MIN + c for j in range(jornadas) for c in citas]
        cargas[(jornadas // 2) * len(citas)] += retraso_min
        cargas = {round(c + hasta_carga) for c in cargas}
        saldo, maximo = 0.0, 0.0
        for t in range(minutos):
            saldo += ritmo
            total[t] += saldo
            maximo = max(maximo, saldo)
            if t in cargas:
                saldo -= min(VACIOS_POR_CAMION, int(saldo))
        por_familia[familia] = math.ceil(maximo)
    return {"por_familia": por_familia, "total": math.ceil(max(total))}


def ocupacion_llenos(bastidores, retraso_min=0.0, jornadas=10):
    """Mayor número de llenos en suelo con camiones de ``bastidores`` y uno que llega ``retraso_min`` tarde.

    Los AGV los retiran a ritmo uniforme, el mismo al que llegan en la jornada.
    """
    import dimensionar_muelles_des as muelles

    citas = [v.cita for v in muelles.citas_dia() if v.flujo == "IN"]
    ritmo = bastidores * len(citas) / muelles.JORNADA_MIN
    por_bastidor = muelles.DESCARGA_IN_MIN / muelles.BASTIDORES_CITA
    inicio = muelles.MANIOBRA_PLAYA_MIN + muelles.SETUP_MUELLE_MIN
    entradas = [j * muelles.JORNADA_MIN + c + inicio for j in range(jornadas) for c in citas]
    entradas[(jornadas // 2) * len(citas)] += retraso_min
    instantes = sorted(t + n * por_bastidor for t in entradas for n in range(1, bastidores + 1))
    saldo = maximo = previo = 0.0
    for t in instantes:
        saldo = max(0.0, saldo - (t - previo) * ritmo) + 1
        maximo, previo = max(maximo, saldo), t
    return math.ceil(maximo)


def _validar_zonas(r, nombre):
    zonas = r["zonas"]
    contorno = r["contorno"].caja
    if any(not contorno.buffer(1e-6).covers(z.caja) for z in zonas.values()):
        raise ValueError(f"una zona se sale de {nombre}")
    if any(a.caja.intersection(b.caja).area > 1e-6 for a, b in combinations(zonas.values(), 2)):
        raise ValueError(f"dos zonas de {nombre} se solapan")


def _zonas_m(zonas):
    return {n: [round(v, 2) for v in (z.x0, z.y0, z.x1, z.y1)] for n, z in zonas.items()}


def calcular():
    r = replanteo()
    _validar_zonas(r, "OP-IN")
    r_out = replanteo_out()
    _validar_zonas(r_out, "OP-OUT")
    capacidad = r["calles_vacios"] // len(FAMILIAS) * r["fondo_vacios"]
    cabe = [
        m
        for m in range(0, 24 * 60, 5)
        if max(ocupacion_carril(m)["por_familia"].values()) <= capacidad
    ]
    return {
        "zonas_m": _zonas_m(r["zonas"]),
        "posiciones_llenos": r["posiciones_llenos"],
        "posiciones_vacios": r["posiciones_vacios"],
        "posiciones_vacios_por_familia": capacidad,
        "posiciones_vacios_si_se_certifica_apilado": {
            n: n * r["posiciones_vacios"] for n in ALTURAS_SI_SE_CERTIFICA
        },
        "ancho_pasillo_central_m": r["ancho_pasillo_central_m"],
        "con_separaciones_del_mir1200": {
            k: v for k, v in replanteo(SEPARACION_MIR1200_M).items() if k in COMPARADAS
        },
        "ocupacion_vacios": {f"retraso_{m}_min": ocupacion_carril(m) for m in (0, 90)},
        "retraso_maximo_sin_desbordar_min": max(cabe),
        "ocupacion_llenos": {
            f"{n}_por_camion": {f"retraso_{m}_min": ocupacion_llenos(n, m) for m in (0, 90)}
            for n in (22, VACIOS_POR_CAMION)
        },
        "recorridos_contrapesada_m": recorridos_m(),
        "accesos_agv_m": accesos_agv_m(),
        "op_out": {
            "zonas_m": _zonas_m(r_out["zonas"]),
            "posiciones_pedido": r_out["posiciones_pedido"],
            "posiciones_retorno": r_out["posiciones_retorno"],
            "posiciones_por_puerta": r_out["calles_por_puerta"] * FONDO_LLENOS,
            "ancho_pasillo_central_m": r_out["ancho_pasillo_central_m"],
            "ancho_segregacion_m": r_out["ancho_segregacion_m"],
            "reserva_este_m": r_out["reserva_este_m"],
            "recorridos_contrapesada_m": recorridos_out_m(),
            "recorridos_desde_paso_alm_pt_m": recorridos_alm_pt_m(),
        },
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(resultado)
