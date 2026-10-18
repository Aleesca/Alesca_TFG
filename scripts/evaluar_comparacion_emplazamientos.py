"""Balance de los quince criterios originales, conservando la incertidumbre."""

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = "data/emplazamiento/criterios-usuario.json"
MATRIX = "data/emplazamiento/comparacion-criterios.json"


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
    weights = {r["nombre"]: r["peso"] for r in criteria["criterios"]}
    if (
        len(weights) != 15
        or len(criteria["criterios"]) != 15
        or not math.isclose(sum(weights.values()), 1, abs_tol=1e-9)
    ):
        raise ValueError(
            "Se requieren los quince criterios y pesos originales normalizados"
        )
    if any(not math.isfinite(w) or w <= 0 for w in weights.values()):
        raise ValueError("Pesos positivos finitos requeridos")
    parcels = matrix["parcelas"]
    if len({r["espacio_id"] for r in parcels}) != len(parcels):
        raise ValueError("Inmueble duplicado")
    rows = []
    widths = {name: [] for name in weights}
    for parcel in parcels:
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
                "aptitud": parcel["aptitud_fisica_y_legal"]["estado"],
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
        "criterios": 15,
        "regla": "Cotas de la suma ponderada con los quince pesos intactos; no hay renormalizacion ni punto medio imputado. Los intervalos son posibilidades analiticas, no intervalos de confianza estadisticos.",
        "parcelas": rows,
        "alternativas_cuya_cota_inferior_supera_todas_las_superiores": separated,
        "prioridad_para_reducir_incertidumbre": sorted(
            [
                {
                    "criterio": name,
                    "anchura_maxima_aportacion_puntos": max(values),
                    "anchura_media_aportacion_puntos": sum(values) / len(values),
                }
                for name, values in widths.items()
            ],
            key=lambda r: r["anchura_media_aportacion_puntos"],
            reverse=True,
        ),
        "emplazamiento_elegido": None,
        "limite": "Una cota inferior alta no es una clasificacion ni una recomendacion. Las rubricas son convenciones propuestas y las fuentes tienen condiciones de vigencia. Un resultado de notas no compensa incompatibilidad fisica o legal. La aptitud y la sensibilidad de las propias escalas requieren contraste antes de elegir.",
    }


ELECCION_ACEPTADA = {
    "espacio_id": "ESP-CYL-01",
    "configuracion": "variante escalonada de Magaz A.2",
    "parcelas": ["M2-10", "M2-11", "M2-12"],
    "veredicto": "aceptado_por_el_usuario",
    "fecha": "2026-10-18",
}


def main():
    """Guarda el balance vigente y la elección aceptada por el usuario."""
    criteria = json.loads((ROOT / CRITERIA).read_text(encoding="utf-8"))
    matrix = json.loads((ROOT / MATRIX).read_text(encoding="utf-8"))
    result = evaluate(criteria, matrix)
    result["estado"] = "balance_por_intervalos_con_eleccion_aceptada"
    result["emplazamiento_elegido"] = ELECCION_ACEPTADA
    result["limite"] = (
        "La suma ponderada conserva intervalos analíticos y no imputa un punto medio. "
        "El usuario aceptó el 2026-10-18 la variante escalonada de Magaz A.2. "
        "Las notas no compensan una incompatibilidad. El intervalo ambiental 0-100 "
        "permanece en la matriz y no bloquea la elección."
    )
    result["huellas_sha256"] = {
        path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for path in [CRITERIA, MATRIX, Path(__file__).relative_to(ROOT).as_posix()]
    }
    (ROOT / "results/emplazamiento/balance-criterios.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
