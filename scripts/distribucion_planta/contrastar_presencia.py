"""Contraste preliminar de presencia, relevo y capacidad de SUP-08; salida JSON sin guardar."""

import heapq
import json
import math
from collections import Counter

import almacen_datos as datos
import calcular_aparcamiento_operativo as parking
import comprobar_mandos as mandos_mod
import costes_manutencion as manutencion
import dimensionar_relevistas as rel
import estructura_ingenieria as ingenieria
import estructura_servicios as servicios
import validar_sup08 as sup

# Dotación de mandos adoptada; el contraste incluye también la reducida.
MANDOS_POR_TURNO = 10
MANDOS_CONTRASTADOS = (6, MANDOS_POR_TURNO)
ANTICIPO_ENTREGA_MIN = 10
DESFASES_OCHO_GRUPOS = tuple(range(-35, 36, 10))
# Recepción tiene un puesto en PB; Recursos Humanos ocupa P2 y los demás servicios P3.
OFICINAS = {
    "P2": {"puestos": 22, "aseos_m2": 50, "inodoros": 5},
    "P3": {"puestos": 19, "aseos_m2": 45, "inodoros": 3},
}


def nomina_base(caso_relevistas):
    """Cuadro de personal del que parte el dimensionado de relevistas."""
    documento, puntero = caso_relevistas["base_nomina"]["clave"].split("#")
    return datos.load(documento, pointer=puntero)


def personas_turno(grupos):
    return sum(g["titulares_por_turno"] + g["relevistas_por_turno"] for g in grupos)


def nomina_conductores(caso_relevistas):
    """Personas de manutención del cuadro base, a las que sustituye el grupo de manutención dimensionado."""
    return (
        nomina_base(caso_relevistas)["roles"]["manutencion"]["personas_nomina"]
        + caso_relevistas["grupos"]["conductores"]["nomina_reserva_ausencias"]["personas_nomina"]
    )


def desfases_relevistas(caso_relevistas, grupos_manutencion):
    """Desfases de los relevistas de taller y de manutención, sin el grupo de conductores sustituido."""
    return rel.desfases_turno(
        [
            g["relevistas_por_turno"]
            for k, g in caso_relevistas["grupos"].items()
            if k != "conductores"
        ]
        + [g["relevistas_por_turno"] for g in grupos_manutencion.values()]
    )


def turno_taller(caso_relevistas, grupos_manutencion, mandos):
    """Personas por turno sin limpieza: base, manutención dimensionada en vez de conductores y mandos."""
    return (
        caso_relevistas["hipotesis"]["puestos_directos"]
        + caso_relevistas["hipotesis"]["puestos_indirectos_cov4"]
        + caso_relevistas["totales"]["relevistas_por_turno"]
        - personas_turno([caso_relevistas["grupos"]["conductores"]])
        + personas_turno(grupos_manutencion.values())
        + mandos
    )


def repartir_por_sexo(n, desfases, relevistas, entrega, fraccion):
    """Desfases y entregas presenciales de hombres y de mujeres, en ese orden."""
    hombres = math.ceil(n * fraccion)
    relevistas_h = round(len(relevistas) * hombres / n)
    entrega_h = round(entrega * hombres / n)
    return (
        (sup.desfases_personas(hombres, desfases, relevistas[:relevistas_h]), entrega_h),
        (
            sup.desfases_personas(n - hombres, desfases, relevistas[relevistas_h:]),
            entrega - entrega_h,
        ),
    )


def duchas_por_sexo(dotacion):
    """Duchas de cada vestuario con la accesible."""
    return dotacion["duchas_h"] + 1, dotacion["duchas_m"] + 1


def pasar_por_ducha(personas, duchas):
    """Llegada, inicio y fin de ducha de cada saliente, atendidos por orden de salida."""
    if duchas < 1:
        raise ValueError("La capacidad de duchas debe ser positiva")
    libres = [-1000] * duchas
    turnos = []
    for desfase in sorted(personas):
        llegada = (
            desfase
            + sup.FASES_MIN["marcha_vestuario_puesto"]
            + sup.FASES_MIN["vestuario_antes_ducha"]
        )
        inicio = max(llegada, heapq.heappop(libres))
        fin = inicio + sup.FASES_MIN["ducha"]
        heapq.heappush(libres, fin)
        turnos.append((llegada, inicio, fin))
    return turnos


def llegadas_recinto(personas, entrega):
    """Minuto en que llega al aparcamiento cada entrante; los ``entrega`` primeros se anticipan."""
    previo = sum(
        sup.FASES_MIN[f]
        for f in ("marcha_vestuario_puesto", "vestuario_entrada", "aparcamiento_a_vestuario")
    )
    return [
        d - (ANTICIPO_ENTREGA_MIN if i < entrega else 0) - previo for i, d in enumerate(personas)
    ]


def punta_recinto(llegadas, abandonos):
    """Máximo de personas a la vez entre las que llegan y las que todavía no se han ido."""
    return max(
        sum(t >= llegada for llegada in llegadas) + sum(t < fin for fin in abandonos)
        for t in range(min(llegadas), max(abandonos) + 1)
    )


def cola_duchas(n, desfases, entrega, capacidad=None):
    """Cota optimista del relevo con cabinas intercambiables, sin reparto por sexo.

    La espera ocupa el vestuario y retrasa la salida y el paso por tornos.
    """
    f = sup.FASES_MIN
    if capacidad is None:
        capacidad = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)["duchas_total"]
    personas = [desfases[i % len(desfases)] for i in range(n)]
    esperando, vestuario, salidas = Counter(), Counter(), Counter()
    espera_max = 0
    for llegada, inicio, fin in pasar_por_ducha(personas, capacidad):
        salida = fin + f["vestuario_despues_ducha"]
        espera_max = max(espera_max, inicio - llegada)
        esperando.update(range(llegada, inicio))
        vestuario.update(range(llegada - f["vestuario_antes_ducha"], inicio))
        vestuario.update(range(fin, salida))
        salidas[salida] += 1
    punta_salientes = max(vestuario.values())
    llegadas = llegadas_recinto(personas, entrega)
    for llegada in llegadas:
        entrada = llegada + f["aparcamiento_a_vestuario"]
        vestuario.update(range(entrada, entrada + f["vestuario_entrada"]))
    punta_total = max(vestuario.values())
    return {
        "punta_recinto_con_aparcamiento": punta_recinto(
            llegadas, [t + f["vestuario_a_aparcamiento"] for t in salidas.elements()]
        ),
        "punta_vestuario_total": punta_total,
        "vestuario_entrantes_y_salientes": sup.requisitos_vestuario(punta_total),
        "espera_max_min": espera_max,
        "max_personas_esperando_vestuario": max(esperando.values(), default=0),
        "punta_vestuario_salientes": punta_salientes,
        "salidas_min_max": max(salidas.values()),
        "ultima_salida_min": max(salidas),
        "limite": "Cota optimista sin separación por sexo; todos se duchan.",
    }


def contrastar_relevo(n, relevistas, diurnos, refuerzo):
    """Puntas de vestuario, duchas, tornos y aparcamiento con cada escalonamiento del relevo."""
    entrega_parcial = sum(sup.ENTREGA_PRESENCIAL.values())
    duchas = sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)["duchas_total"]
    tornos = sup.TORNOS_POR_SENTIDO * sup.PERSONAS_POR_TORNO_MIN
    escenarios = {}
    for nombre, desfases, entrega in (
        ("escalonado", sup.DESFASES_RELEVO_MIN, entrega_parcial),
        ("ocho_grupos", DESFASES_OCHO_GRUPOS, entrega_parcial),
        ("coincidencia", (0,), n),
    ):
        personas = sup.desfases_personas(n, desfases, relevistas)
        punta = sup.simular_relevo(n, entrega, ANTICIPO_ENTREGA_MIN, personas)["punta_simultanea"]
        cola = cola_duchas(n, personas, entrega)
        presentes = cola["punta_recinto_con_aparcamiento"] + diurnos
        escenarios[nombre] = {
            "desfases_min": list(desfases),
            "desfases_relevistas_min": relevistas,
            "punta_sin_cola_ducha": punta,
            "vestuario_m2": sup.requisitos_vestuario(punta["vestuario"]),
            "deficit_duchas_simultaneas": max(0, punta["ducha"] - duchas),
            "entradas_tornos_capacidad": tornos,
            "tornos_margen_entrada": tornos - punta["entradas_por_minuto"],
            "tornos_margen_salida_con_cola": tornos - cola["salidas_min_max"],
            "cola_duchas_optimista": cola,
            "parking_sin_visitas": {
                str(a): {
                    "operacion": math.ceil(presentes * a),
                    "arranque": math.ceil((presentes + refuerzo) * a),
                }
                for a in parking.ALPHAS
            },
        }
    return escenarios


def contrastar_oficinas(ingenieros, refuerzo, servicio):
    """Puestos y aseos de oficinas por planta, en operación y durante el arranque."""
    plantas = {}
    for nombre, cantidad in (("operacion", ingenieros), ("arranque", ingenieros + refuerzo)):
        ing_p2 = min(OFICINAS["P2"]["puestos"] - 1, cantidad)
        puestos = {
            "P2": ing_p2 + 1,
            "P3": cantidad - ing_p2 + servicio["puestos_oficina_propios"] - 2,
        }
        plantas[nombre] = {
            "puestos": {"PB": 1, **puestos},
            "puestos_capacidad": {"PB": 1, **{p: o["puestos"] for p, o in OFICINAS.items()}},
            "puestos_margen": {
                "PB": 0,
                **{p: o["puestos"] - puestos[p] for p, o in OFICINAS.items()},
            },
            "aseos": sup.aseos_oficinas(puestos),
            "aseos_area_disponible_m2": {p: o["aseos_m2"] for p, o in OFICINAS.items()},
            "aseos_inodoros_existentes": {p: o["inodoros"] for p, o in OFICINAS.items()},
            "visitas_en_p2": servicio["visitantes_simultaneos_hipotesis"],
        }
    return plantas


def calcular():
    caso_relevistas = datos.load(rel.DESTINO)["zonas_separadas"]
    ing = ingenieria.calcular()
    ingenieros = ing["recomendacion"]["personas"]
    refuerzo = ing["arranque_unico"]["refuerzo_temporal_personas_si_un_ano"]
    estructura = servicios.calcular()
    s, limpieza = estructura["p07"], estructura["limpieza"]
    oficina = ingenieros + s["puestos_oficina_propios"]
    diurnos = oficina + s["vigilancia_simultanea"]
    visitas = s["visitantes_simultaneos_hipotesis"]
    opciones = manutencion.calcular()["casos"]
    nominas_mando = mandos_mod.calcular()["opciones"]
    taller_sin_manutencion = caso_relevistas["totales"][
        "personas_nomina_total_reserva"
    ] - nomina_conductores(caso_relevistas)
    casos = {}
    for mandos in MANDOS_CONTRASTADOS:
        alternativas = {}
        for alternativa, dato in opciones.items():
            grupos = dato["grupos"]
            turno_sin_limpieza = turno_taller(caso_relevistas, grupos, mandos)
            n = turno_sin_limpieza + limpieza["presencia_por_turno"][0]
            aparcamiento, arranque = {}, {}
            # Se supone el turno de limpieza completo por cada turno y una plaza por visita.
            for alpha in parking.ALPHAS:
                relevo = math.ceil((2 * n + diurnos) * alpha)
                demanda = relevo + visitas
                aparcamiento[str(alpha)] = {
                    "demanda": demanda,
                    "relevo_14h_sin_visitas": relevo,
                    "dia_visitas_sin_solape": math.ceil((n + diurnos) * alpha) + visitas,
                    "margen_273": parking.PLAZAS_CON_ACERA - demanda,
                    "margen_274": parking.PLAZAS_BANDA_SUR - demanda,
                    "margen_334": parking.PLAZAS_BANDA_AMPLIADA - demanda,
                }
                arranque[str(alpha)] = math.ceil((2 * n + diurnos + refuerzo) * alpha) + visitas
            demanda_taquillas = {
                "taller_p02_sin_manutencion": taller_sin_manutencion,
                "manutencion_p05": sum(
                    g[k]["personas_nomina"]
                    for g in grupos.values()
                    for k in ("titulares_nomina_con_reserva", "nomina_reserva_ausencias")
                ),
                "mandos": nominas_mando[str(mandos)]["nomina"]["personas_nomina"],
                "limpieza": limpieza["nomina_propia"],
            }
            taquillas = sum(demanda_taquillas.values())
            capacidad = math.ceil(3 * sup.SUP08_ENVOLVENTE_TURNO * sup.TAQUILLAS_ROTACION)
            alternativas[alternativa] = {
                "parking_arranque_12_temporales": arranque,
                "turno_taquilla_asumido": n,
                "taquillas": {
                    **demanda_taquillas,
                    "capacidad": capacidad,
                    "demanda": taquillas,
                    "margen": capacidad - taquillas,
                    "contrata": {
                        "demanda_sin_limpieza": taquillas - limpieza["nomina_propia"],
                        "personal_contrata_a_confirmar": True,
                    },
                },
                "presencia_por_turno": [
                    turno_sin_limpieza
                    + limpiadores
                    + s["vigilancia_simultanea"]
                    + (oficina if i < 2 else 0)
                    + (visitas if i == 0 else 0)
                    for i, limpiadores in enumerate(limpieza["presencia_por_turno"])
                ],
                "comedor": {
                    "servicios_disponibles": sup.COMEDOR_SERVICIOS_MAX,
                    "demanda_mañana_sin_visitas": n + oficina,
                    "demanda_arranque": n + oficina + refuerzo,
                    "margen_operacion": sup.COMEDOR_SERVICIOS_MAX - n - oficina,
                    "margen_arranque": sup.COMEDOR_SERVICIOS_MAX - n - oficina - refuerzo,
                },
                "oficina": oficina,
                "dotacion_taller": {
                    "requerida": sup.dotacion_fija(n),
                    "existente": sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO),
                },
                "presencia_turno_con_visitas_y_garita": n + diurnos + visitas,
                "relevo": contrastar_relevo(
                    n, desfases_relevistas(caso_relevistas, grupos), diurnos, refuerzo
                ),
                "parking": aparcamiento,
            }
        casos[str(mandos)] = {"alternativas": alternativas}
    return {
        "casos": casos,
        "oficinas_por_planta": contrastar_oficinas(ingenieros, refuerzo, s),
        "limites": "Cota de mañana; limpieza propia o externa ocupa vestuario y taquilla propia. Vigilancia en garita se cuenta en el recinto y no en vestuario. Las puntas sin cola no acreditan el relevo. No se ha modelado reparto por sexo en la cola ni uso real de duchas. Las opciones de P05 son escenarios no seleccionados y requieren validar rutas y cobertura. La demanda de parking de reserva supone coincidencia completa y visitas simultáneas.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
