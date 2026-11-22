"""Pruebas del registro normativo BOE/INSST, UNE/EN/ISO e ISO 16232:2018 para el encaje I/U."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import almacen_datos as ad


def test_registro_normativo_boe_insst_une_e_iso16232():
    norm = ad.load("data/distribucion-planta/fuentes/normativa-implantacion-iu.json")
    assert len(norm["fuentes_boe_insst_verificadas"]) == 6
    assert len(norm["fuentes_une_verificadas"]) == 8

    mmc = next(x for x in norm["fuentes_boe_insst_verificadas"] if x["id"] == "MMC-487-1997")
    assert "15, 20 o 25 kg" in mmc["hallazgo_verificado"]
    assert "25 kg como referencia general" not in mmc["hallazgo_verificado"]

    une_by_id = {u["id"]: u for u in norm["fuentes_une_verificadas"]}
    assert "versión española definitiva" in une_by_id["UNE-EN-15635-2010"]["equivalencia"]
    assert "escalas de escalones y guardacuerpos" in une_by_id["UNE-EN-ISO-14122-3-2017"]["titulo"].lower()

    pendientes = {n["norma"] for n in norm["normas_pendientes_acceso_integro"]}
    assert "ISO 16232:2018" in pendientes
    iso_entry = norm["normas_pendientes_acceso_integro"][0]
    assert "VDA 19.1" in iso_entry["entorno_laboratorio_vda19_1"]
    assert "10 %" in iso_entry["criterio_blanco_vista_previa"]
    assert "pendiente" in iso_entry["motivo"].lower()
