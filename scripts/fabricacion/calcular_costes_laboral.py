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

# Convenio Colectivo del Metal de Cuenca 2025-2028 (REGCON 16000185011981, BOP n.º 27 de 2026-03-04)
# Anexo III tabla 2026: (SB €/mes, CC €/mes, PG €/día efectivo + 22 días laborables de vacaciones)
TABLA_CUENCA_2026: dict[str, tuple[float, float, float]] = {
    "3": (1173.04, 122.89, 6.11),
    "4": (1139.72, 119.40, 5.93),
    "5_I": (1097.60, 114.99, 5.71),
    "5_II": (1063.14, 111.38, 5.53),
    "6_I": (1031.55, 108.07, 5.37),
    "6_II": (995.56, 104.30, 5.18),
    "7": (976.24, 102.27, 5.08),
}
J_2026 = 1774.0
J_2028 = 1770.0
VACACIONES_DIAS = 22.0
PLUS_TURNICIDAD_PCT = 0.10
PLUS_NOCTURNIDAD_PCT = 0.25

# Cotización empresarial TGSS 2026 (Orden PJC/297/2026, RDL 3/2026, RDL 2/2023, LGSS DA 61.ª)
TGSS_ORDINARIA = {
    "contingencias_comunes": 0.2360,
    "desempleo_indefinido": 0.0550,
    "fogasa": 0.0020,
    "formacion_profesional": 0.0060,
    "mei_empresa_2026": 0.0075,
}
TGSS_BASE_ORDINARIA = round(sum(TGSS_ORDINARIA.values()), 4)
ATEP_DIV29_2026 = {"it": 0.0160, "ims": 0.0120, "total": 0.0280}
ATEP_DIV25_2026 = {"it": 0.0200, "ims": 0.0185, "total": 0.0385}
TGSS_DIV29 = round(TGSS_BASE_ORDINARIA + ATEP_DIV29_2026["total"], 4)
TGSS_DIV25 = round(TGSS_BASE_ORDINARIA + ATEP_DIV25_2026["total"], 4)

# Referencia orientativa de bases TGSS 2026 (Orden PJC/297/2026, arts. 2-3):
# Grupos profesionales 3-4 -> grupos cotización TGSS 3 / 4-7 (mensuales: 1.435,20 / 1.424,40 €/mes).
# Grupos profesionales 5 I-7 -> grupos cotización TGSS 8-10 (base diaria 47,48 €/día -> 1.471,88 € en 31 d).
BASE_MIN_31D_DIARIO_2026 = round(47.48 * 31.0, 2)
BASES_MIN_REF_2026 = {
    "3": 1435.20,
    "4": 1424.40,
    "5_I": BASE_MIN_31D_DIARIO_2026,
    "5_II": BASE_MIN_31D_DIARIO_2026,
    "6_I": BASE_MIN_31D_DIARIO_2026,
    "6_II": BASE_MIN_31D_DIARIO_2026,
    "7": BASE_MIN_31D_DIARIO_2026,
}
BASE_MAX_2026 = 5101.20

# Encuadre por rol: grupos (minimo, central, maximo), nivel de trazabilidad y justificación funcional
ENCUADRE_DIRECTOS = ["6_II", "6_I", "5_II"]
ENCUADRE_ROLES = {
    "culata": {"grupos": ENCUADRE_DIRECTOS, "nivel": "3", "criterio": "IV CEM arts. 35-37: operación CNC automatizada con polivalencia intrafamilia, carga/descarga, control en puesto y reglajes básicos (6 II especialista / 6 I oficial 3.ª / 5 II oficial 2.ª)"},
    "tapa": {"grupos": ENCUADRE_DIRECTOS, "nivel": "3", "criterio": "IV CEM arts. 35-37: operación CNC, desbarbado, lavado y control en puesto con polivalencia intrafamilia (6 II / 6 I / 5 II)"},
    "ciguenal": {"grupos": ENCUADRE_DIRECTOS, "nivel": "3", "criterio": "IV CEM arts. 35-37: operación células Fe (torneado, rectificado, inducción, lavado, equilibrado) con polivalencia intrafamilia (6 II / 6 I / 5 II)"},
    "manutencion": {"grupos": ["6_I", "5_II", "5_II"], "nivel": "2/3", "criterio": "Cuenca 2026 literal: Conductor de maquinaria en 5 II (central/máx.); cota mínima 6 I (P. de Almacén) como referencia baja de puestos de almacén/muelles"},
    "mant_mecanico": {"grupos": ["5_II", "5_I", "4"], "nivel": "2/3", "criterio": "Cuenca 2026 / IV CEM: mantenimiento mecánico-hidráulico-neumático (5 II oficial 2.ª / 5 I oficial 1.ª / 4 ejecución autónoma compleja)"},
    "mant_electrico_cnc": {"grupos": ["5_II", "5_I", "4"], "nivel": "2/3", "criterio": "Cuenca 2026 / IV CEM: mantenimiento eléctrico, accionamientos y diagnóstico CNC/PLC (5 II / 5 I / 4)"},
    "mant_polivalente": {"grupos": ["5_II", "5_I", "4"], "nivel": "2/3", "criterio": "Cuenca 2026 / IV CEM: preventivo sistemático L-V y apoyo correctivo multimáquina (5 II / 5 I / 4)"},
    "calidad_lab_sup03": {"grupos": ["4", "4", "3"], "nivel": "2", "criterio": "Cuenca 2026 literal: Técnico de laboratorio en Grupo 4 (CMM, VDA 19.1, metalografía); techo en Grupo 3 por autonomía técnica de método"},
    "calidad_verificador": {"grupos": ["6_I", "5_II", "5_I"], "nivel": "3", "criterio": "IV CEM arts. 35-37: verificación metrológica y control en puertas PC de planta bajo pautas definidas (6 I / 5 II / 5 I)"},
    "utillaje_sup04": {"grupos": ["5_II", "5_I", "4"], "nivel": "3", "criterio": "IV CEM arts. 35-37: preajuste, montaje y puesta a punto de herramientas y utillajes CNC en SUP-04 (5 II / 5 I / 4)"},
    "coordinador_turno": {"grupos": ["4", "3", "3"], "nivel": "2", "criterio": "Cuenca 2026 literal (clasificación profesional): responsabilidad de turno completo (101 puestos) en Grupo 3 (Jefe de taller cualificado); cota mínima en Grupo 4 (Encargado de gran empresa)"},
}

# INE Encuesta Trimestral de Coste Laboral (consulta 2026-12-06)
ETCL_6044_2025_T1_T4 = {
    "ETCL2391_horas_pactadas": [165.1, 165.1, 165.4, 165.3],
    "ETCL2385_vacaciones": [3.5, 4.2, 23.7, 7.4],
    "ETCL2384_fiestas": [6.1, 9.6, 4.8, 10.2],
    "ETCL2383_it": [9.4, 9.5, 9.3, 9.6],
    "ETCL2382_maternidad_paternidad": [1.1, 1.2, 1.3, 1.2],
    "ETCL2381_permisos_remunerados": [0.8, 0.7, 0.7, 0.8],
}
ETCL_6061_CLM_INDUSTRIA = {
    "ETCL3924_coste_laboral_total": {"2025_t1_t4": [3103.74, 3305.56, 3127.48, 3374.83], "2026_t1": 3200.11, "2026_t2": 3392.93},
    "ETCL3923_coste_salarial_total": {"2025_t1_t4": [2244.33, 2455.03, 2280.09, 2511.24], "2026_t1": 2318.56, "2026_t2": 2490.36},
    "ETCL3919_cotizaciones_obligatorias": {"2025_t1_t4": [812.72, 813.06, 813.26, 820.33], "2026_t1": 836.11, "2026_t2": 846.28},
}

FUENTES = [
    {"id": "REGCON-CUENCA-16000185011981", "emisor": "REGCON / MITES", "fecha": "2026-03-04", "valor": "Ficha inscripción Convenio Metal Cuenca 2025-2028 (código 16000185011981, vigencia 2025-01-01 a 2028-12-31)", "url": "https://expinterweb.mites.gob.es/regcon/pub/consultaCodigoMapas?convenioMapa=16000185011981"},
    {"id": "BOP-CUENCA-27-2026", "emisor": "Diputación de Cuenca (BOP n.º 27, anuncio 495)", "fecha": "2026-03-04", "valor": "Publicación oficial Convenio Colectivo del Metal para la provincia de Cuenca 2025-2028", "url": "https://www.dipucuenca.es/boletin-oficial-de-la-provincia"},
    {"id": "ASPROMETAL-CUENCA-2025-2028", "emisor": "ASPROMETAL (repositorio convenios)", "fecha": "2026-03-04", "valor": "Texto íntegro y Anexo III (tabla 2026): J=1.774 h (2025-2027), J=1.770 h (2028), 22 d vac., 3 pagas, PG, 10 % turnicidad, 25 % nocturnidad", "url": "https://www.asprometal.es/convenios_colectivos/16/582-ConvenioCuenca2025-2028.pdf"},
    {"id": "CCOO-CLM-CUENCA-2025-2028", "emisor": "CCOO Industria CLM", "fecha": "2026-03-04", "valor": "Copia íntegra Convenio Colectivo Metal Cuenca 2025-2028", "url": "https://castillalamancha.ccoo.es/21386726f2b7994711ee31a233f88c43000052.pdf"},
    {"id": "IV-CEM-BOE-A-2022-479", "emisor": "BOE", "fecha": "2022-01-12", "valor": "arts. 35-37 (encuadre en grupos profesionales del sector del metal)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2022-479"},
    {"id": "ORDEN-PJC-297-2026", "emisor": "BOE", "fecha": "2026-03-31", "valor": "arts. 1-4, 16-17 y 33: CC 23,60 %, Desemp. 5,50 %, FOGASA 0,20 %, FP 0,60 %; base máx. 5.101,20 €/mes; mín. 1.435,20 (G3) / 1.424,40 (G4-7) €/mes", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296"},
    {"id": "RDL-3-2026", "emisor": "BOE", "fecha": "2026-02-04", "valor": "art. 3 (MEI empresa 2026 = 0,75 %; total 0,90 %) y DA 61.ª LGSS (tarifa AT/EP 2026 CNAE-2025)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2026-2548"},
    {"id": "RDL-2-2023", "emisor": "BOE", "fecha": "2023-03-17", "valor": "DT 43.ª LGSS (despliegue plurianual MEI y destope base máxima)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2023-6967"},
    {"id": "RD-10-2025-CNAE2025", "emisor": "BOE", "fecha": "2025-01-15", "valor": "CNAE-2025 División 29 (29.32) y División 25 (25.53, ex CNAE-2009 2562)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2025-587"},
    {"id": "ET-RDL-2-2015", "emisor": "BOE", "fecha": "2015-10-24", "valor": "art. 35.2 (tope 80 h/año horas extra) y art. 36 (trabajo nocturno 22:00-06:00 y a turnos)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430"},
    {"id": "LGSS-RDL-8-2015", "emisor": "BOE", "fecha": "2015-10-31", "valor": "art. 147 (base de cotización) y DA 61.ª (tarifa AT/EP 2026: Div. 29 = 2,80 %, Div. 25 = 3,85 %)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724"},
    {"id": "INE-ETCL-6044", "emisor": "INE (ETCL 4T25)", "fecha": "2026-03-17", "valor": "Industria España 2025 T1-T4: pactadas 660,9; vac. 38,8; fiestas 30,7; IT 37,8; mat. 4,8; perm. 3,0 (h/mes-trim.)", "url": "https://www.ine.es/jaxiT3/Tabla.htm?t=6044"},
    {"id": "INE-ETCL-6061", "emisor": "INE (ETCL 2T26)", "fecha": "2026-09-17", "valor": "CLM Industria ETCL3924: 2025 media 4T 3.227,90 €/mes (38.734,83 €/año); 2026T1 3.200,11; 2026T2 3.392,93 €/mes", "url": "https://www.ine.es/jaxiT3/Tabla.htm?t=6061"},
]


def _limpiar(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def _coste_grupo(grupo: str, jornada_h: float, tgss_tipo: float) -> dict[str, float | bool]:
    sb, cc, pg = TABLA_CUENCA_2026[grupo]
    dias_computables = jornada_h / 8.0 + VACACIONES_DIAS
    nucleo = round(15.0 * (sb + cc), 2)
    plus_grupo = round(pg * dias_computables, 2)
    turnicidad = round(PLUS_TURNICIDAD_PCT * sb * 12.0, 2)
    valor_hora_ord = (nucleo + plus_grupo) / jornada_h
    # Art. 11 (25 % en 22:00-06:00) + art. 28 (habitualidad >= 7 de 11 meses -> incluido en 22 días de vacaciones)
    horas_nocturnas_retribuidas = dias_computables * 8.0 / 3.0
    nocturnidad = round(horas_nocturnas_retribuidas * PLUS_NOCTURNIDAD_PCT * valor_hora_ord, 2)
    bruto = round(nucleo + plus_grupo + turnicidad + nocturnidad, 2)
    bruto_mensual = round(bruto / 12.0, 2)
    ss_empresa = round(bruto * tgss_tipo, 2)
    coste_empresa = round(bruto + ss_empresa, 2)
    return {
        "sb_mes": sb,
        "cc_mes": cc,
        "pg_dia": pg,
        "dias_computables_pg": dias_computables,
        "horas_nocturnas_retribuidas": round(horas_nocturnas_retribuidas, 4),
        "nucleo_anual": nucleo,
        "plus_grupo": plus_grupo,
        "turnicidad": turnicidad,
        "nocturnidad": nocturnidad,
        "bruto_anual": bruto,
        "bruto_mensual_prorrateado": bruto_mensual,
        "base_min_ref_mensual_2026": BASES_MIN_REF_2026[grupo],
        "base_max_mensual_2026": BASE_MAX_2026,
        "dentro_topes_orientativos_2026": BASES_MIN_REF_2026[grupo] <= bruto_mensual <= BASE_MAX_2026,
        "solidaridad_eur_ano": 0.0,
        "ss_empresa": ss_empresa,
        "coste_empresa_anual": coste_empresa,
    }


def _valorar_rol(
    n_turno: int,
    apertura_h: float,
    jornada_h: float,
    ausencia: float,
    grupo: str,
    coste_unitario: float,
    continuo: bool = False,
) -> dict:
    p_eq = n_turno * apertura_h / (jornada_h * (1.0 - ausencia))
    p_nom = p_eq if continuo else math.ceil(p_eq)
    return {
        "puestos_turno": n_turno,
        "p_equivalente": round(p_eq, 4),
        "p_nomina": round(p_nom, 4) if continuo else int(p_nom),
        "grupo": grupo,
        "coste_anual_eur": round(p_nom * coste_unitario, 2),
        "_p_eq_exact": p_eq,
        "_p_nom_exact": p_nom,
    }


def _agregar_bloque(items: dict[str, dict], continuo: bool, con_subroles: bool = False) -> dict:
    p_turno = sum(x["puestos_turno"] for x in items.values())
    p_eq = sum(x["_p_eq_exact"] for x in items.values())
    p_nom = sum(x["_p_nom_exact"] for x in items.values())
    coste = round(sum(x["coste_anual_eur"] for x in items.values()), 2)
    out = {
        "puestos_turno": p_turno,
        "p_equivalente": round(p_eq, 4),
        "p_nomina": round(p_nom, 4) if continuo else int(p_nom),
        "coste_anual_eur": coste,
        "_p_eq_exact": p_eq,
        "_p_nom_exact": p_nom,
    }
    if con_subroles:
        out["subroles"] = {k: _limpiar(v) for k, v in items.items()}
    return out


def _evaluar(e: dict, jornada_h: float, ausencia: float, tgss_tipo: float, continuo: bool = False) -> dict:
    unitarios = {g: _coste_grupo(g, jornada_h, tgss_tipo) for g in TABLA_CUENCA_2026}
    apertura_h = e["apertura_h_anuales"]
    buenas_fam = e["buenas_por_familia"]
    buenas_tot = e["buenas_totales"]
    puestos = e["puestos_turno"]

    res = {}
    for idx, esc in enumerate(ESCENARIOS):
        def _rol(rol_id: str, n: int, esc_idx: int = idx) -> dict:
            g = ENCUADRE_ROLES[rol_id]["grupos"][esc_idx]
            return _valorar_rol(n, apertura_h, jornada_h, ausencia, g, float(unitarios[g]["coste_empresa_anual"]), continuo)

        directos_raw = {}
        for fam in ("culata", "tapa", "ciguenal"):
            d = _rol(fam, puestos["directos"][fam])
            d["coste_eur_pieza_buena"] = round(d["coste_anual_eur"] / buenas_fam, 2)
            directos_raw[fam] = d
        sub_dir = _agregar_bloque(directos_raw, continuo)

        manut = _rol("manutencion", puestos["indirectos"]["manutencion"])
        mant = _agregar_bloque(
            {r: _rol(r, puestos["indirectos"][r]) for r in ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")},
            continuo,
            con_subroles=True,
        )
        calidad = _agregar_bloque(
            {r: _rol(r, puestos["indirectos"][r]) for r in ("calidad_lab_sup03", "calidad_verificador")},
            continuo,
            con_subroles=True,
        )
        utillaje = _agregar_bloque(
            {r: _rol(r, puestos["indirectos"][r]) for r in ("utillaje_sup04", "coordinador_turno")},
            continuo,
            con_subroles=True,
        )
        bloques_ind = {"manutencion": manut, "mantenimiento": mant, "calidad_metrologia": calidad, "utillaje_coordinacion": utillaje}
        sub_ind = _agregar_bloque(bloques_ind, continuo)

        tot = _agregar_bloque({"directo": sub_dir, "indirecto": sub_ind}, continuo)
        res[esc] = {
            "directo_por_familia": {k: _limpiar(v) for k, v in directos_raw.items()},
            "subtotal_directo_planta": _limpiar(sub_dir),
            "indirecto_bolsa_planta": {
                **{k: _limpiar(v) for k, v in bloques_ind.items()},
                "subtotal_indirecto_planta": _limpiar(sub_ind),
            },
            "total_planta": {
                **_limpiar(tot),
                "ref_agregada_eur_pieza": round(tot["coste_anual_eur"] / buenas_tot, 2),
            },
        }
    return res


def _leer_entradas() -> dict:
    cob = datos.load(COBERTURA)
    dim = datos.load(DIMENSIONADO)
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]

    perfil = cob["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    grupo = cob["simulaciones_directos"]["polivalente_78_con_relevo_pausas"]["dotacion_por_grupo"]
    rec_comun = int(grupo["recepcion_comun"])
    if rec_comun % 2 != 0:
        raise ValueError(f"recepcion_comun debe ser par para reparto 50/50 CUL/TAP: {rec_comun}")
    rec_mitad = rec_comun // 2

    cul = int(grupo["CUL"]) + rec_mitad
    tap = int(grupo["TAP"]) + rec_mitad
    cig = int(grupo["CIG"])

    intra = cob["intralogistica_conciliada"]
    mant = cob["mantenimiento"]
    mant_esp = mant["especialidades_por_turno"]
    mant_plan = mant["plan_preventivo_estimado"]
    cal = cob["calidad_y_utillaje"]["calidad_por_turno"]
    uti = cob["calidad_y_utillaje"]["utillaje_y_coordinacion_por_turno"]

    apertura_h = float(dim["programa"]["apertura_h_anuales"])
    recursos_dim = {r["id"]: int(r["personas_simultaneas_por_turno"]) for r in dim["plantilla_entrada"]["recursos"]}
    if (
        recursos_dim["produccion_culata"] != cul
        or recursos_dim["produccion_tapa"] != tap
        or recursos_dim["produccion_ciguenal"] != cig
        or recursos_dim["manutencion"] != int(intra["total_conductores_turno_base"])
        or recursos_dim["mantenedores"] != int(mant_esp["total"])
        or recursos_dim["metrologia_compartida"] != int(cal["total"])
        or int(dim["plantilla_entrada"]["utillaje_y_coordinacion_por_turno"]["total"]) != int(uti["total"])
    ):
        raise ValueError("Desajuste entre cobertura-turno-u45.json y dimensionado-plantilla.json")

    return {
        "sha256": {
            p.relative_to(ROOT).as_posix(): datos.digest(p)
            for p in (COBERTURA, DIMENSIONADO, RENDIMIENTO)
        },
        "perfil_operativo": perfil["id"],
        "apertura_h_anuales": apertura_h,
        "buenas_por_familia": int(rend["buenas_por_familia"]),
        "familias": int(rend["familias"]),
        "buenas_totales": int(rend["buenas_por_familia"]) * int(rend["familias"]),
        "entradas_planificadas_por_familia": int(rend["entradas_planificadas_por_familia"]),
        "puestos_turno": {
            "directos_total": int(perfil["directos_por_turno"]),
            "indirectos_total": int(perfil["indirectos_por_turno"]),
            "total_planta": int(perfil["total_taller_por_turno"]),
            "recepcion_comun": rec_comun,
            "directos": {"culata": cul, "tapa": tap, "ciguenal": cig},
            "indirectos": {
                "manutencion": int(intra["total_conductores_turno_base"]),
                "mant_mecanico": int(mant_esp["mecanico_hidraulico_neumatico"]),
                "mant_electrico_cnc": int(mant_esp["electrico_electronico_cnc"]),
                "mant_polivalente": int(mant_esp["polivalente_preventivo_correctivo"]),
                "calidad_lab_sup03": int(cal["tecnico_laboratorio_sup03"]),
                "calidad_verificador": int(cal["verificador_calidad_planta"]),
                "utillaje_sup04": int(uti["tecnico_utillaje_preajuste_sup04"]),
                "coordinador_turno": int(uti["coordinador_jefe_turno"]),
            },
        },
        "manutencion_flota_minima_turno": int(intra["total_conductores_turno_minima"]),
        "mantenimiento_preventivo": {
            "horas_lv_anuales": float(mant_plan["horas_lv_anuales"]),
            "horas_fuera_turno_anuales": float(mant_plan["horas_fuera_turno_anuales"]),
        },
    }


def _resumen_etcl() -> dict:
    # Las series ETCL 6044 son medias mensuales por trimestre (3 meses/trimestre -> suma anual = sum(T1..T4) * 3)
    s_anual = {k: round(sum(v) * 3.0, 1) for k, v in ETCL_6044_2025_T1_T4.items()}
    h_pact = s_anual["ETCL2391_horas_pactadas"]
    h_neta = round(h_pact - s_anual["ETCL2385_vacaciones"] - s_anual["ETCL2384_fiestas"], 1)
    it = s_anual["ETCL2383_it"]
    amp = round(it + s_anual["ETCL2382_maternidad_paternidad"] + s_anual["ETCL2381_permisos_remunerados"], 1)

    clm = {}
    for k, d in ETCL_6061_CLM_INDUSTRIA.items():
        t1_4 = d["2025_t1_t4"]
        clm[k] = {
            "2025_t1_t4_eur_mes": t1_4,
            "2025_media_4t_eur_mes": round(sum(t1_4) / 4.0, 2),
            "2025_media_4t_eur_ano": round(sum(t1_4) * 3.0, 2),
            "2026_t1_eur_mes": d["2026_t1"],
            "2026_t2_eur_mes": d["2026_t2"],
        }

    return {
        "nota": "Contraste contextual no adoptado. El ETCL del INE mezcla sectores industriales, antigüedad y tamaño empresarial; se adopta el Convenio Metal Cuenca 2026.",
        "tabla_6061_clm_industria": clm,
        "tabla_6044_tiempo_trabajo_industria_espana_2025": {
            "series_trimestrales_h_mes": ETCL_6044_2025_T1_T4,
            "sumas_anuales_h": {**s_anual, "horas_pactadas_netas": h_neta, "horas_ausencias_ampliadas": amp},
            "tasas_ausencia": {
                "it_sobre_pactadas": it / h_pact,
                "it_sobre_neta": it / h_neta,
                "ausencias_ampliadas_sobre_neta": amp / h_neta,
            },
        },
    }


def calcular_modelo(e: dict) -> dict:
    etcl = _resumen_etcl()
    tasas = etcl["tabla_6044_tiempo_trabajo_industria_espana_2025"]["tasas_ausencia"]

    costes_unitarios = {g: _coste_grupo(g, J_2026, TGSS_DIV29) for g in TABLA_CUENCA_2026}
    base = _evaluar(e, J_2026, 0.0, TGSS_DIV29, continuo=False)
    bc = base["central"]["total_planta"]

    espec_sens = {
        "1_absentismo_it_pactadas_5_72pct": (J_2026, tasas["it_sobre_pactadas"], TGSS_DIV29, False),
        "2_absentismo_it_neta_6_39pct": (J_2026, tasas["it_sobre_neta"], TGSS_DIV29, False),
        "3_ausencias_ampliadas_neta_7_71pct": (J_2026, tasas["ausencias_ampliadas_sobre_neta"], TGSS_DIV29, False),
        "4_atep_cnae_div25_34_50pct": (J_2026, 0.0, TGSS_DIV25, False),
        "5_fte_continuo_sin_redondeo": (J_2026, 0.0, TGSS_DIV29, True),
        "6_jornada_2028_1770h": (J_2028, 0.0, TGSS_DIV29, False),
    }
    sensibilidades = {}
    for nombre, args in espec_sens.items():
        res = _evaluar(e, *args)
        sc = res["central"]["total_planta"]
        delta_eur = round(sc["coste_anual_eur"] - bc["coste_anual_eur"], 2)
        sensibilidades[nombre] = {
            "parametros": {"jornada_h": args[0], "ausencia_a": args[1], "tgss_tipo": args[2], "continuo": args[3]},
            "resultados": res,
            "delta_central_eur_ano": delta_eur,
            "delta_central_pct": round(delta_eur / bc["coste_anual_eur"] * 100.0, 2),
            "delta_central_personas": round(sc["p_nomina"] - bc["p_nomina"], 4),
        }

    return {
        "alcance": "Bloque 2: Laboral de fabricación (V300000). Coste empresa anual de la plantilla en nómina para 101 puestos/turno (78 directos trazados por familia + 23 indirectos en bolsa de planta sin reparto), sin horas extra ni incentivos.",
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "frontera_y_exclusiones": {
            "personal_excluido": "Personal de oficinas/dirección en SUP-08 P2/P3 y recepción general fuera del alcance productivo de taller (solo se incluyen los 101 puestos/turno de U-45).",
            "mantenimiento_fuera_de_turno_h_ano": e["mantenimiento_preventivo"]["horas_fuera_turno_anuales"],
            "criterio_mantenimiento_fuera_de_turno": "Las 4.013,5 h/año L-V se cubren dentro de los 3 mantenedores en turno; las 4.664,0 h/año en sábados, agosto y campañas OEM/FEM 4.004 pasan a Bloque 4.4 (contratas) por el tope de 80 h/año/trabajador del ET art. 35.2.",
            "indirectos_sin_reparto": "Los 23 puestos/turno indirectos (manutención, mantenimiento propio, calidad/metrología, utillaje/coordinación) forman una bolsa única de planta; su reparto a familias queda diferido al Eje operativo de Proceso.",
            "manutencion_flota_minima_nota": "La sensibilidad operativa de 15 conductores/turno en cobertura-turno-u45 no altera el caso base (16 conductores/turno).",
        },
        "encuadre_roles": ENCUADRE_ROLES,
        "parametros_convenio_y_tgss": {
            "convenio": "Convenio Colectivo del Metal para la provincia de Cuenca (2025-2028), REGCON 16000185011981, BOP Cuenca n.º 27 (2026-03-04, anuncio 495).",
            "jornada_anual_2026_h": J_2026,
            "jornada_anual_2028_h": J_2028,
            "vacaciones_dias_laborables": VACACIONES_DIAS,
            "dias_efectivos_2026": J_2026 / 8.0,
            "dias_computables_pg_2026": J_2026 / 8.0 + VACACIONES_DIAS,
            "dias_computables_pg_2028": J_2028 / 8.0 + VACACIONES_DIAS,
            "pagas_extraordinarias": "3 pagas de 30 días de (SB + CC), sin antigüedad (art. 15) -> núcleo = 15 x (SB + CC).",
            "plus_turnicidad_pct_sb_12m": PLUS_TURNICIDAD_PCT,
            "plus_nocturnidad_pct_hora_ord": PLUS_NOCTURNIDAD_PCT,
            "nota_nocturnidad_vacaciones_art28": "Calculada al 25 % del valor hora ordinaria fija (núcleo + PG) / J sobre las horas nocturnas efectivas (J / 3) más su parte proporcional en los 22 días laborables de vacaciones (art. 28: habitualidad >= 7 de 11 meses, cumplida por rotación uniforme en 3 turnos -> dias_computables * 8 / 3 = 650,0 h en 2026).",
            "tabla_salarial_2026": {k: {"sb_mes": v[0], "cc_mes": v[1], "pg_dia": v[2]} for k, v in TABLA_CUENCA_2026.items()},
            "tgss_2026": {
                **TGSS_ORDINARIA,
                "subtotal_ordinaria": TGSS_BASE_ORDINARIA,
                "atep_div29_base_29_32": ATEP_DIV29_2026,
                "total_empresarial_base_div29": TGSS_DIV29,
                "atep_div25_sensibilidad_25_53": ATEP_DIV25_2026,
                "total_empresarial_sensibilidad_div25": TGSS_DIV25,
                "bases_minimas_ref_2026": {"tgss_grupo_3_mensual": 1435.20, "tgss_grupos_4_a_7_mensual": 1424.40, "tgss_grupos_8_a_10_diaria_31d": BASE_MIN_31D_DIARIO_2026},
                "base_maxima_mensual_2026": BASE_MAX_2026,
                "nota_comprobacion_topes": "Comprobación orientativa sobre bruto anual prorrateado / 12 frente a bases mensuales (grupos cotización TGSS 3 y 4-7) y base diaria de 31 días (47,48 €/día -> 1.471,88 €, grupos cotización TGSS 8-10 de oficiales/especialistas).",
                "todos_grupos_dentro_topes_orientativos_2026": all(v["dentro_topes_orientativos_2026"] for v in costes_unitarios.values()),
                "cotizacion_solidaridad_total_eur": 0.0,
            },
        },
        "coste_unitario_por_grupo_2026": costes_unitarios,
        "totales_base_a0": base,
        "sensibilidades": sensibilidades,
        "contraste_etcl_clm_no_adoptado": etcl,
        "fuentes": FUENTES,
    }


def main() -> None:
    payload = calcular_modelo(_leer_entradas())
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
