"""Deriva la cadencia de referencia desde volumen y calendario declarados."""

import argparse
import hashlib
import json
from pathlib import Path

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
    """Lee el calendario y guarda las cadencias junto con sus huellas de origen."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    resultado = derivar(json.loads(args.entrada.read_text(encoding="utf-8")))
    resultado["trazabilidad"] = {
        "entrada": args.entrada.as_posix(),
        "sha256_entrada": hashlib.sha256(args.entrada.read_bytes()).hexdigest(),
        "sha256_codigo": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "sha256_calendario": hashlib.sha256(
            Path(__file__)
            .with_name("calcular_calendario_emplazamiento.py")
            .read_bytes()
        ).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(resultado['cadencias'])} objetivos BASE; capacidad sin acreditar")


if __name__ == "__main__":
    main()
