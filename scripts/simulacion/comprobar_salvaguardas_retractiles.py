"""Salvaguardas del reparto ``1+3`` de retráctiles: respaldo cruzado de ALM-ENT y cortes sin camiones.

El respaldo cruzado se ensaya en el DES de colas con los vacíos del cliente ya en ALM-PT. Para los cortes se
sigue dónde caben los vacíos de preforma sin recogida y qué carga deja en la retráctil de ALM-ENT la
recuperación, con las citas normales a camión completo o al ritmo que admiten las dos puertas. También
comprueba el carril de OP-IN con los retrasos de S4 y la reserva adoptada con el ritmo tras un corte.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_salvaguardas_retractiles.py
"""

import json
import math
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import almacen_datos as datos
import colas_almacen as colas
import comprobar_reposicion as repo
import ensayar_personal_ciguenal as personal
import evaluar_traslado_vacios_alm_pt as traslado
import replantear_op_in as op_in
import servicio_manutencion as servicio
import simular_trafico as trafico

DESTINO = "data/fabricacion/resultados/salvaguardas-retractiles.json"
CORTES_H = (24, 48)
CITAS_DIA = repo.RITMO_TRAS_CORTE_DIA // repo.CARGA_MAX
# Horas del turno en que una retráctil de ALM-PT trabaja en ALM-ENT durante una recuperación, fuera de sus pausas.
APOYO_H = ((1.25, 2.25), (5.5, 6.5))


def ensayar_replica(entregas, cola, niveles):
    """Vacíos en suelo según la regla de retirada y reserva tras un corte de 48 h, con una réplica de muelles."""
    suelo = {}
    for regla, adelantar in (
        ("hasta_llenar_el_camion", True),
        ("sin_pasar_de_los_entregados", False),
    ):
        # Los primeros días son el arranque, con todos los bastidores llenos.
        v = np.array(
            [
                repo.balance(
                    entregas[f],
                    cola[f],
                    niveles[f],
                    repo.AVISO_H,
                    adelantar_vacios=adelantar,
                    cupo=repo.cupos_preformas()[f],
                )["vacios"]
                for f in repo.COLAS
            ]
        )[:, 5 * repo.MIN_DIA :]
        total = v.sum(0)
        suelo[regla] = (
            int(total.max()),
            int(v.max()),
            float((total > op_in.replanteo()["posiciones_vacios"]).sum()) / 60,
        )
    cupos = repo.cupos_preformas()
    bases = {
        f: repo.balance(entregas[f], cola[f], niveles[f], repo.AVISO_H, cupo=cupos[f])
        for f in repo.COLAS
    }
    return suelo, repo.barrer_cortes(repo.preparar_puertas(bases, niveles), max(CORTES_H))


def ensayar_reserva(pool):
    """Peor caso de S4 con las semillas críticas (incluida la de cola máxima) y niveles adoptados."""
    base, *_ = repo.niveles_y_huecos(repo.continua.DESTINO)
    adicional = datos.load(
        traslado.DESTINO, pointer="/reposicion/reserva_adoptada_S4/adicional_por_familia"
    )
    niveles = traslado.con_adicional(base, adicional)
    descargas = repo.retrasos_descarga(ids=(repo.ESTRES.id,))
    entregas = [
        {f: descargas[repo.ESTRES.id, r, f] for f in repo.COLAS} for r in range(repo.REPLICAS)
    ]
    colas_ent = [repo.leer_colas(c) for c in traslado.trayectorias().values()]
    tareas = [pool.submit(ensayar_replica, e, c, niveles) for c in colas_ent for e in entregas]
    suelos, cortes = zip(*(t.result() for t in tareas), strict=True)
    corte = repo._peor(cortes)
    return {
        "vacios_en_suelo_max": {
            regla: {
                "total": max(s[regla][0] for s in suelos),
                "por_familia": max(s[regla][1] for s in suelos),
                "horas_ano_sobre_el_carril_media": round(
                    sum(s[regla][2] for s in suelos) / len(suelos), 1
                ),
                "horas_ano_sobre_el_carril_max": round(max(s[regla][2] for s in suelos), 1),
            }
            for regla in suelos[0]
        },
        "corte_48_h_camiones_retenidos": {
            "bastidores_dia_max": repo.RITMO_TRAS_CORTE_DIA,
            "liberados_min": dict(zip(repo.COLAS, corte["liberados_min"], strict=True)),
            "recuperacion_h": round(corte["recuperacion_h"], 1),
        },
    }


def reparto_vacios(horas, por_jornada, en_carril):
    """Dónde caben los vacíos de un corte: carril de OP-IN y huecos de ALM-ENT que libera el consumo."""
    r = op_in.replanteo()
    generados = math.ceil(por_jornada * horas / 24)
    libres = max(0, r["posiciones_vacios"] - en_carril)
    carril = min(generados, libres)
    return {
        "generados": generados,
        "carril_op_in": carril,
        "huecos_5n": generados - carril,
        "huecos_5n_liberados": math.floor(por_jornada * horas / 24),
    }


def flujos_recuperacion(alm, llenos_dia, por_jornada):
    """Ciclos anuales equivalentes de ALM-ENT si se mantuviera ese ritmo diario.

    Cada camión se lleva tantos vacíos como llenos trae y los que no se generan ese día salen de 5N.
    Durante el corte la carga no cambia: se ubica un vacío en lugar de cada lleno que no llega.
    """
    ent, dias = alm["alm_ent"], repo.muelles.DIAS_MEDICION
    este, muelle = ent["ciclo_simple_este_taller_s"], ent["ciclo_simple_muelle_s"]
    return [
        ("llenos_ubicar", llenos_dia * dias, este, False),
        ("llenos_retirar_a_taller", por_jornada * dias, este, True),
        ("vacios_cargar", (llenos_dia - por_jornada) * dias, muelle, False),
    ]


def flota_en_recuperacion(llenos, vacios_5n, horas):
    """Carga de los AGV al absorber la cola, con los vacíos guardados en 5N que vuelven a OP-IN.

    La devolución es un viaje aparte y la hace la subflota de aluminio.
    """
    red = trafico.Red()
    salida = trafico.carga_con_vacios(red, trafico.flujos(), llenos)
    almacen = red.ruta("REC-AL", "ALM-ENT", trafico.ENCADENADO)[-1]
    ida = red.camino(almacen, red.acceso["vacios"])
    tramos = [(ida, trafico.parada_carril_s()), (ida[::-1], 0.0)]
    ciclo = trafico.ventanas_ruta(red, tramos, "alterno", trafico.ENCADENADO)[1]
    return {k: salida[k] for k in ("sin_encadenar", "portapiezas")} | {
        "devolucion_vacios_al_eq": round(vacios_5n * ciclo / (horas * 3600), 4),
        "limite_eq": salida["limite_eq"],
    }


def ensayar(e, factor, distribucion, configuracion, opciones):
    r = traslado.simular_colas(e, distribucion, factor, configuracion, **opciones)
    return {
        "ocupacion_pct": r["ocupacion_sobre_capacidad_pct"],
        "espera_p95_s": {z: v["espera_p95_s"] for z, v in r["zonas"].items()},
        "espera_max_h": {z: round(v["espera_max_s"] / 3600, 2) for z, v in r["zonas"].items()},
        "pendientes_medias": {z: v["pendientes_medias"] for z, v in r["zonas"].items()},
        "respaldos_media_720h": r["respaldos_media_720h"],
        "cumple_umbral": r["cumple_umbral"],
    }


def calcular():
    alm = datos.load(servicio.INTRA, pointer="/desglose_cargas_y_flujos/almacenes_5n")
    base = colas.entradas()
    zonas = traslado.flujos(alm, trasladar=True, vacios_preforma=False)
    por_jornada = len(repo.COLAS) * 24 * repo.diseno.CADENCIA / repo.PIEZAS
    completo = repo.CARGA_MAX
    visita = repo.visita_dos_puertas_min(repo.ESTRES) + repo._descarga_extra(
        completo, repo.muelles.MANIP_MIN["IN"]
    )
    camiones = {
        "citas_normales_completas": CITAS_DIA,
        "ritmo_de_las_dos_puertas": repo.PUERTAS_IN * repo.MIN_DIA / visita,
    }
    situaciones = {"marcha_normal": zonas["ent"]} | {
        f"recuperacion_{n}": flujos_recuperacion(alm, c * completo, por_jornada)
        for n, c in camiones.items()
    }
    apoyo = tuple((a * 3600, b * 3600) for a, b in APOYO_H)
    entradas = {
        n: traslado.entradas_colas(base, zonas | {"ent": f}) for n, f in situaciones.items()
    }
    personal._fijar_nucleos()
    with ProcessPoolExecutor(max_workers=repo.ajuste.PROCESOS_MAX) as pool:
        tareas = {
            n: {
                d: {
                    str(f): {
                        c: pool.submit(ensayar, e, f, d, conf, r)
                        for c, conf, r in (
                            ("1+3", "1+3", {}),
                            ("1+3_con_respaldo", "1+3", {"respaldo": True}),
                            ("1+3_con_respaldo_y_apoyo", "1+3", {"respaldo": True, "apoyo": apoyo}),
                            ("2+2", "2+2", {}),
                        )
                    }
                    for f in traslado.FACTORES
                }
                for d in ("gauss", "poisson")
            }
            for n, e in entradas.items()
        }
        reserva = ensayar_reserva(pool)
        ensayos = traslado.recoger(tareas)
    en_carril = reserva["vacios_en_suelo_max"]["hasta_llenar_el_camion"]["total"]
    vacios = {f"{h}_h": reparto_vacios(h, por_jornada, en_carril) for h in CORTES_H}
    ganancia = CITAS_DIA * completo - por_jornada
    return {
        "vacios_por_jornada": round(por_jornada, 1),
        "reparto_vacios": vacios,
        "camiones_dia": {n: round(c, 1) for n, c in camiones.items()},
        "jornadas_de_recuperacion_con_citas_normales": {
            k: round(v["generados"] / ganancia, 1) for k, v in vacios.items()
        },
        "reserva_adoptada_s4": reserva,
        "flota_en_recuperacion": flota_en_recuperacion(
            CITAS_DIA * completo / por_jornada,
            vacios[f"{max(CORTES_H)}_h"]["huecos_5n"],
            reserva["corte_48_h_camiones_retenidos"]["recuperacion_h"],
        ),
        "retractiles": ensayos,
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(json.dumps(resultado, ensure_ascii=False, indent=1))
