"""Comprobaciones del balance nominal y sus límites de agrupación."""

import importlib.util
import math
from decimal import Decimal
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_ciclo_tapa import calcular as ciclo_tapa

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "recuento", ROOT / "scripts/calcular_recuento_puestos.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def resultado():
    datos = {
        clave: _datos_sqlite.load(ROOT / ruta) for clave, ruta in MOD.ENTRADAS.items()
    }
    return MOD.calcular(**datos), datos


def test_cada_operacion_ocupa_un_solo_puesto():
    calculo, datos = resultado()
    ids = [op for fila in calculo["puestos"] for op in fila["operaciones"]]
    assert len(ids) == len(set(ids))
    assert set(ids) == {op["id"] for op in datos["ruta"]["operaciones"]} | {
        "TAP-01 (ciclo preliminar condicionado)",
        "TAP-R",
        "TAP-02",
        "TAP-03",
        "TAP-04",
    }
    filas = {f["recurso"]: f for f in calculo["puestos"]}
    assert filas["recepcion"]["unidades_nominales"] == 9
    assert set(filas["torno_extremos"]["operaciones"]) == {"CIG-01", "CIG-02E"}
    assert filas["centro_tapa"]["unidades_nominales"] == 7
    assert filas["centro_culata"]["unidades_nominales"] == 38
    assert filas["centro_culata"]["residencia_equivalente_s_pieza"] == 2534.874


def test_lote_y_redondeo_son_suficientes_y_minimos():
    calculo, datos = resultado()
    for fila in calculo["puestos"]:
        for calendario in fila["unidades_por_calendario"]:
            carga = 300000 * fila["residencia_equivalente_s_pieza"]
            apertura = 3600 * calendario["horas_nominales"]
            n = calendario["unidades"]
            assert (n - 1) * apertura < carga <= n * apertura
    lavado = next(f for f in calculo["puestos"] if f["recurso"] == "lavadora_ciguenal")
    assert math.isclose(lavado["residencia_equivalente_s_pieza"], 202 / 6 + 900 / 24)
    assert lavado["unidades_nominales"] == 2
    lavado_op = next(op for op in datos["ruta"]["operaciones"] if op["id"] == "CIG-06")
    assert lavado_op["piezas_simultaneas"] == 6
    assert lavado_op["piezas_lote_preparacion"] == 24
    lavado_tapa = next(f for f in calculo["puestos"] if f["recurso"] == "lavadora_tapa")
    # Preparación de campaña no se divide entre las cuatro piezas de cada ciclo.
    assert lavado_tapa["residencia_equivalente_s_pieza"] == 210 / 4 + 600 / 1000
    # En un cociente entero no se debe añadir otra máquina.
    assert MOD.numero_unidades(Decimal("67.68"), 5640) == 1
    assert MOD.numero_unidades(Decimal("67.680001"), 5640) == 2


def test_terminos_abiertos_no_se_convierten_en_capacidad():
    calculo, _datos = resultado()
    assert calculo["R"]["numero_hornos"] is None
    assert calculo["R"]["residencia_estudio_s"] == 26664.863
    filas = {f["recurso"]: f for f in calculo["puestos"]}
    assert filas["induccion"]["residencia_equivalente_s_pieza"] == 807.914 + 120
    assert filas["torno_excentrico"]["residencia_equivalente_s_pieza"] == 6736.345 + 120


def test_superficie_culata_con_bandas_sin_duplicar_parques():
    calculo, _ = resultado()
    area = calculo["superficie_centros_culata"]
    assert area["modulo_m"] == [8, 8]
    assert area["modulo_m2"] == 64
    assert area["total_nominal_m2"] == 2432
    assert area["unidades_sensibilidad"] == 45
    assert area["total_sensibilidad_m2"] == 2880


def test_calidad_y_disponibilidad_no_se_aplican_dos_veces():
    calculo, _ = resultado()
    for fila in calculo["puestos"]:
        entradas = fila["entradas_anuales_hipotesis"]
        assert entradas == 303461
        assert entradas * (1 - 164 / 17441) > 300000
        n = fila["unidades_con_calidad_y_disponibilidad_hipotesis"]
        carga = entradas * fila["residencia_equivalente_s_pieza"]
        tiempo = 5640 * 3600 * 0.85
        assert (n - 1) * tiempo < carga <= n * tiempo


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
