"""Count nominal opening days for one year of site calendars.

Read a JSON configuration of municipalities, holiday dates, and closure
windows. A date that is both a holiday and a closure is removed once from
the weekday openings. The result does not check that a local list is
legally complete, and it does not infer staffing or shift feasibility.
"""

import argparse
from datetime import date, timedelta
from pathlib import Path

import almacen_datos as datos


def intervalo(inicio, fin):
    """Build the inclusive set of dates from the start through the end.

    Both arguments are ISO calendar dates. The end date belongs to the set.
    An inverted span is rejected. Weekends and holidays are not classified
    in this function.

    Args:
        inicio: First date, inclusive, as YYYY-MM-DD text.
        fin: Last date, inclusive, as YYYY-MM-DD text.

    Returns:
        Set of datetime.date values for every calendar day in the span.

    Raises:
        ValueError: A string is not an ISO date, or fin is before inicio.
        TypeError: A boundary is not a string.
    """
    primero, ultimo = date.fromisoformat(inicio), date.fromisoformat(fin)
    if ultimo < primero:
        raise ValueError("Intervalo invertido")
    return {primero + timedelta(days=i) for i in range((ultimo - primero).days + 1)}


def calcular(configuracion):
    """Count nominal weekday openings for each site and closure scenario.

    The configuration names one year, spaces with candidate municipalities,
    twelve regional dates and two local dates inside that year, closure
    windows, the number of shifts, nominal hours per shift, and annual
    volumes by family. Monday-to-Friday dates are the only opening
    candidates. A date that falls in both a holiday set and a closure is
    subtracted once. Hours equal opening days times shifts times nominal
    hours per shift, and each family volume is divided by those hours. A
    space listed with more than one municipality is not marked as attributed
    to a single municipality. Source status and limits are copied and are
    not checked against an external calendar.

    Args:
        configuracion: Mapping with anio, espacios, municipios, regiones,
            cierres, turnos_dia, horas_nominales_turno,
            volumenes_por_familia, fuentes, and limite_comun.

    Returns:
        Mapping with the year, the shared limit, and a calendarios list of
        opening days, nominal hours, laborable dates without opening, and
        pieces per nominal hour.

    Raises:
        ValueError: A date is not ISO, a municipality does not have twelve
            regional dates and two local dates inside the year, or a closure
            leaves the year.
        KeyError: A required configuration field is missing.
        TypeError: A date value is not a string.
        ZeroDivisionError: A scenario has no nominal opening hours.
    """
    anio = configuracion["anio"]
    fechas = intervalo(f"{anio}-01-01", f"{anio}-12-31")
    laborables = {d for d in fechas if d.weekday() < 5}
    salida = []
    for espacio, municipios in configuracion["espacios"].items():
        for municipio in municipios:
            ficha = configuracion["municipios"][municipio]
            autonomicos = {
                date.fromisoformat(d) for d in configuracion["regiones"][ficha["region"]]
            }
            locales = {date.fromisoformat(d) for d in ficha["fechas"]}
            if len(autonomicos) != 12 or len(locales) != 2 or not autonomicos | locales <= fechas:
                raise ValueError(f"Fechas inválidas para {municipio}")
            for escenario, limites in configuracion["cierres"].items():
                cierre = intervalo(*limites)
                if not cierre <= fechas:
                    raise ValueError("Cierre fuera del año")
                sin_apertura = laborables & (autonomicos | locales | cierre)
                abiertas = laborables - sin_apertura
                horas = (
                    len(abiertas)
                    * configuracion["turnos_dia"]
                    * configuracion["horas_nominales_turno"]
                )
                salida.append(
                    {
                        "espacio_id": espacio,
                        "municipio_posible": municipio,
                        "municipio_atribuido": len(municipios) == 1,
                        "escenario_calendario": escenario,
                        "estado_fuente_local": ficha["estado"],
                        "laborables_brutos": len(laborables),
                        "cierre_laborables": len(laborables & cierre),
                        "festivos_laborables_fuera_cierre": len(
                            laborables & (autonomicos | locales) - cierre
                        ),
                        "sin_apertura_laborables": [d.isoformat() for d in sorted(sin_apertura)],
                        "dias_apertura_nominal": len(abiertas),
                        "horas_apertura_nominal": horas,
                        "demanda_buena_por_hora_nominal": [
                            {
                                "piezas_anuales_por_familia": volumen,
                                "piezas_por_hora": volumen / horas,
                            }
                            for volumen in configuracion["volumenes_por_familia"]
                        ],
                        "limite": ficha["limite"],
                    }
                )
    return {"anio": anio, "limite": configuracion["limite_comun"], "calendarios": salida}


def main():
    """Write the calendar JSON for one configuration file.

    The command takes an input JSON path and a required --salida path. An
    existing output file is left in place. The written object adds
    trazabilidad with the input path and the SHA-256 digests of the input
    and of this script. Each calendar row is also printed as one line. The
    help text is this module's docstring.

    Raises:
        SystemExit: The command line omits a required argument.
        FileExistsError: The output path already exists.
        json.JSONDecodeError: The input text is not a JSON value.
        ValueError: The configuration dates are rejected.
        KeyError: A required configuration field is missing.
        ZeroDivisionError: A scenario has no nominal opening hours.
        OSError: The input cannot be read or the output cannot be written.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    argumentos = parser.parse_args()
    if datos.exists(argumentos.salida):
        raise FileExistsError("La salida existente se conserva; elija otra ruta")
    resultado = calcular(datos.load(argumentos.entrada))
    resultado["trazabilidad"] = {
        "entrada": argumentos.entrada.as_posix(),
        "sha256_entrada": datos.digest(argumentos.entrada),
        "sha256_codigo": datos.digest(Path(__file__)),
    }
    argumentos.salida.parent.mkdir(parents=True, exist_ok=True)
    datos.save(
        argumentos.salida, resultado, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    for fila in resultado["calendarios"]:
        print(
            f"{fila['espacio_id']} | {fila['municipio_posible']} | {fila['escenario_calendario']} | "
            f"{fila['dias_apertura_nominal']} días / {fila['horas_apertura_nominal']} h nominales | "
            f"{fila['estado_fuente_local']}"
        )


if __name__ == "__main__":
    main()
