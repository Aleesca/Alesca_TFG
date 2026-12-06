"""Sección radial acotada del nominal medido en Fusion; salida SVG vectorial."""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]


def main():
    """Genera la sección esquemática de radios a partir de las medidas registradas."""
    data = _datos_sqlite.load(
        ROOT / "data/definicion-piezas/resultados/radios-culata-fusion.json"
    )
    rows = data["interfaces"]
    assert len(rows) == 8
    assert all(abs(r["llano_continuo_mm"] - 0.4) < 1e-6 for r in rows)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720">
<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto-start-reverse"><path d="M8 0L0 4L8 8" fill="none" stroke="#17649b"/></marker></defs>
<rect width="1200" height="720" fill="white"/>
<g font-family="Arial,sans-serif" fill="#172d3b">
<text x="65" y="60" font-size="30">CUL-E-02 · sección radial nominal de las cajas</text>
<text x="65" y="100" font-size="19">Ocho fondos medidos por separado en Fusion · cotas en mm · ampliación local</text>
<path d="M250 530 L250 350 A20 20 0 0 1 270 330 L670 330 A80 80 0 0 0 750 250 L750 150 L1050 150 L1050 530 Z" fill="#e1e8ec" stroke="#172d3b" stroke-width="3"/>
<text x="305" y="215" font-size="21">Cavidad de caja</text>
<text x="845" y="425" font-size="21">Material</text>
<line x1="270" y1="335" x2="270" y2="455" stroke="#17649b"/>
<line x1="670" y1="335" x2="670" y2="455" stroke="#17649b"/>
<line x1="270" y1="435" x2="670" y2="435" stroke="#17649b" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
<text x="365" y="420" font-size="24" fill="#17649b">Llano 0,400</text>
<path d="M695 295L835 260L1020 260" fill="none" stroke="#17649b" stroke-width="2"/>
<text x="835" y="245" font-size="23" fill="#17649b">R exterior 0,080</text>
<path d="M256 338L165 285L70 285" fill="none" stroke="#17649b" stroke-width="2"/>
<text x="65" y="260" font-size="23" fill="#17649b">R interior 0,020</text>
<text x="65" y="580" font-size="21">Escape: pared de cámara Ø30,000 · llano entre r=15,020 y r=15,420 · caja Ø31,000</text>
<text x="65" y="615" font-size="21">Admisión: cámara Ø34,000 · llano entre r=17,020 y r=17,420 · caja Ø35,000</text>
<text x="65" y="665" font-size="18">Nominal CAD: no representa una medición física ni demuestra ajuste o retención del inserto.</text>
<text x="65" y="695" font-size="17">Fuente: data/definicion-piezas/resultados/radios-culata-fusion.json · sección común a ambas familias</text>
</g></svg>"""
    out = ROOT / "data/definicion-piezas/resultados/vistas/radios-culata-seccion.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.write_text(out, svg, encoding="utf-8")
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
