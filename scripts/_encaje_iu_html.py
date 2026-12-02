"""Generación SVG y HTML interactivo para el esquema general I/U y I-45/U-45."""

from __future__ import annotations

from html import escape

from etiquetas_planos_planta import NOMBRES_CRUCES, ajustar_rotulo, nombre_zona
from planos_bloque_social import ESTILOS_PLANOS_SOCIALES, render_planos_sociales

_PALETTE = {
    "aluminio": ("#d8eef6", "#2b6f8a"),
    "acero": ("#fbe4d5", "#a84c20"),
    "condicional": ("#fef2c0", "#9c7000"),
    "almacen": ("#e5eaee", "#4d6070"),
    "entrada": ("#dff3e4", "#2f7a43"),
    "salida": ("#e2e8fa", "#3454a8"),
    "calidad": ("#efe2fa", "#6c39a3"),
    "residuos": ("#f8e0e0", "#a12f2f"),
    "apoyo": ("#eaeaf8", "#505694"),
    "personas": ("#faecd8", "#8f5b14"),
    "vehiculos": ("#f3f5f7", "#cbd4dc"),
    "peaton": ("#d4f0c8", "#4f8d38"),
}

_GROUP_LAYER = {
    "aluminio": "aluminio",
    "acero": "acero",
    "condicional": "condicional",
    "almacen": "almacenes",
    "entrada": "logistica",
    "salida": "logistica",
    "calidad": "apoyos",
    "residuos": "residuos",
    "apoyo": "apoyos",
    "personas": "personas",
    "vehiculos": "pasillos",
    "peaton": "peatones",
}


def _marcador_cruce(cruce: dict, cx: float, cy: float, radio: float) -> str:
    """Devuelve el marcador SVG circular con título y detalle para un cruce."""
    identificador = cruce["id"]
    nombre = escape(NOMBRES_CRUCES[identificador])
    detalle = escape(f"{' / '.join(cruce['flujos'])} · {cruce['tratamiento']}")
    return (
        f'<g class="map-item" data-layer="cruces" data-id="{escape(identificador)}">'
        f'<circle cx="{cx}" cy="{cy}" r="{radio}" fill="#b42318" stroke="#fff" stroke-width="1.5">'
        f"<title>{nombre}</title><desc>{detalle}</desc></circle></g>"
    )


def _svg_element_group(el: dict, w_layout: float, scale: float) -> str:
    """Construye el grupo SVG de rectángulo y rótulo ajustado para un elemento."""
    x = round(el["x_m"] * scale, 1)
    y = round((w_layout - (el["y_m"] + el["alto_m"])) * scale, 1)
    w = round(el["ancho_m"] * scale, 1)
    h = round(el["alto_m"] * scale, 1)
    fill, stroke = _PALETTE.get(el["corriente"], ("#eee", "#666"))
    layer = _GROUP_LAYER.get(el["corriente"], "otros")
    if el["categoria"] in {"wip", "quarantine"}:
        layer = "wip_cuarentena"
    dash = (
        ' stroke-dasharray="5,3"'
        if el["categoria"] in {"cond", "reserve", "quarantine", "wip"}
        else ""
    )
    stroke_w = "1" if el["categoria"] == "aisle" else "1.6"
    opac = "0.75" if el["categoria"] == "aisle" else "0.95"
    nombre = nombre_zona(el["id"])
    title = escape(
        f"{nombre} · {el['ancho_m']} × {el['alto_m']} m · {el['superficie_m2']} m²"
    )
    parts = [
        f'<g class="map-item" data-layer="{layer}" data-id="{escape(el["id"])}">',
        (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{stroke_w}" fill-opacity="{opac}"{dash}><title>{title}</title></rect>'
        ),
    ]
    lineas, giro, fuente = ajustar_rotulo(el["id"], nombre, w, h)
    if lineas:
        tx = round(x + w / 2, 1)
        cy = round(y + h / 2, 1)
        transform = f' transform="rotate({giro} {tx} {cy})"' if giro else ""
        parts.append(
            f'<text x="{tx}" y="{cy}" text-anchor="middle" dominant-baseline="central" '
            f'font-size="{fuente}" font-family="monospace" fill="#1a222b" '
            f'pointer-events="none"{transform}>'
        )
        for i, linea in enumerate(lineas):
            ty = cy + (fuente + 1) * (i - (len(lineas) - 1) / 2)
            parts.append(f'<tspan x="{tx}" y="{ty:.1f}">{escape(linea)}</tspan>')
        parts.append("</text>")
    parts.append("</g>")
    return "".join(parts)


def _svg_for_layout(
    layout: dict, crossings_list: list[dict] | None = None, scale: float = 4.0
) -> str:
    """Construye el SVG interactivo a escala exacta para un layout (I o U)."""
    L, W = layout["largo_m"], layout["ancho_m"]
    vw, vh = round(L * scale), round(W * scale)
    ordered = sorted(
        layout["elementos"], key=lambda e: 0 if e["categoria"] == "aisle" else 1
    )
    rects = [_svg_element_group(el, W, scale) for el in ordered]
    for cr in crossings_list or []:
        cx = round(min(max(cr["ubicacion_m"][0] * scale, 14.0), vw - 14.0), 1)
        cy = round(min(max((W - cr["ubicacion_m"][1]) * scale, 14.0), vh - 14.0), 1)
        rects.append(_marcador_cruce(cr, cx, cy, 8))
    return (
        f'<svg viewBox="0 0 {vw} {vh}" role="img" '
        f'aria-label="Implantación {layout["id"]} a escala ({L}×{W} m, {layout["superficie_bruta_m2"]} m²)">'
        f'<rect x="0" y="0" width="{vw}" height="{vh}" fill="#ffffff" stroke="#22303c" stroke-width="2"/>'
        f"{''.join(rects)}</svg>"
    )


def _render_tablas_html(
    od: dict, sit: dict, cruces: dict, sol45: dict
) -> tuple[str, str, str, str, str]:
    """Construye las filas HTML de las cinco tablas comparativas del informe."""
    rows_od = "".join(
        "<tr>"
        f"<td>{escape(r['id'])}</td>"
        f"<td>{escape(r['origen'])} → {escape(r['destino'])}</td>"
        f"<td>{escape(r['unidad_transferencia'])}</td>"
        f"<td>{r['viajes_anuales']}</td>"
        f"<td>{r['distancia_I_m']:.2f} m</td>"
        f"<td>{r['distancia_U_m']:.2f} m</td>"
        f"<td>{r['km_anuales_ida_I']}</td>"
        f"<td>{r['km_anuales_ida_U']}</td>"
        "</tr>"
        for r in od["matriz_origen_destino"]
    )
    rows_height = "".join(
        "<tr>"
        f"<td>{escape(hrow['caso'])}</td>"
        f"<td>PT {hrow['niveles_pt']}N / ENT {hrow['niveles_ent']}N</td>"
        f"<td>{hrow['alm_pt_m2']:.2f} m² ({hrow['alm_pt_lados_m'][0]}×{hrow['alm_pt_lados_m'][1]})</td>"
        f"<td>{hrow['alm_ent_m2']:.2f} m² ({hrow['alm_ent_lados_m'][0]}×{hrow['alm_ent_lados_m'][1]})</td>"
        f"<td>{hrow['suma_almacenes_m2']:.2f} m²</td>"
        f"<td>{hrow['nave_estimada_en_una_planta_m2']:.2f} m²</td>"
        f"<td>{hrow['edificabilidad_estimada_con_p2_p3_m2']:.2f} m²</td>"
        "</tr>"
        for hrow in sit["sensibilidad_altura_almacenes"]
    )
    rows_parcelas = "".join(
        "<tr>"
        f"<td>{escape(p['espacio_id'])} · {escape(p['nombre'])}</td>"
        f"<td>{p['parcela_m2']:,.2f} m²</td>"
        f"<td>{p['techo_ocupacion_pb_m2']:,.2f} m²</td>"
        f"<td>{p['techo_edificabilidad_m2']:,.2f} m²</td>"
        f"<td>{escape(f'{p["altura_maxima_referencia_m"]} m' if p['altura_maxima_referencia_m'] is not None else '—')}</td>"
        f"<td>{escape(p['consecuencia'])}</td>"
        "</tr>"
        for p in sit["contraste_parcelas_finalistas"]
    )
    rows_cruces = "".join(
        "<tr>"
        f"<td>{escape(NOMBRES_CRUCES[cr['id']])} ({lay_tag})</td>"
        f"<td>({cr['ubicacion_m'][0]:.2f}, {cr['ubicacion_m'][1]:.2f}) m</td>"
        f"<td>{escape(' vs '.join(cr['flujos']))}</td>"
        f"<td>{escape(cr['tratamiento'])}</td>"
        "</tr>"
        for lay_tag, cr_list in (("I", cruces["cruces_I"]), ("U", cruces["cruces_U"]))
        for cr in cr_list
    )
    rows_sol45_list = []
    for lid in ("I-45", "U-45"):
        ana = sol45["analisis"][lid]
        d_tr = ana["distancias_traspaso"]
        for k, tag in (
            ("L1_BRUTO_A", "L1 · BRUTO→A"),
            ("L2_A_CIERRES", "L2 · A→CIERRES"),
        ):
            ej = d_tr[k]["eje_m"]
            bo = d_tr[k]["borde_a_borde_m"]
            c15 = next(
                c
                for c in ana["sensibilidad_tiempos"]["casos"]
                if c["velocidad_m_s"] == 1.5 and c["modo"] == "retorno_acoplado_vacia"
            )
            m15 = c15["enlaces"][k]
            rows_sol45_list.append(
                f"<tr><td>{lid}</td><td>{tag}</td>"
                f"<td>{ej['acceso']:.1f} / {ej['ida']:.1f} / {ej['retorno_base']:.1f} m (acopl. {ej['ciclo_acoplado_vacia']:.1f} m)</td>"
                f"<td>{bo['acceso']:.1f} / {bo['ida']:.1f} / {bo['retorno_base']:.1f} m (acopl. {bo['ciclo_acoplado_vacia']:.1f} m)</td>"
                f"<td>{m15['t_toma_s']:.2f} / {m15['t_entrega_s']:.2f} / {m15['t_vuelta_s']:.2f} s ({m15['ocupacion_enlace_nominal_pct']:.2f} % takt nominal)</td>"
                "</tr>"
            )
    return rows_od, rows_height, rows_parcelas, rows_cruces, "".join(rows_sol45_list)


def render_esquema_html(result: dict) -> str:
    """Genera esquema-general.html actualizado a tres familias con planos interactivos."""
    prog = result["programa_espacial"]
    layouts = result["layouts"]
    I_lay, U_lay = layouts["I"], layouts["U"]
    od = result["intralogistica_y_distancias"]
    res_od = od["resumen_recorridos_totales_cuantificados"]
    sit = result["envolvente_y_emplazamiento"]
    cruces = result["cruces_inevitables"]
    sol45 = result["solucion_cul01_dedicado_45"]

    rows_od, rows_height, rows_parcelas, rows_cruces, rows_sol45 = _render_tablas_html(
        od, sit, cruces, sol45
    )

    sup08 = next(s for s in prog["apoyos"] if s["id"] == "SUP-08")
    sup08_cap = sup08["base_aforo_y_plantilla_diseno"]

    svg_I = _svg_for_layout(I_lay, cruces["cruces_I"])
    svg_U = _svg_for_layout(U_lay, cruces["cruces_U"])
    i45_lay = sol45["layouts"]["I-45"]
    u45_lay = sol45["layouts"]["U-45"]
    svg_I45 = _svg_for_layout(i45_lay, sol45["cruces_actualizados_I45"])
    svg_U45 = _svg_for_layout(u45_lay, cruces["cruces_U"])

    pct_res_I = I_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_U = U_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_I45 = i45_lay["resumen_superficies"]["pct_residuo_geometrico"]
    pct_res_U45 = u45_lay["resumen_superficies"]["pct_residuo_geometrico"]
    prog45 = sol45["programa_espacial_variante_45"]

    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Encaje espacial de tres familias · distribución U</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:var(--background,#fff);color:var(--foreground,#1d252e);font:14px/1.45 var(--font-sans,system-ui,sans-serif);padding:24px 18px}}
main{{max-width:1180px;margin:auto}}h1{{font-size:24px;margin:0 0 6px}}h2{{font-size:19px;margin:28px 0 10px;border-top:1px solid #d4dbe2;padding-top:18px}}
.sub{{color:#52616e;font-size:13px;margin:0 0 12px}}
.warn{{padding:10px 14px;border:1px solid #d9b87a;background:#fff8eb;border-radius:8px;font-size:12.5px;color:#5c4213;margin-bottom:16px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-bottom:18px}}
.kpi{{padding:12px;border:1px solid #d4dbe2;border-radius:8px;background:#f8fafb}}.kpi strong{{display:block;font-size:17px}}.kpi span{{font-size:12px;color:#52616e}}
.controls{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}}.btn{{padding:6px 11px;border:1px solid #b8c4cf;border-radius:16px;background:#fff;cursor:pointer;font-size:12px}}
.btn[aria-pressed="true"]{{background:#1d252e;color:#fff;border-color:#1d252e}}
.grid-plans{{display:grid;grid-template-columns:1fr;gap:20px}}.grid-plans.both{{grid-template-columns:1fr 1fr}}
.card{{border:1px solid #d4dbe2;border-radius:8px;padding:14px;background:#fcfdfe}}.card svg{{width:100%;height:auto;display:block}}
.hidden{{display:none}}.dim-layer{{opacity:.15}}
table{{width:100%;border-collapse:collapse;font-size:12px}}th,td{{padding:7px 8px;border-bottom:1px solid #dce2e8;text-align:left;vertical-align:top}}th{{background:#f3f6f9}}
.legend{{display:flex;flex-wrap:wrap;gap:10px;font-size:11px;margin:10px 0}}.sw{{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:middle;margin-right:4px;border:1px solid #666}}
{ESTILOS_PLANOS_SOCIALES}
</style>
</head>
<body>
<main>
<h1>Programa espacial preliminar de tres familias · distribución U</h1>
<p class="sub">Culata, tapa de culata y cigüeñal · 300.000 piezas buenas/año por familia · Grafo multipuerto Manhattan con paso directo almacén-playa · 42 bloques canónicos. La distribución a tener en cuenta para la planta es la U; la I queda como antecedente comparado.</p>
<div class="warn"><strong>Base del dibujo:</strong> línea base validada bajo VDI 3423 y DES estocástico (reloj nominal 66,9081 s/entrada; <strong>116 puestos base</strong> = 87 aluminio + 29 cigüeñal + 1 reserva OP-95): I y U usan 45 centros de culata; I-45 y U-45 usan 45 centros dedicados (8 + 19 + 18), TAP-01 E1 (ATC, 5 uds), CUL-03 (4 uds), OP-20 (1 ud + reserva OP-20-RES) y OP-60/110 (3 uds). El histórico previo de 50 centros bajo disponibilidad 0,85 queda únicamente como antecedente trazable. El <a href="../../../docs/inventario-equipos-comerciales.md">inventario comercial</a> recoge las envolventes de máquina aplicadas en <a href="encaje-comercial.html">encaje-comercial.html</a>.</div>
<div class="warn"><strong>Distribución a tener en cuenta:</strong> la U, por el flujo en U y el frente logístico único. La I queda como antecedente comparado. Las cotas de estos dibujos mantienen la envolvente sin compactar (29.250 m² PB; U 195 × 150 m e I 234 × 125 m; almacenes 3N/2N). La U comercial compactada (5N/5N · 193,0 × 125,2 m) que rige la planta está en <a href="encaje-comercial.html">encaje-comercial.html</a>, con 101 personas por turno y Q-CIG-FIN de 4 × 7,5 m. La plantilla de 96 directos más 12 indirectos por turno y el Q-CIG-FIN de 4 × 4 m de estos dibujos corresponden a la hipótesis previa.</div>
<div class="warn"><strong>Alcance preliminar:</strong> sectorización PCI/RSCIEI (RD 164/2025, incluido sector administrativo independiente &gt; 250 m² para SUP-08), retícula estructural de pilares, patio exterior de tráileres, oferta OEM de CUL-03, nómina industrial oficial en dimensionado-plantilla.md e ISO 16232:2018 en texto íntegro (catálogo ISO/UNE, vista previa &lt;= 10 % blanco y VDA 19.1 contrastados) pendientes de ingeniería de detalle. El residuo de empaquetado ({pct_res_I:.2f} % en I / {pct_res_U:.2f} % en U) no equivale a patio ni retícula estructural.</div>

<section class="kpis">
  <div class="kpi"><span>Parque base + reserva OP-95</span><strong>{prog["total_unidades_base"]} + 1 = {prog["superficie_produccion_base_m2"]:,.2f} / {prog["superficie_produccion_con_op95_m2"]:,.2f} m²</strong><span>{prog["recuento_aluminio_common"]} aluminio + {prog["recuento_ciguenal"]} cigüeñal base · OP-95 (42,25 m²) condicional</span></div>
  <div class="kpi"><span>Almacenes en fachada de muelles (3N PT / 2N ENT)</span><strong>{prog["superficie_almacenes_m2"]:,.2f} m²</strong><span>107,4×65,4 m + 57,9×51,8 m · paso directo 2,00 m sin troncal interpuesto</span></div>
  <div class="kpi"><span>Programa neto (PB / construido con SUP-08 3P)</span><strong>{prog["superficie_funcional_neta_total_m2"]:,.2f} / {prog["superficie_funcional_construida_total_m2"]:,.2f} m²</strong><span>PB {prog["superficie_funcional_neta_total_m2"]:,.2f} m² + P2/P3 1.440,00 m² · supera 12.000 m²</span></div>
  <div class="kpi"><span>Envolvente común I y U (PB / construida total)</span><strong>{I_lay["superficie_bruta_m2"]:,.2f} / {I_lay["superficie_construida_total_m2"]:,.2f} m²</strong><span>U: 195×150 m · I: 234×125 m (paridad bruta)</span></div>
  <div class="kpi"><span>Recorrido anual cuantificado (ida)</span><strong>U: {res_od["U_km_anuales_ida"]:,.2f} km · I: {res_od["I_km_anuales_ida"]:,.2f} km</strong><span>Δ U vs I: {res_od["diferencia_porcentual_U_vs_I"]:+.2f} % (ida y vuelta 2×: {res_od["U_km_anuales_ida_y_vuelta_2x"]:,.2f} vs {res_od["I_km_anuales_ida_y_vuelta_2x"]:,.2f} km)</span></div>
</section>

<div class="controls" aria-label="Selector de vista">
  <button class="btn view-btn" data-view="U" aria-pressed="true">U (195×150 m)</button>
  <button class="btn view-btn" data-view="both" aria-pressed="false">Comparar con la I</button>
  <button class="btn view-btn" data-view="I" aria-pressed="false">I, antecedente (234×125 m)</button>
</div>
<div class="controls" aria-label="Filtros de capa">
  <button class="btn layer-btn" data-layer="all" aria-pressed="true">Todas las capas</button>
  <button class="btn layer-btn" data-layer="aluminio" aria-pressed="false">Culatas y tapas</button>
  <button class="btn layer-btn" data-layer="acero" aria-pressed="false">Cigüeñales</button>
  <button class="btn layer-btn" data-layer="condicional" aria-pressed="false">Reserva de superacabado</button>
  <button class="btn layer-btn" data-layer="wip_cuarentena" aria-pressed="false">Acopios y cuarentenas</button>
  <button class="btn layer-btn" data-layer="residuos" aria-pressed="false">Residuos y salas técnicas</button>
  <button class="btn layer-btn" data-layer="peatones" aria-pressed="false">Peatones y servicios al personal</button>
  <button class="btn layer-btn" data-layer="cruces" aria-pressed="false">Cruces inevitables</button>
</div>

<div class="legend">
  <span><i class="sw" style="background:#d8eef6;border-color:#2b6f8a"></i>Culatas y tapas</span>
  <span><i class="sw" style="background:#fbe4d5;border-color:#a84c20"></i>Cigüeñales</span>
  <span><i class="sw" style="background:#fef2c0;border-color:#9c7000"></i>Reserva de superacabado</span>
  <span><i class="sw" style="background:#e5eaee;border-color:#4d6070"></i>Almacenes 3N/2N</span>
  <span><i class="sw" style="background:#eaeaf8;border-color:#505694"></i>Apoyos</span>
  <span><i class="sw" style="background:#f8e0e0;border-color:#a12f2f"></i>Residuos y salas técnicas</span>
  <span><i class="sw" style="background:#d4f0c8;border-color:#4f8d38"></i>Peatones (1,5 m)</span>
  <span><i class="sw" style="background:#b42318;border-color:#fff;border-radius:50%"></i>Cruces</span>
</div>

<p class="sub">Los puntos rojos señalan cruces. Pasa el cursor sobre una zona o un cruce para ver su nombre. <a href="#oficinas-y-servicios">Ver las plantas de oficinas y servicios</a>.</p>

<section class="grid-plans" id="plans">
  <article class="card" id="card-U"><h3>U · distribución a tener en cuenta · {U_lay["largo_m"]:.1f} × {U_lay["ancho_m"]:.1f} m (PB 29.250,00 m² · total 30.690,00 m², relación {U_lay["relacion_aspecto"]:.3f}:1 · OP-70↔OP-90: {U_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m)</h3>{svg_U}</article>
  <article class="card hidden" id="card-I"><h3>I · antecedente comparado · {I_lay["largo_m"]:.1f} × {I_lay["ancho_m"]:.1f} m (PB 29.250,00 m² · total 30.690,00 m², relación {I_lay["relacion_aspecto"]:.3f}:1 · OP-70↔OP-90: {I_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m)</h3>{svg_I}</article>
</section>

{render_planos_sociales(sup08)}
<p class="sub">Hipótesis previa de plantilla en 3 capas: <strong>{sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["hipotesis_base_diseno_puestos"]} directos/turno</strong> (sensibilidades {sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["sensibilidad_polivalente_sin_desplazamiento"]} y {sup08_cap["capa_1_produccion_directa_simulada_por_turno"]["sensibilidad_reserva_ciclo_H_RES_01"]}) + <strong>{sup08_cap["capa_2_indirectos_taller_por_turno_hipotesis"]["puestos_por_turno"]} indirectos taller/turno</strong> ({sup08_cap["capa_2_indirectos_taller_por_turno_hipotesis"]["total_planta_por_turno"]} planta/turno) + <strong>{sup08_cap["capa_3_oficinas_recepcion_p2_p3_jornada_diurna"]["puestos_fijos_y_uso"]} oficina/dirección/ADE en P2-P3</strong> y {escape(sup08_cap["capa_3_oficinas_recepcion_p2_p3_jornada_diurna"]["concurrencia_externa_visitas_auditorias_catering"])}; comedor <strong>84 plazas</strong> y cocina P &lt;= 20 kW (CTE DB-SI 1 Tabla 2.1, RD 164/2025 art. 4, CTE DB-SI 3, CTE DB-SUA 1/9 y RD 486/1997).</p>

<h2>Sensibilidad de almacenamiento por altura de estantería</h2>
<p class="sub">Elevar solo buffers WIP ahorra &lt;= 232 m²; reducir huella requiere elevar estanterías y/o entreplantas. <a href="https://www.youtube.com/watch?v=ZkQfKeqALyE" target="_blank" rel="noopener">Referencia visual ilustrativa no normativa</a> de transporte aéreo elevado, condicionada a UNE-EN 619:2022, UNE-EN ISO 14122-1/2/3:2017, RD 1215/1997 y RD 164/2025.</p>
<table><thead><tr><th>Caso</th><th>Niveles</th><th>ALM-PT</th><th>ALM-ENT</th><th>Suma almacenes</th><th>Nave aprox. PB</th><th>Construido incl. P2+P3</th></tr></thead>
<tbody>{rows_height}</tbody></table>

<h2>Contraste con techos de parcelas finalistas</h2>
{"<table><thead><tr><th>Candidatura</th><th>Parcela</th><th>Techo PB</th><th>Edificabilidad total</th><th>H máx.</th><th>Consecuencia</th></tr></thead><tbody>" + rows_parcelas + "</tbody></table>" if rows_parcelas else "<p class=\"sub\">Sin candidaturas activas cargadas tras la retirada de las parcelas previas; consultar la ficha de requisitos vigente en specs/especificacion-parcela.md.</p>"}

<h2>Catálogo de cruces inevitables y mitigaciones</h2>
<table><thead><tr><th>Cruce</th><th>Coordenadas</th><th>Flujos implicados</th><th>Tratamiento propuesto</th></tr></thead>
<tbody>{rows_cruces}</tbody></table>

<h2>Matriz comparativa de distancias Manhattan multipuerto y flujo anual</h2>
<p class="sub">Puertos ubicados en los centroides de frente de cada célula/sub-bahía; <strong>Q-S-TAP-CMM (15.174 viajes/año) y Q-S-TAP-EXT (1.012 viajes/año) representan cada una una cota superior sin agrupación en lote de traslado</strong>; W-03B mide distancia con frecuencia ND sin duplicar la masa bruta de W-03A.</p>
<table><thead><tr><th>ID</th><th>Origen → Destino</th><th>Unidad</th><th>Viajes/año</th><th>Dist. I</th><th>Dist. U</th><th>km/año I</th><th>km/año U</th></tr></thead>
<tbody>{rows_od}</tbody></table>

<h2>Variante de 45 centros dedicados en CUL-01 (U-45 a tener en cuenta · I-45 antecedente comparado · 8+19+18 sin mezcla de amarres)</h2>
<p class="sub">Los 45 módulos validados encajan dentro de la envolvente bruta de 29.250,00 m² PB / 30.690,00 m² construidos ({prog45["superficie_funcional_neta_total_m2"]:,.2f} m² netos funcionales en PB incluyendo 4 esperas ESP-CUL-* de 6×4 m y BASE-MAN-CUL de 24 m²; residuo {pct_res_I45:.2f} % en I-45 / {pct_res_U45:.2f} % en U-45). Tiempos de traslado mostrados a v = 1,5 m/s en retorno acoplado de cuna vacía sobre takt nominal de 66,9081 s/entrada (267,632 s cada 4 piezas; acopio local 8×8 m separado de la atención CNC).</p>
<section class="grid-plans both">
  <article class="card"><h3>U-45 · distribución a tener en cuenta · 195,0 × 150,0 m (8+19+18 dedicados · OP-70↔OP-90: {u45_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m · sep. Al/Fe: 5,0 m)</h3>{svg_U45}</article>
  <article class="card"><h3>I-45 · antecedente comparado · 234,0 × 125,0 m (8+19+18 dedicados · OP-70↔OP-90: {i45_lay["resumen_superficies"]["separacion_op70_op90_m"]:.2f} m · sep. Al/Fe: 5,0 m)</h3>{svg_I45}</article>
</section>
<table><thead><tr><th>Variante</th><th>Enlace</th><th>Dist. eje (acc/ida/ret)</th><th>Dist. borde-a-borde (acc/ida/ret)</th><th>Misión acoplada v=1,5 m/s (toma/ent/vuelta)</th></tr></thead>
<tbody>{rows_sol45}</tbody></table>

<script>
const plans=document.getElementById('plans'),cI=document.getElementById('card-I'),cU=document.getElementById('card-U');
document.querySelectorAll('.view-btn').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.view-btn').forEach(x=>x.setAttribute('aria-pressed','false'));
  b.setAttribute('aria-pressed','true');
  const v=b.dataset.view;
  plans.classList.toggle('both',v==='both');
  cI.classList.toggle('hidden',v==='U');
  cU.classList.toggle('hidden',v==='I');
}}));
document.querySelectorAll('.layer-btn').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.layer-btn').forEach(x=>x.setAttribute('aria-pressed','false'));
  b.setAttribute('aria-pressed','true');
  const l=b.dataset.layer;
  document.querySelectorAll('.map-item').forEach(el=>{{
    const ml=el.dataset.layer;
    const match=l==='all'||ml===l||(l==='peatones'&&ml==='personas');
    el.classList.toggle('dim-layer',!match);
  }});
}}));
</script>
</main>
</body>
</html>
"""
