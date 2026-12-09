"""Estima el CAPEX y la amortización lineal normativa (LIS) de emplazamiento y nave (V300000)."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
PRECIOS_SUELO = ROOT / "data/emplazamiento/precios-suelo.json"
IDENTIFICACION = ROOT / "data/emplazamiento/identificacion-inmuebles.json"
ENCAJE_COMERCIAL = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
APARCAMIENTO = ROOT / "data/distribucion-planta/resultados/aparcamiento-operativo-u45.json"
ENCAJES_FINALISTAS = ROOT / "data/emplazamiento/resultados/encajes-finalistas.json"
DIMENSIONADO_MUELLES = ROOT / "data/distribucion-planta/resultados/dimensionado-muelles-des-u45.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DESTINO = ROOT / "data/costes/resultados/costes-emplazamiento-nave-v300000.json"

FECHA_CONSULTA = "2026-12-06"
ESPACIO_ID = "ESP-CLM-01"
ESCENARIOS = ("minimo", "central", "maximo")

# Parámetros COACM 2026 (ap. 2 y 7), RGLCAP art. 131, Quostra 2026 y tributos
COACM_M, COACM_CA, COACM_CM_NAVE, COACM_CM_OFI = 480.0, 0.95, 1.00, 1.60
COACM_CH_OBRA_NUEVA, COACM_CGP = 1.00, 0.90
COACM_CC = {"minimo": 0.90, "central": 1.00, "maximo": 1.10}
FACTOR_GG_BI, ICIO_TIPO, AJD_TIPO = 1.19, 0.03, 0.015
URB_PEM_M2 = {"minimo": 60.0, "central": 105.0, "maximo": 150.0}
MUELLE_UD_EUR = {"minimo": 15000.0, "central": 22500.0, "maximo": 30000.0}
MUELLES_PARCIAL = 6

# Ley 27/2014 (LIS) art. 12.1.a: (coef_max, periodo_max_anos)
LIS = {
    "nave": (0.03, 68),
    "sup08": (0.02, 100),
    "urb": (0.06, 34),
    "obra_civil": (0.02, 100),
    "muelles": (0.10, 20),
}

FUENTES = [
    {"id": "COACM-2026", "emisor": "COACM", "fecha": "2025-11-05", "valor": "M=480, Cm=1,00/1,60, Ca=0,95, Cc=0,90/1,00/1,10, Ch=1,00, C_gp=0,90 (ap. 7)", "url": "https://www.coacm.es/files/documentacion/documentos/nvprem-2026.pdf"},
    {"id": "QUOSTRA-LOG-2026", "emisor": "Quostra", "fecha": "2026-10-21", "valor": "nave 400-600, ofi 900-1400, urb PEM 60-150 €/m², muelle 15.000-30.000 €/ud", "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-plataforma-logistica"},
    {"id": "QUOSTRA-NAV-2026", "emisor": "Quostra", "fecha": "2026", "valor": "env 250-450, nave 350-650, llave en mano 500-900 €/m²", "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-naves-industriales"},
    {"id": "QUOSTRA-OFI-2026", "emisor": "Quostra", "fecha": "2026-08-18", "valor": "shell&core 700-1000, Cat A 1000-1600 €/m²", "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-oficinas-m2"},
    {"id": "EY-ESP-2026", "emisor": "EY España", "fecha": "2026-09-30", "valor": "628 €/m² (+4,1 % vs 2025)", "url": "https://www.ey.com/es_es/newsroom/2026/09/la-escasez-de-suelo-y-activos-modernos-marca-el-pulso-del-mercado-logistico-vasco"},
    {"id": "CYPE-MFF010", "emisor": "CYPE", "fecha": "sin_fecha", "valor": "35,32 €/m² (firme flexible T0)", "url": "https://generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Secciones_de_firme/Flexible/Firme_flexible.html"},
    {"id": "CYPE-MPB010", "emisor": "CYPE", "fecha": "sin_fecha", "valor": "6,71 €/m² (rodadura 5 cm)", "url": "https://www.generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Pavimentos_urbanos/Bituminosos/MPB010_Pavimento_de_mezcla_bituminosa_cont.html"},
    {"id": "CYPE-RSI003", "emisor": "CYPE", "fecha": "sin_fecha", "valor": "73,33 €/m² (solera HA-30 20 cm)", "url": "https://generadordeprecios.info/obra_nueva/Revestimientos_y_trasdosados/Pavimentos/RSI_Sistemas_de_pavimentos_industr/RSI003_Solera_de_hormigon_de_alta_resisten.html"},
    {"id": "CYPE-UVT010", "emisor": "CYPE", "fecha": "sin_fecha", "valor": "19,43 €/ml (vallado simple)", "url": "https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT010_Vallado_de_parcela__de_malla_de_sim.html"},
    {"id": "CYPE-UVT030", "emisor": "CYPE", "fecha": "sin_fecha", "valor": "74,43 €/ml (vallado electrosoldado)", "url": "https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT030_Vallado_de_parcela__de_malla_electr.html"},
    {"id": "TRAGSA-TSA0080831-PCAP", "emisor": "TRAGSA/PCSP", "fecha": "2025-06-18", "valor": "10.000 €/ud (solo suministro muelle sin IVA)", "url": "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=DjEymR3xYic6VHsypKuTeJHei%2BUXeNBEWc3d4WjSgDg47CaE2OlquJxJLsWgDQl60IarNAy6xwPP29YrmVtoawmjw8bCzvcAJWxxJP5L8SzVTD3T98KC0nSgQFM0q%2B5s&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"},
    {"id": "TRAGSA-TSA0080831-PPT", "emisor": "TRAGSA/PCSP", "fecha": "2025-06-18", "valor": "puerta 3x3 + nivelador 2x2,5 + topes + abrigo 3,5x3,5 m", "url": "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=I8DgCAoIscPUdciFiIjWj8KVsLM5ZHAY3RBeTFuapwfC4B24CJ67Ep4Cey3QI6MgcoObGEfM5OvxwCTJIrulekxYlU73B50KeLVGIXeAl8dt/o8fNevwsujgRzaBbugn&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"},
    {"id": "LEY-27-2014-LIS", "emisor": "BOE", "fecha": "2014-11-27", "valor": "art. 12.1.a (3%/68, 2%/100, 6%/34, 2%/100, 10%/20)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328"},
    {"id": "RD-634-2015-RIS", "emisor": "BOE", "fecha": "2015-07-10", "valor": "art. 3.2 (suelo no amortizable)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-7771"},
    {"id": "PGC-RD-1514-2007", "emisor": "BOE", "fecha": "2007-11-16", "valor": "NRV 2.ª (inmovilizado material y terrenos)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2007-19884"},
    {"id": "ICAC-2013-03-01", "emisor": "BOE", "fecha": "2013-03-01", "valor": "terrenos vida ilimitada y activación de tributos", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2013-2557"},
    {"id": "RGLCAP-RD-1098-2001", "emisor": "BOE", "fecha": "2001-10-12", "valor": "art. 131 (13 % GG + 6 % BI)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2001-19995"},
    {"id": "OF-18-ICIO-TARANCON", "emisor": "Ayto. Tarancón (BOP Cuenca n.º 82)", "fecha": "2022-07-18", "valor": "3,00 % sobre PEM", "url": "https://nuevaweb.tarancon.es/wp-content/uploads/2022/08/7.pdf"},
    {"id": "OF-18-AVISO-NOV-2026", "emisor": "Ayto. Tarancón", "fecha": "2026-11-20", "valor": "modificación provisional bonificación 95 % vivienda asequible (tipo 3 % sin cambios)", "url": "https://oficius.es/informacion-oficial/cuenca/2026-11-20/aprobacion-inicial-ordenanza-fiscal-no-18-reguladora-impuesto-construcciones-instalaciones-obras-icio-5R378R"},
    {"id": "TRLRHL-RDL-2-2004", "emisor": "BOE", "fecha": "2004-03-05", "valor": "art. 102 (base PEM y tope estatal 4 %)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2004-4214"},
    {"id": "OF-02-TARANCON", "emisor": "Ayto. Tarancón", "fecha": "1989/2001", "valor": "40-800 € (sin texto consolidado vigente verificado)", "url": "https://www.tarancon.es/wp-content/uploads/2015/08/OF-02-TASA-LICENCIAS-URBANISTICAS.pdf"},
    {"id": "OF-27-TARANCON", "emisor": "Ayto. Tarancón", "fecha": "2006", "valor": "2,4 % (sin texto consolidado vigente verificado)", "url": "https://www.tarancon.es/wp-content/uploads/2015/08/OF-27-ORDENANZA-TASA-ACTUACIONES-URBANISTICAS.pdf"},
    {"id": "LEY-25-2009", "emisor": "BOE", "fecha": "2009-12-22", "valor": "prohibición de baremos orientativos colegiales", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2009-20725"},
    {"id": "COACM-LIC-015-2023", "emisor": "COACM", "fecha": "2023", "valor": "1,37 % PEM (proyecto rehabilitación, contexto)", "url": "https://www.coacm.es/es/126-Licitaciones/5-Licitacion-0152023.htm"},
    {"id": "COACM-LIC-2026-036938", "emisor": "COACM", "fecha": "2026", "valor": "3,74 % PEM (DF Centro Tecnológico CLM, contexto)", "url": "https://www.coacm.es/es/126-Licitaciones/406-Licitacion-2026036938-Ciudad-Real-CR.htm"},
    {"id": "LIVA-LEY-37-1992", "emisor": "BOE", "fecha": "1992-12-28", "valor": "arts. 20.Uno.20.º y 90 (IVA 21 %)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740"},
    {"id": "LEY-8-2013-CLM", "emisor": "BOE", "fecha": "2013-11-21", "valor": "art. 21 (AJD 1,50 % CLM)", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-1368"},
]

CONTRASTE_MERCADO = [
    {"ubicacion": "San Juan, Tarancón", "portal": "Habitaclia", "m2": 649.0, "parcela_m2": 1280.0, "eur": 490000.0, "eur_m2": 755.01, "estado": "1984", "url": "https://www.habitaclia.com/comprar/industrial/tarancon/9c8aea9d-0e49-44f4-9fc2-8fa8ea166b19/d"},
    {"ubicacion": "Antonio Machado, Tarancón", "portal": "Fotocasa", "m2": 305.0, "parcela_m2": None, "eur": 150000.0, "eur_m2": 491.80, "estado": "existente", "url": "https://www.fotocasa.es/de/kaufen/geschaftsraum/tarancon/tarancon/187199823/d"},
    {"ubicacion": "La Mancha Alta, Tarancón", "portal": "Habitaclia", "m2": 6144.0, "parcela_m2": None, "eur": 2300000.0, "eur_m2": 374.35, "estado": "2007, sin posesión", "url": "https://www.habitaclia.com/comprar/industrial/tarancon/ddc00c1a-8920-4b46-84e9-03116f527a74/d"},
    {"ubicacion": "Villares del Saz", "portal": "Pisos.com", "m2": 771.0, "parcela_m2": 3271.0, "eur": 200000.0, "eur_m2": 259.40, "estado": "act. 2026-03-13", "url": "https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-62530607410_100500/"},
    {"ubicacion": "Villares del Saz", "portal": "Pisos.com", "m2": 2771.0, "parcela_m2": 3818.0, "eur": 270000.0, "eur_m2": 97.44, "estado": "a reformar, act. 2026-10-12", "url": "https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-66758274717_106100/"},
]


def _por_id(items: list[dict], espacio_id: str) -> dict:
    return next(x for x in items if x.get("espacio_id") == espacio_id)


def _coacm(m2: float, cm: float, cc: float, c_gp: float) -> dict[str, float]:
    pem_m2 = round(COACM_M * cm * COACM_CA * cc * COACM_CH_OBRA_NUEVA * c_gp, 2)
    pem = round(pem_m2 * m2, 2)
    pec = round(pem * FACTOR_GG_BI, 2)
    icio = round(pem * ICIO_TIPO, 2)
    return {
        "Cc": cc,
        "Ch": COACM_CH_OBRA_NUEVA,
        "C_gp": c_gp,
        "pem_eur_m2": pem_m2,
        "pem_eur": pem,
        "pec_eur_m2": round(pem_m2 * FACTOR_GG_BI, 2),
        "pec_eur": pec,
        "icio_eur": icio,
        "con_icio_eur": round(pec + icio, 2),
    }


def _evaluar(
    suelo_eur: float,
    nave: dict[str, float],
    sup08: dict[str, float],
    urb_m2: float,
    urb_pem_m2: float,
    muelles_ud: int,
    muelle_eur: float,
    tasas: tuple[float, float, float, float],
    buenas_totales: int,
) -> dict:
    t_nave, t_sup08, t_urb, t_muelles = tasas
    urb_pem = round(urb_m2 * urb_pem_m2, 2)
    urb_pec = round(urb_pem * FACTOR_GG_BI, 2)
    icio_urb = round(urb_pem * ICIO_TIPO, 2)
    icio_edif = round(nave["icio_eur"] + sup08["icio_eur"], 2)
    icio_tot = round(icio_edif + icio_urb, 2)
    muelles = round(muelles_ud * muelle_eur, 2)
    amortizable = round(nave["pec_eur"] + sup08["pec_eur"] + urb_pec + muelles + icio_tot, 2)

    a_nave = round(nave["con_icio_eur"] * t_nave, 2)
    a_sup08 = round(sup08["con_icio_eur"] * t_sup08, 2)
    a_urb = round((urb_pec + icio_urb) * t_urb, 2)
    a_muelles = round(muelles * t_muelles, 2)
    a_tot = round(a_nave + a_sup08 + a_urb + a_muelles, 2)

    return {
        "capex_eur": {
            "suelo": suelo_eur,
            "nave_industrial": nave["pec_eur"],
            "bloque_social_sup08": sup08["pec_eur"],
            "urbanizacion_pem": urb_pem,
            "urbanizacion_interior": urb_pec,
            "muelles_carga": muelles,
            "icio_edificacion": icio_edif,
            "icio_urbanizacion": icio_urb,
            "icio_total": icio_tot,
            "inversion_amortizable": amortizable,
            "total_planta": round(suelo_eur + amortizable, 2),
        },
        "amortizacion_anual_eur": {
            "suelo": 0.0,
            "nave_industrial_con_icio": a_nave,
            "bloque_social_sup08_con_icio": a_sup08,
            "urbanizacion_interior_con_icio": a_urb,
            "muelles_carga": a_muelles,
            "total_planta": a_tot,
            "ref_agregada_eur_pieza": round(a_tot / buenas_totales, 2),
        },
    }


def _leer_entradas() -> dict:
    suelo = _por_id(datos.load(PRECIOS_SUELO)["inmuebles"], ESPACIO_ID)
    suelo_id = _por_id(datos.load(IDENTIFICACION)["inmuebles"], ESPACIO_ID)
    enc = datos.load(ENCAJE_COMERCIAL)
    u45 = enc["layouts"]["U-45"]
    lay, cp, prog = u45["layout"], u45["contraste_parcela"], enc["programa_comercial"]

    huella_pb = float(lay["superficie_bruta_m2"])
    sup08_pb = round(sum(float(e["superficie_m2"]) for e in lay["elementos"] if e.get("canonical_id") == "SUP-08"), 2)
    caja_base = float(cp["rectangulo_cribado_base"]["superficie_m2"])
    caja_sens = float(cp["rectangulo_cribado_sensibilidad_35m_334pl"]["superficie_m2"])
    parcela_m2 = float(suelo["superficie_comercial_publicada_m2"])
    reserva_m2 = float(_por_id(datos.load(ENCAJES_FINALISTAS)["casos"], ESPACIO_ID)["ampliacion_remanente_programa_vigente_m2"])
    des = datos.load(DIMENSIONADO_MUELLES)
    muelles_des = des["decision_recomendada"]
    muelles_base_ud = int(muelles_des["muelles_totales"])
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]

    return {
        "sha256": {
            p.relative_to(ROOT).as_posix(): datos.digest(p)
            for p in (
                PRECIOS_SUELO,
                IDENTIFICACION,
                ENCAJE_COMERCIAL,
                APARCAMIENTO,
                ENCAJES_FINALISTAS,
                DIMENSIONADO_MUELLES,
                RENDIMIENTO,
            )
        },
        "rc": suelo_id["parcelas"][0]["referencia_catastral_parcela"],
        "municipio": suelo_id["municipio"],
        "parcela_m2": parcela_m2,
        "suelo_eur": float(suelo["precio_base_publicado_eur"]),
        "huella_pb_m2": huella_pb,
        "nave_pb_m2": round(huella_pb - sup08_pb, 2),
        "sup08_pb_m2": sup08_pb,
        "sup08_m2": float(prog["sup08_construidos_m2"]),
        "construida_m2": float(lay["superficie_construida_total_m2"]),
        "caja_base_m2": caja_base,
        "caja_sens_m2": caja_sens,
        "urb_base_m2": round(caja_base - huella_pb, 2),
        "urb_sens_m2": round(caja_sens - huella_pb, 2),
        "plazas_base": int(datos.load(APARCAMIENTO)["geometria_en_plano_banda_sur_u45"]["plazas_totales_trazadas"]),
        "muelles_base_ud": muelles_base_ud,
        "muelles_base_desglose": dict(muelles_des["desglose_muelles"]),
        "estado_dimensionado_muelles": muelles_des["estado_decision"],
        "espera_pesados_base_plazas": des["escenarios_estocasticos"]["S1_normal"][
            "plazas_espera_fisicas"
        ],
        "espera_pesados_sensibilidad_plazas": muelles_des["plazas_espera_recomendadas"],
        "reserva_m2": reserva_m2,
        "no_urbanizado_base_m2": round(parcela_m2 - caja_base, 2),
        "buenas_totales": int(rend["buenas_por_familia"]) * int(rend["familias"]),
    }


def calcular_modelo(e: dict) -> dict:
    nave_base = {k: _coacm(e["nave_pb_m2"], COACM_CM_NAVE, COACM_CC[k], COACM_CGP) for k in ESCENARIOS}
    sup_base = {k: _coacm(e["sup08_m2"], COACM_CM_OFI, COACM_CC[k], COACM_CGP) for k in ESCENARIOS}
    nave_sgp = {k: _coacm(e["nave_pb_m2"], COACM_CM_NAVE, COACM_CC[k], 1.00) for k in ESCENARIOS}
    sup_sgp = {k: _coacm(e["sup08_m2"], COACM_CM_OFI, COACM_CC[k], 1.00) for k in ESCENARIOS}

    t_base = (LIS["nave"][0], LIS["sup08"][0], LIS["urb"][0], LIS["muelles"][0])
    t_max = tuple(1.0 / LIS[k][1] for k in ("nave", "sup08", "urb", "muelles"))

    def correr(nave_d, sup_d, urb_m2, muelles_ud, tasas):
        return {
            k: _evaluar(e["suelo_eur"], nave_d[k], sup_d[k], urb_m2, URB_PEM_M2[k], muelles_ud, MUELLE_UD_EUR[k], tasas, e["buenas_totales"])
            for k in ESCENARIOS
        }

    muelles_base = int(e["muelles_base_ud"])
    base = correr(nave_base, sup_base, e["urb_base_m2"], muelles_base, t_base)
    bc_capex = base["central"]["capex_eur"]["total_planta"]
    bc_amort = base["central"]["amortizacion_anual_eur"]["total_planta"]

    espec_sens = {
        "1a_tipo_a_sensibilidad_cerrada": (nave_base, sup_base, e["urb_sens_m2"], muelles_base, t_base),
        "1b_tipo_a_sensibilidad_parcial_6_muelles": (nave_base, sup_base, e["urb_sens_m2"], MUELLES_PARCIAL, t_base),
        "2_sin_minoracion_gran_promocion_coacm": (nave_sgp, sup_sgp, e["urb_base_m2"], muelles_base, t_base),
        "3_sup08_edificio_industrial_3pct": (nave_base, sup_base, e["urb_base_m2"], muelles_base, (LIS["nave"][0], LIS["nave"][0], LIS["urb"][0], LIS["muelles"][0])),
        "4_urbanizacion_obra_civil_2pct": (nave_base, sup_base, e["urb_base_m2"], muelles_base, (LIS["nave"][0], LIS["sup08"][0], LIS["obra_civil"][0], LIS["muelles"][0])),
        "5_periodos_maximos_lis": (nave_base, sup_base, e["urb_base_m2"], muelles_base, t_max),
    }
    sensibilidades = {}
    for nombre, args in espec_sens.items():
        res = correr(*args)
        sensibilidades[nombre] = {
            "resultados": res,
            "delta_central_capex_eur": round(res["central"]["capex_eur"]["total_planta"] - bc_capex, 2),
            "delta_central_amort_eur_ano": round(res["central"]["amortizacion_anual_eur"]["total_planta"] - bc_amort, 2),
        }

    return {
        "alcance": "Bloque 4.1: Fábrica — Emplazamiento y nave (V300000). Total planta, sin IVA, sin coste financiero, sin reparto entre familias.",
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "trazabilidad_niveles": {
            "1_suelo": "1/2",
            "2_nave_industrial": "3",
            "3_bloque_social_sup08": "3",
            "4_urbanizacion_interior": "3",
            "5_muelles_carga": "1/3",
            "6_icio_tarancon": "2/3",
        },
        "edificacion_coacm_2026": {"nave_industrial": nave_base, "bloque_social_sup08": sup_base},
        "nota_ajd_clm_no_incluido_eur": round(e["suelo_eur"] * AJD_TIPO, 2),
        "delta_urb_si_quostra_fuese_pec_eur": round(base["central"]["capex_eur"]["urbanizacion_pem"] - base["central"]["capex_eur"]["urbanizacion_interior"], 2),
        "totales_planta_base": base,
        "sensibilidades": sensibilidades,
        "contraste_mercado_no_adoptado": CONTRASTE_MERCADO,
        "fuentes": FUENTES,
    }


def main() -> None:
    payload = calcular_modelo(_leer_entradas())
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
