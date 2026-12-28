"""Traslado de los vacíos de terminado de ALM-ENT a ALM-PT: preformas, inmovilizado y retráctiles.

Repite el balance de reposición con más bastidores de preforma por familia y dos cortes de 48 h sin
camiones, con las colas anuales ya guardadas del reparto elegido con la disponibilidad base, y el
DES de colas de almacén con los ciclos de vacíos en su nueva zona. Solo simula un año de producción
por cada escenario de averías de la sensibilidad.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/evaluar_traslado_vacios_alm_pt.py
"""

import math
from functools import partial

import almacen_datos as datos
import colas_almacen as colas
import comprobar_reposicion as repo
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_prueba_conjunta as conjunta
import paralelo
import servicio_manutencion as servicio
from simulador import planta
from simulador.puertas import CITA, FAMILIA, HASTA_FIN

DESTINO = "data/fabricacion/resultados/traslado-vacios-alm-pt.json"
COSTES = "results/costes/costes-preformas-v300000.json"
CLAVE_COSTE = {"culata": "culata", "tapa": "tapa_culata", "cigüeñal": "ciguenal"}
ENTREGAS = "data/fabricacion/resultados/entregas-cliente.json"
AVERIAS_POR_TIPO = "data/fabricacion/resultados/averias-por-tipo.json"
# Escenarios de averías cuya peor cola de preformas se lleva al balance: registro y casos de donde
# sale la semilla, escenario y mantenimiento.
SENSIBILIDADES = {
    "a996_largas": (
        repo.PLAZO_59,
        "/bloque_averias_largas_59/casos",
        repo.corte_anual.piloto.CASO_AVERIAS_LARGAS["id"],
        "cov4",
    ),
    "a996_medidas": (AVERIAS_POR_TIPO, "/escenarios/A996_medidas/casos", "A996_medidas", "cov4"),
    "a990_medidas": (AVERIAS_POR_TIPO, "/escenarios/A990_medidas/casos", "A990_medidas", "cov4"),
    "a980_medidas_preventivo": (
        AVERIAS_POR_TIPO,
        "/escenarios/A980_medidas_preventivo/casos",
        "A980_medidas",
        "cov4_vent",
    ),
}

CORTE_H = 48
# Mismas jornadas de inicio que los dos cortes de la prueba conjunta.
JORNADAS = tuple(j for j, _ in conjunta.CORTES_PREFORMAS)
FIRME_H = 48
# Argumentos de ``Puertas.evaluar`` en cada supuesto.
MODOS = {
    "retenidos": {},
    "cancelados": {"cancelados": True},
    "cancelados_con_envios_firmes": {"cancelados": True, "firme_h": FIRME_H},
}
NOMINAL = repo.muelles.ESCENARIOS[0]
ESCENARIOS = {e.id: e for e in (NOMINAL, repo.ESTRES)}
# Minuto productivo en que empieza el cierre de agosto.
CIERRE_MIN = int(repo.corte_anual.cierre._calendario_anual()["pausa_calendario_s"][0] / 3600) * 60
HORAS_BASTIDOR = repo.PIEZAS / repo.diseno.CADENCIA
# La reserva adoptada añade al mínimo sin pérdida una hora de consumo de cada familia.
MARGEN_BASTIDORES = math.ceil(1.0 / HORAS_BASTIDOR)
# Bastidores adicionales por familia que se ensayan siempre, además de los mínimos hallados.
ESTIMACIONES = (30, 40, 114, 123)

FACTORES = colas.FACTORES[:2]
CONFIGURACIONES = {
    "2+2": (2, 2, False),
    "1+3": (1, 3, False),
    "pool_4": (2, 2, True),
    "pool_4_base_1+3": (1, 3, True),
    "2+3": (2, 3, False),
}


# --- Balance de reposición -------------------------------------------------------------------


def con_adicional(niveles, adicional):
    """Niveles con ``adicional`` bastidores más, comunes o por familia."""
    if isinstance(adicional, int):
        adicional = dict.fromkeys(niveles, adicional)
    return {f: n + adicional[f] for f, n in niveles.items()}


def vacios_terminado():
    """Bastidores vacíos de producto terminado en circulación."""
    corrientes = repo.bastidores_por_corriente()
    return sum(n for c, n in corrientes.items() if c.startswith("vacios_terminado"))


def corte(inicio_min):
    return (inicio_min, inicio_min + CORTE_H * 60)


def saldos_minimos(puertas, modo, cortes):
    """Menor saldo liberado de cada familia con un plan de cortes."""
    return puertas.evaluar([cortes], **MODOS[modo])[0][0].tolist()


def inicios_corte(minutos):
    """Horas enteras en que puede empezar un corte sin salirse del año ni cruzar el cierre de agosto.

    Uno que lo cruzara gastaría parte de sus 48 h con la fábrica y los proveedores parados.
    """
    return [
        i for i in range(0, minutos - CORTE_H * 60 + 1, 60) if not i < CIERRE_MIN < i + CORTE_H * 60
    ]


def barrer(tarea, modos=tuple(MODOS)):
    """Menor saldo liberado de cada familia y minuto de inicio del corte que lo causa, por modo."""
    entregas, cola, niveles, escenario = tarea
    puertas = repo.preparar_puertas(repo.balances(entregas, cola, niveles), niveles, escenario)
    inicios = inicios_corte(puertas.minutos)
    salida = {}
    for modo in modos:
        saldos, _ = puertas.evaluar([[corte(i)] for i in inicios], **MODOS[modo])
        salida[modo] = {
            f: (int(s.min()), inicios[s.argmin()])
            for f, s in zip(repo.COLAS, saldos.T, strict=True)
        }
    return salida


def entregas_retenidas(entregas, bases, puertas, cortes):
    """Entregas con el fin de descarga que les deja la cola de las puertas tras los ``cortes``."""
    familias = list(repo.COLAS)
    fines = {
        (familias[int(camion[FAMILIA])], camion[CITA]): entrada + camion[HASTA_FIN]
        for _, entrada, camion, *_ in puertas.visitas_retenidos(cortes)
    }
    salida = {}
    for f, tabla in entregas.items():
        tabla = tabla.copy()
        for i, (cita, cantidad) in enumerate(zip(tabla[:, 0], bases[f]["cantidades"], strict=True)):
            if (f, float(cita)) in fines:
                tabla[i, 1] = fines[f, float(cita)] - cita - repo._descarga_extra(cantidad)
        salida[f] = tabla
    return salida


def ensayar(tarea, criticos):
    """Saldos en los cortes críticos y en los de la prueba conjunta, y ocupación de ALM-ENT."""
    entregas, cola, niveles, escenario = tarea
    pareja = [corte(j * repo.MIN_DIA) for j in JORNADAS]
    peor = [corte(min(criticos["cancelados"].values())[1])]
    ocupacion, recuperacion, saldos = {}, {}, {}
    for nombre, contar in (("consumo_real", True), ("envios_firmes", False)):
        bases = repo.balances(entregas, cola, niveles, contar_cola=contar)
        puertas = repo.preparar_puertas(bases, niveles, escenario)
        if contar:
            for modo in MODOS:
                saldos[modo] = {
                    "peor_instante": [
                        saldos_minimos(puertas, modo, [corte(criticos[modo][f][1])])[k]
                        for k, f in enumerate(repo.COLAS)
                    ],
                    **{
                        f"j{j}": saldos_minimos(puertas, modo, [c])
                        for j, c in zip(JORNADAS, pareja, strict=True)
                    },
                    "ambos": saldos_minimos(puertas, modo, pareja),
                }
        maximos = [repo.ocupados_max(bases)]
        for cortes in (pareja, peor):
            jornadas = [(a / repo.MIN_DIA, CORTE_H) for a, _ in cortes]
            tablas = {
                "retenidos": entregas_retenidas(entregas, bases, puertas, cortes),
                "cancelados": {f: repo.cancelar_entregas(e, jornadas) for f, e in entregas.items()},
            }
            for modo, tabla in tablas.items():
                balances = repo.balances(tabla, cola, niveles, contar_cola=contar)
                maximos.append(repo.ocupados_max(balances))
                if contar:
                    dias = max(
                        repo._dias_hasta_recuperar(bases[f], b, cortes[-1][1])
                        for f, b in balances.items()
                    )
                    recuperacion[modo] = max(recuperacion.get(modo, 0), dias)
        ocupacion[nombre] = max(maximos)
    return {
        "saldos": saldos,
        "ocupados_max_conjunto": ocupacion,
        "dias_recuperacion_max": recuperacion,
    }


def perdida_h(saldos):
    """Horas de admisión que pierde un corte: el mayor déficit de bastidores de cualquier familia."""
    return max(0, -min(saldos)) * HORAS_BASTIDOR


def dos_cortes(saldos):
    """Pérdida por corte y total de los dos cortes, en el peor instante y en las jornadas del ensayo."""
    peor = perdida_h(saldos["peor_instante"])
    ensayo = {f"j{j}": perdida_h(saldos[f"j{j}"]) for j in JORNADAS}
    return {
        "peor_instante": {"por_corte_h": peor, "total_h": len(JORNADAS) * peor},
        "jornadas_prueba_conjunta": {"por_corte_h": ensayo, "total_h": sum(ensayo.values())},
    }


def _minimos(listas):
    return [min(x) for x in zip(*listas, strict=True)]


def bastidores_necesarios(saldos, margen_h=0.0):
    """Adicional común mínimo para que la suma de déficits de los cortes quepa en ``margen_h``.

    ``saldos`` da el menor saldo de cada corte sin adicional; un bastidor más por familia los sube en uno.
    """
    adicional = 0
    while sum(max(0, -s - adicional) for s in saldos) * HORAS_BASTIDOR > margen_h:
        adicional += 1
    return adicional


def inmovilizado(adicional, precios):
    """Valor de los bastidores adicionales, llenos, a precio base de preforma."""
    if isinstance(adicional, int):
        adicional = dict.fromkeys(precios, adicional)
    familias = {f: round(n * repo.PIEZAS * precios[f], 2) for f, n in adicional.items()}
    return {"por_familia_eur": familias, "total_eur": round(sum(familias.values()), 2)}


def resumir_nivel(adicional, ensayos, precios, huecos):
    """Reúne las réplicas y colas de un nivel: ``ensayos`` va por semilla."""
    por_semilla = {
        s: {
            modo: dos_cortes(
                {c: _minimos(r["saldos"][modo][c] for r in filas) for c in filas[0]["saldos"][modo]}
            )
            for modo in MODOS
        }
        for s, filas in ensayos.items()
    }
    todas = [r for filas in ensayos.values() for r in filas]
    saldos = {
        modo: {
            c: dict(zip(repo.COLAS, _minimos(r["saldos"][modo][c] for r in todas), strict=True))
            for c in todas[0]["saldos"][modo]
        }
        for modo in MODOS
    }
    ocupados = {
        k: max(r["ocupados_max_conjunto"][k] for r in todas)
        for k in todas[0]["ocupados_max_conjunto"]
    }
    return {
        "adicional_por_familia": adicional,
        "liberados_min": saldos,
        "horas_admision_perdidas": {
            modo: dos_cortes({c: list(v.values()) for c, v in saldos[modo].items()})
            for modo in MODOS
        },
        "horas_admision_perdidas_por_semilla": por_semilla,
        "ocupados_max_conjunto": ocupados,
        "huecos": huecos,
        "cabe_alm_ent": max(ocupados.values()) <= huecos,
        "dias_recuperacion_max": {
            m: max(r["dias_recuperacion_max"][m] for r in todas)
            for m in todas[0]["dias_recuperacion_max"]
        },
        "inmovilizado": inmovilizado(adicional, precios),
    }


def minimos(base, margen_h):
    """Adicional común mínimo por criterio, con el peor modo de corte de todas las semillas."""
    salida = {}
    for criterio in ("peor_instante", "jornadas_prueba_conjunta"):
        filas = {}
        for modo, saldos in base["liberados_min"].items():
            if criterio == "peor_instante":
                cortes = [min(saldos["peor_instante"].values())] * len(JORNADAS)
            else:
                cortes = [min(saldos[f"j{j}"].values()) for j in JORNADAS]
            filas[modo] = {
                "sin_perdida": bastidores_necesarios(cortes),
                "dentro_del_margen": bastidores_necesarios(cortes, margen_h),
            }
        salida[criterio] = {
            "por_modo": filas,
            **{k: max(x[k] for x in filas.values()) for k in ("sin_perdida", "dentro_del_margen")},
        }
    return salida


def ajustar_por_familia(pool, tareas, necesarios):
    """Sube solo las familias que lo necesitan hasta que ningún corte deja un saldo negativo.

    Con niveles distintos cambia la familia que entra primero en las puertas, así que se vuelve a barrer.
    """
    while True:
        filas = list(pool.map(partial(barrer, modos=("retenidos",)), tareas(necesarios)))
        faltan = {f: max(0, -min(r["retenidos"][f][0] for r in filas)) for f in necesarios}
        if not any(faltan.values()):
            return necesarios, filas
        necesarios = {f: n + faltan[f] for f, n in necesarios.items()}


def trayectorias():
    """Años guardados del reparto elegido (base, semillas críticas) y la semilla de cola máxima."""
    casos = {
        str(c["caso"]["semilla"]): c
        for c in datos.load(conjunta.DESTINO, pointer="/casos").values()
        if c["caso"].get("emergencia") is None
        and tuple(c["caso"]["zonas"]) == conjunta.personal.ELEGIDO
        and c["caso"]["a_t"] == conjunta.BASE
    }
    refs = [
        c
        for c in datos.load(repo.CIERRE, pointer="/casos").values()
        if c["caso"].get("ensayo") == "referencia" and c.get("cola_horaria_piezas")
    ]
    if refs:
        peor_cola = max(refs, key=lambda c: c["espera_alm_ent_simultanea_max"])
        casos.setdefault(str(peor_cola["caso"]["semilla"]), peor_cola)
    return casos


def sensibilidad(pool, descargas, niveles, adoptada, precios, huecos, origen):
    """Balance de ALM-ENT con la reserva adoptada y la peor cola simultánea de un escenario."""
    registro, puntero, escenario_id, mantenimiento = origen
    casos = datos.load(registro, pointer=puntero)
    peor_clave, peor_fila = max(
        casos.items(),
        key=lambda kv: kv[1].get("espera_alm_ent_simultanea_max") or 0,
    )
    semilla = int(peor_fila["semilla"])
    with repo.corte_anual.piloto.capturar() as captura:
        fila = fiab.simular_ano(
            {
                "reparto": fiab.REPARTO_BASE,
                "semilla": semilla,
                "mantenimiento": mantenimiento,
                "escenario": escenario_id,
            }
        )
    cola = repo.leer_colas({"cola_horaria_piezas": repo.cola_horaria(captura["resultado"])})
    niveles = con_adicional(niveles, adoptada)
    estres = repo.ESTRES.id
    tareas = [(descargas[estres, r], cola, niveles, repo.ESTRES) for r in range(repo.REPLICAS)]
    criticos = list(pool.map(barrer, tareas))
    ensayos_replicas = list(pool.map(ensayar, tareas, criticos))
    resumen = resumir_nivel(adoptada, {str(semilla): ensayos_replicas}, precios, huecos)
    # Los mismos retrasos de muelle, sin los cortes de 48 h.
    con_cola, sin_cola = (
        [repo.balances(entregas, cola, niveles, contar_cola=contar) for entregas, *_ in tareas]
        for contar in (True, False)
    )
    liberados = {f: min(int(b[f]["liberados"].min()) for b in con_cola) for f in repo.COLAS}
    ocupados = {
        "consumo_real": max(map(repo.ocupados_max, con_cola)),
        "envios_firmes": max(map(repo.ocupados_max, sin_cola)),
    }
    return {
        "clave_origen": peor_clave,
        "semilla": semilla,
        "espera_alm_ent_simultanea_max_piezas": fila["espera_alm_ent_simultanea_max"],
        "espera_alm_ent_simultanea_max_bastidores": fila[
            "espera_alm_ent_simultanea_max_bastidores"
        ],
        "cola_max_bastidores_por_familia": {
            f: -(-max(serie) // repo.PIEZAS) for f, serie in cola.items()
        },
        "sin_cortes_s4": {
            "liberados_min": liberados,
            "sin_rotura": min(liberados.values()) >= 0,
            "ocupados_max_conjunto": ocupados,
            "cabe_alm_ent": max(ocupados.values()) <= huecos,
        },
        "con_cortes_48h_s4": resumen,
    }


def analizar_reposicion(pool, futuros_descargas):
    niveles, huecos, _ = repo.niveles_y_huecos()
    precios = {
        f: datos.load(COSTES, pointer=f"/familias/{c}/preforma_conformada/base/eur_preforma")
        for f, c in CLAVE_COSTE.items()
    }
    casos = trayectorias()
    series = {s: repo.leer_colas(c) for s, c in casos.items()}
    restos = {
        s: c.get("margen_sobre_cota_semanal_h", c["margen_h"] - fiab.cota_semanal_h())
        for s, c in casos.items()
    }
    margen = max(0.0, min(restos.values()))  # Sin margen, ningún corte puede perder admisión.
    descargas = {}
    for futuro in futuros_descargas:
        descargas |= futuro.result()
    claves = [(s, r) for s in series for r in range(repo.REPLICAS)]
    estres = repo.ESTRES.id

    def tareas(adicional, esc=estres):
        n = con_adicional(niveles, adicional)
        return [(descargas[esc, r], series[s], n, ESCENARIOS[esc]) for s, r in claves]

    def ensayar_nivel(adicional, criticos, esc=estres):
        por_semilla = {s: [] for s in series}
        for (s, _), fila in zip(
            claves, pool.map(ensayar, tareas(adicional, esc), criticos), strict=True
        ):
            por_semilla[s].append(fila)
        return resumir_nivel(adicional, por_semilla, precios, huecos)

    barridos = {esc: list(pool.map(barrer, tareas(0, esc))) for esc in ESCENARIOS}
    base = ensayar_nivel(0, barridos[estres])
    minimo = minimos(base, margen)
    buscados = {minimo[c][k] for c in minimo for k in ("sin_perdida", "dentro_del_margen")}
    # El nivel anterior a cada mínimo comprueba que no sobra ningún bastidor.
    ensayados = sorted({*ESTIMACIONES, *buscados, *(k - 1 for k in buscados if k > 0)} - {0})
    ensayos = {"0": base} | {str(k): ensayar_nivel(k, barridos[estres]) for k in ensayados}

    necesarios = {
        f: max(0, -min(fila[m][f][0] for fila in barridos[estres] for m in MODOS))
        for f in repo.COLAS
    }
    necesarios, retenidos = ajustar_por_familia(pool, tareas, necesarios)
    criticos = [b | r for b, r in zip(barridos[estres], retenidos, strict=True)]
    ajustado = ensayar_nivel(necesarios, criticos)
    adoptada = {f: n + MARGEN_BASTIDORES for f, n in necesarios.items()}

    descargas_estres = {k: v for k, v in descargas.items() if k[0] == estres}
    averias = {
        nombre: pool.submit(
            repo.averia_maquina_unica,
            descargas_estres,
            con_adicional(niveles, adoptada),
            huecos,
            respaldos,
        )
        for nombre, respaldos in (
            ("sin_respaldo", None),
            ("con_respaldo", {"cigüeñal": 1.0, "tapa": planta.lavado_tapa_en_cul03()}),
        )
    }
    nominal = ensayar_nivel(0, barridos[NOMINAL.id], NOMINAL.id)
    return {
        "hipotesis": {
            "corte_h": CORTE_H,
            "jornadas_prueba_conjunta": list(JORNADAS),
            "aviso_h": repo.AVISO_H,
            "envios_firmes_h": FIRME_H,
            "replicas_muelles": repo.REPLICAS,
            "niveles_actuales": niveles,
            "huecos_preformas_actuales": huecos - vacios_terminado(),
            "huecos_preformas_tras_traslado": huecos,
            "resto_sobre_cota_semanal_h": restos,
            "precio_base_eur_preforma": precios,
            "valor_bastidor_por_familia_eur": round(repo.PIEZAS * sum(precios.values()), 2),
        },
        "minimos_S4": minimo,
        "minimos_nominal": minimos(nominal, margen),
        "adicional_comun_max_por_espacio": {
            k: (huecos - n) // len(repo.COLAS) for k, n in base["ocupados_max_conjunto"].items()
        },
        "ensayos_S4": ensayos,
        "ensayo_nominal_sin_adicional": nominal,
        "ajuste_por_familia_S4": ajustado,
        "reserva_adoptada_S4": ensayar_nivel(adoptada, criticos),
        "averias_con_reserva_adoptada": {k: v.result() for k, v in averias.items()},
        **{
            f"sensibilidad_{nombre}": sensibilidad(
                pool, descargas_estres, niveles, adoptada, precios, huecos, origen
            )
            for nombre, origen in SENSIBILIDADES.items()
        },
    }


# --- Espacio en ALM-PT -----------------------------------------------------------------------


def espacio_alm_pt(alm):
    """Ocupación de ALM-PT con los vacíos, para la reserva adoptada y para la expedición en agosto."""
    simulado = datos.load(
        ENTREGAS, pointer="/reserva_con_series_simuladas/cliente_valladolid_235/simulados"
    )
    vacios = vacios_terminado()
    familias = len(repo.COLAS)
    pt = alm["alm_pt"]
    total, netos = pt["capacidad_bastidores"], pt["huecos_netos_tras_pd_nivel1"]
    llenos = {
        "parada_conjunta_adoptada": simulado["pico_alm_pt_con_reserva_comun_bastidores"]
        - simulado["reserva_comun_bastidores"]
        + repo.corte_anual.RESERVA_CLIENTE,
        "expedicion_en_agosto_sensibilidad": pt["huecos_minimos_requeridos"] // familias,
    }
    return {
        "vacios_trasladados": vacios,
        "huecos_totales": total,
        "huecos_netos": netos,
        "casos": {
            k: {
                "llenos_max_por_familia": n,
                "ocupados_max": familias * n + vacios,
                "huecos_netos_libres": netos - familias * n - vacios,
                "ocupacion_pct": round(100 * (familias * n + vacios) / total, 2),
                "cabe": familias * n + vacios <= netos,
            }
            for k, n in llenos.items()
        },
    }


# --- Retráctiles -----------------------------------------------------------------------------


def flujos(alm, *, trasladar, vacios_preforma):
    """Ciclos anuales de cada zona como ``(corriente, ciclos, segundos, prioritaria)``.

    Los 150.000 ciclos de retornables de ENT son la entrada y la salida de los vacíos del cliente; los
    150.000 de PT son producto terminado lleno. Los vacíos de preforma no están en el dimensionado y
    solo se añaden con ``vacios_preforma``.
    """
    ent, pt = alm["alm_ent"], alm["alm_pt"]
    preformas, vacios, llenos = (
        n // 2
        for n in (
            ent["ciclos_preformas_ano"],
            ent["ciclos_retornables_ano"],
            pt["ciclos_efectivos_ano"],
        )
    )
    zonas = {
        "ent": [
            ("preformas_ubicar", preformas, ent["ciclo_simple_este_taller_s"], False),
            ("preformas_retirar_a_taller", preformas, ent["ciclo_simple_este_taller_s"], True),
        ],
        "pt": [
            ("terminado_ubicar", llenos, pt["ciclo_simple_este_taller_s"], False),
            ("terminado_expedir", llenos, pt["ciclo_simple_muelle_s"], True),
        ],
    }
    if trasladar:
        zonas["pt"] += [
            ("vacios_cliente_ubicar", vacios, pt["ciclo_simple_muelle_s"], False),
            ("vacios_cliente_retirar", vacios, pt["ciclo_simple_este_taller_s"], False),
        ]
    else:
        # El dimensionado da a los dos sentidos el recorrido de muelle.
        zonas["ent"].append(("vacios_cliente", 2 * vacios, ent["ciclo_simple_muelle_s"], False))
    if vacios_preforma:
        zonas["ent"] += [
            ("vacios_preforma_ubicar", preformas, ent["ciclo_simple_este_taller_s"], False),
            ("vacios_preforma_cargar", preformas, ent["ciclo_simple_muelle_s"], False),
        ]
    return zonas


def entradas_colas(base, zonas):
    """Entradas del DES de colas con los ciclos y la mezcla de ``zonas``."""
    viajes, mezcla = {}, {}
    for z, filas in zonas.items():
        total = sum(n for _, n, _, _ in filas)
        segundos = sum(n * s for _, n, s, _ in filas)
        n_alta = sum(n for _, n, _, alta in filas if alta)
        segundos_alta = sum(n * s for _, n, s, alta in filas if alta)
        viajes[z] = total
        mezcla[z] = {
            "ciclo_s": segundos / total,
            "p_alta": n_alta / total,
            "ciclo_alta_s": segundos_alta / n_alta,
            "ciclo_baja_s": (segundos - segundos_alta) / (total - n_alta),
        }
    return base | {"viajes": viajes, "mezcla": mezcla}


def simular_colas(e, distribucion, factor, configuracion, **opciones):
    ent, pt, pool = CONFIGURACIONES[configuracion]
    tablas = [colas.misiones(e, s, distribucion) for s in colas.SEMILLAS]
    return colas.ejecutar(e, tablas, factor, ent, pt, pool=pool, **opciones)


def lanzar_retractiles(pool, alm):
    """Envía al ``pool`` todas las configuraciones y devuelve el registro con sus futuros."""
    base = colas.entradas()
    registro = {}
    for nombre, trasladar, vacios_preforma in (
        ("actual", False, False),
        ("traslado", True, False),
        ("actual_con_vacios_preforma", False, True),
        ("traslado_con_vacios_preforma", True, True),
    ):
        zonas = flujos(alm, trasladar=trasladar, vacios_preforma=vacios_preforma)
        e = entradas_colas(base, zonas)
        registro[nombre] = {
            "ciclos_ano": {z: {c: n for c, n, _, _ in filas} for z, filas in zonas.items()},
            "carga_equivalente_puestos": {
                z: round(sum(n * s for _, n, s, _ in filas) / 3600 / base["apertura_h"], 4)
                for z, filas in zonas.items()
            },
            "colas": {
                d: {
                    str(f): {c: pool.submit(simular_colas, e, d, f, c) for c in CONFIGURACIONES}
                    for f in FACTORES
                }
                for d in ("gauss", "poisson")
            },
        }
        if nombre == "traslado":
            registro[nombre]["ablacion_1+3_gauss"] = {
                str(f): {
                    f"sin_{o}": pool.submit(simular_colas, e, "gauss", f, "1+3", **{o: False})
                    for o in ("relevo", "reserva")
                }
                for f in FACTORES
            }
    return registro


def recoger(nodo):
    """Sustituye cada futuro por su resultado."""
    if isinstance(nodo, dict):
        return {k: recoger(v) for k, v in nodo.items()}
    return nodo.result() if hasattr(nodo, "result") else nodo


def calcular():
    alm = datos.load(servicio.INTRA, pointer="/desglose_cargas_y_flujos/almacenes_5n")
    with paralelo.abrir() as pool:
        descargas = [pool.submit(repo.retrasos_descarga, (e,)) for e in ESCENARIOS]
        retractiles = lanzar_retractiles(pool, alm)
        reposicion = analizar_reposicion(pool, descargas)
        return {
            "alm_pt": espacio_alm_pt(alm),
            "reposicion": reposicion,
            "retractiles": {
                "umbral_pct": 100 * colas.entradas()["umbral"],
                "horizonte_h": colas.HORIZONTE_H,
                "semillas": list(colas.SEMILLAS),
                "situaciones": recoger(retractiles),
            },
        }


def mostrar(r):
    rep = r["reposicion"]
    print("ALM-PT", r["alm_pt"]["casos"])
    print("Mínimos S4", rep["minimos_S4"])
    print("Mínimos nominal", rep["minimos_nominal"])
    print("Máximo por espacio", rep["adicional_comun_max_por_espacio"])
    for x in [
        *rep["ensayos_S4"].values(),
        rep["ajuste_por_familia_S4"],
        rep["reserva_adoptada_S4"],
    ]:
        horas = {
            m: [round(c["total_h"], 2) for c in v.values()]
            for m, v in x["horas_admision_perdidas"].items()
        }
        print(
            x["adicional_por_familia"],
            horas,
            x["ocupados_max_conjunto"],
            x["inmovilizado"]["total_eur"],
        )
    for s, x in r["retractiles"]["situaciones"].items():
        print(s, x["carga_equivalente_puestos"])
        for d, factores in x["colas"].items():
            for f, filas in factores.items():
                for c, y in filas.items():
                    p95 = {z: v["espera_p95_s"] for z, v in y["zonas"].items()}
                    print(" ", d, f, c, y["ocupacion_sobre_capacidad_pct"], p95, y["cumple_umbral"])


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    mostrar(resultado)
