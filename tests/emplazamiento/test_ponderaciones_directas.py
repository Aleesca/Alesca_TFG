"""Conservación de la importancia recibida al cambiar de jerarquía."""

import runpy
from pathlib import Path



REPO = Path(__file__).resolve().parents[2]
script = runpy.run_path(str(REPO / "scripts/emplazamiento/calcular_ponderaciones_emplazamiento.py"))
calcular = script["calcular"]
actualizar_inmuebles = script["actualizar_inmuebles"]


def test_replacement_does_not_inherit_old_capacity_price_or_admission():
    registro = {
        "consulta": "2026-11-01",
        "inmuebles": [
            {
                "id": "ESP-SINT-02",
                "sustituye": "ESP-SINT-01",
                "inmueble": "Parcela sintética nueva",
                "tipo_activo": "parcela",
                "modalidad": "compra",
                "region": "Aragón",
                "municipio": "Municipio sintético",
                "direccion": "Polígono Norte, parcela 1",
                "referencia_catastral": "0000000XX0000X0001XX",
                "fuente_lote": "urn:prueba:ficha",
                "fuente_catastro": "urn:prueba:catastro",
                "superficie_catastral_m2": 50000,
                "limite": "Solo caso sintético",
            }
        ],
    }
    original = "ESP-SINT-01"
    model = {
        "parques": [{"id": original, "nombre": "Inmueble artificial anterior"}],
        "datos": [{"alternativa": original, "valor": 99}],
        "costes": [{"alternativa": original, "inicial": 100, "anual": 12}],
        "admisibilidad": [
            {
                "alternativa": original,
                "estado": "cumple",
                "encaje_geometrico": "comprobado",
            }
        ],
        "capacidades": [
            {"alternativa": original, "magnitud": "superficie_parcela", "valor": 42000},
            {"alternativa": original, "magnitud": "potencia", "valor": 1000},
        ],
    }
    updated = actualizar_inmuebles(model, registro)
    assert updated["parques"][0]["id"] == "ESP-SINT-02"
    assert updated["capacidades"][0]["valor"] == 50000
    assert updated["capacidades"][1]["valor"] is None
    assert updated["datos"][0]["valor"] is None
    assert updated["costes"][0]["inicial"] is None
    assert updated["costes"][0]["anual"] is None
    assert updated["admisibilidad"][0]["estado"] == "inconcluso"
    assert updated["admisibilidad"][0]["encaje_geometrico"] is None
    assert model["capacidades"][0]["valor"] == 42000
