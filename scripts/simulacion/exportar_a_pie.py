"""Exporta al simulador los caminos a pie entre puestos, con la regla que usa el motor.

Cada puesto guarda el nodo siguiente desde cualquier otro, así que sirve para todos los turnos.
"""

import json

import numpy as np

import almacen_datos as datos
import calcular_recorridos_a_pie as pie
import distribucion_elegida

DESTINO = datos.ROOT / "build/u45/app/ui/a_pie.json"
# Medio cuerpo: quien camina no roza las esquinas de las máquinas.
SEPARACION_M = 0.3


def calcular():
    elementos = distribucion_elegida.cargar()["layout"]["elementos"]
    implantacion = datos.load(pie.IMPLANTACION)
    filas = pie.puestos(elementos, implantacion, datos.load(pie.FICHAS))
    suelo = pie.suelo_transitable(elementos, implantacion, filas)
    nodos, tramos, metros, _ = pie.red_a_pie(
        suelo.buffer(-SEPARACION_M, join_style="mitre"),
        np.array([(f["x_m"], f["y_m"]) for f in filas]),
    )
    tramos = np.where(np.eye(len(nodos), dtype=bool), np.inf, tramos)
    return {
        "nodos": nodos.round(3).tolist(),
        # La máquina del plano identifica el puesto. Su nodo es el de su misma posición en la lista.
        "maquinas": [f["maquina"] for f in filas],
        "siguiente": [(tramos + metros[:, i]).argmin(axis=1).tolist() for i in range(len(filas))],
    }


if __name__ == "__main__":
    DESTINO.write_text(json.dumps(calcular(), separators=(",", ":")), encoding="utf-8")
    print(DESTINO)
