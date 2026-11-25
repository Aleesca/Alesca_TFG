"""Dibuja variantes comerciales de I-50 y contrasta su continuidad determinista."""

from dataclasses import replace
from html import escape
from itertools import pairwise
from math import hypot, isclose

import almacen_datos as datos
import calcular_encaje_espacial_iu as iu
from calcular_almacenamiento_preliminar import disponer
from contrastar_continuidad_fabricacion import (
    BLOQUE, CATALOGO, CONTRASTE_PERSONAL, ENCAJE, INICIO_FALLO, INICIO_MEDIDA,
    TRAMOS, VELOCIDAD_REF_M_S, MotorConRecorridos, _configuracion, _flujo,
    _recuperacion, adaptar_fases, det, fallo_centro_culata, fines_de, leer_catalogo,
)
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simular_reparto_local_culata import extraer_geometria_local

ROOT = iu.ROOT
DESTINO = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
HTML = DESTINO.with_suffix(".html")
# El cribado conserva 4,2 m hasta conocer Ast, residual y el bastidor.
PASILLO_ALMACEN = 4.2
PASILLO_SENSIBILIDAD = 3.6
TORNO = (8.389, 6.5)
LAVADORA = (7.254, 6.78)


def trazar(base, programa, configuracion, niveles, pasillo=PASILLO_ALMACEN):
    """Mantiene el núcleo de I-50 y recoloca almacenes, tornos y lavado."""
    antiguos = {b["id"]: b for b in base["elementos"]}
    bloques = dict(antiguos)
    entrada = disponer(1251, 1, 3, pasillo, configuracion)
    terminado = disponer(1607, 3, niveles, pasillo, configuracion)

    def ajustar(identidad, *, x=None, y=None, w=None, h=None, uds=None, etiqueta=None):
        b = antiguos[identidad]
        bloques[identidad] = iu._block(
            identidad, b["categoria"],
            b["x_m"] if x is None else x, b["y_m"] if y is None else y,
            b["ancho_m"] if w is None else w, b["alto_m"] if h is None else h,
            b["acceso_requerido"], b["corriente"], b["canonical_id"],
            etiqueta or b["etiqueta"], b["unidades_subbloque"] if uds is None else uds,
        )

    def pasillo(identidad, x, y, w, h):
        bloques[identidad] = iu._block(identidad, "aisle", x, y, w, h, "none", "vehiculos")

    fondo_ent, ancho_ent = entrada["lados_m"]
    frente_entrada = antiguos["SUP-01-07-OP-IN"]["y_m"]
    ajustar("ALM-ENT", y=frente_entrada - fondo_ent, w=ancho_ent, h=fondo_ent, etiqueta="ALM-ENT (3N)")
    ancho_aisle = 5.0
    pasillo("BR-ENT-O", ancho_ent, 0, ancho_aisle, frente_entrada)
    pasillo("BR-ENT-S", ancho_ent + ancho_aisle, 0, antiguos["TRUNK-W-INT"]["x_m"] - ancho_ent - ancho_aisle, ancho_aisle)

    fondo_pt, ancho_pt = terminado["lados_m"]
    este = antiguos["ALM-PT"]["x_m"]
    largo = este + ancho_pt
    ajustar("ALM-PT", w=ancho_pt, h=fondo_pt, etiqueta=f"ALM-PT ({niveles}N)")
    muelle = antiguos["SUP-01-07-OP-OUT"]
    ajustar(muelle["id"], x=largo - muelle["ancho_m"], y=fondo_pt)
    inicio_ramal = fondo_pt + muelle["alto_m"]
    ajustar("TRUNK-E", y=inicio_ramal, w=ancho_pt)
    frente_lavado = inicio_ramal + antiguos["TRUNK-E"]["alto_m"]
    ancho_lavado, fondo_lavado = LAVADORA
    ajustar("CUL-03", x=este, y=frente_lavado, w=5 * ancho_lavado, h=fondo_lavado,
            uds=5, etiqueta="CUL-03 (5 reservas MWX600)")
    retorno = frente_lavado + fondo_lavado
    pasillo("BR-LAV-N", este, retorno, ancho_pt - 4.2, 4.2)
    pasillo("BR-LAV-E", largo - 4.2, frente_lavado, 4.2, fondo_lavado + 4.2)

    ajustar("TAP-01", h=24, uds=6, etiqueta="TAP-01 E1 (6 uds)")
    anterior = bloques.pop("OP-20")
    ancho_torno, fondo_torno = TORNO
    x = anterior["x_m"]
    for numero in (1, 2):
        identidad = f"OP-20-{numero}"
        bloques[identidad] = iu._block(
            identidad, "prod", x, anterior["y_m"], ancho_torno, fondo_torno,
            "any1", "acero", "OP-20", f"OP-20 torno {numero}", 1,
        )
        x += ancho_torno
    for identidad in ("OP-30-50", "OP-70", "WIP-CIG-2A", "OP-80", "WIP-CIG-2B", "OP-130", "OP-140", "Q-CIG-FIN"):
        x += 0.5
        ajustar(identidad, x=x)
        x += antiguos[identidad]["ancho_m"]

    layout = {
        **base,
        "id": f"I-50 comercial {niveles}N/3N",
        "nombre": f"Variante I-50 comercial de estudio, almacenes {niveles}N/3N",
        "largo_m": iu._r2(largo),
        "superficie_bruta_m2": iu._r2(largo * base["ancho_m"]),
        "relacion_aspecto": round(largo / base["ancho_m"], 3),
        "elementos": list(bloques.values()),
    }

    areas = {
        "ALM-ENT": entrada["superficie_m2"],
        "ALM-PT": terminado["superficie_m2"],
        "TAP-01": bloques["TAP-01"]["superficie_m2"],
        "CUL-03": bloques["CUL-03"]["superficie_m2"],
        "OP-20": sum(bloques[f"OP-20-{i}"]["superficie_m2"] for i in (1, 2)),
    }
    programa_ajustado = {
        **programa,
        "puestos_base": [
            {**p, "superficie_total_m2": areas.get(p["id"], p["superficie_total_m2"])}
            for p in programa["puestos_base"]
        ],
        "almacenes": [
            {**p, "superficie_m2": areas[p["id"]]} for p in programa["almacenes"]
        ],
    }
    resumen = iu.validate_layout(layout, programa_ajustado)
    layout["superficie_construida_total_m2"] = resumen["superficie_construida_total_m2"]
    al = [b for b in bloques.values() if b["corriente"] == "aluminio"]
    fe = [b for b in bloques.values() if b["corriente"] == "acero"]
    separacion = min(
        hypot(
            max(0, a["x_m"] - f["x_m"] - f["ancho_m"], f["x_m"] - a["x_m"] - a["ancho_m"]),
            max(0, a["y_m"] - f["y_m"] - f["alto_m"], f["y_m"] - a["y_m"] - a["alto_m"]),
        )
        for a in al for f in fe
    )
    if separacion < 5 - 1e-6:
        raise ValueError(f"Segregación Al/Fe insuficiente: {separacion} m")
    resumen["separacion_minima_bloques_al_fe_m"] = iu._r2(separacion)
    return layout, resumen, {"entrada": entrada, "terminado": terminado}


def medir(layout, referencia):
    """Mide recorridos de ida por el grafo y verifica los enlaces locales de culata."""
    red = iu.build_aisle_graph_and_distances(layout)
    distancia = red["distancia_fn"]
    medidas = {
        familia: [iu._r2(sum(distancia(a, b) for a, b in pairwise(tramo))) for tramo in tramos]
        for familia, tramos in TRAMOS.items()
    }
    local = extraer_geometria_local("I-50", encaje={
        "solucion_cul01_dedicado_50": {
            "layouts": {"I-50": layout},
            "analisis": referencia["analisis"],
        }
    })
    resumen = local["resumen_distancias_locales_m"]
    for paso, enlace, salida, entrada in (
        (1, "L1_BRUTO_A", "CUL-BRUTO_a_ESP-CUL-B-OUT", "ESP-CUL-A-IN_a_CUL-A"),
        (2, "L2_A_CIERRES", "CUL-A_a_ESP-CUL-A-OUT", "ESP-CUL-C-IN_a_CUL-CIERRES"),
    ):
        medidas["CUL"][paso] = iu._r2(
            resumen[salida]["borde_media_m"]
            + local["distancias_traspaso"][enlace]["borde_a_borde_m"]["ida"]
            + resumen[entrada]["borde_media_m"]
        )
    return medidas


def simular(medidas):
    """Evalúa el nuevo parque con el perfil de atención de referencia y retardo de viaje."""
    caso = det.construir_referencia()
    rutas, parque, grupos, dotacion, _ = _configuracion(caso)
    e1 = datos.load(ROOT / det.TAP, pointer="/comparativa_escenarios_TAP_01/1")
    ruta_tapa = list(rutas["TAP"])
    paso = ruta_tapa[1]
    recurso = paso.recurso
    suboperacion, = paso.suboperaciones
    if e1["escenario"] != 1 or suboperacion.id != "TAP-01":
        raise ValueError("Escenario E1 incompatible con TAP-01")
    ruta_tapa[1] = replace(paso, suboperaciones=(replace(suboperacion, proceso_s=e1["ciclo_s"]),))
    rutas["TAP"] = tuple(ruta_tapa)
    parque[recurso] = e1["centros_condicionados"]
    parque["torno_pistas_OP20"] = 2
    fases = adaptar_fases({**leer_catalogo(), "escenario_activo_tap01": "E1"}, rutas)
    intervalo = caso["intervalo_s"]
    piezas = det.ENTRADAS_CONTRASTE
    cortes = list(range(INICIO_MEDIDA, piezas + 1, BLOQUE))
    llegadas = [det.Llegadas(familia, piezas, intervalo) for familia in det.FAMILIAS]
    traslados = {}
    for familia, tramos in medidas.items():
        if len(tramos) != len(rutas[familia]) - 1 or not all(d > 0 for d in tramos):
            raise ValueError(f"Recorridos incompletos para {familia}")
        traslados.update(((familia, i), d / VELOCIDAD_REF_M_S) for i, d in enumerate(tramos, 1))

    def correr(retardos, fallo=None):
        resultado = MotorConRecorridos(
            rutas, parque, None, Politica(fallos=(fallo,) if fallo else ()),
            traslados=retardos, dotacion=dotacion, fases=fases,
            grupo_por_recurso=grupos, registrar_traza=False,
        ).correr(llegadas)
        if resultado.base.en_curso or resultado.base.terminadas != dict.fromkeys(det.FAMILIAS, piezas):
            raise RuntimeError("La corrida no cierra el balance de piezas")
        if resultado.fallos != int(fallo is not None) or not isclose(
            resultado.reparacion_s, fallo.reparacion_s if fallo else 0, abs_tol=1e-8
        ):
            raise RuntimeError("El fallo solicitado no se ejecutó íntegramente")
        return {f: fines_de(resultado.base.intervalos, f) for f in det.FAMILIAS}

    def flujo(fines):
        return {f: _flujo(fines[f], intervalo, cortes) for f in det.FAMILIAS}

    origen = INICIO_FALLO * intervalo
    duracion = fallo_centro_culata(caso).reparacion_s
    sin = correr({})
    nominal = correr(traslados)
    fallos = {}
    for familia, recurso in (("CIG", "torno_pistas_OP20"), ("CUL", "lavadora_culata")):
        fines = correr(traslados, FalloExplicito(recurso, 0, origen, duracion))
        fallos[familia] = {
            "recurso": recurso, "flujo": flujo(fines),
            "recuperacion": _recuperacion(
                nominal[familia], fines[familia], intervalo=intervalo, cortes=cortes,
                inicio_fallo=origen, fin_reparacion=origen + duracion,
            ),
        }
    return {
        "piezas_por_familia": piezas, "takt_s": intervalo, "cortes_entradas": cortes,
        "perfil_atencion": "dedicado_96", "dotacion": dotacion, "parque": parque,
        "tap01": "E1", "velocidad_m_s": VELOCIDAD_REF_M_S,
        "fallo_inicio_s": origen, "fallo_duracion_s": duracion,
        "nominal_sin_traslados": flujo(sin), "nominal_con_traslados": flujo(nominal),
        "fallos_con_traslados": fallos,
    }


def margen_ocupacion(layout, techos):
    """Resta la planta baja de la variante al techo de ocupación de cada parcela."""
    return {
        p["espacio_id"]: iu._r2(p["techo_ocupacion_pb_m2"] - layout["superficie_bruta_m2"])
        for p in techos
    }


def calcular():
    """Contrasta ocupación contra las dos parcelas y conserva ambas variantes de I-50."""
    canonical = iu.load_canonical_inputs()
    programa = iu._build_program_dedicado_50(iu.build_spatial_program(canonical))
    referencia = datos.load(ROOT / ENCAJE, pointer="/solucion_cul01_dedicado_50")
    almacenamiento = canonical["datos"]["data/emplazamiento/almacenamiento-preliminar.json"]["disposicion"]
    techos = iu.analyze_siting_and_height(canonical)["contraste_parcelas_finalistas"]
    base = referencia["layouts"]["I-50"]
    variantes = {}
    for niveles in (4, 5):
        layout, resumen, almacenes = trazar(base, programa, almacenamiento, niveles)
        medidas = medir(layout, referencia)
        variantes[f"{niveles}N/3N"] = {
            "layout": layout, "validacion_geometrica": resumen, "almacenes": almacenes,
            "distancias_por_paso_m": medidas, "simulacion": simular(medidas),
            "margen_ocupacion_m2": margen_ocupacion(layout, techos),
        }
    sensibilidad = {}
    for niveles in (4, 5):
        layout, _, _ = trazar(base, programa, almacenamiento, niveles, PASILLO_SENSIBILIDAD)
        sensibilidad[f"{niveles}N/3N"] = {
            "superficie_bruta_m2": layout["superficie_bruta_m2"],
            "largo_m": layout["largo_m"],
            "ancho_m": layout["ancho_m"],
            "margen_ocupacion_m2": margen_ocupacion(layout, techos),
        }
    fuentes = (
        ENCAJE, det.TAP, det.CUL, det.CIG, det.RECUENTO, CATALOGO, CONTRASTE_PERSONAL,
        "data/emplazamiento/almacenamiento-preliminar.json",
        "docs/inventario-equipos-comerciales.md",
        "scripts/calcular_encaje_comercial.py", "scripts/calcular_encaje_espacial_iu.py",
        "scripts/calcular_almacenamiento_preliminar.py", "scripts/contrastar_continuidad_fabricacion.py",
        "scripts/simular_reparto_local_culata.py",
    )
    return {
        "estado": "variantes_de_estudio_con_reservas_comerciales",
        "pasillo_interno_almacen_m": PASILLO_ALMACEN,
        "sensibilidad_pasillo_3_6_m": sensibilidad,
        "alcance": (
            "Reservas geométricas de catálogo en OP-20 y CUL-03 y módulos del parque funcional "
            "para el resto. El pasillo interior de almacén permanece en 4,2 m; la sensibilidad "
            "a 3,6 m no adopta ese ancho. Traslados de ida por pieza, con lotes de proceso y sin "
            "competencia de flota ni límite de capacidad de esperas. Sin espera de enfriamiento "
            "de OP-80. No acredita capacidad residual ni la recogida del bastidor a ras de suelo."
        ),
        "variantes": variantes,
        "fuentes_sha256": {ruta: datos.digest(ROOT / ruta) for ruta in fuentes},
    }


def render(resultado):
    """Presenta las variantes y sus recorridos en un plano a escala de estudio."""
    secciones = []
    for nombre, variante in resultado["variantes"].items():
        plano = variante["layout"]
        sim = variante["simulacion"]
        margenes = variante["margen_ocupacion_m2"]
        filas = "".join(
            f"<tr><th>{familia}</th><td>{sum(tramos):.2f} m</td>"
            f"<td>{sim['nominal_con_traslados'][familia]['salidas']}</td>"
            f"<td>{sim['nominal_con_traslados'][familia]['delta_wip']}</td></tr>"
            for familia, tramos in variante["distancias_por_paso_m"].items()
        )
        secciones.append(
            f"<section><h2>{escape(nombre)} · {plano['largo_m']:g} × {plano['ancho_m']:g} m</h2>"
            f"<p>{plano['superficie_bruta_m2']:,.2f} m² en planta baja. Margen de ocupación "
            f"PLATEA {margenes['ESP-ARA-01']:+,.2f} m² · PLAZA {margenes['ESP-ARA-03']:+,.2f} m².</p>"
            f"{iu._svg_for_layout(plano)}"
            "<table><thead><tr><th>Familia</th><th>Recorrido de ida</th>"
            f"<th>Salidas nominales</th><th>Variación WIP</th></tr></thead><tbody>{filas}</tbody></table></section>"
        )
    return (
        '<!doctype html><html lang="es"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Encaje comercial de estudio</title><style>'
        'body{font:16px system-ui,sans-serif;margin:24px auto;padding:0 16px;max-width:1100px;color:#18252c}'
        'svg{width:100%;height:auto}table{border-collapse:collapse}th,td{border:1px solid #bac6cb;padding:.4rem .7rem}'
        'section{margin:2rem 0}</style><main><h1>Encaje comercial de estudio · I-50</h1>'
        '<p>50 centros de culata, 6 de tapa con ATC, 2 tornos y 5 lavadoras de culata.</p>'
        f"<p>{escape(resultado['alcance'])}</p>{''.join(secciones)}</main></html>\n"
    )


def main():
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    HTML.write_text(render(resultado), encoding="utf-8")
    for nombre, variante in resultado["variantes"].items():
        print(nombre, variante["layout"]["superficie_bruta_m2"], variante["margen_ocupacion_m2"])


if __name__ == "__main__":
    main()
