"""Vista de operaciones y preparaciones desde los resultados canónicos."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
CUL = "data/fabricacion/tiempos-ruta-estudio.json"
TAP = "data/fabricacion/resultados/balance-tapa.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"


def _mapa_recursos_compartidos(ciguenal, recuento):
    """Devuelve por operación las operaciones que comparten el mismo recurso."""
    compartidos = {}
    for puesto in recuento["puestos"]:
        ops = puesto["operaciones"]
        texto = ", ".join(ops) if len(ops) > 1 else "No"
        for op_id in ops:
            clave = op_id.split(" ", 1)[0]
            compartidos[clave] = texto
    for puesto in ciguenal["puestos_funcionales"]:
        ops = puesto["operaciones"]
        texto = ", ".join(ops) if len(ops) > 1 else "No"
        for op_id in ops:
            compartidos[op_id] = texto
    return compartidos


def filas(culata, tapa, ciguenal, recuento):
    """Devuelve operaciones y grupos sin repartir preparaciones compartidas."""
    operaciones, grupos = [], []
    compartidos = _mapa_recursos_compartidos(ciguenal, recuento)
    nombres_cul = {}
    por_id_cul = {op["id"]: op for op in culata["operaciones"]}
    for i, grupo in enumerate(recuento["preparaciones_culata_hipotesis"]):
        nombre = f"CUL-P{i + 1}"
        for op_id in grupo["operaciones"]:
            if op_id in nombres_cul:
                raise ValueError(f"Operación repetida en grupos: {op_id}")
            op = por_id_cul[op_id]
            if (
                op["recurso"],
                op["caso"],
                op["preparacion_s_lote"],
                op["piezas_lote_preparacion"],
            ) != (
                grupo["recurso"],
                grupo["caso"],
                grupo["preparacion_s_lote"],
                grupo["piezas_lote_preparacion"],
            ):
                raise ValueError(f"Grupo de preparación desactualizado: {op_id}")
            nombres_cul[op_id] = nombre
        grupos.append(
            (
                "CUL",
                nombre,
                grupo["recurso"],
                ", ".join(grupo["operaciones"]),
                grupo["preparacion_s_lote"],
                grupo["piezas_lote_preparacion"],
                grupo["preparacion_amortizada_s_pieza"],
                f"hipotesis_agrupada ({grupo['caso']})",
                f"{RECUENTO}#/preparaciones_culata_hipotesis/{i}",
            )
        )
    if set(nombres_cul) != {op["id"] for op in culata["operaciones"]}:
        raise ValueError("La agrupación de culata no cubre las operaciones")
    for i, op in enumerate(culata["operaciones"]):
        aux_total = sum(op["auxiliares_s"].values())
        ctrl_s = op["auxiliares_s"]["control"]
        operaciones.append(
            (
                "CUL",
                op["id"],
                op["recurso"],
                op["ocupacion_s_ciclo"],
                op["piezas_simultaneas"],
                op["ocupacion_equivalente_s_pieza"],
                None,
                nombres_cul[op["id"]],
                compartidos.get(op["id"], "ND"),
                op["caso"],
                op["proceso_s"],
                aux_total,
                ctrl_s,
                culata["estado"],
                f"{CUL}#/operaciones/{i}",
            )
        )
    preliminar = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
    res_tapa = tapa["residencia_fisica_serie_s"]
    finales = tapa["operaciones_finales_hipotesis"]
    for i, op in enumerate(finales):
        if op["id"] == "TAP-02":
            operaciones.append(
                (
                    "TAP",
                    "TAP-01",
                    "centro_tapa",
                    preliminar["ciclo_s"],
                    1,
                    preliminar["ciclo_s"],
                    preliminar["manual_s"],
                    "TAP-01",
                    compartidos.get("TAP-01", "No"),
                    preliminar["estado"],
                    None,
                    None,
                    None,
                    preliminar["estado"],
                    f"{TAP}#/comparativa_escenarios_TAP_01/1",
                )
            )
            prep = tapa["preparacion_centro_s_campana"]
            lote = tapa["campana_preparacion_piezas_hipotesis"]
            grupos.append(
                (
                    "TAP",
                    "TAP-01",
                    "centro_tapa",
                    "TAP-01",
                    prep,
                    lote,
                    prep / lote,
                    f"hipotesis_campana_{lote}",
                    f"{TAP}#/preparacion_centro_s_campana",
                )
            )
        estado_op = tapa["estado"]
        if op["id"] == "TAP-03":
            estado_op = (
                f"espera lote {res_tapa['TAP_03_espera_formacion_lote_3_intervalos_s']} s "
                f"(res. {res_tapa['TAP_03_residencia_fisica_total_s']} s)"
            )
        operaciones.append(
            (
                "TAP",
                op["id"],
                op["recurso"],
                op["ciclo_s"],
                op["piezas_ciclo"],
                op["ocupacion_s_pieza"],
                op["manual_s_pieza"],
                op["id"],
                compartidos.get(op["id"], "ND"),
                None,
                None,
                None,
                None,
                estado_op,
                f"{TAP}#/operaciones_finales_hipotesis/{i}",
            )
        )
        lote = tapa["campana_preparacion_piezas_hipotesis"]
        grupos.append(
            (
                "TAP",
                op["id"],
                op["recurso"],
                op["id"],
                op["preparacion_s_campana"],
                lote,
                op["preparacion_s_campana"] / lote,
                f"hipotesis_campana_{lote}",
                f"{TAP}#/operaciones_finales_hipotesis/{i}",
            )
        )
    if sum(op[1] == "TAP-01" for op in operaciones) != 1:
        raise ValueError("No se encontró la posición de TAP-01 en la ruta")
    for i, op in enumerate(ciguenal["operaciones"]):
        grupo_cig = op["op"]
        if op["recurso"] == "turn_mill_OP30_40_50":
            grupo_cig = op["recurso"]
        estado_cig = "hipotesis_ruta_ciguenal"
        if op["op"] == "OP-80":
            estado_cig = "excluye espera cesta y enfriamiento"
        elif op["op"] == "OP-90":
            estado_cig = "OP-95 condicional aparte si Ra > 0,25 um"
        operaciones.append(
            (
                "CIG",
                op["op"],
                op["recurso"],
                op["ciclo_estacion_s"],
                op["piezas_simultaneas"],
                op["ciclo_estacion_s"] / op["piezas_simultaneas"],
                op["operario_s"],
                grupo_cig,
                compartidos.get(op["op"], "ND"),
                op["estado_previo"],
                op["proceso_s"],
                op["auxiliares_s"],
                None,
                estado_cig,
                f"{CIG}#/operaciones/{i}",
            )
        )
        if not op["prep_lote_s"]:
            continue
        grupo_ops = "OP-30, OP-40, OP-50" if grupo_cig != op["op"] else op["op"]
        grupos.append(
            (
                "CIG",
                grupo_cig,
                op["recurso"],
                grupo_ops,
                op["prep_lote_s"],
                op["lote_prep"],
                op["preparacion_amortizada_s_pieza"],
                f"hipotesis_lote_{op['lote_prep']}",
                f"{CIG}#/operaciones/{i}",
            )
        )
    return operaciones, grupos


def complementos(culata, tapa, ciguenal, recuento):
    """Devuelve notas de apoyos, esperas de lote y límites existentes en los registros."""
    prelim = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
    res_tapa = tapa["residencia_fisica_serie_s"]
    aud = tapa["auditoria_compartida_hipotesis"]
    res_cig = ciguenal["resumen_pieza"]
    recep = recuento["puestos"][0]
    return [
        (
            "CUL",
            "Modelo y atención manual",
            f"residencia {culata['totales']['CUL']['residencia_secuencial_s_sin_colas']} s sin colas; manual ND",
            culata["modelo"],
            f"{CUL}#/modelo",
        ),
        (
            "CUL, TAP",
            "Recepción compartida",
            f"{recep['residencia_equivalente_s_pieza']} s/pz ({', '.join(recep['operaciones'])})",
            f"{recep['unidades_nominales']} nom / {recep['unidades_con_calidad_y_disponibilidad_hipotesis']} val",
            f"{RECUENTO}#/puestos/0",
        ),
        (
            "TAP",
            "TAP-01 escenario activo",
            f"ciclo {prelim['ciclo_s']} s; manual {prelim['manual_s']} s",
            f"{prelim['estado']} (E1 ATC validado DES)",
            f"{TAP}#/comparativa_escenarios_TAP_01/1",
        ),
        (
            "TAP",
            "TAP-03 espera de lote",
            f"espera {res_tapa['TAP_03_espera_formacion_lote_3_intervalos_s']} s; res. {res_tapa['TAP_03_residencia_fisica_total_s']} s",
            "No ocupa lavadora; computa en residencia física",
            f"{TAP}#/residencia_fisica_serie_s",
        ),
        (
            "TAP",
            "Auditoría adicional laboratorio",
            f"CMM {aud['cmm_s_por_muestra']} s c/{aud['frecuencia_cmm_piezas']} pz ({aud['cmm_horas_anuales']} h/a); ext. {aud['extraccion_s_por_muestra']} s c/{aud['frecuencia_extraccion_piezas']} pz ({aud['extraccion_horas_anuales']} h/a)",
            f"{aud['total_laboratorio_horas_anuales']} h/a aparte; cap. libre: {aud['capacidad_libre_acreditada']}",
            f"{TAP}#/auditoria_compartida_hipotesis",
        ),
        (
            "CIG",
            "Atención y límite de residencia",
            f"operario {res_cig['trabajo_operario_directo_s_pieza']} s/pz; res. {res_cig['residencia_pieza_total_s']} s; ocup. {res_cig['ocupacion_equivalente_total_s_pieza']} s/pz",
            res_cig["limite_residencia"],
            f"{CIG}#/resumen_pieza",
        ),
        (
            "CIG",
            "OP-95 superacabado condicional",
            "~35-45 s/pz, 1 unidad condicionada aparte de OP-90",
            "Solo si OP-90 no garantiza Ra <= 0,25 um",
            f"{CIG}#/nota_superacabado_condicional",
        ),
    ]


def imprimir(encabezado, filas_):
    """Imprime una tabla en formato Markdown sustituyendo None por ND."""
    print(encabezado)
    print(" | ".join(["---"] * len(encabezado.split(" | "))))
    for fila in filas_:
        print(
            " | ".join(
                "ND" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)
                for v in fila
            )
        )


def main():
    """Carga los cuatro registros canónicos e imprime operaciones, grupos y complementos."""
    registros = [datos.load(ROOT / ruta) for ruta in (CUL, TAP, CIG, RECUENTO)]
    operaciones, grupos = filas(*registros)
    notas = complementos(*registros)
    imprimir(
        "Familia | Operación | Recurso | Ciclo s | Piezas/ciclo | Ciclo equivalente s/pz sin preparación | Manual s/pz | Grupo preparación | Recurso compartido | Caso / Estado previo | Proceso s | Auxiliares s | Control en ciclo s | Espera lote / Estado registro | Origen",
        operaciones,
    )
    print()
    imprimir(
        "Familia | Grupo | Recurso | Operaciones | Preparación s/campaña | Piezas/campaña | Preparación s/pz | Hipótesis | Origen",
        grupos,
    )
    print()
    imprimir("Familia | Ítem | Valor / Detalle | Alcance / Límite | Origen", notas)


if __name__ == "__main__":
    main()
