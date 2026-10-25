"""Comprobaciones de direccion vial, datos ausentes y union de episodios."""

import importlib.util
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "indicadores", ROOT / "scripts/calcular_indicadores_emplazamiento.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def sample_roads():
    """Matriz asimetrica artificial que permite detectar origen/destino invertidos."""
    ids = ["SUM-OU", "SUM-PV", "DST-ES", "DST-EU", "ESP-TEST"]
    nodes = [
        {"id": key, "tipo": "artificial", "latitud": i, "longitud": i}
        for i, key in enumerate(ids)
    ]
    matrix = [
        [0 if i == j else (10 * i + j) * 1000 for j in range(5)] for i in range(5)
    ]
    points = [{"location": [i, i], "distance": 0} for i in range(5)]
    return {
        "nodos": nodes,
        "perfil": "driving",
        "limitaciones": "Solo prueba artificial",
        "matriz_osrm": {
            "code": "Ok",
            "distances": matrix,
            "durations": [[v * 0.06 for v in row] for row in matrix],
            "sources": points,
            "destinations": points,
        },
    }


def test_direccion_arcos_y_ruta_desconocida():
    data = sample_roads()
    result = M.road_indicators(data, ["ESP-TEST"])
    base, europe = result["parcelas"][0]["escenarios"]
    assert base["arcos_km"] == [4, 14, 42]
    assert base["indice_media_tres_arcos_km"] == 20
    assert europe["arcos_km"] == [4, 14, 43]
    data["matriz_osrm"]["distances"][4][2] = None
    data["matriz_osrm"]["durations"][4][2] = None
    result = M.road_indicators(data, ["ESP-TEST"])
    assert result["parcelas"][0]["escenarios"][0]["indice_media_tres_arcos_km"] is None
    assert (
        result["accesibilidad_ecosistema"][0]["entidades"][0][
            "ambito_90_min_en_ambas_direcciones"
        ]
        is None
    )


def test_rechaza_matriz_desalineada():
    data = sample_roads()
    data["matriz_osrm"]["distances"].pop()
    with pytest.raises(ValueError, match="Matriz vial incompleta"):
        M.road_indicators(data, ["ESP-TEST"])


def test_formacion_no_usa_radio_de_proveedores_y_respeta_ambos_sentidos():
    data = sample_roads()
    data["nodos"].append(
        {"id": "FOR-TEST", "tipo": "artificial", "latitud": 5, "longitud": 5}
    )
    matrix = data["matriz_osrm"]
    for key in ("distances", "durations"):
        for row in matrix[key]:
            row.append(0)
        matrix[key].append([0] * 6)
    for key in ("sources", "destinations"):
        matrix[key] = [
            *matrix[key],
            {"location": [5, 5], "distance": 0},
        ]
    matrix["durations"][4][5] = 3600
    matrix["durations"][5][4] = 3660
    result = M.road_indicators(data, ["ESP-TEST"])
    centre = result["accesibilidad_formacion"][0]["centros"][0]
    assert centre["ambito_90_min_en_ambas_direcciones"] is True
    assert centre["ambito_60_min_en_ambas_direcciones"] is False
    matrix["durations"][5][4] = None
    result = M.road_indicators(data, ["ESP-TEST"])
    assert (
        result["accesibilidad_formacion"][0]["centros"][0][
            "ambito_60_min_en_ambas_direcciones"
        ]
        is None
    )


def test_residuos_respeta_ambos_sentidos_a_90_minutos():
    """Comprueba el umbral de 90 minutos en ambos sentidos para gestores RES-*."""
    data = sample_roads()
    data["nodos"].append(
        {"id": "RES-TEST", "tipo": "artificial", "latitud": 5, "longitud": 5}
    )
    matrix = data["matriz_osrm"]
    for key in ("distances", "durations"):
        for row in matrix[key]:
            row.append(0)
        matrix[key].append([0] * 6)
    for key in ("sources", "destinations"):
        matrix[key] = [
            *matrix[key],
            {"location": [5, 5], "distance": 0},
        ]
    matrix["durations"][4][5] = 5400
    matrix["durations"][5][4] = 5400
    result = M.road_indicators(data, ["ESP-TEST"])
    manager = result["accesibilidad_residuos"][0]["gestores"][0]
    assert manager["ambito_90_min_en_ambas_direcciones"] is True
    matrix["durations"][5][4] = 5460
    result = M.road_indicators(data, ["ESP-TEST"])
    assert (
        result["accesibilidad_residuos"][0]["gestores"][0][
            "ambito_90_min_en_ambas_direcciones"
        ]
        is False
    )


def test_resumen_de_humedad_conserva_la_media():
    full = json.loads(
        (ROOT / "results/emplazamiento/indicadores-emplazamiento.json").read_text(
            encoding="utf-8"
        )
    )
    saved = json.loads((ROOT / M.HUMIDITY_SUMMARY).read_text(encoding="utf-8"))
    assert saved == M.humidity_reading(full["meteorologia"])


def test_union_climatica_no_duplica_y_acota_ausentes():
    first = date(1991, 1, 1)
    size = (date(2020, 12, 31) - first).days + 1
    daily = {
        "time": [(first + timedelta(days=i)).isoformat() for i in range(size)],
        "temperature_2m_max": [20.0] * size,
        "temperature_2m_min": [10.0] * size,
        "precipitation_sum": [0.0] * size,
    }
    daily["temperature_2m_max"][0] = 35
    daily["temperature_2m_min"][0] = -1
    daily["precipitation_sum"][0] = 50
    daily["temperature_2m_max"][1] = None
    result = M.weather_events(daily)
    assert result["dias_periodo"] == 10958
    assert result["dias_union_confirmados"] == 1
    assert result["dias_evento_desconocido"] == 1
    assert result["intervalo_dias_evento_por_ano"] == pytest.approx([1 / 30, 2 / 30])
