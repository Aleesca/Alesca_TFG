"""Comprobaciones integrales del cierre técnico, mecánico y documental de la tapa de culata."""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]


def _sin_nulos(obj):
    if obj is None:
        return False
    if isinstance(obj, list):
        return all(_sin_nulos(item) for item in obj)
    if isinstance(obj, dict):
        return all(_sin_nulos(val) for val in obj.values())
    return True


def test_particion_143_caras_cobertura_y_ligamentos():
    """Todas las 143 caras F000..F142 quedan cubiertas sin solapes, con 100 % de junta y ligamentos positivos."""
    cobertura = _datos_sqlite.load(
        ROOT / "data/definicion-piezas/resultados/cobertura-caras-tapa.json"
    )
    assert cobertura["total_caras"] == 143
    assert cobertura["conteo_superficies"] == {"Plane": 115, "Cylinder": 28, "Otras": 0}
    assert cobertura["recuento_por_tratamiento"] == {
        "Mecanizada": 16,
        "Conservada HPDC": 127,
    }
    caras = [c for sub in cobertura["subzonas"] for c in sub["caras"]]
    assert len(caras) == 143
    assert len(set(caras)) == 143
    assert set(caras) == {f"F{idx:03d}" for idx in range(143)}

    malla = cobertura["cobertura_malla_1mm"]
    assert malla["cobertura_total_con_JI2_pct"] == 100.0
    assert malla["distancia_maxima_total_mm"] < malla["radio_nominal_fresa_mm"]
    assert cobertura["separacion_minima_entre_taladros_mm"] == 45.0
    assert len(cobertura["ligamentos_taladros"]) == 7
    assert all(
        item["ligamento_minimo_borde_exterior_mm"] >= 5.0
        for item in cobertura["ligamentos_taladros"]
    )


def test_tolerancia_h11_iso_286_2_consistente_en_datos():
    """Ø10 H11 corresponde al intervalo exacto ISO 286-2 [10,000; 10,090] mm en todos los registros."""
    requisitos = _datos_sqlite.load(
        ROOT / "data/definicion-piezas/resultados/requisitos-completos-tapa.json"
    )
    crit_d = next(
        c for c in requisitos["criterios"] if c["id"] == "TAP_taladros_diametro"
    )
    assert crit_d["limites"] == [10.0, 10.09]
    assert crit_d["U"] == 0.005

    estudio = _datos_sqlite.load(ROOT / "data/fabricacion/estudio-fabricacion.json")
    presup = {p["id"]: p for p in estudio["presupuestos_mm"]}
    assert "tapa_junta_axial" in presup and "tapa_taladros_radial" in presup

    validacion = _datos_sqlite.load(
        ROOT / "data/fabricacion/resultados/validacion-tapa.json"
    )
    val_txt = str(validacion["aceptacion"])
    assert "+0,090/0,000 mm" in val_txt
    assert "+0,15/0" not in val_txt

    balance = _datos_sqlite.load(ROOT / "data/fabricacion/resultados/balance-tapa.json")
    bal_txt = str(balance)
    assert "0,090" in bal_txt and "+0,15/0" not in bal_txt


def test_presupuesto_reservas_tapa_e_iso_8062_3():
    """Presupuesto de reservas positivo y parámetros verificados UNE-EN ISO 8062-3:2023."""
    res = _datos_sqlite.load(
        ROOT / "data/fabricacion/resultados/presupuesto-reservas-tapa.json"
    )
    props = res["propiedades_fisicas_AC46000"]
    assert props["preforma_entrada"]["masa_kg"] == 5.7822
    assert props["pieza_entrega"]["masa_kg"] == 5.5807
    assert props["viruta_eliminada_cm3"] > 70.0

    iso = res["marco_normativo_iso_8062_3"]
    assert (
        iso["dctg_anexo_A1_moldeo_presion_aleaciones_ligeras_gt500mm"][
            "tabla_7_400_a_630_DCTG9_mm"
        ]
        == 3.6
    )
    assert (
        iso["dctg_anexo_A1_moldeo_presion_aleaciones_ligeras_gt500mm"][
            "tabla_7_400_a_630_DCTG10_mm"
        ]
        == 5.0
    )
    assert iso["espesor_pared_capitulo_9"]["espesor_acabado_mm"] == 10.0
    assert iso["espesor_pared_capitulo_9"]["espesor_bruto_preforma_mm"] == 11.5
    assert iso["espesor_pared_capitulo_9"]["DCTG10_total_mm"] == 2.2
    assert iso["gctg_anexo_A3_y_tabla_9_planitud"]["GCTG3_planitud_mm"] == 0.9
    assert iso["rmag_anexo_B1_y_tabla_12"]["celdas_400_a_630_mm"]["RMAG_D"] == 1.5

    zonas = res["presupuesto_zonas_mm"]
    assert zonas["TAP_1_junta_axial"]["margen_o_remanente_mm"] > 0.0
    assert zonas["TAP_2_taladros_radial"]["margen_o_remanente_mm"] > 0.0
    assert zonas["criterio_parada_PC_TAP_1"]["valor_aceptacion_en_medida_mm"] >= 1.15


def test_mecanica_tapa_colision_base_y_revision_estabilizada():
    """Audita SF>=2,0, colisión base B1_base_D20 y estabilización <20 um sin colisión."""
    mec = _datos_sqlite.load(ROOT / "data/fabricacion/resultados/mecanica-tapa.json")
    fric = mec["equilibrio_base_auditado"]["friccion_coulomb"]
    assert fric["SF_friccion_Z_mu_015"] >= 2.0
    assert fric["SF_friccion_Z_mu_025"] > fric["SF_friccion_Z_mu_015"]

    zapatas_base = {
        z["nombre"]: z for z in mec["equilibrio_base_auditado"]["zapatas_base_occt"]
    }
    assert zapatas_base["B1_base_D20"]["vol_interseccion_cilindro_fresa_cm3"] > 1.0
    assert zapatas_base["B1_base_D20"]["holgura_axial_al_plano_corte_82_141_mm"] < 0.0

    flex = mec["flexion_y_rediseno_estabilizado"]["flexion_occt"]
    casos = {c["caso"]: c for c in flex["casos"]}
    assert casos["JI1"]["sin_contrapunto_Imin_um"] > 200.0
    assert casos["JI1"]["con_contrapunto_flecha_max_vano_var_um"] < 20.0
    assert casos["JI2"]["con_contrapunto_flecha_max_vano_var_um"] < 20.0

    rev = mec["flexion_y_rediseno_estabilizado"]["revision_estabilizada"]
    assert len(rev["zapatas_revisadas_occt"]) == 6
    for zap in rev["zapatas_revisadas_occt"]:
        assert zap["vol_interseccion_preforma_cm3"] == 0.0
        assert zap["vol_interseccion_cilindro_fresa_cm3"] == 0.0
        assert zap["holgura_axial_al_plano_corte_82_141_mm"] >= 4.0
    assert (
        rev["presion_contacto_contrapunto_D12_1_apoyo_MPa"]
        < rev["limite_compresion_estudio_MPa"]
    )


def test_balance_tapa_sin_nulos_recepcion_255_escenarios_y_cmm():
    """El balance incluye la preparación de recepción de culata una sola vez."""
    bal = _datos_sqlite.load(ROOT / "data/fabricacion/resultados/balance-tapa.json")
    assert bal["estado_ciclo_activo"] == "escenario_1_atc_validado_des"
    assert _sin_nulos(bal["escenarios"])
    assert _sin_nulos(bal["disponibilidad_tecnica_maquina_vdi3423"])
    assert _sin_nulos(bal["sensibilidad_salida_buena"])
    assert _sin_nulos(bal["comparativa_escenarios_TAP_01"])

    for esc in bal["escenarios"]:
        assert esc["recepcion_comun"]["carga_anterior_s_pieza_familia"] == 255.0
        assert esc["recepcion_comun"]["carga_con_tapa_s_por_juego_de_familias"] == 345.6
        assert esc["recepcion_comun"]["incremento_puestos_nominal"] == 2
        assert esc["recepcion_comun"]["incremento_puestos_con_perdidas"] == 2

    comp = {c["escenario"]: c for c in bal["comparativa_escenarios_TAP_01"]}
    assert set(comp) == {0, 1, 2, 3}
    assert comp[0]["ciclo_s"] == 442.072
    assert comp[0]["centros_condicionados"] == 7
    assert comp[0]["superficie_m2"] == 448
    assert comp[1]["ciclo_s"] == 310.072
    assert comp[1]["centros_condicionados"] == 5
    assert comp[1]["superficie_m2"] == 320

    lab = bal["auditoria_compartida_hipotesis"]
    assert lab["cmm_horas_anuales"] == 1264.4
    assert lab["extraccion_horas_anuales"] == 252.9
    assert lab["total_laboratorio_horas_anuales"] == 1517.3


def test_documentacion_tapa_sin_enlaces_rotos_ni_erratas_historicas():
    """Los documentos Markdown no conservan erratas H11, pose z=81,575 ni enlaces rotos."""
    rutas = (ROOT / "docs/rutas-fabricacion.md").read_text(encoding="utf-8")
    def_piezas = (ROOT / "docs/definicion-tecnica-piezas.md").read_text(
        encoding="utf-8"
    )
    diseno = (ROOT / "docs/diseno-fabricacion-estudio.md").read_text(encoding="utf-8")
    rend = (ROOT / "docs/rendimiento-produccion.md").read_text(encoding="utf-8")
    dist = (ROOT / "docs/distribucion-planta.md").read_text(encoding="utf-8")

    for texto in (rutas, def_piezas, diseno):
        assert "+0,15/0" not in texto
        assert "10,15" not in texto

    assert "81,575" not in rutas
    assert "81,575" not in diseno
    assert "80,057 mm" in diseno
    assert "mecanica-tapa.json" in rutas
    assert "[tapa](#ciclo-repetitivo-preliminar-de-la-tapa)" in rutas
    assert "### Ciclo repetitivo preliminar de la tapa" in rutas.splitlines()
    assert "PC-TAP-1" in rutas and "PC-TAP-5" in rutas
    assert "comparativa_escenarios_TAP_01" in rutas

    assert "declaracion-intenciones-cierre-tapa-culata.md" not in rend
    assert "1.264,4 h/año" in dist

    dicc = (ROOT / "docs/diccionario-codigos-culata-ciguenal.html").read_text(
        encoding="utf-8"
    )
    assert "ranura perimetral de estanqueidad (retirada)" not in dicc
    assert "revision_estabilizada" in dicc
    assert "PC-TAP-1" in dicc
    assert "+0,090/0,000 mm" in dicc
    for zone in ("TAP-1", "TAP-2", "TAP-3", "TAP-4", "TAP-5", "TAP-6"):
        assert f'"{zone}"' in dicc
