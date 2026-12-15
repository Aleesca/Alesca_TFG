"""Cola de CUL-02 y ocupación del personal directo en las condiciones del cierre.

Repite las trayectorias anuales de 54,1 pz/h con ``cov4`` (tres semillas, dos
repartos) sin cota en la cola de CUL-02 y con las cotas de ``COTAS_CUL02``.
Unos 10 minutos por trayectoria, hasta ocho en paralelo.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/medir_cola_ocupacion_u45.py
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste
from simular_cobertura_turno_u45 import PAUSA_S, TURNO_S

DESTINO = "data/fabricacion/resultados/cola-ocupacion-u45.json"
CADENCIA, MANTENIMIENTO = 54.1, "cov4"
# Cotas de la cola previa a CUL-02, en piezas. ``None`` es sin cota; 4 piezas
# equivale al lote mínimo de transporte (una cuna de 4 piezas).
COTAS_CUL02 = (None, 4)


def ocupacion(por_grupo, horas):
    """Reparte las horas de puesto en manual, marcha, pausa y resto disponible."""
    grupos = {
        g: {
            "puestos_por_turno": x["dotacion"],
            "puesto_abierto_h": x["dotacion"] * horas,
            "manual_h": x["manual_h"],
            "marcha_h": x["marcha_h"],
            "pausa_h": x["dotacion"] * horas * PAUSA_S / TURNO_S,
        }
        for g, x in por_grupo.items()
    }
    grupos["total_directos"] = {
        k: math.fsum(x[k] for x in grupos.values())
        for k in next(iter(grupos.values()))
    }
    for x in grupos.values():
        x["disponible_h"] = x["puesto_abierto_h"] - (
            x["manual_h"] + x["marcha_h"] + x["pausa_h"]
        )
        for k in ("manual", "marcha", "pausa", "disponible"):
            x[f"{k}_pct"] = 100.0 * x[f"{k}_h"] / x["puesto_abierto_h"]
    return grupos


def resumir(trayectoria):
    """Entrega, cola de CUL-02 y ocupación de una trayectoria."""
    evaluacion = ajuste.evaluar(trayectoria, ajuste.criterio_riesgo())
    return {
        **{
            k: trayectoria[k]
            for k in (
                "reparto_mec",
                "semilla",
                "cola_cul02_max",
                "wip_cul_1_max",
                "salida_cul01_cierres_max",
                "bloqueo_cul01_cierres_h",
                "vaciado_agosto_h",
            )
        },
        "cumple": evaluacion["cumple"],
        "margen_h": evaluacion["margen_criterio_h"],
        "h_liberacion_cupo": ajuste.horas_necesarias(trayectoria),
        "deficit_liberadas": {
            f: x["deficit_liberadas"] for f, x in evaluacion["por_familia"].items()
        },
        "ocupacion": ocupacion(trayectoria["personal_por_grupo"], ajuste.HORAS),
    }


def main():
    """Simula todos los casos y publica el resultado completo en SQLite."""
    casos = [
        (cota, (CADENCIA, MANTENIMIENTO, reparto, semilla))
        for cota in COTAS_CUL02
        for reparto in ajuste.REPARTOS_MEC
        for semilla in ajuste.SEMILLAS
    ]
    filas = {}
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as ejecutor:
        tareas = {
            ejecutor.submit(
                ajuste.simular_anual,
                especificacion,
                None if cota is None else {"banco_culata": cota},
            ): (cota, especificacion)
            for cota, especificacion in casos
        }
        for tarea in as_completed(tareas):
            cota, especificacion = tareas[tarea]
            clave = f"{ajuste.clave_de(especificacion)}_cul02_{cota or 'sin_cota'}"
            filas[clave] = {"cota_cul02_piezas": cota, **resumir(tarea.result())}
            fila = filas[clave]
            print(
                f"{clave}: cola {fila['cola_cul02_max']}, "
                f"margen {fila['margen_h']:.2f} h",
                flush=True,
            )
    if len(filas) != len(casos):
        raise RuntimeError(f"Se esperaban {len(casos)} trayectorias, obtenidas {len(filas)}")
    datos.save(DESTINO, {"casos": dict(sorted(filas.items()))}, ensure_ascii=False)


if __name__ == "__main__":
    main()
