"""Incorpora precios de referencia documentados a las notas de suelo.

Lee la muestra provincial y actualiza Precio Suelo. No lee ni copia el
catálogo IAF archivado en el cuaderno C2 del almacén externo.
"""

import math
from collections import defaultdict
from datetime import date
from pathlib import Path

import almacen_datos as _datos_sqlite
from evaluar_comparacion_emplazamientos import price_score, reference_price

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = "data/emplazamiento/precios-industriales-muestra-provincial.json"
PRICES = "data/emplazamiento/precios-suelo.json"
MATRIX = "data/emplazamiento/comparacion-criterios.json"
INPUTS = (PRICES, SAMPLE, MATRIX)


def provincial_benchmarks(sample):
    """Obtiene EUR/m2 por suma de ofertas base sobre suma de superficies."""
    groups = defaultdict(list)
    seen = set()
    for row in sample["ofertas"]:
        key = (row["provincia"], row["municipio"], row["parcela"])
        if key in seen:
            raise ValueError("Parcela duplicada en la muestra")
        seen.add(key)
        if date.fromisoformat(row["fecha_precio"]).year < 2023:
            raise ValueError("Precios de muestra anteriores a 2023")
        if (
            row["uso"] != "industrial"
            or row["base"] != "oferta_publica_sin_iva"
            or not row.get("fuentes")
        ):
            raise ValueError("Se requiere oferta industrial base sin IVA con fuente")
        for key in ("superficie_m2", "importe_base_eur"):
            v = row[key]
            if (
                isinstance(v, bool)
                or not isinstance(v, (int, float))
                or not math.isfinite(v)
                or v <= 0
            ):
                raise ValueError("Superficies e importes positivos finitos requeridos")
        groups[row["provincia"]].append(row)
    results = {}
    for province, rows in groups.items():
        municipalities = sorted({r["municipio"] for r in rows})
        if len(municipalities) < 2:
            raise ValueError("La muestra provincial requiere al menos dos municipios")
        area = sum(r["superficie_m2"] for r in rows)
        total = sum(r["importe_base_eur"] for r in rows)
        per_town = []
        for town in municipalities:
            sub = [r for r in rows if r["municipio"] == town]
            per_town.append(
                sum(r["importe_base_eur"] for r in sub)
                / sum(r["superficie_m2"] for r in sub)
            )
        dates = sorted(r["fecha_precio"] for r in rows)
        results[province] = {
            "usar_para_evaluacion": True,
            "uso": "industrial",
            "tipo_media": "muestra",
            "ambito": f"Muestra publica provincial de {province}: "
            + ", ".join(municipalities),
            "precio_medio_eur_m2": total / area,
            "superficie_muestra_m2": area,
            "importe_base_muestra_eur": round(total, 2),
            "parcelas": len(rows),
            "municipios": municipalities,
            "fecha_dato": dates[0],
            "periodo_datos": [dates[0], dates[-1]],
            "media_con_igual_peso_por_municipio_eur_m2": sum(per_town) / len(per_town),
            "metodo": sample["metodo"],
            "tratamiento_fiscal": "Importes base sin IVA expresos en las fuentes; sin bonificaciones condicionadas ni obras.",
            "fuentes": [source for r in rows for source in r["fuentes"]],
            "entrada_muestra": SAMPLE,
            "condicion": sample["limite"],
        }
    return results


def main():
    """Actualiza solo precio y evidencia, conservando pesos y admisibilidad."""
    prices = _datos_sqlite.load(ROOT / PRICES)
    sample = _datos_sqlite.load(ROOT / SAMPLE)
    benchmarks = provincial_benchmarks(sample)
    for source in prices["inmuebles"]:
        province = source.get("provincia")
        if (
            province in benchmarks
            and source.get("precio_por_m2_publicado_eur") is None
            and source.get("precio_base_publicado_eur") is None
        ):
            source["referencia_provincial_industrial"] = benchmarks[province]
    _datos_sqlite.save(
        ROOT / PRICES,
        prices,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    matrix_path = ROOT / MATRIX
    matrix = _datos_sqlite.load(matrix_path)
    for parcel in matrix["parcelas"]:
        source = next(
            r for r in prices["inmuebles"] if r["espacio_id"] == parcel["espacio_id"]
        )
        reference = reference_price(source)
        if reference is None:
            continue
        entry = next(
            r for r in parcel["evaluaciones"] if r["criterio"] == "Precio Suelo"
        )
        entry.update(
            nota_o_intervalo=price_score(reference["eur_m2"]), estado=reference["tipo"]
        )
        evidence = next(
            r for r in parcel["evidencia_criterios"] if r["criterio"] == "Precio Suelo"
        )
        evidence.update(
            evidencia=[
                {
                    "archivo": "data/emplazamiento/precios-suelo.json",
                    "selector": f"inmuebles[espacio_id={parcel['espacio_id']}]",
                }
            ],
            medida=reference,
            pendiente="La referencia de evaluacion no resuelve disponibilidad, transmision ni formalizacion. Una media no es oferta ni valor tasado del lote.",
        )
        parcel["criterios_pendientes"] = [
            c for c in parcel.get("criterios_pendientes", []) if c != "Precio Suelo"
        ]
    _datos_sqlite.save(
        matrix_path, matrix, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )


if __name__ == "__main__":
    main()
