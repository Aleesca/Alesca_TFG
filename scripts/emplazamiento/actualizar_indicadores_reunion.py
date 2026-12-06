"""Aplica las rubricas de humedad, seguridad provincial y apoyo a implantacion."""

import gzip
import hashlib
import json
import math
from datetime import date, timedelta
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
HUMIDITY = "data/emplazamiento/humedad-era5-1991-2020.json.gz"
SECURITY = "data/emplazamiento/seguridad-provincial.json"
GOVERNMENT = "data/emplazamiento/facilidad-gubernamental.json"
WASTE = "data/emplazamiento/residuos-seguridad.json"
HUMIDITY_SOURCES = [
    HUMIDITY,
]
POINT_IDENTITIES = {
    "A Reigosa P-08": "ESP-GAL-03",
}
GOV_NAME = "Facilidad gubernamental para la implantación industrial"


def humedad_media(response):
    """Exige todos los dias y la misma unidad; nunca completa huecos con medias."""
    first, last = date(1991, 1, 1), date(2020, 12, 31)
    expected = [
        (first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)
    ]
    daily = response["daily"]
    values = daily["relative_humidity_2m_mean"]
    if daily["time"] != expected or len(values) != len(expected):
        raise ValueError("Periodo de humedad incompleto o desordenado")
    if (
        response["daily_units"]["relative_humidity_2m_mean"] != "%"
        or response["utc_offset_seconds"] != 0
    ):
        raise ValueError("Unidad o zona horaria de humedad distinta")
    if any(
        isinstance(v, bool)
        or not isinstance(v, (float, int))
        or not math.isfinite(v)
        or not 0 <= v <= 100
        for v in values
    ):
        raise ValueError("Humedad ausente o fuera de rango")
    return sum(values) / len(values)


def tasa_robos(casos, poblacion):
    """Hechos registrados por 1.000 residentes, no probabilidad de robo industrial."""
    if (
        any(isinstance(v, bool) or not isinstance(v, int) for v in (casos, poblacion))
        or casos < 0
        or poblacion <= 0
    ):
        raise ValueError("Recuento o poblacion invalidos")
    return 1000 * casos / poblacion


def servicios_publicos(dimensiones):
    """Acreditado suma 25; desconocido conserva [0,25]; ausencia probada suma 0."""
    if len(dimensiones) != 4 or any(
        d["estado"] not in {"confirmado", "desconocido", "ausencia_probada"}
        for d in dimensiones
    ):
        raise ValueError("Se requieren cuatro dimensiones y estados validos")
    if any(d["estado"] == "confirmado" and not d.get("fuentes") for d in dimensiones):
        raise ValueError("Servicio confirmado sin evidencia")
    return [
        25 * sum(d["estado"] == "confirmado" for d in dimensiones),
        25 * sum(d["estado"] != "ausencia_probada" for d in dimensiones),
    ]


def humedades_activas(identities):
    """Asocia cada serie por identidad explícita, nunca por posición de sustitución."""
    records = {}
    for path in HUMIDITY_SOURCES:
        with gzip.open(ROOT / path, "rt", encoding="utf-8") as stream:
            weather = json.load(stream)
        metadata = weather["metadata"]
        if (
            metadata["model"] != "era5"
            or metadata["timezone"] != "UTC"
            or metadata["variable"] != "daily.relative_humidity_2m_mean"
            or len(metadata["requested_points"]) != len(weather["responses"])
        ):
            raise ValueError("Modelo o cobertura de humedad distintos")
        for point, response in zip(
            metadata["requested_points"], weather["responses"], strict=True
        ):
            if response["requested_point"] != point:
                raise ValueError("Punto distinto de la consulta de humedad")
            identity = point.get("espacio_id") or POINT_IDENTITIES[point["name"]]
            if identity in records:
                raise ValueError("Serie de humedad duplicada para una identidad")
            records[identity] = (path, metadata, response)
    if set(identities) - records.keys():
        raise ValueError("Falta una serie propia de humedad para la candidatura")
    register = _datos_sqlite.load(
        ROOT / "data/emplazamiento/identificacion-inmuebles.json"
    )
    parcels = {row["id"]: row for row in register["inmuebles"]}
    for identity in identities:
        point = records[identity][2]["requested_point"]
        reference = parcels[identity]
        if "latitud" not in reference:
            reference = reference["unidad_catastral_consultada"]
        if point.get("espacio_id", identity) != identity or any(
            not math.isclose(point[field], reference[key], abs_tol=1e-9)
            for field, key in (("latitude", "latitud"), ("longitude", "longitud"))
        ):
            raise ValueError("La humedad no corresponde al punto propio del inmueble")
    return {identity: records[identity] for identity in identities}


def main():
    """Recalcula las notas nuevas y enlaza evidencia resoluble de cada parcela."""

    def read(path):
        return _datos_sqlite.load(ROOT / path)

    security, government, waste = read(SECURITY), read(GOVERNMENT), read(WASTE)
    matrix = read("data/emplazamiento/comparacion-criterios.json")
    identities = read("data/emplazamiento/preseleccion.json")["finalistas"]
    if len(matrix["parcelas"]) != len(identities) or {
        p["espacio_id"] for p in matrix["parcelas"]
    } != set(identities):
        raise ValueError("Identidades de alternativas distintas")
    weather = humedades_activas(identities)
    result = {"humedad": [], "seguridad": [], "facilidad_gubernamental": []}
    for site in identities:
        humidity_path, metadata, response = weather[site]
        point = response["requested_point"]
        average = humedad_media(response)
        h = {
            "espacio_id": site,
            "humedad_relativa_media_pct": average,
            "dias": len(response["daily"]["time"]),
            "periodo": ["1991-01-01", "2020-12-31"],
            "punto_solicitado_lat_lon": [point["latitude"], point["longitude"]],
            "punto_rejilla_lat_lon": [response["latitude"], response["longitude"]],
            "nota": 100 - average,
        }
        s = next(r for r in security["provincias"] if r["espacio_id"] == site)
        rate = tasa_robos(s["hechos_2025"], s["poblacion_2025"])
        crime = {
            **s,
            "tasa_por_1000_habitantes": rate,
            "nota": max(0, 100 * (1 - rate / security["tasa_saturacion_rubrica"])),
        }
        g = next(r for r in government["territorios"] if site in r["espacios"])
        gov = {
            "espacio_id": site,
            "territorio": g["territorio"],
            "dimensiones": g["dimensiones"],
            "nota": servicios_publicos(g["dimensiones"]),
        }
        result["humedad"].append(h)
        result["seguridad"].append(crime)
        result["facilidad_gubernamental"].append(gov)
        p = next(r for r in matrix["parcelas"] if r["espacio_id"] == site)
        for name, value, path, measure, limit, consulted in (
            (
                "Meteorología",
                h["nota"],
                humidity_path,
                h,
                "Media ERA5 de celda; no microclima ni modelo de corrosion o paradas. Menor humedad como preferencia de estudio, sin afirmar un optimo tecnico.",
                metadata.get("fecha_consulta"),
            ),
            (
                "Seguridad",
                crime["nota"],
                SECURITY,
                crime,
                security["limite"],
                security["fecha_consulta"],
            ),
            (
                GOV_NAME,
                gov["nota"],
                GOVERNMENT,
                gov,
                government["limite"],
                government["fecha_consulta"],
            ),
        ):
            entry = next(e for e in p["evaluaciones"] if e["criterio"] == name)
            entry.update(
                nota_o_intervalo=value,
                estado="indicador_actualizado_rubrica_propuesta_revisable",
            )
            evidence = next(
                e for e in p["evidencia_criterios"] if e["criterio"] == name
            )
            category = {
                "Meteorología": "humedad",
                "Seguridad": "seguridad",
                GOV_NAME: "facilidad_gubernamental",
            }[name]
            evidence.update(
                evidencia=[
                    {
                        "archivo": "data/emplazamiento/resultados/indicadores-reunion.json",
                        "selector": f"{category}[espacio_id={site}]",
                        "entrada": path,
                        "consulta": consulted,
                    }
                ],
                medida=measure,
                pendiente=limit,
            )
        residual = next(
            (
                r
                for r in waste["gestion_residuos_por_inmueble"]
                if r["inmueble_id"] == site
            ),
            None,
        )
        if residual is not None:
            evidence = next(
                e
                for e in p["evidencia_criterios"]
                if e["criterio"] == "Gestión de residuos"
            )
            evidence["medida"] = residual
    paths = [
        *HUMIDITY_SOURCES,
        "data/emplazamiento/preseleccion.json",
        SECURITY,
        GOVERNMENT,
        WASTE,
        "scripts/emplazamiento/actualizar_indicadores_reunion.py",
    ]
    result["huellas_sha256"] = {
        p: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / p)).hexdigest() for p in paths
    }
    for path, value in (
        ("data/emplazamiento/resultados/indicadores-reunion.json", result),
        ("data/emplazamiento/comparacion-criterios.json", matrix),
    ):
        _datos_sqlite.save(
            ROOT / path,
            value,
            ensure_ascii=False,
            indent=2,
            encoding="utf-8",
            suffix="\n",
        )


if __name__ == "__main__":
    main()
