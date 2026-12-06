"""Deriva la cadencia de referencia desde volumen y calendario declarados."""

import argparse
import hashlib
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_calendario_emplazamiento import calcular


def derivar(configuracion):
    """Deriva el intervalo objetivo por familia desde la apertura nominal BASE."""
    calendario = calcular(configuracion)
    volumen = configuracion["volumen_referencia_por_familia"]
    if isinstance(volumen, bool) or not isinstance(volumen, int) or volumen <= 0:
        raise ValueError("Volumen de referencia entero positivo requerido")
    filas = []
    for fila in calendario["calendarios"]:
        if fila["escenario_calendario"] != "BASE":
            continue
        horas = fila["horas_apertura_nominal"]
        filas.append(
            {
                "espacio_id": fila["espacio_id"],
                "municipio_posible": fila["municipio_posible"],
                "municipio_atribuido": fila["municipio_atribuido"],
                "estado_fuente_local": fila["estado_fuente_local"],
                "escenario_calendario": "BASE",
                "piezas_buenas_objetivo_anuales_por_familia": volumen,
                "dias_apertura_nominal": fila["dias_apertura_nominal"],
                "horas_nominales": horas,
                "segundos_entre_piezas_buenas_objetivo": 3600 * horas / volumen,
            }
        )
    return {
        "escenario_produccion": f"V{volumen}",
        "anio": calendario["anio"],
        "cadencias": filas,
        "limite": "Objetivo medio por familia sobre la apertura nominal BASE; "
        "no es ciclo de equipo ni acredita capacidad o pérdidas. "
        "Se conservan las atribuciones municipales y sus fuentes provisionales.",
    }


def main():
    """Lee el calendario y guarda las cadencias."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    resultado = derivar(_datos_sqlite.load(args.entrada))
    resultado["trazabilidad"] = {
        "entrada": args.entrada.as_posix(),
        "sha256_entrada": hashlib.sha256(
            _datos_sqlite.read_bytes(args.entrada)
        ).hexdigest(),
        "sha256_codigo": hashlib.sha256(
            _datos_sqlite.read_bytes(Path(__file__))
        ).hexdigest(),
        "sha256_calendario": hashlib.sha256(
            _datos_sqlite.read_bytes(
                _datos_sqlite.ROOT
                / "scripts/emplazamiento/calcular_calendario_emplazamiento.py"
            )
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
    print(f"{len(resultado['cadencias'])} objetivos BASE; capacidad sin acreditar")


if __name__ == "__main__":
    main()
