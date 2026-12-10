"""Bloque 4.3: estimación de Nivel 3 de estanterías y manutención (V300000)."""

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
    fuente("T150", "RH·BOTS", "sin fecha; consulta 2026-12-10", "Pudu T150: 9.500 € más IVA; 150 kg; superficie 1.200 × 1.000 mm", "https://www.rh-bots.com/robots/t150/"),
]

LIS_VEHICULO = 0.10
LIS_ESTANTERIA = 0.10
MIR_NETO = 137025.0
T150_NETO = 9500.0
KPC_NETO = 34228.0
BITO_MODULO_NETO = 379.0
POSICIONES_MODULO = 6
LICENCIA_ANUAL_NETA = 2991.46
RESIDUAL_LECTURA = 20400.0
RESIDUAL_MIN = 1300.0
RESIDUAL_MAX = 24900.0
# Lectura: precio publicado más próximo a la función. Envolvente: otras tarifas públicas que no certifican la función.
CLASE = {
    "ALM_5N_RETRACTIL": ("KPC-FBR20-8", KPC_NETO, KPC_NETO, MIR_NETO, "Lectura: retráctil tripulada de 8 m, 2.000 kg, plomo y cargador. Máximo: MiR1200 autónomo de 1,12 m. No certifica un AGV de 7,20 m."),
    "TALLER_AL_HORIZ": ("MIR1200", MIR_NETO, MIR_NETO, MIR_NETO, "Transpaleta autónoma de 1.200 kg y 1.120 mm. No acredita la plataforma del bastidor."),
    "TALLER_FE_HORIZ": ("MIR1200", MIR_NETO, MIR_NETO, MIR_NETO, "Misma lectura que el taller de aluminio. No acredita la cuna de acero."),
    "TERMICO_OP80": ("MIR1200", MIR_NETO, KPC_NETO, MIR_NETO, "La lectura autónoma declara 1.200 kg, por debajo de 1.500 kg. El mínimo de la envolvente es la retráctil tripulada, que sí cubre la masa y no es el vehículo de transferencia."),
    "CUL01_CELDA": ("T150", T150_NETO, T150_NETO, MIR_NETO, "T150 de 150 kg y elevación 60 mm. El máximo es el MiR1200. No acredita el soporte de dos piezas ni la célula."),
}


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


def _euros(cantidad, unitario):
    return round(cantidad * unitario, 2)


def _banda(cantidad, bajo, alto):
    a, b = _euros(cantidad, bajo), _euros(cantidad, alto)
    return (a, b) if a <= b else (b, a)


def _estanteria(zona, huecos):
    importe = _euros(huecos, BITO_MODULO_NETO / POSICIONES_MODULO)
    return {"id": "estanterias_" + zona, "cantidad": huecos, "estado": "estimacion_nivel_3",
            "fuente": "BITO-MODULO", "entra_en_estimacion": True,
            "eur_por_posicion_declarada": round(BITO_MODULO_NETO / POSICIONES_MODULO, 4),
            "importe_eur": importe, "importe_min_eur": importe, "importe_max_eur": importe,
            "amortizacion_anual_eur": amortizacion(importe, LIS_ESTANTERIA),
            "criterio": "379,00 € del módulo adicional repartidos entre las 6 posiciones que declara la ficha. Incluye estructura, largueros, anclajes y nivel apoyado en suelo. No incluye montaje, protector de puntal ni señal.",
            "limite": "Módulo de 2.500 mm y palet europeo. No es la estantería de 8,70 m ni el palet 1.200 × 1.000 mm."}


def _flota(id_, cantidad):
    fuente_id, lectura, bajo, alto, limite = CLASE[id_]
    lo, hi = _banda(cantidad, bajo, alto)
    importe = _euros(cantidad, lectura)
    return {"id": id_, "cantidad": cantidad, "estado": "estimacion_nivel_3", "fuente": fuente_id,
            "entra_en_estimacion": True, "tarifa_lectura_eur": lectura,
            "importe_eur": importe, "importe_min_eur": lo, "importe_max_eur": hi,
            "amortizacion_anual_eur": amortizacion(importe, LIS_VEHICULO), "limite": limite}


def _residual(cantidad):
    importe = _euros(cantidad, RESIDUAL_LECTURA)
    return {"id": "tripulado_residual", "cantidad": cantidad, "estado": "estimacion_nivel_3",
            "fuente": "TORKKA-FB20", "entra_en_estimacion": True, "tarifa_lectura_eur": RESIDUAL_LECTURA,
            "importe_eur": importe, "importe_min_eur": _euros(cantidad, RESIDUAL_MIN),
            "importe_max_eur": _euros(cantidad, RESIDUAL_MAX),
            "amortizacion_anual_eur": amortizacion(importe, LIS_VEHICULO),
            "limite": "La lectura es la contrapesada de 2 t con batería y cargador. La envolvente va de la transpaleta de 1.300 € a la contrapesada de 24.900 €. No se elige un solo tipo ni se acredita la rampa."}


def _fuera(id_, motivo, fuente_id=None):
    partida = {"id": id_, "cantidad": None, "estado": "fuera_de_estimacion", "entra_en_estimacion": False,
               "importe_eur": 0.0, "motivo": motivo}
    if fuente_id:
        partida["fuente"] = fuente_id
    return partida


def _variacion(base, otro):
    lectura = minimo = maximo = 0.0
    for id_, spec in CLASE.items():
        _, unit, bajo, alto, _ = spec
        delta = otro[id_]["fisicos"] - base[id_]["fisicos"]
        lectura += delta * unit
        lo, hi = _banda(delta, bajo, alto)
        minimo += lo
        maximo += hi
    return {"delta_eur_lectura": round(lectura, 2), "delta_eur_min": round(minimo, 2), "delta_eur_max": round(maximo, 2)}


def calcular_modelo(e):
    resumen, almacenes, sens = e["resumen"], e["almacenes"], e["sensibilidades"]
    base = sens["referencia_base"]
    cota = sens["1_carga_oportunidad_5pct"]
    if cota["delta_fisicos"] != 0 or cota["fisicos_totales"] != base["fisicos_totales"] or cota["activos"] != base["activos"]:
        raise ValueError("El desglose de subflotas no corresponde al parque base")
    detalle = cota["detalle"]
    partidas = [_estanteria(zona, almacenes[zona]["capacidad_bastidores"]) for zona in ("alm_ent", "alm_pt")]
    partidas += [_flota(k, v["fisicos"]) for k, v in detalle.items()]
    partidas.append(_residual(resumen["equipos_tripulados_residuales_en_servicio"]))
    dentro = [p for p in partidas if p["entra_en_estimacion"]]
    capex = round(sum(p["importe_eur"] for p in dentro), 2)
    capex_min = round(sum(p["importe_min_eur"] for p in dentro), 2)
    capex_max = round(sum(p["importe_max_eur"] for p in dentro), 2)
    vehiculos = [p for p in partidas if p["id"] in CLASE]
    capex_agv = round(sum(p["importe_eur"] for p in vehiculos), 2)
    capex_agv_min = round(sum(p["importe_min_eur"] for p in vehiculos), 2)
    capex_agv_max = round(sum(p["importe_max_eur"] for p in vehiculos), 2)
    amort_agv = amortizacion(capex_agv, LIS_VEHICULO)
    amort_est = amortizacion(round(sum(p["importe_eur"] for p in partidas if p["id"].startswith("estanterias_")), 2), LIS_ESTANTERIA)
    n_trip = detalle["ALM_5N_RETRACTIL"]["fisicos"] + detalle["TALLER_AL_HORIZ"]["fisicos"] + detalle["TALLER_FE_HORIZ"]["fisicos"] + detalle["TERMICO_OP80"]["fisicos"]
    capex_trip = _euros(detalle["ALM_5N_RETRACTIL"]["fisicos"], KPC_NETO) + _euros(n_trip - detalle["ALM_5N_RETRACTIL"]["fisicos"], RESIDUAL_LECTURA)
    amort_trip = amortizacion(capex_trip, LIS_VEHICULO)
    n_agv = resumen["agv_amr_parque_fisico_total"]
    licencia = round(n_agv * LICENCIA_ANUAL_NETA, 2)
    ahorro = e["laboral"]["ahorro_anual_manutencion_eur"]
    diferencial = round(amort_agv + licencia - amort_trip, 2)
    efecto = round(ahorro - diferencial, 2)
    escenarios = {}
    for nombre, clave in (("margenes_separados", "3a_margenes_separados_10pct_carga_fuera_ociosidad"), ("estres", "3b_estres_combinado_margenes_separados_15pct_y_95pct")):
        s = sens[clave]
        escenarios[nombre] = {"activos": s["activos"], "fisicos": s["fisicos_totales"], "delta_fisicos": s["delta_fisicos"], **_variacion(detalle, s["detalle"])}
    sin_reserva = {k: {"fisicos": v["activos"]} for k, v in detalle.items()}
    escenarios["sin_reserva_fisica"] = {"fisicos": base["activos"], "delta_fisicos": -base["standby"], **_variacion(detalle, sin_reserva)}
    escenarios["reserva_residual"] = {"delta_cantidad": 1, "delta_eur_lectura": RESIDUAL_LECTURA, "delta_eur_min": RESIDUAL_MIN, "delta_eur_max": RESIDUAL_MAX}
    return {
        "alcance": "Bloque 4.3, V300000. Estimación de Nivel 3 cerrada: compra sin IVA ni coste financiero. No es un precio llave en mano.",
        "fecha_consulta": FECHA, "fuentes_internas_sha256": e["huellas"], "estimacion_nivel_3_cerrada": True,
        "parque": {"resumen": resumen, "subflotas_no_intercambiables": detalle},
        "desglose_subflotas": {"fuente": "1_carga_oportunidad_5pct", "delta_fisicos": cota["delta_fisicos"]},
        "partidas": partidas,
        "fuera_de_estimacion": [
            _fuera("montaje_estanterias", "BITO entrega el módulo desmontado y no publica el montaje."),
            _fuera("protectores_y_senal", "Hay precios unitarios de protector y no hay recuento de puntales."),
            _fuera("cargadores", "La única tarifa lleva impuestos incluidos y el estudio no fija el número de puntos.", "DBATERIAS"),
            _fuera("pd", "No hay tarifa de estación. Los huecos P&D ya están dentro de los huecos de estantería."),
            _fuera("integracion_fms", "La licencia anual no incluye la integración.", "BOSCH-AMS"),
            _fuera("contenedores_viruta", "Titularidad no atribuida a la planta: no entran en el CAPEX.", "DENIOS"),
            _fuera("bastidores_retornables", "Titularidad no atribuida a la planta: no entran en el CAPEX.", "KRUIZINGA"),
            _fuera("baterias_separadas", "No se suma batería: KPC la incluye, y MiR1200 y T150 la describen como alimentación del vehículo."),
            _fuera("sala_carga", "El diseño de partida no tiene sala ATEX. No hay presupuesto de obra aplicable."),
        ],
        "capex_lectura_eur": capex, "capex_min_eur": capex_min, "capex_max_eur": capex_max,
        "capex_vehiculos_lectura_eur": capex_agv, "capex_vehiculos_min_eur": capex_agv_min, "capex_vehiculos_max_eur": capex_agv_max,
        "criterio": "La lectura usa la tarifa publicada más próxima a cada función. La envolvente recoge las otras tarifas públicas sin convertirlas en certificación. Estanterías y equipo residual se suponen comunes con el escenario tripulado y no entran en el diferencial.",
        "lis": {"vehiculos": {"coeficiente": LIS_VEHICULO, "periodo_max_anos": 20},
                "estanterias": {"coeficiente": LIS_ESTANTERIA, "periodo_max_anos": 20, "adscripcion": "Sin certificar entre mobiliario y resto de instalaciones."},
                "software": {"suscripcion": "La licencia anual no es inmovilizado."},
                "amortizacion_eur_ano": {"vehiculos_lectura": amort_agv, "estanterias_lectura": amort_est, "software": None}},
        "licencia_fms_anual": {"fuente": "ESD-AMS-ANUAL", "precio_neto_eur_vehiculo_ano": LICENCIA_ANUAL_NETA,
                               "vehiculos_fisicos": n_agv, "importe_eur_ano": licencia, "entra_en_capex": False,
                               "motivo": "Una licencia por vehículo físico del parque autónomo. No incluye integración ni acredita compatibilidad."},
        "renting_financiero": {"tipo_i": None, "delta_principal_amortizable_eur": 0.0,
                               "criterio": "Al separar la carga financiera, el principal comparable es el de la compra. El bloque no incorpora coste financiero en ninguno de los dos lados."},
        "contraste_tripulado": {
            "hipotesis": "Cinco retráctiles tripulados al precio KPC y el resto de roles de taller y eje térmico como contrapesada de 2 t. La célula no añade otro vehículo tripulado. Estanterías y residual se cancelan.",
            "cantidad_retractil": detalle["ALM_5N_RETRACTIL"]["fisicos"],
            "cantidad_contrapesada": n_trip - detalle["ALM_5N_RETRACTIL"]["fisicos"],
            "capex_eur": capex_trip, "amortizacion_anual_eur": amort_trip},
        "contraste_laboral": {"fuente": "results/costes/costes-laboral-v300000.json#/contraste_escenario_tripulado_anterior/central",
                              "ahorro_anual_eur": ahorro, "diferencial_equipo_y_licencia_eur_ano": diferencial,
                              "efecto_neto_eur_ano": efecto,
                              "lectura": "Ahorro laboral del Bloque 2 menos el sobrecoste anual de equipo y licencia. No vuelve a contar los conductores."},
        "sensibilidades_flota": escenarios,
        "exclusiones_de_bloque": ["muelles 4.1", "conductores Bloque 2", "energía kWh Bloque 3", "utillajes CUL-01, cestas OP-80 y SUP-05-06", "mantenimiento y renting full-service 4.4"],
        "fuentes": FUENTES,
    }


def calcular_censo(n_vehiculos):
    return {"alcance": "Potencias de ficha para el Bloque 3. La hipótesis no es la potencia instalada.", "fecha_consulta": FECHA,
            "equipos": [{"fuente": "KONTAKT", "tension_v": 24, "potencias_ficha_kw": [2, 4, 6]},
                        {"fuente": "KONTAKT", "tension_v": 48, "potencias_ficha_kw": [3, 6, 9]},
                        {"fuente": "DBATERIAS", "modelo": "ST CTHF48T100ST", "potencias_ficha_kw": [6.6]}],
            "hipotesis_un_punto_48v_6kw": {"cantidad": n_vehiculos, "potencia_unitaria_kw": 6, "potencia_agregada_kw": n_vehiculos * 6,
                                           "es_demanda": False},
            "potencia_total_kw": None, "fuentes": [f for f in FUENTES if f["id"] in ("KONTAKT", "DBATERIAS")]}


def main():
    modelo = calcular_modelo(_leer_entradas())
    datos.save(DESTINO, modelo, ensure_ascii=False, indent=2)
    n = modelo["parque"]["resumen"]["agv_amr_parque_fisico_total"]
    datos.save(CENSO, calcular_censo(n), ensure_ascii=False, indent=2)
    print(modelo["capex_lectura_eur"], modelo["contraste_laboral"]["efecto_neto_eur_ano"])


if __name__ == "__main__":
    main()
