"""Pruebas del programa espacial de tres familias, contraste geométrico I/U y marco normativo."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import almacen_datos as ad
from calcular_encaje_espacial_iu import (
    DEFAULT_OUT_JSON,
    compute_encaje,
    validate_layout,
)


def test_programa_tres_familias_y_recuento_sin_duplicaciones():
    res = compute_encaje()
    assert res["estado"] == "programa_espacial_iu_preliminar_verificado_en_geometria"
    prog = res["programa_espacial"]
    assert prog["total_unidades_base"] == 124
    assert prog["recuento_aluminio_common"] == 94
    assert prog["recuento_ciguenal"] == 30
    assert prog["reserva_condicional_OP95"]["id"] == "OP-95"
    assert prog["reserva_condicional_OP95"]["superficie_m2"] == 42.25
    assert prog["superficie_produccion_base_m2"] == 5858.75
    assert prog["superficie_produccion_con_op95_m2"] == 5901.00
    assert prog["superficie_almacenes_m2"] == 10023.18
    assert prog["superficie_funcional_neta_total_m2"] == 19202.18
    assert prog["lotes_preparacion_conservados"] == {"culata": 20, "ciguenal": [200, 1000], "tapa": 1000}

    wip_ids = {w["id"] for w in prog["buffers_wip"]}
    q_ids = {q["id"] for q in prog["cuarentenas"]}
    assert {"WIP-CIG-2A", "WIP-CIG-2B"} <= wip_ids
    assert q_ids == {"Q-REC-AL", "Q-REC-FE", "Q-CUL", "Q-TAP", "Q-CIG-90", "Q-CIG-120", "Q-CIG-FIN"}
    assert prog["superficie_cuarentenas_m2"] == 130.0
    wip_2b = next(w for w in prog["buffers_wip"] if w["id"] == "WIP-CIG-2B")
    assert "aire libre exterior" not in wip_2b["ubicacion_funcional"].lower()
    assert "dentro de nave" in wip_2b["ubicacion_funcional"].lower()

    by_id = {p["id"]: p for p in prog["puestos_base"]}
    assert by_id["TAP-01"]["unidades"] == 8
    assert by_id["CUL-01"]["unidades"] == 48
    assert "4,10×3,75" in by_id["OP-90"]["origen"]
    assert "15/20/25 kg" in by_id["CUL-02"]["nota_perifericos"]


def test_geometria_igualdad_area_conectividad_y_reglas_planta_iu():
    res = compute_encaje()
    prog = res["programa_espacial"]
    lay_I = res["layouts"]["I"]
    lay_U = res["layouts"]["U"]

    assert lay_I["superficie_bruta_m2"] == lay_U["superficie_bruta_m2"] == 28000.0
    res_I = validate_layout(lay_I, prog)
    res_U = validate_layout(lay_U, prog)
    assert res_I["bloques_funcionales_m2"] == res_U["bloques_funcionales_m2"] == 19202.18
    assert res_I["pasillos_vehiculares_conexos"] is True
    assert res_U["pasillos_vehiculares_conexos"] is True
    assert res_I["pasillos_maquina_sin_fondo_saco"] is True
    assert res_U["pasillos_maquina_sin_fondo_saco"] is True
    assert res_I["separacion_op70_op90_m"] == 22.5
    assert res_U["separacion_op70_op90_m"] == 5.8
    assert res_I["pct_residuo_geometrico"] == 9.3
    assert res_U["pct_residuo_geometrico"] == 10.16
    assert res_I["bloques_solo_peatonal"] == res_U["bloques_solo_peatonal"] == ["SUP-08"]

    rects_I = [e for e in lay_I["elementos"] if e["categoria"] != "aisle"]
    rects_U = [e for e in lay_U["elementos"] if e["categoria"] != "aisle"]
    assert len({e["canonical_id"] for e in rects_I}) == len({e["canonical_id"] for e in rects_U}) == 43
    assert len(rects_I) == len(rects_U) == 47


def test_segregacion_aluminio_acero_e_insuficiencia_12000_cruces_y_altura():
    res = compute_encaje()
    sit = res["envolvente_y_emplazamiento"]
    assert sit["antecedente_dos_familias_m2"] == 10831.46
    assert sit["cajas_provisionales_insuficientes_m2"] == [12000.0]
    assert res["programa_espacial"]["superficie_funcional_neta_total_m2"] > 12000.0
    sens = sit["sensibilidad_altura_almacenes"]
    assert sens[0]["suma_almacenes_m2"] == 10023.18
    assert sens[-1]["suma_almacenes_m2"] == 6519.84

    for lid in ("I", "U"):
        items = res["layouts"][lid]["elementos"]
        al = [e for e in items if e["corriente"] == "aluminio"]
        fe = [e for e in items if e["corriente"] == "acero"]
        assert al and fe
        if lid == "I":
            assert max(e["x_m"] + e["ancho_m"] for e in al) <= 120.5 + 1e-6
            assert min(e["x_m"] for e in fe) >= 125.5 - 1e-6
        else:
            for e in al:
                assert (e["x_m"] + e["ancho_m"] <= 12.0 + 1e-6) or (e["y_m"] + e["alto_m"] <= 109.2 + 1e-6)
            for e in fe:
                assert e["x_m"] >= 62.2 - 1e-6 and e["y_m"] >= 114.2 - 1e-6

    cruces = res["cruces_inevitables"]
    assert len(cruces["cruces_I"]) == 7 and len(cruces["cruces_U"]) == 9
    assert len(cruces["interfaces_paralelas_segregacion"]) >= 4
    saved = ad.load(DEFAULT_OUT_JSON)
    assert saved["programa_espacial"]["total_unidades_base"] == 124


def test_registro_normativo_boe_insst_une_e_iso16232():
    norm = ad.load("data/distribucion-planta/fuentes/normativa-implantacion-iu.json")
    assert len(norm["fuentes_boe_insst_verificadas"]) == 6
    assert len(norm["fuentes_une_verificadas"]) == 8
    mmc = next(x for x in norm["fuentes_boe_insst_verificadas"] if x["id"] == "MMC-487-1997")
    assert "15, 20 o 25 kg" in mmc["hallazgo_verificado"]
    assert "25 kg como referencia general" not in mmc["hallazgo_verificado"]
    assert norm["normas_pendientes_acceso_integro"][0]["norma"] == "ISO 16232:2018"
