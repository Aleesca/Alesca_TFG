"""Costes anuales de preventivo externo, repuestos y consumibles de V300000."""

from datetime import date, timedelta
from math import ceil

import almacen_datos as datos
from calcular_costes_estanterias_manutencion import TECNICO
from calcular_costes_maquinaria_cnc import BCE_EUR_USD
from calcular_costes_maquinaria_especial import LAB

CARPETA = datos.ROOT / "data/costes/resultados"
DESTINO = CARPETA / "costes-mantenimiento-v300000.json"
VIDA_ANOS = (5, 3)
VIDA_HUSILLO_ANOS = (10, 5)
CONCENTRACION_TALADRINA = (0.05, 0.10)
VOLUMENES_TALADRINA_ANO = (2, 3)
CONCENTRACION_LAVADO = (0.02, 0.06)
CAMBIOS_LAVADO_ANO = (4, 12)
PRECIO_PET_CAJA = 125.00
PRECIO_CALIBRACION_RUGOSIMETRO = 334.62


def filtros_muestreo(lab):
    auditorias = {
        a["familia"]: a for a in lab["auditorias"] if a["equipo"].startswith("extraccion_")
    }
    muestras = {k: ceil(a["muestras_anuales"]) for k, a in auditorias.items()}
    # Dos fracciones en acero para separar galerías y resto de la pieza.
    filtros = {"Al": muestras["CUL"] + muestras["TAP"], "Fe": 2 * muestras["CIG"]}
    return auditorias, muestras, filtros


def paquetes(filtros):
    # Cajas completas de 100 por circuito.
    return {k: ceil(n / 100) for k, n in filtros.items()}


def rearranques_tarancon():
    calendario = datos.load(
        CARPETA.parents[1] / "emplazamiento/resultados/calendario-candidaturas-2025.json"
    )
    base = next(
        c
        for c in calendario["calendarios"]
        if c["espacio_id"] == "ESP-CLM-01" and c["escenario_calendario"] == "BASE"
    )
    cierre = set(map(date.fromisoformat, base["sin_apertura_laborables"]))
    dia = date(calendario["anio"], 1, 1)
    abierto = False
    arranques = 0
    while dia.year == calendario["anio"]:
        hoy = dia.weekday() < 5 and dia not in cierre
        if hoy and not abierto:
            arranques += 1
        abierto = hoy
        dia += timedelta(days=1)
    return arranques


def sensibilidad_membranas(lab, series_ano):
    auditorias, muestras, filtros = filtros_muestreo(lab)
    referencia = "diario"

    escenarios = {}
    campos = {"equipo": "ocupacion_equipo_s_muestra", "tecnico": "atencion_humana_s_muestra"}
    segunda_fe = {k: muestras["CIG"] * auditorias["CIG"][campo] for k, campo in campos.items()}
    for nombre, series in {"rearranques_tarancon": rearranques_tarancon(), **series_ano}.items():
        blancos = {"Al": series, "Fe": 2 * series}
        cajas = paquetes({k: filtros[k] + blancos[k] for k in filtros})
        horas = {}
        horas_blancos = {}
        for recurso, campo in campos.items():
            al = max(auditorias[k][campo] for k in ("CUL", "TAP"))
            fe = auditorias["CIG"][campo]
            segundos = blancos["Al"] * al + blancos["Fe"] * fe
            horas_blancos[recurso] = round(segundos / 3600, 2)
            horas[campo] = round((segundos + segunda_fe[recurso]) / 3600, 2)
        humano = lab["carga_humana_total"]
        escenarios[nombre] = {
            "blancos": blancos,
            "paquetes_100": cajas,
            "horas_solo_blancos": horas_blancos,
            "eur_ano_pet": sum(cajas.values()) * PRECIO_PET_CAJA,
            "horas_equipo_adicionales": horas["ocupacion_equipo_s_muestra"],
            "horas_tecnico_adicionales": horas["atencion_humana_s_muestra"],
            "saldo_margen_eventos_h": round(
                humano["total_h_anuales"]
                - humano["periodica_h_anuales"]
                - horas["atencion_humana_s_muestra"],
                2,
            ),
        }
    coste_base = escenarios[referencia]["eur_ano_pet"]
    for escenario in escenarios.values():
        escenario["delta_4_4_eur_ano"] = escenario["eur_ano_pet"] - coste_base
    return {
        "muestras": muestras,
        "filtros_sin_blancos": filtros,
        "referencia_4_4": referencia,
        "horas_segunda_fraccion_fe": {k: round(s / 3600, 2) for k, s in segunda_fe.items()},
        "escenarios": escenarios,
    }


def sensibilidad_t300(fisicos, series_ano):
    celda = datos.load(TECNICO)["sensibilidades"]["1_carga_oportunidad_5pct"]["detalle"][
        "CUL01_CELDA"
    ]
    if celda["activos"] + celda["standby"] != fisicos:
        raise ValueError("El parque de célula difiere del valorado en manutención")
    activos = celda["activos"]
    precios = {"LK": 731.90, "MM": 746.40}
    umbral = 1000
    rueda = 67.90
    escenarios = {}
    for escenario, series in series_ano.items():
        ciclos = activos * series
        escenarios[escenario] = {
            "ciclos_flota_ano": ciclos,
            "baterias_equivalentes_al_umbral": ciclos / umbral,
            "eur_ano_al_umbral": {
                k: round(ciclos / umbral * precio, 2) for k, precio in precios.items()
            },
        }
    return {
        "parque": celda,
        "bateria_eur": precios,
        "umbral_ciclos": umbral,
        "rueda_eur": rueda,
        "una_rueda_por_activo_eur": round(rueda * activos, 2),
        "escenarios": escenarios,
    }


def calcular() -> dict:
    def leer(nombre):
        return datos.load(CARPETA / f"costes-{nombre}-v300000.json")

    laboral = leer("laboral")["parametros_internos_nivel_1"]
    lab = datos.load(LAB)["laboratorio_sup03"]
    horas = laboral["mantenimiento_preventivo_h"]["fuera_turno_bloque_4_4"]
    resultado_cnc = leer("maquinaria-cnc")
    cnc = resultado_cnc["complementos_4_2a"]["partidas"]
    especial = leer("maquinaria-especial")
    programa = especial["entradas"]["programa"]
    dias = programa["dias_laborables_ano"]
    series_ano = {"diario": dias, "por_turno": dias * programa["turnos_dia"]}
    membranas = sensibilidad_membranas(lab, series_ano)
    consumo = membranas["escenarios"][membranas["referencia_4_4"]]
    parque = especial["entradas"]["parque"]
    recuento = resultado_cnc["parametros_internos_nivel_1"]["recuento_puestos"]
    vmc = recuento["cul_01_total"] + recuento["tap_01"]
    ejes = cnc["cuarto_eje"]["unidades"]
    equipos = {p["id"]: p["unidades"] for p in especial["base"]["lineas"] if p["id"] in parque}
    rugosimetros = next(
        p["unidades"] for p in especial["base"]["lineas"] if p["id"] == "rugosimetro"
    )
    # OP-20-RES no trabaja a la vez que OP-20-1: el consumo sigue siendo el de un torno.
    tornos = recuento["op_20_1_activa"] + equipos["OP-100"]
    taladros = equipos["OP-60/110"]
    manutencion = {p["id"]: p["cantidad"] for p in leer("estanterias-manutencion")["partidas"]}
    residuales = manutencion["tripulado_residual"]
    moviles = sum(
        manutencion[k]
        for k in (
            "ALM_5N_RETRACTIL",
            "TALLER_AL_HORIZ",
            "TALLER_FE_HORIZ",
            "TERMICO_OP80",
            "CUL01_CELDA",
        )
    )
    cobertura = datos.load(CARPETA.parents[1] / "fabricacion/resultados/cobertura-turno.json")
    plan = cobertura["mantenimiento"]["plan_preventivo_estimado"]
    sin_capex_op15 = sum(
        x["unidades"]
        for x in especial.get("excluidos_sin_oferta_publica", [])
        if x["id"] == "OP-15"
    )
    valorados = {
        "CNC Aluminio": vmc,
        "CNC y CBN Acero": tornos + taladros + equipos["OP-30-50"] + equipos["OP-90"],
        "Lavadoras": equipos["CUL-03"] + equipos["TAP-03"] + equipos["OP-120"],
        "Inducción": equipos["OP-70"],
        "Hornos": equipos["OP-80"],
        "Equilibradoras": equipos["OP-130"],
        "AGV/AMR": moviles,
        "Equipos tripulados": residuales,
    }
    cubiertos_plan = {**valorados, "Equilibradoras": equipos["OP-130"] + sin_capex_op15}
    for fila in plan["familias"]:
        cantidad = next(
            n for grupo, n in cubiertos_plan.items() if fila["familia"].startswith(grupo)
        )
        if cantidad != fila["unidades"]:
            raise ValueError(f"El parque valorado no cubre el preventivo de {fila['familia']}")
    if (
        horas != plan["horas_fuera_turno_anuales"]
        or sum(cubiertos_plan.values()) != plan["activos_totales"]
    ):
        raise ValueError("El preventivo del Bloque 2 o los activos difieren del plan de cobertura")
    cambio = BCE_EUR_USD["2026-12-07"]
    escenarios = {}
    for i, extremo in enumerate(("min", "max")):
        partidas = {}

        def linea(grupo, nombre, unidades, cantidad, frecuencia, precio, partidas=partidas):
            grupo_datos = partidas.setdefault(grupo, {"lineas": {}})
            anual = unidades * cantidad * frecuencia
            grupo_datos["lineas"][nombre] = {
                "unidades": unidades,
                "cantidad_por_intervencion": cantidad,
                "intervenciones_ano": frecuencia,
                "eur_unitario": precio,
                "cantidad_anual": round(anual, 6),
                "eur_ano": round(anual * precio, 2),
            }

        tarifa = (50, 75)[i]
        linea("preventivo_externo", "con_capex", 1, horas, 1, tarifa)
        renovacion = 1 / VIDA_ANOS[i]
        linea(
            "repuestos",
            "kit_filtro_estandar",
            vmc + tornos + taladros,
            1,
            renovacion,
            499.95 / cambio,
        )
        linea("repuestos", "aceite_hrt450_l", ejes, 4.16, 0.5, 99.95 / 3.78 / cambio)
        linea("repuestos", "rueda_contrapesada", residuales, 2, (0.5, 1)[i], 582.26 / cambio)
        linea(
            "repuestos",
            "reconstruccion_husillo_vmc",
            vmc,
            1,
            1 / VIDA_HUSILLO_ANOS[i],
            (4800, 7200)[i] / cambio,
        )
        linea("portaherramientas", "bt40", vmc + taladros, 30, renovacion, (43, 55.88)[i])
        linea("portaherramientas", "bot", tornos, 12, renovacion, (364.97, 404.95)[i] / cambio)
        for nombre, unidades, litros in (
            ("vmc", vmc, 360),
            ("torno", tornos, 208),
            ("taladrado", taladros, 208),
        ):
            linea(
                "taladrina",
                nombre + "_l",
                unidades,
                litros * CONCENTRACION_TALADRINA[i],
                VOLUMENES_TALADRINA_ANO[i],
                172.48 / 20,
            )
        for puesto, litros in (("CUL-03", 1480), ("TAP-03", 500), ("OP-120", 780)):
            linea(
                "lavado",
                puesto,
                parque[puesto],
                litros * CONCENTRACION_LAVADO[i],
                CAMBIOS_LAVADO_ANO[i],
                82.89 / 20,
            )
        for circuito, cajas in consumo["paquetes_100"].items():
            linea("membranas_sup03", "pet_47_5um_" + circuito, 1, cajas, 1, PRECIO_PET_CAJA)
        # Una calibración externa al año por hipótesis.
        linea(
            "calibracion_externa", "rugosimetro", rugosimetros, 1, 1, PRECIO_CALIBRACION_RUGOSIMETRO
        )
        for partida in partidas.values():
            partida["eur_ano"] = round(sum(x["eur_ano"] for x in partida["lineas"].values()), 2)
        total = round(sum(p["eur_ano"] for p in partidas.values()), 2)
        escenarios[extremo] = {
            "partidas": partidas,
            "eur_ano": total,
        }
    minimo = escenarios["min"]["partidas"]

    def sensibilidad(base, razon):
        alternativo = round(base * razon, 2)
        return {
            "base_eur_ano": base,
            "alternativo_eur_ano": alternativo,
            "delta_eur_ano": round(alternativo - base, 2),
        }

    sensibilidades = {
        "vida_filtro_5_a_3_anos": sensibilidad(
            minimo["repuestos"]["lineas"]["kit_filtro_estandar"]["eur_ano"],
            VIDA_ANOS[0] / VIDA_ANOS[1],
        ),
        "vida_husillo_10_a_5_anos": sensibilidad(
            minimo["repuestos"]["lineas"]["reconstruccion_husillo_vmc"]["eur_ano"],
            VIDA_HUSILLO_ANOS[0] / VIDA_HUSILLO_ANOS[1],
        ),
        "vida_portaherramientas_5_a_3_anos": sensibilidad(
            minimo["portaherramientas"]["eur_ano"], VIDA_ANOS[0] / VIDA_ANOS[1]
        ),
        "concentracion_taladrina_5_a_10_pct": sensibilidad(
            minimo["taladrina"]["eur_ano"], CONCENTRACION_TALADRINA[1] / CONCENTRACION_TALADRINA[0]
        ),
        "volumenes_taladrina_2_a_3": sensibilidad(
            minimo["taladrina"]["eur_ano"], VOLUMENES_TALADRINA_ANO[1] / VOLUMENES_TALADRINA_ANO[0]
        ),
        "concentracion_lavado_2_a_6_pct": sensibilidad(
            minimo["lavado"]["eur_ano"], CONCENTRACION_LAVADO[1] / CONCENTRACION_LAVADO[0]
        ),
        "cambios_lavado_4_a_12": sensibilidad(
            minimo["lavado"]["eur_ano"], CAMBIOS_LAVADO_ANO[1] / CAMBIOS_LAVADO_ANO[0]
        ),
    }
    return {
        "nivel": 3,
        "fecha_consulta": "2026-12-12",
        "alcance": "Preventivo externo de todo el parque valorado y cesta parcial de reposición.",
        "activos_plan": plan["activos_totales"],
        "activos_plan_con_capex": valorados,
        "activos_plan_sin_capex_publico": {"OP-15": sin_capex_op15},
        "auxiliares_sin_horas_asignadas": {
            "iniciales": sum(
                p["unidades"] for p in especial["base"]["lineas"] if p["familia"] == "planta"
            ),
            "adicionales_sup03": sum(p["unidades"] for p in especial["sup03"]["equipos"].values()),
        },
        "escenarios": escenarios,
        "sensibilidades_independientes": sensibilidades,
        "membranas_sup03": membranas,
        "t300_fuera_total": sensibilidad_t300(manutencion["CUL01_CELDA"], series_ano),
    }


if __name__ == "__main__":
    datos.save(DESTINO, calcular())
