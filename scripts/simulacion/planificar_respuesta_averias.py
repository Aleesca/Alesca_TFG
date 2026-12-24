"""Horas que puede perder ``OP-20`` o ``TAP-03`` en una avería y tiempos límite de cada respaldo.

Simula años de la planta base con una parada de duración creciente en las semillas críticas y se queda
con la mayor que conserva el margen reservado a las paradas semanales. Con esa pérdida admisible calcula
cuándo debe producir el respaldo y cuándo hay que pedir el lavado externo. Repite el ensayo con un
técnico de mantenimiento menos por turno, en ``/cov3``.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/planificar_respuesta_averias.py
"""

import almacen_datos as datos
import comprobar_reposicion as reposicion
import ensayar_fase2_huecos as fase2
import ensayar_prueba_conjunta as conjunta

DESTINO = "data/fabricacion/resultados/respuesta-averias.json"
PERDIDAS_H = tuple(range(8, 37, 4))
# Antes de agosto la parada acaba con la admisión en OP-20 y empieza una hora antes en TAP-03.
FIN_ADMISION_AGOSTO_H = 3464
# Plazo habitual que publica un taller de lavado, con la fábrica abierta las 24 h.
PLAZO_LAVADO_EXTERNO_H = 48


def inicio_h(maquina, instante, horas):
    if instante == "preagosto":
        return FIN_ADMISION_AGOSTO_H - (horas if maquina == "OP20" else 1)
    if instante == "mitad":
        return fase2.INSTANTES_H["mitad"]
    return fase2.FIN_LLEGADAS_MIN_H - horas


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
        for maquina in fase2.MAQUINAS_AVERIA
        for horas in PERDIDAS_H
        for instante in ("mitad", "preagosto", "cierre")
        for semilla in fase2.SEMILLAS
    ]


def perdida_admisible(filas, maquina, minimo_h):
    """Mayor parada ensayada que, como todas las menores, conserva ``minimo_h`` en todos sus casos."""
    admisible = 0
    for horas in PERDIDAS_H:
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
    parte = reposicion.lavado_tapa_en_cul03()
    cambio = reposicion.CAMBIO_RESPALDO_H
    resumen = {}
    for criterio, minimo in (("con_paradas_semanales", conjunta.COTA_SEMANAL_H), ("solo_plazo", 0.0)):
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
            },
        }
    return {"parte_tapa_en_cul03": parte, "cambio_respaldo_h": cambio, **resumen}


if __name__ == "__main__":
    fase2.ejecutar(casos(), DESTINO)
    fase2.ejecutar(casos(), DESTINO, bloque="cov3", mantenimiento="cov3")
    documento = datos.load(DESTINO)
    for registro in (documento, documento["cov3"]):
        registro["respuesta"] = resumir(registro["casos"].values())
        print(registro["respuesta"])
    datos.save(DESTINO, documento, ensure_ascii=False, indent=2)
