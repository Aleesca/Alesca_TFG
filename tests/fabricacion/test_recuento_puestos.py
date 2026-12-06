"""Comprobaciones del balance nominal y sus límites de agrupación."""

import importlib.util
from decimal import Decimal
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite
from calcular_ciclo_tapa import calcular as ciclo_tapa

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "recuento", ROOT / "scripts/fabricacion/calcular_recuento_puestos.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def resultado():
    datos = {
        clave: _datos_sqlite.load(ROOT / ruta) for clave, ruta in MOD.ENTRADAS.items()
    }
    return MOD.calcular(**datos), datos


def test_tabla_generada_de_distribucion_coincide_con_el_recuento():
    calculo, _ = resultado()
    texto = (ROOT / "docs/distribucion-planta.md").read_text(encoding="utf-8")
    _, bloque = texto.split("<!-- recuento-puestos:inicio -->\n")
    tabla, _ = bloque.split("\n<!-- recuento-puestos:fin -->")
    assert tabla == MOD.tabla(calculo)


def test_cada_operacion_ocupa_un_solo_puesto():
    calculo, datos = resultado()
    ids = [op for fila in calculo["puestos"] for op in fila["operaciones"]]
    assert len(ids) == len(set(ids))
    assert set(ids) == {op["id"] for op in datos["ruta"]["operaciones"]} | {
        "TAP-01 (E1 ATC validado DES)",
        "TAP-R",
        "TAP-02",
        "TAP-03",
        "TAP-04",
    }
    filas = {f["recurso"]: f for f in calculo["puestos"]}
    assert filas["recepcion"]["unidades_nominales"] == 6
    assert set(filas["recepcion"]["operaciones"]) == {"CUL-R", "TAP-R"}
    assert filas["recepcion"]["residencia_equivalente_s_pieza"] == 345.6
    assert filas["centro_tapa"]["unidades_nominales"] == 5
    assert filas["centro_culata"]["unidades_nominales"] == 40
    assert filas["centro_culata"]["residencia_equivalente_s_pieza"] == 2684.874
    grupos = {
        p["caso"]: p
        for p in calculo["preparaciones_culata_hipotesis"]
        if p["recurso"] == "centro_culata"
    }
    assert grupos["CUL-A"]["operaciones"] == ["CUL-01.2", "CUL-01.3", "CUL-01.4"]
    assert grupos["CUL-CIERRES"]["operaciones"] == ["CUL-01.5G", "CUL-01.5C"]
    assert sum(g["preparacion_amortizada_s_pieza"] for g in grupos.values()) == 150


def test_grupos_de_preparacion_exigen_revision_si_cambia_el_lote():
    _, datos = resultado()
    operacion = next(
        op for op in datos["ruta"]["operaciones"] if op["id"] == "CUL-01.3"
    )
    operacion["piezas_lote_preparacion"] = 40
    with pytest.raises(ValueError, match="Preparaciones incompatibles"):
        MOD.calcular(**datos)


def test_lote_y_redondeo_son_suficientes_y_minimos():
    calculo, _datos = resultado()
    for fila in calculo["puestos"]:
        for calendario in fila["unidades_por_calendario"]:
            carga = 300000 * fila["residencia_equivalente_s_pieza"]
            apertura = 3600 * calendario["horas_nominales"]
            n = calendario["unidades"]
            assert (n - 1) * apertura < carga <= n * apertura
    lavado_tapa = next(f for f in calculo["puestos"] if f["recurso"] == "lavadora_tapa")
    # Preparación de campaña no se divide entre las cuatro piezas de cada ciclo.
    assert lavado_tapa["residencia_equivalente_s_pieza"] == 210 / 4 + 600 / 1000
    # En un cociente entero no se debe añadir otra máquina.
    assert MOD.numero_unidades(Decimal("67.68"), 5640) == 1
    assert MOD.numero_unidades(Decimal("67.680001"), 5640) == 2


def test_superficie_culata_con_bandas_sin_duplicar_parques():
    calculo, _ = resultado()
    area = calculo["superficie_centros_culata"]
    assert area["modulo_m"] == [8, 8]
    assert area["modulo_m2"] == 64
    assert area["total_nominal_m2"] == 2560
    assert area["unidades_techo_vdi3423_996"] == 41
    assert area["unidades_sensibilidad"] == 45
    assert area["total_sensibilidad_m2"] == 2880
    assert area["unidades_historico_085"] == 48


def test_calidad_y_disponibilidad_no_se_aplican_dos_veces():
    calculo, _ = resultado()
    for fila in calculo["puestos"]:
        entradas = fila["entradas_anuales_hipotesis"]
        assert entradas == 303461
        assert entradas * (1 - 164 / 17441) > 300000
        n_techo = fila["unidades_techo_vdi3423_996"]
        n_val = fila["unidades_con_calidad_y_disponibilidad_hipotesis"]
        carga = entradas * fila["residencia_equivalente_s_pieza"]
        factor = 0.85 if fila["tipo_recurso"] == "manual" else 0.996
        tiempo = 5640 * 3600 * factor
        assert (n_techo - 1) * tiempo < carga <= n_techo * tiempo
        assert n_val >= n_techo


def test_exclusion_fresa_respeta_el_hallazgo_del_modelo_real():
    validacion = _datos_sqlite.load(
        ROOT / "data/fabricacion/resultados/validacion-tapa.json"
    )
    fresa = validacion["fresa_R245"]
    modelo = fresa["modelo"]
    assert _datos_sqlite.digest(ROOT / modelo) == validacion["fuentes_sha256"][modelo]
    assert fresa["R90"]["poses_con_interseccion"] > 0
    assert (
        ciclo_tapa()["radio_arco_mm"]
        >= fresa["radio_maximo_vertices_plaquitas_mm"] + 6 + 4
    )
