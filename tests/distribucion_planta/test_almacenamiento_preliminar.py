"""Comprueba capacidad fisica y recuento de calles del escenario de almacen."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "almacenamiento", ROOT / "scripts/distribucion_planta/calcular_almacenamiento_preliminar.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def config():
    return _datos_sqlite.load(
        ROOT / "data/emplazamiento/almacenamiento-preliminar.json"
    )["disposicion"]


@pytest.mark.parametrize("cantidad", [1, 101, 1406, 1607])
@pytest.mark.parametrize("niveles", [1, 2, 3])
def test_conserva_cargas_y_acceso_sin_duplicar_calles(cantidad, niveles):
    cfg = config()
    plano = MODULE.disponer(cantidad, 2, niveles, 3.8, cfg)
    assert plano["capacidad_bastidores"] >= 2 * cantidad
    pares = 2 * plano["pares_filas_por_familia"]
    assert plano["pasillos_longitudinales"] == pares + 1
    largo, ancho = plano["lados_m"]
    assert largo == pytest.approx(plano["posiciones_por_fila"] * 1.1 + 7.6)
    assert ancho == pytest.approx(2 * pares * 1.3 + (pares + 1) * 3.8)
    assert plano["superficie_m2"] == pytest.approx(largo * ancho, abs=0.001)
    assert max(largo, ancho) / min(largo, ancho) <= 2


def test_restriccion_de_almacen_y_niveles_no_desaparece():
    cfg = config()
    suelo = MODULE.disponer(1406, 2, 1, 3.8, cfg)
    elevado = MODULE.disponer(1406, 2, 3, 3.8, cfg)
    assert suelo["superficie_m2"] > 8744
    assert 3374.4 / 3 < elevado["superficie_m2"] < 6000
    assert (
        MODULE.disponer(1607, 2, 3, 3.8, cfg)["superficie_m2"]
        > elevado["superficie_m2"]
    )
    assert (
        MODULE.disponer(1406, 2, 3, 4.2, cfg)["superficie_m2"]
        > elevado["superficie_m2"]
    )


def test_cero_reserva_no_crea_almacen_ficticio():
    assert MODULE.disponer(0, 2, 1, 3.8, config())["superficie_m2"] == 0


def test_resultado_no_declara_admisibilidad_ni_inventa_catastral():
    cfg = _datos_sqlite.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    reserva = _datos_sqlite.load(ROOT / cfg["reserva"])
    inmuebles = _datos_sqlite.load(ROOT / cfg["inmuebles"])
    resultado = MODULE.calcular(cfg, reserva, inmuebles)
    assert len(resultado["resultados"]) == 36
    superficies = {
        r["id"]: r["superficie_catastral_m2"] for r in inmuebles["inmuebles"]
    }
    for fila in resultado["resultados"]:
        assert "admisibilidad" not in fila
        assert {
            r["id"]: r["parcela_catastral_m2"] for r in fila["cribado_area_bruta"]
        } == superficies


def test_politica_cobertura_redondea_y_aplica_unidad_autorizada():
    cfg = _datos_sqlite.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    reserva = _datos_sqlite.load(ROOT / cfg["reserva"])
    cadencia = _datos_sqlite.load(ROOT / cfg["cadencia"])
    filas = [
        r
        for r in MODULE.calcular_politica_entrada(cfg, reserva, cadencia)[
            "sensibilidades"
        ]
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
    ]
    assert [r["vacios_bastidores_por_familia"] for r in filas] == [101, 201]
    assert [r["vacios_huella_sin_apilar_ni_pasillos_m2"] for r in filas] == [
        242.4,
        482.4,
    ]
    assert [r["preformas_bastidores_por_familia"] for r in filas] == [107, 213]
    assert all(r["preformas_superficie_m2"] > 0 for r in filas)
    assert [r["preformas_equivalentes_a_salida_buena_por_familia"] for r in filas] == [
        1277,
        2554,
    ]
    (dos_niveles,) = [
        r
        for r in filas[1]["disposiciones_entrada_y_vacios"]
        if r["niveles_incluido_suelo"] == 2
    ]
    assert dos_niveles["suma_bloques_separados_m2"] == pytest.approx(2358.14)
    compartida = dos_niveles["bloque_con_pasillos_compartidos"]
    assert compartida["superficie_m2"] == pytest.approx(2085.72)
    assert compartida["capacidad_bastidores"] >= 828
    assert dos_niveles["supera_reserva_conceptual_SUP_01_07_950_m2"]
    assert (
        sum(r["bastidores"] for r in dos_niveles["corrientes_segregadas_por_posicion"])
        == 828
    )
    assert (
        len({r["id"] for r in dos_niveles["corrientes_segregadas_por_posicion"]}) == 4
    )


def test_evidencia_operacion_deriva_pasillo_y_distingue_centros_de_carga():
    cfg = _datos_sqlite.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    evidencia = cfg["evidencia_operacion"]
    resultado = MODULE.calcular_evidencia_operacion(evidencia, [4.2])
    carga = resultado["carga_y_geometria"]
    ast = carga["ast"]

    assert (
        carga["centro_carga_hipotesis_mm"] - carga["centro_carga_nominal_fabricante_mm"]
        == 100
    )
    assert carga["centro_carga_difiere_del_nominal"]
    assert carga["capacidad_residual_kg"] is None
    assert ast["valor_derivado_mm"] == sum(
        ast[campo]
        for campo in (
            "radio_giro_Wa_mm",
            "distancia_eje_motriz_hasta_horquilla_x_mm",
            "longitud_carga_l6_mm",
            "holgura_a_mm",
        )
    )
    assert ast["holgura_geometrica_por_pasillo_mm"]["4200"] == 451

    evidencia_500 = json.loads(json.dumps(evidencia))
    evidencia_500["carga_y_geometria"]["centro_carga_hipotesis_mm"] = 500
    carga_500 = MODULE.calcular_evidencia_operacion(evidencia_500, [4.2])[
        "carga_y_geometria"
    ]
    assert not carga_500["centro_carga_difiere_del_nominal"]
    assert carga_500["capacidad_residual_kg"] is None


def test_evidencia_operacion_no_da_por_acreditada_altura_de_nave():
    cfg = _datos_sqlite.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    resultado = MODULE.calcular_evidencia_operacion(cfg["evidencia_operacion"], [4.2])
    altura = resultado["carga_y_geometria"]["altura"]

    assert altura["altura_libre_nave_m"] is None
    assert "no publicada" in altura["altura_libre_estado"]
    assert "no se declara compatible" in altura["limite"].lower()
    assert resultado["fuente"]["sha256"]
