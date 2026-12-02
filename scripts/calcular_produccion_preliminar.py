"""Balance inverso de capacidad y referencias espaciales por bloque de proceso."""

import hashlib
import math
from pathlib import Path

import almacen_datos as _datos_sqlite
from fuentes_externas import ruta_fuente

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "data/emplazamiento/produccion-preliminar.json"
REGISTER = "data/emplazamiento/identificacion-inmuebles.json"


def positive(value, name):
    """Rechaza magnitudes no positivas o no finitas antes de dividir."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name}: numero positivo requerido")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name}: numero positivo finito requerido")
    return value


def required_fraction(cycle_s, batch, resources, takt_s):
    """Fraccion efectiva necesaria, sin elegir OEE ni garantizar capacidad."""
    cycle_s = positive(cycle_s, "intervalo de salida")
    batch = positive(batch, "piezas por salida")
    resources = positive(resources, "recursos paralelos")
    takt_s = positive(takt_s, "intervalo objetivo")
    if not isinstance(batch, int) or not isinstance(resources, int):
        raise TypeError("Las piezas y recursos deben ser enteros")
    return cycle_s / (batch * resources * takt_s)


def capacity_frontier(cadence, ids, resources):
    """Conserva los calendarios disponibles y obtiene la referencia comun mas exigente."""
    rows = [r for r in cadence["cadencias"] if r["escenario_calendario"] == "BASE"]
    if ids:
        if len(rows) != len(ids) or {r["espacio_id"] for r in rows} != set(ids):
            raise ValueError("Las cadencias no corresponden a todos los inmuebles vigentes")
    elif not rows:
        raise ValueError("Se requiere al menos un calendario BASE de referencia")
    if not resources or len(set(resources)) != len(resources):
        raise ValueError("Recursos de estudio ausentes o duplicados")
    for n in resources:
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ValueError("Recursos de estudio enteros positivos requeridos")
    observations = []
    volumes = set()
    intervals = []
    for row in rows:
        volume = positive(row["piezas_buenas_objetivo_anuales_por_familia"], "volumen")
        hours = positive(row["horas_nominales"], "horas nominales")
        volumes.add(volume)
        takt = 3600 * hours / volume
        if not math.isclose(takt, row["segundos_entre_piezas_buenas_objetivo"]):
            raise ValueError("Cadencia inconsistente con volumen y horas")
        intervals.append(takt)
        if ids:
            observations.append(
                {
                    "espacio_id": row["espacio_id"],
                    "horas_nominales": hours,
                    "piezas_buenas_requeridas_h": volume / hours,
                    "intervalo_objetivo_s": takt,
                }
            )
    if len(volumes) != 1:
        raise ValueError(
            "El escenario requiere el mismo volumen en todos los inmuebles"
        )
    reference = min(intervals)
    return {
        "piezas_buenas_anuales_por_familia": volumes.pop(),
        "por_inmueble": observations,
        "intervalo_comun_exigente_s": reference,
        "intervalo_municipal_min_max_s": [
            reference,
            max(intervals),
        ],
        "definicion": "Para un grupo de recursos equivalentes paralelos: t/(b*r) <= n*T. t es intervalo ideal por recurso, b piezas por salida, r fraccion efectiva buena sobre apertura nominal, n recursos y T intervalo objetivo. No se calcula r ni se lo identifica automaticamente con OEE.",
        "frontera_generica": [
            {"recursos_paralelos": n, "maximo_t_sobre_b_r_s": n * reference}
            for n in resources
        ],
    }


def study_modules(config, frontier):
    """Dimensiona módulos parciales con bandas de proyecto y limita su lectura."""
    spec = config["modulos_implantacion_de_estudio"]
    references = {r["id"]: r for r in config["referencias_geometricas"]}
    side = spec["bandas_laterales_m"]
    ends = spec["bandas_frontal_posterior_m"]
    if len(side) != 2 or len(ends) != 2:
        raise ValueError("Se requieren las dos bandas de cada eje")
    for band in [*side, *ends]:
        positive(band, "banda de módulo")
    for count in spec["recursos_paralelos"]:
        if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
            raise ValueError("Recursos de módulo enteros positivos requeridos")
    modules = []
    for function in spec["funciones"]:
        ref = references[function["referencia"]]
        dims = ref["dimensiones_cuerpo_m"]
        if dims is None:
            raise ValueError("El módulo requiere ancho y fondo publicados")
        width, depth = dims[0] + sum(side), dims[1] + sum(ends)
        modules.append(
            {
                **function,
                "fuente_cuerpo": ref["fuente"],
                "dimensiones_cuerpo_m": dims[:2],
                "bandas_laterales_m": side,
                "bandas_frontal_posterior_m": ends,
                "modulo_dimensiones_m": [width, depth],
                "modulo_superficie_m2": width * depth,
                "potencia_conectada_publicada_kva": ref.get("potencia_conexion_kva"),
                "cantidades_de_estudio": [
                    {
                        "recursos_paralelos": n,
                        "superficie_modulos_m2": n * width * depth,
                        "maximo_t_sobre_b_r_s": n
                        * frontier["intervalo_comun_exigente_s"],
                        "potencia_conectada_publicada_para_n_recursos_kva": n
                        * ref["potencia_conexion_kva"]
                        if "potencia_conexion_kva" in ref
                        else None,
                        "sensibilidad_banda_lateral_compartida": {
                            "estado": "alternativa_de_diseno_sin_validacion_de_accesos_ni_puertas",
                            "ancho_banco_m": n * dims[0]
                            + sum(side)
                            + (n - 1) * max(side),
                            "fondo_banco_m": depth,
                            "superficie_banco_m2": (
                                n * dims[0] + sum(side) + (n - 1) * max(side)
                            )
                            * depth,
                            "ahorro_frente_modulos_aislados_m2": n * width * depth
                            - (n * dims[0] + sum(side) + (n - 1) * max(side)) * depth,
                            "limite": "Se estudia una banda lateral común en lugar de dos bandas superpuestas en la función de acceso; no se reduce cuerpo ni zona frontal/posterior. Solo es utilizable si fabricante, puertas, tareas y simultaneidad de mantenimiento lo permiten. No se adopta como implantación validada ni cambia las reservas vigentes.",
                        },
                    }
                    for n in spec["recursos_paralelos"]
                ],
                "intervalo_de_salida_adoptado_s": None,
            }
        )
    cells = []
    for module in modules:
        if module["referencia"] not in spec["disposicion_tres_por_funcion"]:
            continue
        width, depth = module["modulo_dimensiones_m"]
        origins = spec["disposicion_tres_por_funcion"][module["referencia"]]
        if len(origins) != 3:
            raise ValueError("La variante parcial requiere tres módulos por función")
        cells.extend(
            {
                "referencia": module["referencia"],
                "caja_m": [x, y, x + width, y + depth],
                "superficie_m2": width * depth,
            }
            for x, y in origins
        )
    for i, cell in enumerate(cells):
        x, y, x2, y2 = cell["caja_m"]
        if x < 0 or y < 0:
            raise ValueError("Origen de módulo fuera del bloque")
        for other in cells[i + 1 :]:
            u, v, u2, v2 = other["caja_m"]
            if min(x2, u2) - max(x, u) > 1e-6 and min(y2, v2) - max(y, v) > 1e-6:
                raise ValueError("Solape de módulos de proceso")
    extent = [max(c["caja_m"][i] for c in cells) for i in (2, 3)]
    body_area = sum(
        3
        * references[key]["dimensiones_cuerpo_m"][0]
        * references[key]["dimensiones_cuerpo_m"][1]
        for key in spec["disposicion_tres_por_funcion"]
    )
    cell_area = sum(c["superficie_m2"] for c in cells)
    by_reference = {module["referencia"]: module for module in modules}
    compact_banks = []
    for count in spec["recursos_paralelos"]:
        dimensions = {}
        for key in spec["disposicion_tres_por_funcion"]:
            variant = next(
                row
                for row in by_reference[key]["cantidades_de_estudio"]
                if row["recursos_paralelos"] == count
            )["sensibilidad_banda_lateral_compartida"]
            dimensions[key] = (variant["ancho_banco_m"], variant["fondo_banco_m"])
        mill_w, mill_d = dimensions["KOMATSU-GPM240"]
        grind_w, grind_d = dimensions["JUNKER-JUCRANK6S"]
        rectangles = [
            {
                "funcion": "CIG-02-fresado",
                "caja_m": [0, 0, mill_w, mill_d],
            },
            {
                "funcion": "CIG-04",
                "caja_m": [mill_w, 0, mill_w + grind_d, grind_w],
            },
        ]
        banks_area = mill_w * mill_d + grind_w * grind_d
        bounds = [mill_w + grind_d, max(mill_d, grind_w)]
        compact_banks.append(
            {
                "recursos_por_funcion_homogenea": count,
                "bancos": rectangles,
                "caja_dimensiones_m": bounds,
                "superficie_bancos_m2": banks_area,
                "superficie_caja_m2": bounds[0] * bounds[1],
                "superficie_intersticios_m2": bounds[0] * bounds[1] - banks_area,
                "cuerpos_y_bancos_sin_solape": True,
                "resto_ruta_capacidad_y_trayectorias_validadas": False,
            }
        )
    return {
        **{k: spec[k] for k in ("estado", "criterio", "limite")},
        "modulos_por_funcion": modules,
        "alternativa_bancos_compactos_ciguenal": {
            "estado": "sensibilidad_de_distribucion_parcial_no_adoptada_como_programa",
            "criterio": "Fresado en planta y rectificado girado 90 grados a su lado. La inducción no entra: no hay cuerpo de máquina citado. Se mantiene el cuerpo publicado y la banda frontal/posterior de cada banco. Solo se comparte una banda lateral entre recursos homogéneos dentro de un mismo banco; no se suman otros pasillos de 4,2 m ni nuevos stocks locales.",
            "variantes": compact_banks,
            "limite": "Faltan referencias/extremos, taladrado y desbarbado, equilibrado, lavado y control. La geometría no selecciona integración de operaciones, valida mantenimiento, demuestra trayectoria robótica ni acredita que toda la línea quepa en la reserva vigente. Los intersticios no son crecimiento.",
        },
        "variante_tres_por_funcion": {
            "modulos": cells,
            "envolvente_rectangular_m": extent,
            "superficie_modulos_dispuestos_m2": sum(c["superficie_m2"] for c in cells),
            "superficie_cuerpos_documentados_m2": body_area,
            "superficie_bandas_de_proyecto_en_modulos_m2": cell_area - body_area,
            "superficie_intersticios_de_caja_m2": extent[0] * extent[1] - cell_area,
            "circulacion_troncal_adicional_contada_m2": 0,
            "limite_contabilidad": "Las bandas frontales y posteriores de 2 m ya reservan carga, automatización y servicio local. No se suma por defecto otro pasillo de carretilla de 4,2 m entre cada fila. Los intersticios de la caja no son necesidad industrial ni ampliación. WIP y pasillos comunes permanecen en sus bloques vigentes; no se añaden dos posiciones por etapa sin hipótesis expresa.",
            "modulos_sin_solape": True,
            "dotacion_completa_de_ciguenal": False,
            "capacidad_acreditada": False,
        },
    }


def study_routes(config, module_result, product_envelopes, crank_wash):
    """Contrasta rutas por función sin convertir reservas en huellas de planta."""
    spec = config["auditoria_rutas_estudio"]
    modules = {row["referencia"]: row for row in module_result["modulos_por_funcion"]}
    counts = spec["recursos_por_funcion_homogenea"]
    result = {}
    for family in ("culata", "ciguenal"):
        family_spec = spec[family]
        scenarios = []
        for count in counts:
            stages = []
            for stage in family_spec["ruta"]:
                if not stage.get("referencia"):
                    continue
                resources = (
                    count
                    if stage["recursos"] == "segun_escenario"
                    else stage["recursos"]
                )
                module = modules[stage["referencia"]]
                row = next(
                    item
                    for item in module["cantidades_de_estudio"]
                    if item["recursos_paralelos"] == resources
                )
                bank = row["sensibilidad_banda_lateral_compartida"]
                stages.append(
                    {
                        **stage,
                        "recursos": resources,
                        "banco_dimensiones_m": [
                            bank["ancho_banco_m"],
                            bank["fondo_banco_m"],
                        ],
                        "superficie_banco_m2": bank["superficie_banco_m2"],
                        "estado_banco": bank["estado"],
                        "limite_banco": bank["limite"],
                    }
                )
            known_area = sum(
                round(stage["superficie_banco_m2"] + 1e-9, 3) for stage in stages
            )
            reserve = spec["reservas_estandar_m2"][family]
            scenarios.append(
                {
                    "recursos_por_funcion_homogenea": count,
                    "etapas_con_modulo_de_referencia": stages,
                    "superficie_suma_bancos_con_referencia_m2": round(known_area, 3),
                    "reserva_estandar_m2": reserve,
                    "residuo_aritmetico_sin_ubicacion_m2": round(
                        reserve - known_area + 1e-9, 3
                    ),
                    "funciones_sin_huella_acreditable": family_spec[
                        "funciones_sin_huella_acreditable"
                    ],
                    "lavado": (
                        {
                            "lineas": 1,
                            "referencia": "LPW-POWERJET960-T3-TRIPLE",
                            "piezas_por_lote": crank_wash["hipotesis_base_preliminar"][
                                "piezas_por_lote"
                            ],
                            "intervalo_salida_lotes_s": crank_wash[
                                "hipotesis_base_preliminar"
                            ]["intervalo_salida_lotes_s"],
                            "superficie_m2": None,
                            "potencia_conectada": None,
                            "caudales": None,
                            "capacidad_acreditada": False,
                        }
                        if family == "ciguenal"
                        else {
                            "lineas": 1,
                            "funcion": "lavado individual final",
                            "superficie_m2": None,
                            "intervalo_salida_s": None,
                            "capacidad_acreditada": False,
                        }
                    ),
                    "residuo_es_disponible": False,
                }
            )
        result[family] = {
            "reserva_estandar_m2": spec["reservas_estandar_m2"][family],
            "escenarios": scenarios,
        }
    head = next(
        row
        for row in product_envelopes["productos"]
        if row["producto_seleccionado"] == "Culata"
    )["envolvente_ejes_del_producto_mm"]
    wash_ref = next(
        row
        for row in config["referencias_geometricas"]
        if row["id"] == spec["culata"]["lavado_comparador"]["referencia"]
    )
    published = spec["culata"]["lavado_comparador"]["piezas_maximas_publicadas_mm"]
    result["culata"]["comparador_lavado"] = {
        "referencia": spec["culata"]["lavado_comparador"]["referencia"],
        "fuente": wash_ref["fuente"],
        "envolvente_axial_producto_mm": head,
        "mayor_cota_producto_mm": max(head),
        "mayor_dimension_pieza_publicada_mm": max(published),
        "cribado_axial_supera_mayor_dimension_publicada": max(head) > max(published),
        "compatibilidad_confirmada": False,
        "limite": spec["culata"]["lavado_comparador"]["estado_cribado"],
        "no_contabilizada_como_huella_aplicable": True,
    }
    result["metodo"] = spec["metodo"]
    result["capacidad_acreditada"] = False
    return result


def calculate(config):
    """Lee las fuentes funcionales y mantiene vacios los totales no justificados."""
    sources = config["fuentes_entrada"]
    loaded = {key: _datos_sqlite.load(ROOT / path) for key, path in sources.items()}
    register = _datos_sqlite.load(ROOT / REGISTER)
    ids = [r["id"] for r in register["inmuebles"]]
    counts = config["recursos_paralelos_de_estudio"]
    frontier = capacity_frontier(loaded["cadencia"], ids, counts)
    takt = frontier["intervalo_comun_exigente_s"]
    washing = loaded["lavado_ciguenal"]
    wash = washing["hipotesis_base_preliminar"]
    if wash["lineas_dedicadas"] != 1 or wash["visitas_lavado_final_por_pieza"] != 1:
        raise ValueError("La hipotesis vigente de lavado requiere revisar el balance")
    declared_wash = next(r for r in config["bloques_ciguenal"] if r["id"] == "CIG-06")
    if (
        declared_wash["intervalo_salida_s"] != wash["intervalo_salida_lotes_s"]
        or declared_wash["piezas_por_salida"] != wash["piezas_por_lote"]
        or declared_wash["lineas_preliminares_aceptadas"] != wash["lineas_dedicadas"]
    ):
        raise ValueError("Declaracion de lavado desfasada respecto de su fuente")
    fraction = required_fraction(
        wash["intervalo_salida_lotes_s"], wash["piezas_por_lote"], 1, takt
    )
    if not math.isclose(
        3600 * wash["piezas_por_lote"] / wash["intervalo_salida_lotes_s"],
        washing["salida_ideal_condicionada_piezas_h"],
    ):
        raise ValueError("Resultado de lavado inconsistente")
    body = next(
        r
        for r in loaded["envolventes_finales"]["productos"]
        if r["producto_seleccionado"] == "Ciguenal v1"
    )["envolvente_ejes_del_producto_mm"]
    diameter = math.hypot(body[1], body[2])
    references = []
    for ref in config["referencias_geometricas"]:
        dims = ref["dimensiones_cuerpo_m"]
        published = ref.get("area_publicada_m2")
        area = None
        if dims is not None:
            if len(dims) != 3:
                raise ValueError("Dimensiones XYZ de maquina requeridas")
            for axis, value in enumerate(dims):
                if axis < 2 or value is not None:
                    positive(value, "dimension maquina")
            area = dims[0] * dims[1]
        elif published is not None:
            area = positive(published, "superficie publicada")
        lengths = ref.get("longitudes_pieza_publicadas_mm")
        length = min(lengths) if lengths else ref.get("longitud_pieza_publicada_mm")
        swing = ref.get("diametro_giro_publicado_mm")
        screening = None
        if length and swing:
            screening = {
                "longitud_final_mm": body[0],
                "diagonal_caja_transversal_mm": diameter,
                "longitud_limite_cribado_mm": length,
                "giro_limite_cribado_mm": swing,
                "bajo_limite_longitud": body[0] <= length,
                "bajo_limite_giro_con_eje_supuesto": diameter <= swing,
                "condicion": "Solo caja final y eje longitudinal supuesto por el centro de la caja transversal; no valida eje mecanico real, bruto, amarre, accesibilidad ni proceso.",
            }
        references.append(
            {
                "id": ref["id"],
                "huella_referencia_m2": area,
                "base_huella": "Producto de dos cotas de maquina"
                if dims
                else "Superficie publicada sin rectangulo de implantacion",
                "dimensiones_cuerpo_m": dims,
                "dimensiones_aproximadas": ref.get(
                    "dimensiones_cuerpo_aproximadas", False
                ),
                "envolvente_instalacion_publicada_m": ref.get(
                    "envolvente_instalacion_publicada_m"
                ),
                "servicios_publicados": ref.get("servicios_publicados"),
                "potencia_conexion_publicada_kva": ref.get("potencia_conexion_kva"),
                "capacidad_publicada": ref.get("capacidad_publicada"),
                "integracion_publicada": ref.get("integracion_publicada"),
                "limite": ref["limite"],
                "huella_para_cantidades_exploradas": [
                    {"unidades": n, "huella_referencia_m2": n * area if area else None}
                    for n in counts
                ],
                "cribado_caja_ciguenal": screening,
                "superficie_celula_completa_m2": None,
            }
        )
    conditional = []
    for case in config["casos_condicionales"]:
        conditional.append(
            {
                "bloque": case["bloque"],
                "referencia": case["referencia"],
                "condicion": case["condicion"],
                "comparacion": [
                    {
                        "recursos_paralelos": n,
                        "fraccion_efectiva_minima_requerida": required_fraction(
                            case["intervalo_salida_hipotetico_s"],
                            case["piezas_por_salida_hipoteticas"],
                            n,
                            takt,
                        ),
                    }
                    for n in counts
                ],
                "ciclo_del_caso_adoptado_s": None,
                "limite": case["limite"],
            }
        )
    modules = study_modules(config, frontier)
    return {
        "escenario_produccion": config["escenario_produccion"],
        "estado": "balance_inverso_y_geometria_de_referencia_sin_dotacion_cerrada",
        "capacidad": frontier,
        "lavado_ciguenal": {
            "estado_fuente": washing["estado"],
            "lineas_preliminares": 1,
            "piezas_por_salida": wash["piezas_por_lote"],
            "intervalo_salida_s": wash["intervalo_salida_lotes_s"],
            "salida_ideal_condicionada_h": washing[
                "salida_ideal_condicionada_piezas_h"
            ],
            "fraccion_efectiva_minima_requerida": fraction,
            "capacidad_acreditada": False,
        },
        "casos_condicionales": conditional,
        "referencias_espaciales": references,
        "modulos_implantacion_de_estudio": modules,
        "auditoria_rutas_estudio": study_routes(
            config, modules, loaded["envolventes_finales"], washing
        ),
        "necesidades_servicios": config["necesidades_servicios"],
        "fuente_arquitectura": CONFIG,
        "dotacion_total_maquinas": None,
        "superficie_total_produccion_m2": None,
        "oee_adoptado": None,
        "planta_dimensionada": False,
        "limite": "Los bloques agrupados no son una maquina ni un grupo de recursos intercambiables. La frontera se aplica a cada grupo homogeneo de operaciones; sumar capacidades de etapas secuenciales no da capacidad de linea. Deben comprobarse tambien bloqueo, falta de material y rendimientos posteriores: son condiciones necesarias, no capacidad efectiva acreditada. Un recurso paralelo no equivale automaticamente a un husillo MAG. Referencias de cuerpo sin completar auxiliares, automatizacion, mantenimiento y circulacion; no se suman como linea completa ni se validan notas o admisibilidad.",
        "huellas_sha256": {
            path: hashlib.sha256(
                _datos_sqlite.read_bytes(ruta_fuente(path))
            ).hexdigest()
            for path in [
                *sources.values(),
                *[
                    r["evidencia_cuerpo_y_conexion"]["archivo"]
                    for r in config["referencias_geometricas"]
                    if "evidencia_cuerpo_y_conexion" in r
                ],
                *[
                    document["archivo"]
                    for reference in config["referencias_geometricas"]
                    for document in reference.get("evidencias_documentales", [])
                    if document.get("archivo")
                ],
                REGISTER,
                CONFIG,
                Path(__file__).relative_to(ROOT).as_posix(),
            ]
        },
    }


def main():
    """Guarda el balance funcional para el subconjunto con calendario propio."""
    config = _datos_sqlite.load(ROOT / CONFIG)
    result = calculate(config)
    output = ROOT / "data/emplazamiento/resultados/produccion-preliminar.json"
    _datos_sqlite.save(
        output, result, indent=2, ensure_ascii=False, encoding="utf-8", suffix="\n"
    )


if __name__ == "__main__":
    main()
