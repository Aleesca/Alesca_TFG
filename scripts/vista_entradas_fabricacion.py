"""Vista de operaciones y preparaciones desde los resultados canónicos."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
CUL = "data/fabricacion/tiempos-ruta-estudio.json"
TAP = "data/fabricacion/resultados/balance-tapa.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"


def filas(culata, tapa, ciguenal, recuento):
    """Devuelve operaciones y grupos sin repartir preparaciones compartidas."""
    operaciones, grupos = [], []
    nombres_cul = {}
    por_id_cul = {op["id"]: op for op in culata["operaciones"]}
    for i, grupo in enumerate(recuento["preparaciones_culata_hipotesis"]):
        nombre = f"CUL-P{i + 1}"
        for op_id in grupo["operaciones"]:
            if op_id in nombres_cul:
                raise ValueError(f"Operación repetida en grupos: {op_id}")
            op = por_id_cul[op_id]
            if (op["recurso"], op["caso"], op["preparacion_s_lote"], op["piezas_lote_preparacion"]) != (
                grupo["recurso"], grupo["caso"], grupo["preparacion_s_lote"], grupo["piezas_lote_preparacion"]
            ):
                raise ValueError(f"Grupo de preparación desactualizado: {op_id}")
            nombres_cul[op_id] = nombre
        grupos.append(("CUL", nombre, grupo["recurso"], ", ".join(grupo["operaciones"]),
                       grupo["preparacion_s_lote"], grupo["piezas_lote_preparacion"],
                       grupo["preparacion_amortizada_s_pieza"], f"{RECUENTO}#/preparaciones_culata_hipotesis/{i}"))
    if set(nombres_cul) != {op["id"] for op in culata["operaciones"]}:
        raise ValueError("La agrupación de culata no cubre las operaciones")
    for i, op in enumerate(culata["operaciones"]):
        operaciones.append(("CUL", op["id"], op["recurso"], op["ocupacion_s_ciclo"],
                            op["piezas_simultaneas"], op["ocupacion_equivalente_s_pieza"],
                            None, nombres_cul[op["id"]], f"{CUL}#/operaciones/{i}"))
    preliminar = tapa["comparativa_escenarios_TAP_01"][0]
    finales = tapa["operaciones_finales_hipotesis"]
    for i, op in enumerate(finales):
        if op["id"] == "TAP-02":
            operaciones.append(("TAP", "TAP-01", "centro_tapa", preliminar["ciclo_s"], 1,
                                preliminar["ciclo_s"], preliminar["manual_s"], "TAP-01",
                                f"{TAP}#/comparativa_escenarios_TAP_01/0"))
            prep = tapa["preparacion_centro_s_campana"]
            lote = tapa["campana_preparacion_piezas_hipotesis"]
            grupos.append(("TAP", "TAP-01", "centro_tapa", "TAP-01", prep, lote, prep / lote,
                           f"{TAP}#/preparacion_centro_s_campana"))
        operaciones.append(("TAP", op["id"], op["recurso"], op["ciclo_s"], op["piezas_ciclo"],
                            op["ocupacion_s_pieza"], op["manual_s_pieza"], op["id"],
                            f"{TAP}#/operaciones_finales_hipotesis/{i}"))
        lote = tapa["campana_preparacion_piezas_hipotesis"]
        grupos.append(("TAP", op["id"], op["recurso"], op["id"], op["preparacion_s_campana"], lote,
                       op["preparacion_s_campana"] / lote, f"{TAP}#/operaciones_finales_hipotesis/{i}"))
    if sum(op[1] == "TAP-01" for op in operaciones) != 1:
        raise ValueError("No se encontró la posición de TAP-01 en la ruta")
    for i, op in enumerate(ciguenal["operaciones"]):
        operaciones.append(("CIG", op["op"], op["recurso"], op["ciclo_estacion_s"],
                            op["piezas_simultaneas"], op["ciclo_estacion_s"] / op["piezas_simultaneas"],
                            op["operario_s"], op["op"], f"{CIG}#/operaciones/{i}"))
        grupos.append(("CIG", op["op"], op["recurso"], op["op"], op["prep_lote_s"], op["lote_prep"],
                       op["preparacion_amortizada_s_pieza"], f"{CIG}#/operaciones/{i}"))
    return operaciones, grupos


def imprimir(encabezado, filas_):
    print(encabezado)
    print(" | ".join(["---"] * len(encabezado.split(" | "))))
    for fila in filas_:
        print(" | ".join("ND" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v) for v in fila))


def main():
    registros = [datos.load(ROOT / ruta) for ruta in (CUL, TAP, CIG, RECUENTO)]
    operaciones, grupos = filas(*registros)
    imprimir("Familia | Operación | Recurso | Ciclo s | Piezas/ciclo | Ciclo equivalente s/pz sin preparación | Manual s/pz | Grupo preparación | Origen", operaciones)
    print()
    imprimir("Familia | Grupo | Recurso | Operaciones | Preparación s/campaña | Piezas/campaña | Preparación s/pz | Origen", grupos)


if __name__ == "__main__":
    main()
