"""Estima el coste laboral anual de fabricación en planta (Bloque 2, V300000)."""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
COBERTURA = ROOT / "data/fabricacion/resultados/cobertura-turno-u45.json"
DIMENSIONADO = ROOT / "data/fabricacion/resultados/dimensionado-plantilla.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DESTINO = ROOT / "data/costes/resultados/costes-laboral-v300000.json"

FECHA_CONSULTA = "2026-12-06"
ESCENARIOS = ("minimo", "central", "maximo")
FAMILIAS = ("culata", "tapa", "ciguenal")

# Convenio Metal Cuenca 2025-2028 (REGCON 16000185011981, BOP n.º 27, 2026-03-04) — Anexo III 2026: (SB/mes, CC/mes, PG/día)
TABLA_CUENCA_2026: dict[str, tuple[float, float, float]] = {
    "3": (1173.04, 122.89, 6.11),
    "4": (1139.72, 119.40, 5.93),
    "5_I": (1097.60, 114.99, 5.71),
    "5_II": (1063.14, 111.38, 5.53),
    "6_I": (1031.55, 108.07, 5.37),
    "6_II": (995.56, 104.30, 5.18),
    "7": (976.24, 102.27, 5.08),
}
J_2026, J_2028, VACACIONES_DIAS = 1774.0, 1770.0, 22.0
PLUS_TURNICIDAD_PCT, PLUS_NOCTURNIDAD_PCT = 0.10, 0.25

# Cotización empresarial TGSS 2026 (Orden PJC/297/2026, RDL 3/2026, LGSS DA 61.ª)
TGSS_ORDINARIA = {"cc": 0.2360, "desempleo": 0.0550, "fogasa": 0.0020, "fp": 0.0060, "mei_empresa": 0.0075}
TGSS_BASE = round(sum(TGSS_ORDINARIA.values()), 4)
ATEP_DIV29, ATEP_DIV25 = 0.0280, 0.0385
TGSS_DIV29, TGSS_DIV25 = round(TGSS_BASE + ATEP_DIV29, 4), round(TGSS_BASE + ATEP_DIV25, 4)
BASE_MIN_31D, BASE_MAX_2026 = round(47.48 * 31.0, 2), 5101.20
BASES_MIN_MENSUAL_2026 = {"3": 1435.20, "4": 1424.40}

# Encuadre (minimo, central, maximo) y agrupación de indirectos (sin reparto a familias)
ENCUADRE = {
    "culata": ("6_II", "6_I", "5_II"),
    "tapa": ("6_II", "6_I", "5_II"),
    "ciguenal": ("6_II", "6_I", "5_II"),
    "manutencion": ("6_I", "5_II", "5_II"),
    "mant_mecanico": ("5_II", "5_I", "4"),
    "mant_electrico_cnc": ("5_II", "5_I", "4"),
    "mant_polivalente": ("5_II", "5_I", "4"),
    "calidad_lab_sup03": ("4", "4", "3"),
    "calidad_verificador": ("6_I", "5_II", "5_I"),
    "utillaje_sup04": ("5_II", "5_I", "4"),
    "coordinador_turno": ("4", "3", "3"),
}
INDIRECTOS = {
    "manutencion": ("manutencion",),
    "mantenimiento": ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente"),
    "calidad_metrologia": ("calidad_lab_sup03", "calidad_verificador"),
    "utillaje_coordinacion": ("utillaje_sup04", "coordinador_turno"),
}

# INE ETCL (medias mensuales por trimestre; suma anual = sum(T1..T4) * 3)
ETCL_6044_2025 = {
    "ETCL2391_horas_pactadas": [165.1, 165.1, 165.4, 165.3],
    "ETCL2385_vacaciones": [3.5, 4.2, 23.7, 7.4],
    "ETCL2384_fiestas": [6.1, 9.6, 4.8, 10.2],
    "ETCL2383_it": [9.4, 9.5, 9.3, 9.6],
    "ETCL2382_maternidad_paternidad": [1.1, 1.2, 1.3, 1.2],
    "ETCL2381_permisos_remunerados": [0.8, 0.7, 0.7, 0.8],
}
ETCL_6061_CLM = {
    "ETCL3924_coste_laboral_total": {"2025_t1_t4": [3103.74, 3305.56, 3127.48, 3374.83], "2026_t1": 3200.11, "2026_t2": 3392.93},
    "ETCL3923_coste_salarial_total": {"2025_t1_t4": [2244.33, 2455.03, 2280.09, 2511.24], "2026_t1": 2318.56, "2026_t2": 2490.36},
    "ETCL3919_cotizaciones_obligatorias": {"2025_t1_t4": [812.72, 813.06, 813.26, 820.33], "2026_t1": 836.11, "2026_t2": 846.28},
}

FUENTES = [
    {"id": "REGCON-CUENCA-16000185011981", "emisor": "REGCON / MITES", "fecha": "2026-03-04", "valor": "Convenio Metal Cuenca 2025-2028 (código 16000185011981)", "url": "https://expinterweb.mites.gob.es/regcon/pub/consultaCodigoMapas?convenioMapa=16000185011981"},
    {"id": "BOP-CUENCA-27-2026", "emisor": "Diputación de Cuenca (BOP n.º 27, anuncio 495)", "fecha": "2026-03-04", "valor": "Publicación oficial Convenio Metal Cuenca 2025-2028", "url": "https://www.dipucuenca.es/boletin-oficial-de-la-provincia"},
    {"id": "ASPROMETAL-CUENCA-2025-2028", "emisor": "ASPROMETAL", "fecha": "2026-03-04", "valor": "Texto íntegro y Anexo III (tabla 2026): J=1.774/1.770 h, 22 d vac., 3 pagas, PG, 10 % turn., 25 % noct.", "url": "https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf"},
    {"id": "CCOO-CLM-CUENCA-2025-2028", "emisor": "CCOO Industria CLM", "fecha": "2026-03-04", "valor": "Copia íntegra Convenio Metal Cuenca 2025-2028", "url": "https://castillalamancha.ccoo.es/21386726f2b7994711ee31a233f88c43000052.pdf"},
    {"id": "IV-CEM-BOE-A-2022-479", "emisor": "BOE", "fecha": "2022-01-12", "valor": "arts. 35-37 (grupos profesionales del sector del metal)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2022-479"},
    {"id": "ORDEN-PJC-297-2026", "emisor": "BOE", "fecha": "2026-03-31", "valor": "CC 23,60 %, Desemp. 5,50 %, FOGASA 0,20 %, FP 0,60 %; bases mín./máx. 2026", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296"},
    {"id": "RDL-3-2026", "emisor": "BOE", "fecha": "2026-02-04", "valor": "MEI empresa 2026 = 0,75 % y DA 61.ª LGSS (AT/EP CNAE-2025)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2026-2548"},
    {"id": "RDL-2-2023", "emisor": "BOE", "fecha": "2023-03-17", "valor": "DT 43.ª LGSS (despliegue MEI y base máxima)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2023-6967"},
    {"id": "RD-10-2025-CNAE2025", "emisor": "BOE", "fecha": "2025-01-15", "valor": "CNAE-2025 Div. 29 (29.32) y Div. 25 (25.53)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2025-587"},
    {"id": "ET-RDL-2-2015", "emisor": "BOE", "fecha": "2015-10-24", "valor": "art. 35.2 (tope 80 h/año extra) y art. 36 (nocturno y turnos)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430"},
    {"id": "LGSS-RDL-8-2015", "emisor": "BOE", "fecha": "2015-10-31", "valor": "art. 147 y DA 61.ª (AT/EP 2026: Div. 29 = 2,80 %, Div. 25 = 3,85 %)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724"},
    {"id": "INE-ETCL-6044", "emisor": "INE (ETCL 4T25)", "fecha": "2026-03-17", "valor": "Industria España 2025 T1-T4: pactadas 1.982,7; vac. 116,4; fiestas 92,1; IT 113,4; mat. 14,4; perm. 9,0 h/año", "url": "https://www.ine.es/jaxiT3/Tabla.htm?t=6044"},
    {"id": "INE-ETCL-6061", "emisor": "INE (ETCL 2T26)", "fecha": "2026-09-17", "valor": "CLM Industria ETCL3924: 2025 media 4T 3.227,90 €/mes (38.734,83 €/año); 2026T1 3.200,11; 2026T2 3.392,93", "url": "https://www.ine.es/jaxiT3/Tabla.htm?t=6061"},
]


def _coste_grupo(grupo: str, jornada_h: float, tgss_tipo: float) -> dict[str, float | bool]:
    sb, cc, pg = TABLA_CUENCA_2026[grupo]
    dias = jornada_h / 8.0 + VACACIONES_DIAS
    nucleo = round(15.0 * (sb + cc), 2)
    plus_grupo = round(pg * dias, 2)
    turnicidad = round(PLUS_TURNICIDAD_PCT * sb * 12.0, 2)
    nocturnidad = round((dias * 8.0 / 3.0) * PLUS_NOCTURNIDAD_PCT * ((nucleo + plus_grupo) / jornada_h), 2)
    bruto = round(nucleo + plus_grupo + turnicidad + nocturnidad, 2)
    bruto_mes = round(bruto / 12.0, 2)
    ss = round(bruto * tgss_tipo, 2)
    base_min = BASES_MIN_MENSUAL_2026.get(grupo, BASE_MIN_31D)
    return {
        "sb_mes": sb,
        "cc_mes": cc,
        "pg_dia": pg,
        "nucleo_anual": nucleo,
        "plus_grupo": plus_grupo,
        "turnicidad": turnicidad,
        "nocturnidad": nocturnidad,
        "bruto_anual": bruto,
        "bruto_mensual_prorrateado": bruto_mes,
        "dentro_topes_2026": base_min <= bruto_mes <= BASE_MAX_2026,
        "ss_empresa": ss,
        "coste_empresa_anual": round(bruto + ss, 2),
    }


def _bloque(tuplas: list[tuple[int, float, float, float]], continuo: bool) -> dict:
    p_turno = sum(x[0] for x in tuplas)
    p_eq = sum(x[1] for x in tuplas)
    p_nom = sum(x[2] for x in tuplas)
    return {
        "puestos_turno": p_turno,
        "p_equivalente": round(p_eq, 4),
        "p_nomina": round(p_nom, 4) if continuo else int(p_nom),
        "coste_anual_eur": round(sum(x[3] for x in tuplas), 2),
    }


def _evaluar(e: dict, jornada_h: float, ausencia: float, tgss_tipo: float, continuo: bool = False, detallado: bool = False) -> dict:
    unitarios = {g: float(_coste_grupo(g, jornada_h, tgss_tipo)["coste_empresa_anual"]) for g in TABLA_CUENCA_2026}
    factor = e["apertura_h_anuales"] / (jornada_h * (1.0 - ausencia))
    puestos = e["puestos_turno"]

    res = {}
    for idx, esc in enumerate(ESCENARIOS):
        def _calc(rol: str, n: int, esc_idx: int = idx) -> tuple[tuple[int, float, float, float], dict]:
            g = ENCUADRE[rol][esc_idx]
            p_eq = n * factor
            p_nom = p_eq if continuo else math.ceil(p_eq)
            coste = round(p_nom * unitarios[g], 2)
            return (n, p_eq, p_nom, coste), {
                "puestos_turno": n,
                "p_equivalente": round(p_eq, 4),
                "p_nomina": round(p_nom, 4) if continuo else int(p_nom),
                "grupo": g,
                "coste_anual_eur": coste,
            }

        dir_t, dir_d = [], {}
        for fam in FAMILIAS:
            t, d = _calc(fam, puestos["directos"][fam])
            d["coste_eur_pieza_buena"] = round(d["coste_anual_eur"] / e["buenas_por_familia"], 2)
            dir_t.append(t)
            dir_d[fam] = d

        ind_t, ind_d = [], {}
        for bloque, roles in INDIRECTOS.items():
            sub_t, sub_d = [], {}
            for r in roles:
                t, d = _calc(r, puestos["indirectos"][r])
                sub_t.append(t)
                sub_d[r] = d
            ind_t.extend(sub_t)
            ind_d[bloque] = sub_d[roles[0]] if len(roles) == 1 else {**_bloque(sub_t, continuo), "subroles": sub_d}

        sub_dir = _bloque(dir_t, continuo)
        sub_ind = _bloque(ind_t, continuo)
        tot = _bloque(dir_t + ind_t, continuo)
        tot["ref_agregada_eur_pieza"] = round(tot["coste_anual_eur"] / e["buenas_totales"], 2)

        if detallado:
            res[esc] = {
                "directo_por_familia": dir_d,
                "subtotal_directo_planta": sub_dir,
                "indirecto_bolsa_planta": {**ind_d, "subtotal_indirecto_planta": sub_ind},
                "total_planta": tot,
            }
        else:
            res[esc] = {**tot, "directo_eur": sub_dir["coste_anual_eur"], "indirecto_eur": sub_ind["coste_anual_eur"]}
    return res


def _leer_entradas() -> dict:
    cob = datos.load(COBERTURA)
    dim = datos.load(DIMENSIONADO)
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]

    perfil = cob["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    g = cob["simulaciones_directos"]["polivalente_78_con_relevo_pausas"]["dotacion_por_grupo"]
    rec_mitad = int(g["recepcion_comun"]) // 2
    mant_esp = cob["mantenimiento"]["especialidades_por_turno"]
    mant_plan = cob["mantenimiento"]["plan_preventivo_estimado"]
    cal = cob["calidad_y_utillaje"]["calidad_por_turno"]
    uti = cob["calidad_y_utillaje"]["utillaje_y_coordinacion_por_turno"]

    return {
        "sha256": {p.relative_to(ROOT).as_posix(): datos.digest(p) for p in (COBERTURA, DIMENSIONADO, RENDIMIENTO)},
        "perfil_operativo": perfil["id"],
        "apertura_h_anuales": float(dim["programa"]["apertura_h_anuales"]),
        "buenas_por_familia": int(rend["buenas_por_familia"]),
        "buenas_totales": int(rend["buenas_por_familia"]) * int(rend["familias"]),
        "entradas_planificadas_por_familia": int(rend["entradas_planificadas_por_familia"]),
        "puestos_turno": {
            "directos": {"culata": int(g["CUL"]) + rec_mitad, "tapa": int(g["TAP"]) + rec_mitad, "ciguenal": int(g["CIG"])},
            "indirectos": {
                "manutencion": int(cob["intralogistica_conciliada"]["total_conductores_turno_base"]),
                "mant_mecanico": int(mant_esp["mecanico_hidraulico_neumatico"]),
                "mant_electrico_cnc": int(mant_esp["electrico_electronico_cnc"]),
                "mant_polivalente": int(mant_esp["polivalente_preventivo_correctivo"]),
                "calidad_lab_sup03": int(cal["tecnico_laboratorio_sup03"]),
                "calidad_verificador": int(cal["verificador_calidad_planta"]),
                "utillaje_sup04": int(uti["tecnico_utillaje_preajuste_sup04"]),
                "coordinador_turno": int(uti["coordinador_jefe_turno"]),
            },
        },
        "mantenimiento_preventivo_h": {
            "lv_anuales": float(mant_plan["horas_lv_anuales"]),
            "fuera_turno_bloque_4_4": float(mant_plan["horas_fuera_turno_anuales"]),
        },
        "intralogistica_antecedente_tripulado": {
            "conductores_turno_anterior": int(cob["intralogistica_conciliada"]["antecedente_tripulado"]["total_conductores_turno_anterior"]),
            "conductores_turno_residual_agv": int(cob["intralogistica_conciliada"]["total_conductores_turno_base"]),
            "conductores_turno_sensibilidad_residual": int(cob["intralogistica_conciliada"]["total_conductores_turno_sensibilidad_residual"]),
        },
    }


def _resumen_etcl() -> dict:
    s = {k: round(sum(v) * 3.0, 1) for k, v in ETCL_6044_2025.items()}
    h_pact = s["ETCL2391_horas_pactadas"]
    h_neta = round(h_pact - s["ETCL2385_vacaciones"] - s["ETCL2384_fiestas"], 1)
    it = s["ETCL2383_it"]
    amp = round(it + s["ETCL2382_maternidad_paternidad"] + s["ETCL2381_permisos_remunerados"], 1)

    clm = {
        k: {
            "2025_t1_t4_eur_mes": d["2025_t1_t4"],
            "2025_media_4t_eur_mes": round(sum(d["2025_t1_t4"]) / 4.0, 2),
            "2025_media_4t_eur_ano": round(sum(d["2025_t1_t4"]) * 3.0, 2),
            "2026_t1_eur_mes": d["2026_t1"],
            "2026_t2_eur_mes": d["2026_t2"],
        }
        for k, d in ETCL_6061_CLM.items()
    }
    return {
        "tabla_6061_clm_industria": clm,
        "tabla_6044_industria_espana_2025": {
            "sumas_anuales_h": {**s, "horas_pactadas_netas": h_neta, "horas_ausencias_ampliadas": amp},
            "tasas_ausencia": {
                "it_sobre_pactadas": it / h_pact,
                "it_sobre_neta": it / h_neta,
                "ausencias_ampliadas_sobre_neta": amp / h_neta,
            },
        },
    }


def calcular_modelo(e: dict) -> dict:
    etcl = _resumen_etcl()
    tasas = etcl["tabla_6044_industria_espana_2025"]["tasas_ausencia"]

    unitarios = {g: _coste_grupo(g, J_2026, TGSS_DIV29) for g in TABLA_CUENCA_2026}
    base = _evaluar(e, J_2026, 0.0, TGSS_DIV29, continuo=False, detallado=True)
    bc = base["central"]["total_planta"]

    espec_sens = {
        "1_absentismo_it_pactadas_5_72pct": (J_2026, tasas["it_sobre_pactadas"], TGSS_DIV29, False, None),
        "2_absentismo_it_neta_6_39pct": (J_2026, tasas["it_sobre_neta"], TGSS_DIV29, False, None),
        "3_ausencias_ampliadas_neta_7_71pct": (J_2026, tasas["ausencias_ampliadas_sobre_neta"], TGSS_DIV29, False, None),
        "4_atep_cnae_div25_34_50pct": (J_2026, 0.0, TGSS_DIV25, False, None),
        "5_fte_continuo_sin_redondeo": (J_2026, 0.0, TGSS_DIV29, True, None),
        "6_jornada_2028_1770h": (J_2028, 0.0, TGSS_DIV29, False, None),
        "7_intralogistica_residual_3_conductores": (
            J_2026,
            0.0,
            TGSS_DIV29,
            False,
            e["intralogistica_antecedente_tripulado"]["conductores_turno_sensibilidad_residual"],
        ),
    }
    sensibilidades = {}
    for nombre, (j_h, aus, tgss, cont, man_turno) in espec_sens.items():
        e_eval = e
        if man_turno is not None:
            e_eval = {**e, "puestos_turno": {**e["puestos_turno"], "indirectos": {**e["puestos_turno"]["indirectos"], "manutencion": man_turno}}}
        res = _evaluar(e_eval, j_h, aus, tgss, continuo=cont, detallado=False)
        sc = res["central"]
        delta = round(sc["coste_anual_eur"] - bc["coste_anual_eur"], 2)
        sensibilidades[nombre] = {
            "parametros": {"jornada_h": j_h, "ausencia_a": aus, "tgss_tipo": tgss, "continuo": cont, "manutencion_puestos_turno": man_turno},
            "resultados": res,
            "delta_central_eur_ano": delta,
            "delta_central_pct": round(delta / bc["coste_anual_eur"] * 100.0, 2),
            "delta_central_personas": round(sc["p_nomina"] - bc["p_nomina"], 4),
        }

    # Contraste trazable frente al escenario tripulado anterior (16 conductores/turno, 101 puestos totales)
    n_ant = e["intralogistica_antecedente_tripulado"]["conductores_turno_anterior"]
    e_trip = {**e, "puestos_turno": {**e["puestos_turno"], "indirectos": {**e["puestos_turno"]["indirectos"], "manutencion": n_ant}}}
    res_trip = _evaluar(e_trip, J_2026, 0.0, TGSS_DIV29, continuo=False, detallado=True)
    contraste_tripulado = {
        esc: {
            "manutencion_anterior_eur": res_trip[esc]["indirecto_bolsa_planta"]["manutencion"]["coste_anual_eur"],
            "manutencion_residual_agv_eur": base[esc]["indirecto_bolsa_planta"]["manutencion"]["coste_anual_eur"],
            "ahorro_anual_manutencion_eur": round(
                res_trip[esc]["indirecto_bolsa_planta"]["manutencion"]["coste_anual_eur"]
                - base[esc]["indirecto_bolsa_planta"]["manutencion"]["coste_anual_eur"],
                2,
            ),
            "total_planta_anterior_eur": res_trip[esc]["total_planta"]["coste_anual_eur"],
            "total_planta_actual_eur": base[esc]["total_planta"]["coste_anual_eur"],
            "p_nomina_manutencion_anterior": res_trip[esc]["indirecto_bolsa_planta"]["manutencion"]["p_nomina"],
            "p_nomina_manutencion_actual": base[esc]["indirecto_bolsa_planta"]["manutencion"]["p_nomina"],
            "reduccion_personas_nomina": (
                res_trip[esc]["total_planta"]["p_nomina"] - base[esc]["total_planta"]["p_nomina"]
            ),
        }
        for esc in ESCENARIOS
    }

    return {
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "encuadre_roles": {k: list(v) for k, v in ENCUADRE.items()},
        "parametros_tgss_2026": {**TGSS_ORDINARIA, "base_ordinaria": TGSS_BASE, "atep_div29": ATEP_DIV29, "atep_div25": ATEP_DIV25, "total_div29": TGSS_DIV29, "total_div25": TGSS_DIV25, "todos_dentro_topes": all(v["dentro_topes_2026"] for v in unitarios.values())},
        "coste_unitario_por_grupo_2026": unitarios,
        "totales_base_a0": base,
        "contraste_escenario_tripulado_anterior": contraste_tripulado,
        "sensibilidades": sensibilidades,
        "contraste_etcl_no_adoptado": etcl,
        "fuentes": FUENTES,
    }


def main() -> None:
    payload = calcular_modelo(_leer_entradas())
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
