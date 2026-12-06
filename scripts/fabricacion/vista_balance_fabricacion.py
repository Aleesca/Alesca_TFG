"""Compara cargas existentes con el parque condicionado, sin crear otro registro."""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECURSOS_MANUALES = frozenset(
    {
        "recepcion",
        "banco_culata",
        "metrologia_culata",
        "banco_tapa",
        "control_tapa",
        "recepcion_ciguenal",
        "control_final_OP140",
    }
)


def filas(recuento, ciguenal):
    """Combina los recuentos y calcula márgenes y utilización bajo VDI 3423 (y f=0,85 manual)."""
    horas = recuento["horas_nominales_comunes"]
    programa = ciguenal["programa"]
    entradas = programa["entradas_anuales_hipotesis"]
    disp_maquina = programa["disponibilidad_tecnica_maquina_vdi3423"]
    fraccion_manual = programa["fraccion_tiempo_manual_utilizable"]
    if programa["horas_nominales_anuales"] != horas:
        raise ValueError("Los calendarios no comparten apertura")
    if any(p["entradas_anuales_hipotesis"] != entradas for p in recuento["puestos"]):
        raise ValueError("Las entradas de las familias no coinciden")
    takt_entradas = horas * 3600 / entradas
    cap_maquina = takt_entradas * disp_maquina
    cap_manual = takt_entradas * fraccion_manual
    resultado = []
    for p in recuento["puestos"]:
        resultado.append(
            (
                p["recurso"],
                p["residencia_equivalente_s_pieza"],
                p["unidades_con_calidad_y_disponibilidad_hipotesis"],
                RECUENTO,
            )
        )
    for p in ciguenal["puestos_funcionales"]:
        resultado.append(
            (
                p["recurso"],
                p["carga_equivalente_s_pieza"],
                p["unidades_condicionadas_eta_A"],
                CIG,
            )
        )
    filas_salida = []
    for nombre, carga, unidades, origen in resultado:
        cap = cap_manual if nombre in RECURSOS_MANUALES else cap_maquina
        filas_salida.append(
            (
                nombre,
                carga,
                unidades,
                unidades * cap - carga,
                carga / (unidades * cap),
                origen,
            )
        )
    return filas_salida


def sensibilidad_centro_culata(recuento, ciguenal):
    """Escala el ciclo de culata y conserva fija la preparación agrupada."""
    puesto = next(p for p in recuento["puestos"] if p["recurso"] == "centro_culata")
    preparacion = sum(
        p["preparacion_amortizada_s_pieza"]
        for p in recuento["preparaciones_culata_hipotesis"]
        if p["recurso"] == "centro_culata"
    )
    ciclo = puesto["residencia_equivalente_s_pieza"] - preparacion
    programa = ciguenal["programa"]
    capacidad = (
        programa["horas_nominales_anuales"]
        * 3600
        * programa["disponibilidad_tecnica_maquina_vdi3423"]
        / programa["entradas_anuales_hipotesis"]
    )
    return [
        (
            factor,
            ciclo * factor + preparacion,
            math.ceil((ciclo * factor + preparacion) / capacidad),
        )
        for factor in (0.8, 1.0, 1.35, 1.5)
    ]


def main():
    """Imprime el balance conjunto y la sensibilidad del centro de culata."""
    registros = [datos.load(ROOT / ruta) for ruta in (RECUENTO, CIG)]
    print("Recurso | Carga s/pz | Unidades | Margen s/pz | Utilización | Origen")
    print("--- | ---: | ---: | ---: | ---: | ---")
    for nombre, carga, unidades, margen, uso, origen in filas(*registros):
        print(
            f"{nombre} | {carga:.3f} | {unidades} | {margen:.3f} | {uso:.1%} | {origen}"
        )
    print("\nCentro de culata: factor sobre ciclo; preparación agrupada fija")
    print("Factor | Carga s/pz | Unidades condicionadas")
    print("---: | ---: | ---:")
    for factor, carga, unidades in sensibilidad_centro_culata(*registros):
        print(f"{factor:.2f} | {carga:.3f} | {unidades}")


if __name__ == "__main__":
    main()
