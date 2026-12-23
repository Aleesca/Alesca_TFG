"""Cola de CUL-02 y ocupación del personal directo en las condiciones del cierre.

Repite las trayectorias anuales de 54,1 pz/h con ``cov4`` (tres semillas, dos
repartos) con buffers de culata abiertos y finitos bajo cobertura continua.
Unos 10 minutos por trayectoria, hasta ocho en paralelo.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/medir_cola_ocupacion_u45.py
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste

DESTINO = "data/fabricacion/resultados/cola-ocupacion-u45.json"
CADENCIA, MANTENIMIENTO = 54.1, "cov4"
# sin_cota: buffers de culata abiertos. finitos: una cuna ante CUL-02, un soporte de 2 pz por
# máquina en la entrada de BRUTO y la salida de CIERRES, y dos cunas tras CUL-02.
VARIANTES = ("sin_cota", "finitos")


def ocupacion(por_grupo, horas):
    """Reparte las horas de puesto en manual, marcha y resto disponible bajo cobertura continua."""
    grupos = {
        g: {
            "puestos_por_turno": x["dotacion"],
            "puesto_abierto_h": x["dotacion"] * horas,
            "manual_h": x["manual_h"],
            "marcha_h": x["marcha_h"],
            "pausa_h": 0.0,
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
                "regimen_pausas",
                "semilla",
                "cola_cul02_max",
                "wip_cul_1_max",
                "salida_cul01_cierres_max",
                "bloqueo_cul01_cierres_h",
                "bloqueo_cul01_a_h",
                "bloqueo_cul01_bruto_h",
                "espera_alm_ent_max",
                "espera_alm_ent_max_por_familia",
                "picos_plazas",
                "picos_nodos_culata",
                "detalle_culata_h",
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


def main(destino=None):
    """Simula todos los casos en cobertura continua; exige un destino distinto del registro histórico."""
    if destino is None or destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite sobrescritura con cobertura continua"
        )
    _, parque, _, opciones = ajuste.piloto._entradas(enlaces_cul01_completos=True)
    plazas = {
        "CUL-01-CIERRES:salida": ajuste.piloto.SOPORTES_LOCALES_CUL01 * parque["CUL-01-CIERRES"],
        "CUL-01-BRUTO:entrada": ajuste.piloto.SOPORTES_LOCALES_CUL01 * parque["CUL-01-BRUTO"],
        "CUL-02:salida": opciones["plazas"]["CUL-03:salida"],
    }
    cota = ajuste.piloto.PIEZAS_CUNA
    casos = [
        (variante, (CADENCIA, MANTENIMIENTO, reparto, semilla))
        for variante in VARIANTES
        for reparto in ajuste.REPARTOS_MEC
        for semilla in ajuste.SEMILLAS
    ]
    filas = {}
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as ejecutor:
        tareas = {
            ejecutor.submit(
                ajuste.simular_anual,
                especificacion,
                None if variante == "sin_cota" else {"banco_culata": cota},
                None if variante == "sin_cota" else plazas,
            ): (variante, especificacion)
            for variante, especificacion in casos
        }
        for tarea in as_completed(tareas):
            variante, especificacion = tareas[tarea]
            clave = f"{ajuste.clave_de(especificacion)}_{variante}"
            filas[clave] = {"cota_cul02_piezas": None if variante == "sin_cota" else cota,
                            **resumir(tarea.result())}
            fila = filas[clave]
            print(
                f"{clave}: cola {fila['cola_cul02_max']}, "
                f"margen {fila['margen_h']:.2f} h",
                flush=True,
            )
    if len(filas) != len(casos):
        raise RuntimeError(f"Se esperaban {len(casos)} trayectorias, obtenidas {len(filas)}")
    datos.save(destino, {"casos": dict(sorted(filas.items()))}, ensure_ascii=False)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", required=True, help="clave SQLite distinta del registro histórico")
    main(parser.parse_args().destino)
