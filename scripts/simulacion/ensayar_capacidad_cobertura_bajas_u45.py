"""Capacidad en saturación de U-45 con cobertura continua y bajas por competencia.

Repite el nivel 1 del reparto adoptado, con los mismos buffers, cadencia y
semillas, descontando las bajas netas del escenario de plazo. El ensayo sin
bajas permanece en ``capacidad-cobertura-continua-p08.json``.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_cobertura_bajas_u45.py
"""

from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import ensayar_capacidad_reparto_u45 as ensayo
import piloto_integrado_u45 as piloto
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos

DESTINO = "data/fabricacion/resultados/capacidad-cobertura-continua-bajas-u45.json"
PIEZAS = 36_000
SEMILLAS = ensayo.SEMILLAS


def correr_replica(semilla):
    entradas = list(
        ensayo.configurar_entradas(
            diseno.DOTACION,
            diseno.ZONA_POR_RECURSO,
            semilla=semilla,
            relevo_lavado=diseno.RELEVO_LAVADO,
            cobertura_continua=True,
        )
    )
    entradas[3]["bajas_turnos"] = plazo.bajas_turnos(semilla)
    resumen, _, _ = piloto._correr(
        tuple(entradas),
        PIEZAS,
        ensayo._preparar_politica(entradas[1]),
        next(flujos(semilla, 1)),
    )
    cortes = {round(fila["hora"]): fila for fila in resumen["cortes"]}
    inicio, fin = ensayo.VENTANA_INICIO_H, min(576, int(PIEZAS / ensayo.CADENCIA_ENTRADA / 8) * 8)
    if inicio not in cortes or fin not in cortes:
        raise RuntimeError(f"No se obtuvieron cortes completos en {inicio} y {fin} h")
    por_familia = {
        familia: {
            "salidas_ventana": cortes[fin]["salidas"][familia]
            - cortes[inicio]["salidas"][familia],
            "caudal_pz_h": (
                cortes[fin]["salidas"][familia] - cortes[inicio]["salidas"][familia]
            )
            / (fin - inicio),
        }
        for familia in det.FAMILIAS
    }
    return semilla, por_familia


def main():
    resultados = {}
    with ProcessPoolExecutor(max_workers=len(SEMILLAS)) as pool:
        futuros = [pool.submit(correr_replica, semilla) for semilla in SEMILLAS]
        for futuro in as_completed(futuros):
            semilla, por_familia = futuro.result()
            resultados[semilla] = por_familia
    informe = ensayo._resumir_caso(
        "propuesto",
        diseno.DOTACION,
        diseno.ZONA_POR_RECURSO,
        diseno.RELEVO_LAVADO,
        PIEZAS,
        SEMILLAS,
        (ensayo.VENTANA_INICIO_H, min(576, int(PIEZAS / ensayo.CADENCIA_ENTRADA / 8) * 8)),
        resultados,
        diseno.CADENCIA,
        True,
    )
    informe["con_bajas"] = True
    informe["escenario_bajas"] = plazo.ESCENARIO
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(
        f"Registrado {DESTINO}: sostiene {informe['sostiene_admision']}, "
        f"reserva {informe['alcanza_reserva']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
