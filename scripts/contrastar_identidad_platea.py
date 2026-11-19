"""Contrasta cabidas y cotas de PLATEA; no acredita segregación ni venta."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib

import almacen_datos as _datos_sqlite

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon as PlotPolygon
from shapely.geometry import Polygon

from fuentes_externas import ruta_fuente

ROOT = Path(__file__).resolve().parents[1]
RECORD = "data/emplazamiento/identidad-platea.json"
CONFIG = "data/emplazamiento/encajes-finalistas.json"


def area(points):
    """Área de un anillo, sin contar dos veces el cierre."""
    x0, y0 = points[0]
    points = [(x - x0, y - y0) for x, y in points]
    return (
        abs(
            sum(
                x * v - u * y
                for (x, y), (u, v) in zip(points, points[1:] + points[:1], strict=True)
            )
        )
        / 2
    )


def align(local, cadastral):
    """Ajuste rígido, sin escala, de cuatro vértices consecutivos del frente.

    Comprueba una correspondencia métrica de tres lados; no deslinda la parte
    interior que la cartografía catastral no separa ni acredita efecto jurídico.
    """
    source = np.array(local[:4], dtype=float)
    centered = source - source.mean(axis=0)
    candidates = []
    for ring in (cadastral, cadastral[::-1]):
        for index in range(len(ring)):
            target = np.array([ring[(index + j) % len(ring)] for j in range(4)])
            u, _, vt = np.linalg.svd(centered.T @ (target - target.mean(axis=0)))
            rotation = u @ vt
            translation = target.mean(axis=0) - source.mean(axis=0) @ rotation
            errors = np.linalg.norm(source @ rotation + translation - target, axis=1)
            candidates.append(
                (float(np.max(errors)), rotation, translation, errors, target)
            )
    maximum, rotation, translation, errors, target = min(candidates, key=lambda c: c[0])
    if maximum > 0.25:
        raise ValueError("No se comprueba la correspondencia métrica de tres lados")
    transformed = np.array(local) @ rotation + translation
    return transformed.tolist(), {
        "metodo": "Ajuste rígido de cuatro vértices consecutivos, sin cambio de escala; se permite inversión del eje local hacia el interior.",
        "vertices_gml_correspondientes_utm_m": target.tolist(),
        "errores_vertices_m": errors.tolist(),
        "error_maximo_vertices_m": maximum,
        "tolerancia_aceptacion_estudio_m": 0.25,
        "matriz_transformacion_ejes_locales": rotation.tolist(),
        "traslacion_utm_m": translation.tolist(),
        "limite": "Tolerancia de estudio, sin precisión topográfica ni registral atribuida. No verifica el lindero interior ni la superficie vendible.",
    }


def calculate(record, config):
    """Mantiene separadas superficie declarada y reconstrucción redondeada."""
    case = next(c for c in config["casos"] if c["espacio_id"] == record["espacio_id"])
    if case["superficie_documental_m2"] != record["ficha"]["superficie_publicada_m2"]:
        raise ValueError("La cabida de ficha no se sustituye por la unidad catastral")
    local = case["vertices_locales_m"]
    tree = ET.parse(_datos_sqlite.physical_path(ROOT / record["catastro"]["archivo"]))
    ns = {
        "g": "http://www.opengis.net/gml/3.2",
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    }
    reference = tree.findtext(".//cp:nationalCadastralReference", namespaces=ns)
    if reference != record["catastro"]["referencia"]:
        raise ValueError("Referencia catastral distinta")
    declared = float(tree.findtext(".//cp:areaValue", namespaces=ns))
    if declared != record["catastro"]["superficie_declarada_m2"]:
        raise ValueError("Cabida catastral distinta")
    values = list(map(float, tree.findtext(".//g:posList", namespaces=ns).split()))
    cadastral = list(zip(values[::2], values[1::2], strict=True))[:-1]
    lengths = [
        math.dist(p, q)
        for p, q in zip(cadastral, cadastral[1:] + cadastral[:1], strict=True)
    ]
    local_lengths = [
        math.dist(p, q) for p, q in zip(local, local[1:] + local[:1], strict=True)
    ]
    # Se comparan los tres lados consecutivos frente París/chaflán/Montecarlo.
    target = local_lengths[:3]
    candidates = [
        [direction[(i + j) % len(direction)] for j in range(3)]
        for direction in (lengths, lengths[::-1])
        for i in range(len(direction))
    ]
    best = min(
        candidates,
        key=lambda c: sum((a - b) ** 2 for a, b in zip(c, target, strict=True)),
    )
    transformed, fit = align(local, cadastral)
    return {
        "espacio_id": record["espacio_id"],
        "superficie_ficha_m2": record["ficha"]["superficie_publicada_m2"],
        "superficie_local_desde_cotas_m2": area(local),
        "diferencia_local_menos_ficha_m2": area(local)
        - record["ficha"]["superficie_publicada_m2"],
        "superficie_catastral_declarada_m2": declared,
        "superficie_gml_m2": area(cadastral),
        "diferencia_cabidas_documentales_m2": declared
        - record["ficha"]["superficie_publicada_m2"],
        "perimetro_local_m": sum(local_lengths),
        "perimetro_gml_m": sum(lengths),
        "lados_ficha_comparados_m": target,
        "tramo_catastral_mas_proximo_por_longitudes_m": best,
        "diferencias_absolutas_lados_m": [
            abs(a - b) for a, b in zip(target, best, strict=True)
        ],
        "alineacion_de_tres_lados_comprobada": True,
        "ajuste_rigido_exploratorio": fit,
        "poligono_lote_alineado_utm_m": transformed,
        "poligono_catastral_utm_m": cadastral,
        "superficie_alineada_fuera_del_gml_m2": Polygon(transformed)
        .difference(Polygon(cadastral))
        .area,
        "georreferenciacion_lote_verificada": False,
        "identidad_de_ambitos": False,
        "segregacion_o_adquisicion_acreditadas": False,
        "limite": "Tres lados y sus cuatro vértices permiten una alineación rígida comprobada como estudio. El lindero interior procede solo de las cotas de la ficha y no está separado en Catastro. La reconstrucción propia no es cartografía oficial de LI-1.7 ni prueba de segregación, venta o contención jurídica; las capturas originales se conservan sin contornos añadidos.",
    }


def plot(result):
    """Vista cartográfica de elaboración propia, identificada dentro del gráfico."""
    fig, ax = plt.subplots(figsize=(8.2, 6.1))
    cadastral = np.array(result["poligono_catastral_utm_m"])
    local = np.array(result["poligono_lote_alineado_utm_m"])
    # Coordenadas relativas para que la precisión gráfica no aparente un deslinde.
    origin = cadastral.min(axis=0)
    ax.add_patch(
        PlotPolygon(
            cadastral - origin,
            facecolor="#f1f0e9",
            edgecolor="#444444",
            linewidth=1.4,
            label="Unidad catastral: GML oficial",
        )
    )
    ax.add_patch(
        PlotPolygon(
            local - origin,
            facecolor="#d5e5f4",
            edgecolor="#28577b",
            linewidth=1.7,
            linestyle="--",
            hatch="//",
            label="LI-1.7: reconstrucción propia",
        )
    )
    center = Polygon(local - origin).centroid
    ax.text(
        center.x,
        center.y,
        "LI-1.7\n35.200,36 m² en ficha",
        ha="center",
        va="center",
        fontsize=12,
        bbox={"facecolor": "white", "alpha": 0.9, "edgecolor": "none"},
    )
    remainder = (
        Polygon(cadastral - origin)
        .difference(Polygon(local - origin))
        .representative_point()
    )
    ax.text(
        remainder.x,
        remainder.y,
        "Resto de la\nunidad mayor",
        ha="center",
        va="center",
        fontsize=10,
    )
    boundary = local[[4, 3]] - origin
    ax.plot(
        boundary[:, 0],
        boundary[:, 1],
        color="#a45a27",
        lw=2.2,
        linestyle=":",
        label="Límite interior solo según ficha",
    )
    ax.set_aspect("equal")
    maximum = (cadastral - origin).max(axis=0)
    ax.set_xlim(-35, maximum[0] + 50)
    ax.set_ylim(-40, maximum[1] + 40)
    ax.set_axis_off()
    ax.annotate(
        "N",
        xy=(maximum[0] + 20, maximum[1] - 10),
        xytext=(maximum[0] + 20, maximum[1] - 55),
        ha="center",
        va="center",
        fontsize=12,
        arrowprops={"arrowstyle": "->", "lw": 1.4},
    )
    ax.plot([0, 100], [-20, -20], color="black", lw=1.5)
    for x in (0, 50, 100):
        ax.plot([x, x], [-23, -17], color="black", lw=1)
        ax.text(x, -32, str(x), ha="center", fontsize=9)
    ax.text(110, -25, "m", fontsize=9)
    ax.legend(
        loc="lower left", bbox_to_anchor=(0.52, -0.015), fontsize=8.5, frameon=True
    )
    fig.suptitle(
        "Reconstrucción de estudio de LI-1.7\nElaboración propia; no es un visor catastral oficial",
        fontsize=12,
        y=0.98,
    )
    fig.text(
        0.5,
        0.035,
        "RC 6105007XK5760N: 62.380 m². Autonomía y venta individual sin acreditar.",
        ha="center",
        fontsize=9,
    )
    fig.subplots_adjust(top=0.88, bottom=0.11, left=0.04, right=0.96)
    fig.savefig(
        ROOT / "TFG_Memoria/Figuras/emplazamiento/identidad-platea.pdf", dpi=200
    )
    image_path = ROOT / "data/emplazamiento/resultados/identidad-platea.png"
    image_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(image_path, dpi=200)
    plt.close(fig)


def main():
    """Guarda las mediciones y huellas de las fuentes, sin imputar una oferta."""
    record = _datos_sqlite.load(ROOT / RECORD)
    config = _datos_sqlite.load(ROOT / CONFIG)
    result = calculate(record, config)
    paths = [
        RECORD,
        CONFIG,
        record["ficha"]["archivo"],
        record["catastro"]["archivo"],
        record["antecedente_gestion"]["archivo"],
        record["inventario_apl"]["archivo"],
        Path(__file__).relative_to(ROOT).as_posix(),
    ]
    result["huellas_sha256"] = {
        p: hashlib.sha256(_datos_sqlite.read_bytes(ruta_fuente(p))).hexdigest()
        for p in paths
    }
    _datos_sqlite.save(
        ROOT / record["resultado_geometrico"],
        result,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    plot(result)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "superficie_ficha_m2",
                    "superficie_gml_m2",
                    "diferencia_cabidas_documentales_m2",
                    "ajuste_rigido_exploratorio",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
