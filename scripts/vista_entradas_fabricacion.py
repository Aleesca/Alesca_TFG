"""Vista de tiempos por operación; consulta los resultados canónicos sin copiarlos."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
CUL = "data/fabricacion/tiempos-ruta-estudio.json"
TAP = "data/fabricacion/resultados/balance-tapa.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"


def filas(culata, tapa, ciguenal):
    """Devuelve las cifras originales y su puntero; None significa no desglosado."""
    salida = []
    for i, op in enumerate(culata["operaciones"]):
        salida.append(("CUL", op["id"], op["recurso"], op["ocupacion_s_ciclo"],
                       op["piezas_simultaneas"], op["ocupacion_equivalente_s_pieza"],
                       None, op["preparacion_s_lote"], op["piezas_lote_preparacion"],
                       op["preparacion_amortizada_s_pieza"], f"{CUL}#/operaciones/{i}"))
    preliminar = tapa["comparativa_escenarios_TAP_01"][0]
    salida.append(("TAP", "TAP-01", "centro_tapa", preliminar["ciclo_s"], 1,
                   preliminar["ocupacion_s"], preliminar["manual_s"],
                   tapa["preparacion_centro_s_campana"],
                   tapa["campana_preparacion_piezas_hipotesis"],
                   preliminar["ocupacion_s"] - preliminar["ciclo_s"],
                   f"{TAP}#/comparativa_escenarios_TAP_01/0"))
    for i, op in enumerate(tapa["operaciones_finales_hipotesis"]):
        salida.append(("TAP", op["id"], op["recurso"], op["ciclo_s"], op["piezas_ciclo"],
                       op["ocupacion_con_preparacion_s_pieza"], op["manual_s_pieza"],
                       op["preparacion_s_campana"], tapa["campana_preparacion_piezas_hipotesis"],
                       op["ocupacion_con_preparacion_s_pieza"] - op["ocupacion_s_pieza"],
                       f"{TAP}#/operaciones_finales_hipotesis/{i}"))
    for i, op in enumerate(ciguenal["operaciones"]):
        salida.append(("CIG", op["op"], op["recurso"], op["ciclo_estacion_s"],
                       op["piezas_simultaneas"], op["ocupacion_maquina_s_pieza"],
                       op["operario_s"], op["prep_lote_s"], op["lote_prep"],
                       op["preparacion_amortizada_s_pieza"], f"{CIG}#/operaciones/{i}"))
    return salida


def main():
    registros = [datos.load(ROOT / ruta) for ruta in (CUL, TAP, CIG)]
    print("Familia | Operación | Recurso | Ciclo s | Piezas/ciclo | Carga s/pz | Manual s/pz | Preparación s | Piezas/campaña | Preparación s/pz | Origen")
    print(" | ".join(["---"] * 11))
    for fila in filas(*registros):
        print(" | ".join("—" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v) for v in fila))


if __name__ == "__main__":
    main()
