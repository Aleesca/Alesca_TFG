"""Sitios de cada bastidor en los almacenes y los frentes de muelle, en metros de nave.

``x`` crece hacia el este desde la fachada de los muelles, ``y`` hacia el norte y ``z`` desde el suelo de la nave.
Un sitio es el centro de la base del bastidor y su giro. Con giro 0 los 1,2 m quedan de sur a norte.
"""

import math
from itertools import product

import almacen_datos as datos
import distribucion_elegida
import replantear_op_in as op_in
from calcular_aparcamiento_operativo import (
    ANCHO_PLAZA_M,
    ANCHO_PMR_M,
    ZONA_TRANSFERENCIA_PMR_M,
)
from calcular_aparcamiento_operativo import DESTINO as APARCAMIENTO
from calcular_encaje_comercial import PUERTA_SUP08_M
from comprobar_maniobras import centros_cuatro_muelles

ENCAJE = "data/distribucion-planta/resultados/encaje-comercial.json"
BASTIDOR_M = (op_in.ANCHO_BASTIDOR_M, op_in.FONDO_BASTIDOR_M)
PASO_COLUMNA_M, PASO_FILA_M = BASTIDOR_M[0] + 0.1, BASTIDOR_M[1] + 0.1
# El quinto apoyo está a 7,20 m y el primero en el suelo.
PASO_NIVEL_M = 7.2 / 4
PD_POR_ALMACEN = 4
# OP-OUT no tiene replanteo. Este reparto es ilustrativo: por puerta, una zona para el pedido
# preparado, servida desde el oeste, y otra para los vacíos que trae el camión, servida desde el este.
ACOPIO_CALLES, ACOPIO_FONDO = 3, 9
# La banda de aparcamiento empieza al sur del vial de bomberos. Los cruces peatonales son ilustrativos.
BANDA_SUR_Y_M, MARGEN_FILA_M = -8.0, 6.0
CRUCES_X_M = (63.5, 148.5)
ACOPIO_X_M = {"PEDIDO": 8.0, "RETORNO": 20.0}
# Retícula de pilares supuesta, sin cálculo de estructura (docs/distribucion-planta.md). Dentro de un almacén
# cada pilar ocupa un hueco por nivel de una hilera y deja libres los largueros y los pasillos.
PILAR_M = (0.3, 0.4)
PASO_PORTICO_M, PORTICOS_INTERIORES = 19.25, 9
FILAS_PILARES_Y_M = (22.6, 42.85, 67.25, 95.25)
# La primera fila se retira de las máquinas que empiezan en y = 22,6 m y se arrima al tabique del pasillo de
# oficinas. La última entra en una hilera de ALM-ENT.
PILARES_DESPLAZADOS_Y_M = (
    {(k, 1): 22.1 for k in (4, 5, 6, 7)}
    | {(k, 1): 23.4 for k in (8, 9)}
    | {(k, 4): 94.2 for k in (1, 2)}
)
# En fachada los pilares van más juntos para sujetar el cerramiento.
RETRANQUEO_FACHADA_M = 0.25
# Cara interior del testero delante del pivote de enganche.
TESTERO_M = 1.35


def _elementos():
    return {e["id"]: e for e in distribucion_elegida.cargar()["layout"]["elementos"]}


def almacenes():
    """Filas, columnas y pasillos de cada almacén según el encaje comercial."""
    programa = datos.load(ENCAJE, pointer="/programa_comercial")
    resultado = {}
    for nombre, clave in (("ENT", "alm_ent"), ("PT", "alm_pt")):
        d, e = programa[clave], _elementos()[f"ALM-{nombre}"]
        pares = d["pasillos_longitudinales"] - 1
        pasillo = (d["lados_m"][1] - 2 * pares * PASO_FILA_M) / (pares + 1)
        resultado[nombre] = {
            "x_m": e["x_m"],
            "y_m": e["y_m"],
            "ancho_m": e["ancho_m"],
            "alto_m": e["alto_m"],
            "columnas": d["posiciones_por_fila"],
            "pares": pares,
            "niveles": d["capacidad_bastidores"] // (2 * pares * d["posiciones_por_fila"]),
            "pasillo_m": round(pasillo, 3),
        }
    return resultado


def pasillo_y(a, k):
    """Eje del pasillo longitudinal ``k``, que empieza en 1 por el sur."""
    return a["y_m"] + a["pasillo_m"] / 2 + (k - 1) * (a["pasillo_m"] + 2 * PASO_FILA_M)


def columna_x(a, c):
    return a["x_m"] + a["pasillo_m"] + (c - 0.5) * PASO_COLUMNA_M


def pilares():
    """Centros de los pilares interiores, por pórtico desde el oeste y fila desde el sur, y de los de fachada."""
    largo, ancho = (distribucion_elegida.cargar()["layout"][k] for k in ("largo_m", "ancho_m"))
    interiores = {
        f"{k}/{fila}": (k * PASO_PORTICO_M, PILARES_DESPLAZADOS_Y_M.get((k, fila), y))
        for k in range(1, PORTICOS_INTERIORES + 1)
        for fila, y in enumerate(FILAS_PILARES_Y_M, 1)
    }
    borde = RETRANQUEO_FACHADA_M
    ejes = [borde, *(k * PASO_PORTICO_M / 2 for k in range(1, 2 * PORTICOS_INTERIORES + 2))]
    fachada = {
        f"{lado}/{k}": (x, y)
        for lado, y in (("S", borde), ("N", ancho - borde))
        for k, x in enumerate([*ejes, largo - borde])
    }
    return interiores | fachada


def _con_pilar(x, y):
    """Si un pilar pisa el hueco de almacén centrado en ese punto, con el ancho de su columna."""
    return any(
        abs(x - px) < (PASO_COLUMNA_M + PILAR_M[0]) / 2 - 1e-6
        and abs(y - py) < (BASTIDOR_M[1] + PILAR_M[1]) / 2 - 1e-6
        for px, py in pilares().values()
    )


def huecos():
    """Cada hueco por almacén, pasillo desde el que se sirve, lado, columna y nivel, sin los que quita un pilar."""
    filas = {}
    for nombre, a in almacenes().items():
        for par, lado in product(range(1, a["pares"] + 1), "NS"):
            # La fila sur de cada par mira al pasillo que tiene debajo, en su lado norte.
            pasillo = par if lado == "N" else par + 1
            eje = pasillo_y(a, pasillo)
            y = eje + (1 if lado == "N" else -1) * (a["pasillo_m"] + PASO_FILA_M) / 2
            columnas = [
                c for c in range(1, a["columnas"] + 1) if not _con_pilar(columna_x(a, c), y)
            ]
            for c, n in product(columnas, range(1, a["niveles"] + 1)):
                filas[f"{nombre}/{pasillo}/{lado}/{c}/{n}"] = (
                    columna_x(a, c),
                    y,
                    (n - 1) * PASO_NIVEL_M,
                    0,
                )
    return filas


def transferencias():
    """Los cuatro huecos de suelo reservados en cada almacén, dos por cada interfaz.

    La de muelle queda en el centro de la fachada interior, como en las distancias medias
    del dimensionado, y la de taller junto al acceso de los AGV.
    """
    ent, pt = almacenes().values()
    centro = {n: a["columnas"] // 2 for n, a in (("ENT", ent), ("PT", pt))}
    return {
        ("ENT", "muelle"): [f"ENT/1/N/{centro['ENT'] + k}/1" for k in (0, 1)],
        ("ENT", "taller"): [f"ENT/3/{lado}/{ent['columnas']}/1" for lado in "SN"],
        ("PT", "muelle"): [f"PT/10/S/{centro['PT'] + k}/1" for k in (0, 1)],
        ("PT", "taller"): [f"PT/{p}/{lado}/{pt['columnas']}/1" for p, lado in ((5, "N"), (6, "S"))],
    }


def transferencias_contiguas():
    """Los seis huecos de suelo más cercanos a cada interfaz, por si se llenan los dos reservados.

    No forman parte del diseño. En la de taller son los extremos de las otras filas, a los que el AGV llega
    igual que a los reservados.
    """
    sitios = huecos()
    ocupados = {h for grupo in transferencias().values() for h in grupo}
    vecinos = {}
    for (zona, lado), grupo in transferencias().items():
        x, y = (sum(sitios[h][k] for h in grupo) / 2 for k in (0, 1))
        fijo, libre = (1, 0) if lado == "muelle" else (0, 1)
        fila = [
            h
            for h, s in sitios.items()
            if h.startswith(zona + "/")
            and h.endswith("/1")
            and h not in ocupados
            and abs(s[fijo] - (x, y)[fijo]) < 1e-6
        ]
        vecinos[zona, lado] = sorted(fila, key=lambda h: abs(sitios[h][libre] - (x, y)[libre]))[:6]
    return vecinos


def suelo():
    """Posiciones de suelo de OP-IN según su replanteo y las ilustrativas de OP-OUT."""
    zonas = op_in.replanteo()["zonas"]
    calle, fondo = PASO_COLUMNA_M + 0.1, PASO_FILA_M
    llenos, vacios = zonas["llenos"], zonas["carril_vacios"]
    sitios = {}
    for i in range(round((llenos.x1 - llenos.x0) / calle)):
        for j in range(op_in.FONDO_LLENOS):
            x, y = llenos.x0 + (i + 0.5) * calle, llenos.y0 + (j + 0.5) * fondo
            sitios[f"LLENOS/{i + 1}/{j + 1}"] = (x, y, 0, 0)
    for i in range(round((vacios.y1 - vacios.y0) / calle)):
        for j in range(round((vacios.x1 - vacios.x0) / fondo)):
            x, y = vacios.x0 + (j + 0.5) * fondo, vacios.y0 + (i + 0.5) * calle
            sitios[f"VACIOS/{i + 1}/{j + 1}"] = (x, y, 0, 90)
    out = _elementos()["SUP-01-07-OP-OUT"]
    for puerta, (zona, x0) in product((1, 2), ACOPIO_X_M.items()):
        borde = out["y_m"] if puerta == 1 else out["y_m"] + out["alto_m"] - ACOPIO_CALLES * calle
        for i, j in product(range(ACOPIO_CALLES), range(ACOPIO_FONDO)):
            sitios[f"{zona}-{puerta}/{i + 1}/{j + 1}"] = (
                x0 + (j + 0.5) * fondo,
                borde + (i + 0.5) * calle,
                0,
                90,
            )
    return sitios


def caja_camion():
    """Bastidores en el semirremolque, desde el testero: ``x`` hacia la cabeza desde el pivote, ``y`` y giro.

    Hasta 22 van con los 1,2 m a lo largo, como los toman la contrapesada y las calles de suelo. Los 26 solo
    caben con los 1,2 m a lo ancho, así que la contrapesada tendría que tomarlos por el otro lado.
    """
    return {
        2 * filas: [
            (TESTERO_M - (i + 0.5) * paso, lado * separacion / 2, giro)
            for i in range(filas)
            for lado in (-1, 1)
        ]
        for filas, paso, separacion, giro in (
            (11, BASTIDOR_M[1] + 0.02, BASTIDOR_M[0] + 0.2, 90),
            (op_in.VACIOS_POR_CAMION // 2, BASTIDOR_M[0] + 0.02, BASTIDOR_M[1] + 0.03, 0),
        )
    }


def aparcamiento():
    """Plazas de la banda sur con los fondos y los recuentos del aparcamiento operativo.

    Cada plaza es ``(x, y, ancho, giro)`` con el morro hacia la calle. Las accesibles van frente a la puerta
    de personal, con la zona de transferencia compartida por parejas.
    """
    g = datos.load(APARCAMIENTO, pointer="/geometria_en_plano_banda_sur")
    f = g["fondo_desglose_m"]
    largo = f["cuatro_filas_bateria_5m"] / 4
    calle = f["dos_calles_bidireccionales_6_5m"] / 2
    anden = f["dos_andenes_peatonales_protegidos_2m"] / 2
    y = BANDA_SUR_Y_M - f["acera_perimetral_enlace_sup08"]
    filas = []
    for siguiente in (calle, anden, calle, anden):
        filas.append(y - largo / 2)
        y -= largo + siguiente
    x0, x1 = MARGEN_FILA_M, distribucion_elegida.cargar()["layout"]["largo_m"] - MARGEN_FILA_M
    pmr = g["plazas_pmr_trazadas"]
    plazas = []
    ancho_pmr = pmr * ANCHO_PMR_M + math.ceil(pmr / 2) * ZONA_TRANSFERENCIA_PMR_M
    x = x_pmr = x0 + ANCHO_PLAZA_M * int((PUERTA_SUP08_M[0] - ancho_pmr / 2 - x0) / ANCHO_PLAZA_M)
    for k in range(pmr):
        plazas.append((x + ANCHO_PMR_M / 2, filas[0], ANCHO_PMR_M, 270))
        x += ANCHO_PMR_M + (0 if k % 2 else ZONA_TRANSFERENCIA_PMR_M)
    for desde, hasta in ((x0, x_pmr), (x, x1)):
        for k in range(int((hasta - desde) / ANCHO_PLAZA_M + 1e-9)):
            plazas.append((desde + (k + 0.5) * ANCHO_PLAZA_M, filas[0], ANCHO_PLAZA_M, 270))
    por_fila = (g["plazas_totales_trazadas"] - len(plazas)) // 3
    for fila, giro in zip(filas[1:], (90, 270, 90), strict=True):
        x, resto = x0, por_fila
        while resto:
            if any(p <= x < p + ANCHO_PLAZA_M for p in CRUCES_X_M):
                x += ANCHO_PLAZA_M
                continue
            plazas.append((x + ANCHO_PLAZA_M / 2, fila, ANCHO_PLAZA_M, giro))
            x, resto = x + ANCHO_PLAZA_M, resto - 1
    return plazas


def coches():
    """Coches de cada turno de taller y del personal diurno, con el reparto modal del aparcamiento operativo."""
    e = datos.load(APARCAMIENTO, pointer="/escenarios_demanda/operativo_base")
    return {
        "turno": round(e["plantilla_taller_por_turno"] * e["reparto_modal_alpha"]),
        "diurnos": round(e["diurnos_oficina"] * e["reparto_modal_alpha"]),
        "accesibles": datos.load(
            APARCAMIENTO, pointer="/geometria_en_plano_banda_sur/plazas_pmr_trazadas"
        ),
    }


def puertas():
    return {
        f"{flujo}-{n}": round(y, 3)
        for flujo, ejes in centros_cuatro_muelles().items()
        for n, y in enumerate(ejes, 1)
    }


def calcular():
    redondo = {k: [round(v, 4) for v in s] for k, s in {**huecos(), **suelo()}.items()}
    plano = distribucion_elegida.cargar()["layout"]
    return {
        "nave_m": [plano["largo_m"], plano["ancho_m"]],
        "pilares": {
            "seccion_m": PILAR_M,
            "centros": {k: [round(v, 4) for v in p] for k, p in pilares().items()},
        },
        "almacenes": almacenes(),
        "sitios": redondo,
        "transferencias": {"/".join(k): v for k, v in transferencias().items()},
        "caja": {n: [[round(v, 4) for v in s] for s in c] for n, c in caja_camion().items()},
        "puertas": puertas(),
        "aparcamiento": [[round(v, 3) for v in p] for p in aparcamiento()],
        "coches": coches(),
    }
