"""Compone diagramas SVG con vistas de Fusion y rótulos vectoriales.

No altera las capturas raster ni las geometrías. Ejecutar con uv --locked.
"""

import base64
import hashlib
import html
import xml.etree.ElementTree as ET
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "data/definicion-piezas/resultados/vistas"


def start(title, height):
    """Inicia el SVG de la pieza con su título y sus estilos."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#ffd166"/></marker></defs>',
        "<style>text{font-family:Arial,sans-serif;fill:#152232;font-size:17px}.label{fill:white;font-size:17px}.leader{stroke:#ffd166;stroke-width:2;fill:none;marker-end:url(#arrow)}</style>",
        f'<text x="40" y="32" font-size="24" font-weight="bold">{html.escape(title)}</text>',
    ]


def panel(out, name, y):
    """Incrusta una vista PNG en el panel SVG."""
    data = base64.b64encode(_datos_sqlite.read_bytes(FOLDER / name)).decode("ascii")
    out.append(
        f'<image x="50" y="{y}" width="900" height="475" href="data:image/png;base64,{data}"/>'
    )


def callout(out, text, x, y, target_x, target_y):
    """Añade una etiqueta y una flecha hacia la característica señalada."""
    out.append(
        f'<rect x="{x - 5}" y="{y - 20}" width="{len(text) * 9.2 + 12}" height="26" rx="3" fill="#2d3440"/>'
    )
    out.append(f'<text class="label" x="{x}" y="{y}">{html.escape(text)}</text>')
    out.append(f'<path class="leader" d="M{x + 15},{y + 7} L{target_x},{target_y}"/>')


def save(out, name):
    """Cierra el SVG, comprueba su XML y guarda el dibujo."""
    out.append("</svg>")
    value = "\n".join(out)
    ET.fromstring(value)
    _datos_sqlite.write_text(FOLDER / name, value, encoding="utf-8")


def main():
    """Dibuja los esquemas anotados de culata y cigüeñal y registra su salida."""
    cul = start("Culata v2 · revisión 2 · cuerpo Culata", 1160)
    panel(cul, "culata-inferior.png", 55)
    callout(cul, "CUL-1 · plano A · F784", 280, 100, 370, 185)
    callout(cul, "CUL-2 · cámaras", 370, 240, 570, 310)
    callout(cul, "CUL-5 · fijaciones", 675, 507, 659, 476)
    panel(cul, "culata-iso.png", 550)
    callout(cul, "CUL-4 · apoyos parciales", 590, 615, 548, 742)
    callout(cul, "CUL-3 · bocas laterales", 90, 910, 320, 760)
    cul += [
        '<text x="50" y="1058">Vista inferior y perspectiva ortográfica; sin componentes montados.</text>',
        '<text x="50" y="1086">B: plano longitudinal que contiene los cuatro ejes de cámara.</text>',
        '<text x="50" y="1114">C: plano transversal por la cámara de x = −490,919 mm.</text>',
        '<text x="50" y="1142">A/B/C: referencias descriptivas propuestas; no plano de fabricación.</text>',
    ]
    save(cul, "culata-caracteristicas.svg")
    cig = start("Ciguenal v1 · revisión 1 · cuerpo Cuerpo1", 730)
    panel(cig, "ciguenal-frontal.png", 55)
    # Coordenadas observadas de la proyección frontal XZ de Fusion.
    callout(cig, "CIG-3 · brida B", 65, 170, 80, 275)
    callout(cig, "CIG-1 · apoyos Ø64", 350, 170, 293, 290)
    callout(cig, "CIG-2 · muñequillas Ø60", 420, 455, 495, 360)
    callout(cig, "CIG-4 · extremo Ø32", 690, 200, 845, 292)
    cig += [
        '<path d="M72,292.5 L930,292.5" stroke="#ffd166" stroke-width="1.5" stroke-dasharray="8 5"/>',
        '<text x="70" y="570">A: eje común de los cinco apoyos · y = z = 0.</text>',
        '<text x="70" y="598">B: cara extrema F002 · x = −656,70 mm.</text>',
        '<text x="70" y="626">C: plano XZ que contiene A y la primera muñequilla en +Z.</text>',
        '<text x="70" y="654">Excentricidad: 44 mm · carrera geométrica: 88 mm · paso: 114 mm.</text>',
        '<text x="70" y="682">Referencias propuestas; cotas del modelo sin tolerancias de aceptación.</text>',
        '<text x="70" y="710">Fuente: medición MCP de Fusion; no plano de fabricación.</text>',
    ]
    save(cig, "ciguenal-caracteristicas.svg")
    dependencies = ["culata-inferior.png", "culata-iso.png", "ciguenal-frontal.png"]
    trace = {
        "fuente": "Vistas de Fusion 2706.1.14 de las revisiones identificadas; rótulos vectoriales propios.",
        "huellas_sha256": {
            "data/definicion-piezas/resultados/vistas/" + p: hashlib.sha256(
                _datos_sqlite.read_bytes(FOLDER / p)
            ).hexdigest()
            for p in dependencies
        },
    }
    previous = FOLDER / "procedencia.json"
    if _datos_sqlite.exists(previous):
        past = _datos_sqlite.load(previous)
        historical = past.get("huellas_sha256", {}).get(
            "scripts/fusion_vistas_piezas.py"
        ) or past.get("codigo_fusion_historico", {}).get("sha256")
        if historical:
            trace["codigo_fusion_historico"] = {
                "archivo": "scripts/fusion_vistas_piezas.py",
                "sha256": historical,
                "limite": "Huella de la captura original; código retirado y no comprobado en esta ejecución.",
            }
    for p in [
        "scripts/definicion_piezas/representar_caracteristicas_piezas.py",
        "data/definicion-piezas/resultados/caracteristicas.json",
    ]:
        trace["huellas_sha256"][p] = hashlib.sha256(
            _datos_sqlite.read_bytes(ROOT / p)
        ).hexdigest()
    _datos_sqlite.save(
        FOLDER / "procedencia.json",
        trace,
        actualizar_procedencia=True,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print("Diagramas SVG creados y XML verificado: culata y cigüeñal.")


if __name__ == "__main__":
    main()
