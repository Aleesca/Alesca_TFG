"""Repite el plazo anual con bajas largas o de causa común.

Mantiene cupos, ``cov4``, buffers, cobertura continua y las semillas del plazo con bajas independientes
(`plazo-cobertura-continua.json`); solo cambia el sorteo de ausencias.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_plazo_ausencias.py
"""

import almacen_datos as datos
import cubrir_huecos_relevistas as huecos
import dimensionar_ajuste_minimo as ajuste
import paralelo
import validar_plazo_cobertura_continua as continua
import validar_plazo_reparto as plazo

DESTINO = "data/fabricacion/resultados/plazo-ausencias.json"
ESCENARIOS = tuple(huecos.ESCENARIOS)
REPARTO = 0.70


def _escenario(nombre):
    return {k: huecos.parte_it() if v is None else v for k, v in huecos.ESCENARIOS[nombre].items()}


def simular(tarea):
    nombre, semilla = tarea
    bajas = plazo.bajas_turnos(semilla, **_escenario(nombre))
    clave, fila = plazo.simular((REPARTO, semilla, True, False), opciones={"bajas_turnos": bajas})
    referencia = datos.load(continua.DESTINO, pointer=f"/casos/{clave}")
    fila["margen_referencia_h"] = referencia["margen_h"]
    fila["turnos_con_bajas_mantenimiento_referencia"] = referencia["turnos_con_bajas_mantenimiento"]
    return f"{nombre}_s{semilla}", fila


def ejecutar():
    tareas = [(n, s) for n in ESCENARIOS for s in ajuste.SEMILLAS]
    casos = dict(paralelo.mapear(simular, tareas))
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
