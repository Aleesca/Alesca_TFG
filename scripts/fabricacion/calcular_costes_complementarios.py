"""Estima garita, formación, plus, recambios, herramienta, calibración y energía que el cierre en plazo no valora (V300000)."""

import math

import numpy as np

import almacen_datos as datos
import calcular_costes_emplazamiento_nave as emplazamiento
import calcular_costes_energia as energia
import calcular_costes_laboral as laboral
import calcular_costes_mantenimiento as mantenimiento
import dimensionar_muelles_des as muelles

ROOT = datos.ROOT
COSTES = ROOT / "data/costes/resultados"
CUADRANTE = ROOT / "data/fabricacion/resultados/cuadrante-anual.json"
DESTINO = COSTES / "costes-complementarios-v300000.json"
ESCENARIOS = ("min", "base", "max")

# Acceso: tarifas 2026 de vigilante sin arma (€/h) y jornada anual de su convenio.
TARIFA_VIGILANTE = {
    "laborable": {"diurna": 21.93, "nocturna": 25.02},
    "festivo": {"diurna": 24.35, "nocturna": 26.82},
}
HORAS_DIA = {"diurna": 16, "nocturna": 8}
JORNADA_VIGILANTE_H = 1782
# El segundo tiempo supone otro registro igual a la salida, cargado todo a la llegada.
REGISTRO_CAMION_MIN = {"solo_entrada": 10, "entrada_y_salida": 20}
# Índice de costes de edificación: fechas de la adjudicación y del presupuesto, y último mes.
INDICE_EDIFICACION = {"2018-06": 95.46, "2024-11": 118.14, "2026-09": 126.76}
CASETA_ADJUDICADA_EUR, CASETA_PEM_EUR = 4395.36, 10180.18
BARRERA_TIENDA_EUR, BARRERA_PEM_EUR = 725, 3324.62
BARRERAS = 2

# Formación: gasto anual por trabajador del CNAE 29 y habilitación inicial única.
FORMACION_EUR_TRABAJADOR = (103.55, 189.18)
FORMACION_EUR_H = (10.7, 13.0)
PRL_OFICIO_H = 20
HABILITACION_H = 22.9
HABILITADOS_OP20_PREVIOS = 15
CULATA_HABILITADA_EN_CIGUENAL = 15

# Plus por persona a turnos con domingos o festivos en calendario (art. 13 del convenio), también en vacaciones.
PLUS_DOMINGOS_FESTIVOS_EUR_MES = 50

# Recambios y herramienta.
MATERIALES_SOBRE_MANO_OBRA_MANTENIMIENTO = 30 / 70
RECAMBIOS_MAX_SOBRE_COMPRA = 0.025
HERRAMIENTA_SOBRE_TRANSFORMACION = (3 / 80, 5 / 78)
RETIRADA_BANOS_EUR_T = 113.34
# Una calibración anual de cada equipo por hipótesis, como el rugosímetro del mantenimiento.
CALIBRACION_EUR = {"balanza": 71.45, "estufa": 113.60}

# Energía: CNC medido en producción y reposo, consumo medio anual alternativo y servicios.
PUESTOS_CNC = ("CUL-01", "TAP-01", "OP-20", "OP-30-50", "OP-60/110", "OP-90", "OP-100")
PUESTOS_LAVADO = ("CUL-03", "TAP-03", "OP-120")
CNC_KW = {"produccion": 11.196, "reposo": 4.754}
CNC_MIN_KWH_ANO = 44000
LAVADORA_KW = (27.5 / 2, 27.5)
AGV_KW = 102.6 * 47.7 / 1000 / (7 + 40 / 60)
SERVICIOS_SOBRE_CNC = (0.37, 0.68)


def _tramo(minimo, maximo, base=None):
    """Extremos redondeados; la base es el punto medio si no hay una estimación central propia."""
    base = (minimo + maximo) / 2 if base is None else base
    return dict(zip(ESCENARIOS, (round(v, 2) for v in (minimo, base, maximo)), strict=True))


def _ocupar_garita(registro_min):
    """Cola de un solo vigilante ante las llegadas del escenario combinado de los muelles."""
    dias = muelles.DIAS_WARMUP + muelles.DIAS_MEDICION
    esperas, camiones_dia_max = [], 0
    for replica in np.random.SeedSequence(muelles.SEMILLA).spawn(muelles.REPLICAS_BASE):
        camiones = muelles.generar_camiones_campana(
            muelles.ESCENARIOS[-1], dias, *(np.random.default_rng(s) for s in replica.spawn(3))
        )
        libre = 0.0
        for camion in camiones:
            inicio = max(libre, camion.llegada_min)
            esperas.append(inicio - camion.llegada_min)
            libre = inicio + registro_min
        por_dia = np.bincount([int(c.llegada_min // muelles.JORNADA_MIN) for c in camiones])
        camiones_dia_max = max(camiones_dia_max, int(por_dia.max()))
    minutos = dias * muelles.REPLICAS_BASE * muelles.JORNADA_MIN
    return {
        "registro_min": registro_min,
        "camiones_dia_max": camiones_dia_max,
        "ocupacion_vigilante_pct": round(100 * len(esperas) * registro_min / minutos, 1),
        "espera_p95_min": round(float(np.percentile(esperas, 95)), 1),
        "espera_max_min": round(max(esperas), 1),
    }


def _calcular_acceso(calendario):
    laborables = calendario["dias_laborables_brutos"] - calendario["dias_festivos_en_laborables"]
    dia = {
        tipo: sum(HORAS_DIA[f] * tarifa for f, tarifa in tarifas.items())
        for tipo, tarifas in TARIFA_VIGILANTE.items()
    }
    vigilancia = round(laborables * dia["laborable"] + (365 - laborables) * dia["festivo"], 2)

    def actualizar(mes):
        return INDICE_EDIFICACION["2026-09"] / INDICE_EDIFICACION[mes]

    inversion = _tramo(
        CASETA_ADJUDICADA_EUR * actualizar("2024-11") + BARRERAS * BARRERA_TIENDA_EUR,
        (CASETA_PEM_EUR + BARRERAS * BARRERA_PEM_EUR)
        * emplazamiento.FACTOR_GG_BI
        * actualizar("2018-06"),
    )
    coeficiente = emplazamiento.LIS["muelles"][0]
    horas = 365 * sum(HORAS_DIA.values())
    vigilantes = math.ceil(horas / JORNADA_VIGILANTE_H)
    return {
        "vigilantes_por_turno": 1,
        "vigilantes_en_rotacion": vigilantes,
        "horas_ano": horas,
        "horas_ano_por_vigilante": round(horas / vigilantes, 1),
        "jornada_convenio_h": JORNADA_VIGILANTE_H,
        "peor_escenario": {caso: _ocupar_garita(t) for caso, t in REGISTRO_CAMION_MIN.items()},
        "vigilancia_eur_ano": vigilancia,
        "caseta_y_barreras_inversion_eur": inversion,
        "eur_ano": {k: round(vigilancia + coeficiente * v, 2) for k, v in inversion.items()},
    }


def _calcular_formacion(roles):
    personas = sum(r["personas_nomina"] for r in roles.values())
    habilitaciones = (
        roles["ciguenal"]["personas_nomina"]
        - HABILITADOS_OP20_PREVIOS
        + CULATA_HABILITADA_EN_CIGUENAL
    )
    horas = personas * PRL_OFICIO_H + habilitaciones * HABILITACION_H
    return {
        "personas": personas,
        "eur_ano": _tramo(*(personas * g for g in FORMACION_EUR_TRABAJADOR)),
        "inicial_unica_fuera_del_total_anual": {
            "habilitaciones_op20_y_ciguenal": habilitaciones,
            "horas_persona": round(horas, 1),
            "eur": _tramo(*(horas * g for g in FORMACION_EUR_H)),
        },
    }


def _calcular_plus_domingos_festivos(roles):
    """Toda la nómina de los cuadrantes trabaja a turnos; lo cobra los 12 meses."""
    personas = sum(r["personas_nomina"] for r in roles.values())
    unitario = round(PLUS_DOMINGOS_FESTIVOS_EUR_MES * 12 * (1 + laboral.TGSS_DIV29), 2)
    return {
        "personas": personas,
        "eur_persona_ano": unitario,
        "eur_ano": _tramo(*[personas * unitario] * 2),
    }


def _calcular_recambios(roles, coste_grupo, mant, compra_max):
    propio = sum(
        r["personas_nomina"] * coste_grupo[laboral.ENCUADRE[rol][1]]["coste_empresa_anual"]
        for rol, r in roles.items()
        if rol in laboral.INDIRECTOS["mantenimiento"]
    )
    partidas = {k: mant["escenarios"][k]["partidas"] for k in ("min", "max")}
    total = _tramo(
        (propio + partidas["min"]["preventivo_externo"]["eur_ano"])
        * MATERIALES_SOBRE_MANO_OBRA_MANTENIMIENTO,
        compra_max * RECAMBIOS_MAX_SOBRE_COMPRA,
    )
    # La base del cierre usa el extremo mínimo del mantenimiento.
    en_44 = {
        k: partidas["max" if k == "max" else "min"]["repuestos"]["eur_ano"] for k in ESCENARIOS
    }
    return {
        "mantenimiento_propio_eur_ano": round(propio, 2),
        "total_planta_eur_ano": total,
        "ya_en_bloque_4_4_eur_ano": en_44,
        "eur_ano": {k: round(total[k] - en_44[k], 2) for k in ESCENARIOS},
    }


def _calcular_banos(mant):
    """Toneladas retiradas al vaciar depósitos, con densidad 1; el arrastre de taladrina no se retira."""

    def litros(partida, extremo, concentracion):
        lineas = mant["escenarios"][extremo]["partidas"][partida]["lineas"].values()
        return sum(linea["cantidad_anual"] for linea in lineas) / concentracion

    taladrina = litros("taladrina", "min", mantenimiento.CONCENTRACION_TALADRINA[0])
    toneladas = [
        (taladrina + litros("lavado", extremo, concentracion)) / 1000
        for extremo, concentracion in zip(
            ("min", "max"), mantenimiento.CONCENTRACION_LAVADO, strict=True
        )
    ]
    return {
        "toneladas_ano": _tramo(*toneladas),
        "eur_ano": _tramo(*(t * RETIRADA_BANOS_EUR_T for t in toneladas)),
    }


def _calcular_energia(puestos, cupos, apertura_h, agv_activos, parcial):
    def horas(nombres):
        return sum(
            cupos[p["familia"]] * p["tiempo_ocupacion_s_entrada"] / 3600
            for p in puestos
            if p["puesto"] in nombres
        )

    unidades = sum(p["unidades_activas"] for p in puestos if p["puesto"] in PUESTOS_CNC)
    abiertas, activas = unidades * apertura_h, horas(PUESTOS_CNC)
    cnc = _tramo(
        unidades * CNC_MIN_KWH_ANO,
        abiertas * CNC_KW["produccion"],
        activas * CNC_KW["produccion"] + (abiertas - activas) * CNC_KW["reposo"],
    )
    # El secado de CUL-03 ya está en la referencia parcial.
    lavado = _tramo(
        *(
            horas(PUESTOS_LAVADO) * kw - parcial["consumo_kwh_ano"]["cul_03_secado"]
            for kw in LAVADORA_KW
        )
    )
    cuotas = _tramo(*SERVICIOS_SOBRE_CNC)
    consumo = {
        "referencia_parcial": dict.fromkeys(ESCENARIOS, parcial["consumo_kwh_ano"]["total"]),
        "cnc": cnc,
        "lavadoras": lavado,
        "agv": dict.fromkeys(ESCENARIOS, round(agv_activos * apertura_h * AGV_KW, 2)),
        "servicios_nave": {k: round(cnc[k] * cuotas[k], 2) for k in ESCENARIOS},
    }
    total = {k: round(sum(c[k] for c in consumo.values()), 2) for k in ESCENARIOS}
    tarifa = {
        k: next(t for limite, _, t in energia.BANDAS if v / 1000 < limite) for k, v in total.items()
    }
    coste = {k: round(total[k] * tarifa[k], 2) for k in ESCENARIOS}
    return {
        "cnc_unidades": unidades,
        "cnc_horas_activas": round(activas, 1),
        "consumo_kwh_ano": {**consumo, "total": total},
        "tarifa_eur_kwh": tarifa,
        "total_planta_eur_ano": coste,
        "ya_en_cierre_eur_ano": parcial["eur_ano_cierre"]["total_planta"],
        "eur_ano": {
            k: round(coste[k] - parcial["eur_ano_cierre"]["total_planta"], 2) for k in ESCENARIOS
        },
    }


def calcular() -> dict:
    def leer(nombre):
        return datos.load(COSTES / f"costes-{nombre}-v300000.json")

    cierre, mant = leer("cierre-plazo"), leer("mantenimiento")
    coste_grupo = leer("laboral")["coste_unitario_por_grupo_2026"]
    cuadrante = datos.load(CUADRANTE)
    roles = cuadrante["escenarios"]["cov4"]["roles"]
    calendario = cuadrante["calendario_operativo_2025"]
    flota = datos.load(laboral.COBERTURA)["intralogistica_conciliada"][
        "parque_unico_agv_amr_3_turnos"
    ]
    puente = cierre["puente_desde_base_307"]
    transformacion = puente["capas_cierre_cov4_base"]["capa_2_transformacion"]["total_planta"]
    compra_max = (
        leer("maquinaria-cnc")["complementos_4_2a"]["total_conciliado_capex_eur"]["max"]
        + leer("maquinaria-especial")["con_integracion"]["max"]["capex_eur"]
    )

    partidas = {
        "acceso_y_seguridad": _calcular_acceso(calendario),
        "formacion": _calcular_formacion(roles),
        "plus_domingos_festivos": _calcular_plus_domingos_festivos(roles),
        "recambios": _calcular_recambios(roles, coste_grupo, mant, compra_max),
        "herramienta_corte": {
            "eur_ano": _tramo(*(transformacion * r for r in HERRAMIENTA_SOBRE_TRANSFORMACION))
        },
        "retirada_banos": _calcular_banos(mant),
        "calibracion": {"eur_ano": _tramo(*[sum(CALIBRACION_EUR.values())] * 2)},
        "energia": _calcular_energia(
            leer("consolidados")["subactividad"]["maquinaria_productiva"]["base_estricto"][
                "vdi_3423_a996"
            ]["por_puesto"],
            cierre["criterio_entrega"]["cupos_entradas_corte_anual"],
            calendario["apertura_h_anuales"],
            flota["activos_base"],
            cierre["conciliaciones"]["energia_riesgo_25"]["cuantificado_a_cupos_cierre"],
        ),
    }
    complemento = {k: round(sum(p["eur_ano"][k] for p in partidas.values()), 2) for k in ESCENARIOS}
    previo = {
        "base": puente["cierre_cov4_base"]["eur_ano"]["total_planta"],
        **{k: puente["cierre_cov4_intervalo"][k]["total_planta"] for k in ("min", "max")},
    }
    return {
        "nivel": 3,
        "partidas": partidas,
        "complemento_eur_ano": complemento,
        "complemento_sobre_transformacion_pct": round(
            100 * complemento["base"] / transformacion, 2
        ),
        "cierre_cov4_ampliado_eur_ano": {
            k: round(previo[k] + complemento[k], 2) for k in ESCENARIOS
        },
        "excluido_sin_coste_cero": [
            "Formación de fabricante y horas reales de habilitación",
            "Temple por inducción OP-70",
            "Equilibradoras, SUP-03 y calefacción de nave",
            "Calibración de CMM y presetter",
        ],
    }


def main() -> None:
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
    print(f"Resultado guardado: {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
