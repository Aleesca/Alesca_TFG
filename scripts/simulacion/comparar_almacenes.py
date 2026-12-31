"""Compara el almacenamiento con las mismas misiones e interfaces en cada alternativa."""

from collections import Counter

import exportar_turno as exportar
import jornada_logistica as logistica
from simulador import motor, planta


def comparar(fallo, escenario):
    entradas = planta.entradas()
    ventana = exportar.jornada(1, entradas[2])
    res = exportar.simular(fallo, ventana, entradas)
    datos = exportar.entradas_logistica(res, entradas[2])
    almacenes = logistica.geometria.almacenes()
    for politica in ("cercania", "preferente", "fija"):
        j = logistica.Jornada(
            *datos, ventana.fin_s + exportar.MARGEN_S, escenario, politica=politica
        ).correr()
        distancia, linea, expedicion = Counter(), 0, 0
        for _, t, _, a, b, medio, _, piezas, _ in j.movimientos:
            if not ventana.inicio_s <= t < ventana.fin_s:
                continue
            if medio == "retractil":
                # Ruta corta entre ejes de pasillo, sin cesiones de paso ni retorno.
                zona, origen, *_ = a.split("/")
                destino = b.split("/")[1]
                alm = almacenes[zona]
                x, u = j.sitios[a][0], j.sitios[b][0]
                metros = abs(x - u)
                if origen != destino:
                    oeste = alm["x_m"] + alm["pasillo_m"] / 2
                    este = alm["x_m"] + alm["ancho_m"] - alm["pasillo_m"] / 2
                    y, v = (logistica.geometria.pasillo_y(alm, int(k)) for k in (origen, destino))
                    metros = abs(y - v) + min(abs(x - e) + abs(u - e) for e in (oeste, este))
                distancia[zona] += metros
            if medio == "mision" and a.startswith("ENT/"):
                linea += piezas
            if b.startswith("CAMION/OUT"):
                expedicion += piezas
        print(
            "avería" if fallo else "normal",
            politica,
            Counter(j.sector.values()),
            "sin hueco desde arranque",
            len(j.sin_hueco),
            "mínimo horizontal (m)",
            {k: round(v) for k, v in distancia.items()},
            "piezas línea y expedición",
            linea,
            expedicion,
            Counter(c for t, c, *_ in j.avisos if ventana.inicio_s <= t < ventana.fin_s),
            flush=True,
        )


if __name__ == "__main__":
    comparar(None, logistica.muelles.ESCENARIOS[0])
    comparar(
        motor.FalloExplicito("centro_tapa", 1, 100_000, 4 * 3600), logistica.muelles.ESCENARIOS[2]
    )
