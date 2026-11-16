"""Compara cargas existentes con el parque condicionado, sin crear otro registro."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"


def filas(recuento, ciguenal):
    horas = recuento["horas_nominales_comunes"]
    programa = ciguenal["programa"]
    entradas = programa["entradas_anuales_hipotesis"]
    disponibilidad = programa["disponibilidad_hipotesis"]
    if programa["horas_nominales_anuales"] != horas:
        raise ValueError("Los calendarios no comparten apertura")
    if any(p["entradas_anuales_hipotesis"] != entradas for p in recuento["puestos"]):
        raise ValueError("Las entradas de las familias no coinciden")
    capacidad_unitaria = horas * 3600 * disponibilidad / entradas
    resultado = []
    for p in recuento["puestos"]:
        resultado.append((p["recurso"], p["residencia_equivalente_s_pieza"],
                          p["unidades_con_calidad_y_disponibilidad_hipotesis"], RECUENTO))
    for p in ciguenal["puestos_funcionales"]:
        resultado.append((p["recurso"], p["carga_equivalente_s_pieza"],
                          p["unidades_condicionadas_eta_A"], CIG))
    return [(nombre, carga, unidades, unidades * capacidad_unitaria - carga,
             carga / (unidades * capacidad_unitaria), origen)
            for nombre, carga, unidades, origen in resultado]


def main():
    registros = [datos.load(ROOT / ruta) for ruta in (RECUENTO, CIG)]
    print("Recurso | Carga s/pz | Unidades | Margen s/pz | Utilización | Origen")
    print("--- | ---: | ---: | ---: | ---: | ---")
    for nombre, carga, unidades, margen, uso, origen in filas(*registros):
        print(f"{nombre} | {carga:.3f} | {unidades} | {margen:.3f} | {uso:.1%} | {origen}")


if __name__ == "__main__":
    main()
