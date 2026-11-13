"""Comprueba que las fichas del cigüeñal consumen los datos vigentes."""

import math

import almacen_datos as datos
from calcular_recuento_puestos import ENTRADAS, calcular as calcular_recuento
from calcular_chaflan_equilibrado import calcular as calcular_chaflan


def test_ficha_excentrica_coincide_con_cierre_de_tiempos():
    operations = datos.load("data/fabricacion/operaciones-estudio.json")
    operation = next(item for item in operations["operaciones"] if item["id"] == "CIG-02M")
    closure = datos.load("data/fabricacion/comprobacion-montaje-excentrico.json")
    closure = closure["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"]["cuatro_munequillas_CIG_02M"]
    for key in ("residencia_premecanizado_D60_6_s_pieza", "residencia_con_acabado_D60_0_s_pieza"):
        assert math.isclose(operation["desarrollo_estudio_CIG_02M"][key], closure[key])
    assert "alternativa excluida" in operations["propuesta_geometrica_area_A"]["intervencion"]


def test_caso_excentrico_distingue_regimenes_y_salida_vigente():
    caso = datos.load("data/fabricacion/casos-comprobacion-amarres.json")["definicion_operativa"]["CIG-EXC"]
    montaje = datos.load("data/fabricacion/comprobacion-montaje-excentrico.json")["cierre_areas_B_D_E_F"]
    par = montaje["area_B_amarre_transmision_y_apoyos"]["transmision_par_con_fuerzas_C6"]
    tiempos = montaje["area_F_secuencia_y_tiempos"]["cuatro_munequillas_CIG_02M"]
    assert par["par_total_diseno_envolvente_Nm"] == 16.133
    assert "16,133" in caso["cargas_hipoteticas"]
    assert str(tiempos["residencia_premecanizado_D60_6_s_pieza"]).replace('.', ',') in caso["salidas"]
    assert str(tiempos["residencia_con_acabado_D60_0_s_pieza"]).replace('.', ',') in caso["salidas"]
    assert "0,018473" in caso["salidas"] and "0,036945" in caso["salidas"]
    assert caso["capacidad_acreditada"] is False


def test_diagnostico_rompevirutas_distingue_las_filas_c6():
    geometria = datos.load("data/fabricacion/geometria-montaje-excentrico-fusion.json")
    c6 = geometria["c_pendientes_c1_c6_1212"]["c6_cargas_corte_y_rigidez_mango_12x12"]
    filas = {fila["regimen"]: fila for fila in c6["tabla_regimenes_corte_y_deflexion_L60"]}
    apertura = filas["apertura_y_rampa_enlace_E1_E2"]
    capas = filas["desbaste_por_capas_paso_025"]
    texto = c6["diagnostico_rompevirutas_PM_vs_PF"]["DCMT_070204_PM_4335"]["evaluacion"]
    assert (apertura["Fc_N"], apertura["h_mm"]) == (18.03, 0.009986)
    assert (capas["Fc_N"], capas["h_mm"]) == (84.5, 0.099863)
    assert all(valor in texto for valor in ("18,03 N", "9,986 µm", "84,50 N", "99,863 µm"))


def test_sensibilidad_d450_declara_su_profundidad_de_partida():
    process = datos.load("data/fabricacion/soluciones-procesos-posteriores.json")
    table = process["rectificado"]["d450_si_la_profundidad_termica_fuera_la_capa"]
    for row in table["filas"]:
        expected = row["profundidad_de_partida_mm"] - row["retraso_de_la_dureza_respecto_de_lo_austenizado_mm"] - 0.45
        assert math.isclose(row["d450_tras_retiro_max_mm"], expected, abs_tol=0.001)
        assert row["cumple_2mm"] == (expected >= 2.0)


def test_equilibrado_usa_herramienta_y_recorrido_compatibles():
    operations = datos.load("data/fabricacion/operaciones-estudio.json")
    operation = next(item for item in operations["operaciones"] if item["id"] == "CIG-05")
    pockets = datos.load("data/fabricacion/equilibrado-estudio.json")["bolsillos"]
    base = operation["base"]
    assert base["codigo_herramienta"] == "2P342-0400-PA P2BM"
    assert base["chaflan_mm"] == 0.1
    assert base["angulo_chaflan_grados"] == 45
    assert len(pockets) == base["numero_bolsillos"] == 4
    length = 0.0
    for pocket in pockets:
        assert base["diametro_fresa_mm"] < pocket["diametro_mm"]
        radius = (pocket["diametro_mm"] - base["diametro_fresa_mm"]) / 2
        circumference = 2 * math.pi * radius
        turns = pocket["profundidad_mm"] / base["paso_helice_mm"]
        length += radius + turns * math.hypot(circumference, base["paso_helice_mm"]) + circumference
    assert math.isclose(length, 221.176, abs_tol=0.001)
    route = datos.load("data/fabricacion/tiempos-ruta-estudio.json")
    stage = next(item for item in route["operaciones"] if item["id"] == "CIG-05")
    expected_process = base["mediciones_s"] + 60 * length / base["avance_centro_mm_min"]
    assert math.isclose(stage["proceso_s"], expected_process, abs_tol=0.001)
    assert math.isclose(stage["residencia_s_pieza"], expected_process + sum(operation["auxiliares_s"].values()), abs_tol=0.001)
    entries = {key: datos.load(path) for key, path in ENTRADAS.items()}
    row = next(item for item in calcular_recuento(**entries)["puestos"] if item["recurso"] == "equilibrado")
    assert math.isclose(row["residencia_equivalente_s_pieza"], stage["residencia_s_pieza"] + stage["preparacion_amortizada_s_pieza"], abs_tol=0.001)
    assert (row["unidades_nominales"], row["unidades_con_calidad_y_disponibilidad_hipotesis"]) == (8, 9)


def test_chaflan_conserva_margen_nominal_de_equilibrado():
    result = calcular_chaflan()
    assert all(row["dentro_limite"] for row in result["planos"])
    assert [round(row["final_g_mm"], 3) for row in result["planos"]] == [26.174, 36.244]
    assert all(math.isclose(item["volumen_mm3"], 0.115192, abs_tol=0.000001)
               for row in result["planos"] for item in row["bolsillos"])


def test_consulta_equilibrado_corresponde_a_la_cavidad():
    operations = datos.load("data/fabricacion/operaciones-estudio.json")
    base = next(item for item in operations["operaciones"] if item["id"] == "CIG-05")["base"]
    guide = datos.load(base["consulta_toolguide"])
    assert guide["entrada"]["diametro_cavidad_mm"] == 7.4
    assert guide["entrada"]["profundidad_mm"] == 4.0
    assert guide["primera_solucion"]["herramienta"] == base["codigo_herramienta"]
    radius = (guide["entrada"]["diametro_cavidad_mm"] - base["diametro_fresa_mm"]) / 2
    angle = math.degrees(math.atan(base["paso_helice_mm"] / (2 * math.pi * radius)))
    assert angle < 7.0 < guide["primera_solucion"]["angulo_rampa_grados"]
