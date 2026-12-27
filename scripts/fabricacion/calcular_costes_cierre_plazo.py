"""Calcula el coste de entrega en plazo del reparto adoptado y sus conciliaciones (V300000)."""

from __future__ import annotations

import math

import almacen_datos as datos
import calcular_costes_consolidados as cons
import calcular_costes_emplazamiento_nave as emp_mod
import calcular_costes_energia as ene_mod
import calcular_costes_laboral as lab_mod
import calcular_costes_mantenimiento as mant_mod
import calcular_costes_preformas as pref_mod
import comparar_refuerzo_mantenimiento as comp_mod
import cuadrante_anual as cuad_mod
import validar_plazo_cobertura_continua as plazo_mod

ROOT = datos.ROOT
DESTINO = cons.CARPETA_COSTES / "costes-cierre-plazo-v300000.json"
FAMILIAS = cons.FAMILIAS
COLUMNAS = cons.COLUMNAS
_r2 = cons._r2

# Superficie medida en CAD de patio oeste y vial PCI (plano de I-12;
# la unión exacta 11.191,69 m² difiere 0,01 m² de sumar cotas ya redondeadas).
PATIO_VIAL_CAD_M2 = {
    "patio_oeste_m2": 6134.80,
    "vial_pci_m2": 5061.03,
    "pavimento_comun_descontado_m2": 4.13,
    "union_total_m2": 11191.69,
}


def _buenas_esperadas(cupos: dict[str, int], eta: float, muestras_cig: int) -> dict[str, int]:
    """Calcula las buenas esperadas por familia para unos cupos de entrada dados."""
    return {
        "culata": math.floor(cupos["culata"] * eta),
        "tapa": math.floor(cupos["tapa"] * eta),
        "ciguenal": math.floor(cupos["ciguenal"] * eta) - muestras_cig,
    }


def leer_entradas() -> dict:
    """Carga desde SQLite las entradas de costes, consolidación y simulaciones de cierre."""
    e = cons.leer_entradas()
    e["consolidado"] = datos.load(cons.DESTINO)
    e["costes"]["censo_esp"] = datos.load(ene_mod.CENSO_ESPECIAL)
    e["costes"]["comparativa_mant"] = datos.load(comp_mod.DESTINO)
    e["op"]["plazo_reparto"] = datos.load(plazo_mod.DESTINO)
    return e


def _unitarios_con_denominadores(
    eur_ano: dict[str, float],
    buenas_contrato: int,
    buenas_esperadas: dict[str, int],
) -> dict[str, dict[str, float | None]]:
    """Devuelve €/pieza buena para ambos denominadores sin prorratear común ni total."""
    return {
        "principal_300000": {
            **{f: _r2(eur_ano[f] / buenas_contrato) for f in FAMILIAS},
            "comun_planta": None,
            "total_planta": None,
        },
        "informativo_esperadas_eta": {
            **{f: _r2(eur_ano[f] / buenas_esperadas[f]) for f in FAMILIAS},
            "comun_planta": None,
            "total_planta": None,
        },
    }


def _fila_cierre(
    identificador: str,
    etiqueta: str,
    eur_ano: dict[str, float],
    buenas_contrato: int,
    buenas_esperadas: dict[str, int],
    *,
    extra: dict | None = None,
) -> dict:
    """Construye una fila normalizada validando la invarianza horizontal al céntimo."""
    cols = {c: _r2(eur_ano.get(c, 0.0)) for c in (*FAMILIAS, "comun_planta")}
    total = _r2(eur_ano["total_planta"]) if "total_planta" in eur_ano else _r2(sum(cols.values()))
    if abs(_r2(sum(cols.values())) - total) > 1e-9:
        raise ValueError(f"Invarianza horizontal rota en {identificador}: {cols} != {total}")
    cols["total_planta"] = total
    fila = {
        "id": identificador,
        "etiqueta": etiqueta,
        "eur_ano": cols,
        "eur_pieza_buena": _unitarios_con_denominadores(cols, buenas_contrato, buenas_esperadas),
    }
    if extra:
        fila.update(extra)
    return fila


def _calcular_preformas_cierre(e: dict, cupos_cierre: dict[str, int]) -> dict:
    """Valora con calcular_costes_preformas.estimar los cupos de Hito 1 y cierre de plazo."""
    pref = e["costes"]["preformas"]
    fuentes = {f["id"]: f["valor"] for f in pref["fuentes"]}
    cambio = float(fuentes["BCE-FX"])
    cul_kg = [
        (float(fuentes["LME-AL-CASH"]) + float(p)) / cambio / 1000.0
        for p in fuentes["FM-MB-AL-0339"]
    ]
    tapa_kg = [float(p) / 1000.0 for p in fuentes["FM-MB-AL-0005"]]
    precios = {"culata": cul_kg, "tapa_culata": tapa_kg, "ciguenal": None}
    lotes = int(
        pref["familias"]["ciguenal"]["preforma_conformada"]["servicios_origen_frecuencias"][
            "lotes_anuales_referencia"
        ]
    )
    ent_base = int(pref["programa"]["entradas_anuales_por_familia"])
    buenas = int(pref["programa"]["piezas_buenas_anuales_por_familia"])
    ent_cig_h1 = int(
        e["op"]["cierre_capacidad"]["balance_anual"]["por_familia"]["CIG"]["requerido"]["p_U"][
            "entradas"
        ]
    )
    cupos_h1 = {"culata": ent_base, "tapa_culata": ent_base, "ciguenal": ent_cig_h1}
    mapa_pref = {"culata": "culata", "tapa": "tapa_culata", "ciguenal": "ciguenal"}

    por_familia = {}
    totales = {
        esc: {
            "delta_h1": 0.0,
            "delta_reserva_plazo": 0.0,
            "delta_total_sobre_303461": 0.0,
            "eur_ano_cierre": 0.0,
        }
        for esc in ("min", "base", "max")
    }
    for fam in FAMILIAS:
        key = mapa_pref[fam]
        masa = float(pref["familias"][key]["masa_bruta_kg"])
        e_b = pref_mod.estimar(key, masa, precios[key], cambio, lotes, ent_base, buenas)
        e_h1 = pref_mod.estimar(key, masa, precios[key], cambio, lotes, cupos_h1[key], buenas)
        e_c = pref_mod.estimar(key, masa, precios[key], cambio, lotes, cupos_cierre[fam], buenas)
        f_out = {
            "entradas_base": ent_base,
            "entradas_h1_307": cupos_h1[key],
            "entradas_cierre_plazo": cupos_cierre[fam],
            "lotes_certificado_fijos": lotes,
            "escenarios": {},
        }
        for esc in ("min", "base", "max"):
            v_b = float(e_b[esc]["eur_ano"])
            v_h1 = float(e_h1[esc]["eur_ano"])
            v_c = float(e_c[esc]["eur_ano"])
            d_h1 = _r2(v_h1 - v_b)
            d_res = _r2(v_c - v_h1)
            d_tot = _r2(v_c - v_b)
            if abs(_r2(d_h1 + d_res) - d_tot) > 1e-9:
                raise ValueError(f"Descuadre de preformas en {fam}/{esc}")
            f_out["escenarios"][esc] = {
                "eur_ano_base_303461": v_b,
                "eur_ano_h1_307": v_h1,
                "eur_ano_cierre_plazo": v_c,
                "delta_h1_307_eur_ano": d_h1,
                "delta_reserva_plazo_sobre_h1_eur_ano": d_res,
                "delta_total_sobre_303461_eur_ano": d_tot,
            }
            totales[esc]["delta_h1"] = _r2(totales[esc]["delta_h1"] + d_h1)
            totales[esc]["delta_reserva_plazo"] = _r2(totales[esc]["delta_reserva_plazo"] + d_res)
            totales[esc]["delta_total_sobre_303461"] = _r2(
                totales[esc]["delta_total_sobre_303461"] + d_tot
            )
            totales[esc]["eur_ano_cierre"] = _r2(totales[esc]["eur_ano_cierre"] + v_c)
        por_familia[fam] = f_out

    return {"por_familia": por_familia, "totales": totales}


def _calcular_energia_cierre(e: dict, cupos_cierre: dict[str, int]) -> dict:
    """Recalcula la energía a los cupos de cierre reutilizando constantes de calcular_costes_energia."""
    ene = e["costes"]["energia"]
    esp = {eq["id"]: eq for eq in e["costes"]["censo_esp"]["equipos"]}
    ops = {op["op"]: op for op in e["op"]["ruta_ciguenal"]["operaciones"]}
    lav = esp["CUL-03"]["componentes_kw"]
    pot_secado = float(lav["ventilador_secado"]) + float(lav["calentador_secado"])
    pot_horno = float(esp["OP-80"]["potencia_calefaccion_kw"])
    s_horno = float(ops["OP-80"]["proceso_s"])

    ent_base = int(ene["programa"]["entradas_anuales_por_familia"])
    cestas_base = (ent_base + ene_mod.PIEZAS_CESTA - 1) // ene_mod.PIEZAS_CESTA
    cestas_cierre = (cupos_cierre["ciguenal"] + ene_mod.PIEZAS_CESTA - 1) // ene_mod.PIEZAS_CESTA

    kwh_cul_cierre = pot_secado * ene_mod.SECADO_S_PIEZA * cupos_cierre["culata"] / 3600.0
    kwh_cig_cierre = pot_horno * s_horno * cestas_cierre / 3600.0
    kwh_tot_cierre = kwh_cul_cierre + kwh_cig_cierre
    mwh_cierre = kwh_tot_cierre / 1000.0
    _, banda, tarifa = next(b for b in ene_mod.BANDAS if mwh_cierre < b[0])
    coste_cierre = _r2(kwh_tot_cierre * tarifa)

    reparto_cierre, residuo = cons._repartir_exacto(
        coste_cierre,
        {
            "culata": kwh_cul_cierre * tarifa,
            "tapa": 0.0,
            "ciguenal": kwh_cig_cierre * tarifa,
            "comun_planta": 0.0,
        },
    )
    b3_base = next(
        b
        for b in e["consolidado"]["consolidacion"]["base_valorada"]["capa_2_transformacion_bloques"]
        if b["id"] == "bloque_3_energia"
    )["eur_ano"]

    return {
        "cestas_op80": {
            "base": cestas_base,
            "cierre": cestas_cierre,
            "delta": cestas_cierre - cestas_base,
        },
        "consumo_kwh_ano": {
            "cul_03_secado": round(kwh_cul_cierre, 4),
            "op_80_calefaccion": round(kwh_cig_cierre, 4),
            "total": round(kwh_tot_cierre, 4),
            "base": round(float(ene["total_alcance_cuantificado"]["consumo_kwh_ano"]), 4),
            "delta_kwh": round(
                kwh_tot_cierre - float(ene["total_alcance_cuantificado"]["consumo_kwh_ano"]), 4
            ),
        },
        "consumo_mwh_ano": round(mwh_cierre, 3),
        "banda_eurostat": banda,
        "tarifa_eur_kwh": tarifa,
        "mwh_restantes_hasta_banda_ID": round(2000.0 - mwh_cierre, 3),
        "tarifa_banda_ID_eur_kwh": next(p for _, cod, p in ene_mod.BANDAS if cod == "ID"),
        "eur_ano_cierre": {**reparto_cierre, "total_planta": coste_cierre},
        "delta_eur_ano": {
            **{c: _r2(reparto_cierre[c] - float(b3_base[c])) for c in (*FAMILIAS, "comun_planta")},
            "total_planta": _r2(coste_cierre - float(b3_base["total_planta"])),
        },
        "residuo_redondeo_eur": residuo,
    }


def _comprobar_membranas_sup03(e: dict, cupos_cierre: dict[str, int]) -> dict:
    """Comprueba si el muestreo 1/300 de SUP-03 altera las cajas de 100 membranas PET."""
    mant = e["costes"]["mantenimiento"]
    mem_base = mant["membranas_sup03"]
    blancos = mem_base["escenarios"][mem_base["referencia_4_4"]]["blancos"]
    muestras_cierre = {
        "TAP": math.ceil(cupos_cierre["tapa"] / 300),
        "CUL": cupos_cierre["culata"] // 300 + 4,
        "CIG": math.ceil(cupos_cierre["ciguenal"] / 300),
    }
    filtros_cierre = {
        "Al": muestras_cierre["CUL"] + muestras_cierre["TAP"],
        "Fe": 2 * muestras_cierre["CIG"],
    }
    filtros_con_blancos_base = {
        k: mem_base["filtros_sin_blancos"][k] + blancos[k] for k in ("Al", "Fe")
    }
    filtros_con_blancos_cierre = {k: filtros_cierre[k] + blancos[k] for k in ("Al", "Fe")}
    cajas_cierre = mant_mod.paquetes(filtros_con_blancos_cierre)
    cajas_base = mem_base["escenarios"][mem_base["referencia_4_4"]]["paquetes_100"]
    eur_cierre = sum(cajas_cierre.values()) * mant_mod.PRECIO_PET_CAJA
    eur_base = float(mem_base["escenarios"][mem_base["referencia_4_4"]]["eur_ano_pet"])
    delta_eur = _r2(eur_cierre - eur_base)
    return {
        "muestras_base": mem_base["muestras"],
        "muestras_cierre": muestras_cierre,
        "filtros_con_blancos_base": filtros_con_blancos_base,
        "filtros_con_blancos_cierre": filtros_con_blancos_cierre,
        "cajas_100_base": cajas_base,
        "cajas_100_cierre": cajas_cierre,
        "eur_ano_base": eur_base,
        "eur_ano_cierre": eur_cierre,
        "delta_eur_ano": delta_eur,
        "nota": (
            f"En Fe pasa de {mem_base['muestras']['CIG']} a {muestras_cierre['CIG']} muestras "
            f"({filtros_con_blancos_base['Fe']} → {filtros_con_blancos_cierre['Fe']} filtros); "
            f"cajas Fe {cajas_base['Fe']} → {cajas_cierre['Fe']} ({delta_eur:.2f} €/año)."
        ),
    }


def _calcular_sustituciones_cov4(e: dict, claves: dict) -> dict:
    """Valora la nómina de los cuadrantes cov4 con los grupos de ``calcular_costes_laboral``."""
    lab = e["costes"]["laboral"]
    comp = e["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]
    escenarios_cuad = e["op"]["cuadrante"]["escenarios"]
    ent = lab["parametros_internos_nivel_1"]

    def valorar_escenario(clave: str) -> dict:
        escenario = escenarios_cuad[cuad_mod.escenario_cov4(clave)]
        roles = escenario["roles"]
        ent_cov4 = {
            **ent,
            "puestos_turno": {
                tipo: {r: roles[r]["puestos_turno"] for r in puestos}
                for tipo, puestos in ent["puestos_turno"].items()
            },
        }
        return lab_mod._evaluar(
            ent_cov4,
            lab_mod.J_2026,
            escenario["ausencia"],
            lab_mod.TGSS_DIV29,
            detallado=True,
            nomina_por_rol={r: v["personas_nomina"] for r, v in roles.items()},
        )

    base_cov4 = valorar_escenario("base_sin_ausencias")
    b2_cov4_a0, _ = cons._repartir_laboral_por_uso(lab, base_cov4["central"], claves["rec_al"])

    out = {}
    for clave in cuad_mod.ESCENARIOS_AUSENCIA:
        aus = comp[clave]["ausencia"]
        eval_cov4 = valorar_escenario(clave)
        c_cen = eval_cov4["central"]
        b2, _ = cons._repartir_laboral_por_uso(lab, c_cen, claves["rec_al"])
        out[clave] = {
            "ausencia": round(aus, 6),
            "personas_base_cov3": int(comp[clave]["personas_base"]),
            "personas_cov4": int(c_cen["total_planta"]["p_nomina"]),
            "incremento_personas_sobre_cov4_a0": int(c_cen["total_planta"]["p_nomina"])
            - int(base_cov4["central"]["total_planta"]["p_nomina"]),
            "personas_directas": int(c_cen["subtotal_directo_planta"]["p_nomina"]),
            "personas_indirectas_cov4": int(
                c_cen["indirecto_bolsa_planta"]["subtotal_indirecto_planta"]["p_nomina"]
            ),
            "bloque_2_eur_ano_central": b2,
            "delta_sobre_cov4_a0_eur_ano_central": {
                c: _r2(b2[c] - b2_cov4_a0[c]) for c in COLUMNAS
            },
            "intervalo_bloque_2_total_planta_eur_ano": {
                "minimo": float(eval_cov4["minimo"]["total_planta"]["coste_anual_eur"]),
                "maximo": float(eval_cov4["maximo"]["total_planta"]["coste_anual_eur"]),
            },
            "metodo_desglose_rec_al": "mayor_resto_discreto_sobre_nomina_al",
        }
    return out


def _modificaciones_y_partidas_condicionadas(e: dict, casos_sin_bajas: list[dict]) -> dict:
    """Recoge modificaciones de cov4 (0 € aparcamiento/vestuarios, portapiezas de CUL-02 sin tarifa) y partidas condicionadas aparte."""
    comp = e["costes"]["comparativa_mant"]
    inc = e["consolidado"]["incertidumbres_criticas"]["opciones_condicionadas_y_fiscales"]
    esp = e["costes"]["especial"]
    plantilla = comp["plantilla_y_coste_incremental_cov4"]
    p_cov4 = plantilla["base_sin_ausencias"]["personas_cov4"]
    p_cov4_reserva = plantilla[cuad_mod.ESCENARIOS_AUSENCIA[-1]]["personas_cov4"]
    sup08_turno = e["op"]["cuadrante"]["escenarios"]["cov4"]["total"]["puestos_turno"]
    area_patio = PATIO_VIAL_CAD_M2["union_total_m2"]
    patio_capex = {}
    for esc, pem_m2 in emp_mod.URB_PEM_M2.items():
        pem = _r2(area_patio * pem_m2)
        patio_capex[esc] = _r2(_r2(pem * emp_mod.FACTOR_GG_BI) + _r2(pem * emp_mod.ICIO_TIPO))
    tasa_urb = emp_mod.LIS["urb"][0]
    patio_amort = {esc: _r2(cap * tasa_urb) for esc, cap in patio_capex.items()}
    modus_of = esp["sup03"]["software_y_formacion"]["oferta"]
    modus_li = esp["sup03"]["software_y_formacion"]["lista"]
    return {
        "atribuible_a_cov4_en_base": {
            "aparcamiento_y_vestuarios_eur": 0.0,
            "alcance_vestuarios": (
                f"Plazas de aparcamiento, taquillas y SUP-08 (vestuarios, duchas, aseos, "
                f"comedor y accesos) para {sup08_turno} personas/turno "
                f"(nómina {p_cov4}–{p_cov4_reserva})."
            ),
            "aparcamiento_detalle": {
                "plazas_trazadas": int(comp["aparcamiento"]["plazas_trazadas"]),
                "cov4_alpha_085": comp["aparcamiento"]["escenarios"]["0.85"]["cov4"][
                    "plazas_totales_requeridas"
                ],
                "cov4_alpha_100": comp["aparcamiento"]["escenarios"]["1.0"]["cov4"][
                    "plazas_totales_requeridas"
                ],
            },
            "taquillas_detalle": {
                "totales_diseno": int(comp["taquillas_totales"]),
                "libres_cov4_a0": int(
                    comp["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"][
                        "taquillas_libres_cov4"
                    ]
                ),
                "libres_cov4_7_71pct": int(
                    comp["plantilla_y_coste_incremental_cov4"][
                        "3_ausencias_ampliadas_neta_7_71pct"
                    ]["taquillas_libres_cov4"]
                ),
            },
            "buffers_culata": {
                "sin_ampliar_superficie_ni_obra_en_casos_sin_bajas": all(
                    c["cumple"] and c["cabe_culata_alm_ent"] for c in casos_sin_bajas
                ),
                "capex_eur": None,
                "eur_ano": None,
                "casos_sin_bajas_que_caben_alm_ent": [
                    sum(c["cabe_culata_alm_ent"] for c in casos_sin_bajas),
                    len(casos_sin_bajas),
                ],
                "nota": (
                    "Los soportes y cunas añadidos son portapiezas sin tarifa publicada: "
                    "quedan excluidos del total, no a coste cero."
                ),
            },
        },
        "partidas_condicionadas_aparte_no_sumadas": {
            "puente_opcional_cierres_18_uds": inc["puente_opcional_cierres_18_uds"],
            "placas_base_cul_a_19_uds": inc["placas_base_cul_a_19_uds"],
            "op95_superacabado_condicional": inc["op95_superacabado_condicional"],
            "software_y_curso_modus_sup03": {
                "desembolso_inicial_eur": [
                    _r2(modus_of["licencias_eur"] + modus_of["formacion_eur"]),
                    _r2(modus_li["licencias_eur"] + modus_li["formacion_eur"]),
                ],
                "licencias_eur": [modus_of["licencias_eur"], modus_li["licencias_eur"]],
                "formacion_eur": [modus_of["formacion_eur"], modus_li["formacion_eur"]],
                "nota": "Desembolso inicial no amortizado como máquina; renovación anual no publicada.",
            },
            "patio_oeste_y_vial_pci_cad_orientativo": {
                **PATIO_VIAL_CAD_M2,
                "capex_eur": patio_capex,
                "amortizacion_anual_6pct_eur_ano": patio_amort,
                "nota": "Desglose orientativo; 4.1 ya incluye urbanización por caja de cribado y no se suma automáticamente sin recalcular la unión exterior completa.",
            },
        },
    }


def _conciliaciones(
    e: dict,
    cupos_cierre: dict[str, int],
    energia_cierre: dict,
    membranas_cierre: dict,
    preformas_cierre: dict,
    total_cierre_base: float,
) -> dict:
    """Construye las tres conciliaciones: energía (R25), consumibles (R31) y alcance proveedor (R24, R32)."""
    cons_inc = e["consolidado"]["incertidumbres_criticas"]
    excl = e["consolidado"]["excluidos_sin_asumir_coste_cero"]["por_bloque"]
    solap = cons_inc["solapamientos_preformas_y_hito_1"]
    pref_cierre_tot = preformas_cierre["totales"]["base"]["eur_ano_cierre"]

    # Energía: separa físicamente cada partida excluida según censo y consolidado.
    ene_inc = cons_inc["cobertura_electrica_bloque_3"]
    inv_excl = ene_inc["inventario_potencia_excluida"]

    # Preformas: servicios de origen en cupos de cierre con precisión previa al redondeo unitario.
    pref = e["costes"]["preformas"]
    fuentes = {f["id"]: f["valor"] for f in pref["fuentes"]}
    cambio = float(fuentes["BCE-FX"])
    lotes = int(
        pref["familias"]["ciguenal"]["preforma_conformada"]["servicios_origen_frecuencias"][
            "lotes_anuales_referencia"
        ]
    )
    masa_cig = float(pref["familias"]["ciguenal"]["masa_bruta_kg"])
    masa_cul = float(pref["familias"]["culata"]["masa_bruta_kg"])
    n_cig = cupos_cierre["ciguenal"]
    n_cul = cupos_cierre["culata"]
    cig_serv_c = {
        "qt_eur_ano": _r2(masa_cig * 0.30 / cambio / 0.45359237 * n_cig),
        "certificado_3_1_eur_ano": _r2(60.0 * lotes),
        "end_mt_ut_eur_ano": _r2((3.0 / 60.0 * 85.0 / cambio) * n_cig),
    }
    cig_serv_c["total_eur_ano"] = _r2(sum(cig_serv_c.values()))
    cul_serv_c = {
        "t5_eur_ano": _r2(masa_cul * 0.225 / cambio * n_cul),
        "certificado_3_1_eur_ano": _r2(60.0 * lotes),
        "end_lp_y_lote_eur_ano": _r2((1.5 / 60.0 * 85.0 / cambio) * (0.5 * n_cul + 0.5 * lotes)),
    }
    cul_serv_c["total_eur_ano"] = _r2(sum(cul_serv_c.values()))

    return {
        "energia_riesgo_25": {
            "cuantificado_a_cupos_cierre": energia_cierre,
            "potencias_excluidas_por_naturaleza_fisica": {
                "acometida_vmc_50_uds_kw": inv_excl["acometida_50_vmc_kw"],
                "potencia_mecanica_eje_husillos_kw": {
                    "vmc_50_uds_s1_s6": inv_excl["husillos_vmc_s1_s6_kw"],
                    "op20_1_max": inv_excl["husillo_op20_max_kw"],
                    "op100_max": inv_excl["maquinaria_especial_censada_kw"]["op100_husillo_max"],
                    "op60_110": inv_excl["maquinaria_especial_censada_kw"]["op60_110_husillo"],
                },
                "banos_induccion_y_auxiliares_kw": {
                    "cul03_banos_calentadores": inv_excl["maquinaria_especial_censada_kw"][
                        "cul03_banos_calentadores"
                    ],
                    "tap03_ultrasonidos": inv_excl["maquinaria_especial_censada_kw"][
                        "tap03_ultrasonidos"
                    ],
                    "op70_salida_mf_rango_ud": inv_excl["maquinaria_especial_censada_kw"][
                        "op70_salida_mf_rango_por_ud"
                    ],
                    "cortadora": inv_excl["maquinaria_especial_censada_kw"]["cortadora"],
                    "op80_ya_incluida_en_base_kw": ene_inc[
                        "potencia_instalada_en_cargas_incluidas_kw"
                    ]["op80_calefaccion_3_hornos"],
                },
                "puntos_recarga_agv_amr_kw": inv_excl["hipotesis_puntos_recarga_kw"],
                "servicios_nave_sin_cuantificar": inv_excl["sin_potencia_en_censo"],
                "nota": ene_inc["inventario_potencia_excluida"]["advertencia_homogeneidad"],
            },
        },
        "consumibles_y_reposicion_riesgo_31": {
            "cubierto_en_bloque_4_4_eur_ano": {
                "min": e["costes"]["mantenimiento"]["escenarios"]["min"]["eur_ano"],
                "max": e["costes"]["mantenimiento"]["escenarios"]["max"]["eur_ano"],
                "partidas_min_eur_ano": {
                    k: v["eur_ano"]
                    for k, v in e["costes"]["mantenimiento"]["escenarios"]["min"][
                        "partidas"
                    ].items()
                },
                "partidas_max_eur_ano": {
                    k: v["eur_ano"]
                    for k, v in e["costes"]["mantenimiento"]["escenarios"]["max"][
                        "partidas"
                    ].items()
                },
                "membranas_sup03_a_cupos_cierre": membranas_cierre,
            },
            "excluido_sin_coste_cero": {
                "filos_plaquitas_brocas_y_muelas_cbn": "No valorados en 4.4 (solo cuerpos BT40/BOT10).",
                "recambios_especificos_especial_y_agv": [
                    "OP-30-50, OP-70, OP-80, OP-90 (rodillos de lunetas y medio filtrante CBN), OP-120, OP-130, MiR1200 y MP2000",
                    f"Pudu T300 baterías (sensibilidad fuera de total: {e['costes']['mantenimiento']['t300_fuera_total']['escenarios']['diario']['eur_ano_al_umbral']} diario / {e['costes']['mantenimiento']['t300_fuera_total']['escenarios']['por_turno']['eur_ano_al_umbral']} por turno) y ruedas ({e['costes']['mantenimiento']['t300_fuera_total']['una_rueda_por_activo_eur']} €/intervención)",
                ],
                "gestion_banos_y_fluidos": "Agua de proceso/aclarado, retirada de taladrina/baños agotados, aceite CBN y blancos/repeticiones extraordinarias de SUP-03.",
                "calibraciones_y_preventivo_10_auxiliares": {
                    "auxiliares_sin_plan": e["costes"]["mantenimiento"][
                        "auxiliares_sin_horas_asignadas"
                    ],
                    "calibraciones_externas_sin_tarifa": [
                        "CMM",
                        "balanza 0,01 mg",
                        "estufa FD56",
                        "presetter",
                    ],
                },
            },
        },
        "alcance_proveedor_riesgos_24_y_32": {
            "preformas_origen_vs_recepcion_interna_riesgo_24": {
                "peso_preformas_sobre_cierre_cov4_base_pct": round(
                    pref_cierre_tot / total_cierre_base * 100.0, 2
                ),
                "ciguenal_base_303461": solap["ciguenal"],
                "ciguenal_cierre": cig_serv_c,
                "culata_base_303461": solap["culata"],
                "culata_cierre": cul_serv_c,
                "tapa_estado_F": "Sin tratamiento ni 3.1/END valorado aparte en Bloque 1.",
                "advertencia": "No son un ahorro demostrado: hay riesgo de solapamiento si la barra o fundición ya incluyen estado o control, pero la recepción interna es independiente y suprimir controles exige acreditación.",
            },
            "equipamiento_4_2a_4_2b_4_3_riesgo_32": {
                "bloque_4_2a_cnc": {
                    "incluye": "Máquinas CNC base netas B2B (0 % dto. flota), cuartos ejes, husillos 12.000 rpm, equipamiento OP-20-1 y montaje/arranque genérico.",
                    "excluye": excl["4_2a_cnc"],
                },
                "bloque_4_2b_especial": {
                    "incluye": "Maquinaria de proceso especial, auxiliares, equipos SUP-03 y provisión de montaje, arranque e integración por etapas.",
                    "excluye": excl["4_2b_especial"],
                },
                "bloque_4_3_manutencion": {
                    "incluye": "Estanterías, vehículos automatizados (almacén a precio tripulado), flota residual y licencia anual AMS 2.0.",
                    "excluye": excl["4_3_manutencion"],
                },
            },
        },
    }


def _ocupacion_laboral_medida(e: dict, casos_sin_bajas: list[dict]) -> dict:
    """Valora las horas medidas con la nómina directa de la dotación que se simuló.

    Las trayectorias no se repiten al cambiar ``reparto``. De una dotación a otra solo cambian
    las personas de cigüeñal.
    """
    central = e["costes"]["laboral"]["totales_base_a0"]["central"]
    cig = central["directo_por_familia"]["ciguenal"]
    puestos_cig = sum(
        n for g, n in e["op"]["plazo_reparto"]["dotacion"].items() if g.startswith("CIG_")
    )
    nomina_cig = math.ceil(puestos_cig * cig["p_equivalente"] / cig["puestos_turno"])
    nomina_dir = _r2(
        central["subtotal_directo_planta"]["coste_anual_eur"]
        - (cig["p_nomina"] - nomina_cig) * cig["coste_anual_eur"] / cig["p_nomina"]
    )
    mediciones = [c["ocupacion"] for c in casos_sin_bajas]
    grupos = e["op"]["plazo_reparto"]["dotacion"]
    horas_totales = mediciones[0]["total_directos"]["puesto_abierto_h"]
    nom_grupos, _ = cons._repartir_exacto(
        nomina_dir,
        {g: nomina_dir * mediciones[0][g]["puesto_abierto_h"] / horas_totales for g in grupos},
    )
    resumen = {}
    for g, nomina in {**nom_grupos, "total_directos": nomina_dir}.items():
        puesto_abierto = mediciones[0][g]["puesto_abierto_h"]
        horas = {
            k: [m[g][k] for m in mediciones]
            for k in ("manual_h", "marcha_h", "pausa_h", "disponible_h")
        }
        medias = {k: round(math.fsum(h) / len(h), 2) for k, h in horas.items()}
        valoracion = {
            k: _r2(nomina * medias[h] / puesto_abierto)
            for k, h in (("manual", "manual_h"), ("marchas", "marcha_h"), ("pausas", "pausa_h"))
        }
        valoracion["disponible"] = _r2(nomina - sum(valoracion.values()))
        resumen[g] = {
            "puestos_turno": mediciones[0][g]["puestos_por_turno"],
            "puesto_abierto_h": puesto_abierto,
            "horas_medias": medias,
            "rangos_h": {k: [round(min(h), 2), round(max(h), 2)] for k, h in horas.items()},
            "pct_medio": {
                k.replace("_h", "_pct"): round(v / puesto_abierto * 100.0, 2)
                for k, v in medias.items()
            },
            "nomina_proporcional_eur_ano": nomina,
            "valoracion_eur_ano": valoracion,
        }
    return {
        "origen": datos.logical_name(plazo_mod.DESTINO),
        "n_trayectorias_sin_bajas": len(casos_sin_bajas),
        "total_directos": resumen.pop("total_directos"),
        "por_grupo": resumen,
        "nota_metodologica": (
            "manual_h del DES incluye de forma conservadora el reglaje automático en máquina modelado como manual; "
            "el denominador de puesto abierto cubre el calendario anual "
            "completo incluidas las horas finales tras la liberación del cupo."
        ),
        "advertencia": "La fracción disponible medida incluye espera de sincronización entre ciclo y operario y variabilidad estocástica; no equivale a ahorro retirable ni autoriza reducir nómina.",
    }


def verificar_invarianzas(resultado: dict) -> None:
    """Comprueba invarianza exacta del puente, columnas, totales y ausencia de prorrateo de común."""
    puente = resultado["puente_desde_base_307"]
    b_val = puente["base_valorada"]["eur_ano"]
    b_307 = puente["base_con_307_hito_1"]["eur_ano"]
    cierre = puente["cierre_cov4_base"]["eur_ano"]

    for col in COLUMNAS:
        if (
            _r2(b_val[col] + puente["pasos_puente"]["1_hito1_307_preformas"]["eur_ano"][col])
            != b_307[col]
        ):
            raise ValueError(f"Puente 307 descuadrado en {col}")
        suma_cierre = _r2(
            b_307[col]
            + puente["pasos_puente"]["2_preformas_reserva_plazo"]["eur_ano"][col]
            + puente["pasos_puente"]["3_transformacion_adicional"]["eur_ano"][col]
            + puente["pasos_puente"]["4_refuerzo_mantenimiento_cov4"]["eur_ano"][col]
            + puente["pasos_puente"]["5_modificaciones_equipos_obra_cov4"]["eur_ano"][col]
        )
        if suma_cierre != cierre[col]:
            raise ValueError(f"Puente cierre descuadrado en {col}: {suma_cierre} != {cierre[col]}")

    for fila in resultado["tabla_comparativa_eur_pieza_buena"]:
        cols = fila["eur_ano"]
        if _r2(sum(cols[f] for f in FAMILIAS) + cols["comun_planta"]) != cols["total_planta"]:
            raise ValueError(f"Invarianza horizontal rota en {fila['id']}")
        for den in ("principal_300000", "informativo_esperadas_eta"):
            if (
                fila["eur_pieza_buena"][den]["comun_planta"] is not None
                or fila["eur_pieza_buena"][den]["total_planta"] is not None
            ):
                raise ValueError(f"Prorrateo indebido de común/total en {fila['id']}/{den}")

    ocupacion = resultado["ocupacion_laboral_medida"]
    total = ocupacion["total_directos"]
    nomina = total["nomina_proporcional_eur_ano"]
    if (
        _r2(sum(total["valoracion_eur_ano"].values())) != nomina
        or _r2(sum(g["nomina_proporcional_eur_ano"] for g in ocupacion["por_grupo"].values()))
        != nomina
    ):
        raise ValueError("La valoración de ocupación DES no cuadra con la nómina directa")


def calcular_modelo(e: dict) -> dict:
    """Ejecuta el cálculo completo para el cierre en plazo V300000."""
    comp = e["costes"]["comparativa_mant"]
    validacion = e["op"]["plazo_reparto"]
    sin_bajas = comp_mod.casos_sin_bajas(validacion)
    con_bajas = [c for c in validacion["casos"].values() if c["con_bajas"]]
    cupos_raw = comp["criterio"]["cupos_liberadas"]
    cupos_cierre = {
        "culata": int(cupos_raw["CUL"]),
        "tapa": int(cupos_raw["TAP"]),
        "ciguenal": int(cupos_raw["CIG"]),
    }

    buenas_contrato = int(e["costes"]["preformas"]["programa"]["piezas_buenas_anuales_por_familia"])
    eta = float(e["op"]["rendimiento"]["modelo_estadistico"]["calidad_estimada"])
    muestras_cig = int(
        e["costes"]["preformas"]["programa"]["muestras_destructivas_ciguenal_incluidas"]
    )
    ent_base = int(e["costes"]["preformas"]["programa"]["entradas_anuales_por_familia"])
    ent_cig_h1 = int(
        e["op"]["cierre_capacidad"]["balance_anual"]["por_familia"]["CIG"]["requerido"]["p_U"][
            "entradas"
        ]
    )
    cupos_base = {"culata": ent_base, "tapa": ent_base, "ciguenal": ent_base}
    cupos_h1 = {"culata": ent_base, "tapa": ent_base, "ciguenal": ent_cig_h1}
    buenas_esperadas_base = _buenas_esperadas(cupos_base, eta, muestras_cig)
    buenas_esperadas_h1 = _buenas_esperadas(cupos_h1, eta, muestras_cig)
    buenas_esperadas = _buenas_esperadas(cupos_cierre, eta, muestras_cig)

    pref_cierre = _calcular_preformas_cierre(e, cupos_cierre)
    ene_cierre = _calcular_energia_cierre(e, cupos_cierre)
    mem_cierre = _comprobar_membranas_sup03(e, cupos_cierre)
    claves = e["consolidado"]["claves_reparto_uso"]
    sust_cov4 = _calcular_sustituciones_cov4(e, claves)
    mods = _modificaciones_y_partidas_condicionadas(e, sin_bajas)

    cons_data = e["consolidado"]["consolidacion"]
    base_val = cons_data["base_valorada"]["fabricacion_en_planta_total"]["eur_ano"]
    min_val = cons_data["intervalo_min_max"]["min"]["fabricacion_en_planta_total"]["eur_ano"]
    max_val = cons_data["intervalo_min_max"]["max"]["fabricacion_en_planta_total"]["eur_ano"]

    cov4_inc = comp["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"]["costes"]
    cov3_vent_ext = comp["preventivo_externo"]["escenarios"]

    d_h1_cig = pref_cierre["por_familia"]["ciguenal"]["escenarios"]["base"]["delta_h1_307_eur_ano"]
    paso_h1 = {
        "culata": 0.0,
        "tapa": 0.0,
        "ciguenal": d_h1_cig,
        "comun_planta": 0.0,
        "total_planta": d_h1_cig,
    }
    base_307 = {c: _r2(float(base_val[c]) + paso_h1[c]) for c in COLUMNAS}

    paso_res_plazo = {
        **{
            f: pref_cierre["por_familia"][f]["escenarios"]["base"][
                "delta_reserva_plazo_sobre_h1_eur_ano"
            ]
            for f in FAMILIAS
        },
        "comun_planta": 0.0,
        "total_planta": pref_cierre["totales"]["base"]["delta_reserva_plazo"],
    }
    paso_trans = {
        **ene_cierre["delta_eur_ano"],
        "comun_planta": _r2(
            ene_cierre["delta_eur_ano"]["comun_planta"] + mem_cierre["delta_eur_ano"]
        ),
        "total_planta": _r2(
            ene_cierre["delta_eur_ano"]["total_planta"] + mem_cierre["delta_eur_ano"]
        ),
    }
    paso_cov4 = {
        "culata": 0.0,
        "tapa": 0.0,
        "ciguenal": 0.0,
        "comun_planta": float(cov4_inc["central"]["incremento_eur"]),
        "total_planta": float(cov4_inc["central"]["incremento_eur"]),
    }
    paso_mod = {
        "culata": 0.0,
        "tapa": 0.0,
        "ciguenal": 0.0,
        "comun_planta": 0.0,
        "total_planta": 0.0,
    }

    cierre_cov4_base = {
        c: _r2(base_307[c] + paso_res_plazo[c] + paso_trans[c] + paso_cov4[c] + paso_mod[c])
        for c in COLUMNAS
    }

    def construir_extremo(orig_eur: dict, esc_pref: str, cov4_delta: float) -> dict[str, float]:
        res = {
            f: _r2(
                float(orig_eur[f])
                + pref_cierre["por_familia"][f]["escenarios"][esc_pref][
                    "delta_total_sobre_303461_eur_ano"
                ]
                + paso_trans[f]
            )
            for f in FAMILIAS
        }
        res["comun_planta"] = _r2(float(orig_eur["comun_planta"]) + cov4_delta)
        res["total_planta"] = _r2(sum(res[f] for f in FAMILIAS) + res["comun_planta"])
        return res

    cierre_cov4_min = construir_extremo(min_val, "min", float(cov4_inc["minimo"]["incremento_eur"]))
    cierre_cov4_max = construir_extremo(max_val, "max", float(cov4_inc["maximo"]["incremento_eur"]))

    # Contraste cov3_vent: añade traslado externo (50 €/h en base/min, 75 €/h en max) a común de planta.
    delta_cov3_min = float(cov3_vent_ext["min"]["traslado_adicional_eur"])
    delta_cov3_max = float(cov3_vent_ext["max"]["traslado_adicional_eur"])
    delta_base_prev_75 = _r2(
        float(cov3_vent_ext["max"]["base_eur"]) - float(cov3_vent_ext["min"]["base_eur"])
    )
    cierre_cov3_vent_base = {
        **{f: cierre_cov4_base[f] for f in FAMILIAS},
        "comun_planta": _r2(float(base_val["comun_planta"]) + delta_cov3_min),
        "total_planta": _r2(
            sum(cierre_cov4_base[f] for f in FAMILIAS)
            + float(base_val["comun_planta"])
            + delta_cov3_min
        ),
    }
    cierre_cov3_vent_min = construir_extremo(min_val, "min", delta_cov3_min)
    cierre_cov3_vent_max = construir_extremo(max_val, "max", delta_cov3_max)
    cierre_cov3_vent_base_75 = {
        **{f: cierre_cov4_base[f] for f in FAMILIAS},
        "comun_planta": _r2(float(base_val["comun_planta"]) + delta_cov3_max),
        "total_planta": _r2(
            sum(cierre_cov4_base[f] for f in FAMILIAS)
            + float(base_val["comun_planta"])
            + delta_cov3_max
        ),
    }
    cierre_cov3_vent_base_75_homogeneo = {
        **{f: cierre_cov4_base[f] for f in FAMILIAS},
        "comun_planta": _r2(float(base_val["comun_planta"]) + delta_cov3_max + delta_base_prev_75),
        "total_planta": _r2(
            sum(cierre_cov4_base[f] for f in FAMILIAS)
            + float(base_val["comun_planta"])
            + delta_cov3_max
            + delta_base_prev_75
        ),
    }

    alt_cov4 = comp["alternativas"]["cov4"]
    alt_cov3_vent = comp["alternativas"]["cov3_vent"]
    caso_fallo_cov3 = next(s for s in alt_cov3_vent["simulaciones"] if not s["cumple"])
    cadencia = float(comp["criterio"]["cadencia_pz_h"])
    pers_base = int(
        comp["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"]["personas_base"]
    )
    pers_cov4 = int(
        comp["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"]["personas_cov4"]
    )
    tarifa_min = float(cov3_vent_ext["min"]["tarifa_eur_h"])
    tarifa_max = float(cov3_vent_ext["max"]["tarifa_eur_h"])
    cumple_cov4 = alt_cov4["cumplen"] == alt_cov4["total_casos"]
    cumple_cov3_vent = alt_cov3_vent["cumplen"] == alt_cov3_vent["total_casos"]

    tabla_comparativa = [
        _fila_cierre(
            "cierre_cov4_base",
            f"Cierre en plazo cov4 base ({cadencia:.1f} pz/h, a = 0 %, {pers_cov4} pers.)",
            cierre_cov4_base,
            buenas_contrato,
            buenas_esperadas,
            extra={
                "cumple_plazo": cumple_cov4,
                "casos_cumplen": f"{alt_cov4['cumplen']}/{alt_cov4['total_casos']}",
                "peor_margen_h": round(float(alt_cov4["peor_margen_h"]), 2),
                "intervalo_min_max": {
                    "min": _fila_cierre(
                        "cierre_cov4_min",
                        "Cierre cov4 extremo mínimo",
                        cierre_cov4_min,
                        buenas_contrato,
                        buenas_esperadas,
                    ),
                    "max": _fila_cierre(
                        "cierre_cov4_max",
                        "Cierre cov4 extremo máximo",
                        cierre_cov4_max,
                        buenas_contrato,
                        buenas_esperadas,
                    ),
                },
            },
        ),
        _fila_cierre(
            "cierre_cov3_vent_contraste",
            f"Contraste económico cov3_vent (traslado L-V externo {tarifa_min:.0f} €/h, {pers_base} pers.)",
            cierre_cov3_vent_base,
            buenas_contrato,
            buenas_esperadas,
            extra={
                "cumple_plazo": None,
                "cadencia_antecedente_pz_h": alt_cov3_vent["cadencia_pz_h"],
                "cumple_plazo_antecedente": cumple_cov3_vent,
                "casos_cumplen": f"{alt_cov3_vent['cumplen']}/{alt_cov3_vent['total_casos']}",
                "peor_margen_h": round(float(alt_cov3_vent["peor_margen_h"]), 2),
                "deficit_100pct_mecanico_piezas": caso_fallo_cov3["piezas_sin_liberar"],
                "contraste_tarifa_75_eur_h_solo_traslado_sobre_base": cierre_cov3_vent_base_75,
                "contraste_tarifa_75_eur_h_bloque_completo_sobre_base": cierre_cov3_vent_base_75_homogeneo,
                "delta_vs_cov4_base_50_eur_h": _r2(
                    cierre_cov3_vent_base["total_planta"] - cierre_cov4_base["total_planta"]
                ),
                "delta_vs_cov4_base_75_eur_h_solo_traslado": _r2(
                    cierre_cov3_vent_base_75["total_planta"] - cierre_cov4_base["total_planta"]
                ),
                "delta_vs_cov4_base_75_eur_h_bloque_completo": _r2(
                    cierre_cov3_vent_base_75_homogeneo["total_planta"]
                    - cierre_cov4_base["total_planta"]
                ),
                "nota_contraste": (
                    "La evidencia de plazo corresponde al reparto anterior. Con el 100 % de averías mecánicas "
                    "quedaron piezas sin liberar. El coste del traslado se valora con la nómina actual."
                ),
                "intervalo_min_max": {
                    "min": _fila_cierre(
                        "cierre_cov3_vent_min",
                        f"Contraste cov3_vent mínimo ({tarifa_min:.0f} €/h)",
                        cierre_cov3_vent_min,
                        buenas_contrato,
                        buenas_esperadas,
                    ),
                    "max": _fila_cierre(
                        "cierre_cov3_vent_max",
                        f"Contraste cov3_vent máximo ({tarifa_max:.0f} €/h)",
                        cierre_cov3_vent_max,
                        buenas_contrato,
                        buenas_esperadas,
                    ),
                },
            },
        ),
    ]

    for clave in cuad_mod.ESCENARIOS_AUSENCIA:
        s = sust_cov4[clave]
        d_aus = s["delta_sobre_cov4_a0_eur_ano_central"]
        tot_aus = {c: _r2(cierre_cov4_base[c] + d_aus[c]) for c in COLUMNAS}
        tabla_comparativa.append(
            _fila_cierre(
                f"cierre_cov4_{clave}",
                f"Sustituciones cov4 ({s['ausencia'] * 100:.2f} %, {s['personas_cov4']} pers.)",
                tot_aus,
                buenas_contrato,
                buenas_esperadas,
                extra={
                    "cumple_plazo": None,
                    "condicionado_a_cobertura_efectiva_cov4": True,
                    "personas_nomina": s["personas_cov4"],
                    "delta_vs_cierre_cov4_base_eur_ano": d_aus["total_planta"],
                },
            )
        )

    bv_capas = e["consolidado"]["consolidacion"]["base_valorada"]
    cap1_cierre = {
        **{
            f: pref_cierre["por_familia"][f]["escenarios"]["base"]["eur_ano_cierre_plazo"]
            for f in FAMILIAS
        },
        "comun_planta": 0.0,
        "total_planta": pref_cierre["totales"]["base"]["eur_ano_cierre"],
    }
    cap2_cierre = {c: _r2(cierre_cov4_base[c] - cap1_cierre[c]) for c in COLUMNAS}

    puente = {
        "base_valorada": _fila_cierre(
            "base_valorada",
            f"Base consolidada ({cupos_base['culata']} / {cupos_base['tapa']} / {cupos_base['ciguenal']})",
            base_val,
            buenas_contrato,
            buenas_esperadas_base,
        ),
        "base_con_307_hito_1": _fila_cierre(
            "base_con_307_hito_1",
            f"Base con +{ent_cig_h1 - ent_base} preformas Hito 1 ({cupos_h1['culata']} / {cupos_h1['tapa']} / {cupos_h1['ciguenal']})",
            base_307,
            buenas_contrato,
            buenas_esperadas_h1,
        ),
        "pasos_puente": {
            "1_hito1_307_preformas": {
                "eur_ano": paso_h1,
                "intervalo_eur_ano": {
                    "min": pref_cierre["totales"]["min"]["delta_h1"],
                    "max": pref_cierre["totales"]["max"]["delta_h1"],
                },
            },
            "2_preformas_reserva_plazo": {
                "eur_ano": paso_res_plazo,
                "intervalo_eur_ano": {
                    "min": pref_cierre["totales"]["min"]["delta_reserva_plazo"],
                    "max": pref_cierre["totales"]["max"]["delta_reserva_plazo"],
                },
                "detalle_por_familia": pref_cierre,
            },
            "3_transformacion_adicional": {
                "eur_ano": paso_trans,
                "energia_bloque_3": ene_cierre,
                "membranas_sup03_bloque_4_4": mem_cierre,
                "otras_partidas_discretas": "Sin variación de escalón modelada en maquinaria, plantilla directa ni baños de taladrina/lavado.",
            },
            "4_refuerzo_mantenimiento_cov4": {
                "eur_ano": paso_cov4,
                "intervalo_eur_ano": {
                    "min": float(cov4_inc["minimo"]["incremento_eur"]),
                    "max": float(cov4_inc["maximo"]["incremento_eur"]),
                },
                "personas_adicionales": int(
                    comp["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"][
                        "incremento_personas"
                    ]
                ),
            },
            "5_modificaciones_equipos_obra_cov4": {
                "eur_ano": paso_mod,
                "detalle": mods["atribuible_a_cov4_en_base"],
            },
        },
        "cierre_cov4_base": _fila_cierre(
            "cierre_cov4_base",
            f"Cierre en plazo cov4 base ({cupos_cierre['culata']} / {cupos_cierre['tapa']} / {cupos_cierre['ciguenal']})",
            cierre_cov4_base,
            buenas_contrato,
            buenas_esperadas,
        ),
        "capas_cierre_cov4_base": {
            "capa_1_preformas": cap1_cierre,
            "capa_2_transformacion": cap2_cierre,
            "delta_transformacion_sobre_base_valorada": _r2(
                cap2_cierre["total_planta"]
                - float(bv_capas["capa_2_transformacion_total"]["eur_ano"]["total_planta"])
            ),
        },
        "cierre_cov4_intervalo": {"min": cierre_cov4_min, "max": cierre_cov4_max},
    }

    resultado = {
        "escenario": "V300000",
        "criterio_entrega": {
            "cadencia_pz_h": cadencia,
            "mantenimiento_adoptado": "cov4",
            "horas_limite": comp["criterio"]["horas_limite"],
            "cupos_entradas_corte_anual": cupos_cierre,
            "buenas_contrato_por_familia": buenas_contrato,
            "buenas_esperadas_eta_por_familia": buenas_esperadas,
            "rendimiento_eta": eta,
            "muestras_destructivas_ciguenal": muestras_cig,
            "contraste_con_bajas": {
                "escenario": validacion["escenario_bajas"],
                "casos": len(con_bajas),
                "cumplen_plazo": sum(c["cumple"] for c in con_bajas),
                "peor_margen_h": round(min(c["margen_h"] for c in con_bajas), 2),
                "caben_alm_ent": sum(c["cabe_culata_alm_ent"] for c in con_bajas),
                "pico_espera_alm_ent_piezas": max(c["espera_alm_ent_max"] for c in con_bajas),
                "margen_neto_alm_ent_piezas": validacion["alm_ent"]["neto_piezas"],
            },
        },
        "puente_desde_base_307": puente,
        "sustituciones_ausencias_cov4": sust_cov4,
        "modificaciones_y_condicionadas": mods,
        "conciliaciones": _conciliaciones(
            e, cupos_cierre, ene_cierre, mem_cierre, pref_cierre, cierre_cov4_base["total_planta"]
        ),
        "tabla_comparativa_eur_pieza_buena": tabla_comparativa,
        "ocupacion_laboral_medida": _ocupacion_laboral_medida(e, sin_bajas),
    }
    verificar_invarianzas(resultado)
    return resultado


def main() -> None:
    """Calcula y publica en SQLite los costes del cierre en plazo y sus conciliaciones."""
    resultado = calcular_modelo(leer_entradas())
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
