"""Contraste preliminar P07 de relevo y capacidad; salida JSON sin guardar."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for carpeta in ("infra", "plantilla", "fabricacion"):
    sys.path.insert(0, str(ROOT / carpeta))
import almacen_datos as datos
import calcular_aparcamiento_operativo as parking
import comprobar_mandos_u45 as mandos_u45
import costes_manutencion_u45 as manutencion
import dimensionar_relevistas_u45 as rel
import estructura_ingenieria_u45 as ingenieria
import estructura_servicios_u45 as servicios
import validar_sup08 as sup


def cola_duchas(n, desfases, entrega, capacidad=None):
    # Cota optimista: 16 cabinas intercambiables, sin reparto por sexo.
    # La espera ocupa el vestuario y retrasa la salida y el paso por tornos.
    import heapq

    f = sup.FASES_MIN
    duchas = (
        capacidad
        if capacidad is not None
        else sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)["duchas_total"]
    )
    if duchas < 1:
        raise ValueError("La capacidad de duchas debe ser positiva")
    libres = [-1000] * duchas
    heapq.heapify(libres)
    espera = {}
    vestuario_salida = {}
    salida = {}
    abandono = []
    llegada_recinto = []
    espera_max = 0
    for i in sorted(range(n), key=lambda x: desfases[x % len(desfases)]):
        fin_puesto = desfases[i % len(desfases)]
        llegada = (
            fin_puesto
            + sup.FASES_MIN["marcha_vestuario_puesto"]
            + sup.FASES_MIN["vestuario_antes_ducha"]
        )
        inicio = max(llegada, heapq.heappop(libres))
        fin = inicio + sup.FASES_MIN["ducha"]
        heapq.heappush(libres, fin)
        espera_max = max(espera_max, inicio - llegada)
        for t in range(llegada, inicio):
            espera[t] = espera.get(t, 0) + 1
        for t in (
            list(range(fin_puesto + f["marcha_vestuario_puesto"], llegada))
            + list(range(llegada, inicio))
            + list(range(fin, fin + f["vestuario_despues_ducha"]))
        ):
            vestuario_salida[t] = vestuario_salida.get(t, 0) + 1
        t_salida = fin + f["vestuario_despues_ducha"]
        salida[t_salida] = salida.get(t_salida, 0) + 1
        abandono.append(t_salida + f["vestuario_a_aparcamiento"])
    combinado = dict(vestuario_salida)
    for i in range(n):
        puesto = desfases[i % len(desfases)] - (10 if i < entrega else 0)
        inicio = puesto - f["marcha_vestuario_puesto"] - f["vestuario_entrada"]
        llegada_recinto.append(inicio - f["aparcamiento_a_vestuario"])
        for t in range(inicio, puesto - f["marcha_vestuario_puesto"]):
            combinado[t] = combinado.get(t, 0) + 1
    return {
        "punta_recinto_con_aparcamiento": max(
            sum(t >= llegada for llegada in llegada_recinto)
            + sum(t < fin for fin in abandono)
            for t in range(min(llegada_recinto), max(abandono) + 1)
        ),
        "punta_vestuario_total": max(combinado.values()),
        "vestuario_entrantes_y_salientes": sup.requisitos_vestuario(
            max(combinado.values())
        ),
        "espera_max_min": espera_max,
        "max_personas_esperando_vestuario": max(espera.values(), default=0),
        "punta_vestuario_salientes": max(vestuario_salida.values()),
        "salidas_min_max": max(salida.values()),
        "ultima_salida_min": max(salida),
        "limite": "Cota optimista sin separación por sexo; todos se duchan.",
    }


def calcular():
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    base = sum(
        (
            p02["hipotesis"]["puestos_directos"],
            p02["hipotesis"]["puestos_indirectos_cov4"],
            p02["totales"]["relevistas_por_turno"],
        )
    )
    ing = ingenieria.calcular()["recomendacion"]["personas"]
    refuerzo = ingenieria.calcular()["arranque_unico"][
        "refuerzo_temporal_personas_si_un_ano"
    ]
    s = servicios.calcular()["p07"]
    oficina = ing + s["puestos_oficina_propios"]
    limpieza = servicios.calcular()["limpieza"]
    opciones = manutencion.calcular()["casos"]
    nominas_mando = mandos_u45.calcular()["opciones"]
    cuadro = datos.load(
        p02["base_nomina"]["clave"].split("#")[0],
        pointer=p02["base_nomina"]["clave"].split("#")[1],
    )
    vieja = (
        cuadro["roles"]["manutencion"]["personas_nomina"]
        + p02["grupos"]["conductores"]["nomina_reserva_ausencias"]["personas_nomina"]
    )
    casos = {}
    for mandos, (alternativa, dato) in (
        (m, a) for m in (6, 10) for a in opciones.items()
    ):
        grupos = dato["grupos"].values()
        turnos_manutencion = sum(
            g["titulares_por_turno"] + g["relevistas_por_turno"] for g in grupos
        )
        nomina_manutencion = sum(
            g["titulares_nomina_con_reserva"]["personas_nomina"]
            + g["nomina_reserva_ausencias"]["personas_nomina"]
            for g in dato["grupos"].values()
        )
        turno_sin_limpieza = (
            base
            - p02["grupos"]["conductores"]["titulares_por_turno"]
            - p02["grupos"]["conductores"]["relevistas_por_turno"]
            + turnos_manutencion
            + mandos
        )
        n = turno_sin_limpieza + limpieza["presencia_por_turno"][0]
        relevistas = rel.desfases_turno(
            [g["relevistas_por_turno"] for k, g in p02["grupos"].items() if k != "conductores"]
            + [g["relevistas_por_turno"] for g in grupos]
        )
        escenarios = {}
        for nombre, desfases, entrega in [
            (
                "escalonado",
                sup.DESFASES_RELEVO_MIN,
                sum(sup.ENTREGA_PRESENCIAL.values()),
            ),
            (
                "ocho_grupos",
                tuple(range(-35, 36, 10)),
                sum(sup.ENTREGA_PRESENCIAL.values()),
            ),
            ("coincidencia", (0,), n),
        ]:
            personas = sup.desfases_personas(n, desfases, relevistas)
            punta = sup.simular_relevo(n, entrega, 10, personas)["punta_simultanea"]
            vest = sup.requisitos_vestuario(punta["vestuario"])
            cola = cola_duchas(n, personas, entrega)
            capacidad_tornos = sup.TORNOS_POR_SENTIDO * sup.PERSONAS_POR_TORNO_MIN
            escenarios[nombre] = {
                "desfases_min": list(desfases),
                "desfases_relevistas_min": relevistas,
                "punta_sin_cola_ducha": punta,
                "vestuario_m2": vest,
                "deficit_duchas_simultaneas": max(
                    0,
                    punta["ducha"]
                    - sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO)["duchas_total"],
                ),
                "entradas_tornos_capacidad": capacidad_tornos,
                "tornos_margen_entrada": capacidad_tornos
                - punta["entradas_por_minuto"],
                "tornos_margen_salida_con_cola": capacidad_tornos
                - cola["salidas_min_max"],
                "cola_duchas_optimista": cola,
                "parking_sin_visitas": {
                    str(a): {
                        "operacion": math.ceil(
                            (
                                cola["punta_recinto_con_aparcamiento"]
                                + oficina
                                + s["vigilancia_simultanea"]
                            )
                            * a
                        ),
                        "arranque": math.ceil(
                            (
                                cola["punta_recinto_con_aparcamiento"]
                                + oficina
                                + refuerzo
                                + s["vigilancia_simultanea"]
                            )
                            * a
                        ),
                    }
                    for a in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR)
                },
            }
        aparcamiento = {}
        # Se supone el turno de limpieza completo por cada turno y una plaza por visita.
        for alpha in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR):
            demanda = (
                math.ceil((2 * n + oficina + s["vigilancia_simultanea"]) * alpha)
                + s["visitantes_simultaneos_hipotesis"]
            )
            aparcamiento[str(alpha)] = {
                "demanda": demanda,
                "relevo_14h_sin_visitas": demanda
                - s["visitantes_simultaneos_hipotesis"],
                "dia_visitas_sin_solape": math.ceil(
                    (n + oficina + s["vigilancia_simultanea"]) * alpha
                )
                + s["visitantes_simultaneos_hipotesis"],
                "margen_273": 273 - demanda,
                "margen_274": 274 - demanda,
                "margen_334": 334 - demanda,
            }
        arranque = {
            str(a): math.ceil(
                (2 * n + oficina + refuerzo + s["vigilancia_simultanea"]) * a
            )
            + s["visitantes_simultaneos_hipotesis"]
            for a in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR)
        }
        caso = {
            "parking_arranque_12_temporales": arranque,
            "turno_taquilla_asumido": n,
            "taquillas": {
                "taller_p02_sin_manutencion": p02["totales"][
                    "personas_nomina_total_reserva"
                ]
                - vieja,
                "manutencion_p05": nomina_manutencion,
                "mandos": nominas_mando[str(mandos)]["nomina"]["personas_nomina"],
                "limpieza": limpieza["nomina_propia"],
                "capacidad": math.ceil(
                    3 * sup.SUP08_ENVOLVENTE_TURNO * sup.TAQUILLAS_ROTACION
                ),
            },
            "presencia_por_turno": [
                turno_sin_limpieza
                + l
                + s["vigilancia_simultanea"]
                + (oficina if i < 2 else 0)
                + (s["visitantes_simultaneos_hipotesis"] if i == 0 else 0)
                for i, l in enumerate(limpieza["presencia_por_turno"])
            ],
            "comedor": {
                "servicios_disponibles": sup.COMEDOR_SERVICIOS_MAX,
                "demanda_mañana_sin_visitas": n + oficina,
                "demanda_arranque": n
                + oficina
                + ingenieria.calcular()["arranque_unico"][
                    "refuerzo_temporal_personas_si_un_ano"
                ],
                "margen_operacion": sup.COMEDOR_SERVICIOS_MAX - n - oficina,
                "margen_arranque": sup.COMEDOR_SERVICIOS_MAX - n - oficina - refuerzo,
            },
            "oficina": oficina,
            "dotacion_taller": {
                "requerida": sup.dotacion_fija(n),
                "existente": sup.dotacion_fija(sup.SUP08_ENVOLVENTE_TURNO),
            },
            "presencia_turno_con_visitas_y_garita": n
            + oficina
            + s["vigilancia_simultanea"]
            + s["visitantes_simultaneos_hipotesis"],
            "relevo": escenarios,
            "parking": aparcamiento,
        }
        caso["taquillas"]["demanda"] = sum(
            caso["taquillas"][k]
            for k in (
                "taller_p02_sin_manutencion",
                "manutencion_p05",
                "mandos",
                "limpieza",
            )
        )
        caso["taquillas"]["margen"] = (
            caso["taquillas"]["capacidad"] - caso["taquillas"]["demanda"]
        )
        caso["taquillas"]["contrata"] = {
            "demanda_sin_limpieza": caso["taquillas"]["demanda"]
            - limpieza["nomina_propia"],
            "personal_contrata_a_confirmar": True,
        }
        casos.setdefault(str(mandos), {"alternativas": {}})["alternativas"][
            alternativa
        ] = caso
    plantas = {}
    for nombre, cantidad in (("operacion", ing), ("arranque", ing + refuerzo)):
        # Recepción tiene un puesto PB; RR. HH. ocupa P2, los demás servicios P3.
        ing_p2 = min(21, cantidad)
        puestos = {
            "P2": ing_p2 + 1,
            "P3": cantidad - ing_p2 + s["puestos_oficina_propios"] - 2,
        }
        aseos = sup.aseos_oficinas(puestos)
        plantas[nombre] = {
            "puestos": {"PB": 1, **puestos},
            "puestos_capacidad": {"PB": 1, "P2": 22, "P3": 19},
            "puestos_margen": {
                "PB": 0,
                "P2": 22 - puestos["P2"],
                "P3": 19 - puestos["P3"],
            },
            "aseos": aseos,
            "aseos_area_disponible_m2": {"P2": 50, "P3": 45},
            "aseos_inodoros_existentes": {"P2": 5, "P3": 3},
            "visitas_en_p2": s["visitantes_simultaneos_hipotesis"],
        }
    return {
        "casos": casos,
        "oficinas_por_planta": plantas,
        "limites": "Cota de mañana; limpieza propia o externa ocupa vestuario y taquilla propia. Vigilancia en garita se cuenta en el recinto y no en vestuario. Las puntas sin cola no acreditan el relevo. No se ha modelado reparto por sexo en la cola ni uso real de duchas. Las opciones de P05 son escenarios no seleccionados y requieren validar rutas y cobertura. La demanda de parking de reserva supone coincidencia completa y visitas simultáneas.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
