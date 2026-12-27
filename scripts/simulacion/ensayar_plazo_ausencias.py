"""Repite el plazo anual con bajas largas o de causa común.

Mantiene cupos, ``cov4``, buffers, cobertura continua y las semillas del plazo con bajas independientes
(`plazo-cobertura-continua.json`); solo cambia el sorteo de ausencias.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_plazo_ausencias.py
"""

from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import cubrir_huecos_relevistas as huecos
import dimensionar_ajuste_minimo as ajuste
import validar_plazo_cobertura_continua as continua
import validar_plazo_reparto as plazo

DESTINO = "data/fabricacion/resultados/plazo-ausencias.json"
ESCENARIOS = tuple(huecos.ESCENARIOS)
REPARTO = 0.70


def _escenario(nombre):
    return {k: huecos.parte_it() if v is None else v for k, v in huecos.ESCENARIOS[nombre].items()}


def simular(tarea):
    nombre, semilla = tarea
    clave, fila = plazo.simular((REPARTO, semilla, True, False), bajas_escenario=_escenario(nombre))
    referencia = datos.load(continua.DESTINO, pointer=f"/casos/{clave}")
    fila["margen_referencia_h"] = referencia["margen_h"]
    fila["turnos_con_bajas_mantenimiento_referencia"] = referencia["turnos_con_bajas_mantenimiento"]
    fila.update(plazo.comprobar_espacio(fila["espera_alm_ent_max"], plazo.espacio()))
    return f"{nombre}_s{semilla}", fila


def ejecutar():
    tareas = [(n, s) for n in ESCENARIOS for s in ajuste.SEMILLAS]
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        casos = dict(pool.map(simular, tareas))
    resultado = {
        "reparto_mecanico": REPARTO,
        "escenarios": {n: huecos.ESCENARIOS[n] for n in ESCENARIOS},
        "casos": {
            k: {
                c: v[c]
                for c in (
                    "margen_h",
                    "margen_referencia_h",
                    "cumple",
                    "deficit_liberadas",
                    "cola_cul02_max",
                    "espera_alm_ent_max",
                    "espera_bastidores",
                    "espera_mantenimiento_h",
                    "turnos_con_bajas_mantenimiento",
                    "turnos_con_bajas_mantenimiento_referencia",
                )
            }
            for k, v in casos.items()
        },
    }
    datos.save(DESTINO, resultado, ensure_ascii=False)
    return resultado


if __name__ == "__main__":
    ejecutar()
