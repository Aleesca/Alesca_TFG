"""Compare finished-product storage under explicit delivery-calendar assumptions."""

import argparse
import hashlib
from datetime import date, timedelta
from fractions import Fraction
from math import ceil
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]


def calcular(config, calendario):
    """Calcula reserva y proteccion sin duplicar festivos ni redondeos diarios."""
    """Keep annual demand fixed; count delivery dates and isolate storage blocks.

    Quantities are uniform planning averages, not integer shipment schedules.
    Protection is measured in delivery-day equivalents, not a calibrated service
    level. Preform inventories require yields and their own packaging.
    """
    anio = calendario["anio"]
    inicio = date(anio, 1, 1)
    dias = {
        inicio + timedelta(days=i) for i in range((date(anio + 1, 1, 1) - inicio).days)
    }
    festivos = {
        date.fromisoformat(d)
        for d in calendario["regiones"][config["region_cliente"]]
        + config["festivos_locales"]
    }
    if not festivos <= dias:
        raise ValueError("Festivos fuera del año de comparación")
    laborables = {d for d in dias if d.weekday() < 5} - festivos
    desde, hasta = map(date.fromisoformat, calendario["cierres"]["BASE"])
    if desde > hasta or desde not in dias or hasta not in dias:
        raise ValueError("Cierre inválido")
    cierre = {d for d in dias if desde <= d <= hasta}
    demanda = config["demanda_anual_por_familia"]
    piezas = config["piezas_por_bastidor"]
    contingencias = config["contingencias_reposiciones_diarias"]
    if demanda <= 0 or piezas <= 0 or any(k <= 0 for k in contingencias):
        raise ValueError("Demanda, capacidad y contingencias deben ser positivas")
    familias = len(config["familias"])
    if familias == 0 or familias != len(set(config["familias"])):
        raise ValueError("Las familias deben ser distintas y no vacías")
    huella = Fraction(
        config["base_bastidor_mm"][0] * config["base_bastidor_mm"][1], 1_000_000
    )

    def bloque(cantidad):
        bastidores = ceil(cantidad / piezas)
        return {
            "piezas_por_familia": float(cantidad),
            "piezas_enteras_necesarias_por_familia": ceil(cantidad),
            "bastidores_por_familia": bastidores,
            "huella_ambas_familias_m2": float(huella * bastidores * familias),
        }

    escenarios = []
    for nombre, entregas in (
        ("ENTREGAS_CONTINUADAS", laborables),
        ("ENTREGAS_INTERRUMPIDAS", laborables - cierre),
    ):
        if not entregas:
            raise ValueError("Escenario sin fechas de entrega")
        diaria = Fraction(demanda, len(entregas))
        reserva = diaria * len(entregas & cierre)
        escenarios.append(
            {
                "escenario": nombre,
                "jornadas_entrega": len(entregas),
                "piezas_por_jornada_media_y_familia": float(diaria),
                "demanda_anual_por_familia": demanda,
                "fechas_entrega_durante_cierre": [
                    d.isoformat() for d in sorted(entregas & cierre)
                ],
                "reserva_cierre": bloque(reserva),
                "proteccion_reposicion": [
                    {
                        "reposiciones_diarias_perdidas": k,
                        "proteccion_aislada": bloque(k * diaria),
                        "reserva_mas_proteccion_si_coinciden": bloque(
                            reserva + k * diaria
                        ),
                    }
                    for k in contingencias
                ],
            }
        )
    return {
        "estado": config["estado"],
        "escenario_produccion": f"V{demanda}",
        "anio": anio,
        "municipio_cliente_hipotetico": config["municipio_cliente"],
        "hipotesis": config["hipotesis"],
        "limite": config["limite"],
        "redondeo": "Techo de la cantidad total por familia / piezas por bastidor; no suma de techos diarios.",
        "stock_ciclo_wip_vacios_y_preformas": None,
        "escenarios": escenarios,
    }


def main():
    """Carga las entradas y guarda los escenarios de reserva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    config = _datos_sqlite.load(args.entrada)
    calendario_path = ROOT / config["calendario_productivo"]
    calendario = _datos_sqlite.load(calendario_path)
    resultado = calcular(config, calendario)
    resultado["trazabilidad"] = {
        "sha256_entradas": {
            p.relative_to(ROOT).as_posix(): hashlib.sha256(
                _datos_sqlite.read_bytes(p)
            ).hexdigest()
            for p in (args.entrada.resolve(), calendario_path)
        },
        "sha256_codigo": hashlib.sha256(
            _datos_sqlite.read_bytes(Path(__file__))
        ).hexdigest(),
        "fuentes_festivos": [config["fuente_local"], config["fuente_regional"]],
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
    for fila in resultado["escenarios"]:
        print(
            f"{fila['escenario']}: {fila['jornadas_entrega']} jornadas; "
            f"reserva {fila['reserva_cierre']['piezas_por_familia']:g} piezas/familia; "
            f"huella {fila['reserva_cierre']['huella_ambas_familias_m2']:g} m2"
        )


if __name__ == "__main__":
    main()
