"""Pruebas del programa espacial de tres familias, contraste I/U, grafo multipuerto y marco normativo."""

import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import almacen_datos as ad
from calcular_encaje_espacial_iu import (
    DEFAULT_OUT_HTML,
    DEFAULT_OUT_JSON,
    _r2,
    bloqueo_encaje_cul01_dedicado,
    compute_encaje,
    validate_layout,
)


def test_programa_tres_familias_y_recuento_sin_duplicaciones():
    res = compute_encaje()
    assert res["estado"] == "programa_espacial_iu_preliminar_verificado_en_geometria_y_grafo"
    prog = res["programa_espacial"]
    assert prog["total_unidades_base"] == 124
    assert prog["recuento_aluminio_common"] == 94
    assert prog["recuento_ciguenal"] == 30
    assert prog["reserva_condicional_OP95"]["id"] == "OP-95"
    assert prog["reserva_condicional_OP95"]["superficie_m2"] == 42.25
    assert prog["superficie_produccion_base_m2"] == 5858.75
    assert prog["superficie_produccion_con_op95_m2"] == 5901.00
    assert prog["superficie_almacenes_m2"] == 10023.18
    assert prog["superficie_apoyos_m2"] == 2100.0
    assert prog["superficie_plantas_elevadas_sup08_m2"] == 1440.0
    assert prog["superficie_funcional_neta_total_m2"] == 19490.18
    assert prog["superficie_funcional_construida_total_m2"] == 20930.18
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
    assert by_id["TAP-01"]["superficie_total_m2"] == 512.0
    assert by_id["CUL-01"]["unidades"] == 48
    assert by_id["CUL-01"]["superficie_total_m2"] == 3072.0
    assert by_id["REC-AL"]["unidades"] == 7
    assert by_id["OP-90"]["categoria_huella"] == "A_celula_proceso"
    assert by_id["CUL-02"]["categoria_huella"] == "B_banco_ergonomico_asistido"
    assert "4,10×3,75" in by_id["OP-90"]["origen"]
    assert "pendiente de oferta oem" in by_id["CUL-03"]["nota_perifericos"].lower()
    assert "15/20/25 kg" in by_id["CUL-02"]["nota_perifericos"]

    apoyos = {a["id"]: a for a in prog["apoyos"]}
    assert apoyos["SUP-03"]["estado_evidencia"] == "reserva_condicionada"
    sup03_l = apoyos["SUP-03"]["nota"].lower()
    assert "iso 16232:2018" in sup03_l and "10 %" in sup03_l and "vda 19.1" in sup03_l
    assert "hipótesis preventiva" in sup03_l
    assert "sin seleccionar" in apoyos["SUP-05-06"]["nota"].lower()
    sup08 = apoyos["SUP-08"]
    assert sup08["superficie_m2"] == 960.0
    assert sup08["superficie_plantas_elevadas_m2"] == 1440.0
    assert sup08["superficie_construida_total_m2"] == 2400.0
    assert "sala_recursos_humanos_rrhh" in sup08["desglose_plantas"]["P2_oficina_ingenieros_y_rrhh"]["usos_y_m2"]
    assert (
        "ade"
        in sup08["desglose_plantas"]["P3_direccion_ingenieros_senior_economia_ade_finanzas"][
            "resolucion_sigla_adi"
        ].lower()
    )
    cap = sup08["base_aforo_y_plantilla_diseno"]
    assert cap["capa_1_produccion_directa_simulada_por_turno"]["hipotesis_base_diseno_puestos"] == 96
    assert cap["capa_2_indirectos_taller_por_turno_hipotesis"]["puestos_por_turno"] == 12
    assert cap["capa_3_oficinas_recepcion_p2_p3_jornada_diurna"]["puestos_fijos_y_uso"] == 42


def test_geometria_igualdad_area_conectividad_y_reglas_planta_iu():
    res = compute_encaje()
    prog = res["programa_espacial"]
    lay_I = res["layouts"]["I"]
    lay_U = res["layouts"]["U"]

    assert lay_I["superficie_bruta_m2"] == lay_U["superficie_bruta_m2"] == 29250.0
    assert lay_I["superficie_construida_total_m2"] == lay_U["superficie_construida_total_m2"] == 30690.0
    res_I = validate_layout(lay_I, prog)
    res_U = validate_layout(lay_U, prog)
    assert res_I["bloques_funcionales_m2"] == res_U["bloques_funcionales_m2"] == 19490.18
    assert res_I["pasillos_vehiculares_conexos"] is True
    assert res_U["pasillos_vehiculares_conexos"] is True
    assert res_I["pasillos_maquina_sin_fondo_saco"] is True
    assert res_U["pasillos_maquina_sin_fondo_saco"] is True
    assert res_I["separacion_op70_op90_m"] == 24.36
    assert res_U["separacion_op70_op90_m"] == 6.3
    assert res_I["pct_residuo_geometrico"] == 12.99
    assert res_U["pct_residuo_geometrico"] == 12.83
    assert res_I["bloques_solo_peatonal"] == res_U["bloques_solo_peatonal"] == [
        "SUP-08-PB",
        "SUP-08-COM",
        "SUP-08-OFF",
    ]
    assert res_I["almacenes_en_fachada_muelles"]["contacto_ent_in_m"] == 12.0
    assert res_U["almacenes_en_fachada_muelles"]["contacto_ent_in_m"] == 42.0
    assert res_I["almacenes_en_fachada_muelles"]["contacto_pt_out_m"] == 50.0
    assert res_U["almacenes_en_fachada_muelles"]["contacto_pt_out_m"] == 50.0

    # Grafo de ejes: ningún ramal BR-* puede terminar en hoja de grado 1 y 2 puertas directas de 2,0 m
    for lid in ("I", "U"):
        surf = res["layouts"][lid]["resumen_superficies"]
        assert surf["ramales_maquina_sin_hojas_en_grafo_ejes"] is True
        assert len(surf["puertas_transferencia_directa_almacen_playa"]) == 2
        assert not any(
            aid.startswith("BR-")
            for leaf in surf["nodos_hoja_grafo_ejes"]
            for aid in leaf["aisles"]
        )

    # Paridad exacta de 42 bloques canónicos (49 rectángulos en I, 48 en U con desglose PB SUP-08 y CUL-01)
    rects_I = [e for e in lay_I["elementos"] if e["categoria"] != "aisle"]
    rects_U = [e for e in lay_U["elementos"] if e["categoria"] != "aisle"]
    blocks_I = {e["canonical_id"] for e in rects_I}
    blocks_U = {e["canonical_id"] for e in rects_U}
    assert "IF-MONTAJE" not in blocks_I and "IF-MONTAJE" not in blocks_U
    assert len(blocks_I) == len(blocks_U) == 42
    assert len(rects_I) == 49 and len(rects_U) == 48

    # OP-100 estrictamente aguas abajo de OP-90 en ambas alternativas
    by_rect_I = {e["id"]: e for e in rects_I}
    by_rect_U = {e["id"]: e for e in rects_U}
    assert by_rect_I["OP-100"]["x_m"] > by_rect_I["OP-90"]["x_m"]
    assert by_rect_U["OP-100"]["x_m"] < by_rect_U["OP-90"]["x_m"]


def test_segregacion_aluminio_acero_e_insuficiencia_12000():
    res = compute_encaje()
    sit = res["envolvente_y_emplazamiento"]
    assert sit["antecedente_dos_familias_m2"] == 10831.46
    assert sit["cajas_provisionales_insuficientes_m2"] == [12000.0]
    assert res["programa_espacial"]["superficie_funcional_neta_total_m2"] > 12000.0

    for lid in ("I", "U"):
        items = res["layouts"][lid]["elementos"]
        al = [e for e in items if e["corriente"] == "aluminio"]
        fe = [e for e in items if e["corriente"] == "acero"]
        assert al and fe
        if lid == "I":
            assert max(e["y_m"] + e["alto_m"] for e in al) <= 78.0 + 1e-6
            assert min(e["y_m"] for e in fe) >= 83.0 - 1e-6
        else:
            assert max(e["y_m"] + e["alto_m"] for e in al) <= 108.0 + 1e-6
            for e in fe:
                assert e["x_m"] >= 62.9 - 1e-6 and e["y_m"] >= 113.0 - 1e-6


def test_flujos_rectificados_multipuerto_nd_y_sensibilidad():
    res = compute_encaje()
    od = res["intralogistica_y_distancias"]
    pares = {r["id"]: r for r in od["matriz_origen_destino"]}

    # Redondeo aritmético ROUND_HALF_UP en empates .xx5 exactos
    assert _r2(Decimal("82.275")) == 82.28
    assert _r2(Decimal("85.175")) == 85.18
    assert _r2(Decimal("746.055")) == 746.06
    assert _r2(float("82.275")) == 82.28

    # Precedencias corregidas, pasos directos 2,00 m y ausencia de G-01
    assert "G-01" not in pares
    assert {"L-03A", "L-03B", "L-06", "G-06A", "G-06B", "G-07", "G-08"} <= set(pares)
    assert pares["L-03A"]["origen"] == "SUP-01-07-OP-IN" and pares["L-03A"]["destino"] == "OP-10"
    assert pares["L-03B"]["origen"] == "OP-10" and pares["L-03B"]["destino"] == "ALM-ENT"
    assert pares["L-06"]["origen"] == "ALM-ENT" and pares["L-06"]["destino"] == "WIP-CIG-1"
    assert pares["S-01"]["distancia_I_m"] == pares["S-01"]["distancia_U_m"] == 2.0
    assert pares["S-02"]["distancia_I_m"] == pares["S-02"]["distancia_U_m"] == 2.0
    assert "S-03" not in pares
    assert pares["G-06A"]["viajes_anuales"] == 75866
    assert pares["G-06B"]["viajes_anuales"] == 8430
    assert pares["G-07"]["viajes_anuales"] == 8430
    assert pares["G-08"]["viajes_anuales"] == 8430
    assert pares["G-08"]["km_anuales_ida_I"] == 767.13

    # Proximidad estricta de cuarentenas junto a su punto de detección
    for qpid in ("QT-01", "QT-02", "QT-03", "QT-04", "QT-05A", "QT-05B", "QT-05C"):
        assert pares[qpid]["distancia_I_m"] <= 30.0
        assert pares[qpid]["distancia_U_m"] <= 30.0
    for cig_q in ("QT-05A", "QT-05B", "QT-05C"):
        assert pares[cig_q]["distancia_I_m"] <= 20.0
        assert pares[cig_q]["distancia_U_m"] <= 20.0

    # Totales exactos en Decimal y coherencia fila a fila
    res_od = od["resumen_recorridos_totales_cuantificados"]
    q_rows = [r for r in od["matriz_origen_destino"] if r["km_anuales_ida_I"] != "ND"]
    for r in q_rows:
        f = Decimal(r["viajes_anuales"])
        exp_i = float((Decimal(f"{r['distancia_I_m']:.2f}") * f / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        exp_u = float((Decimal(f"{r['distancia_U_m']:.2f}") * f / Decimal(1000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        assert r["km_anuales_ida_I"] == exp_i
        assert r["km_anuales_ida_U"] == exp_u
    sum_i = float(sum(Decimal(f"{r['km_anuales_ida_I']:.2f}") for r in q_rows))
    sum_u = float(sum(Decimal(f"{r['km_anuales_ida_U']:.2f}") for r in q_rows))
    assert res_od["I_km_anuales_ida"] == sum_i == 41297.39
    assert res_od["U_km_anuales_ida"] == sum_u == 46319.08
    assert res_od["delta_U_menos_I_km_ida"] == 5021.69
    assert res_od["diferencia_porcentual_U_vs_I"] == 12.16

    # Calidad, condicionales, residuos y ND preservados
    assert pares["Q-S-TAP-CMM"]["viajes_anuales"] == 15174
    assert pares["Q-S-TAP-EXT"]["origen"] == "TAP-03"
    assert pares["Q-S-TAP-EXT"]["viajes_anuales"] == 1012
    assert pares["W-03A"]["viajes_anuales"] == 1654
    assert pares["W-03B"]["viajes_anuales"] == "ND"
    assert pares["COND-01"]["viajes_anuales"] == 0
    assert pares["COND-02"]["viajes_anuales"] == 0
    for nd_id in ("Q-S-CUL", "Q-S-CIG-120", "Q-S-CIG-140", "QT-03", "QT-05A", "QT-05B", "QT-05C"):
        assert pares[nd_id]["viajes_anuales"] == "ND"

    sens = res["envolvente_y_emplazamiento"]["sensibilidad_altura_almacenes"]
    assert sens[0]["suma_almacenes_m2"] == 10023.18
    assert sens[0]["nave_estimada_en_una_planta_m2"] == 29250.0
    assert sens[0]["edificabilidad_estimada_con_p2_p3_m2"] == 30690.0
    assert sens[-1]["niveles_pt"] == 5 and sens[-1]["niveles_ent"] == 3
    assert sens[-1]["suma_almacenes_m2"] == 6519.84

    # Cruces puntuales e interfaces paralelas
    cruces = res["cruces_inevitables"]
    assert len(cruces["cruces_I"]) == 7 and len(cruces["cruces_U"]) == 7
    assert len(cruces["interfaces_paralelas_segregacion"]) >= 4
    cr_i = {c["id"]: c for c in cruces["cruces_I"]}
    cr_u = {c["id"]: c for c in cruces["cruces_U"]}
    assert cr_i["CR-I-04"]["ubicacion_m"] == [162.85, 40.0]
    assert not any("WIP-CIG-2B" in f for f in cr_u["CR-U-04"]["flujos"])
    for cr in cruces["cruces_I"]:
        assert 0.0 <= cr["ubicacion_m"][0] <= 234.0 and 0.0 <= cr["ubicacion_m"][1] <= 125.0
    for cr in cruces["cruces_U"]:
        assert 0.0 <= cr["ubicacion_m"][0] <= 195.0 and 0.0 <= cr["ubicacion_m"][1] <= 150.0


def test_bloqueo_dedicado_50_no_sustituye_el_programa_de_48():
    res = compute_encaje()
    assert res["programa_espacial"]["puestos_base"]
    by_id = {p["id"]: p for p in res["programa_espacial"]["puestos_base"]}
    assert by_id["CUL-01"]["unidades"] == 48
    assert by_id["CUL-01"]["superficie_total_m2"] == 3072.0
    unidades_u = [
        e["unidades_subbloque"]
        for e in res["layouts"]["U"]["elementos"]
        if e["id"].startswith("CUL-01")
    ]
    assert unidades_u == [8, 8, 12, 12, 8]
    validate_layout(res["layouts"]["I"], res["programa_espacial"])
    validate_layout(res["layouts"]["U"], res["programa_espacial"])

    bloqueo = res["bloqueo_cul01_dedicado_50"]
    assert bloqueo == bloqueo_encaje_cul01_dedicado(res["layouts"])
    assert bloqueo["I"]["cabe_limpio"] is False
    assert bloqueo["I"]["deficit_modulos"] == 2
    assert bloqueo["I"]["deficit_m2"] == 128.0
    assert bloqueo["I"]["holgura_norte_fila_sur_m"] == 0.5
    assert bloqueo["I"]["holgura_norte_fila_norte_m"] == 3.5
    assert bloqueo["I"]["fila_8_m_cabe"] is False
    assert bloqueo["U"]["cabe_limpio"] is False
    assert bloqueo["U"]["max_modulos_bahia"] == {"A": 8, "B": 8, "C": 16, "D": 16, "E": 16}
    assert bloqueo["U"]["reparto_bahias"] == "1+2+2"
    assert bloqueo["U"]["pares_con_arista"] == []
    assert bloqueo["U"]["separacion_B_C_m"] == 5.5
    assert bloqueo["U"]["ejemplo_D10_E14_A_y_E_comparten_arista"] is False
    assert bloqueo["U"]["cincuenta_sin_hueco_con_un_amarre_por_bahia"] is False
    assert bloqueo["U"]["cincuenta_sin_hueco_exige_mezclar_amarre_en_bahia"] is True
    assert bloqueo["distancias"]["recorrido_cerrado"] is False
    assert bloqueo["distancias"]["ancho_ramal_m"] == 4.2
    assert bloqueo["distancias"]["ancho_ramal_es_la_mision"] is False
    assert bloqueo["distancias"]["mision_unica"] is False
    assert bloqueo["tiempos"]["mision_60_s_en_tramos_de_15_s"] == "hipotesis_del_repositorio"
    assert bloqueo["tiempos"]["retorno_vacias"] == "sin_tiempo_ni_numero_de_cunas"
    assert "ntp" not in str(bloqueo).lower()


def test_solucion_encaje_dedicado_50_resuelve_bloqueo_en_iu():
    res = compute_encaje()
    # Conserva el programa publicado de 48 centros y el registro del bloqueo
    assert res["programa_espacial"]["superficie_funcional_neta_total_m2"] == 19490.18
    assert res["bloqueo_cul01_dedicado_50"]["estado"] == "bloqueo_encaje_dedicado_50"

    sol = res["solucion_cul01_dedicado_50"]
    assert sol["estado"] == "variante_dedicada_50_verificada_sin_sustituir_48"
    assert sol["conserva_programa_publicado_48"] is True

    prog50 = sol["programa_espacial_variante_50"]
    assert prog50["total_unidades_base"] == 126
    assert prog50["centros_dedicados_cul01"] == {"CUL-01-BRUTO": 9, "CUL-01-A": 21, "CUL-01-CIERRES": 20}
    assert prog50["superficie_esperas_traspaso_m2"] == 96.0
    assert prog50["superficie_neta_plazas_cunas_m2"] == 19.2
    assert prog50["superficie_base_manutencion_m2"] == 24.0
    assert prog50["superficie_funcional_neta_total_m2"] == 19738.18
    assert prog50["superficie_funcional_construida_total_m2"] == 21178.18
    assert prog50["envolvente_bruta_comun_pb_m2"] == 29250.0

    expected_vmin = {"I-50": (0.81, 1.43), "U-50": (1.5, 2.54)}
    for lid, expected_sep_70_90 in (("I-50", 24.36), ("U-50", 6.3)):
        lay = sol["layouts"][lid]
        surf = lay["resumen_superficies"]
        assert lay["superficie_bruta_m2"] == 29250.0
        assert lay["superficie_construida_total_m2"] == 30690.0
        assert surf["bloques_funcionales_m2"] == 19738.18
        assert surf["pasillos_vehiculares_conexos"] is True
        assert surf["pasillos_maquina_sin_fondo_saco"] is True
        assert surf["ramales_maquina_sin_hojas_en_grafo_ejes"] is True
        assert len(surf["puertas_transferencia_directa_almacen_playa"]) == 2
        assert surf["separacion_al_fe_m"] == 5.0
        assert surf["separacion_op70_op90_m"] == expected_sep_70_90
        if lid == "I-50":
            assert any(e["id"] == "PED-N-AL" for e in lay["elementos"])

        cul_els = [e for e in lay["elementos"] if e["canonical_id"].startswith("CUL-01-")]
        assert sum(e["unidades_subbloque"] for e in cul_els) == 50

        ana = sol["analisis"][lid]
        d_tr = ana["distancias_traspaso"]
        for link_key in ("L1_BRUTO_A", "L2_A_CIERRES"):
            for stage in ("acceso", "ida", "retorno_base", "retorno_vacia"):
                d_eje = d_tr[link_key]["eje_m"][stage]
                d_borde = d_tr[link_key]["borde_a_borde_m"][stage]
                assert d_eje > 0.0
                assert d_borde > d_eje
        if lid == "I-50":
            assert d_tr["flujos_externos_m"]["QT-02_CUL_04_a_Q_CUL"] == 14.1

        st = ana["sensibilidad_tiempos"]
        assert st["estado_evidencia"] == "hipotesis_parametrica_estudio"
        assert (
            st["v_min_1_par_simple_f085_m_s"],
            st["v_min_1_par_acoplado_f085_m_s"],
        ) == expected_vmin[lid]
        assert ana["verificacion_cunas_cerradas_des"]
        for row in ana["verificacion_cunas_cerradas_des"]:
            assert max(row["pico_orig_total"]) <= 4
            assert max(row["pico_dest_total"]) <= 4
            assert row["pico_dest_vacias"] == [1, 1]
            if row["cunas_por_enlace"] == 8:
                assert row["pico_base_vacias"] == [4, 4]
            else:
                assert row["pico_base_vacias"] == [0, 0]

            if row["parque"] == 50 or row["cunas_por_enlace"] >= 4:
                assert row["salidas"] == 7000
                assert row["variacion_wip"] == 0
                assert row["bloqueo_s_por_entrada"] == [0.0, 0.0, 0.0]
                assert row["viajes_vacia_independiente"] == [0, 0]
                assert row["viajes_vacia_independiente_ventana"] == [0, 0]
            else:
                assert row["viajes_vacia_independiente"] == [441, 0]
                assert row["viajes_vacia_independiente_ventana"] == [350, 0]
                if lid == "U-50" and row["velocidad_m_s"] == 1.0:
                    assert row["salidas"] == 6999
                    assert sum(row["bloqueo_s_por_entrada"]) > 0.0
            assert sum(row["viajes_reserva_base"]) >= 0
            if lid == "I-50" and row["compartido"] and row["parque"] == 49 and row["velocidad_m_s"] == 1.5:
                assert row["viajes_reserva_base"] == [1, 0]

        acopio = ana["acopio_local_8x8_m"]
        assert acopio["CUL-BRUTO_a_ESP-CUL-B-OUT"]["n_maquinas"] == 9
        assert acopio["ESP-CUL-A-IN_a_CUL-A"]["n_maquinas"] == 21
        assert acopio["CUL-A_a_ESP-CUL-A-OUT"]["n_maquinas"] == 21
        assert acopio["ESP-CUL-C-IN_a_CUL-CIERRES"]["n_maquinas"] == 20
        for stats in acopio.values():
            assert stats["media_m"] > 0.0

    cruces_i50 = {c["id"]: c for c in sol["cruces_actualizados_I50"]}
    assert len(cruces_i50) == 8
    assert "PED-N-AL" in cruces_i50["CR-I-04"]["flujos"][0]
    assert "PED-N-AL" in cruces_i50["CR-I-06"]["flujos"][0]
    assert cruces_i50["CR-I-08"]["ubicacion_m"] == [162.85, 97.6]
    assert "5,3 m" in cruces_i50["CR-I-07"]["flujos"][1]
    assert sol["cunas_circuito_cerrado"]["suelo_determinista_50_centros_cunas_por_enlace"] == 3
    assert sol["cunas_circuito_cerrado"]["suelo_determinista_49_centros_sin_retorno_indep_cunas_por_enlace"] == 4
    assert sol["cunas_circuito_cerrado"]["flota_estructural_3_mas_1_por_enlace"] == 8
    assert "20 s" in sol["cunas_circuito_cerrado"]["politica_retorno"]
    assert sol["decisiones_operativas_cerradas"]["pares_minimos_U50"] == 2
    ref_ids = {r["id"] for r in sol["referencias_operativas_verificadas"]}
    assert {
        "INSST-NTP-714",
        "INSST-GUIA-MMC-2024",
        "OEM-JUNGHEINRICH-ERE",
        "REF-FREE-LOGISTICS",
    } <= ref_ids
    assert "ntp 1131" not in str(sol).lower()


def test_registro_normativo_salidas_y_html_presentes():
    norm = ad.load("data/distribucion-planta/fuentes/normativa-implantacion-iu.json")
    assert len(norm["fuentes_boe_insst_verificadas"]) == 10
    assert len(norm["fuentes_une_verificadas"]) == 8
    boe_ids = {x["id"] for x in norm["fuentes_boe_insst_verificadas"]}
    assert {"SOCIAL-486-1997", "CTE-DB-SI-1-2025", "CTE-DB-SI-3-2025", "CTE-DB-SUA-2022"} <= boe_ids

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

    saved = ad.load(DEFAULT_OUT_JSON)
    assert saved["estado"] == "programa_espacial_iu_preliminar_verificado_en_geometria_y_grafo"
    assert saved["programa_espacial"]["total_unidades_base"] == 124
    assert saved["programa_espacial"]["superficie_funcional_neta_total_m2"] == 19490.18
    html = DEFAULT_OUT_HTML.read_text(encoding="utf-8")
    assert "U · distribución a tener en cuenta" in html
    assert "I · antecedente comparado" in html
    assert html.find('id="card-U"') < html.find('id="card-I"')
    assert "IF-MONTAJE" not in html
    assert html.count("<title>Muelles de recepción · ") == 4
    assert "SUP-08" in html and "2.400 m² construidos" in html
    assert html.count('<article class="plano-social">') == 3
    assert html.count('<div class="plano-social-espacio ') == 25
    for uso in ("Vestuarios", "Duchas", "Aseos"):
        for grupo in ("hombres", "mujeres"):
            assert f'<div class="plano-social-subdivision">{uso} de {grupo}</div>' in html
    assert "124 + 1" in html and ("5.901,00" in html or "5,901.00" in html)
    assert "None m" not in html
    assert "35,200.36" in html
    assert "cota superior" in html.lower()
    assert "ZkQfKeqALyE" in html
    assert "ISO 16232:2018" in html
    assert "<title>Paso norte de cigüeñales</title>" in html
    assert "<title>Paso este de cigüeñales</title>" in html
    assert "I-50" in html and "U-50" in html
    assert html.count("<svg") >= 4
