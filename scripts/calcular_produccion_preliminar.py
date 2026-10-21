"""Balance inverso de capacidad y referencias espaciales por bloque de proceso."""

import hashlib
import json
import math
from pathlib import Path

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
    if len(rows) != len(ids) or {r["espacio_id"] for r in rows} != set(ids):
        raise ValueError("Las cadencias no corresponden a todos los inmuebles vigentes")
    if not resources or len(set(resources)) != len(resources):
        raise ValueError("Recursos de estudio ausentes o duplicados")
    for n in resources:
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ValueError("Recursos de estudio enteros positivos requeridos")
    observations = []
    for row in rows:
        volume = positive(row["piezas_buenas_objetivo_anuales_por_familia"], "volumen")
        hours = positive(row["horas_nominales"], "horas nominales")
        if volume != 300000:
            raise ValueError("El caso BASE mantiene 300000 piezas por familia")
        takt = 3600 * hours / volume
        if not math.isclose(takt, row["segundos_entre_piezas_buenas_objetivo"]):
            raise ValueError("Cadencia inconsistente con volumen y horas")
        observations.append(
            {
                "espacio_id": row["espacio_id"],
                "horas_nominales": hours,
                "piezas_buenas_requeridas_h": volume / hours,
                "intervalo_objetivo_s": takt,
            }
        )
    reference = min(r["intervalo_objetivo_s"] for r in observations)
    return {
        "por_inmueble": observations,
        "intervalo_comun_exigente_s": reference,
        "intervalo_municipal_min_max_s": [
            reference,
            max(r["intervalo_objetivo_s"] for r in observations),
        ],
        "definicion": "Para un grupo de recursos equivalentes paralelos: t/(b*r) <= n*T. t es intervalo ideal por recurso, b piezas por salida, r fraccion efectiva buena sobre apertura nominal, n recursos y T intervalo objetivo. No se calcula r ni se lo identifica automaticamente con OEE.",
        "frontera_generica": [
            {"recursos_paralelos": n, "maximo_t_sobre_b_r_s": n * reference}
            for n in resources
        ],
    }


def calculate(config):
    """Lee las fuentes funcionales y mantiene vacios los totales no justificados."""
    sources = config["fuentes_entrada"]
    loaded = {
        key: json.loads((ROOT / path).read_text(encoding="utf-8"))
        for key, path in sources.items()
    }
    register = json.loads((ROOT / REGISTER).read_text(encoding="utf-8"))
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
            for value in dims:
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
    return {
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
        "fuente_arquitectura": CONFIG,
        "dotacion_total_maquinas": None,
        "superficie_total_produccion_m2": None,
        "oee_adoptado": None,
        "planta_dimensionada": False,
        "limite": "Los bloques agrupados no son una maquina ni un grupo de recursos intercambiables. La frontera se aplica a cada grupo homogeneo de operaciones; sumar capacidades de etapas secuenciales no da capacidad de linea. Deben comprobarse tambien bloqueo, falta de material y rendimientos posteriores: son condiciones necesarias, no capacidad efectiva acreditada. Un recurso paralelo no equivale automaticamente a una estacion interna FLEX o un husillo MAG. Referencias de cuerpo sin completar auxiliares, automatizacion, mantenimiento y circulacion; no se suman como linea completa ni se validan notas o admisibilidad.",
        "huellas_sha256": {
            path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            for path in [
                *sources.values(),
                REGISTER,
                CONFIG,
                Path(__file__).relative_to(ROOT).as_posix(),
            ]
        },
    }


def main():
    """Guarda el balance funcional para el subconjunto con calendario propio."""
    config = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))
    result = calculate(config)
    output = ROOT / "results/emplazamiento/produccion-preliminar.json"
    output.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
