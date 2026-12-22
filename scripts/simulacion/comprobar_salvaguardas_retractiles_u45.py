"""Salvaguardas del reparto ``1+3`` de retráctiles: respaldo cruzado de ALM-ENT y cortes sin camiones.

El respaldo cruzado se ensaya en el DES de colas con los vacíos del cliente ya en ALM-PT. Para los cortes se
sigue dónde caben los vacíos de preforma sin recogida y qué carga deja en la retráctil de ALM-ENT la
recuperación, con las citas normales a camión completo o al ritmo que admiten las dos puertas.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_salvaguardas_retractiles_u45.py
"""

import json
import math
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import colas_almacen_u45 as colas
import comprobar_reposicion_u45 as repo
import comprobar_reservas_u45 as reservas
import ensayar_personal_ciguenal_u45 as personal
import evaluar_traslado_vacios_alm_pt_u45 as traslado
import replantear_op_in_u45 as op_in
import servicio_manutencion_u45 as servicio

DESTINO = "data/fabricacion/resultados/salvaguardas-retractiles-u45.json"
CORTES_H = (24, 48)
POLIGONO = 2
CITAS_DIA = sum(v.flujo == "IN" for v in repo.muelles.citas_dia())


def posiciones_poligono():
    """Posiciones a una altura en el polígono libre al norte de ALM-ENT, con un pasillo de trabajo."""
    x0, y0, x1, y1 = reservas.geometria()["libres"][POLIGONO].bounds
    # El frente a TRUNK-MID1 queda para el acceso y el cargador ya asignado.
    asignadas = datos.load(reservas.DESTINO, pointer="/cobertura_de_necesidades/asignacion").values()
    x1 = min([x1] + [a["caja"][0] for a in asignadas if a["poligono"] == POLIGONO])
    return int((x1 - x0) / op_in.PASO_CALLE_M) * int((y1 - y0 - op_in.PASILLO_TRABAJO_M) / op_in.PASO_FONDO_M)


def reparto_vacios(horas, por_jornada):
    """Dónde caben los vacíos de un corte: carril de OP-IN, polígono y huecos que libera el consumo."""
    r = op_in.replanteo()
    generados = math.ceil(por_jornada * horas / 24)
    libres = r["posiciones_vacios"] - op_in.ocupacion_carril()["total"]
    carril = min(generados, libres)
    poligono = min(generados - carril, posiciones_poligono())
    return {
        "generados": generados,
        "carril_op_in": carril,
        "poligono_2": poligono,
        "huecos_5n": generados - carril - poligono,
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


def ensayar(e, factor, distribucion, configuracion, respaldo):
    r = traslado.simular_colas(e, distribucion, factor, configuracion, respaldo=respaldo)
    return {
        "ocupacion_pct": r["ocupacion_sobre_capacidad_pct"],
        "espera_p95_s": {z: v["espera_p95_s"] for z, v in r["zonas"].items()},
        "espera_max_h": {z: round(v["espera_max_s"] / 3600, 2) for z, v in r["zonas"].items()},
        "pendientes_medias": {z: v["pendientes_medias"] for z, v in r["zonas"].items()},
        "respaldos_media_720h": r["respaldos_media_720h"],
        "cumple_umbral": r["cumple_umbral"],
    }


def calcular():
    alm = datos.load(servicio.INTRA, pointer="/desglose_cargas_y_flujos_u45/almacenes_5n")
    base = colas.entradas()
    zonas = traslado.flujos(alm, trasladar=True, vacios_preforma=False)
    por_jornada = alm["alm_ent"]["ciclos_preformas_ano"] / 2 / repo.muelles.DIAS_MEDICION
    completo = repo.CARGA_MAX
    visita = repo.visita_dos_puertas_min(repo.ESTRES) + repo._descarga_extra(completo, repo.muelles.MANIP_MIN["IN"])
    camiones = {
        "citas_normales_completas": CITAS_DIA,
        "ritmo_de_las_dos_puertas": repo.PUERTAS_IN * repo.MIN_DIA / visita,
    }
    situaciones = {"marcha_normal": zonas["ent"]} | {
        f"recuperacion_{n}": flujos_recuperacion(alm, c * completo, por_jornada) for n, c in camiones.items()
    }
    entradas = {n: traslado.entradas_colas(base, zonas | {"ent": f}) for n, f in situaciones.items()}
    personal._fijar_nucleos()
    with ProcessPoolExecutor(max_workers=repo.ajuste.PROCESOS_MAX) as pool:
        tareas = {
            n: {
                d: {
                    str(f): {
                        c: pool.submit(ensayar, e, f, d, conf, r)
                        for c, conf, r in (
                            ("1+3", "1+3", False), ("1+3_con_respaldo", "1+3", True), ("2+2", "2+2", False)
                        )
                    }
                    for f in traslado.FACTORES
                }
                for d in ("gauss", "poisson")
            }
            for n, e in entradas.items()
        }
        ensayos = traslado.recoger(tareas)
    vacios = {f"{h}_h": reparto_vacios(h, por_jornada) for h in CORTES_H}
    ganancia = CITAS_DIA * completo - por_jornada
    return {
        "vacios_por_jornada": round(por_jornada, 1),
        "posiciones_poligono_2": posiciones_poligono(),
        "reparto_vacios": vacios,
        "camiones_dia": {n: round(c, 1) for n, c in camiones.items()},
        "jornadas_de_recuperacion_con_citas_normales": {
            k: round(v["generados"] / ganancia, 1) for k, v in vacios.items()
        },
        "retractiles": ensayos,
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(json.dumps(resultado, ensure_ascii=False, indent=1))
