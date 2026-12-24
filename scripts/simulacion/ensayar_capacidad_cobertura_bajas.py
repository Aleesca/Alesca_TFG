"""Capacidad en saturación con cobertura continua y bajas por competencia.

Repite el nivel 1 del reparto adoptado, con los mismos buffers, cadencia y
semillas, descontando las bajas netas del escenario de plazo. El ensayo sin
bajas permanece en ``capacidad-cobertura-continua-p08.json``.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_cobertura_bajas.py
"""

from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import ensayar_capacidad_reparto as ensayo
import reparto as diseno
import validar_plazo_reparto as plazo

DESTINO = "data/fabricacion/resultados/capacidad-cobertura-continua-bajas.json"
PIEZAS = 36_000
SEMILLAS = ensayo.SEMILLAS


def main():
    ventana_h = (ensayo.VENTANA_INICIO_H, min(576, int(PIEZAS / ensayo.CADENCIA_ENTRADA / 8) * 8))
    resultados = {}
    with ProcessPoolExecutor(max_workers=len(SEMILLAS)) as pool:
        futuros = [
            pool.submit(
                ensayo._correr_replica,
                semilla,
                PIEZAS,
                ventana_h,
                bajas_turnos=plazo.bajas_turnos(semilla),
            )
            for semilla in SEMILLAS
        ]
        for futuro in as_completed(futuros):
            semilla, por_familia = futuro.result()
            resultados[semilla] = por_familia
    informe = ensayo._resumir_caso(
        diseno.DOTACION,
        None,
        PIEZAS,
        SEMILLAS,
        ventana_h,
        resultados,
        diseno.CADENCIA,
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
