"""Balance de quince criterios de puntuación directa con incertidumbre conservada."""

import hashlib
import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = "data/emplazamiento/criterios-usuario.json"
MATRIX = "data/emplazamiento/comparacion-criterios.json"
PRICES = "data/emplazamiento/precios-suelo.json"
SELECTION = "data/emplazamiento/seleccion.json"
CONCEPTS = "data/emplazamiento/resultados/encajes-finalistas.json"
ACADEMIC_MODE = "seleccion_academica_con_condiciones"
STRICT_MODE = "admisibilidad_previa_estricta"
DIRECT_METHOD = "ponderacion_directa"
MAX_WIDTH = 3.0


def direct_weights(criteria):
    """Normaliza las prioridades directas publicadas para las rúbricas vigentes."""
    priorities = {r["nombre"]: r["prioridad_original"] for r in criteria["criterios"]}
    if (
        len(priorities) != 15
        or len(criteria["criterios"]) != 15
        or any(
            isinstance(value, bool) or not math.isfinite(value) or value <= 0
            for value in priorities.values()
        )
    ):
        raise ValueError("Se requieren quince prioridades directas positivas")
    total = sum(priorities.values())
    return {name: value / total for name, value in priorities.items()}


def score_resolution(rows):
    """Comprueba la amplitud de la nota global sobre la escala de 100 puntos."""
    widths = {}
    for row in rows:
        lower, upper = row["intervalo_balance_0_100"]
        widths[row["espacio_id"]] = upper - lower
    return {
        "amplitud_maxima_admitida_puntos": MAX_WIDTH,
        "amplitud_por_candidatura_puntos": widths,
        "candidaturas_pendientes": [
            site for site, width in widths.items() if width > MAX_WIDTH + 1e-9
        ],
    }


def bounds(value):
    """Trata una nota ausente como rango de posibilidades, nunca como cero conocido."""
    if value is None:
        return [0, 100]
    pair = value if isinstance(value, list) else [value, value]
    if (
        len(pair) != 2
        or any(
            isinstance(v, bool)
            or not isinstance(v, (int, float))
            or not math.isfinite(v)
            or not 0 <= v <= 100
            for v in pair
        )
        or pair[0] > pair[1]
    ):
        raise ValueError("Nota o intervalo fuera de 0-100")
    return pair


def evaluate(criteria, matrix):
    """Suma cotas con todos los pesos y distingue balance de notas de aptitud fisica."""
    mode = matrix.get("modo", STRICT_MODE)
    if mode not in {STRICT_MODE, ACADEMIC_MODE}:
        raise ValueError("Modo de comparación desconocido")
    academic = mode == ACADEMIC_MODE
    weights = {r["nombre"]: r["peso"] for r in criteria["criterios"]}
    if (
        len(weights) != 15
        or len(criteria["criterios"]) != 15
        or not math.isclose(sum(weights.values()), 1, abs_tol=1e-9)
    ):
        raise ValueError("Se requieren quince criterios y pesos normalizados")
    if any(not math.isfinite(w) or w <= 0 for w in weights.values()):
        raise ValueError("Pesos positivos finitos requeridos")
    parcels = matrix["parcelas"]
    if len({r["espacio_id"] for r in parcels}) != len(parcels):
        raise ValueError("Inmueble duplicado")
    rows = []
    pending = []
    widths = {name: [] for name in weights}
    for parcel in parcels:
        aptitude = parcel["aptitud_fisica_y_legal"]
        requirements = aptitude.get("requisitos", {})
        if set(requirements) != {f"A-{i:02}" for i in range(1, 8)}:
            raise ValueError(
                "Se requieren las siete comprobaciones previas A-01 a A-07"
            )
        states = [item["estado"] for item in requirements.values()]
        if any(state not in {"cumple", "inconcluso", "incumple"} for state in states):
            raise ValueError("Estado de admisibilidad desconocido")
        if "incumple" in states:
            raise ValueError(
                "Una candidatura incompatible debe retirarse antes de puntuar"
            )
        if any(
            not item.get("evidencia")
            for item in requirements.values()
            if item["estado"] == "cumple"
        ):
            raise ValueError("Un cumplimiento requiere evidencia")
        if "inconcluso" in states:
            pending.append(
                {
                    "espacio_id": parcel["espacio_id"],
                    "requisitos_pendientes": [
                        name
                        for name, item in requirements.items()
                        if item["estado"] == "inconcluso"
                    ],
                }
            )
            if not academic:
                continue
        entries = {r["criterio"]: r for r in parcel["evaluaciones"]}
        if len(entries) != len(parcel["evaluaciones"]) or set(entries) - set(weights):
            raise ValueError("Evaluaciones duplicadas o criterio ajeno")
        detail = []
        for name, weight in weights.items():
            entry = entries.get(name)
            if entry is not None and not math.isclose(
                entry["peso"], weight, abs_tol=1e-9
            ):
                raise ValueError("Peso de evaluacion distinto de la prioridad vigente")
            lo, hi = bounds(entry["nota_o_intervalo"] if entry else None)
            widths[name].append(weight * (hi - lo))
            detail.append(
                {
                    "criterio": name,
                    "peso": weight,
                    "nota_o_intervalo": [lo, hi],
                    "aportacion_puntos": [weight * lo, weight * hi],
                    "estado": entry["estado"]
                    if entry
                    else "sin_evaluacion_documentada",
                }
            )
        rows.append(
            {
                "espacio_id": parcel["espacio_id"],
                "intervalo_balance_0_100": [
                    sum(r["aportacion_puntos"][0] for r in detail),
                    sum(r["aportacion_puntos"][1] for r in detail),
                ],
                "peso_con_nota_puntual": sum(
                    r["peso"]
                    for r in detail
                    if r["nota_o_intervalo"][0] == r["nota_o_intervalo"][1]
                ),
                "detalle": detail,
                "aptitud": "inconcluso" if "inconcluso" in states else "cumple",
                "condiciones_pendientes": {
                    name: item
                    for name, item in requirements.items()
                    if item["estado"] == "inconcluso"
                },
            }
        )
    separated = (
        [
            row["espacio_id"]
            for row in rows
            if all(
                row["intervalo_balance_0_100"][0] > other["intervalo_balance_0_100"][1]
                for other in rows
                if other is not row
            )
        ]
        if len(rows) > 1
        else []
    )
    return {
        "estado": "balance_por_intervalos_sin_eleccion_definitiva",
        "modo": mode,
        "alcance": "Comparación académica condicionada; requisitos pendientes sin aptitud real acreditada."
        if academic
        else "Comparación limitada a candidaturas con admisibilidad preliminar resuelta.",
        "criterios": 15,
        "regla": "Cotas de la suma ponderada con los quince pesos intactos; no hay renormalizacion ni punto medio imputado. Los intervalos son posibilidades analiticas, no intervalos de confianza estadisticos.",
        "parcelas": rows,
        "pendientes_de_admisibilidad": pending,
        "alternativas_cuya_cota_inferior_supera_todas_las_superiores": separated,
        "prioridad_para_reducir_incertidumbre": sorted(
            [
                {
                    "criterio": name,
                    "anchura_maxima_aportacion_puntos": max(values),
                    "anchura_media_aportacion_puntos": sum(values) / len(values),
                }
                for name, values in widths.items()
                if values
            ],
            key=lambda r: r["anchura_media_aportacion_puntos"],
            reverse=True,
        ),
        "emplazamiento_elegido": None,
        "limite": "Una cota inferior alta no es una clasificacion ni una recomendacion. Las rubricas son convenciones propuestas y las fuentes tienen condiciones de vigencia. Un resultado de notas no compensa incompatibilidad fisica o legal. La aptitud y la sensibilidad de las propias escalas requieren contraste antes de elegir.",
    }


def reference_price(parcel):
    """Prefiere oferta y admite medias industriales expresamente adoptadas."""
    current = parcel.get("contraste_2026_10_21", {})
    unit = current.get("precio_unitario_base_eur_m2")
    if unit is None:
        unit = parcel.get("precio_por_m2_publicado_eur")
    if unit is None and parcel.get("precio_base_publicado_eur") is not None:
        unit = parcel.get("precio_medio_derivado_eur_m2")
    if unit is not None:
        result = {
            "eur_m2": unit,
            "tipo": "oferta_publicada_no_adjudicacion",
            "ambito": parcel.get("parcela"),
            "fuentes": [
                current
                or parcel.get("fuente_precio")
                or parcel.get("fuente_precio_y_estado")
                or {}
            ],
        }
    else:
        result = None
        for field, kind in (
            ("referencia_poligono_iaf", "media_poligono_industrial"),
            ("referencia_provincial_industrial", "media_provincial_industrial"),
        ):
            ref = parcel.get(field, {})
            if not ref.get("usar_para_evaluacion", False):
                continue
            if ref.get("uso") != "industrial" or not ref.get("fuentes"):
                raise ValueError("La media adoptada requiere uso industrial y fuente")
            year = str(ref.get("fecha_dato", ""))[:4]
            if not year.isdigit() or int(year) < 2023:
                raise ValueError(
                    "La referencia industrial requiere datos de 2023 en adelante"
                )
            if ref.get("tipo_media") == "muestra":
                kind = "media_muestra_provincial_industrial"
            result = {
                "eur_m2": ref.get(
                    "precio_medio_eur_m2", ref.get("precio_medio_venta_poligono_eur_m2")
                ),
                "tipo": kind,
                "ambito": ref["ambito"],
                "fuentes": ref["fuentes"],
                "fecha_dato": ref.get("fecha_dato"),
                "metodo": ref.get("metodo"),
                "tratamiento_fiscal": ref.get("tratamiento_fiscal"),
                "limite": ref.get("condicion"),
            }
            break
    if result is not None and (
        isinstance(result["eur_m2"], bool)
        or not isinstance(result["eur_m2"], (int, float))
        or not math.isfinite(result["eur_m2"])
        or result["eur_m2"] <= 0
    ):
        raise ValueError("Precio de suelo positivo finito requerido")
    return result


def price_score(unit):
    """Aplica las anclas de suelo sin ajustar la escala a las alternativas."""
    if (
        isinstance(unit, bool)
        or not isinstance(unit, (int, float))
        or not math.isfinite(unit)
        or unit <= 0
    ):
        raise ValueError("Precio de suelo positivo finito requerido")
    return next(
        (
            score
            for limit, score in ((25, 100), (50, 75), (100, 50), (150, 25))
            if unit <= limit
        ),
        0,
    )


def acquisition_contrast(prices):
    """Distingue importe ofertado de referencia calculada con medias industriales."""
    rows = []
    for parcel in prices["inmuebles"]:
        current = parcel.get("contraste_2026_10_21", {})
        total = current.get(
            "importe_base_publicado_eur", parcel.get("precio_base_publicado_eur")
        )
        reference = reference_price(parcel)
        proxy = reference is not None and reference["tipo"].startswith("media_")
        area = parcel.get("superficie_comercial_publicada_m2")
        area_basis = "ficha_comercial_del_lote"
        if area is None:
            area = parcel.get("superficie_adoptada_catastro_m2")
            area_basis = "superficie_catastral_adoptada"
        rows.append(
            {
                "espacio_id": parcel["espacio_id"],
                "precio_unitario_base_eur_m2": reference["eur_m2"]
                if reference and not proxy
                else None,
                "referencia_precio_evaluacion": reference,
                "desembolso_base_sin_iva_eur": total,
                "importe_referencia_estimado_eur": round(area * reference["eur_m2"], 2)
                if proxy and area is not None
                else None,
                "superficie_base_estimacion_m2": area if proxy else None,
                "base_superficie_estimacion": area_basis if proxy else None,
                "coste_formalizacion_particion_eur": parcel.get(
                    "coste_formalizacion_particion_eur"
                ),
                "responsable_coste_formalizacion": parcel.get(
                    "responsable_coste_formalizacion"
                ),
                "condicion_transmision": parcel.get("condicion_transmision"),
                "tipo_dato": reference["tipo"]
                if reference
                else "sin_referencia_de_precio",
                "ampliacion_util_comprobada_m2": None,
            }
        )
    return {
        "base": "Oferta de lote preferente; si falta, media industrial adoptada del poligono o, en su defecto, provincial. La media produce precio de evaluacion e importe de referencia estimado, nunca una oferta ni desembolso acreditado. Fiscalidad y fecha de cada referencia explicitas; no se descuenta IVA no identificado. Sin obras ni bonificaciones condicionadas.",
        "parcelas": rows,
    }


def incorporar_decision(result, decision, concepts):
    """Registra el juicio declarado; no deduce una elección de cotas o medias."""
    if decision.get("estado") == "en_revision":
        if decision.get("espacio_id") is not None:
            raise ValueError("Una elección reabierta no puede fijar emplazamiento")
        result.pop("decision_adoptada", None)
        result["emplazamiento_elegido"] = None
        result["decision_actual"] = decision
        result["estado"] = "comparacion_exploratoria_sin_emplazamiento_elegido"
        return result
    if result.get("modo") != "seleccion_academica_con_condiciones":
        raise ValueError("La decisión del TFG requiere el modo académico explícito")
    resolution = result.get("resolucion_de_notas")
    if resolution and resolution["candidaturas_pendientes"]:
        raise ValueError(
            "La elección requiere notas globales con amplitud máxima de 3 puntos"
        )
    chosen = decision["espacio_id"]
    rows = [r for r in result["parcelas"] if r["espacio_id"] == chosen]
    layouts = [r for r in concepts["casos"] if r["espacio_id"] == chosen]
    if len(rows) != 1 or len(layouts) != 1:
        raise ValueError("La ubicación elegida requiere notas y encaje comparados")
    layout = layouts[0]
    if not layout["comprobaciones_geometricas"] or not all(
        layout["comprobaciones_geometricas"].values()
    ):
        raise ValueError("El encaje elegido tiene una comprobación geométrica fallida")
    if decision.get("requiere_ampliacion_conceptual") and not (
        layout.get("ampliacion_ilustrada_m2", 0)
        and layout["ampliacion_ilustrada_m2"] > 0
    ):
        raise ValueError("La decisión requiere una ampliación conceptual identificada")
    if decision.get("tipo_decision") != "juicio_tecnico_academico" or not all(
        decision.get(k) for k in ("fundamentos", "contrapartidas", "condiciones")
    ):
        raise ValueError(
            "La decisión requiere fundamentos, contrapartidas y condiciones"
        )
    result["emplazamiento_elegido"] = chosen
    result["decision_adoptada"] = decision
    result["estado"] = "emplazamiento_adoptado_para_el_tfg_con_condiciones"
    result["limite"] = (
        "Los intervalos no generan una clasificación total ni se sustituyen por medias. "
        "La elección registrada es un juicio académico explícito; conserva los requisitos "
        "pendientes y no acredita permisos, suministros ni operación real."
    )
    return result


def main():
    """Guarda la comparación con el alcance y modo declarados en la entrada."""
    criteria = _datos_sqlite.load(ROOT / CRITERIA)
    if criteria.get("ponderacion", {}).get("metodo") != DIRECT_METHOD:
        raise ValueError("El balance vigente requiere ponderación directa")
    weights = direct_weights(criteria)
    if any(
        not math.isclose(r["peso"], weights[r["nombre"]], abs_tol=1e-12)
        for r in criteria["criterios"]
    ):
        raise ValueError("Pesos desfasados respecto de las prioridades directas")
    matrix = _datos_sqlite.load(ROOT / MATRIX)
    result = evaluate(criteria, matrix)
    prices = _datos_sqlite.load(ROOT / PRICES)
    for parcel in matrix["parcelas"]:
        source = next(
            r for r in prices["inmuebles"] if r["espacio_id"] == parcel["espacio_id"]
        )
        reference = reference_price(source)
        entry = next(
            r for r in parcel["evaluaciones"] if r["criterio"] == "Precio Suelo"
        )
        if (
            reference is not None
            and bounds(entry["nota_o_intervalo"])
            != [price_score(reference["eur_m2"])] * 2
        ):
            raise ValueError(
                "Nota de suelo desfasada respecto del precio de referencia"
            )
    result["ponderacion"] = {**criteria["ponderacion"], "pesos": weights}
    result["resolucion_de_notas"] = score_resolution(result["parcelas"])
    result["escenario_produccion"] = matrix["escenario_produccion"]
    result["contraste_adquisicion"] = acquisition_contrast(
        {
            "inmuebles": [
                row
                for row in _datos_sqlite.load(ROOT / PRICES)["inmuebles"]
                if row["espacio_id"] in {p["espacio_id"] for p in matrix["parcelas"]}
            ]
        }
    )
    if not result["parcelas"]:
        result["estado"] = "sin_candidaturas_con_admisibilidad_resuelta"
    concepts = _datos_sqlite.load(ROOT / CONCEPTS)
    decision = _datos_sqlite.load(ROOT / SELECTION)
    incorporar_decision(result, decision, concepts)
    if result["resolucion_de_notas"]["candidaturas_pendientes"]:
        result["estado"] = "pendiente_de_resolucion_para_seleccion"
    expansion_by_site = {
        case["espacio_id"]: case["ampliacion_ilustrada_m2"]
        for case in concepts["casos"]
    }
    for row in result["contraste_adquisicion"]["parcelas"]:
        row["ampliacion_conceptual_ilustrada_m2"] = expansion_by_site.get(
            row["espacio_id"]
        )
    result["huellas_sha256"] = {
        path: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()
        for path in [
            CRITERIA,
            criteria["ponderacion"]["entrada"],
            MATRIX,
            PRICES,
            "data/emplazamiento/precios-industriales-muestra-provincial.json",
            "scripts/actualizar_precios_emplazamiento.py",
            SELECTION,
            CONCEPTS,
            Path(__file__).relative_to(ROOT).as_posix(),
        ]
    }
    _datos_sqlite.save(
        ROOT / "data/emplazamiento/resultados/balance-criterios.json",
        result,
        indent=2,
        ensure_ascii=False,
        encoding="utf-8",
        suffix="\n",
    )


if __name__ == "__main__":
    main()
