"""Criba un GML catastral contra las plantillas exteriores de U-45-COM.

Inscribe un rectángulo en rotación rígida, sin reflexión, dentro del
contorno oficial. El giro 0° deja el lado local Este sobre el eje X de
la proyección del GML. No aplica retranqueos de ordenanza: la Capa 1
edificable queda fuera de este cribado.
"""

import json
import math
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from shapely import make_valid
from shapely.affinity import translate
from shapely.geometry import Point, Polygon
from shapely.ops import polylabel, unary_union

PASO_GRADOS = 0.1
HOLGURA_MINIMA_M = 0.0
AREA_FUERA_TOLERANCIA_M2 = 0.05
PLANTILLAS = (
    ("tipo_a_base", 241.0, 183.2),
    ("tipo_a_sensibilidad", 244.0, 191.2),
    ("tipo_b_base", 313.0, 149.2),
    ("tipo_b_sensibilidad", 321.0, 149.2),
    ("tipo_c_base", 285.0, 170.7),
    ("tipo_c_sensibilidad", 299.5, 170.7),
    ("nave", 193.0, 125.2),
)
NS = {
    "gml": "http://www.opengis.net/gml/3.2",
    "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
}


@dataclass(frozen=True)
class ParcelaGml:
    """Contorno y metadatos leídos del GML INSPIRE."""

    referencia: str
    epsg: str
    area_catastral_m2: float
    poligono: Polygon


@dataclass(frozen=True)
class Encaje:
    """Posición en la que la plantilla queda dentro del contorno."""

    centro_x_m: float
    centro_y_m: float
    giro_desde_este_grados: float
    holgura_al_lindero_m: float


def _anillos(patch):
    exterior = patch.find(".//gml:exterior//gml:posList", NS)
    if exterior is None or not exterior.text:
        return None
    valores = [float(parte) for parte in exterior.text.split()]
    anillo = list(zip(valores[0::2], valores[1::2], strict=True))
    huecos = []
    for interior in patch.findall(".//gml:interior//gml:posList", NS):
        if not interior.text:
            continue
        coords = [float(parte) for parte in interior.text.split()]
        huecos.append(list(zip(coords[0::2], coords[1::2], strict=True)))
    return anillo, huecos


def leer_parcela_gml(ruta):
    """Lee la parcela catastral de un GML INSPIRE de la Sede del Catastro."""
    raiz = ElementTree.parse(ruta).getroot()
    parcela = raiz.find(".//cp:CadastralParcel", NS)
    if parcela is None:
        raise ValueError(f"Sin parcela catastral en {ruta}")
    referencia = parcela.findtext(
        "cp:nationalCadastralReference", default="", namespaces=NS
    )
    area = float(parcela.findtext("cp:areaValue", default="nan", namespaces=NS))
    poligonos = []
    epsg = ""
    for patch in parcela.findall(".//gml:PolygonPatch", NS):
        anillos = _anillos(patch)
        if anillos is None:
            continue
        exterior, huecos = anillos
        superficie = patch.find(".//gml:Surface", NS)
        if superficie is not None and not epsg:
            epsg = superficie.get("srsName", "")
        poligonos.append(Polygon(exterior, huecos))
    if not poligonos:
        raise ValueError(f"Sin contorno en {ruta}")
    poligono = make_valid(unary_union(poligonos))
    if poligono.geom_type == "MultiPolygon":
        poligono = max(poligono.geoms, key=lambda geom: geom.area)
    if poligono.geom_type != "Polygon":
        raise ValueError(f"Contorno no poligonal en {ruta}")
    return ParcelaGml(referencia, epsg, area, poligono)


def rectangulo(centro_x, centro_y, lado_este_m, lado_norte_m, giro_grados):
    """Construye la plantilla. El lado Este local gira desde el eje X."""
    medio_este = lado_este_m / 2
    medio_norte = lado_norte_m / 2
    giro = math.radians(giro_grados)
    coseno = math.cos(giro)
    seno = math.sin(giro)
    locales = (
        (-medio_este, -medio_norte),
        (medio_este, -medio_norte),
        (medio_este, medio_norte),
        (-medio_este, medio_norte),
    )
    anillo = [
        (
            centro_x + x * coseno - y * seno,
            centro_y + x * seno + y * coseno,
        )
        for x, y in locales
    ]
    return Polygon(anillo)


def _desplazamientos(lado_este_m, lado_norte_m, giro_grados):
    """Vértices de la plantilla respecto de su centro, en metros de plano."""
    medio_este = lado_este_m / 2
    medio_norte = lado_norte_m / 2
    giro = math.radians(giro_grados)
    coseno = math.cos(giro)
    seno = math.sin(giro)
    locales = (
        (0.0, 0.0),
        (-medio_este, -medio_norte),
        (medio_este, -medio_norte),
        (medio_este, medio_norte),
        (-medio_este, medio_norte),
    )
    return tuple((x * coseno - y * seno, x * seno + y * coseno) for x, y in locales)


def _centros_con_vertices_dentro(poligono, desplazamientos):
    region = poligono
    for x, y in desplazamientos:
        region = region.intersection(translate(poligono, xoff=-x, yoff=-y))
        if region.is_empty:
            return region
    return region


def _poligono_mayor(geom):
    if geom.is_empty:
        return None
    if geom.geom_type == "Polygon":
        return geom
    if geom.geom_type == "MultiPolygon":
        return max(geom.geoms, key=lambda parte: parte.area)
    if geom.geom_type == "GeometryCollection":
        partes = [parte for parte in geom.geoms if parte.geom_type == "Polygon"]
        if not partes:
            return None
        return max(partes, key=lambda parte: parte.area)
    return None


def _dentro(poligono, pieza):
    fuera = pieza.difference(poligono)
    return fuera.is_empty or fuera.area <= AREA_FUERA_TOLERANCIA_M2


def _encaje_en(poligono, centro, lado_este_m, lado_norte_m, giro):
    pieza = rectangulo(centro.x, centro.y, lado_este_m, lado_norte_m, giro)
    if not _dentro(poligono, pieza):
        return None
    return Encaje(
        round(centro.x, 2),
        round(centro.y, 2),
        round(giro, 1),
        round(pieza.distance(poligono.boundary), 2),
    )


def buscar_encaje(poligono, lado_este_m, lado_norte_m, paso_grados=PASO_GRADOS):
    """Devuelve el encaje de mayor holgura, o None si la plantilla no cabe.

    El muestreo es de 0° inclusive a 180° exclusive. Dos giros a 180°
    ocupan el mismo rectángulo; el frente Oeste se asigna después.
    """
    if poligono.area + AREA_FUERA_TOLERANCIA_M2 < lado_este_m * lado_norte_m:
        return None
    mejor = None
    pasos = round(180 / paso_grados)
    for indice in range(pasos):
        giro = indice * paso_grados
        region = _centros_con_vertices_dentro(
            poligono, _desplazamientos(lado_este_m, lado_norte_m, giro)
        )
        mayor = _poligono_mayor(region)
        if mayor is None or mayor.area <= 0:
            continue
        candidato = _encaje_en(
            poligono, polylabel(mayor, tolerance=0.5), lado_este_m, lado_norte_m, giro
        )
        if candidato is None:
            continue
        if mejor is None or candidato.holgura_al_lindero_m > mejor.holgura_al_lindero_m:
            mejor = candidato
    if mejor is None or mejor.holgura_al_lindero_m < HOLGURA_MINIMA_M:
        return None
    return mejor


def cribar_plantillas(poligono, paso_grados=PASO_GRADOS):
    """Prueba las plantillas de cribado y la nave sobre el contorno bruto."""
    return {
        nombre: buscar_encaje(poligono, lado_este, lado_norte, paso_grados)
        for nombre, lado_este, lado_norte in PLANTILLAS
    }


def pose_dentro(parcela, lado_este_m, lado_norte_m, centro_x, centro_y, giro_grados):
    """Comprueba una pose ya publicada, sin buscar otro giro."""
    return _encaje_en(
        parcela.poligono,
        Point(centro_x, centro_y),
        lado_este_m,
        lado_norte_m,
        giro_grados,
    )


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gml", type=Path)
    parser.add_argument("--paso", type=float, default=PASO_GRADOS)
    args = parser.parse_args()
    parcela = leer_parcela_gml(args.gml)
    encajes = cribar_plantillas(parcela.poligono, args.paso)
    informe = {
        "referencia": parcela.referencia,
        "epsg": parcela.epsg,
        "area_catastral_m2": parcela.area_catastral_m2,
        "area_grafica_m2": round(parcela.poligono.area, 2),
        "limite": "Contorno catastral bruto, sin retranqueo de ordenanza.",
        "plantillas": {
            nombre: None
            if encaje is None
            else {
                "centro_m": [encaje.centro_x_m, encaje.centro_y_m],
                "giro_desde_este_grados": encaje.giro_desde_este_grados,
                "holgura_al_lindero_m": encaje.holgura_al_lindero_m,
            }
            for nombre, encaje in encajes.items()
        },
    }
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
