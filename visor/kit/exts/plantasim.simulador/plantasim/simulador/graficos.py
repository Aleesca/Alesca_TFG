"""Gráficas nativas de PlantaSim renderizadas con Pillow para `omni.ui` y exportación PNG."""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INDICADORES = (
    ("CUL", "Culatas (ud.)"),
    ("TAP", "Tapas (ud.)"),
    ("CIG", "Cigüeñales (ud.)"),
    ("bloqueo_min", "Bloqueo (min)"),
    ("espera_mantenimiento_min", "Espera de mantenimiento (min)"),
)
TITULOS = dict(INDICADORES)
CLAVES_KPI = tuple(TITULOS)

VISTAS_CAMPANA = (
    ("valores", "Valores por réplica"),
    ("diferencias", "Diferencias e intervalo"),
    ("distribucion", "Distribución de cambios"),
    ("familias", "Salidas por familia · 100 %"),
    ("smore", "SMORE · diferencias"),
)

VISTAS_TURNO = (
    ("paso", "Desglose del tiempo de paso (min)"),
    ("perdidas", "Reparto de capacidad por familia (%)"),
    ("colas", "Cola horaria máxima (piezas)"),
)

COLORES_ESTADO = {
    "automatico": (0, 133, 120, 255),
    "manual": (34, 116, 201, 255),
    "preparacion": (92, 156, 230, 255),
    "esperas_personal": (242, 174, 53, 255),
    "bloqueos": (237, 103, 59, 255),
    "reparacion": (179, 57, 97, 255),
    "espera_mantenimiento": (214, 101, 138, 255),
    "programada": (140, 94, 168, 255),
    "libre": (129, 145, 160, 255),
    "colas": (224, 159, 62, 255),
    "misiones": (58, 134, 255, 255),
    "retenciones": (155, 93, 229, 255),
    "laboratorio": (0, 187, 249, 255),
    "esperas_transporte": (244, 162, 97, 255),
    "esperas_destino": (231, 111, 81, 255),
    "incidentes": (179, 57, 97, 255),
}

NOMBRES_ESTADO = {
    "automatico": "Automático",
    "manual": "Manual",
    "preparacion": "Preparación",
    "esperas_personal": "Espera personal",
    "bloqueos": "Bloqueo",
    "reparacion": "Reparación",
    "espera_mantenimiento": "Espera mant.",
    "programada": "Programada",
    "libre": "Libre",
    "colas": "Cola",
    "misiones": "Transporte",
    "retenciones": "Retención",
    "laboratorio": "Laboratorio",
    "esperas_transporte": "Espera transp.",
    "esperas_destino": "Espera destino",
    "incidentes": "Incidentes",
}

COLORES_FAMILIA = {
    "CUL": (24, 153, 140, 255),
    "TAP": (31, 143, 214, 255),
    "CIG": (217, 107, 56, 255),
}

PALETA_SERIES = (
    (24, 153, 140, 255),
    (31, 143, 214, 255),
    (217, 107, 56, 255),
    (155, 93, 229, 255),
    (242, 174, 53, 255),
    (179, 57, 97, 255),
)


def _paleta(oscuro: bool) -> dict[str, tuple[int, int, int, int]]:
    # Coincide con `estilo(oscuro)` de `interfaz.py`: fondo `cinta`, pozo `papel` y acento `#1f8fd6`.
    if oscuro:
        return {
            "fondo": (20, 23, 26, 255),
            "area": (11, 14, 17, 255),
            "rejilla": (38, 45, 52, 255),
            "eje": (76, 87, 97, 255),
            "tinta": (240, 243, 245, 255),
            "tenue": (177, 186, 193, 255),
            "a": (0, 163, 150, 255),
            "b": (237, 103, 59, 255),
            "acento": (31, 143, 214, 255),
            "banda": (31, 143, 214, 52),
            "caja": (31, 143, 214, 72),
        }
    return {
        "fondo": (244, 246, 247, 255),
        "area": (255, 255, 255, 255),
        "rejilla": (211, 218, 221, 255),
        "eje": (134, 152, 160, 255),
        "tinta": (23, 36, 43, 255),
        "tenue": (86, 102, 110, 255),
        "a": (0, 133, 120, 255),
        "b": (217, 91, 48, 255),
        "acento": (31, 143, 214, 255),
        "banda": (31, 143, 214, 44),
        "caja": (31, 143, 214, 68),
    }


@lru_cache(maxsize=32)
def _fuente(tamano: int, negrita: bool = False):
    nombre = "segoeuib.ttf" if negrita else "segoeui.ttf"
    for carpeta in (Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")):
        candidato = carpeta / (
            nombre if carpeta.drive else ("DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf")
        )
        if candidato.exists():
            return ImageFont.truetype(str(candidato), tamano)
    return ImageFont.load_default()


def _fmt(v: float, decimales: int = 2) -> str:
    if abs(v) < 1e-12:
        v = 0.0
    if abs(v - round(v)) < 1e-6 and abs(v) < 1e7:
        return f"{round(v)}"
    return f"{v:.{decimales}f}".rstrip("0").rstrip(".").replace(".", ",")


def _marcas(minimo: float, maximo: float, objetivo: int = 5) -> tuple[float, float, list[float]]:
    if not (math.isfinite(minimo) and math.isfinite(maximo)):
        return 0.0, 1.0, [0.0, 1.0]
    if maximo <= minimo:
        margen = abs(minimo) * 0.1 or 1.0
        minimo, maximo = minimo - margen, maximo + margen
    bruto = (maximo - minimo) / max(1, objetivo)
    exp = 10 ** math.floor(math.log10(bruto))
    frac = bruto / exp
    paso = (1 if frac <= 1.2 else 2 if frac <= 2.5 else 5 if frac <= 5.5 else 10) * exp
    inicio = math.floor(minimo / paso) * paso
    fin = math.ceil(maximo / paso) * paso
    n = min(14, max(2, round((fin - inicio) / paso) + 1))
    valores = [inicio + i * paso for i in range(n)]
    return valores[0], valores[-1], valores


def _cuantil(ordenados: list[float], q: float) -> float:
    x = (len(ordenados) - 1) * q
    i = math.floor(x)
    j = math.ceil(x)
    return ordenados[i] + (x - i) * (ordenados[j] - ordenados[i])


def _texto(draw, xy, texto, font, fill, anchor="la"):
    draw.text(xy, texto, font=font, fill=fill, anchor=anchor)


def _leyenda_derecha(draw, x_fin, y, items, font, tinta, s):
    anchos = []
    for etiqueta, _ in items:
        bbox = draw.textbbox((0, 0), etiqueta, font=font)
        anchos.append(15 * s + (bbox[2] - bbox[0]) + 16 * s)
    _leyenda(draw, max(18 * s, x_fin - sum(anchos) + 16 * s), y, items, font, tinta, s)


def _leyenda(draw, x, y, items, font, tinta, s):
    cx = x
    for etiqueta, color in items:
        draw.rectangle([cx, y + 3 * s, cx + 11 * s, y + 13 * s], fill=color)
        cx += 15 * s
        _texto(draw, (cx, y + 8 * s), etiqueta, font, tinta, anchor="lm")
        bbox = draw.textbbox((0, 0), etiqueta, font=font)
        cx += (bbox[2] - bbox[0]) + 16 * s


def _mensaje_vacio(texto: str, ancho: int, alto: int, oscuro: bool) -> Image.Image:
    p = _paleta(oscuro)
    img = Image.new("RGBA", (ancho, alto), p["fondo"])
    draw = ImageDraw.Draw(img)
    draw.rectangle([1, 1, ancho - 2, alto - 2], outline=p["rejilla"], width=1)
    _texto(draw, (ancho // 2, alto // 2), texto, _fuente(15), p["tenue"], anchor="mm")
    return img


def como_rgba(imagen: Image.Image) -> np.ndarray:
    """Devuelve un array contiguo RGBA uint8 listo para `ui.ByteImageProvider`."""
    return np.ascontiguousarray(np.asarray(imagen.convert("RGBA"), dtype=np.uint8))


def _nuevo_lienzo(ancho: int, alto: int, oscuro: bool, escala: int = 2):
    p = _paleta(oscuro)
    img = Image.new("RGBA", (ancho * escala, alto * escala), p["fondo"])
    draw = ImageDraw.Draw(img, "RGBA")
    return img, draw, p, escala


def _terminar(img: Image.Image, ancho: int, alto: int) -> Image.Image:
    if img.size != (ancho, alto):
        return img.resize((ancho, alto), Image.Resampling.LANCZOS)
    return img


def _dibujar_ejes_y(draw, x0, x1, y0, y1, lo, hi, ticks, p, f_eje, s):
    draw.rectangle([x0, y0, x1, y1], fill=p["area"])
    for v in ticks:
        py = y1 - (v - lo) / (hi - lo) * (y1 - y0)
        draw.line([(x0, py), (x1, py)], fill=p["rejilla"], width=s)
        _texto(draw, (x0 - 8 * s, py), _fmt(v), f_eje, p["tenue"], anchor="rm")
    draw.line([(x0, y0), (x0, y1)], fill=p["eje"], width=s)
    draw.line([(x0, y1), (x1, y1)], fill=p["eje"], width=s)


def _dibujar_linea_discontinua(draw, x0, x1, y, color, s):
    paso = 8 * s
    x = x0
    while x < x1:
        draw.line([(x, y), (min(x1, x + 5 * s), y)], fill=color, width=2 * s)
        x += paso


def dibujar_campana(
    informe: dict,
    indicador: str,
    vista: str,
    *,
    ancho: int = 1040,
    alto: int = 400,
    oscuro: bool = True,
) -> Image.Image:
    """Renderiza una de las cinco vistas de comparación A/B de una campaña emparejada."""
    pares = informe.get("pares") or []
    difs = informe.get("diferencias") or {}
    if not pares:
        return _mensaje_vacio("Sin pares de réplicas para dibujar.", ancho, alto, oscuro)
    if vista == "familias":
        return _campana_familias(pares, ancho, alto, oscuro)
    if indicador not in difs:
        return _mensaje_vacio(f"Indicador no disponible: {indicador}", ancho, alto, oscuro)
    if vista == "smore":
        return _campana_smore(pares, difs[indicador], indicador, ancho, alto, oscuro)
    if vista == "valores":
        return _campana_valores(pares, indicador, ancho, alto, oscuro)
    return _campana_diferencias(
        pares,
        difs[indicador],
        indicador,
        ordenar=(vista == "distribucion"),
        ancho=ancho,
        alto=alto,
        oscuro=oscuro,
    )


def _campana_valores(pares, indicador, ancho, alto, oscuro):
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje = _fuente(13 * s, True), _fuente(11 * s)
    vals_a = [par["A"][indicador] for par in pares]
    vals_b = [par["B"][indicador] for par in pares]
    lo, hi, ticks = _marcas(min(*vals_a, *vals_b), max(*vals_a, *vals_b))
    x0, x1, y0, y1 = 78 * s, (ancho - 24) * s, 50 * s, (alto - 48) * s
    _texto(draw, (18 * s, 16 * s), f"Valores por réplica · {TITULOS[indicador]}", f_tit, p["tinta"])
    _leyenda_derecha(
        draw, (ancho - 24) * s, 12 * s, [("A", p["a"]), ("B", p["b"])], f_eje, p["tinta"], s
    )
    _dibujar_ejes_y(draw, x0, x1, y0, y1, lo, hi, ticks, p, f_eje, s)
    n = len(pares)
    xs = [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]
    salto_etiqueta = max(1, math.ceil(n / 16))
    for i, par in enumerate(pares):
        if i % salto_etiqueta == 0 or i == n - 1:
            _texto(draw, (xs[i], y1 + 8 * s), str(par["replica"]), f_eje, p["tenue"], anchor="mt")
    _texto(draw, ((x0 + x1) / 2, (alto - 14) * s), "Réplica", f_eje, p["tenue"], anchor="mb")
    for vals, color in ((vals_a, p["a"]), (vals_b, p["b"])):
        pts = [(xs[i], y1 - (v - lo) / (hi - lo) * (y1 - y0)) for i, v in enumerate(vals)]
        if len(pts) > 1:
            draw.line(pts, fill=color, width=2 * s)
        r = 4 * s
        for px, py in pts:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=color, outline=p["fondo"], width=s)
    return _terminar(img, ancho, alto)


def _campana_diferencias(pares, est, indicador, *, ordenar, ancho, alto, oscuro):
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje = _fuente(13 * s, True), _fuente(11 * s)
    cambios = [par["B"][indicador] - par["A"][indicador] for par in pares]
    datos = sorted(cambios) if ordenar else cambios
    lo, hi, ticks = _marcas(min(*datos, est["ic95_inf"], 0.0), max(*datos, est["ic95_sup"], 0.0))
    x0, x1, y0, y1 = 78 * s, (ancho - 24) * s, 50 * s, (alto - 48) * s
    titulo = (
        f"Distribución de cambios (B − A) · {TITULOS[indicador]}"
        if ordenar
        else f"Diferencias por réplica (B − A) · {TITULOS[indicador]}"
    )
    _texto(draw, (18 * s, 16 * s), titulo, f_tit, p["tinta"])
    _leyenda_derecha(
        draw,
        (ancho - 24) * s,
        12 * s,
        [("B − A", p["a"]), ("IC 95 %", p["banda"]), (f"Media {_fmt(est['media'])}", p["acento"])],
        f_eje,
        p["tinta"],
        s,
    )
    _dibujar_ejes_y(draw, x0, x1, y0, y1, lo, hi, ticks, p, f_eje, s)
    py = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
    # Banda IC 95 %
    y_sup, y_inf = py(est["ic95_sup"]), py(est["ic95_inf"])
    draw.rectangle([x0 + s, min(y_sup, y_inf), x1, max(y_sup, y_inf)], fill=p["banda"])
    y_cero = py(0.0)
    draw.line([(x0, y_cero), (x1, y_cero)], fill=p["eje"], width=s)
    n = len(datos)
    paso = (x1 - x0) / n
    ancho_b = max(2 * s, paso * 0.62)
    salto_etiqueta = max(1, math.ceil(n / 14))
    for i, v in enumerate(datos):
        cx = x0 + (i + 0.5) * paso
        y_v = py(v)
        color = p["a"] if v >= 0 else p["b"]
        draw.rectangle(
            [cx - ancho_b / 2, min(y_cero, y_v), cx + ancho_b / 2, max(y_cero, y_v)], fill=color
        )
        if i % salto_etiqueta == 0 or i == n - 1:
            etq = _fmt((i + 1) / n, 2) if ordenar else str(pares[i]["replica"])
            _texto(draw, (cx, y1 + 8 * s), etq, f_eje, p["tenue"], anchor="mt")
    _dibujar_linea_discontinua(draw, x0, x1, py(est["media"]), p["acento"], s)
    _texto(
        draw,
        ((x0 + x1) / 2, (alto - 14) * s),
        "Cuantil empírico" if ordenar else "Réplica",
        f_eje,
        p["tenue"],
        anchor="mb",
    )
    return _terminar(img, ancho, alto)


def _campana_familias(pares, ancho, alto, oscuro):
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje, f_b = _fuente(13 * s, True), _fuente(11 * s), _fuente(11 * s, True)
    familias = ("CUL", "TAP", "CIG")
    lados = ("A", "B")
    _texto(
        draw,
        (18 * s, 16 * s),
        "Reparto porcentual de salidas por familia · 100 %",
        f_tit,
        p["tinta"],
    )
    _leyenda_derecha(
        draw,
        (ancho - 28) * s,
        12 * s,
        [(f, COLORES_FAMILIA[f]) for f in familias],
        f_eje,
        p["tinta"],
        s,
    )
    x0, x1, y0, y1 = 78 * s, (ancho - 28) * s, 56 * s, (alto - 52) * s
    draw.rectangle([x0, y0, x1, y1], fill=p["area"])
    for pct in (0, 20, 40, 60, 80, 100):
        px = x0 + (x1 - x0) * pct / 100
        draw.line([(px, y0), (px, y1)], fill=p["rejilla"], width=s)
        _texto(draw, (px, y1 + 8 * s), f"{pct} %", f_eje, p["tenue"], anchor="mt")
    draw.line([(x0, y0), (x0, y1)], fill=p["eje"], width=s)
    draw.line([(x0, y1), (x1, y1)], fill=p["eje"], width=s)
    alto_barra = min(56 * s, (y1 - y0) / 3.4)
    for idx, lado in enumerate(lados):
        cy = y0 + (y1 - y0) * (idx + 0.5) / len(lados)
        _texto(draw, (x0 - 14 * s, cy), f"Escenario {lado}", f_b, p["tinta"], anchor="rm")
        totales = [sum(par[lado][f] for par in pares) for f in familias]
        suma = sum(totales)
        if not suma:
            _texto(draw, ((x0 + x1) / 2, cy), "Sin salidas", f_eje, p["tenue"], anchor="mm")
            continue
        cx = x0
        for f, n in zip(familias, totales, strict=True):
            frac = n / suma
            w = (x1 - x0) * frac
            draw.rectangle(
                [cx, cy - alto_barra / 2, cx + w, cy + alto_barra / 2], fill=COLORES_FAMILIA[f]
            )
            if frac >= 0.08:
                _texto(
                    draw,
                    (cx + w / 2, cy),
                    f"{f} {_fmt(100 * frac, 1)} %",
                    f_b,
                    (255, 255, 255, 255),
                    anchor="mm",
                )
            cx += w
    return _terminar(img, ancho, alto)


def _campana_smore(pares, est, indicador, ancho, alto, oscuro):
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje = _fuente(13 * s, True), _fuente(11 * s)
    dist = sorted(par["B"][indicador] - par["A"][indicador] for par in pares)
    rango = dist[-1] - dist[0]
    n_bins = math.ceil(math.sqrt(len(dist))) if rango > 0 else 1
    ancho_bin = rango / n_bins if rango > 0 else 1.0
    bins = [0] * n_bins
    for v in dist:
        idx = min(n_bins - 1, math.floor((v - dist[0]) / ancho_bin)) if rango > 0 else 0
        bins[idx] += 1
    lo_x = min(dist[0] - ancho_bin / 2, est["ic95_inf"])
    hi_x = max(dist[-1] + ancho_bin / 2, est["ic95_sup"])
    lo_x, hi_x, ticks_x = _marcas(lo_x, hi_x, 6)
    x0, x1 = 86 * s, (ancho - 28) * s
    y_top0, y_top1 = 48 * s, int(alto * 0.48) * s
    y_bot0, y_bot1 = int(alto * 0.54) * s, (alto - 48) * s

    _texto(
        draw,
        (18 * s, 14 * s),
        f"SMORE · diferencias (B − A) · {TITULOS[indicador]}",
        f_tit,
        p["tinta"],
    )
    _leyenda_derecha(
        draw,
        (ancho - 28) * s,
        12 * s,
        [
            ("Frecuencia", p["a"]),
            ("P05–P95", p["caja"]),
            ("IC 95 %", p["acento"]),
            (f"Media {_fmt(est['media'])}", p["b"]),
        ],
        f_eje,
        p["tinta"],
        s,
    )

    px = lambda v: x0 + (v - lo_x) / (hi_x - lo_x) * (x1 - x0)

    # Panel superior: histograma
    _, max_f, ticks_y = _marcas(0.0, max(bins), 3)
    ticks_y = sorted({round(t) for t in ticks_y if t >= 0})
    max_f = max(ticks_y[-1], 1)
    _dibujar_ejes_y(draw, x0, x1, y_top0, y_top1, 0.0, float(max_f), ticks_y, p, f_eje, s)
    for vx in ticks_x:
        draw.line([(px(vx), y_top0), (px(vx), y_top1)], fill=p["rejilla"], width=s)
    for i, cuenta in enumerate(bins):
        if not cuenta:
            continue
        bx0 = px(dist[0] + i * ancho_bin) if rango > 0 else px(dist[0] - ancho_bin * 0.25)
        bx1 = px(dist[0] + (i + 1) * ancho_bin) if rango > 0 else px(dist[0] + ancho_bin * 0.25)
        by = y_top1 - (cuenta / max_f) * (y_top1 - y_top0)
        draw.rectangle([bx0 + s, by, max(bx0 + 3 * s, bx1 - s), y_top1], fill=p["a"])
    _texto(draw, (14 * s, (y_top0 + y_top1) / 2), "Frec.", f_eje, p["tenue"], anchor="lm")

    # Panel inferior: Pares, P05-95 (boxplot) e IC 95 % + Media
    draw.rectangle([x0, y_bot0, x1, y_bot1], fill=p["area"])
    for vx in ticks_x:
        gx = px(vx)
        draw.line([(gx, y_bot0), (gx, y_bot1)], fill=p["rejilla"], width=s)
        _texto(draw, (gx, y_bot1 + 8 * s), _fmt(vx), f_eje, p["tenue"], anchor="mt")
    if lo_x <= 0.0 <= hi_x:
        zx = px(0.0)
        draw.line([(zx, y_top0), (zx, y_top1)], fill=p["eje"], width=s)
        draw.line([(zx, y_bot0), (zx, y_bot1)], fill=p["eje"], width=s)
    draw.line([(x0, y_bot0), (x0, y_bot1)], fill=p["eje"], width=s)
    draw.line([(x0, y_bot1), (x1, y_bot1)], fill=p["eje"], width=s)

    filas = ("IC 95 %", "P05–95", "Pares")
    ys = [y_bot0 + (y_bot1 - y_bot0) * (i + 0.5) / 3 for i in range(3)]
    for nombre, cy in zip(filas, ys, strict=True):
        _texto(draw, (x0 - 10 * s, cy), nombre, f_eje, p["tinta"], anchor="rm")

    # Fila 0: IC 95 % + rombo de media
    cy_ic = ys[0]
    x_inf, x_sup, x_med = px(est["ic95_inf"]), px(est["ic95_sup"]), px(est["media"])
    draw.line([(x_inf, cy_ic), (x_sup, cy_ic)], fill=p["acento"], width=3 * s)
    for ex in (x_inf, x_sup):
        draw.line([(ex, cy_ic - 6 * s), (ex, cy_ic + 6 * s)], fill=p["acento"], width=2 * s)
    r = 6 * s
    draw.polygon(
        [(x_med, cy_ic - r), (x_med + r, cy_ic), (x_med, cy_ic + r), (x_med - r, cy_ic)],
        fill=p["b"],
        outline=p["fondo"],
    )

    # Fila 1: Boxplot Mín · P05 · P50 · P95 · Máx
    cy_box = ys[1]
    q0, q05, q50, q95, q100 = (_cuantil(dist, q) for q in (0.0, 0.05, 0.5, 0.95, 1.0))
    draw.line([(px(q0), cy_box), (px(q100), cy_box)], fill=p["tinta"], width=2 * s)
    for ex in (px(q0), px(q100)):
        draw.line([(ex, cy_box - 6 * s), (ex, cy_box + 6 * s)], fill=p["tinta"], width=2 * s)
    h_box = 10 * s
    draw.rectangle(
        [px(q05), cy_box - h_box, max(px(q05) + 2 * s, px(q95)), cy_box + h_box],
        fill=p["caja"],
        outline=p["acento"],
        width=2 * s,
    )
    draw.line([(px(q50), cy_box - h_box), (px(q50), cy_box + h_box)], fill=p["tinta"], width=3 * s)

    # Fila 2: Pares individuales
    cy_pts = ys[2]
    rp = 3.5 * s
    for v in dist:
        vx = px(v)
        draw.ellipse(
            [vx - rp, cy_pts - rp, vx + rp, cy_pts + rp], fill=p["a"], outline=p["fondo"], width=s
        )

    _texto(
        draw,
        ((x0 + x1) / 2, (alto - 14) * s),
        f"B − A · {TITULOS[indicador]}",
        f_eje,
        p["tenue"],
        anchor="mb",
    )
    return _terminar(img, ancho, alto)


def dibujar_turno(
    datos: dict,
    vista: str,
    *,
    ancho: int = 1040,
    alto: int = 300,
    oscuro: bool = True,
) -> Image.Image:
    """Renderiza gráficas nativas de un turno o jornada en la pestaña Resultados."""
    if vista == "colas":
        return _turno_colas(datos.get("colas_horarias"), ancho, alto, oscuro)
    familias = datos.get("familias") or []
    if not familias:
        return _mensaje_vacio("Sin datos de familia en esta ejecución.", ancho, alto, oscuro)
    if vista == "paso":
        return _turno_barras_apiladas(
            familias,
            clave="paso",
            titulo="Desglose del tiempo medio de paso por familia (min)",
            porcentual=False,
            ancho=ancho,
            alto=alto,
            oscuro=oscuro,
        )
    return _turno_barras_apiladas(
        familias,
        clave="tiempos",
        titulo="Balance de capacidad por familia (%)",
        porcentual=True,
        ancho=ancho,
        alto=alto,
        oscuro=oscuro,
    )


def _turno_barras_apiladas(familias, *, clave, titulo, porcentual, ancho, alto, oscuro):
    disponibles = [f for f in familias if f.get(clave)]
    if not disponibles:
        return _mensaje_vacio(
            "No disponible en paquetes anteriores a v3 o sin salidas.", ancho, alto, oscuro
        )
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje, f_b = _fuente(13 * s, True), _fuente(10 * s), _fuente(11 * s, True)
    orden = [k for k in NOMBRES_ESTADO if any((f.get(clave) or {}).get(k, 0) > 0 for f in familias)]
    _texto(draw, (18 * s, 14 * s), titulo, f_tit, p["tinta"])
    # Leyenda compacta en 1 o 2 filas según los estados presentes
    x_ley, y_ley = 18 * s, 38 * s
    for k in orden:
        etq = NOMBRES_ESTADO[k]
        bbox = draw.textbbox((0, 0), etq, font=f_eje)
        necesario = (bbox[2] - bbox[0]) + 28 * s
        if x_ley + necesario > (ancho - 20) * s:
            x_ley = 18 * s
            y_ley += 18 * s
        draw.rectangle(
            [x_ley, y_ley + 2 * s, x_ley + 10 * s, y_ley + 12 * s], fill=COLORES_ESTADO[k]
        )
        _texto(draw, (x_ley + 14 * s, y_ley + 7 * s), etq, f_eje, p["tinta"], anchor="lm")
        x_ley += necesario

    x0, x1 = 96 * s, (ancho - 74) * s
    y0, y1 = y_ley + 24 * s, (alto - 40) * s
    totales = [sum((f.get(clave) or {}).get(k, 0) for k in orden) / 60.0 for f in familias]
    hi = 100.0 if porcentual else _marcas(0.0, max(totales), 5)[1]
    ticks = [0, 20, 40, 60, 80, 100] if porcentual else _marcas(0.0, hi, 5)[2]
    draw.rectangle([x0, y0, x1, y1], fill=p["area"])
    for v in ticks:
        px = x0 + (x1 - x0) * (v / hi)
        draw.line([(px, y0), (px, y1)], fill=p["rejilla"], width=s)
        etq = f"{int(v)} %" if porcentual else _fmt(v, 1)
        _texto(draw, (px, y1 + 8 * s), etq, f_eje, p["tenue"], anchor="mt")
    draw.line([(x0, y0), (x0, y1)], fill=p["eje"], width=s)
    draw.line([(x0, y1), (x1, y1)], fill=p["eje"], width=s)

    h_barra = min(38 * s, (y1 - y0) / (len(familias) * 1.6))
    for i, (f, total_min) in enumerate(zip(familias, totales, strict=True)):
        cy = y0 + (y1 - y0) * (i + 0.5) / len(familias)
        _texto(draw, (x0 - 12 * s, cy), f["nombre"], f_b, p["tinta"], anchor="rm")
        mapa = f.get(clave) or {}
        if total_min <= 0:
            _texto(draw, ((x0 + x1) / 2, cy), "Sin datos", f_eje, p["tenue"], anchor="mm")
            continue
        cx = x0
        for k in orden:
            val_min = mapa.get(k, 0.0) / 60.0
            if val_min <= 0:
                continue
            parte = (val_min / total_min) if porcentual else (val_min / hi)
            w = (x1 - x0) * parte
            draw.rectangle([cx, cy - h_barra / 2, cx + w, cy + h_barra / 2], fill=COLORES_ESTADO[k])
            cx += w
        etiqueta = "100 %" if porcentual else f"{_fmt(total_min, 1)} min"
        _texto(draw, (cx + 8 * s, cy), etiqueta, f_eje, p["tinta"], anchor="lm")
    return _terminar(img, ancho, alto)


def _turno_colas(colas, ancho, alto, oscuro):
    series = (colas or {}).get("series") or []
    activas = [
        (s["cola"], sorted((int(h), v) for h, v in s["horas"].items()))
        for s in series
        if s.get("horas")
    ]
    if not activas:
        return _mensaje_vacio("Sin colas horarias medidas en esta ventana.", ancho, alto, oscuro)
    img, draw, p, s = _nuevo_lienzo(ancho, alto, oscuro)
    f_tit, f_eje = _fuente(13 * s, True), _fuente(10 * s)
    _texto(draw, (18 * s, 14 * s), "Máximo horario por cola medida (piezas)", f_tit, p["tinta"])
    _leyenda(
        draw,
        18 * s,
        36 * s,
        [
            (str(nombre), PALETA_SERIES[i % len(PALETA_SERIES)])
            for i, (nombre, _) in enumerate(activas)
        ],
        f_eje,
        p["tinta"],
        s,
    )
    horas = sorted({h for _, pts in activas for h, _ in pts})
    max_y = max(v for _, pts in activas for _, v in pts)
    lo_y, hi_y, ticks_y = _marcas(0.0, float(max_y), 4)
    x0, x1, y0, y1 = 72 * s, (ancho - 24) * s, 60 * s, (alto - 42) * s
    _dibujar_ejes_y(draw, x0, x1, y0, y1, lo_y, hi_y, ticks_y, p, f_eje, s)
    n = len(horas)
    pos_x = {h: x0 + (x1 - x0) * (i + 0.5) / n for i, h in enumerate(horas)}
    salto = max(1, math.ceil(n / 12))
    for i, h in enumerate(horas):
        if i % salto == 0 or i == n - 1:
            _texto(draw, (pos_x[h], y1 + 8 * s), f"{h % 24:02d} h", f_eje, p["tenue"], anchor="mt")
    for idx, (_, pts) in enumerate(activas):
        color = PALETA_SERIES[idx % len(PALETA_SERIES)]
        coords = [(pos_x[h], y1 - (v - lo_y) / (hi_y - lo_y) * (y1 - y0)) for h, v in pts]
        if len(coords) > 1:
            draw.line(coords, fill=color, width=2 * s)
        r = 3.5 * s
        for px, py in coords:
            draw.ellipse([px - r, py - r, px + r, py + r], fill=color, outline=p["fondo"], width=s)
    return _terminar(img, ancho, alto)


CAMPOS_ESCENARIO = (
    ("cv_proceso", "CV de proceso", "0.05"),
    ("cv_preparacion", "CV de preparación", "0"),
    ("mttf_op_s", "MTTF operativo (s)", "896400"),
    ("mttr_s", "MTTR (s)", "3600"),
    ("sigma_reparacion", "Sigma de reparación", "1.0"),
    ("retrabajo_cada", "Retrabajo cada N (0 desactiva)", "50"),
    ("lote_reglaje", "Lote de reglaje (ud.)", "0"),
    ("herramientas", "Herramientas", None),
    ("mantenimiento", "Mantenimiento", None),
    ("tecnicos", "Técnicos por especialidad", '{"poli": 3}'),
    ("dotacion", "Dotación por grupo", '{"TAP": 13}'),
    ("bajas_turnos", "Bajas por turno", '[{}, {"TAP": 1}]'),
    ("intervalos_s", "Segundos por pieza y familia", '{"TAP": 68}'),
    ("recarga_flota_pct", "Recarga AGV (fracción)", '{"Fe": 0.1}'),
    ("cargadores_flota", "Cargadores por flota", '{"Fe": 2}'),
    ("cola_max", "Colas (piezas)", '{"banco_tapa": 12}'),
    ("retencion_max", "Retenciones (piezas)", '{"CUL": 63}'),
    ("plazas", "Plazas por nodo", '{"CUL-03:salida": 4}'),
    ("campanas", "Campañas (ud.)", '{"centro_taladrado_OP60_110": 48}'),
)

OPCIONES_ENUM = {
    "herramientas": ("nominal", "manual", "larga", "solo_brocas"),
    "mantenimiento": ("cov4", "cov4_vent"),
}

PLANTILLAS_ESCENARIO = (
    ("A996_base", {}),
    ("Un polivalente más", {"tecnicos": {"poli": 3}}),
    ("Herramientas de vida larga", {"herramientas": "larga"}),
)

_CLAVES_ESCENARIO = {k for k, _, _ in CAMPOS_ESCENARIO}
_MAPAS_ENTEROS_POS = (
    "dotacion",
    "plazas",
    "cola_max",
    "retencion_max",
    "campanas",
    "cargadores_flota",
)


def _es_numero(v) -> bool:
    return type(v) in (int, float) and math.isfinite(v)


def _es_entero(v) -> bool:
    return type(v) is int


def validar_escenario(cambios) -> tuple[dict, list[str]]:
    """Valida diferencias sobre `A996_base` y devuelve el diccionario limpio y avisos de impacto."""
    if not isinstance(cambios, dict):
        raise TypeError("El escenario debe ser un objeto JSON.")
    desconocidas = sorted(cambios.keys() - _CLAVES_ESCENARIO)
    if desconocidas:
        raise ValueError("Parámetro desconocido: " + ", ".join(desconocidas))
    for k in ("cv_proceso", "cv_preparacion"):
        if k in cambios and (not _es_numero(cambios[k]) or not 0 <= cambios[k] <= 2):
            raise ValueError(f"{k} debe estar entre 0 y 2.")
    for k in ("mttf_op_s", "mttr_s", "sigma_reparacion"):
        if k in cambios and (not _es_numero(cambios[k]) or cambios[k] <= 0):
            raise ValueError(f"{k} debe ser un número positivo.")
    for k in ("retrabajo_cada", "lote_reglaje"):
        if k in cambios and (not _es_entero(cambios[k]) or cambios[k] < 0):
            raise ValueError(f"{k} debe ser un entero mayor o igual que 0.")
    for k, permitidos in OPCIONES_ENUM.items():
        if k in cambios and cambios[k] not in permitidos:
            raise ValueError(f"{k} solo admite: {', '.join(permitidos)}.")
    if "tecnicos" in cambios:
        t = cambios["tecnicos"]
        if not isinstance(t, dict) or t.keys() - {"mec", "elec", "poli"}:
            raise ValueError("tecnicos solo admite claves mec, elec y poli.")
        for g, n in t.items():
            if not _es_entero(n) or n < 1:
                raise ValueError(f"tecnicos.{g} debe ser un entero positivo.")
    if "intervalos_s" in cambios:
        iv = cambios["intervalos_s"]
        if not isinstance(iv, dict) or iv.keys() - {"TAP", "CUL", "CIG"}:
            raise ValueError("intervalos_s solo admite claves TAP, CUL y CIG.")
        for f, n in iv.items():
            if not _es_numero(n) or n <= 0:
                raise ValueError(f"intervalos_s.{f} debe ser positivo.")
    for k in _MAPAS_ENTEROS_POS:
        if k in cambios:
            m = cambios[k]
            if not isinstance(m, dict) or any(
                not isinstance(g, str) or not _es_entero(n) or n < 1 for g, n in m.items()
            ):
                raise ValueError(f"{k} debe ser un mapa de claves a enteros positivos.")
    if "recarga_flota_pct" in cambios:
        m = cambios["recarga_flota_pct"]
        if not isinstance(m, dict) or any(
            not isinstance(g, str) or not _es_numero(n) or not 0 <= n <= 1 for g, n in m.items()
        ):
            raise ValueError("recarga_flota_pct debe ser un mapa de fracciones entre 0 y 1.")
    if "bajas_turnos" in cambios:
        bajas = cambios["bajas_turnos"]
        if not isinstance(bajas, list) or any(
            not isinstance(t, dict)
            or any(not isinstance(g, str) or not _es_entero(n) or n < 0 for g, n in t.items())
            for t in bajas
        ):
            raise ValueError("bajas_turnos debe ser una lista de mapas con enteros >= 0.")

    avisos = []
    if "retrabajo_cada" in cambios:
        n = cambios["retrabajo_cada"]
        avisos.append(
            f"Retrabajo: una pieza de cada {n} ({100 / n:.3f} %)."
            if n
            else "Retrabajo desactivado."
        )
    if cambios.get("dotacion"):
        avisos.append(
            "Cambiar dotación puede convertir puestos fijos en atención común; consulta los puestos efectivos en el informe."
        )
    if cambios.get("tecnicos"):
        avisos.append(
            "La escena 3D tiene 1 mecánico, 1 electricista y 2 polivalentes; otras composiciones solo se comparan numéricamente."
        )
    return dict(cambios), avisos


def validar_informe(datos: dict) -> dict:
    """Comprueba la integridad del informe de campaña antes de mostrarlo."""
    if not isinstance(datos, dict):
        raise TypeError("Informe JSON inválido.")
    m = datos.get("manifiesto")
    pares = datos.get("pares")
    difs = datos.get("diferencias")
    if (
        not isinstance(m, dict)
        or m.get("schemaVersion") != 1
        or m.get("base") != "A996_base"
        or not _es_entero(m.get("replicas"))
        or m["replicas"] < 2
    ):
        raise ValueError("Manifiesto de campaña incompatible.")
    if not isinstance(pares, list) or len(pares) != m["replicas"]:
        raise ValueError("Número de pares incompatible con el manifiesto.")
    campana_id = pares[0].get("campana")
    for i, par in enumerate(pares):
        if par.get("replica") != i or par.get("campana") != campana_id:
            raise ValueError("Pares desordenados o de distinta campaña.")
        for lado in ("A", "B"):
            med = par.get(lado)
            if not isinstance(med, dict) or any(not _es_numero(med.get(k)) for k in CLAVES_KPI):
                raise ValueError(f"Medidas incompletas en réplica {i} ({lado}).")
    if not isinstance(difs, dict):
        raise TypeError("Faltan diferencias estadísticas.")
    for k in CLAVES_KPI:
        d = difs.get(k)
        if not isinstance(d, dict) or d.get("n") != len(pares):
            raise ValueError(f"Resumen incompleto para {k}.")
        media_calc = sum(par["B"][k] - par["A"][k] for par in pares) / len(pares)
        if (
            not (
                _es_numero(d.get("media"))
                and _es_numero(d.get("ic95_inf"))
                and _es_numero(d.get("ic95_sup"))
            )
            or d["ic95_inf"] > d["media"] + 1e-12
            or d["ic95_sup"] < d["media"] - 1e-12
            or abs(media_calc - d["media"]) > 1e-7
        ):
            raise ValueError(f"Intervalo o media incoherente en {k}.")
    return datos


def csv_pares(informe: dict) -> str:
    """Genera el CSV reproducible de pares A, B y B − A."""
    lineas = ["replica,indicador,A,B,B-A"]
    for par in informe["pares"]:
        for k in CLAVES_KPI:
            a, b = par["A"][k], par["B"][k]
            lineas.append(f"{par['replica']},{k},{a},{b},{b - a}")
    return "\n".join(lineas)
