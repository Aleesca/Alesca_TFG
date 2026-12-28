"""Horas que puede perder ``OP-20`` o ``TAP-03`` en una avería y tiempos límite de cada respaldo.

Simula años de la planta base con una parada de duración creciente en las semillas críticas y se queda
con la mayor que conserva el margen reservado a las paradas semanales. Con esa pérdida admisible calcula
cuándo debe producir el respaldo y cuándo hay que pedir el lavado externo. Repite el ensayo con un
técnico de mantenimiento menos por turno, en ``/cov3``. En ``/doble_op20`` se averían los dos tornos de
pistas y una de las ``OP-100`` hace su trabajo.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/planificar_respuesta_averias.py
"""

import almacen_datos as datos
import comprobar_reposicion as reposicion
import ensayar_averias_y_preventivo as ensayo_anual
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
from simulador import planta

DESTINO = "data/fabricacion/resultados/respuesta-averias.json"
PERDIDAS_H = tuple(range(8, 37, 4))
# Antes de agosto la parada acaba con la admisión en OP-20 y empieza una hora antes en TAP-03.
FIN_ADMISION_AGOSTO_H = (
    ensayo_anual.corte_anual.cierre._calendario_anual()["horas_pre_agosto"]
    - planta.ANTELACION_CIERRE_S / 3600
)
# Plazo habitual que publica un taller de lavado, con la fábrica abierta las 24 h.
PLAZO_LAVADO_EXTERNO_H = 48
# Plazo que se exige en el contrato, para no depender de CUL-03.
PLAZO_LAVADO_CONTRATADO_H = 24
OP100 = "torno_extremos_OP100"
# Doble avería: la reserva también falla y una OP-100, ya preparada, pasa a tornear pistas.
CAMBIO_OP100_H = 4
# Desde la segunda avería hasta que vuelve un torno de pistas. Después la OP-100 recupera lo suyo.
VUELTA_TORNO_H = (24, 48, 96)


def inicio_h(maquina, instante, horas):
    if instante == "preagosto":
        return FIN_ADMISION_AGOSTO_H - (horas if maquina == "OP20" else 1)
    if instante == "mitad":
        return ensayo_anual.INSTANTES_H["mitad"]
    return ensayo_anual.FIN_LLEGADAS_MIN_H - horas


def casos():
    return [
        {
            "ensayo": "averia",
            "clave": f"{maquina}_{horas}h_{instante}_s{semilla}",
            "semilla": semilla,
            "maquina": maquina,
            "duracion_h": horas,
            "instante": instante,
            "inicio_h": inicio_h(maquina, instante, horas),
        }
        for maquina in ensayo_anual.MAQUINAS_AVERIA
        for horas in PERDIDAS_H
        for instante in ("mitad", "preagosto", "cierre")
        for semilla in ensayo_anual.SEMILLAS
    ]


def paradas_doble(inicio, horas):
    """``OP-20`` pierde los dos cambios seguidos; la planta tiene una ``OP-100`` menos hasta reponerla."""
    cambio = reposicion.CAMBIO_RESPALDO_H
    return [
        [ensayo_anual.OP20, 0, inicio - cambio, cambio + CAMBIO_OP100_H],
        [OP100, 1, inicio, horas + CAMBIO_OP100_H],
    ]


def casos_doble():
    return [
        {
            "ensayo": "doble_averia",
            "clave": f"doble_OP20_{horas}h_{instante}_s{semilla}",
            "semilla": semilla,
            "maquina": "doble_OP20",
            "duracion_h": horas,
            "instante": instante,
            "paradas_h": paradas_doble(inicio_h("OP20", instante, horas), horas),
        }
        for horas in VUELTA_TORNO_H
        for instante in ("mitad", "preagosto", "cierre")
        for semilla in ensayo_anual.SEMILLAS
    ]


def simular_doble(caso):
    pausa = ensayo_anual.corte_anual.cierre._calendario_anual()["pausa_calendario_s"]
    return ensayo_anual.simular_caso(
        caso,
        cambios={
            "paradas_extra": tuple(
                (
                    recurso,
                    unidad,
                    ensayo_anual.piloto.aplicar_pausa(h * 3600.0, pausa),
                    duracion * 3600.0,
                )
                for recurso, unidad, h, duracion in caso["paradas_h"]
            )
        },
    )


def perdida_admisible(filas, maquina, minimo_h):
    """Mayor parada ensayada que, como todas las menores, conserva ``minimo_h`` en todos sus casos."""
    admisible = 0
    for horas in sorted(
        {f["caso"]["duracion_h"] for f in filas if f["caso"]["maquina"] == maquina}
    ):
        margenes = [
            f["margen_h"]
            for f in filas
            if f["caso"]["maquina"] == maquina and f["caso"]["duracion_h"] == horas
        ]
        if any(m is None or m < minimo_h for m in margenes):
            break
        admisible = horas
    return admisible


def resumir(filas):
    parte = planta.lavado_tapa_en_cul03()
    cambio = reposicion.CAMBIO_RESPALDO_H
    resumen = {}
    for criterio, minimo in (
        ("con_paradas_semanales", fiab.cota_semanal_h()),
        ("solo_plazo", 0.0),
    ):
        op20, tap03 = (perdida_admisible(filas, m, minimo) for m in ("OP20", "TAP03"))
        # Con CUL-03 lavando su parte desde el cambio.
        cubierta = cambio + max(0, tap03 - cambio) / (1 - parte)
        resumen[criterio] = {
            "margen_minimo_h": minimo,
            "OP20": {"perdida_admisible_h": op20, "reaccion_si_falla_la_reserva_h": op20 - cambio},
            "TAP03": {
                "perdida_admisible_h": tap03,
                "averia_cubierta_con_cul03_h": cubierta,
                "pedir_lavado_externo_antes_de_h": cubierta - PLAZO_LAVADO_EXTERNO_H,
                "pedir_lavado_contratado_sin_cul03_antes_de_h": tap03 - PLAZO_LAVADO_CONTRATADO_H,
            },
        }
    return {"parte_tapa_en_cul03": parte, "cambio_respaldo_h": cambio, **resumen}


if __name__ == "__main__":
    ensayo_anual.ejecutar(casos(), DESTINO)
    ensayo_anual.ejecutar(casos(), DESTINO, bloque="cov3", mantenimiento="cov3")
    ensayo_anual.ejecutar(casos_doble(), DESTINO, simular_doble, bloque="doble_op20")
    documento = datos.load(DESTINO)
    for registro in (documento, documento["cov3"]):
        registro["respuesta"] = resumir(registro["casos"].values())
        print(registro["respuesta"])
    doble = documento["doble_op20"]
    doble["respuesta"] = {
        "cambio_op100_h": CAMBIO_OP100_H,
        **{
            f"vuelta_torno_{criterio}_h": perdida_admisible(
                doble["casos"].values(), "doble_OP20", minimo
            )
            for criterio, minimo in (
                ("con_paradas_semanales", fiab.cota_semanal_h()),
                ("solo_plazo", 0.0),
            )
        },
    }
    print(doble["respuesta"])
    datos.save(DESTINO, documento)
