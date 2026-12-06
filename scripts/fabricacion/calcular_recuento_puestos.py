"""Recuento nominal por puesto, sin adoptar capacidad industrial ni superficies."""

import hashlib
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
ENTRADAS = {
    "ruta": "data/fabricacion/tiempos-ruta-estudio.json",
    "tapa": "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json",
    "calendario": "data/emplazamiento/resultados/cadencia-objetivo.json",
    "operaciones": "data/fabricacion/operaciones-estudio.json",
    "balance_tapa": "data/fabricacion/resultados/balance-tapa.json",
}
NOMBRES = {
    "recepcion": "Recepción común de culata y tapa",
    "centro_culata": "Centro de culata",
    "banco_culata": "Banco de desbarbado de culata",
    "lavadora_culata": "Lavado de culata",
    "metrologia_culata": "Control final de culata",
    "centro_tapa": "Centro de tapa",
    "banco_tapa": "Banco de desbarbado de tapa",
    "lavadora_tapa": "Lavado de tapa (lote de cuatro)",
    "control_tapa": "Control y protección de tapa",
}
VOLUMEN = 300_000
DISPONIBILIDAD_MAQUINA_VDI3423 = Decimal("0.996")
DISPONIBILIDAD_MAQUINA_ZF = Decimal("0.980")
FRACCION_MANUAL = Decimal("0.85")
RECURSOS_MANUALES = frozenset(
    {
        "recepcion",
        "banco_culata",
        "metrologia_culata",
        "banco_tapa",
        "control_tapa",
    }
)
# Dotación comercial U-45-COM validada por DES cuando supera el techo estático 99,6 % (N-1 en bahías dedicadas).
UNIDADES_VALIDADAS_DES = {
    "centro_culata": 45,
}
PREPARACIONES_CULATA = (
    ("CUL-R",),
    ("CUL-01.1",),
    ("CUL-01.2", "CUL-01.3", "CUL-01.4"),
    ("CUL-01.5G", "CUL-01.5C"),
    ("CUL-02",),
    ("CUL-03",),
    ("CUL-04",),
)


def decimal(value):
    """Convierte un valor numérico o cadena en Decimal exacto."""
    return Decimal(str(value))


def numero_unidades(carga_s_pieza, horas):
    """Calcula el techo de unidades para 300.000 buenas y apertura dada."""
    if carga_s_pieza <= 0 or horas <= 0:
        raise ValueError("Carga y apertura deben ser positivas")
    return int(
        (VOLUMEN * decimal(carga_s_pieza) / (decimal(horas) * 3600)).to_integral_value(
            rounding=ROUND_CEILING
        )
    )


def calcular(ruta, tapa, calendario, operaciones, balance_tapa):
    """Agrupa las operaciones por puesto y calcula dotación nominal y condicionada."""
    calendarios = calendario["cadencias"]
    if not calendarios or any(
        c["escenario_calendario"] != "BASE"
        or c["piezas_buenas_objetivo_anuales_por_familia"] != VOLUMEN
        for c in calendarios
    ):
        raise ValueError("Se requiere el calendario BASE de V300000")
    horas = min(c["horas_nominales"] for c in calendarios)
    grupos = {}
    preparaciones = []
    operaciones_culata = {op["id"]: op for op in ruta["operaciones"]}
    ids_preparacion = [
        identificador for grupo in PREPARACIONES_CULATA for identificador in grupo
    ]
    if len(ids_preparacion) != len(set(ids_preparacion)) or set(ids_preparacion) != set(
        operaciones_culata
    ):
        raise ValueError("Revisar los grupos de preparación de culata")
    for op in ruta["operaciones"]:
        grupo = grupos.setdefault(
            op["recurso"], {"operaciones": [], "carga": Decimal(0)}
        )
        grupo["operaciones"].append(op["id"])
        grupo["carga"] += decimal(op["residencia_s_pieza"]) / op["piezas_simultaneas"]
    for ids in PREPARACIONES_CULATA:
        ops = [operaciones_culata[identificador] for identificador in ids]
        claves = {
            (
                op["recurso"],
                op["caso"],
                op["preparacion_s_lote"],
                op["piezas_lote_preparacion"],
            )
            for op in ops
        }
        if len(claves) != 1:
            raise ValueError(
                f"Preparaciones incompatibles en {ids}; revisar agrupación"
            )
        recurso, caso, tiempo, lote = claves.pop()
        importe = decimal(tiempo) / decimal(lote)
        grupos[recurso]["carga"] += importe
        preparaciones.append(
            {
                "recurso": recurso,
                "caso": caso,
                "preparacion_s_lote": tiempo,
                "piezas_lote_preparacion": lote,
                "preparacion_amortizada_s_pieza": float(importe),
                "operaciones": list(ids),
            }
        )
    puesto = tapa["puesto_estudio"]
    residencia_tapa = sum(map(decimal, puesto["residencias_filas_s"]))
    if residencia_tapa != decimal(puesto["residencia_total_s"]):
        raise ValueError("La suma de filas de tapa no coincide con su residencia")
    grupos[puesto["recurso"]] = {
        "operaciones": ["TAP-01 (E1 ATC validado DES)"],
        "carga": decimal(balance_tapa["ciclo_activo_s"])
        + decimal(balance_tapa["preparacion_centro_s_campana"])
        / balance_tapa["campana_preparacion_piezas_hipotesis"],
    }
    for op in balance_tapa["operaciones_finales_hipotesis"]:
        grupo = grupos.setdefault(
            op["recurso"], {"operaciones": [], "carga": Decimal(0)}
        )
        grupo["operaciones"].append(op["id"])
        grupo["carga"] += decimal(op["ocupacion_con_preparacion_s_pieza"])
    if set(grupos) != set(NOMBRES):
        raise ValueError("Revisar los puestos: las operaciones han cambiado de recurso")
    filas = [
        {
            "recurso": recurso,
            "puesto": NOMBRES[recurso],
            "operaciones": grupo["operaciones"],
            "residencia_equivalente_s_pieza": float(grupo["carga"]),
            "unidades_nominales": numero_unidades(grupo["carga"], horas),
            "unidades_por_calendario": [
                {
                    "espacio_id": c["espacio_id"],
                    "horas_nominales": c["horas_nominales"],
                    "unidades": numero_unidades(grupo["carga"], c["horas_nominales"]),
                }
                for c in calendarios
            ],
        }
        for recurso, grupo in grupos.items()
    ]
    culata = next(f for f in filas if f["recurso"] == "centro_culata")
    module = operaciones["dimensionamiento_culata"]
    width = module["cuerpo_reservado_m"][0] + sum(module["bandas_laterales_m"])
    length = module["cuerpo_reservado_m"][1] + sum(module["bandas_frontal_posterior_m"])
    calidad = decimal(module["sensibilidad_salida_buena"])
    entradas = balance_tapa["escenarios"][0]["entradas_anuales"]
    for fila in filas:
        rec = fila["recurso"]
        es_manual = rec in RECURSOS_MANUALES
        factor_rec = FRACCION_MANUAL if es_manual else DISPONIBILIDAD_MAQUINA_VDI3423
        u_techo = int(
            (
                decimal(entradas)
                * decimal(fila["residencia_equivalente_s_pieza"])
                / (decimal(horas) * 3600 * factor_rec)
            ).to_integral_value(rounding="ROUND_CEILING")
        )
        u_hist_085 = int(
            (
                decimal(entradas)
                * decimal(fila["residencia_equivalente_s_pieza"])
                / (decimal(horas) * 3600 * FRACCION_MANUAL)
            ).to_integral_value(rounding="ROUND_CEILING")
        )
        u_val = max(u_techo, UNIDADES_VALIDADAS_DES.get(rec, u_techo))
        fila["tipo_recurso"] = "manual" if es_manual else "maquina"
        fila["entradas_anuales_hipotesis"] = entradas
        fila["unidades_techo_vdi3423_996"] = u_techo
        fila["unidades_historico_085"] = u_hist_085
        fila["unidades_validadas_des"] = u_val
        fila["unidades_con_calidad_y_disponibilidad_hipotesis"] = u_val
    sensitivity_units = culata["unidades_con_calidad_y_disponibilidad_hipotesis"]
    hist_units_cul = culata["unidades_historico_085"]
    return {
        "estado": "dotacion_comercial_validada_vdi3423_des",
        "piezas_buenas_anuales_por_familia": VOLUMEN,
        "horas_nominales_comunes": horas,
        "intervalo_objetivo_s": horas * 3600 / VOLUMEN,
        "takt_nominal_entradas_s": float(decimal(horas) * 3600 / decimal(entradas)),
        "disponibilidad_tecnica_maquina_vdi3423": float(DISPONIBILIDAD_MAQUINA_VDI3423),
        "disponibilidad_tecnica_maquina_zf": float(DISPONIBILIDAD_MAQUINA_ZF),
        "fraccion_tiempo_manual_utilizable": float(FRACCION_MANUAL),
        "formula": "techo(entradas * carga / (3600 * horas * A_T)) con A_T=0,996 VDI 3423 en máquinas (+ reserva N-1 validada por DES en CUL-01) y f=0,85 en puestos manuales; el límite nominal (300.000 buenas) queda como cota inferior",
        "preparaciones_culata_hipotesis": preparaciones,
        "puestos": filas,
        "superficie_centros_culata": {
            "procedencia": "Hipotesis espacial de proyecto, no dimensiones de una maquina seleccionada.",
            "cuerpo_reservado_m": module["cuerpo_reservado_m"],
            "bandas_laterales_m": module["bandas_laterales_m"],
            "bandas_frontal_posterior_m": module["bandas_frontal_posterior_m"],
            "modulo_m": [width, length],
            "modulo_m2": width * length,
            "unidades_nominales": culata["unidades_nominales"],
            "total_nominal_m2": width * length * culata["unidades_nominales"],
            "unidades_techo_vdi3423_996": culata["unidades_techo_vdi3423_996"],
            "unidades_sensibilidad": sensitivity_units,
            "total_sensibilidad_m2": width * length * sensitivity_units,
            "unidades_historico_085": hist_units_cul,
            "total_historico_085_m2": width * length * hist_units_cul,
            "calidad_salida_buena": float(calidad),
            "limite": "Solo CUL-01: cuerpo, servicio y carga local (U-45-COM: 8+19+18 = 45 centros validados en DES). No incluye bancos, lavado, control, almacenes ni pasillos troncales. El histórico 48 (F_cap=0,85) se conserva solo como antecedente trazable.",
        },
        "limites": [
            "Apertura BASE nominal más exigente entre los calendarios existentes (5.640 h/año); no elige emplazamiento ni actualiza sus resultados.",
            "Nominales como límites inferiores (300.000 buenas); dotación validada U-45-COM sobre 303.461 entradas (η=0,9906) con disponibilidad técnica VDI 3423 A_T=0,996 en máquinas (+ margen DES N-1 en bahías dedicadas CUL-01) y fracción utilizable f=0,85 únicamente en los 5 puestos manuales de culata/tapa.",
            "El histórico 0,85 como disponibilidad de máquina queda retirado y se conserva únicamente en unidades_historico_085 como antecedente trazable.",
            "CUL-01.3 usa las huellas funcionales completas de escape y admision, la preforma de juntas y cuatro pasadas de estudio con plato funcional de 63 mm; no consume los 12 s del desahogo antiguo ni el tiempo rectangular de ToolGuide.",
            "Tapa: TAP-01 adopta E1 (ATC 4 conjuntos, 310,072 s ciclo) validado por DES; lavado de 210 s por lote de cuatro. Recepción común suma CUL-R y TAP-R antes del techo.",
            "Las unidades de bancos y controles son puestos equivalentes, no máquinas seleccionadas ni operarios. No se fijan cajas en metros, superficies, transporte o montaje.",
        ],
    }


def tabla(resultado):
    """Formatea la tabla Markdown del bloque automático de puestos."""
    lineas = [
        "| Puesto | Operaciones | Carga equivalente, s/pieza | Límite nominal | Dotación validada (VDI 3423 / DES) |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for fila in resultado["puestos"]:
        tiempo = f"{fila['residencia_equivalente_s_pieza']:.3f}".replace(".", ",")
        lineas.append(
            f"| {fila['puesto']} | {', '.join(fila['operaciones'])} | {tiempo} | {fila['unidades_nominales']} | {fila['unidades_con_calidad_y_disponibilidad_hipotesis']} |"
        )
    return "\n".join(lineas)


def main():
    """Genera recuento-puestos.json y actualiza el bloque de distribución-planta.md."""
    datos = {clave: _datos_sqlite.load(ROOT / ruta) for clave, ruta in ENTRADAS.items()}
    resultado = calcular(**datos)
    resultado["huellas_sha256"] = {
        ruta: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / ruta)).hexdigest()
        for ruta in [*ENTRADAS.values(), "scripts/fabricacion/calcular_recuento_puestos.py"]
    }
    destino = ROOT / "data/fabricacion/resultados/recuento-puestos.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        destino, resultado, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    documento = ROOT / "docs/distribucion-planta.md"
    texto = _datos_sqlite.read_text(documento, encoding="utf-8")
    inicio, fin = "<!-- recuento-puestos:inicio -->", "<!-- recuento-puestos:fin -->"
    antes, resto = texto.split(inicio)
    _, despues = resto.split(fin)
    _datos_sqlite.write_text(
        documento,
        antes + inicio + "\n" + tabla(resultado) + "\n" + fin + despues,
        encoding="utf-8",
    )
    print(tabla(resultado))


if __name__ == "__main__":
    main()
