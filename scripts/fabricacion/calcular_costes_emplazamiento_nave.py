"""Estima el CAPEX y amortización anual de emplazamiento y nave (V300000)."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
PRECIOS_SUELO = ROOT / "data/emplazamiento/precios-suelo.json"
IDENTIFICACION = ROOT / "data/emplazamiento/identificacion-inmuebles.json"
ENCAJE_COMERCIAL = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
APARCAMIENTO = ROOT / "data/distribucion-planta/resultados/aparcamiento-operativo-u45.json"
ENCAJES_FINALISTAS = ROOT / "data/emplazamiento/resultados/encajes-finalistas.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DESTINO = ROOT / "data/costes/resultados/costes-emplazamiento-nave-v300000.json"

FECHA_CONSULTA = "2026-12-06"
ESPACIO_ID = "ESP-CLM-01"
ESCENARIO_KEY = "V300000"
ESCENARIOS = ("minimo", "central", "maximo")

# Parámetros COACM 2026 (nvprem-2026.pdf, acuerdo 2025-11-05, ap. 2 y 7) y RGLCAP art. 131
COACM_M = 480.0
COACM_CA_TARANCON = 0.95
COACM_CM_NAVE = 1.00
COACM_CM_OFICINAS = 1.60
COACM_CH_OBRA_NUEVA = 1.00  # Coeficiente por rehabilitación (en obra nueva = 1,00)
COACM_MINORACION_GRAN_PROMOCION = 0.90  # Apartado 7 COACM 2026 (> 10.000 m²)
FACTOR_GG_BI = 1.19  # 13 % gastos generales + 6 % beneficio industrial sobre PEM

# Parámetros de urbanización (PEM Quostra 2026) y muelles (Quostra 2026; TRAGSA contraste)
URBANIZACION_PEM_EUR_M2 = {"minimo": 60.0, "central": 105.0, "maximo": 150.0}
MUELLE_INSTALADO_EUR_UD = {"minimo": 15000.0, "central": 22500.0, "maximo": 30000.0}
MUELLES_BASE_UD = 2
MUELLES_SENSIBILIDAD_PARCIAL_UD = 6
PLAZAS_APARCAMIENTO_SENSIBILIDAD = 334

# Tributos locales y autonómicos (Tarancón / Castilla-La Mancha)
ICIO_TIPO = 0.03  # Ordenanza Fiscal n.º 18 Tarancón (3 % sobre PEM)
AJD_CLM_TIPO = 0.015  # Ley 8/2013 CLM art. 21 (nota fiscal separada, no sumada)

# Coeficientes lineales máximos y períodos máximos LIS (Ley 27/2014 art. 12.1.a)
LIS_NAVE = {"epigrafe": "Edificios industriales", "coef_max": 0.03, "periodo_max_anos": 68}
LIS_OFICINAS = {
    "epigrafe": "Edificios comerciales, administrativos, de servicios y viviendas",
    "coef_max": 0.02,
    "periodo_max_anos": 100,
}
LIS_URBANIZACION = {"epigrafe": "Pavimentos", "coef_max": 0.06, "periodo_max_anos": 34}
LIS_OBRA_CIVIL = {"epigrafe": "Obra civil general", "coef_max": 0.02, "periodo_max_anos": 100}
LIS_MUELLES = {"epigrafe": "Resto instalaciones", "coef_max": 0.10, "periodo_max_anos": 20}

FUENTES = [
    {
        "id": "COACM-2026",
        "emisor": "Colegio Oficial de Arquitectos de Castilla-La Mancha (COACM)",
        "fecha": "2025-11-05",
        "vigencia": "2026",
        "valor": {
            "M_eur_m2": 480.0,
            "Cm_nave": 1.00,
            "Cm_oficinas": 1.60,
            "Ca_tarancon": 0.95,
            "Cc": [0.90, 1.00, 1.10],
            "Ch_obra_nueva": 1.00,
            "minoracion_gran_promocion_ap7": {"5000_a_10000_m2": 0.95, "mayor_10000_m2": 0.90},
        },
        "unidad": "EUR/m² PEM (excluye GG, BI, IVA y honorarios)",
        "url": "https://www.coacm.es/files/documentacion/documentos/nvprem-2026.pdf",
    },
    {
        "id": "QUOSTRA-LOG-2026",
        "emisor": "Quostra",
        "fecha": "2026-10-21",
        "valor": {"nave_logistica_eur_m2": [400.0, 600.0], "oficinas_integradas_eur_m2": [900.0, 1400.0], "urbanizacion_pem_eur_m2": [60.0, 150.0], "muelle_completo_eur_ud": [15000.0, 30000.0]},
        "unidad": "EUR/m² PEM (convención guía Quostra) y EUR/ud (obra + equipamiento muelle)",
        "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-plataforma-logistica",
    },
    {
        "id": "QUOSTRA-NAV-2026",
        "emisor": "Quostra",
        "fecha": "2026",
        "valor": {"envolvente_eur_m2": [250.0, 450.0], "nave_completa_eur_m2": [350.0, 650.0], "llave_en_mano_con_parcela_eur_m2": [500.0, 900.0]},
        "unidad": "EUR/m²",
        "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-naves-industriales",
    },
    {
        "id": "QUOSTRA-OFI-2026",
        "emisor": "Quostra",
        "fecha": "2026-08-18",
        "valor": {"shell_and_core_eur_m2": [700.0, 1000.0], "cat_a_eur_m2": [1000.0, 1600.0]},
        "unidad": "EUR/m²",
        "url": "https://quostra.com/es-es/blog/coste-construccion-m2/coste-oficinas-m2",
    },
    {
        "id": "EY-ESP-2026",
        "emisor": "EY España",
        "fecha": "2026-09-30",
        "valor": {"coste_construccion_eur_m2": 628.0, "variacion_interanual_pct": 4.1},
        "unidad": "EUR/m² (perímetro no precisado)",
        "url": "https://www.ey.com/es_es/newsroom/2026/09/la-escasez-de-suelo-y-activos-modernos-marca-el-pulso-del-mercado-logistico-vasco",
    },
    {
        "id": "CYPE-MFF010",
        "emisor": "CYPE Ingenieros (Generador de precios)",
        "fecha": "sin_fecha_visible",
        "valor": 35.32,
        "unidad": "EUR/m² (coste directo parcial firme flexible T0)",
        "url": "https://generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Secciones_de_firme/Flexible/Firme_flexible.html",
    },
    {
        "id": "CYPE-MPB010",
        "emisor": "CYPE Ingenieros (Generador de precios)",
        "fecha": "sin_fecha_visible",
        "valor": 6.71,
        "unidad": "EUR/m² (coste directo parcial capa rodadura bituminosa)",
        "url": "https://www.generadordeprecios.info/espacios_urbanos/Firmes_y_pavimentos_urbanos/Pavimentos_urbanos/Bituminosos/MPB010_Pavimento_de_mezcla_bituminosa_cont.html",
    },
    {
        "id": "CYPE-RSI003",
        "emisor": "CYPE Ingenieros (Generador de precios)",
        "fecha": "sin_fecha_visible",
        "valor": 73.33,
        "unidad": "EUR/m² (coste directo parcial solera hormigón alta resistencia)",
        "url": "https://generadordeprecios.info/obra_nueva/Revestimientos_y_trasdosados/Pavimentos/RSI_Sistemas_de_pavimentos_industr/RSI003_Solera_de_hormigon_de_alta_resisten.html",
    },
    {
        "id": "CYPE-UVT010",
        "emisor": "CYPE Ingenieros (Generador de precios)",
        "fecha": "sin_fecha_visible",
        "valor": 19.43,
        "unidad": "EUR/ml (coste directo parcial vallado malla simple torsión)",
        "url": "https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT010_Vallado_de_parcela__de_malla_de_sim.html",
    },
    {
        "id": "CYPE-UVT030",
        "emisor": "CYPE Ingenieros (Generador de precios)",
        "fecha": "sin_fecha_visible",
        "valor": 74.43,
        "unidad": "EUR/ml (coste directo parcial vallado malla electrosoldada)",
        "url": "https://www.generadordeprecios.info/obra_nueva/Urbanizacion_interior_de_la_parcela/Cerramientos_exteriores/Mallas_metalicas/UVT030_Vallado_de_parcela__de_malla_electr.html",
    },
    {
        "id": "TRAGSA-TSA0080831-PCAP",
        "emisor": "TRAGSA / PCSP",
        "fecha": "2025-06-18",
        "valor": 10000.0,
        "unidad": "EUR/ud (suministro muelle sin montaje ni obra civil ni IVA)",
        "url": "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=DjEymR3xYic6VHsypKuTeJHei%2BUXeNBEWc3d4WjSgDg47CaE2OlquJxJLsWgDQl60IarNAy6xwPP29YrmVtoawmjw8bCzvcAJWxxJP5L8SzVTD3T98KC0nSgQFM0q%2B5s&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D",
    },
    {
        "id": "TRAGSA-TSA0080831-PPT",
        "emisor": "TRAGSA / PCSP",
        "fecha": "2025-06-18",
        "valor": "puerta seccional 3x3 m + nivelador 2x2,5 m + topes + abrigo 3,5x3,5 m",
        "unidad": "especificación técnica de suministro",
        "url": "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=I8DgCAoIscPUdciFiIjWj8KVsLM5ZHAY3RBeTFuapwfC4B24CJ67Ep4Cey3QI6MgcoObGEfM5OvxwCTJIrulekxYlU73B50KeLVGIXeAl8dt/o8fNevwsujgRzaBbugn&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D",
    },
    {
        "id": "LEY-27-2014-LIS",
        "emisor": "Jefatura del Estado (BOE)",
        "fecha": "2014-11-27",
        "valor": {"edificios_industriales_pct": 3.0, "edificios_adm_pct": 2.0, "pavimentos_pct": 6.0, "obra_civil_pct": 2.0, "resto_instalaciones_pct": 10.0},
        "unidad": "tabla oficial art. 12.1.a",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328",
    },
    {
        "id": "RD-634-2015-RIS",
        "emisor": "Ministerio de Hacienda (BOE)",
        "fecha": "2015-07-10",
        "valor": "art. 3.2 (suelo no amortizable)",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2015-7771",
    },
    {
        "id": "PGC-RD-1514-2007",
        "emisor": "Ministerio de Economía y Hacienda (BOE)",
        "fecha": "2007-11-16",
        "valor": "NRV 2.ª (inmovilizado material y separación de terrenos)",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2007-19884",
    },
    {
        "id": "ICAC-2013-03-01",
        "emisor": "ICAC (BOE)",
        "fecha": "2013-03-01",
        "valor": "Resolución inmovilizado material (vida ilimitada de terrenos y activación de tributos)",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2013-2557",
    },
    {
        "id": "RGLCAP-RD-1098-2001",
        "emisor": "Ministerio de Hacienda (BOE)",
        "fecha": "2001-10-12",
        "valor": {"gastos_generales_pct": 13.0, "beneficio_industrial_pct": 6.0},
        "unidad": "art. 131 (% sobre PEM)",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2001-19995",
    },
    {
        "id": "OF-18-ICIO-TARANCON",
        "emisor": "Ayuntamiento de Tarancón (BOP Cuenca n.º 82)",
        "fecha": "2022-07-18",
        "valor": 3.0,
        "unidad": "% sobre PEM (excluye IVA, tasas, honorarios y BI; prevé módulos mínimos municipales)",
        "url": "https://nuevaweb.tarancon.es/wp-content/uploads/2022/08/7.pdf",
    },
    {
        "id": "OF-18-AVISO-NOV-2026",
        "emisor": "Ayuntamiento de Tarancón (anuncio aprobación inicial)",
        "fecha": "2026-11-20",
        "valor": "bonificación 95 % vivienda de alquiler asequible (sin cambio en tipo industrial 3 %)",
        "unidad": "anuncio información pública",
        "url": "https://oficius.es/informacion-oficial/cuenca/2026-11-20/aprobacion-inicial-ordenanza-fiscal-no-18-reguladora-impuesto-construcciones-instalaciones-obras-icio-5R378R",
    },
    {
        "id": "TRLRHL-RDL-2-2004",
        "emisor": "Ministerio de Hacienda (BOE)",
        "fecha": "2004-03-05",
        "valor": "art. 102 (base PEM ICIO y tope estatal 4,00 %)",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2004-4214",
    },
    {
        "id": "OF-02-TARANCON",
        "emisor": "Ayuntamiento de Tarancón",
        "fecha": "1989/2001",
        "valor": [40.0, 800.0],
        "unidad": "EUR (tasa licencias urbanísticas sin texto consolidado verificado a 2026-12-06)",
        "url": "https://www.tarancon.es/wp-content/uploads/2015/08/OF-02-TASA-LICENCIAS-URBANISTICAS.pdf",
    },
    {
        "id": "OF-27-TARANCON",
        "emisor": "Ayuntamiento de Tarancón",
        "fecha": "2006",
        "valor": 2.4,
        "unidad": "% (tasa actuaciones urbanísticas sin texto consolidado verificado a 2026-12-06)",
        "url": "https://www.tarancon.es/wp-content/uploads/2015/08/OF-27-ORDENANZA-TASA-ACTUACIONES-URBANISTICAS.pdf",
    },
    {
        "id": "LEY-25-2009",
        "emisor": "Jefatura del Estado (BOE)",
        "fecha": "2009-12-22",
        "valor": "prohibición de baremos orientativos de honorarios colegiales",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2009-20725",
    },
    {
        "id": "COACM-LIC-015-2023",
        "emisor": "COACM (precedente contextual)",
        "fecha": "2023",
        "valor": 1.37,
        "unidad": "% PEM (proyecto rehabilitación, no adoptado)",
        "url": "https://www.coacm.es/es/126-Licitaciones/5-Licitacion-0152023.htm",
    },
    {
        "id": "COACM-LIC-2026-036938",
        "emisor": "COACM (precedente contextual)",
        "fecha": "2026",
        "valor": {"total_pct": 3.74, "desglose_pct": [1.67, 1.47, 0.33, 0.27]},
        "unidad": "% PEM (dirección facultativa Centro Tecnológico Industrial CLM, no adoptado)",
        "url": "https://www.coacm.es/es/126-Licitaciones/406-Licitacion-2026036938-Ciudad-Real-CR.htm",
    },
    {
        "id": "LIVA-LEY-37-1992",
        "emisor": "Jefatura del Estado (BOE)",
        "fecha": "1992-12-28",
        "valor": "arts. 20.Uno.20.º y 90 (IVA 21 % en terrenos edificables)",
        "unidad": "norma",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740",
    },
    {
        "id": "LEY-8-2013-CLM",
        "emisor": "Cortes de Castilla-La Mancha (BOE)",
        "fecha": "2013-11-21",
        "valor": 1.5,
        "unidad": "% (AJD cuota gradual documentos notariales art. 21)",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-1368",
    },
]

CONTRASTE_MERCADO_NAVES = [
    {
        "ubicacion": "San Juan, Tarancón (Cuenca)",
        "portal": "Habitaclia",
        "superficie_nave_m2": 649.0,
        "parcela_m2": 1280.0,
        "precio_eur": 490000.0,
        "eur_m2": 755.01,
        "ano_o_estado": "1984",
        "url": "https://www.habitaclia.com/comprar/industrial/tarancon/9c8aea9d-0e49-44f4-9fc2-8fa8ea166b19/d",
    },
    {
        "ubicacion": "Antonio Machado, Tarancón (Cuenca)",
        "portal": "Fotocasa",
        "superficie_nave_m2": 305.0,
        "parcela_m2": None,
        "precio_eur": 150000.0,
        "eur_m2": 491.80,
        "ano_o_estado": "nave existente",
        "url": "https://www.fotocasa.es/de/kaufen/geschaftsraum/tarancon/tarancon/187199823/d",
    },
    {
        "ubicacion": "La Mancha Alta, Tarancón (Cuenca)",
        "portal": "Habitaclia",
        "superficie_nave_m2": 6144.0,
        "parcela_m2": None,
        "precio_eur": 2300000.0,
        "eur_m2": 374.35,
        "ano_o_estado": "2007, sin posesión",
        "url": "https://www.habitaclia.com/comprar/industrial/tarancon/ddc00c1a-8920-4b46-84e9-03116f527a74/d",
    },
    {
        "ubicacion": "Villares del Saz (Cuenca)",
        "portal": "Pisos.com",
        "superficie_nave_m2": 771.0,
        "parcela_m2": 3271.0,
        "precio_eur": 200000.0,
        "eur_m2": 259.40,
        "ano_o_estado": "act. 2026-03-13",
        "url": "https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-62530607410_100500/",
    },
    {
        "ubicacion": "Villares del Saz (Cuenca)",
        "portal": "Pisos.com",
        "superficie_nave_m2": 2771.0,
        "parcela_m2": 3818.0,
        "precio_eur": 270000.0,
        "eur_m2": 97.44,
        "ano_o_estado": "a reformar, act. 2026-10-12",
        "url": "https://www.pisos.com/comprar/nave_industrial-villares_del_saz_centro_urbano-66758274717_106100/",
    },
]


def _buscar_por_espacio_id(lista: list[dict], espacio_id: str) -> dict:
    for item in lista:
        if item.get("espacio_id") == espacio_id:
            return item
    raise KeyError(f"No se encontró {espacio_id}")


def _extraer_entradas() -> dict:
    """Lee las fuentes internas canónicas desde SQLite y calcula sus huellas."""
    precios = datos.load(PRECIOS_SUELO)
    suelo_precio = _buscar_por_espacio_id(precios["inmuebles"], ESPACIO_ID)

    ident = datos.load(IDENTIFICACION)
    suelo_id = _buscar_por_espacio_id(ident["inmuebles"], ESPACIO_ID)

    encaje = datos.load(ENCAJE_COMERCIAL)
    u45 = encaje["layouts"]["U-45"]
    layout = u45["layout"]
    prog = encaje["programa_comercial"]
    cp = u45["contraste_parcela"]

    sup08_pb_m2 = round(
        sum(
            float(el["superficie_m2"])
            for el in layout["elementos"]
            if el.get("canonical_id") == "SUP-08"
        ),
        2,
    )
    huella_pb_m2 = float(layout["superficie_bruta_m2"])
    elevadas_m2 = float(layout["superficie_plantas_elevadas_m2"])
    construida_total_m2 = float(layout["superficie_construida_total_m2"])
    sup08_total_m2 = float(prog["sup08_construidos_m2"])
    nave_industrial_pb_m2 = round(huella_pb_m2 - sup08_pb_m2, 2)

    aparcamiento = datos.load(APARCAMIENTO)
    plazas_base = int(aparcamiento["geometria_en_plano_banda_sur_u45"]["plazas_totales_trazadas"])

    enc_fin = datos.load(ENCAJES_FINALISTAS)
    caso_clm = _buscar_por_espacio_id(enc_fin["casos"], ESPACIO_ID)
    reserva_ampliacion_m2 = float(caso_clm["ampliacion_remanente_programa_vigente_m2"])

    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    buenas_por_familia = int(rend["buenas_por_familia"])
    familias = int(rend["familias"])

    base_rect = cp["rectangulo_cribado_base"]
    sens_rect = cp["rectangulo_cribado_sensibilidad_35m_334pl"]

    huellas = {
        p.relative_to(ROOT).as_posix(): datos.digest(p)
        for p in (
            PRECIOS_SUELO,
            IDENTIFICACION,
            ENCAJE_COMERCIAL,
            APARCAMIENTO,
            ENCAJES_FINALISTAS,
            RENDIMIENTO,
        )
    }

    return {
        "fuentes_internas_sha256": huellas,
        "suelo": {
            "espacio_id": ESPACIO_ID,
            "inmueble": suelo_id["inmueble"],
            "referencia_catastral": suelo_id["parcelas"][0]["referencia_catastral_parcela"],
            "municipio": suelo_id["municipio"],
            "provincia": suelo_id["provincia"],
            "region": suelo_id["region"],
            "superficie_m2": float(suelo_precio["superficie_comercial_publicada_m2"]),
            "precio_eur": float(suelo_precio["precio_base_publicado_eur"]),
            "precio_eur_m2": float(suelo_precio["precio_por_m2_publicado_eur"]),
            "fecha_consulta_oferta": precios["fecha_consulta"],
            "url_oferta": suelo_precio["fuente_precio"],
        },
        "nave_u45": {
            "layout_id": layout["id"],
            "largo_m": float(layout["largo_m"]),
            "ancho_m": float(layout["ancho_m"]),
            "huella_pb_m2": huella_pb_m2,
            "nave_industrial_pb_m2": nave_industrial_pb_m2,
            "sup08_pb_m2": sup08_pb_m2,
            "sup08_p2_m2": round(elevadas_m2 / 2.0, 2),
            "sup08_p3_m2": round(elevadas_m2 / 2.0, 2),
            "sup08_construida_m2": sup08_total_m2,
            "superficie_construida_total_m2": construida_total_m2,
            "altura_libre_cercha_m": [float(x) for x in prog["altura_libre_cercha_m"]],
        },
        "implantacion_tipo_a": {
            "base": {
                "largo_m": float(base_rect["largo_m"]),
                "ancho_m": float(base_rect["ancho_m"]),
                "caja_m2": float(base_rect["superficie_m2"]),
                "exterior_urbanizado_m2": round(float(base_rect["superficie_m2"]) - huella_pb_m2, 2),
                "aparcamiento_sur_m2": float(base_rect["superficie_banda_aparcamiento_m2"]),
                "zona_pesada_y_vial_pci_m2": round(
                    float(base_rect["superficie_m2"]) - huella_pb_m2 - float(base_rect["superficie_banda_aparcamiento_m2"]),
                    2,
                ),
                "plazas_aparcamiento": plazas_base,
                "muelles_carga_ud": MUELLES_BASE_UD,
                "muelles_desglose": "1 recepción + 1 expedición",
                "playa_oeste_fondo_m": 32.0,
            },
            "sensibilidad": {
                "largo_m": float(sens_rect["largo_m"]),
                "ancho_m": float(sens_rect["ancho_m"]),
                "caja_m2": float(sens_rect["superficie_m2"]),
                "exterior_urbanizado_m2": round(float(sens_rect["superficie_m2"]) - huella_pb_m2, 2),
                "aparcamiento_sur_m2": float(sens_rect["superficie_banda_aparcamiento_m2"]),
                "zona_pesada_y_vial_pci_m2": round(
                    float(sens_rect["superficie_m2"]) - huella_pb_m2 - float(sens_rect["superficie_banda_aparcamiento_m2"]),
                    2,
                ),
                "plazas_aparcamiento": PLAZAS_APARCAMIENTO_SENSIBILIDAD,
                "muelles_carga_cerrados_ud": MUELLES_BASE_UD,
                "muelles_sensibilidad_parcial_ud": MUELLES_SENSIBILIDAD_PARCIAL_UD,
                "muelles_desglose_cerrado": "1 recepción + 1 expedición (frentes de 12 m en encaje cerrado)",
                "playa_oeste_fondo_m": 35.0,
            },
            "reserva_ampliacion_m2": reserva_ampliacion_m2,
            "suelo_no_urbanizado_v300000_base_m2": round(
                float(suelo_precio["superficie_comercial_publicada_m2"]) - float(base_rect["superficie_m2"]),
                2,
            ),
            "remanente_adicional_fuera_reserva_base_m2": round(
                float(suelo_precio["superficie_comercial_publicada_m2"])
                - float(base_rect["superficie_m2"])
                - reserva_ampliacion_m2,
                2,
            ),
        },
        "produccion_referencia": {
            "escenario": ESCENARIO_KEY,
            "buenas_por_familia": buenas_por_familia,
            "familias": familias,
            "buenas_totales_planta_informativas": buenas_por_familia * familias,
        },
    }


def _fmt_es(valor: float, decimales: int = 2) -> str:
    """Formatea un número con separador de miles '.' y decimal ','."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def _calcular_coacm_escenarios(
    superficie_m2: float,
    cm: float,
    factores: dict[str, tuple[float, float]],
) -> dict:
    """Calcula PEM y PEC sin IVA (× 1,19) a partir de COACM 2026 (ap. 2 y 7)."""
    resultados = {}
    for esc, (cc, c_gp) in factores.items():
        pem_m2 = round(COACM_M * cm * COACM_CA_TARANCON * cc * COACM_CH_OBRA_NUEVA * c_gp, 2)
        pem_eur = round(pem_m2 * superficie_m2, 2)
        pec_m2 = round(pem_m2 * FACTOR_GG_BI, 2)
        pec_eur = round(pem_eur * FACTOR_GG_BI, 2)
        icio_eur = round(pem_eur * ICIO_TIPO, 2)
        resultados[esc] = {
            "Cc": cc,
            "Ch_obra_nueva": COACM_CH_OBRA_NUEVA,
            "C_gp_gran_promocion": c_gp,
            "pem_eur_m2": pem_m2,
            "pem_eur": pem_eur,
            "pec_sin_iva_eur_m2": pec_m2,
            "pec_sin_iva_eur": pec_eur,
            "icio_eur": icio_eur,
            "capex_con_icio_eur": round(pec_eur + icio_eur, 2),
        }
    return resultados


def _calcular_escenario_global(
    *,
    suelo_eur: float,
    nave_esc: dict,
    sup08_esc: dict,
    urb_m2: float,
    urb_pem_unit: float,
    muelles_ud: int,
    muelle_unit: float,
    tasa_nave: float,
    tasa_sup08: float,
    tasa_urb: float,
    tasa_muelles: float,
    buenas_totales: int,
) -> dict:
    """Agrega CAPEX, ICIO (sobre PEM) y amortización anual para un escenario."""
    urb_pem_eur = round(urb_m2 * urb_pem_unit, 2)
    urb_pec_eur = round(urb_pem_eur * FACTOR_GG_BI, 2)
    icio_urb_eur = round(urb_pem_eur * ICIO_TIPO, 2)
    muelles_eur = round(muelles_ud * muelle_unit, 2)

    icio_edif_eur = round(nave_esc["icio_eur"] + sup08_esc["icio_eur"], 2)
    icio_total_eur = round(icio_edif_eur + icio_urb_eur, 2)

    amortizable_sin_icio = round(
        nave_esc["pec_sin_iva_eur"] + sup08_esc["pec_sin_iva_eur"] + urb_pec_eur + muelles_eur,
        2,
    )
    inversion_amortizable = round(amortizable_sin_icio + icio_total_eur, 2)
    capex_total_planta = round(suelo_eur + inversion_amortizable, 2)

    amort_nave = round(nave_esc["capex_con_icio_eur"] * tasa_nave, 2)
    amort_sup08 = round(sup08_esc["capex_con_icio_eur"] * tasa_sup08, 2)
    amort_urb = round((urb_pec_eur + icio_urb_eur) * tasa_urb, 2)
    amort_muelles = round(muelles_eur * tasa_muelles, 2)
    amort_total = round(amort_nave + amort_sup08 + amort_urb + amort_muelles, 2)

    return {
        "capex_eur": {
            "suelo": suelo_eur,
            "nave_industrial": nave_esc["pec_sin_iva_eur"],
            "bloque_social_sup08": sup08_esc["pec_sin_iva_eur"],
            "urbanizacion_interior_pem": urb_pem_eur,
            "urbanizacion_interior": urb_pec_eur,
            "muelles_carga": muelles_eur,
            "icio_edificacion": icio_edif_eur,
            "icio_urbanizacion": icio_urb_eur,
            "icio_total": icio_total_eur,
            "inversion_amortizable_total": inversion_amortizable,
            "total_planta": capex_total_planta,
        },
        "amortizacion_anual_eur": {
            "suelo": 0.0,
            "nave_industrial_con_icio": amort_nave,
            "bloque_social_sup08_con_icio": amort_sup08,
            "urbanizacion_interior_con_icio": amort_urb,
            "muelles_carga": amort_muelles,
            "total_planta": amort_total,
            "referencia_informativa_eur_pieza_buena_total": round(amort_total / buenas_totales, 4),
            "referencia_informativa_redondeada_eur_pieza": round(amort_total / buenas_totales, 2),
        },
    }


def calcular_modelo(entradas: dict) -> dict:
    """Construye el modelo completo de inversión y amortización para V300000."""
    suelo = entradas["suelo"]
    nave = entradas["nave_u45"]
    imp = entradas["implantacion_tipo_a"]
    buenas_totales = entradas["produccion_referencia"]["buenas_totales_planta_informativas"]

    # COACM 2026: Ch = 1,00 (obra nueva), C_gp = 0,90 (ap. 7, > 10.000 m²), Cc = 0,90 / 1,00 / 1,10
    factores_base = {
        "minimo": (0.90, COACM_MINORACION_GRAN_PROMOCION),
        "central": (1.00, COACM_MINORACION_GRAN_PROMOCION),
        "maximo": (1.10, COACM_MINORACION_GRAN_PROMOCION),
    }
    factores_sin_minoracion = {
        "minimo": (0.90, 1.00),
        "central": (1.00, 1.00),
        "maximo": (1.10, 1.00),
    }

    nave_coacm = _calcular_coacm_escenarios(nave["nave_industrial_pb_m2"], COACM_CM_NAVE, factores_base)
    sup08_coacm = _calcular_coacm_escenarios(nave["sup08_construida_m2"], COACM_CM_OFICINAS, factores_base)
    nave_sin_gp = _calcular_coacm_escenarios(nave["nave_industrial_pb_m2"], COACM_CM_NAVE, factores_sin_minoracion)
    sup08_sin_gp = _calcular_coacm_escenarios(nave["sup08_construida_m2"], COACM_CM_OFICINAS, factores_sin_minoracion)

    base_escenarios = {}
    sens_tipo_a_cerrada = {}
    sens_tipo_a_parcial_6m = {}
    sens_sin_minoracion_gp = {}
    sens_sup08_industrial = {}
    sens_urb_obra_civil = {}
    sens_periodos_max = {}

    urb_base_m2 = imp["base"]["exterior_urbanizado_m2"]
    urb_sens_m2 = imp["sensibilidad"]["exterior_urbanizado_m2"]

    for esc in ESCENARIOS:
        kwargs_base = {
            "suelo_eur": suelo["precio_eur"],
            "nave_esc": nave_coacm[esc],
            "sup08_esc": sup08_coacm[esc],
            "urb_m2": urb_base_m2,
            "urb_pem_unit": URBANIZACION_PEM_EUR_M2[esc],
            "muelles_ud": MUELLES_BASE_UD,
            "muelle_unit": MUELLE_INSTALADO_EUR_UD[esc],
            "buenas_totales": buenas_totales,
        }
        base_escenarios[esc] = _calcular_escenario_global(
            **kwargs_base,
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_OFICINAS["coef_max"],
            tasa_urb=LIS_URBANIZACION["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
        )
        sens_tipo_a_cerrada[esc] = _calcular_escenario_global(
            suelo_eur=suelo["precio_eur"],
            nave_esc=nave_coacm[esc],
            sup08_esc=sup08_coacm[esc],
            urb_m2=urb_sens_m2,
            urb_pem_unit=URBANIZACION_PEM_EUR_M2[esc],
            muelles_ud=MUELLES_BASE_UD,
            muelle_unit=MUELLE_INSTALADO_EUR_UD[esc],
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_OFICINAS["coef_max"],
            tasa_urb=LIS_URBANIZACION["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
            buenas_totales=buenas_totales,
        )
        sens_tipo_a_parcial_6m[esc] = _calcular_escenario_global(
            suelo_eur=suelo["precio_eur"],
            nave_esc=nave_coacm[esc],
            sup08_esc=sup08_coacm[esc],
            urb_m2=urb_sens_m2,
            urb_pem_unit=URBANIZACION_PEM_EUR_M2[esc],
            muelles_ud=MUELLES_SENSIBILIDAD_PARCIAL_UD,
            muelle_unit=MUELLE_INSTALADO_EUR_UD[esc],
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_OFICINAS["coef_max"],
            tasa_urb=LIS_URBANIZACION["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
            buenas_totales=buenas_totales,
        )
        sens_sin_minoracion_gp[esc] = _calcular_escenario_global(
            suelo_eur=suelo["precio_eur"],
            nave_esc=nave_sin_gp[esc],
            sup08_esc=sup08_sin_gp[esc],
            urb_m2=urb_base_m2,
            urb_pem_unit=URBANIZACION_PEM_EUR_M2[esc],
            muelles_ud=MUELLES_BASE_UD,
            muelle_unit=MUELLE_INSTALADO_EUR_UD[esc],
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_OFICINAS["coef_max"],
            tasa_urb=LIS_URBANIZACION["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
            buenas_totales=buenas_totales,
        )
        sens_sup08_industrial[esc] = _calcular_escenario_global(
            **kwargs_base,
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_NAVE["coef_max"],
            tasa_urb=LIS_URBANIZACION["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
        )
        sens_urb_obra_civil[esc] = _calcular_escenario_global(
            **kwargs_base,
            tasa_nave=LIS_NAVE["coef_max"],
            tasa_sup08=LIS_OFICINAS["coef_max"],
            tasa_urb=LIS_OBRA_CIVIL["coef_max"],
            tasa_muelles=LIS_MUELLES["coef_max"],
        )
        sens_periodos_max[esc] = _calcular_escenario_global(
            **kwargs_base,
            tasa_nave=1.0 / LIS_NAVE["periodo_max_anos"],
            tasa_sup08=1.0 / LIS_OFICINAS["periodo_max_anos"],
            tasa_urb=1.0 / LIS_URBANIZACION["periodo_max_anos"],
            tasa_muelles=1.0 / LIS_MUELLES["periodo_max_anos"],
        )

    ajd_orientativo_eur = round(suelo["precio_eur"] * AJD_CLM_TIPO, 2)
    urb_pem_base = {esc: round(urb_base_m2 * URBANIZACION_PEM_EUR_M2[esc], 2) for esc in ESCENARIOS}
    urb_pec_base = {esc: round(urb_pem_base[esc] * FACTOR_GG_BI, 2) for esc in ESCENARIOS}

    return {
        "alcance": (
            "Bloque 4.1: Fábrica — Emplazamiento y nave (V300000). Estimación reproducible "
            "a nivel total planta bajo compra de parcela I-12 y construcción a medida, sin IVA, "
            "sin coste financiero y sin reparto entre familias."
        ),
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": entradas["fuentes_internas_sha256"],
        "parametros_internos_nivel_1": {
            "suelo": suelo,
            "nave_u45": nave,
            "implantacion_tipo_a": imp,
            "produccion_referencia": entradas["produccion_referencia"],
        },
        "partidas": {
            "1_suelo": {
                "nivel": "1/2",
                "descripcion": "Parcela industrial I-12 (Senda de los Pastores, Tarancón, Cuenca)",
                "municipio": suelo["municipio"],
                "superficie_referencia_m2": suelo["superficie_m2"],
                "regimen": "Compra directa de parcela sin edificar",
                "fuente": "definicion-emplazamiento.md y oferta pública LoopNet (2026-10-21)",
                "capex_eur": {esc: suelo["precio_eur"] for esc in ESCENARIOS},
                "amortizable": False,
                "amortizacion_anual_eur": {esc: 0.0 for esc in ESCENARIOS},
                "norma_amortizacion": "RD 634/2015 art. 3.2, PGC NRV 2.ª y Res. ICAC 01/03/2013",
                "nota_fiscal_separada": {
                    "concepto": "AJD Castilla-La Mancha (1,50 %, Ley 8/2013 art. 21) si compraventa sujeta a IVA deducible 21 % (arts. 20.Uno.20.º y 90 LIVA)",
                    "importe_orientativo_eur": ajd_orientativo_eur,
                    "incluido_en_capex": False,
                    "limite": (
                        "La base imponible del AJD puede diferir del precio ofertado (TRLITPAJD arts. 30 y 31); "
                        "falta verificar condición del vendedor, deducibilidad del IVA y aranceles de notaría/registro."
                    ),
                },
            },
            "2_nave_industrial": {
                "nivel": "3",
                "descripcion": "Nave industrial U-45 zona industrial en planta baja (10,00–10,50 m libres)",
                "municipio": suelo["municipio"],
                "superficie_referencia_m2": nave["nave_industrial_pb_m2"],
                "regimen": "Construcción a medida (obra nueva)",
                "fuente": "COACM 2026 (M=480 €/m², Cm=1,00, Ca=0,95, Ch=1,00, C_gp=0,90 ap. 7); contrastes Quostra 2026 y EY sept-2026",
                "ajuste_reproducible": "PEM = Cr(COACM ap. 2 y 7) con Cc=0,90/1,00/1,10 y C_gp=0,90 (>10.000 m²); PEC sin IVA = PEM × 1,19 (13 % GG + 6 % BI, RGLCAP art. 131)",
                "escenarios": nave_coacm,
                "amortizacion_lis": LIS_NAVE,
                "contrastes_mercado_no_adoptados": {
                    "quostra_nave_logistica_eur_m2": [400.0, 600.0],
                    "quostra_nave_industrial_completa_eur_m2": [350.0, 650.0],
                    "ey_espana_sept_2026_eur_m2": 628.0,
                },
            },
            "3_bloque_social_sup08": {
                "nivel": "3",
                "descripcion": "Bloque social y oficinas SUP-08 en tres plantas (960 PB + 720 P2 + 720 P3)",
                "municipio": suelo["municipio"],
                "superficie_referencia_m2": nave["sup08_construida_m2"],
                "regimen": "Construcción a medida (cuerpo administrativo/social)",
                "fuente": "COACM 2026 (M=480 €/m², Cm=1,60 oficinas, Ca=0,95, Ch=1,00, C_gp=0,90 promoción única >10.000 m²); contraste Quostra 2026",
                "ajuste_reproducible": "PEM = Cr(COACM ap. 2 y 7) con Cc=0,90/1,00/1,10 y C_gp=0,90; PEC sin IVA = PEM × 1,19 (RGLCAP art. 131)",
                "escenarios": sup08_coacm,
                "amortizacion_lis": LIS_OFICINAS,
                "contrastes_mercado_no_adoptados": {
                    "quostra_oficinas_integradas_eur_m2": [900.0, 1400.0],
                    "quostra_oficinas_shell_core_eur_m2": [700.0, 1000.0],
                    "quostra_oficinas_cat_a_eur_m2": [1000.0, 1600.0],
                },
            },
            "4_urbanizacion_interior": {
                "nivel": "3",
                "descripcion": "Urbanización interior básica Tipo A base (playa Oeste 32 m, esperas, vial PCI y aparcamiento 274 plazas)",
                "municipio": suelo["municipio"],
                "superficie_referencia_m2": urb_base_m2,
                "regimen": "Obra nueva de urbanización interior de parcela",
                "fuente": "Quostra 2026 plataforma logística España (60–150 €/m² PEM, punto medio 105 €/m²); contraste parcial CYPE",
                "ajuste_reproducible": "PEM Quostra (60 / 105 / 150 €/m²) × 1,19 (13 % GG + 6 % BI, RGLCAP art. 131) → PEC sin IVA (71,40 / 124,95 / 178,50 €/m²)",
                "pem_eur_m2": URBANIZACION_PEM_EUR_M2,
                "pec_sin_iva_eur_m2": {esc: round(URBANIZACION_PEM_EUR_M2[esc] * FACTOR_GG_BI, 2) for esc in ESCENARIOS},
                "pem_eur": urb_pem_base,
                "capex_eur": urb_pec_base,
                "delta_central_si_quostra_fuese_pec_eur": round(urb_pem_base["central"] - urb_pec_base["central"], 2),
                "amortizacion_lis": LIS_URBANIZACION,
                "nota_amortizacion": (
                    "Se adopta Pavimentos (6 %) por predominar firmes pesados y aparcamiento en la caja de cribado; "
                    "cerramientos y redes menores amortizarían en Obra civil general (2 %), acotado en la sensibilidad 4."
                ),
                "contrastes_parciales_cype_no_adoptados": {
                    "MFF010_firme_flexible_t0_eur_m2": 35.32,
                    "RSI003_solera_alta_resistencia_eur_m2": 73.33,
                    "MPB010_capa_rodadura_eur_m2": 6.71,
                    "UVT010_vallado_simple_eur_ml": 19.43,
                    "UVT030_vallado_electrosoldado_eur_ml": 74.43,
                    "nota": "Solo costes directos parciales sin fecha visible; omiten explanación, drenaje, redes y juntas.",
                },
            },
            "5_muelles_carga": {
                "nivel": "3",
                "descripcion": "Muelles de carga completos (2 uds base: 1 recepción + 1 expedición)",
                "municipio": suelo["municipio"],
                "cantidad_base_ud": MUELLES_BASE_UD,
                "regimen": "Obra específica y equipamiento completo de muelle de carga",
                "fuente": "Quostra 2026 completo (15.000–30.000 €/ud obra + equipamiento); contraste público TRAGSA TSA0080831 solo suministro (10.000 €/ud)",
                "eur_ud": MUELLE_INSTALADO_EUR_UD,
                "capex_eur": {esc: round(MUELLES_BASE_UD * MUELLE_INSTALADO_EUR_UD[esc], 2) for esc in ESCENARIOS},
                "contraste_suministro_tragsa_2_uds_eur": 20000.0,
                "amortizacion_lis": LIS_MUELLES,
                "nota_perimetro": (
                    "Partida separada del módulo genérico COACM de nave y de la urbanización exterior para evitar doble conteo; "
                    "excluida de la base de ICIO al predominar equipamiento electromecánico desmontable (art. 102 TRLRHL; impacto máximo < 1.350 € CAPEX)."
                ),
            },
            "6_icio_tarancon": {
                "nivel": "2/3",
                "descripcion": "ICIO Ayuntamiento de Tarancón (3,00 % sobre PEM de edificación y urbanización)",
                "municipio": suelo["municipio"],
                "fuente": "Ordenanza Fiscal n.º 18 Tarancón (BOP Cuenca n.º 82, 2022-07-18), aviso nov-2026 y TRLRHL art. 102",
                "regla_amortizacion": "Capitalizable en cada activo (NRV 2.ª PGC): 3,0 % nave, 2,0 % SUP-08, 6,0 % urbanización.",
                "cautela_vigencia": (
                    "El tipo industrial del 3,00 % sobre PEM sigue vigente; la modificación provisional publicada el 20-11-2026 "
                    "corresponde a una bonificación del 95 % para vivienda de alquiler asequible. La ordenanza prevé además módulos mínimos municipales."
                ),
                "nota_trazabilidad": "Tipo impositivo Nivel 2 aplicado sobre bases PEM estimadas Nivel 3; muelles excluidos por predominio electromecánico.",
            },
        },
        "totales_planta_base": base_escenarios,
        "sensibilidades": {
            "1a_implantacion_tipo_a_sensibilidad_cerrada": {
                "descripcion": "Geometría cerrada Tipo A sensibilidad (playa 35 m, 334 plazas, 22.489,20 m² urbanizados, 2 muelles en frentes de 12 m)",
                "superficie_urbanizada_m2": urb_sens_m2,
                "muelles_ud": MUELLES_BASE_UD,
                "resultados": sens_tipo_a_cerrada,
                "delta_vs_base_central_capex_eur": round(
                    sens_tipo_a_cerrada["central"]["capex_eur"]["total_planta"] - base_escenarios["central"]["capex_eur"]["total_planta"],
                    2,
                ),
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_tipo_a_cerrada["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "1b_implantacion_tipo_a_sensibilidad_parcial_6_muelles": {
                "descripcion": "Sensibilidad parcial: Tipo A sensibilidad (22.489,20 m²) + 6 muelles (3 por flujo; requiere ampliar frentes de 12 m a 16 m y verificar barridos)",
                "superficie_urbanizada_m2": urb_sens_m2,
                "muelles_ud": MUELLES_SENSIBILIDAD_PARCIAL_UD,
                "resultados": sens_tipo_a_parcial_6m,
                "delta_vs_base_central_capex_eur": round(
                    sens_tipo_a_parcial_6m["central"]["capex_eur"]["total_planta"] - base_escenarios["central"]["capex_eur"]["total_planta"],
                    2,
                ),
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_tipo_a_parcial_6m["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "2_sin_minoracion_gran_promocion_coacm": {
                "descripcion": "COACM 2026 sin minoración del Apartado 7 (C_gp = 1,00 frente a 0,90; margen conservador para gran luz, 10,5 m y solera pesada)",
                "resultados": sens_sin_minoracion_gp,
                "delta_vs_base_central_capex_eur": round(
                    sens_sin_minoracion_gp["central"]["capex_eur"]["total_planta"] - base_escenarios["central"]["capex_eur"]["total_planta"],
                    2,
                ),
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_sin_minoracion_gp["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "3_sup08_integrado_edificio_industrial_3pct": {
                "descripcion": "SUP-08 amortizado al 3,0 % (Edificios industriales) frente al 2,0 % diferenciado",
                "resultados": sens_sup08_industrial,
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_sup08_industrial["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "4_urbanizacion_obra_civil_general_2pct": {
                "descripcion": "Urbanización amortizada al 2,0 % (Obra civil general, máx. 100 años) frente al 6,0 % (Pavimentos)",
                "resultados": sens_urb_obra_civil,
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_urb_obra_civil["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "5_periodos_maximos_lis": {
                "descripcion": "Amortización mínima fiscal por períodos máximos LIS (68 / 100 / 34 / 20 años)",
                "resultados": sens_periodos_max,
                "delta_vs_base_central_amort_eur_ano": round(
                    sens_periodos_max["central"]["amortizacion_anual_eur"]["total_planta"]
                    - base_escenarios["central"]["amortizacion_anual_eur"]["total_planta"],
                    2,
                ),
            },
            "6_contraste_mercado_naves_tarancon_cuenca": {
                "adoptado": False,
                "nota": "Solo contraste contextual; ninguna nave en venta iguala 24.163,60 m² en planta baja ni 10,0–10,5 m libres.",
                "anuncios": CONTRASTE_MERCADO_NAVES,
            },
        },
        "exclusiones_explicitas": [
            "Acometidas exteriores (MT/CT, agua, saneamiento, gas, telecomunicaciones), no asignadas en I-12 (seleccion.json).",
            "Proyecto de detalle PCI/RSCIEI (RD 164/2025), estudio geotécnico/cimentaciones especiales y depuración de aguas/hidrocarburos.",
            "Tasa municipal de licencias y actuaciones urbanísticas de Tarancón (OF-02 de 1989/2001 y OF-27 de 2006 sin texto consolidado vigente verificado a 2026-12-06).",
            "Honorarios técnicos (proyecto, DO, DEO, CSS, geotécnico/topográfico) por prohibición de baremos colegiales (Ley 25/2009); precedentes COACM 015/2023 (1,37 % PEM) y 2026/036938 (3,74 % PEM) citados solo como contexto.",
            f"AJD CLM 1,50 % ({_fmt_es(ajd_orientativo_eur)} € orientativos sobre el precio ofertado de I-12; base fiscal sujeta a TRLITPAJD arts. 30–31) y gastos de notaría/registro.",
            f"Resto de parcela no ocupado ni urbanizado en V300000 ({_fmt_es(imp['suelo_no_urbanizado_v300000_base_m2'])} m² en base, que incluye la reserva contigua de ampliación de {_fmt_es(imp['reserva_ampliacion_m2'], 0)} m² y {_fmt_es(imp['remanente_adicional_fuera_reserva_base_m2'])} m² de remanente adicional).",
            "Maquinaria de proceso, estanterías/manutención interna, mantenimiento externo, repuestos y consumibles.",
            "Reparto entre familias (culata, tapa, cigüeñal), diferido al eje operativo de Proceso.",
        ],
        "fuentes": FUENTES,
    }


def main() -> None:
    entradas = _extraer_entradas()
    payload = calcular_modelo(entradas)
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
