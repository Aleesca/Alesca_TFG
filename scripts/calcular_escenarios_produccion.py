"""Separa volumen, recursos y superficie con las mismas hipotesis por alternativa."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

from calcular_almacenamiento_preliminar import calcular as almacenar
from calcular_produccion_preliminar import capacity_frontier, required_fraction
from calcular_reserva_cierre import calcular as reservar

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "data/emplazamiento/escenarios-produccion.json"


def calcular(config):
    """Recalcula capacidad inversa y disposicion de almacen para cada volumen."""

    def read(path):
        return json.loads((ROOT / path).read_text(encoding="utf-8"))

    inputs = config["entradas"]
    data = {key: read(path) for key, path in inputs.items()}
    ids = [p["espacio_id"] for p in data["encajes"]["casos"]]
    reference = data["cadencia"]["cadencias"][0][
        "piezas_buenas_objetivo_anuales_por_familia"
    ]
    reserves = config["reservas_conceptuales_conservadas_m2"]
    if (
        not isinstance(reserves, list)
        or len(reserves) != 2
        or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in reserves)
        or not 0 < reserves[0] <= reserves[1]
    ):
        raise ValueError("Las reservas conservadas tienen que ser un intervalo positivo")
    rows = []
    for scenario in config["escenarios"]:
        volume = scenario["piezas_anuales_por_familia"]
        if isinstance(volume, bool) or not isinstance(volume, int) or volume <= 0:
            raise ValueError("Volumen entero positivo requerido")
        cadence = deepcopy(data["cadencia"])
        for row in cadence["cadencias"]:
            row["piezas_buenas_objetivo_anuales_por_familia"] = volume
            row["segundos_entre_piezas_buenas_objetivo"] = (
                3600 * row["horas_nominales"] / volume
            )
        frontier = capacity_frontier(
            cadence, ids, scenario["recursos_paralelos_de_estudio"]
        )
        shipping = deepcopy(data["entregas"])
        shipping["demanda_anual_por_familia"] = volume
        storage = almacenar(
            data["almacen"],
            reservar(shipping, data["calendario"]),
            data["inmuebles"],
            cadence,
        )
        ref = data["programa"]["bloque_almacen_referencia"]
        warehouse = next(
            r
            for r in storage["resultados"]
            if all(
                r[k] == ref[k]
                for k in ("entregas", "bloque", "niveles_incluido_suelo", "pasillo_m")
            )
        )
        needed = [warehouse["superficie_m2"] + x for x in reserves]
        storage_variants = [
            r
            for r in storage["resultados"]
            if all(r[k] == ref[k] for k in ("entregas", "bloque", "pasillo_m"))
        ]
        wash = data["lavado"]["hipotesis_base_preliminar"]
        rows.append(
            {
                **scenario,
                "capacidad": frontier,
                "lavado_ciguenal_fraccion_requerida_por_recursos": [
                    {
                        "recursos": n,
                        "fraccion_efectiva_minima": required_fraction(
                            wash["intervalo_salida_lotes_s"],
                            wash["piezas_por_lote"],
                            n,
                            frontier["intervalo_comun_exigente_s"],
                        ),
                    }
                    for n in scenario["recursos_paralelos_de_estudio"]
                ],
                "almacen_referencia_m2": warehouse["superficie_m2"],
                "almacen_lados_m": warehouse["lados_m"],
                "politica_entrada_y_retornables": storage[
                    "politica_entrada_y_retornables"
                ],
                "sensibilidad_niveles_misma_politica": [
                    {
                        "niveles_incluido_suelo": r["niveles_incluido_suelo"],
                        "bastidores_por_familia": r["bastidores_por_familia"],
                        "superficie_almacen_m2": r["superficie_m2"],
                        "lados_almacen_m": r["lados_m"],
                        "incremento_almacen_sobre_referencia_del_volumen_m2": round(
                            r["superficie_m2"] - warehouse["superficie_m2"], 2
                        ),
                        "superficie_interior_conceptual_m2": [
                            round(r["superficie_m2"] + x, 2) for x in reserves
                        ],
                        "encaje_geometrico": "pendiente_no_heredar_desde_otra_disposicion"
                        if r["niveles_incluido_suelo"] != ref["niveles_incluido_suelo"]
                        or volume != reference
                        else "concepto_existente_condicionado",
                    }
                    for r in storage_variants
                ],
                "reservas_produccion_auxiliares_m2": reserves,
                "superficie_interior_conceptual_m2": needed,
                "contraste_naves": [
                    {
                        "espacio_id": p["espacio_id"],
                        "superficie_nave_m2": p["nave_m2"],
                        "margen_escalar_sobre_extremo_holgado_m2": p["nave_m2"]
                        - needed[1],
                        "encaje_geometrico_de_este_escenario": "concepto_existente_condicionado"
                        if volume == reference
                        else "pendiente_no_extrapolar_desde_V300000",
                    }
                    for p in data["encajes"]["casos"]
                ],
                "dotacion_acreditada": None,
            }
        )
    return {"estado": config["estado"], "regla": config["regla"], "escenarios": rows}


def main():
    """Guarda escenarios comparables y huellas de las entradas consumidas."""
    config = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))
    result = calcular(config)
    result["huellas_sha256"] = {
        p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
        for p in [
            CONFIG,
            *config["entradas"].values(),
            "scripts/calcular_escenarios_produccion.py",
            "scripts/calcular_produccion_preliminar.py",
            "scripts/calcular_reserva_cierre.py",
            "scripts/calcular_almacenamiento_preliminar.py",
            "scripts/calcular_envolvente_planta_preliminar.py",
        ]
    }
    (ROOT / "results/emplazamiento/escenarios-produccion.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
