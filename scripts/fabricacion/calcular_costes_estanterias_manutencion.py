"""Bloque 4.3: partidas pendientes y contraste de manutención V300000."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
TECNICO = ROOT / "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
LABORAL = ROOT / "data/costes/resultados/costes-laboral-v300000.json"
DESTINO = ROOT / "data/costes/resultados/costes-estanterias-manutencion-v300000.json"
CENSO = ROOT / "data/costes/resultados/censo-electrico-manutencion-v300000.json"
FECHA = "2026-12-10"


def fuente(id_, emisor, fecha, valor, url):
    return {"id": id_, "emisor": emisor, "fecha": fecha, "valor": valor, "url": url}


FUENTES = [
    fuente("LIS", "BOE", "2026-11-21", "art. 12.1.a y 12.2; texto consolidado", "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328"),
    fuente("PGC", "BOE", "2007-11-16", "NRV 8.ª arrendamiento financiero", "https://www.boe.es/buscar/act.php?id=BOE-A-2007-19884"),
    fuente("TORKKA-FB20", "Torkka", "sin fecha; consulta 2026-12-10", "20.400 € sin IVA; batería y cargador incluidos", "https://torkka.com/es/modelos/fe-fb20/"),
    fuente("MB-EFL303", "Europea de Carretillas", "sin fecha; consulta 2026-12-10", "24.900 € sin IVA; inclusión de batería y cargador no confirmada", "https://www.europeadecarretillas.com/carretilla-elevadora-electrica-4-ruedas-mb-forklift-efl303-litio-80v-205ah-3751015.html"),
    fuente("LIFSTAR", "CL BCN", "sin fecha; consulta 2026-12-10", "1.300 € más IVA", "https://www.cl-bcn.com/transpaletas-electricas/2117-transpaleta-electrica-lifstar-ept--h---ah.html"),
    fuente("STILL", "STILL", "sin fecha; consulta 2026-12-10", "ECH 12C: 1.590 € sin IVA", "https://www.still.shop/es-es"),
    fuente("TORKKA-RETRACTIL", "Torkka", "2026", "FBRS16/18/20: 28.230 / 29.640 / 31.130 € sin IVA; configuraciones distintas", "https://torkka.com/en/range/reach-trucks/"),
    fuente("KPC-FBR20-8", "KPC-Ribe", "2026-02-18", "34.228 € sin IVA ex works; plomo y cargador, 2.000 kg, mástil 8 m, centro 600 mm", "https://microrriego.org/uploads/o_1jtnf26pcthc11sli3g17ioc89a.pdf"),
    fuente("DENIOS", "DENIOS", "sin fecha; consulta 2026-12-10", "1.049 € sin IVA; viruta, 500 kg, cubeto", "https://www.denios.es/contenedor-de-suelo-batiente-classic-para-virutas-500-kg-de-capacidad-de-carga-30300200101200/164887"),
    fuente("SCHAFER", "Schäfer Shop", "sin fecha; consulta 2026-12-10", "BSK 30: 463,90 € más IVA; 0,30 m³; 800×600×600 mm", "https://www.schaefer-shop.es/p/volquete-apilador-bsk-30-para-descarga-transversal"),
    fuente("KRUIZINGA", "Kruizinga", "sin fecha; consulta 2026-12-10", "406,95 € sin IVA; 1.200×1.000×670 mm; 2.000 kg", "https://www.kruizinga.es/stacking-box-steel-fixed-construction-with-four-closed-walls/10212106s-ce_31"),
    fuente("TEKIPEO", "Tekipeo", "sin fecha; consulta 2026-12-10", "415 € sin IVA; 1.200×1.000×750 mm; 1.500 kg; tara 98 kg", "https://www.tekipeo.es/1202-contenedor-de-malla-metalica-con-travesanos.html"),
    fuente("PALET-PLANO", "Kruizinga", "sin fecha; consulta 2026-12-10", "198,95 € sin IVA; palet plano no equivale al bastidor de 12 piezas", "https://www.kruizinga.com/steel-pallets-grid-pallet/98-114003_196"),
    fuente("JOMASI", "Jomasi", "2023-01", "protector 59,40 €; IVA no aclarado; no aplicado", "https://estanteriasjomasi.com/wp-content/uploads/2023/01/catalogo_tarifa_sistemas_de_almacenaje_y_mobiliario_vestuarios_y_colectividades_enero-2023.pdf"),
    fuente("BITO", "BITO", "sin fecha; consulta 2026-12-10", "protector 68 € netos; no aplicado", "https://shop.bito.com/es-es/p/protectores-de-base-de-puntal-p28047/116019/614993"),
    fuente("KAISERKRAFT", "kaiserkraft", "sin fecha; consulta 2026-12-10", "protector 55,90 € sin IVA; no aplicado", "https://www.kaiserkraft.es/barreras/parachoques/proteccion-anticolision-para-estanteria-para-palets-space-con-pernos-de-expansion/h-x-a-x-l-150-x-400-x-240-mm/p/M20155898/"),
    fuente("DBATERIAS", "DBaterías", "sin fecha; consulta 2026-12-10", "ST CTHF48T100ST: 1.025 € impuestos incluidos; 6,6 kW", "https://dbaterias.com/es/cargador-industrial-st-cthf48t100st-400622.html"),
    fuente("KONTAKT", "Conductix-Wampfler", "sin fecha; consulta 2026-12-10", "24 V: 2/4/6 kW; 48 V: 3/6/9 kW", "https://www.conductix.es/en/es/charging-solutions/charging-systems/conductive-charger-wallbox/kontaktcharger"),
    fuente("BOSCH-AMS", "boxic24", "sin fecha; consulta 2026-12-10", "AMS 2.0: 8.781,76 € netos por vehículo; integración no separada; no aplicado", "https://boxic24.com/deutsch/bosch-3842560815.html"),
    fuente("BITO-MODULO", "BITO", "sin fecha; consulta 2026-12-10", "379,00 € netos por módulo adicional; altura 2.500 mm; 6 palets europeos declarados; anclajes incluidos; montaje no incluido", "https://shop.bito.com/es-es/p/estanterias-para-palets-modulo-adicional-peso-por-palet-1000-kg-p109498/115978/3098851"),
    fuente("MIR1200", "Elmark Automatyka", "sin fecha; consulta 2026-12-10", "MiR1200 Pallet Jack: 137.025,00 € netos; 1.200 kg; elevación de horquillas 1.120 mm", "https://elmark-automation.com/shop/mobile-industrial-robots/autonomous-pallet-truck-mir1200-pallet-jack"),
    fuente("ESD-AMS-ANUAL", "ESD Equipment", "sin fecha; consulta 2026-12-10", "AMS 2.0 ref. 3842560814: 2.991,46 € netos por vehículo y año; sin integración", "https://esd.equipment/de/bosch-3842560814.html"),
]

LIS_VEHICULO = 0.10
MIR_NETO = 137025.0
BITO_MODULO_NETO = 379.0
LICENCIA_ANUAL_NETA = 2991.46
CLASES_SUELO = ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ")


def amortizacion(importe, coeficiente):
    return None if importe is None or coeficiente is None else round(importe * coeficiente, 2)


def renting_financiero(valor_razonable, pagos, i):
    """Separa principal inicial y carga financiera, sin mantenimiento ni IVA.

    Pagos al final de cada periodo, incluida en su caso la opción de compra.
    i es el tipo efectivo por periodo; no se presupone ningún tipo.
    """
    if i is None or valor_razonable is None or pagos is None:
        return None
    if i <= -1 or valor_razonable < 0 or any(p < 0 for p in pagos):
        raise ValueError("Importes no negativos y tipo superior a -1")
    valor_actual = sum(p / (1 + i) ** n for n, p in enumerate(pagos, 1))
    principal = min(valor_razonable, valor_actual)
    return {"valor_actual_pagos_eur": round(valor_actual, 2), "principal_inicial_eur": round(principal, 2), "carga_financiera_total_eur": round(sum(pagos) - principal, 2)}


def _leer_entradas():
    tecnico = datos.load(TECNICO)
    return {"resumen": tecnico["resumen_parque_unico_3_turnos"],
            "almacenes": tecnico["desglose_cargas_y_flujos_u45"]["almacenes_5n"],
            "sensibilidades": tecnico["sensibilidades"],
            "laboral": datos.load(LABORAL)["contraste_escenario_tripulado_anterior"]["central"],
            "huellas": {p.relative_to(ROOT).as_posix(): datos.digest(p) for p in (TECNICO, LABORAL)}}


def _partida(id_, cantidad, motivo, estado="sin_tarifa_adoptable"):
    return {"id": id_, "cantidad": cantidad, "estado": estado, "motivo": motivo,
            "tarifa_adoptable_eur": None, "titularidad_planta_confirmada": None,
            "importe_eur": None, "amortizacion_anual_eur": None}


def _suelo(id_, cantidad):
    importe = round(cantidad * MIR_NETO, 2)
    return {"id": id_, "cantidad": cantidad, "estado": "comparable_nivel_3",
            "motivo": "MiR1200 como comparable económico de vehículo de suelo hasta 1.200 kg. No es la plataforma del bastidor ni acredita la interfaz.",
            "fuente": "MIR1200", "tarifa_adoptable_eur": MIR_NETO, "titularidad_planta_confirmada": True,
            "estado_equipo": "Nuevo de catálogo, precio desde, sin stock en la consulta.",
            "servicios": "La ficha no desglosa batería, cargador ni puesta en marcha. Describe tres baterías Li-ion de 48 V como alimentación y no autoriza a sumar otra batería ni otro cargador.",
            "importe_eur": importe, "amortizacion_anual_eur": amortizacion(importe, LIS_VEHICULO),
            "limite": "Transpaleta autónoma, elevación 1.120 mm. Fuera: retráctil de 7,20 m y cesta de 1.500 kg."}


def calcular_modelo(e):
    resumen, almacenes, sens = e["resumen"], e["almacenes"], e["sensibilidades"]
    base = sens["referencia_base"]
    estanteria = "Módulo BITO de 379,00 € netos a 2.500 mm y 6 palets europeos. No es un hueco a 8,70 m ni palet 1.200 × 1.000 mm; el montaje no entra."
    partidas = [_partida("estanterias_" + zona, almacenes[zona].get("capacidad_bastidores"), estanteria)
                for zona in ("alm_ent", "alm_pt")]
    for p in partidas:
        p["comparable_no_aplicado"] = {"fuente": "BITO-MODULO", "precio_neto_eur": BITO_MODULO_NETO,
                                       "palets_europeos_declarados": 6, "altura_mm": 2500}
    cota = sens["1_carga_oportunidad_5pct"]
    if cota["delta_fisicos"] != 0 or cota["fisicos_totales"] != base["fisicos_totales"] or cota["activos"] != base["activos"]:
        raise ValueError("El desglose de subflotas no corresponde al parque base")
    detalle = cota["detalle"]
    partidas += [_suelo(k, v.get("fisicos")) if k in CLASES_SUELO
                 else _partida(k, v.get("fisicos"), "No hay tarifa adoptable para esta subflota y su interfaz.")
                 for k, v in detalle.items()]
    partidas += [
        _partida("tripulado_residual", resumen.get("equipos_tripulados_residuales_en_servicio"), "No acredita bastidor en rampa y contenedor de 500 kg."),
        _partida("baterias", None, "Li-ion de catálogo y kit de plomo no asignables a las subflotas."),
        _partida("cargadores", None, "Una ficha con impuestos incluidos no proporciona base neta; puntos sin definir."),
        _partida("pd", None, "Sin tarifa de transferencia separada."),
        _partida("fms_rcs", None, "La licencia anual no es inmovilizado y no incluye la integración."),
        _partida("contenedores_y_estibas", None, "Sin cantidad ni titularidad explícita: planta, cliente, proveedor o gestor.", "fuera_de_base"),
    ]
    next(p for p in partidas if p["id"] == "fms_rcs")["fuente_no_aplicada"] = "BOSCH-AMS"
    escenarios = {}
    for nombre, clave in (("margenes_separados", "3a_margenes_separados_10pct_carga_fuera_ociosidad"), ("estres", "3b_estres_combinado_margenes_separados_15pct_y_95pct")):
        s = sens[clave]
        escenarios[nombre] = {"activos": s["activos"], "fisicos": s["fisicos_totales"], "delta_fisicos": s["delta_fisicos"], "delta_eur": None}
    escenarios["sin_reserva_fisica_cota_cantidad"] = {"fisicos": base["activos"], "delta_fisicos": -base["standby"], "delta_eur": None}
    adoptables = [p for p in partidas if p["importe_eur"] is not None]
    capex_suelo = round(sum(p["importe_eur"] for p in adoptables), 2) if adoptables else None
    vehiculos = resumen.get("agv_amr_parque_fisico_total")
    return {
        "alcance": "Bloque 4.3, V300000, U-45-COM 5N/5N; total planta, compra sin IVA ni coste financiero.",
        "fecha_consulta": FECHA, "fuentes_internas_sha256": e["huellas"],
        "parque": {"resumen": resumen, "subflotas_no_intercambiables": detalle},
        "desglose_subflotas": {"fuente": "1_carga_oportunidad_5pct", "delta_fisicos": cota["delta_fisicos"]},
        "partidas": partidas, "bloque_completo": False,
        "total_planta_adoptable_eur": None,
        "capex_autonomo_eur": None,
        "capex_comparable_nivel_3_eur": capex_suelo,
        "criterio": "El comparable de suelo no rellena el total de planta ni la amortización del parque. Las partidas en null no suman cero.",
        "unidades_carga": {"fuentes": ["DENIOS", "SCHAFER", "KRUIZINGA", "TEKIPEO"], "cantidad": None, "titularidad": None, "criterio": "Compra no imputada mientras la propiedad de planta, cliente, proveedor o gestor no sea explícita."},
        "contraste_tripulado_solo_unitario_eur": {
            "contrapesada": {"minimo": 20400, "central": (20400 + 24900) / 2, "maximo": 24900, "fuentes": ["TORKKA-FB20", "MB-EFL303"]},
            "transpaleta": {"minimo": 1300, "central": (1300 + 1590) / 2, "maximo": 1590, "fuentes": ["LIFSTAR", "STILL"], "limite": "No acredita rampa."},
            "criterio_central": "Punto medio aritmético, no media de mercado; no fija número de máquinas.",
            "retractiles_fuentes_sin_central": ["TORKKA-RETRACTIL", "KPC-FBR20-8"]},
        "lis": {"vehiculos": {"coeficiente": 0.10, "periodo_max_anos": 20},
                "estanterias": {"coeficiente": 0.10, "periodo_max_anos": 20, "adscripcion": "Sin certificar entre mobiliario y resto de instalaciones."},
                "bateria_separada": {"coeficiente": None, "epigrafe": None},
                "software": {"coeficiente": 0.33, "periodo_max_anos": 6, "sin_vida_util_estimable": "art. 12.2: límite anual 5 %", "suscripcion": "No se trata como activo."},
                "amortizacion_eur_ano": {"vehiculos": None, "vehiculos_comparable_nivel_3": amortizacion(capex_suelo, LIS_VEHICULO),
                                         "estanterias": None, "bateria_separada": None, "software": None}},
        "licencia_fms_anual": {"fuente": "ESD-AMS-ANUAL", "precio_neto_eur_vehiculo_ano": LICENCIA_ANUAL_NETA, "vehiculos_fisicos": vehiculos,
                               "importe_si_una_licencia_por_vehiculo_eur_ano": None if vehiculos is None else round(vehiculos * LICENCIA_ANUAL_NETA, 2),
                               "entra_en_capex": False,
                               "motivo": "Un año de AMS 2.0 por vehículo físico, sin integración y sin compatibilidad acreditada. No se amortiza."},
        "renting_financiero": {"tipo_i": None, "resultado": renting_financiero(None, None, None), "criterio": "NRV 8.ª; pagos sin mantenimiento, tipo por periodo no fijado."},
        "contraste_laboral": {"fuente": "data/costes/resultados/costes-laboral-v300000.json#/contraste_escenario_tripulado_anterior/central", "dato": e["laboral"], "efecto_neto_contra_inversion_agv": None},
        "sensibilidades_flota": escenarios,
        "exclusiones": ["muelles 4.1", "conductores Bloque 2", "energía kWh Bloque 3", "utillajes CUL-01, cestas OP-80 y SUP-05-06", "mantenimiento y renting full-service 4.4"],
        "fuentes": FUENTES,
    }


def calcular_censo():
    return {"alcance": "Potencias unitarias de ficha; no son potencia instalada ni consumo.", "fecha_consulta": FECHA,
            "equipos": [{"fuente": "KONTAKT", "tension_v": 24, "potencias_ficha_kw": [2, 4, 6], "cantidad": None},
                        {"fuente": "KONTAKT", "tension_v": 48, "potencias_ficha_kw": [3, 6, 9], "cantidad": None},
                        {"fuente": "DBATERIAS", "modelo": "ST CTHF48T100ST", "potencias_ficha_kw": [6.6], "cantidad": None}],
            "potencia_total_kw": None, "fuentes": [f for f in FUENTES if f["id"] in ("KONTAKT", "DBATERIAS")]}


def main():
    datos.save(DESTINO, calcular_modelo(_leer_entradas()), ensure_ascii=False, indent=2)
    datos.save(CENSO, calcular_censo(), ensure_ascii=False, indent=2)
    print("Guardados resultados de costes y censo de manutención")


if __name__ == "__main__":
    main()
