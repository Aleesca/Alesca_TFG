"""Consolida los costes anuales de fabricación (V300000), la subactividad y las incertidumbres críticas."""

import math

import almacen_datos as datos
import distribucion_elegida
from calcular_costes_laboral import J_2026
from calcular_costes_maquinaria_cnc import LIS_COEF_MAX, _amort
from calcular_costes_maquinaria_especial import INR_EUR
from calcular_costes_preformas import estimar as estimar_preforma
from reparto import DOTACION, REC_POR_ROL

ROOT = datos.ROOT
CARPETA_COSTES = ROOT / "data/costes/resultados"
CARPETA_FAB = ROOT / "data/fabricacion/resultados"
DESTINO = CARPETA_COSTES / "costes-consolidados-v300000.json"

COLUMNAS = ("culata", "tapa", "ciguenal", "comun_planta", "total_planta")
FAMILIAS = ("culata", "tapa", "ciguenal")

# Referencia condicional de microacabado OP-95 (sin activar en parque base; ver docs/costes-fabricacion.md).
OP95_CONDICIONAL_INR = 8.07e6


def _r2(valor: float) -> float:
    """Redondea a céntimos de euro."""
    return round(float(valor), 2)


def _repartir_exacto(
    total_eur: float, pesos_eur: dict[str, float]
) -> tuple[dict[str, float], float]:
    """Reparte un importe total al céntimo por resto mayor (Hare-Niemeyer) y devuelve el residuo ingenuo."""
    total_c = round(total_eur * 100)
    suelos = {k: math.floor(v * 100 + 1e-9) for k, v in pesos_eur.items()}
    restos = {k: (v * 100) - suelos[k] for k, v in pesos_eur.items()}
    faltan = total_c - sum(suelos.values())
    if faltan < 0:
        raise ValueError(f"Suma de suelos superior al total: {total_eur}")
    for k in sorted(pesos_eur, key=lambda clave: (-restos[clave], clave))[:faltan]:
        suelos[k] += 1
    reparto = {k: round(suelos[k] / 100, 2) for k in pesos_eur}
    ingenuo = sum(_r2(v) for v in pesos_eur.values())
    residuo = _r2(total_eur - ingenuo)
    return reparto, residuo


def _construir_fila(
    identificador: str,
    etiqueta: str,
    eur_ano: dict[str, float],
    buenas: int,
    *,
    nota: str | None = None,
    detalle: dict | None = None,
) -> dict:
    """Construye una fila normalizada con €/año y €/pieza buena solo para familias atribuibles."""
    cols = {c: _r2(eur_ano.get(c, 0.0)) for c in (*FAMILIAS, "comun_planta")}
    total = _r2(eur_ano["total_planta"]) if "total_planta" in eur_ano else _r2(sum(cols.values()))
    suma_cols = _r2(sum(cols.values()))
    if abs(suma_cols - total) > 1e-9:
        raise ValueError(f"Invarianza horizontal rota en {identificador}: {suma_cols} != {total}")
    cols["total_planta"] = total
    unitarios = {
        **{f: _r2(cols[f] / buenas) for f in FAMILIAS},
        "comun_planta": None,
        "total_planta": None,
    }
    fila = {
        "id": identificador,
        "etiqueta": etiqueta,
        "eur_ano": cols,
        "eur_pieza_buena": unitarios,
    }
    if nota is not None:
        fila["nota"] = nota
    if detalle is not None:
        fila["detalle"] = detalle
    return fila


def _sumar_filas(identificador: str, etiqueta: str, filas: list[dict], buenas: int) -> dict:
    """Agrega filas verticalmente y valida la invarianza horizontal y vertical."""
    totales = {c: _r2(sum(f["eur_ano"][c] for f in filas)) for c in COLUMNAS}
    suma_h = _r2(sum(totales[c] for c in (*FAMILIAS, "comun_planta")))
    if abs(suma_h - totales["total_planta"]) > 1e-9:
        raise ValueError(
            f"Invarianza en agregado {identificador}: {suma_h} != {totales['total_planta']}"
        )
    return _construir_fila(identificador, etiqueta, totales, buenas)


def leer_entradas() -> dict:
    """Carga exclusivamente desde SQLite los 8 resultados de costes y los registros operativos."""
    costes_nombres = {
        "preformas": "costes-preformas-v300000.json",
        "laboral": "costes-laboral-v300000.json",
        "energia": "costes-energia-v300000.json",
        "censo_cnc": "censo-electrico-v300000.json",
        "emplazamiento": "costes-emplazamiento-nave-v300000.json",
        "cnc": "costes-maquinaria-cnc-v300000.json",
        "especial": "costes-maquinaria-especial-v300000.json",
        "manutencion": "costes-estanterias-manutencion-v300000.json",
        "mantenimiento": "costes-mantenimiento-v300000.json",
    }
    operativos_nombres = {
        "cobertura": CARPETA_FAB / "cobertura-turno.json",
        "cuadrante": CARPETA_FAB / "cuadrante-anual.json",
        "recuento": CARPETA_FAB / "recuento-puestos.json",
        "balance_tapa": CARPETA_FAB / "balance-tapa.json",
        "ruta_ciguenal": CARPETA_FAB / "ruta-tiempos-ciguenal.json",
        "tiempos_culata": ROOT / "data/fabricacion/tiempos-ruta-estudio.json",
        "dimensionado": CARPETA_FAB / "dimensionado-plantilla.json",
        "metodo_sup03": CARPETA_FAB / "metodo-humano-sup03.json",
        "intralogistica": CARPETA_FAB / "intralogistica-automatizada.json",
        "disponibilidad_larga": CARPETA_FAB / "contraste-disponibilidad-estocastica-largo.json",
        "rendimiento": ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json",
        "cierre_capacidad": CARPETA_FAB / "cierre-capacidad.json",
    }
    return {
        "costes": {k: datos.load(CARPETA_COSTES / v) for k, v in costes_nombres.items()},
        "op": {k: datos.load(v) for k, v in operativos_nombres.items()},
    }


def _claves_reparto_uso(e: dict) -> dict:
    """Deriva y valida las claves de reparto por uso desde los registros operativos y censos."""
    rec_com = e["op"]["balance_tapa"]["escenarios"][0]["recepcion_comun"]
    cul_r = float(rec_com["carga_anterior_s_pieza_familia"])
    tot_r = float(rec_com["carga_con_tapa_s_por_juego_de_familias"])
    tap_r = round(tot_r - cul_r, 6)
    cul_r_ruta = next(
        o["residencia_s_pieza"] + o["preparacion_amortizada_s_pieza"]
        for o in e["op"]["tiempos_culata"]["operaciones"]
        if o["id"] == "CUL-R"
    )
    if abs(cul_r_ruta - cul_r) > 1e-6:
        raise ValueError(
            f"CUL-R difiere entre balance-tapa ({cul_r}) y tiempos-ruta ({cul_r_ruta})"
        )

    cnc_r = e["costes"]["cnc"]["parametros_internos_nivel_1"]["recuento_puestos"]
    n_4e = cnc_r["cul_01_a"] + cnc_r["cul_01_cierres"]
    n_12k = cnc_r["cul_01_bruto"] + cnc_r["tap_01"]
    n_cnc = cnc_r["total_maquinas_compradas_4_2a"]

    plan = e["op"]["cobertura"]["mantenimiento"]["plan_preventivo_estimado"]
    familias_plan = {f["familia"]: f for f in plan["familias"]}
    h_cnc_al_u = familias_plan["CNC Aluminio (CUL-01, TAP-01)"][
        "horas_fuera_turno_por_unidad_anuales"
    ]
    h_lav_u = familias_plan["Lavadoras acuosas (CUL-03, TAP-03, OP-120)"][
        "horas_fuera_turno_por_unidad_anuales"
    ]
    h_agv_u = familias_plan["AGV/AMR intralogística 5N y taller"][
        "horas_fuera_turno_por_unidad_anuales"
    ]
    h_res_u = familias_plan["Equipos tripulados residuales"]["horas_fuera_turno_por_unidad_anuales"]

    esp_parque = e["costes"]["especial"]["entradas"]["parque"]
    man_part = {p["id"]: p["cantidad"] for p in e["costes"]["manutencion"]["partidas"]}

    h_prev = {
        "culata": cnc_r["cul_01_total"] * h_cnc_al_u
        + esp_parque["CUL-03"] * h_lav_u
        + man_part["CUL01_CELDA"] * h_agv_u,
        "tapa": cnc_r["tap_01"] * h_cnc_al_u + esp_parque["TAP-03"] * h_lav_u,
        "ciguenal": (
            familias_plan["CNC y CBN Acero (OP-20..60/110, OP-90, OP-100)"][
                "horas_fuera_turno_anuales"
            ]
            + esp_parque["OP-120"] * h_lav_u
            + familias_plan["Inducción (OP-70, sin análisis térmico/TUS)"][
                "horas_fuera_turno_anuales"
            ]
            + familias_plan["Hornos de revenido (OP-80, sin TUS ni CFD)"][
                "horas_fuera_turno_anuales"
            ]
            + familias_plan["Equilibradoras y centradora (OP-15, OP-130, ISO 21940-21)"][
                "horas_fuera_turno_anuales"
            ]
            + (man_part["TALLER_FE_HORIZ"] + man_part["TERMICO_OP80"]) * h_agv_u
        ),
        "comun_planta": (
            (man_part["ALM_5N_RETRACTIL"] + man_part["TALLER_AL_HORIZ"]) * h_agv_u
            + man_part["tripulado_residual"] * h_res_u
        ),
    }
    if sum(h_prev.values()) != plan["horas_fuera_turno_anuales"]:
        raise ValueError("La suma de horas preventivas por familia difiere del plan fuera de turno")

    return {
        "rec_al": {
            "cul_r_s": cul_r,
            "tap_r_s": tap_r,
            "total_s": tot_r,
            "pct_cul": round(cul_r / tot_r * 100, 4),
            "pct_tap": round(tap_r / tot_r * 100, 4),
        },
        "cnc_42a": {
            "cuarto_eje_cul": n_4e,
            "husillo_12000_cul": cnc_r["cul_01_bruto"],
            "husillo_12000_tap": cnc_r["tap_01"],
            "husillo_12000_total": n_12k,
            "montaje_cul": cnc_r["cul_01_total"],
            "montaje_tap": cnc_r["tap_01"],
            "montaje_cig": cnc_r["op_20_1_activa"] + cnc_r["op_20_res_reserva"],
            "montaje_total": n_cnc,
        },
        "mantenimiento_44": {
            "horas_preventivo_fuera_turno": h_prev,
            "vmc_cul": cnc_r["cul_01_total"],
            "vmc_tap": cnc_r["tap_01"],
            "tornos_cig": cnc_r["op_20_1_activa"] + esp_parque["OP-100"],
            "taladros_cig": esp_parque["OP-60/110"],
        },
    }


def _consolidar_preformas(e: dict, escenario: str, buenas: int) -> dict:
    """Coste de preformas por familia para min/base/max."""
    fams = e["costes"]["preformas"]["familias"]
    imp = {
        "culata": fams["culata"]["preforma_conformada"][escenario]["eur_ano"],
        "tapa": fams["tapa_culata"]["preforma_conformada"][escenario]["eur_ano"],
        "ciguenal": fams["ciguenal"]["preforma_conformada"][escenario]["eur_ano"],
        "comun_planta": 0.0,
    }
    imp["total_planta"] = _r2(sum(imp.values()))
    return _construir_fila("bloque_1_preformas", "1. Preformas / pieza bruta", imp, buenas)


def _consolidar_laboral(e: dict, escenario: str, claves: dict, buenas: int) -> dict:
    """Fila de mano de obra, con REC-AL repartido por su tiempo de uso (255,0 / 90,6 s)."""
    lab = e["costes"]["laboral"]
    datos_esc = lab["totales_base_a0"][escenario]
    imp, detalle = _repartir_laboral_por_uso(lab, datos_esc, claves["rec_al"])
    return _construir_fila(
        "bloque_2_laboral",
        "2. Laboral de fabricación",
        imp,
        buenas,
        detalle=detalle,
    )


def _repartir_laboral_por_uso(lab: dict, datos_esc: dict, rec_al: dict) -> tuple[dict, dict]:
    """Separa REC-AL por mayor resto en la nómina de aluminio y lo imputa por uso."""
    directos = datos_esc["directo_por_familia"]
    indirectos = datos_esc["indirecto_bolsa_planta"]["subtotal_indirecto_planta"]
    puestos = {f: directos[f]["puestos_turno"] - REC_POR_ROL for f in ("culata", "tapa")}
    puestos["rec_al"] = DOTACION["recepcion_comun"]
    nomina_al = sum(directos[f]["p_nomina"] for f in ("culata", "tapa"))
    cuotas = {f: nomina_al * n / sum(puestos.values()) for f, n in puestos.items()}
    nomina = {f: math.floor(n) for f, n in cuotas.items()}
    faltan = nomina_al - sum(nomina.values())
    restos = sorted(cuotas, key=lambda f: (cuotas[f] - nomina[f], f), reverse=True)
    for f in restos[:faltan]:
        nomina[f] += 1

    grupo = directos["culata"]["grupo"]
    unitario = lab["coste_unitario_por_grupo_2026"][grupo]["coste_empresa_anual"]
    coste_rec = _r2(nomina["rec_al"] * unitario)
    reparto_rec, residuo = _repartir_exacto(
        coste_rec,
        {
            "culata": coste_rec * rec_al["cul_r_s"] / rec_al["total_s"],
            "tapa": coste_rec * rec_al["tap_r_s"] / rec_al["total_s"],
        },
    )
    imp = {
        **{f: _r2(nomina[f] * unitario + reparto_rec[f]) for f in ("culata", "tapa")},
        "ciguenal": directos["ciguenal"]["coste_anual_eur"],
        "comun_planta": indirectos["coste_anual_eur"],
        "total_planta": datos_esc["total_planta"]["coste_anual_eur"],
    }
    if (
        _r2(sum(imp[f] for f in FAMILIAS))
        != datos_esc["subtotal_directo_planta"]["coste_anual_eur"]
    ):
        raise ValueError("El reparto por uso de REC-AL rompe la invarianza del laboral directo")
    return imp, {
        "rec_al_puestos_turno": puestos["rec_al"],
        "rec_al_p_nom": nomina["rec_al"],
        "rec_al_eur_ano": coste_rec,
        "rec_al_reparto_eur": reparto_rec,
        "residuo_redondeo_eur": residuo,
        "indirecto_p_nom": indirectos["p_nomina"],
    }


def _consolidar_energia(e: dict, buenas: int) -> dict:
    """Asigna el consumo eléctrico cuantificado por máquina/proceso de origen."""
    ene = e["costes"]["energia"]
    tarifa = float(ene["total_alcance_cuantificado"]["tarifa_eur_kwh"])
    total = _r2(ene["total_alcance_cuantificado"]["coste_eur_ano"])
    cargas = {
        c["carga"]: float(c["consumo_kwh_ano"])
        for c in ene["grupos"]["maquinaria_especial_y_auxiliares"]["cargas_cuantificadas"]
    }
    reparto, residuo = _repartir_exacto(
        total,
        {
            "culata": cargas["CUL-03 secado"] * tarifa,
            "tapa": 0.0,
            "ciguenal": cargas["OP-80 calefacción"] * tarifa,
            "comun_planta": 0.0,
        },
    )
    return _construir_fila(
        "bloque_3_energia",
        "3. Energía (referencia parcial)",
        {**reparto, "total_planta": total},
        buenas,
        detalle={
            "residuo_redondeo_eur": residuo,
            "banda": ene["total_alcance_cuantificado"]["banda_consumo_parcial"],
        },
    )


def _consolidar_nave(e: dict, escenario: str, buenas: int) -> dict:
    """Mantiene suelo y nave completos en común de planta."""
    tot = float(
        e["costes"]["emplazamiento"]["totales_planta_base"][escenario]["amortizacion_anual_eur"][
            "total_planta"
        ]
    )
    return _construir_fila(
        "bloque_4_1_nave",
        "4.1. Suelo y nave",
        {"culata": 0.0, "tapa": 0.0, "ciguenal": 0.0, "comun_planta": tot, "total_planta": tot},
        buenas,
    )


def _consolidar_cnc(e: dict, modo: str, claves: dict, buenas: int) -> dict:
    """Asigna la maquinaria CNC en modo estricto (solo base) o con complementos (min/max)."""
    cnc = e["costes"]["cnc"]
    bf = cnc["totales_base"]["familias"]
    if modo == "estricto":
        imp = {
            "culata": bf["culata"]["amortizacion_anual_eur"],
            "tapa": bf["tapa"]["amortizacion_anual_eur"],
            "ciguenal": bf["ciguenal"]["amortizacion_anual_eur"],
            "comun_planta": 0.0,
            "total_planta": cnc["totales_base"]["total_bloque_4_2a"]["amortizacion_anual_eur"],
        }
        return _construir_fila("bloque_4_2a_cnc", "4.2a. Maquinaria CNC general", imp, buenas)

    comp = cnc["complementos_4_2a"]["partidas"]
    cl = claves["cnc_42a"]
    cap_12k = float(comp["configuracion_vmc"]["capex_eur"][modo])
    cap_inst = float(comp["instalacion"]["capex_eur"][modo])
    cap_cul = (
        bf["culata"]["capex_eur"]
        + comp["cuarto_eje"]["capex_eur"][modo]
        + comp["puente_cul_a"]["capex_eur"][modo]
        + comp["pluma_carga_cul_a"]["capex_eur"][modo]
        + _r2(cap_12k * cl["husillo_12000_cul"] / cl["husillo_12000_total"])
        + _r2(cap_inst * cl["montaje_cul"] / cl["montaje_total"])
    )
    cap_tap = (
        bf["tapa"]["capex_eur"]
        + _r2(cap_12k * cl["husillo_12000_tap"] / cl["husillo_12000_total"])
        + _r2(cap_inst * cl["montaje_tap"] / cl["montaje_total"])
    )
    cap_cig = (
        bf["ciguenal"]["capex_eur"]
        + comp["op20"]["capex_eur"][modo]
        + _r2(cap_inst * cl["montaje_cig"] / cl["montaje_total"])
    )
    total_target = float(cnc["complementos_4_2a"]["total_conciliado_amortizacion_anual_eur"][modo])
    amort = {
        "culata": _amort(cap_cul, LIS_COEF_MAX),
        "tapa": _amort(cap_tap, LIS_COEF_MAX),
        "ciguenal": _amort(cap_cig, LIS_COEF_MAX),
        "comun_planta": 0.0,
    }
    ajuste = _r2(total_target - sum(amort.values()))
    if abs(ajuste) > 0.02:
        raise ValueError(f"4.2a {modo} no concilia con total_conciliado_amortizacion_anual_eur")
    amort["culata"] = _r2(amort["culata"] + ajuste)  # céntimo de redondear por familia
    amort["total_planta"] = total_target
    return _construir_fila(
        "bloque_4_2a_cnc",
        "4.2a. Maquinaria CNC general",
        amort,
        buenas,
        detalle={
            "capex_por_familia_eur": {
                "culata": _r2(cap_cul),
                "tapa": _r2(cap_tap),
                "ciguenal": _r2(cap_cig),
            }
        },
    )


def _consolidar_maquinaria_especial(e: dict, modo: str, buenas: int) -> dict:
    """Asigna la maquinaria especial con integración por puesto, manteniendo 4 auxiliares y SUP-03 en común."""
    esp = e["costes"]["especial"]
    bf = esp["base"]["familias"]
    if modo == "estricto":
        imp = {
            "culata": bf["culata"]["amortizacion_anual_eur"],
            "tapa": bf["tapa"]["amortizacion_anual_eur"],
            "ciguenal": bf["ciguenal"]["amortizacion_anual_eur"],
            "comun_planta": bf["planta"]["amortizacion_anual_eur"],
            "total_planta": esp["base"]["total"]["amortizacion_anual_eur"],
        }
        return _construir_fila(
            "bloque_4_2b_especial", "4.2b. Maquinaria especial y auxiliares", imp, buenas
        )

    puesto_fam = {lin["id"]: lin["familia"] for lin in esp["base"]["lineas"]}
    caps = {
        "culata": float(bf["culata"]["capex_eur"]),
        "tapa": float(bf["tapa"]["capex_eur"]),
        "ciguenal": float(bf["ciguenal"]["capex_eur"]),
        "comun_planta": float(bf["planta"]["capex_eur"]) + float(esp["sup03"]["capex_eur"]),
    }
    for puesto, datos_p in esp["con_integracion"][modo]["puestos"].items():
        caps[puesto_fam[puesto]] += float(datos_p["capex_eur"])
    total_target = float(esp["con_integracion"][modo]["amortizacion_anual_eur"])
    amort = {k: _amort(v, LIS_COEF_MAX) for k, v in caps.items()}
    if abs(_r2(sum(amort.values())) - total_target) > 1e-9:
        raise ValueError(f"4.2b {modo} no concilia con con_integracion.amortizacion_anual_eur")
    amort["total_planta"] = total_target
    return _construir_fila(
        "bloque_4_2b_especial",
        "4.2b. Maquinaria especial y auxiliares",
        amort,
        buenas,
        detalle={"capex_por_familia_eur": {k: _r2(v) for k, v in caps.items()}},
    )


def _consolidar_manutencion(e: dict, modo: str, buenas: int) -> dict:
    """Asigna manutención dedicada (CUL01_CELDA → CUL; TALLER_FE_HORIZ + TERMICO_OP80 → CIG) con su licencia."""
    man = e["costes"]["manutencion"]
    part = {p["id"]: p for p in man["partidas"]}
    coef = float(man["coeficiente_amortizacion"]["valor"])
    lic_veh = _r2(float(man["licencia_eur_ano"]) / int(man["vehiculos_con_tarifa"]))
    clave_imp = "importe_eur" if modo == "lectura" else f"importe_{modo}_eur"

    cul = _r2(part["CUL01_CELDA"][clave_imp] * coef + part["CUL01_CELDA"]["cantidad"] * lic_veh)
    cig = _r2(
        (part["TALLER_FE_HORIZ"][clave_imp] + part["TERMICO_OP80"][clave_imp]) * coef
        + (part["TALLER_FE_HORIZ"]["cantidad"] + part["TERMICO_OP80"]["cantidad"]) * lic_veh
    )
    com_cap = sum(
        part[k][clave_imp]
        for k in (
            "estanterias_alm_ent",
            "estanterias_alm_pt",
            "ALM_5N_RETRACTIL",
            "TALLER_AL_HORIZ",
            "tripulado_residual",
        )
    )
    com = _r2(
        com_cap * coef
        + (part["ALM_5N_RETRACTIL"]["cantidad"] + part["TALLER_AL_HORIZ"]["cantidad"]) * lic_veh
    )

    cap_orig = float(man["capex_lectura_eur"] if modo == "lectura" else man[f"capex_{modo}_eur"])
    total_orig = _r2(cap_orig * coef + float(man["licencia_eur_ano"]))
    if abs(_r2(cul + cig + com) - total_orig) > 1e-9:
        raise ValueError(f"4.3 {modo} no concilia con CAPEX*coef + licencia")
    return _construir_fila(
        "bloque_4_3_manutencion",
        "4.3. Estanterías y manutención interna",
        {
            "culata": cul,
            "tapa": 0.0,
            "ciguenal": cig,
            "comun_planta": com,
            "total_planta": total_orig,
        },
        buenas,
        detalle={"licencia_por_vehiculo_eur_ano": lic_veh},
    )


def _consolidar_mantenimiento(e: dict, modo: str, claves: dict, buenas: int) -> dict:
    """Reparte el mantenimiento por máquina/hora censada y ajusta residuo al céntimo."""
    esc = e["costes"]["mantenimiento"]["escenarios"][modo]
    p = esc["partidas"]
    total = float(esc["eur_ano"])
    m = claves["mantenimiento_44"]
    h_prev = m["horas_preventivo_fuera_turno"]
    lineas = [
        (p["preventivo_externo"]["lineas"]["con_capex"]["eur_ano"], h_prev),
        (
            p["repuestos"]["lineas"]["kit_filtro_estandar"]["eur_ano"],
            {
                "culata": m["vmc_cul"],
                "tapa": m["vmc_tap"],
                "ciguenal": m["tornos_cig"] + m["taladros_cig"],
            },
        ),
        (p["repuestos"]["lineas"]["aceite_hrt450_l"]["eur_ano"], {"culata": 1.0}),
        (p["repuestos"]["lineas"]["rueda_contrapesada"]["eur_ano"], {"comun_planta": 1.0}),
        (
            p["repuestos"]["lineas"]["reconstruccion_husillo_vmc"]["eur_ano"],
            {"culata": m["vmc_cul"], "tapa": m["vmc_tap"]},
        ),
        (
            p["portaherramientas"]["lineas"]["bt40"]["eur_ano"],
            {"culata": m["vmc_cul"], "tapa": m["vmc_tap"], "ciguenal": m["taladros_cig"]},
        ),
        (p["portaherramientas"]["lineas"]["bot"]["eur_ano"], {"ciguenal": 1.0}),
        (
            p["taladrina"]["lineas"]["vmc_l"]["eur_ano"],
            {"culata": m["vmc_cul"], "tapa": m["vmc_tap"]},
        ),
        (p["taladrina"]["lineas"]["torno_l"]["eur_ano"], {"ciguenal": 1.0}),
        (p["taladrina"]["lineas"]["taladrado_l"]["eur_ano"], {"ciguenal": 1.0}),
        (p["lavado"]["lineas"]["CUL-03"]["eur_ano"], {"culata": 1.0}),
        (p["lavado"]["lineas"]["TAP-03"]["eur_ano"], {"tapa": 1.0}),
        (p["lavado"]["lineas"]["OP-120"]["eur_ano"], {"ciguenal": 1.0}),
        (p["membranas_sup03"]["lineas"]["pet_47_5um_Al"]["eur_ano"], {"comun_planta": 1.0}),
        (p["membranas_sup03"]["lineas"]["pet_47_5um_Fe"]["eur_ano"], {"ciguenal": 1.0}),
        (p["calibracion_externa"]["lineas"]["rugosimetro"]["eur_ano"], {"comun_planta": 1.0}),
    ]
    pesos = {c: 0.0 for c in (*FAMILIAS, "comun_planta")}
    for importe, w in lineas:
        suma_w = sum(w.values())
        for k, peso in w.items():
            pesos[k] += float(importe) * peso / suma_w
    reparto, residuo = _repartir_exacto(total, pesos)
    return _construir_fila(
        "bloque_4_4_mantenimiento",
        "4.4. Mantenimiento externo, repuestos y consumibles",
        {**reparto, "total_planta": total},
        buenas,
        detalle={"residuo_redondeo_eur": residuo, "horas_preventivo_comun": h_prev["comun_planta"]},
    )


def _construir_escenario_consolidado(
    e: dict,
    claves: dict,
    buenas: int,
    *,
    b1: str,
    b2: str,
    b41: str,
    b42a: str,
    b42b: str,
    b43: str,
    b44: str,
) -> dict:
    """Construye la tabla de dos capas (Preformas + Transformación = Fabricación) para un escenario."""
    preforma = _consolidar_preformas(e, b1, buenas)
    bloques_trans = [
        _consolidar_laboral(e, b2, claves, buenas),
        _consolidar_energia(e, buenas),
        _consolidar_nave(e, b41, buenas),
        _consolidar_cnc(e, b42a, claves, buenas),
        _consolidar_maquinaria_especial(e, b42b, buenas),
        _consolidar_manutencion(e, b43, buenas),
        _consolidar_mantenimiento(e, b44, claves, buenas),
    ]
    transformacion = _sumar_filas(
        "transformacion_planta", "Transformación en planta", bloques_trans, buenas
    )
    fabricacion = _sumar_filas(
        "fabricacion_planta", "Fabricación en planta", [preforma, transformacion], buenas
    )
    return {
        "capa_1_preformas": preforma,
        "capa_2_transformacion_bloques": bloques_trans,
        "capa_2_transformacion_total": transformacion,
        "fabricacion_en_planta_total": fabricacion,
    }


def _sensibilidad_sup03_horas(e: dict) -> dict:
    """Calcula la sensibilidad paramétrica de asignar SUP-03 (y auxiliares) por horas de laboratorio."""
    esp = e["costes"]["especial"]
    sup_eq = esp["sup03"]["equipos"]
    auds = e["op"]["metodo_sup03"]["laboratorio_sup03"]["auditorias"]
    mapa_fam = {"CUL": "culata", "TAP": "tapa", "CIG": "ciguenal"}

    def horas_equipo(equipos_filtro: tuple[str, ...]) -> dict[str, float]:
        h = {f: 0.0 for f in FAMILIAS}
        for a in auds:
            if a["equipo"] in equipos_filtro:
                h[mapa_fam[a["familia"]]] += float(a["carga_equipo_h_anuales"])
        return h

    cap_cmm = float(sup_eq["CMM"]["capex_eur"])
    cap_al = float(sup_eq["cabina_Al"]["capex_eur"])
    cap_fe = float(sup_eq["cabina_Fe"]["capex_eur"])
    cap_comp = sum(float(sup_eq[k]["capex_eur"]) for k in ("estufa", "balanza", "analisis_filtros"))
    amort_sup03 = float(esp["sup03"]["amortizacion_anual_eur"])

    h_cmm = horas_equipo(("CMM",))
    h_al = horas_equipo(("extraccion_ISO_16232_Al",))
    h_fe = horas_equipo(("extraccion_ISO_16232_Fe",))
    h_comp = {f: h_al[f] + h_fe[f] for f in FAMILIAS}

    pesos_amort = {f: 0.0 for f in FAMILIAS}
    for capex, hs in ((cap_cmm, h_cmm), (cap_al, h_al), (cap_fe, h_fe), (cap_comp, h_comp)):
        tot_h = sum(hs.values())
        for f in FAMILIAS:
            pesos_amort[f] += capex * float(LIS_COEF_MAX) * hs[f] / tot_h

    reparto_sup03, _ = _repartir_exacto(amort_sup03, pesos_amort)

    aux_lineas = {
        lin["id"]: float(lin["amortizacion_anual_eur"])
        for lin in esp["base"]["lineas"]
        if lin["familia"] == "planta"
    }
    h_rugo = horas_equipo(("rugosimetro",))
    tot_h_rugo = sum(h_rugo.values())
    pesos_rugo = {f: aux_lineas["rugosimetro"] * h / tot_h_rugo for f, h in h_rugo.items() if h > 0}
    reparto_rugo, _ = _repartir_exacto(aux_lineas["rugosimetro"], pesos_rugo)
    for f in FAMILIAS:
        reparto_rugo.setdefault(f, 0.0)
    metalografia_cig = _r2(aux_lineas["cortadora"] + aux_lineas["microscopio"])
    return {
        "nota": "Sensibilidad paramétrica informativa; en la consolidación base SUP-03 y los 4 auxiliares permanecen en común de planta.",
        "sup03_capex_eur": float(esp["sup03"]["capex_eur"]),
        "sup03_amortizacion_eur_ano": amort_sup03,
        "horas_referencia_h_ano": {"CMM": h_cmm, "cabina_Al": h_al, "cabina_Fe": h_fe},
        "reparto_sup03_eur_ano": reparto_sup03,
        "auxiliares_iniciales_orientativos_eur_ano": {
            "rugosimetro_por_horas": reparto_rugo,
            "metalografia_cortadora_microscopio_ciguenal": metalografia_cig,
            "presetter_comun_planta": aux_lineas["presetter"],
        },
    }


def _subactividad_maquinaria(
    e: dict,
    base_42a: dict,
    comp_min_42a: dict,
    comp_max_42a: dict,
    base_42b: dict,
    comp_min_42b: dict,
    comp_max_42b: dict,
) -> dict:
    """Descompone de forma aditiva exacta (sin solapes) la amortización de las 79 máquinas productivas."""
    rend = e["op"]["rendimiento"]["modelo_estadistico"]
    entradas = int(rend["entradas_planificadas_por_familia"])
    buenas = int(rend["buenas_por_familia"])
    rechazos = entradas - buenas
    rec = {p["recurso"]: p for p in e["op"]["recuento"]["puestos"]}
    cierre_r = {
        r["nombre"]: r for r in e["op"]["cierre_capacidad"]["capacidad_estatica"]["restricciones"]
    }
    h_ano_s = float(e["op"]["recuento"]["horas_nominales_comunes"]) * 3600.0
    a_vdi = float(e["op"]["recuento"]["disponibilidad_tecnica_maquina_vdi3423"])
    a_zf = float(e["op"]["recuento"]["disponibilidad_tecnica_maquina_zf"])

    cnc_base = e["costes"]["cnc"]["totales_base"]["familias"]
    n_op20_res = e["costes"]["cnc"]["parametros_internos_nivel_1"]["recuento_puestos"][
        "op_20_res_reserva"
    ]
    esp_base = {
        lin["id"]: float(lin["amortizacion_anual_eur"])
        for lin in e["costes"]["especial"]["base"]["lineas"]
    }

    def coste_especial_puesto(puesto_id: str, amort_bloque: dict) -> float:
        # Escala cada puesto de 4.2b con su integración específica desde el JSON de 4.2b.
        if amort_bloque is base_42b:
            return esp_base[puesto_id]
        modo = "min" if amort_bloque is comp_min_42b else "max"
        cap_base = next(
            lin["capex_eur"]
            for lin in e["costes"]["especial"]["base"]["lineas"]
            if lin["id"] == puesto_id
        )
        cap_int = e["costes"]["especial"]["con_integracion"][modo]["puestos"][puesto_id][
            "capex_eur"
        ]
        return _amort(cap_base + cap_int, LIS_COEF_MAX)

    def coste_cnc_puesto(puesto_id: str, amort_bloque: dict) -> float:
        fam = {"CUL-01": "culata", "TAP-01": "tapa", "OP-20": "ciguenal"}[puesto_id]
        return float(amort_bloque["eur_ano"][fam])

    ruta_p = {p["recurso"]: p for p in e["op"]["ruta_ciguenal"]["puestos_funcionales"]}
    estaciones_spec = [
        (
            "CUL-01",
            "culata",
            "4.2a",
            rec["centro_culata"]["unidades_validadas_des"],
            rec["centro_culata"]["unidades_techo_vdi3423_996"],
            rec["centro_culata"]["residencia_equivalente_s_pieza"],
            lambda blk: coste_cnc_puesto("CUL-01", blk),
        ),
        (
            "CUL-03",
            "culata",
            "4.2b",
            rec["lavadora_culata"]["unidades_validadas_des"],
            rec["lavadora_culata"]["unidades_techo_vdi3423_996"],
            rec["lavadora_culata"]["residencia_equivalente_s_pieza"],
            lambda blk: coste_especial_puesto("CUL-03", blk),
        ),
        (
            "TAP-01",
            "tapa",
            "4.2a",
            rec["centro_tapa"]["unidades_validadas_des"],
            rec["centro_tapa"]["unidades_techo_vdi3423_996"],
            rec["centro_tapa"]["residencia_equivalente_s_pieza"],
            lambda blk: coste_cnc_puesto("TAP-01", blk),
        ),
        (
            "TAP-03",
            "tapa",
            "4.2b",
            rec["lavadora_tapa"]["unidades_validadas_des"],
            rec["lavadora_tapa"]["unidades_techo_vdi3423_996"],
            rec["lavadora_tapa"]["residencia_equivalente_s_pieza"],
            lambda blk: coste_especial_puesto("TAP-03", blk),
        ),
        *[
            (
                pid,
                "ciguenal",
                "4.2a" if pid == "OP-20" else "4.2b",
                ruta_p[rec_id]["unidades_validadas_des"],
                ruta_p[rec_id]["unidades_techo_vdi3423_996"],
                cierre_r[rec_id]["carga_s_por_entrada"]["CIG"],
                (lambda blk, p=pid: coste_cnc_puesto(p, blk))
                if pid == "OP-20"
                else (lambda blk, p=pid: coste_especial_puesto(p, blk)),
            )
            for pid, rec_id in (
                ("OP-20", "torno_pistas_OP20"),
                ("OP-30-50", "turn_mill_OP30_40_50"),
                ("OP-60/110", "centro_taladrado_OP60_110"),
                ("OP-70", "celda_induccion_OP70"),
                ("OP-80", "horno_revenido_OP80"),
                ("OP-90", "rectificadora_cbn_OP90"),
                ("OP-100", "torno_extremos_OP100"),
                ("OP-120", "desbarbado_lavado_OP120"),
                ("OP-130", "equilibradora_OP130"),
            )
        ],
    ]

    claves_causas = (
        "util_piezas_buenas_eur_ano",
        "c1_rechazos_y_destructivas_eur_ano",
        "c2_averias_tecnicas_eur_ano",
        "c3_reserva_fisica_n_menos_1_eur_ano",
        "c4_holgura_ciclo_y_redondeo_eur_ano",
    )

    def evaluar_capa(blk_42a: dict, blk_42b: dict, disponib: float) -> dict:
        puestos_out = []
        por_familia = {
            f: {
                "unidades_activas": 0,
                "unidades_requeridas": 0,
                "unidades_reserva_n_menos_1": 0,
                "amortizacion_total_eur_ano": 0.0,
                **{k: 0.0 for k in claves_causas},
            }
            for f in FAMILIAS
        }
        for pid, fam, origen, n_act, n_vdi, t_s, fn_cost in estaciones_spec:
            # Con menos disponibilidad pueden hacer falta máquinas que en VDI son reserva.
            n_vdi = max(n_vdi, math.ceil(entradas * t_s / (h_ano_s * disponib)))
            if n_vdi > n_act:
                raise ValueError(f"Faltan máquinas en {pid} con A_T={disponib}")
            bloque = blk_42a if origen == "4.2a" else blk_42b
            coste = _r2(fn_cost(bloque))
            # OP-20-RES se compra pero no trabaja a la vez que OP-20-1.
            n_fis = n_act + (n_op20_res if pid == "OP-20" else 0)
            n_res = n_fis - n_vdi
            pesos = {
                "util_piezas_buenas_eur_ano": coste * (buenas * t_s) / (n_fis * h_ano_s),
                "c1_rechazos_y_destructivas_eur_ano": coste * (rechazos * t_s) / (n_fis * h_ano_s),
                "c2_averias_tecnicas_eur_ano": coste * (n_vdi * (1.0 - disponib)) / n_fis,
                "c3_reserva_fisica_n_menos_1_eur_ano": coste * n_res / n_fis,
                "c4_holgura_ciclo_y_redondeo_eur_ano": coste
                * (n_vdi * disponib - (entradas * t_s) / h_ano_s)
                / n_fis,
            }
            if pesos["c4_holgura_ciclo_y_redondeo_eur_ano"] < -1e-9:
                raise ValueError(f"Holgura negativa en {pid} con A_T={disponib}")
            # Fija útil y C1 independientemente de A_T; el redondeo se lleva a C2 y C4.
            util_r = _r2(pesos["util_piezas_buenas_eur_ano"])
            c1_r = _r2(pesos["c1_rechazos_y_destructivas_eur_ano"])
            c3_r = _r2(pesos["c3_reserva_fisica_n_menos_1_eur_ano"])
            saldo_c2_c4 = _r2(coste - util_r - c1_r - c3_r)
            c2_r = _r2(pesos["c2_averias_tecnicas_eur_ano"])
            c4_r = _r2(saldo_c2_c4 - c2_r)
            desglose = {
                "util_piezas_buenas_eur_ano": util_r,
                "c1_rechazos_y_destructivas_eur_ano": c1_r,
                "c2_averias_tecnicas_eur_ano": c2_r,
                "c3_reserva_fisica_n_menos_1_eur_ano": c3_r,
                "c4_holgura_ciclo_y_redondeo_eur_ano": c4_r,
            }
            subactividad = _r2(coste - desglose["util_piezas_buenas_eur_ano"])
            if abs(_r2(sum(desglose[k] for k in claves_causas[1:])) - subactividad) > 1e-9:
                raise ValueError(f"Subactividad inconsistente en {pid}")
            puestos_out.append(
                {
                    "puesto": pid,
                    "familia": fam,
                    "bloque": origen,
                    "unidades_activas": n_act,
                    "unidades_requeridas": n_vdi,
                    "unidades_reserva_n_menos_1": n_res,
                    "tiempo_ocupacion_s_entrada": t_s,
                    "amortizacion_total_eur_ano": coste,
                    **desglose,
                    "subactividad_total_eur_ano": subactividad,
                    "subactividad_pct": round(subactividad / coste * 100, 2),
                }
            )
            pf = por_familia[fam]
            pf["unidades_activas"] += n_act
            pf["unidades_requeridas"] += n_vdi
            pf["unidades_reserva_n_menos_1"] += n_res
            pf["amortizacion_total_eur_ano"] = _r2(pf["amortizacion_total_eur_ano"] + coste)
            for k in claves_causas:
                pf[k] = _r2(pf[k] + desglose[k])
        for pf in por_familia.values():
            pf["subactividad_total_eur_ano"] = _r2(
                pf["amortizacion_total_eur_ano"] - pf["util_piezas_buenas_eur_ano"]
            )
            pf["subactividad_pct"] = round(
                pf["subactividad_total_eur_ano"] / pf["amortizacion_total_eur_ano"] * 100, 2
            )
        total = {
            "unidades_activas": sum(pf["unidades_activas"] for pf in por_familia.values()),
            "unidades_requeridas": sum(pf["unidades_requeridas"] for pf in por_familia.values()),
            "unidades_reserva_n_menos_1": sum(
                pf["unidades_reserva_n_menos_1"] for pf in por_familia.values()
            ),
            "amortizacion_total_eur_ano": _r2(
                sum(pf["amortizacion_total_eur_ano"] for pf in por_familia.values())
            ),
            **{k: _r2(sum(pf[k] for pf in por_familia.values())) for k in claves_causas},
        }
        total["subactividad_total_eur_ano"] = _r2(
            total["amortizacion_total_eur_ano"] - total["util_piezas_buenas_eur_ano"]
        )
        total["subactividad_pct"] = round(
            total["subactividad_total_eur_ano"] / total["amortizacion_total_eur_ano"] * 100, 2
        )
        return {
            "disponibilidad_tecnica": disponib,
            "por_puesto": puestos_out,
            "por_familia": por_familia,
            "total_planta": total,
        }

    # Contraste estocástico largo (A996_base vs A980_ZF).
    largo = e["op"]["disponibilidad_larga"]["escenarios"]
    contraste_des = {}
    for esc in ("A996_base", "A980_ZF"):
        seg = largo[esc]["segundo_ciclo_9000_18000"]
        est = seg["estaciones"]
        disps = {
            k: round(v["disponibilidad_realizada_vdi3423"]["media"], 4)
            for k, v in est.items()
            if v["es_maquina"]
        }
        utils = {
            k: round(v["utilizacion_reloj"]["media"], 4) for k, v in est.items() if v["es_maquina"]
        }
        contraste_des[esc] = {
            "fallos_cohorte_9000_18000_media": round(seg["fallos"]["media"], 2),
            "reparacion_h_media": round(seg["reparacion_h"]["media"], 2),
            "espera_mantenimiento_h_media": round(seg["espera_mantenimiento_h"]["media"], 2),
            "caudal_ciguenal_pz_h_media": round(
                seg["por_familia"]["CIG"]["caudal_medio_pzh"]["media"], 4
            ),
            "disponibilidad_realizada_por_estacion": disps,
            "utilizacion_reloj_por_estacion": utils,
        }

    # Utilización flota AGV/AMR (4.3).
    intra = e["op"]["intralogistica"]
    man = e["costes"]["manutencion"]
    part_man = {p["id"]: p for p in man["partidas"]}
    lic_veh = _r2(float(man["licencia_eur_ano"]) / int(man["vehiculos_con_tarifa"]))
    subflotas_out = []
    reserva_capex = 0.0
    reserva_veh = 0
    for sf in intra["subflotas_agv_amr"]:
        p = part_man[sf["id"]]
        sb = int(sf["standby_fisico_n_mas_1"])
        reserva_veh += sb
        reserva_capex += sb * float(p["tarifa_eur"])
        des_sf = intra["verificacion_des"]["subflotas_3_turnos_720h"][sf["id"]][
            "nominal_con_carga_y_disponibilidad"
        ]
        subflotas_out.append(
            {
                "id": sf["id"],
                "activos_base": sf["activos_base"],
                "standby_n_mas_1": sb,
                "fisicos": sf["parque_fisico_total"],
                "viajes_anuales": sf["viajes_anuales"],
                "utilizacion_ciclo_sobre_activos_pct": sf["utilizacion_ciclo_sobre_activos_pct"],
                "utilizacion_des_efectiva_parque_pct": des_sf["utilizacion_efectiva_parque_pct"],
            }
        )
    reserva_amort = _r2(reserva_capex * float(man["coeficiente_amortizacion"]["valor"]))
    reserva_lic = _r2(reserva_veh * lic_veh)

    return {
        "alcance": f"80 máquinas (79 productivas y el torno de reserva OP-20-RES; 52 de 4.2a + 28 de 4.2b proceso); base {round(cnc_base['culata']['amortizacion_anual_eur'] + cnc_base['tapa']['amortizacion_anual_eur'] + cnc_base['ciguenal']['amortizacion_anual_eur'] + sum(esp_base[p[0]] for p in estaciones_spec if p[2] == '4.2b'), 2):.2f} €/año.",
        "base_estricto": {
            "vdi_3423_a996": evaluar_capa(base_42a, base_42b, a_vdi),
            "sensibilidad_zf_a980": evaluar_capa(base_42a, base_42b, a_zf),
        },
        "con_complementos_integracion_min": {
            "vdi_3423_a996": evaluar_capa(comp_min_42a, comp_min_42b, a_vdi),
            "sensibilidad_zf_a980": evaluar_capa(comp_min_42a, comp_min_42b, a_zf),
        },
        "con_complementos_integracion_max": {
            "vdi_3423_a996": evaluar_capa(comp_max_42a, comp_max_42b, a_vdi),
            "sensibilidad_zf_a980": evaluar_capa(comp_max_42a, comp_max_42b, a_zf),
        },
        "contraste_estocastico_paradas": contraste_des,
        "flota_agv_amr_4_3": {
            "activos_base": intra["resumen_parque_unico_3_turnos"]["agv_amr_activos_base"],
            "standby_fisico": reserva_veh,
            "fisicos_totales": intra["resumen_parque_unico_3_turnos"][
                "agv_amr_parque_fisico_total"
            ],
            "carga_equivalente_veh": intra["resumen_parque_unico_3_turnos"][
                "carga_total_ciclos_rjeb_eq"
            ],
            "utilizacion_media_sobre_activos_pct": intra["resumen_parque_unico_3_turnos"][
                "utilizacion_media_ciclo_sobre_activos_pct"
            ],
            "utilizacion_media_sobre_fisicos_pct": round(
                intra["resumen_parque_unico_3_turnos"]["carga_total_ciclos_rjeb_eq"]
                / intra["resumen_parque_unico_3_turnos"]["agv_amr_parque_fisico_total"]
                * 100,
                2,
            ),
            "coste_anual_reserva_n_mas_1_eur": {
                "capex_eur": _r2(reserva_capex),
                "amortizacion_eur_ano": reserva_amort,
                "licencia_ams_eur_ano": reserva_lic,
                "total_eur_ano": _r2(reserva_amort + reserva_lic),
            },
            "subflotas": subflotas_out,
        },
    }


def _subactividad_laboral(e: dict, b2_central: dict) -> dict:
    """Cuantifica el redondeo a nómina entera y la carga neta manual frente al contrato y al puesto abierto."""
    lab = e["costes"]["laboral"]
    bc = lab["totales_base_a0"]["central"]
    fte = lab["sensibilidades"]["5_fte_continuo_sin_redondeo"]["resultados"]["central"]
    redondeo_directo = _r2(bc["subtotal_directo_planta"]["coste_anual_eur"] - fte["directo_eur"])
    redondeo_total = _r2(bc["total_planta"]["coste_anual_eur"] - fte["coste_anual_eur"])

    dim = e["op"]["dimensionado"]
    cargas = {c["bloque"]: c for c in dim["cargas"]}
    mh = e["op"]["metodo_sup03"]
    ap_h = float(dim["programa"]["apertura_h_anuales"])
    entradas = int(dim["programa"]["entradas_por_familia"])
    buenas = int(dim["programa"]["buenas_por_familia"])
    frac_rech = (entradas - buenas) / entradas

    h_neta_sin_prep = _r2(
        cargas["culata"]["sin_suplemento"]["carga_h_anuales"]
        + cargas["tapa_E1"]["sin_suplemento"]["carga_h_anuales"]
        + cargas["ciguenal"]["sin_suplemento"]["carga_h_anuales"]
    )
    reglajes_h = {
        "culata": round(
            mh["reglajes_familias"]["resumen_por_familia"]["CUL"]["amortizado_humano_s_pieza"]
            * entradas
            / 3600.0,
            2,
        ),
        "tapa": round(
            mh["reglajes_familias"]["resumen_por_familia"]["TAP"]["amortizado_humano_s_pieza"]
            * entradas
            / 3600.0,
            2,
        ),
        "ciguenal": round(
            mh["reglajes_familias"]["resumen_por_familia"]["CIG"]["amortizado_humano_s_pieza"]
            * entradas
            / 3600.0,
            2,
        ),
    }
    h_neta_con_prep = _r2(h_neta_sin_prep + sum(reglajes_h.values()))
    p_dir_nom = int(bc["subtotal_directo_planta"]["p_nomina"])
    p_dir_turnos = int(bc["subtotal_directo_planta"]["puestos_turno"])
    h_contrato_dir = _r2(p_dir_nom * J_2026)
    h_puesto_abierto_dir = _r2(p_dir_turnos * ap_h)

    dir_eur = float(bc["subtotal_directo_planta"]["coste_anual_eur"])
    rechazo_dir_eur = {f: _r2(b2_central["eur_ano"][f] * frac_rech) for f in FAMILIAS}
    rechazo_dir_eur["total_directo"] = _r2(sum(rechazo_dir_eur.values()))

    reglas_t = e["op"]["cobertura"]["reglas_turno"]
    # Valoración económica de la brecha entre horas de puesto abierto y carga neta manual con preparaciones.
    hueco_h = _r2(h_puesto_abierto_dir - h_neta_con_prep)
    hueco_eur = _r2(dir_eur * (hueco_h / h_puesto_abierto_dir))
    turno_min = float(reglas_t["duracion_turno_h"]) * 60.0
    pausa_frac = float(reglas_t["pausa_reglamentaria_min"]) / turno_min
    roles = e["op"]["cuadrante"]["escenarios"]["base_sin_ausencias"]["roles"]
    directos = lab["parametros_internos_nivel_1"]["puestos_turno"]["directos"]
    relevo_h = sum(roles[rol]["horas_relevo_presencial"] for rol in directos)
    relevo_frac = relevo_h / h_contrato_dir
    pausas_eur = _r2(dir_eur * pausa_frac)
    relevo_eur = _r2(dir_eur * relevo_frac)
    resto_espera_sinc_eur = _r2(hueco_eur - pausas_eur)
    muestras_dest = int(
        e["op"]["cierre_capacidad"]["balance_anual"]["por_familia"]["CIG"]["muestras_destructivas"]
    )

    return {
        "puestos_turno_directos": p_dir_turnos,
        "p_nom_directos": p_dir_nom,
        "p_equivalente_directos": bc["subtotal_directo_planta"]["p_equivalente"],
        "coste_redondeo_nomina_directos_eur_ano": redondeo_directo,
        "coste_redondeo_nomina_plantilla_total_eur_ano": redondeo_total,
        "horas_anuales": {
            "contrato_p_nom": h_contrato_dir,
            "puesto_abierto_turnos": h_puesto_abierto_dir,
            "carga_neta_manual_sin_preparaciones": h_neta_sin_prep,
            "preparaciones_humanas_anuales": _r2(sum(reglajes_h.values())),
            "carga_neta_manual_con_preparaciones": h_neta_con_prep,
            "brecha_puesto_abierto_menos_carga_neta_h": hueco_h,
            "por_familia_sin_preparaciones": {
                "culata": _r2(cargas["culata"]["sin_suplemento"]["carga_h_anuales"]),
                "tapa": _r2(cargas["tapa_E1"]["sin_suplemento"]["carga_h_anuales"]),
                "ciguenal": _r2(cargas["ciguenal"]["sin_suplemento"]["carga_h_anuales"]),
            },
            "ocupacion_neta_sin_prep_sobre_puesto_pct": round(
                h_neta_sin_prep / h_puesto_abierto_dir * 100, 2
            ),
            "ocupacion_neta_con_prep_sobre_puesto_pct": round(
                h_neta_con_prep / h_puesto_abierto_dir * 100, 2
            ),
            "ocupacion_neta_con_prep_sobre_contrato_pct": round(
                h_neta_con_prep / h_contrato_dir * 100, 2
            ),
        },
        "valoracion_brecha_laboral_directa": {
            "brecha_total_pct_puesto_abierto": round(hueco_h / h_puesto_abierto_dir * 100, 2),
            "brecha_total_eur_ano": hueco_eur,
            "pausas_reglamentarias_eur_ano": pausas_eur,
            "pausas_pct": round(pausa_frac * 100, 2),
            "espera_sincronizacion_y_desplazamientos_eur_ano": resto_espera_sinc_eur,
            "nota": "Valoración proporcional sobre la nómina directa anual; no se suma al redondeo de nómina ni a la imputación proporcional de rechazos.",
        },
        "relevo_fuera_de_puesto_abierto": {
            "horas_directas": relevo_h,
            "margen_contratado_restante_h": h_contrato_dir - h_puesto_abierto_dir - relevo_h,
            "porcentaje_contrato": round(relevo_frac * 100, 3),
            "valor_proporcional_eur_ano": relevo_eur,
            "nota": "Incluido en nómina. No se descuenta de la brecha de puesto abierto.",
        },
        "fraccion_rechazos_y_destructivas": {
            "ratio": round(frac_rech, 6),
            "pct": round(frac_rech * 100, 4),
            "coste_directo_asociado_eur_ano": rechazo_dir_eur,
            "nota": f"Imputación proporcional sobre {dir_eur:.2f} €/año directos (no aditiva al redondeo de nómina); incluye {muestras_dest} muestras destructivas en cigüeñal.",
        },
    }


def _incertidumbres_criticas(e: dict, base_val: dict) -> dict:
    """Cuantifica las incertidumbres críticas: cobertura eléctrica, solapamientos en preformas (+307 Hito 1) y opciones/fiscales."""
    ene = e["costes"]["energia"]
    trans_base = float(base_val["capa_2_transformacion_total"]["eur_ano"]["total_planta"])
    fab_base = float(base_val["fabricacion_en_planta_total"]["eur_ano"]["total_planta"])
    ene_tot = _r2(ene["total_alcance_cuantificado"]["coste_eur_ano"])
    mwh_base = float(ene["total_alcance_cuantificado"]["consumo_mwh_ano"])
    bandas = ene["referencia_precio"]["precios_por_banda"]

    # Inventario de potencia excluida desde costes-energia-v300000.json y censo-electrico-v300000.json (sin asumir demanda).
    censo_cnc = e["costes"]["censo_cnc"]["resumen_parcial_bloque_4_2a"]
    comp_esp = ene["potencias_componentes"]["maquinaria_especial_desglose"]
    by_esp = {x["id"]: x for x in comp_esp}
    banos_cul03_kw = float(by_esp["CUL-03"]["unidades_base"]) * (
        float(by_esp["CUL-03"]["componentes_kw"]["calentador_lavado"])
        + float(by_esp["CUL-03"]["componentes_kw"]["calentador_aclarado"])
    )
    husillo_op20_kw = float(censo_cnc["suma_potencia_husillo_max_torno_kw"])
    op100_husillo_kw = float(by_esp["OP-100"]["unidades_base"]) * float(
        by_esp["OP-100"]["potencia_husillo_max_kw"]
    )
    op60_husillo_kw = float(by_esp["OP-60/110"]["unidades_base"]) * float(
        by_esp["OP-60/110"]["potencia_husillo_kw"]
    )
    tap03_us_kw = float(by_esp["TAP-03"]["potencia_ultrasonidos_kw"])
    cortadora_kw = float(by_esp["cortadora"]["potencia_kw"])
    pot_censada_parcial_kw = (
        float(ene["potencia_acometida"]["potencia_kw"])
        + husillo_op20_kw
        + op100_husillo_kw
        + op60_husillo_kw
        + tap03_us_kw
        + cortadora_kw
        + banos_cul03_kw
        + float(ene["hipotesis_recarga"]["kw_si_un_punto_por_vehiculo"])
    )
    ap_h = float(e["op"]["dimensionado"]["programa"]["apertura_h_anuales"])

    def banda_para_mwh(mwh: float) -> tuple[str, float]:
        limites = (
            (20, "IA"),
            (500, "IB"),
            (2000, "IC"),
            (20000, "ID"),
            (70000, "IE"),
            (150000, "IF"),
            (float("inf"), "IG"),
        )
        b = next(cod for lim, cod in limites if mwh < lim)
        return b, float(bandas[b])

    escalones_mwh = []
    for mwh, tipo in (
        (2000.0, "umbral_banda_ID"),
        (5000.0, "punto_ilustrativo_ID"),
        (10000.0, "punto_ilustrativo_ID"),
        (20000.0, "umbral_banda_IE"),
    ):
        b, p_kwh = banda_para_mwh(mwh)
        coste = _r2(mwh * 1000.0 * p_kwh)
        escalones_mwh.append(
            {
                "tipo": tipo,
                "consumo_mwh_ano": mwh,
                "banda_eurostat": b,
                "tarifa_eur_kwh": p_kwh,
                "coste_anual_eur": coste,
                "delta_vs_base_eur_ano": _r2(coste - ene_tot),
            }
        )

    cotas_factor_carga = []
    for factor in (0.15, 0.30, 0.50):
        mwh_add = round(pot_censada_parcial_kw * factor * ap_h / 1000.0, 3)
        mwh_tot = round(mwh_base + mwh_add, 3)
        b, p_kwh = banda_para_mwh(mwh_tot)
        coste = _r2(mwh_tot * 1000.0 * p_kwh)
        cotas_factor_carga.append(
            {
                "etiqueta": "sensibilidad_ilustrativa_no_aditiva_a_base",
                "factor_carga_medio_sobre_potencia_censada": factor,
                "consumo_total_mwh_ano": mwh_tot,
                "banda_eurostat": b,
                "tarifa_eur_kwh": p_kwh,
                "coste_anual_eur": coste,
                "delta_vs_base_eur_ano": _r2(coste - ene_tot),
            }
        )

    # Solapamientos en preformas + efecto +307 preformas binomiales del Hito 1 (reutilizando calcular_costes_preformas.estimar).
    pref = e["costes"]["preformas"]
    ent_base = int(pref["programa"]["entradas_anuales_por_familia"])
    buenas = int(pref["programa"]["piezas_buenas_anuales_por_familia"])
    fx_pref = float(next(f["valor"] for f in pref["fuentes"] if f["id"] == "BCE-FX"))

    cig_fam = pref["familias"]["ciguenal"]
    cig_p = cig_fam["preforma_conformada"]
    lotes_cig = int(cig_p["servicios_origen_frecuencias"]["lotes_anuales_referencia"])
    masa_cig = float(cig_fam["masa_bruta_kg"])
    cig_est_base = estimar_preforma(
        "ciguenal", masa_cig, None, fx_pref, lotes_cig, ent_base, buenas
    )
    desg_cig = cig_est_base["base"]["desglose_eur_preforma"]
    qt_eur = _r2(float(desg_cig["tratamiento"]) * ent_base)
    cert_cig_eur = _r2(float(desg_cig["certificado"]) * ent_base)
    end_cig_eur = _r2(float(desg_cig["end"]) * ent_base)
    cig_serv_tot = _r2(qt_eur + cert_cig_eur + end_cig_eur)

    cul_fam = pref["familias"]["culata"]
    cul_p = cul_fam["preforma_conformada"]
    desg_cul = cul_p["base"]["desglose_eur_preforma"]
    t5_eur = _r2(float(desg_cul["tratamiento"]) * ent_base)
    cert_cul_eur = _r2(float(desg_cul["certificado"]) * ent_base)
    end_cul_eur = _r2(float(desg_cul["end"]) * ent_base)
    cul_serv_tot = _r2(t5_eur + cert_cul_eur + end_cul_eur)

    ent_cig_h1 = int(
        e["op"]["cierre_capacidad"]["balance_anual"]["por_familia"]["CIG"]["requerido"]["p_U"][
            "entradas"
        ]
    )
    # Riesgo 22: los certificados 3.1 dependen de los lotes de suministro, no de las muestras destructivas OP-70/80.
    lotes_cig_h1 = lotes_cig
    delta_ent_cig = ent_cig_h1 - ent_base
    cig_est_h1 = estimar_preforma(
        "ciguenal", masa_cig, None, fx_pref, lotes_cig_h1, ent_cig_h1, buenas
    )
    efecto_307 = {}
    for esc in ("min", "base", "max"):
        delta_ano = _r2(float(cig_est_h1[esc]["eur_ano"]) - float(cig_est_base[esc]["eur_ano"]))
        efecto_307[esc] = {
            "entradas_base": ent_base,
            "entradas_cierre_capacidad": ent_cig_h1,
            "lotes_certificado": lotes_cig_h1,
            "delta_preformas": delta_ent_cig,
            "delta_eur_ano": delta_ano,
            "delta_eur_pieza_buena_ciguenal": round(delta_ano / buenas, 4),
            "nota": "Recalculado con estimar() manteniendo fijos los certificados derivados de los lotes de suministro (independientes de muestras_destructivas); no incluye el coste variable de transformación de las 307 entradas (< 0,1 %).",
        }

    # Opciones condicionadas y fiscales.
    cnc = e["costes"]["cnc"]
    esp = e["costes"]["especial"]
    lab = e["costes"]["laboral"]
    puente = cnc["complementos_4_2a"]["sensibilidad_puente_no_incluido"]
    placa = puente["placa_opcional"]
    amort_42a_base = float(cnc["totales_base"]["total_bloque_4_2a"]["amortizacion_anual_eur"])
    amort_42b_base = float(esp["base"]["total"]["amortizacion_anual_eur"])
    op95_capex = _r2(OP95_CONDICIONAL_INR / INR_EUR)
    op95_amort = _amort(op95_capex, LIS_COEF_MAX)

    banda_ic = float(bandas["IC"])
    return {
        "cobertura_electrica_bloque_3": {
            "peso_actual_eur_ano": ene_tot,
            "consumo_cuantificado_mwh_ano": round(mwh_base, 3),
            "banda_actual": ene["total_alcance_cuantificado"]["banda_consumo_parcial"],
            "tarifa_actual_eur_kwh": banda_ic,
            "peso_sobre_transformacion_base_pct": round(ene_tot / trans_base * 100, 2),
            "peso_sobre_fabricacion_base_pct": round(ene_tot / fab_base * 100, 2),
            "mwh_faltantes_para_salto_id": round(2000.0 - mwh_base, 3),
            "efecto_salto_banda_tarifa_eur_kwh": {
                "IC": banda_ic,
                "ID": float(bandas["ID"]),
                "IE": float(bandas["IE"]),
                "variacion_id_vs_ic_pct": round((bandas["ID"] - banda_ic) / banda_ic * 100, 2),
                "variacion_ie_vs_ic_pct": round((bandas["IE"] - banda_ic) / banda_ic * 100, 2),
            },
            "potencia_instalada_en_cargas_incluidas_kw": {
                "op80_calefaccion_3_hornos": float(by_esp["OP-80"]["unidades_base"])
                * float(by_esp["OP-80"]["potencia_calefaccion_kw"]),
            },
            "inventario_potencia_excluida": {
                "acometida_50_vmc_kw": float(ene["potencia_acometida"]["potencia_kw"]),
                "husillos_vmc_s1_s6_kw": [
                    float(censo_cnc["suma_potencia_husillo_s1_vmc_kw"]),
                    float(censo_cnc["suma_potencia_husillo_s6_vmc_kw"]),
                ],
                "husillo_op20_max_kw": husillo_op20_kw,
                "maquinaria_especial_censada_kw": {
                    "op100_husillo_max": op100_husillo_kw,
                    "op60_110_husillo": op60_husillo_kw,
                    "cul03_banos_calentadores": float(banos_cul03_kw),
                    "tap03_ultrasonidos": tap03_us_kw,
                    "op70_salida_mf_rango_por_ud": [
                        float(by_esp["OP-70"]["salida_mf_kw_min"]),
                        float(by_esp["OP-70"]["salida_mf_kw_max"]),
                    ],
                    "cortadora": cortadora_kw,
                },
                "hipotesis_puntos_recarga_kw": float(
                    ene["hipotesis_recarga"]["kw_si_un_punto_por_vehiculo"]
                ),
                "potencia_censada_parcial_agregada_kw": _r2(pot_censada_parcial_kw),
                "advertencia_homogeneidad": "La suma parcial mezcla capacidades de acometida (VMC), potencias mecánicas en eje (UNE-EN 60034-1), calentadores de baño y puntos de recarga (no demanda); solo sirve para acotar sensibilidad de orden de magnitud.",
                "sin_potencia_en_censo": [
                    "OP-30-50",
                    "OP-90",
                    "OP-120",
                    "OP-130",
                    "SUP-03",
                    "alumbrado/clima/compresor de la nave y SUP-08",
                ],
            },
            "umbrales_bandas_eurostat": escalones_mwh,
            "cotas_ilustrativas_sensibilidad": cotas_factor_carga,
        },
        "solapamientos_preformas_y_hito_1": {
            "ciguenal": {
                "qt_eur_ano": qt_eur,
                "qt_eur_pieza_buena": _r2(qt_eur / buenas),
                "certificado_3_1_eur_ano": cert_cig_eur,
                "end_mt_ut_eur_ano": end_cig_eur,
                "servicios_totales_origen_eur_ano": cig_serv_tot,
                "servicios_totales_origen_eur_pieza_buena": _r2(cig_serv_tot / buenas),
                "peso_servicios_sobre_preforma_base_pct": round(
                    cig_serv_tot / float(cig_p["base"]["eur_ano"]) * 100, 2
                ),
                "nota": "Riesgo de solapamiento si la serie de barra aleada ya incluye estado bonificado o parte del control en origen.",
            },
            "culata": {
                "t5_eur_ano": t5_eur,
                "certificado_3_1_eur_ano": cert_cul_eur,
                "end_lp_y_lote_eur_ano": end_cul_eur,
                "servicios_totales_origen_eur_ano": cul_serv_tot,
                "servicios_totales_origen_eur_pieza_buena": _r2(cul_serv_tot / buenas),
                "peso_servicios_sobre_preforma_base_pct": round(
                    cul_serv_tot / float(cul_p["base"]["eur_ano"]) * 100, 2
                ),
            },
            "efecto_cierre_capacidad_hito_1_307_preformas": efecto_307,
        },
        "opciones_condicionadas_y_fiscales": {
            "puente_opcional_cierres_18_uds": {
                "unidades": puente["unidades"],
                "capex_eur": puente["capex_eur"]["min"],
                "amort_eur_ano": puente["amortizacion_anual_eur"]["min"],
            },
            "placas_base_cul_a_19_uds": {
                "unidades": placa["unidades"],
                "capex_eur": [placa["capex_eur"]["min"], placa["capex_eur"]["max"]],
                "amort_eur_ano": [
                    placa["amortizacion_anual_eur"]["min"],
                    placa["amortizacion_anual_eur"]["max"],
                ],
            },
            "op95_superacabado_condicional": {
                "estado": "condicional_no_activada_en_base",
                "capex_eur": op95_capex,
                "amortizacion_eur_ano": op95_amort,
                "condicion": e["op"]["ruta_ciguenal"]["nota_superacabado_condicional"],
            },
            "amortizacion_fiscal_equipos_42a_42b_base": {
                "base_12pct_eur_ano": _r2(amort_42a_base + amort_42b_base),
                "lis_18_anos_eur_ano": _r2(
                    cnc["sensibilidades"]["1_periodo_maximo_lis_18_anos"]["resultados"][
                        "total_bloque_4_2a"
                    ]["amortizacion_anual_eur"]
                    + esp["sensibilidades"]["periodo_maximo"]["resultado"]["total"][
                        "amortizacion_anual_eur"
                    ]
                ),
                "delta_18_anos_eur_ano": _r2(
                    cnc["sensibilidades"]["1_periodo_maximo_lis_18_anos"]["delta_amort_eur_ano"]
                    + esp["sensibilidades"]["periodo_maximo"]["delta_amortizacion_anual_eur"]
                ),
                "multiturno_rd_634_2015_56_225_eur_ano": _r2(
                    cnc["sensibilidades"]["2_multiturno_rd_634_2015_art_4_2"]["resultados"][
                        "total_bloque_4_2a"
                    ]["amortizacion_anual_eur"]
                    + esp["sensibilidades"]["multiturno"]["resultado"]["total"][
                        "amortizacion_anual_eur"
                    ]
                ),
                "delta_multiturno_eur_ano": _r2(
                    cnc["sensibilidades"]["2_multiturno_rd_634_2015_art_4_2"]["delta_amort_eur_ano"]
                    + esp["sensibilidades"]["multiturno"]["delta_amortizacion_anual_eur"]
                ),
            },
            "absentismo_bloque_2": {
                k: {
                    "delta_central_eur_ano": lab["sensibilidades"][k]["delta_central_eur_ano"],
                    "delta_personas": lab["sensibilidades"][k]["delta_central_personas"],
                    "total_bloque_2_eur_ano": lab["sensibilidades"][k]["resultados"]["central"][
                        "coste_anual_eur"
                    ],
                }
                for k in (
                    "1_absentismo_it_pactadas_5_72pct",
                    "2_absentismo_it_neta_6_39pct",
                    "3_ausencias_ampliadas_neta_7_71pct",
                )
            },
        },
    }


def _recoger_excluidos_sin_coste_cero(e: dict) -> dict:
    """Resume las partidas excluidas de los totales parciales sin asumir coste nulo."""
    ene = e["costes"]["energia"]
    emp = e["costes"]["emplazamiento"]
    cnc = e["costes"]["cnc"]
    esp = e["costes"]["especial"]
    mant = e["costes"]["mantenimiento"]
    aux = mant["auxiliares_sin_horas_asignadas"]
    acometida_kw = float(ene["potencia_acometida"]["potencia_kw"])
    recarga_kw = float(ene["hipotesis_recarga"]["kw_si_un_punto_por_vehiculo"])
    n_veh = int(ene["hipotesis_recarga"]["vehiculos"])
    ajd_eur = float(emp["nota_ajd_clm_no_incluido_eur"])
    n_puentes = int(cnc["complementos_4_2a"]["sensibilidad_puente_no_incluido"]["unidades"])
    modus_of = (
        esp["sup03"]["software_y_formacion"]["oferta"]["licencias_eur"]
        + esp["sup03"]["software_y_formacion"]["oferta"]["formacion_eur"]
    )
    modus_li = (
        esp["sup03"]["software_y_formacion"]["lista"]["licencias_eur"]
        + esp["sup03"]["software_y_formacion"]["lista"]["formacion_eur"]
    )
    return {
        "advertencia": "Las partidas siguientes quedan excluidas de los importes parciales consolidados por falta de tarifa pública verificable, definición de alcance o por situarse fuera de la frontera de planta; su exclusión nunca implica coste cero.",
        "frontera_externa": [
            "Logística externa de entrada/salida y portes de maquinaria",
            "Comercialización, distribución, margen y gastos generales corporativos",
        ],
        "por_bloque": {
            "1_preformas": [
                "Flete externo y envases retornables",
                "Primera pieza adicional de culata y ensayos de tracción/dureza/geometría si no entran en conversión",
                "3.1/END específico en tapa",
                "Crédito por viruta y chatarra (conservador 0,00 €)",
            ],
            "2_laboral": [
                "Antigüedad y complementos variables",
                "SUP-08 P2/P3 (dirección/administración)",
                "Absentismo sobre a = 0 % (ver sensibilidad en incertidumbres_criticas)",
            ],
            "3_energia": [
                f"Acometida VMC ({acometida_kw:.0f} kW) y husillos de 4.2a/4.2b",
                "Baños CUL-03, TAP-03, OP-15 (20 kVA), OP-70, OP-30-50, OP-90, OP-120, OP-130, SUP-03",
                f"Recarga de {n_veh} AGV/AMR ({recarga_kw:.0f} kW hipótesis)",
                "Alumbrado, climatización, compresores y fuerza general de la nave y SUP-08",
            ],
            "4_1_emplazamiento_nave": [
                f"AJD CLM ({ajd_eur:.2f} €)",
                "Acometidas exteriores, PCI/RSCIEI (RD 164/2025), geotécnico/cimentaciones, tasas OF-02/OF-27, honorarios (Ley 25/2009), notaría/registro del suelo y suelo remanente",
            ],
            "4_2a_cnc": [
                f"Puente opcional CUL-01-CIERRES ({n_puentes} uds) y placas base opcionales CUL-01-A",
                "Sondas WIPS y TSC",
                "4.º eje CUL-01-BRUTO si se requiere",
                "Plato compensador SMW-Autoblok CSC-260 y placa adaptadora A2-6 -> A2-8 para OP-20",
                "Descarga y portes",
            ],
            "4_2b_especial": [
                "OP-15 centradora por masas (comparador Schenck 400 TBTZ, 1 ud, precio RFQ sin oferta pública)",
                "OP-95 condicional",
                "SUP-05-06",
                f"Software MODUS y curso CMM ({modus_of:.2f}–{modus_li:.2f} €) y renovación anual",
                "Prensa/pulidora/reactivos metalografía y SEM-EDX",
                "Lunetas OP-90 (si ausentes), filtrado CBN, pinzas/cunas/inductores/cestas y descarga",
            ],
            "4_3_manutencion": e["costes"]["manutencion"]["excluido_sin_valorar"],
            "4_4_mantenimiento": [
                f"{sum(aux.values())} auxiliares sin plan de preventivo ({', '.join(f'{v} {k}' for k, v in aux.items())})",
                "Calibración externa de CMM, balanza, estufa y presetter",
                "Recambios de OP-15, OP-30-50, OP-70, OP-80, OP-90 (CBN/rodillos), OP-120, OP-130, MiR1200 y T300 (baterías/ruedas fuera de total)",
                "Filos/plaquitas de corte, agua/gestión de baños y repeticiones de blancos SUP-03",
            ],
        },
    }


def verificar_invarianzas(resultado: dict) -> None:
    """Comprueba invarianza horizontal, vertical, ausencia de prorrateo de común y suma de subactividad."""
    cons = resultado["consolidacion"]
    for nombre_esc, esc in (
        ("base_valorada", cons["base_valorada"]),
        ("base_estricto_equipos", cons["base_estricto_equipos"]),
        ("min", cons["intervalo_min_max"]["min"]),
        ("max", cons["intervalo_min_max"]["max"]),
    ):
        for bloque in (
            esc["capa_1_preformas"],
            *esc["capa_2_transformacion_bloques"],
            esc["capa_2_transformacion_total"],
            esc["fabricacion_en_planta_total"],
        ):
            if (
                bloque["eur_pieza_buena"]["comun_planta"] is not None
                or bloque["eur_pieza_buena"]["total_planta"] is not None
            ):
                raise ValueError(
                    f"Se ha prorrateado común o total por pieza en {nombre_esc}/{bloque['id']}"
                )
    for nombre_sub in (
        "base_estricto",
        "con_complementos_integracion_min",
        "con_complementos_integracion_max",
    ):
        for modo in ("vdi_3423_a996", "sensibilidad_zf_a980"):
            tot = resultado["subactividad"]["maquinaria_productiva"][nombre_sub][modo][
                "total_planta"
            ]
            causas = (
                tot["c1_rechazos_y_destructivas_eur_ano"]
                + tot["c2_averias_tecnicas_eur_ano"]
                + tot["c3_reserva_fisica_n_menos_1_eur_ano"]
                + tot["c4_holgura_ciclo_y_redondeo_eur_ano"]
            )
            if abs(_r2(causas) - tot["subactividad_total_eur_ano"]) > 1e-9:
                raise ValueError(
                    f"Las 4 causas de subactividad no suman el coste ocioso en {nombre_sub}/{modo}"
                )
            if (
                abs(
                    _r2(tot["util_piezas_buenas_eur_ano"] + causas)
                    - tot["amortizacion_total_eur_ano"]
                )
                > 1e-9
            ):
                raise ValueError(f"Útil + subactividad != amortización en {nombre_sub}/{modo}")


def calcular_modelo(e: dict) -> dict:
    """Ejecuta la consolidación de costes, subactividad e incertidumbres críticas de V300000."""
    buenas = int(e["op"]["rendimiento"]["modelo_estadistico"]["buenas_por_familia"])
    claves = _claves_reparto_uso(e)

    base_valorada = _construir_escenario_consolidado(
        e,
        claves,
        buenas,
        b1="base",
        b2="central",
        b41="central",
        b42a="min",
        b42b="min",
        b43="lectura",
        b44="min",
    )
    base_estricto = _construir_escenario_consolidado(
        e,
        claves,
        buenas,
        b1="base",
        b2="central",
        b41="central",
        b42a="estricto",
        b42b="estricto",
        b43="lectura",
        b44="min",
    )
    min_conj = _construir_escenario_consolidado(
        e,
        claves,
        buenas,
        b1="min",
        b2="minimo",
        b41="minimo",
        b42a="min",
        b42b="min",
        b43="min",
        b44="min",
    )
    max_conj = _construir_escenario_consolidado(
        e,
        claves,
        buenas,
        b1="max",
        b2="maximo",
        b41="maximo",
        b42a="max",
        b42b="max",
        b43="max",
        b44="max",
    )

    bloques_bv = {b["id"]: b for b in base_valorada["capa_2_transformacion_bloques"]}
    bloques_be = {b["id"]: b for b in base_estricto["capa_2_transformacion_bloques"]}
    bloques_max = {b["id"]: b for b in max_conj["capa_2_transformacion_bloques"]}

    subactividad = {
        "maquinaria_productiva": _subactividad_maquinaria(
            e,
            bloques_be["bloque_4_2a_cnc"],
            bloques_bv["bloque_4_2a_cnc"],
            bloques_max["bloque_4_2a_cnc"],
            bloques_be["bloque_4_2b_especial"],
            bloques_bv["bloque_4_2b_especial"],
            bloques_max["bloque_4_2b_especial"],
        ),
        "laboral_directo": _subactividad_laboral(e, bloques_bv["bloque_2_laboral"]),
    }

    resultado = {
        "escenario": "V300000",
        "layout": distribucion_elegida.identificador(),
        "piezas_buenas_anuales_por_familia": buenas,
        "claves_reparto_uso": claves,
        "consolidacion": {
            "base_valorada": base_valorada,
            "base_estricto_equipos": base_estricto,
            "intervalo_min_max": {"min": min_conj, "max": max_conj},
            "sensibilidad_parametrica_sup03_horas_lab": _sensibilidad_sup03_horas(e),
        },
        "subactividad": subactividad,
        "incertidumbres_criticas": _incertidumbres_criticas(e, base_valorada),
        "excluidos_sin_asumir_coste_cero": _recoger_excluidos_sin_coste_cero(e),
    }
    verificar_invarianzas(resultado)
    return resultado


def main() -> None:
    """Calcula y guarda en SQLite el cierre consolidado de costes de fabricación V300000."""
    resultado = calcular_modelo(leer_entradas())
    datos.save(DESTINO, resultado)
    print(f"Guardado {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
