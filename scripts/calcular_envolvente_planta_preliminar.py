"""Suma reservas conceptuales por función sin convertirlas en aptitud acreditada."""

import argparse
import hashlib
import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]


def buscar_fila_almacen(almacenamiento, entregas, bloque, niveles, pasillo):
    """Localiza una disposición exacta, sin adoptar una menor para una parcela."""
    for fila in almacenamiento["resultados"]:
        if (
            fila["entregas"] == entregas
            and fila["bloque"] == bloque
            and fila["niveles_incluido_suelo"] == niveles
            and math.isclose(fila["pasillo_m"], pasillo, abs_tol=1e-6)
        ):
            return fila
    raise ValueError("No se encontró el bloque común de almacén")


def buscar_stock_entrada_y_vacios(almacenamiento, referencia, entregas=None):
    """Selecciona política y disposición autorizadas sin reutilizar el antiguo950."""
    entregas = entregas or referencia["entregas"]
    candidates = [
        row
        for row in almacenamiento["politica_entrada_y_retornables"]["sensibilidades"]
        if row["entregas"] == entregas
        and row["cobertura_jornadas"] == referencia["cobertura_jornadas"]
    ]
    if len(candidates) != 1:
        raise ValueError("Stock de entrada/vacíos no unívoco para la política común")
    row = candidates[0]
    variants = [
        variant
        for variant in row["disposiciones_entrada_y_vacios"]
        if variant["niveles_incluido_suelo"] == referencia["niveles_incluido_suelo"]
        and math.isclose(variant["pasillo_m"], referencia["pasillo_m"])
    ]
    if len(variants) != 1:
        raise ValueError("Disposición de stock de entrada/vacíos no unívoca")
    selected = variants[0]
    return {
        "entregas": entregas,
        "cobertura_jornadas": row["cobertura_jornadas"],
        "niveles_incluido_suelo": selected["niveles_incluido_suelo"],
        "pasillo_m": selected["pasillo_m"],
        **selected["bloque_con_pasillos_compartidos"],
        "corrientes_segregadas_por_posicion": selected[
            "corrientes_segregadas_por_posicion"
        ],
        "limite_segregacion": selected["limite_segregacion"],
    }


def intervalo(elementos):
    """Valida cada reserva funcional y suma ambos escenarios de estudio."""
    if not elementos:
        raise ValueError("Se requiere un desglose funcional")
    for b in elementos:
        lo, hi = b["superficie_minima_m2"], b["superficie_estandar_m2"]
        if (
            any(
                isinstance(v, bool)
                or not isinstance(v, (int, float))
                or not math.isfinite(v)
                for v in (lo, hi)
            )
            or not 0 < lo <= hi
        ):
            raise ValueError("Reserva funcional inválida")
    return [
        round(sum(b[k] for b in elementos), 2)
        for k in ("superficie_minima_m2", "superficie_estandar_m2")
    ]


def plantilla_distribucion(fila, configuracion):
    """Acota reservas funcionales, contención y conexiones sin dimensionar equipos."""
    ancho_almacen, fondo_almacen = fila["lados_m"]
    pasillo = configuracion["pasillo_troncal_m"]
    fondo_banda = max(fondo_almacen, 60.0)
    derecha = ancho_almacen + pasillo
    ancho = derecha + 24.0
    norte = fondo_banda + pasillo
    fondo = norte + 34.0
    bloques = [
        ("ALMACEN", "almacen", 0, 0, ancho_almacen, fondo_almacen),
        ("PROD-CUL", "funcion", derecha, 0, 24, 30),
        ("PROD-CIG", "funcion", 0, norte, 44, 25),
        ("SUP-01-07", "funcion", 44, norte, 38, 25),
        ("SUP-03", "funcion", derecha + 14, fondo_banda - 18, 10, 18),
        ("SUP-04", "funcion", derecha, norte, 13, 20),
        ("SUP-05-06", "funcion", derecha, 30, 14, 30),
        ("SUP-08", "funcion", derecha, norte + 20, 20, 14),
        ("SUP-02-WIP", "wip", derecha + 13, norte, 10, 10),
        ("CIRC-FRONTAL", "circulacion", 0, fondo_banda, ancho, pasillo),
        ("CIRC-LATERAL", "circulacion", ancho_almacen, 0, pasillo, fondo_banda),
        ("CIRC-AUXILIARES", "circulacion", ancho_almacen, norte, pasillo, 34),
    ]
    rectangulos = [
        {
            "id": nombre,
            "tipo": tipo,
            "origen_m": [round(x, 3), round(y, 3)],
            "dimensiones_m": [round(w, 3), round(h, 3)],
            "superficie_m2": round(w * h, 2),
        }
        for nombre, tipo, x, y, w, h in bloques
    ]

    def lados(r):
        x, y = r["origen_m"]
        w, h = r["dimensiones_m"]
        return x, y, x + w, y + h

    for r in rectangulos:
        x, y, x2, y2 = lados(r)
        if min(x, y) < -1e-6 or x2 > ancho + 1e-6 or y2 > fondo + 1e-6:
            raise ValueError("Bloque fuera de la caja interior de estudio")
    for i, r in enumerate(rectangulos):
        x, y, x2, y2 = lados(r)
        for otro in rectangulos[i + 1 :]:
            a, b, a2, b2 = lados(otro)
            if min(x2, a2) - max(x, a) > 1e-6 and min(y2, b2) - max(y, b) > 1e-6:
                raise ValueError("Solape de reservas en la plantilla")

    def adyacentes(a, b):
        x, y, x2, y2 = lados(a)
        u, v, u2, v2 = lados(b)
        return (
            (math.isclose(x2, u) or math.isclose(u2, x))
            and min(y2, v2) - max(y, v) > 1e-6
        ) or (
            (math.isclose(y2, v) or math.isclose(v2, y))
            and min(x2, u2) - max(x, u) > 1e-6
        )

    circulacion = [r for r in rectangulos if r["tipo"] == "circulacion"]
    conexiones = {
        r["id"]: [c["id"] for c in circulacion if adyacentes(r, c)]
        for r in rectangulos
        if r["tipo"] != "circulacion"
    }
    if not all(conexiones.values()):
        raise ValueError("Una función no accede a circulación común")
    vistos = {circulacion[0]["id"]}
    while True:
        nuevos = {
            c["id"]
            for c in circulacion
            if any(adyacentes(c, otro) for otro in circulacion if otro["id"] in vistos)
        }
        if nuevos <= vistos:
            break
        vistos |= nuevos
    if len(vistos) != len(circulacion):
        raise ValueError("Circulación común desconectada")
    area = round(ancho * fondo, 2)
    ocupada = round(sum(r["superficie_m2"] for r in rectangulos), 2)
    area_circulacion = round(sum(r["superficie_m2"] for r in circulacion), 2)
    return {
        "niveles_incluido_suelo": fila["niveles_incluido_suelo"],
        "caja_interior_m": [round(ancho, 3), round(fondo, 3)],
        "caja_interior_superficie_m2": area,
        "rectangulos": rectangulos,
        "conexiones_a_circulacion": conexiones,
        "contenidos_sin_solape_y_circulacion_conectada": True,
        "superficie_circulacion_troncal_m2": area_circulacion,
        "superficie_SUP_02_con_WIP_m2": round(area_circulacion + 100, 2),
        "superficie_funciones_y_circulacion_m2": ocupada,
        "superficie_interior_no_asignada_m2": round(area - ocupada, 2),
        "capacidad_productiva_y_maniobras_validadas": False,
    }


def evaluar_escenario_almacen(
    almacen_fila,
    suma_min_a,
    suma_est_a,
    techos_parcelas,
    req_exterior,
    stock_entrada=None,
):
    """Contrasta condiciones escalares necesarias, sin deducir encaje geométrico."""
    sup = almacen_fila["superficie_m2"]
    nave = [round(sup + a, 2) for a in (suma_min_a, suma_est_a)]
    exterior = intervalo(req_exterior["zonas_exteriores"])
    suma = [round(n + e, 2) for n, e in zip(nave, exterior, strict=True)]
    contraste = []
    for p in techos_parcelas:
        limites = [
            p.get(k)
            for k in ("techo_ocupacion_planta_baja_m2", "techo_edificable_total_m2")
        ]
        techo = min(limites) if all(v is not None for v in limites) else None
        margen = [round(techo - a, 2) for a in nave] if techo is not None else None
        contraste.append(
            {
                "espacio_id": p["espacio_id"],
                "nombre": p["nombre"],
                "superficie_parcela_m2": p["superficie_parcela_m2"],
                "base_superficie": p.get(
                    "base_superficie", "ver registro de identidades"
                ),
                "techo_efectivo_planta_baja_m2": techo,
                "margen_techo_frente_subtotal_conocido_m2": margen,
                "cubre_subtotal_conocido_compacto": None
                if techo is None
                else techo >= nave[0] and p["superficie_parcela_m2"] >= suma[0],
                "cubre_subtotal_conocido_holgado": None
                if techo is None
                else techo >= nave[1] and p["superficie_parcela_m2"] >= suma[1],
                "supera_comprobacion_escalar_escenario_compacto": None,
                "supera_comprobacion_escalar_escenario_holgado": None,
                "base_techo": p["base_techo"],
                "admisibilidad": "inconcluso",
                "limite": "Subtotal conocido: falta operación de recepción/expedición. Superarlo no acredita cobertura del programa total, forma, retranqueos, exteriores, maniobras ni crecimiento.",
            }
        )
    return {
        "entregas": almacen_fila["entregas"],
        "bloque_almacen": almacen_fila["bloque"],
        "niveles_incluido_suelo": almacen_fila["niveles_incluido_suelo"],
        "pasillo_m": almacen_fila["pasillo_m"],
        "bastidores_por_familia": almacen_fila["bastidores_por_familia"],
        "superficie_almacen_m2": sup,
        "lados_almacen_m": almacen_fila["lados_m"],
        "superficie_A_intervalo_m2": [suma_min_a, suma_est_a],
        "subtotal_cubierto_conocido_intervalo_m2": nave,
        "superficie_planta_total_intervalo_m2": None,
        "superficie_exterior_camiones_intervalo_m2": exterior,
        "subtotal_conocido_y_exterior_intervalo_m2": suma,
        "suma_aritmetica_cubierto_y_exterior_m2": None,
        "stock_entrada_y_vacios": stock_entrada,
        "programa_interior_completo": False,
        "operacion_recepcion_expedicion_m2": None,
        "ampliacion_remanente_programa_vigente_m2": None,
        "contraste_parcelas": contraste,
    }


def calcular(config, almacenamiento):
    """Aplica el mismo programa conceptual a todas las candidaturas inventariadas."""
    a = intervalo(config["bloques_funcionales_A"])
    exterior = config["requerimiento_exterior_maniobra_camiones"]
    e = intervalo(exterior["zonas_exteriores"])
    if e != [
        exterior["superficie_exterior_minima_m2"],
        exterior["superficie_exterior_estandar_con_duotrailer_m2"],
    ]:
        raise ValueError("Los subtotales exteriores no coinciden con su desglose")
    ref = config["bloque_almacen_referencia"]
    fila = buscar_fila_almacen(
        almacenamiento,
        ref["entregas"],
        ref["bloque"],
        ref["niveles_incluido_suelo"],
        ref["pasillo_m"],
    )
    if not math.isclose(fila["superficie_m2"], ref["superficie_m2"], abs_tol=0.01):
        raise ValueError("La superficie de almacén no coincide con el cálculo vigente")
    stock_ref = buscar_stock_entrada_y_vacios(
        almacenamiento, config["bloque_entrada_y_vacios_referencia"]
    )
    stock_block = next(
        b for b in config["bloques_funcionales_A"] if b["id"] == "SUP-01-07"
    )
    if not all(
        math.isclose(stock_ref["superficie_m2"], stock_block[key], abs_tol=0.01)
        for key in ("superficie_minima_m2", "superficie_estandar_m2")
    ) or not math.isclose(
        stock_ref["superficie_m2"],
        config["bloque_entrada_y_vacios_referencia"]["superficie_m2"],
        abs_tol=0.01,
    ):
        raise ValueError(
            "Stock de entrada/vacíos desfasado respecto de la disposición calculada"
        )
    if sorted(stock_ref["lados_m"]) != sorted(
        config["bloque_entrada_y_vacios_referencia"]["lados_m"]
    ):
        raise ValueError("Dimensiones de stock de entrada/vacíos desfasadas")

    def contrastar(almacen_fila, stock):
        known = [
            round(value - stock_ref["superficie_m2"] + stock["superficie_m2"], 2)
            for value in a
        ]
        return evaluar_escenario_almacen(
            almacen_fila, *known, techos, exterior, stock_entrada=stock
        )

    techos = config["techos_parcelas_para_contraste"]
    if len({p["espacio_id"] for p in techos}) != len(techos):
        raise ValueError("Candidatura duplicada en el contraste")
    sens = buscar_fila_almacen(
        almacenamiento,
        "ENTREGAS_INTERRUMPIDAS",
        ref["bloque"],
        ref["niveles_incluido_suelo"],
        ref["pasillo_m"],
    )
    sensibilidad_niveles = []
    for niveles in sorted(
        {
            r["niveles_incluido_suelo"]
            for r in almacenamiento["resultados"]
            if r["entregas"] == ref["entregas"]
            and r["bloque"] == ref["bloque"]
            and math.isclose(r["pasillo_m"], ref["pasillo_m"], abs_tol=1e-6)
        }
    ):
        variante = buscar_fila_almacen(
            almacenamiento,
            ref["entregas"],
            ref["bloque"],
            niveles,
            ref["pasillo_m"],
        )
        sensibilidad_niveles.append(
            {
                **contrastar(variante, stock_ref),
                "incremento_almacen_sobre_referencia_m2": round(
                    variante["superficie_m2"] - fila["superficie_m2"], 2
                ),
                "interpretacion": "Se modifica solo el almacén de producto final; entrada/vacíos conserva dos niveles. La operación de recepción/expedición sigueND. El incremento consume programa inicial antes de conservar crecimiento; no hereda distribución geométrica.",
            }
        )
    antecedente = config["programa_antecedente_distribuido"]
    plantillas = [
        plantilla_distribucion(
            buscar_fila_almacen(
                almacenamiento, ref["entregas"], ref["bloque"], nivel, ref["pasillo_m"]
            ),
            antecedente["plantilla_distribucion"],
        )
        for nivel in config["plantilla_distribucion"]["niveles_de_estudio"]
    ]
    plantilla_base = next(
        p
        for p in plantillas
        if p["niveles_incluido_suelo"] == ref["niveles_incluido_suelo"]
    )
    sup02 = next(r for r in antecedente["bloques_funcionales_A"] if r["id"] == "SUP-02")
    if not math.isclose(
        sup02["superficie_estandar_m2"],
        plantilla_base["superficie_SUP_02_con_WIP_m2"],
        abs_tol=0.01,
    ):
        raise ValueError("SUP-02 no coincide con la circulación y WIP de la plantilla")
    for template in plantillas:
        template["programa_vigente_representado"] = False
        template["ampliacion_remanente_programa_vigente_m2"] = None
    stock_sensitivity = []
    for row in almacenamiento["politica_entrada_y_retornables"]["sensibilidades"]:
        if row["entregas"] != ref["entregas"]:
            continue
        for variant in row["disposiciones_entrada_y_vacios"]:
            selector = {
                **config["bloque_entrada_y_vacios_referencia"],
                "cobertura_jornadas": row["cobertura_jornadas"],
                "niveles_incluido_suelo": variant["niveles_incluido_suelo"],
            }
            stock = buscar_stock_entrada_y_vacios(almacenamiento, selector)
            stock_sensitivity.append(contrastar(fila, stock))
    previous_stock = next(
        b for b in antecedente["bloques_funcionales_A"] if b["id"] == "SUP-01-07"
    )
    return {
        "fase": config["fase"],
        "escenario_produccion": config["escenario_produccion"],
        "estado": config["estado"],
        "fecha_consulta": config["fecha_consulta"],
        "alcance": config["alcance"],
        "programa_comun": config["programa_comun"],
        "fundamento_metodologico": config["fundamento_metodologico"],
        "requerimiento_exterior_maniobra_camiones": exterior,
        "resumen_bloques_A": {
            "num_bloques": len(config["bloques_funcionales_A"]),
            "intervalo_A_m2": a,
            "desglose_bloques": config["bloques_funcionales_A"],
            "alcance": "Subtotal de funciones cuantificadas; operación de recepción/expedición fuera de la suma, no cero.",
        },
        "resumen_espacio_exterior_camiones": {
            "num_zonas_exteriores": len(exterior["zonas_exteriores"]),
            "intervalo_E_camiones_m2": e,
            "desglose_zonas_exteriores": exterior["zonas_exteriores"],
        },
        "escenario_referencia_entregas_continuadas": contrastar(fila, stock_ref),
        "sensibilidad_entregas_interrumpidas": contrastar(
            sens,
            buscar_stock_entrada_y_vacios(
                almacenamiento,
                config["bloque_entrada_y_vacios_referencia"],
                "ENTREGAS_INTERRUMPIDAS",
            ),
        ),
        "sensibilidad_niveles_misma_politica": sensibilidad_niveles,
        "sensibilidad_stock_entrada_y_vacios": stock_sensitivity,
        "operacion_recepcion_expedicion": config["operacion_recepcion_expedicion"],
        "programa_antecedente_distribuido": antecedente,
        "diagnostico_programa_vigente": {
            "programa_interior_completo": False,
            "superficie_interior_total_m2": None,
            "programa_vigente_distribuido": False,
            "ampliacion_remanente_programa_vigente_m2": None,
            "incremento_minimo_sobre_antiguo_holgado_m2": round(
                stock_ref["superficie_m2"] - previous_stock["superficie_estandar_m2"], 2
            ),
            "limite": "Las naves y reservas de ampliación anteriores tienen geometría de antecedente, pero carecen de distribución del stock vigente. Hay que cuantificar operación de recepción/expedición y revisar nave, exteriores y crecimiento; el subtotal conocido no acredita cobertura completa ni permite conservar reserva futura.",
        },
        "plantillas_distribucion": {
            **config["plantilla_distribucion"],
            "variantes": plantillas,
            "interpretacion": "Antecedentes con recepción/stock de950m²; solo se auditan sus contornos y conexiones. No contienen el stock2085,72m² ni la operación pendiente, no representan el programa vigente y no acreditan reserva remanente.",
        },
        "sintesis_cribado": {
            "emplazamiento_elegido": None,
            "alcance": "Este contraste escalar no elige ubicación. La elección académica está en seleccion.json y balance-criterios.json.",
            "minimo_industrial_acreditado_m2": None,
            "conclusion_operativa": "Reservas conceptuales comunes; sin rango óptimo de parcela ni límite superior. Contrastar programa, forma, envolvente, exteriores y accesos. La comparación académica conserva las condiciones pendientes; los valores compactos/holgados no son mínimos industriales acreditados.",
        },
    }


def main():
    """Guarda los escenarios de envolvente de planta."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    config = _datos_sqlite.load(args.entrada)
    almacen_path = ROOT / config["entradas_vinculadas"]["almacenamiento_preliminar"]
    resultado = calcular(config, _datos_sqlite.load(almacen_path))
    paths = [args.entrada, almacen_path]
    resultado["trazabilidad"] = {
        "sha256_entradas": {
            p.resolve().relative_to(ROOT).as_posix(): hashlib.sha256(
                _datos_sqlite.read_bytes(p)
            ).hexdigest()
            for p in paths
        },
        "sha256_codigo": hashlib.sha256(
            _datos_sqlite.read_bytes(Path(__file__))
        ).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        args.salida,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print(
        "Escenarios conceptuales recalculados; contraste escalar sin elección automática."
    )


if __name__ == "__main__":
    main()
