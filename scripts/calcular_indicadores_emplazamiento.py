"""Indicadores geograficos reproducibles del subconjunto con datos propios."""

import hashlib
import math
from datetime import date, timedelta
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "data/emplazamiento/identificacion-inmuebles.json"
ROADS = "data/emplazamiento/red-logistica.json"
WEATHER = "data/emplazamiento/humedad-era5-1991-2020.json.gz"
HUMIDITY_SUMMARY = "data/emplazamiento/humedad-era5-1991-2020-resumen.json"


def road_indicators(data, ids):
    """Conserva direccion de los arcos y detecta matrices o identidades desfasadas."""
    nodes = data["nodos"]
    index = {node["id"]: i for i, node in enumerate(nodes)}
    if len(index) != len(nodes):
        raise ValueError("Nodos duplicados")
    if {k for k in index if k.startswith("ESP-")} != set(ids):
        raise ValueError("Los nodos no corresponden al inventario vigente")
    matrix = data["matriz_osrm"]
    size = len(nodes)
    if matrix["code"] != "Ok" or any(
        len(matrix[key]) != size or any(len(row) != size for row in matrix[key])
        for key in ("distances", "durations")
    ):
        raise ValueError("Matriz vial incompleta")
    if any(len(matrix[key]) != size for key in ("sources", "destinations")):
        raise ValueError("Ajustes a red incompletos")

    def distance(source, destination):
        """Lee metros dirigidos; una ruta desconocida no se convierte en cero."""
        value = matrix["distances"][index[source]][index[destination]]
        if value is None:
            return None
        if not math.isfinite(value) or value < 0:
            raise ValueError("Distancia invalida")
        return value / 1000

    def local_access(site, entity, j):
        """Mantiene desconocido un tiempo ausente, sin crear cobertura ficticia."""
        outbound = matrix["durations"][index[site]][j]
        inbound = matrix["durations"][j][index[site]]
        maximum = (
            None if outbound is None or inbound is None else max(outbound, inbound)
        )
        return {
            "nodo_entidad": entity["id"],
            "tipo_posicion": entity["tipo"],
            "ida_estimada_min": None if outbound is None else outbound / 60,
            "vuelta_estimada_min": None if inbound is None else inbound / 60,
            "maximo_ida_vuelta_estimado_min": None if maximum is None else maximum / 60,
            "ambito_90_min_en_ambas_direcciones": None
            if maximum is None
            else maximum <= 5400,
            "ambito_60_min_en_ambas_direcciones": None
            if maximum is None
            else maximum <= 3600,
        }

    rows = []
    for site in ids:
        inbound = [distance("SUM-OU", site), distance("SUM-PV", site)]
        scenarios = []
        for scenario, target in (("BASE", "DST-ES"), ("DESTINO_EUROPEO", "DST-EU")):
            arcs = [*inbound, distance(site, target)]
            complete = all(v is not None for v in arcs)
            scenarios.append(
                {
                    "escenario": scenario,
                    "destino": target,
                    "arcos_km": arcs,
                    "indice_media_tres_arcos_km": sum(arcs) / 3 if complete else None,
                    "sensibilidad_peso_destino": [
                        {
                            "peso_destino": w,
                            "peso_cada_origen": (1 - w) / 2,
                            "indice_km": (1 - w) / 2 * sum(inbound) + w * arcs[2]
                            if complete
                            else None,
                        }
                        for w in (0.25, 0.5, 0.75)
                    ],
                }
            )
        rows.append({"espacio_id": site, "escenarios": scenarios})
    for row in rows:
        for scenario in row["escenarios"]:
            vector = scenario["arcos_km"]
            dominated_by = []
            if all(v is not None for v in vector):
                for other in rows:
                    if other["espacio_id"] == row["espacio_id"]:
                        continue
                    candidate = next(
                        s["arcos_km"]
                        for s in other["escenarios"]
                        if s["escenario"] == scenario["escenario"]
                    )
                    if (
                        all(v is not None for v in candidate)
                        and all(a <= b for a, b in zip(candidate, vector, strict=True))
                        and any(a < b for a, b in zip(candidate, vector, strict=True))
                    ):
                        dominated_by.append(other["espacio_id"])
            scenario["dominado_en_los_tres_arcos_por"] = dominated_by
    return {
        "orden_arcos": [
            "Ourense a parcela",
            "Aretxabaleta a parcela",
            "Parcela a destino",
        ],
        "perfil": data["perfil"],
        "nodos_y_ajustes": [
            {
                "id": node["id"],
                "tipo": node["tipo"],
                "posicion_solicitada_lon_lat": [node["longitud"], node["latitud"]],
                "posicion_ajustada_lon_lat": matrix["sources"][i]["location"],
                "desplazamiento_a_red_m": matrix["sources"][i]["distance"],
            }
            for i, node in enumerate(nodes)
        ],
        "parcelas": rows,
        "accesibilidad_ecosistema": [
            {
                "espacio_id": site,
                "entidades": [
                    local_access(site, entity, j)
                    for j, entity in enumerate(nodes)
                    if entity["id"].startswith("ECO-") or entity["id"] == "DST-ES"
                ],
            }
            for site in ids
        ],
        "limite_ecosistema": "Tiempos indicativos driving para delimitar un ambito comun, no respuesta de proveedor ni plazo de camion. La posicion de plaza o nucleo no es el portal de la empresa; DST-ES sigue siendo referencia municipal de Valladolid, no puerta industrial. Una entidad no encontrada o no incluida no se considera inexistente.",
        "accesibilidad_formacion": [
            {
                "espacio_id": site,
                "centros": [
                    local_access(site, entity, j)
                    for j, entity in enumerate(nodes)
                    if entity["id"].startswith("FOR-")
                ],
            }
            for site in ids
        ],
        "accesibilidad_residuos": [
            {
                "espacio_id": site,
                "gestores": [
                    local_access(site, entity, j)
                    for j, entity in enumerate(nodes)
                    if entity["id"].startswith("RES-")
                ],
            }
            for site in ids
        ],
        "limite_residuos": "Tiempos indicativos driving en ambos sentidos frente al umbral comun de 90 minutos para gestores con inscripcion pública verificada; no acreditan aceptacion contractual, capacidad disponible ni clasificacion definitiva del residuo del proceso.",
        "limite": data["limitaciones"],
        "regla_indices": "Medias y ponderaciones de arcos son convenciones geograficas de estudio, no frecuencias, costes, tonelada-km o flujos contratados. Se conserva cada arco; ningun indice acredita plazo o ruta legal de pesados. La dominancia es solo de esta matriz de distancias y no una eleccion de emplazamiento.",
    }


def weather_events(daily):
    """Cuenta la union diaria de calor, helada o lluvia sin duplicar episodios."""
    keys = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum")
    dates = daily["time"]
    if any(len(daily[k]) != len(dates) for k in keys):
        raise ValueError("Variables climaticas de distinta longitud")
    first, last = date(1991, 1, 1), date(2020, 12, 31)
    expected = [
        (first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)
    ]
    if dates != expected:
        raise ValueError("Periodo climatico incompleto o desordenado")
    counts = [0, 0, 0]
    union = uncertain = 0
    for values in zip(*(daily[k] for k in keys), strict=True):
        if any(v is not None and not math.isfinite(v) for v in values):
            raise ValueError("Valor climatico no finito")
        flags = [
            None if values[0] is None else values[0] >= 35,
            None if values[1] is None else values[1] < 0,
            None if values[2] is None else values[2] >= 50,
        ]
        for i, flag in enumerate(flags):
            counts[i] += flag is True
        if any(flag is True for flag in flags):
            union += 1
        elif any(flag is None for flag in flags):
            uncertain += 1
    return {
        "dias_periodo": len(dates),
        "dias_calor_35_o_mas": counts[0],
        "dias_helada_menos_0": counts[1],
        "dias_precipitacion_50_o_mas": counts[2],
        "dias_union_confirmados": union,
        "dias_evento_desconocido": uncertain,
        "intervalo_dias_evento_por_ano": [union / 30, (union + uncertain) / 30],
    }


def climate_indicators(data, ids):
    """Verifica un modelo y periodo comun antes de resumir las series propias."""
    rows = data["series"]
    if len(rows) != len(ids) or {r["espacio_id"] for r in rows} != set(ids):
        raise ValueError("Series climaticas no corresponden al inventario")
    if data["modelo"] != "ERA5" or data["periodo"] != ["1991-01-01", "2020-12-31"]:
        raise ValueError("Modelo o periodo climatico distinto")
    results = []
    for row in rows:
        response = row["respuesta"]
        units = response["daily_units"]
        if (
            units["temperature_2m_max"] != "°C"
            or units["temperature_2m_min"] != "°C"
            or units["precipitation_sum"] != "mm"
        ):
            raise ValueError("Unidades climaticas incompatibles")
        results.append(
            {
                "espacio_id": row["espacio_id"],
                "punto_solicitado_lat_lon": row["punto_solicitado"],
                "punto_devuelto_lat_lon": [response["latitude"], response["longitude"]],
                **weather_events(response["daily"]),
            }
        )
    return {
        "parcelas": results,
        "fuente": data["fuente"],
        "modelo": data["modelo"],
        "resolucion_grados": data["resolucion_grados"],
        "periodo": data["periodo"],
        "limite": data["limite"],
    }


def humidity_reading(humidity):
    """Keep mean humidity and the series path.

    Args:
        humidity: Meteorology block with one row per active site.

    Returns:
        Means, period, and the gzip that stores each daily series.
    """
    return {
        "variable": humidity["variable"],
        "periodo": humidity["periodo"],
        "resolucion_grados": humidity["resolucion_grados"],
        "limite": humidity["limite"],
        "parcelas": [
            {
                "espacio_id": row["espacio_id"],
                "nombre": row["punto_solicitado"].get("name"),
                "humedad_relativa_media_pct": row["humedad_relativa_media_pct"],
                "archivo_serie_propia": row["archivo_serie_propia"],
            }
            for row in humidity["parcelas"]
        ],
    }


def main():
    """Guarda medidas sin alterar notas, pesos ni declarar aptitud de la planta."""
    register = _datos_sqlite.load(ROOT / REGISTER)
    ids = [r["id"] for r in register["inmuebles"]]
    roads = _datos_sqlite.load(ROOT / ROADS)
    from actualizar_indicadores_reunion import (
        HUMIDITY_SOURCES,
        humedad_media,
        humedades_activas,
    )

    climate = humedades_activas(ids)
    humidity = {
        "fuentes": {path: metadata for path, metadata, _ in climate.values()},
        "variable": "Humedad relativa media a 2 m, %",
        "periodo": ["1991-01-01", "2020-12-31"],
        "resolucion_grados": 0.25,
        "parcelas": [
            {
                "espacio_id": identity,
                "humedad_relativa_media_pct": humedad_media(climate[identity][2]),
                "punto_solicitado": climate[identity][2]["requested_point"],
                "punto_rejilla_lat_lon": [
                    climate[identity][2]["latitude"],
                    climate[identity][2]["longitude"],
                ],
                "archivo_serie_propia": climate[identity][0],
            }
            for identity in ids
        ],
        "limite": "Reanalisis en celda, no microclima de parcela. Calor, helada y lluvia intensa quedan fuera de la valoracion.",
    }
    result = {
        "logistica": road_indicators(roads, ids),
        "meteorologia": humidity,
        "huellas_sha256": {
            path: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()
            for path in [
                REGISTER,
                ROADS,
                *HUMIDITY_SOURCES,
                *roads.get("consultas_valcorba", []),
                "scripts/actualizar_indicadores_reunion.py",
                Path(__file__).relative_to(ROOT).as_posix(),
            ]
        },
    }
    _datos_sqlite.save(
        ROOT / "data/emplazamiento/resultados/indicadores-emplazamiento.json",
        result,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    _datos_sqlite.save(
        ROOT / HUMIDITY_SUMMARY,
        humidity_reading(humidity),
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )


if __name__ == "__main__":
    main()
