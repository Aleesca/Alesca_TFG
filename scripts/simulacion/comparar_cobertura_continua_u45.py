"""Compara oleadas y cobertura continua con las mismas entradas y semillas."""

import json

import almacen_datos as datos
import ensayar_capacidad_reparto_u45 as ensayo
import piloto_integrado_u45 as piloto
import reparto_u45 as diseno
from simulacion_estocastica.muestreo import flujos

DESTINO = "data/fabricacion/resultados/comparacion-cobertura-continua-u45.json"
PIEZAS = 1800
SEMILLAS = ensayo.SEMILLAS


def calcular():
    resultados = {}
    for continua in (False, True):
        clave = "continua" if continua else "anterior"
        resultados[clave] = []
        for semilla in SEMILLAS:
            entradas = list(ensayo.configurar_entradas(
                diseno.DOTACION, diseno.ZONA_POR_RECURSO, semilla=semilla,
                relevo_lavado=diseno.RELEVO_LAVADO, cobertura_continua=continua,
            ))
            entradas[2] = 3600 / diseno.CADENCIA
            politica = ensayo._preparar_politica(entradas[1])
            resumen, _, _ = piloto._correr(
                tuple(entradas), PIEZAS, politica, next(flujos(semilla, 1))
            )
            resultados[clave].append({"semilla": semilla, **resumen})
    return {"piezas_por_familia": PIEZAS, "semillas": list(SEMILLAS),
            "cadencia_pz_h": diseno.CADENCIA, "dotacion": diseno.DOTACION,
            "zonas": diseno.ZONA_POR_RECURSO, "mantenimiento": "cov4, 70/30",
            "casos": resultados}


if __name__ == "__main__":
    informe = calcular()
    datos.save(DESTINO, informe, ensure_ascii=False)
    print(json.dumps(informe, ensure_ascii=False))
