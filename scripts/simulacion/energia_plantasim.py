"""Banda parcial de energía en los intervalos observados por el DES."""

from collections import Counter

import almacen_datos as datos
import calcular_costes_complementarios as costes
import calcular_costes_energia as energia
from simulador import planta


def estimar(modelo, fases, ventana, balance):
    censo = {e["id"]: e for e in datos.load(energia.CENSO_ESPECIAL, pointer="/equipos")}
    componentes = censo["CUL-03"]["componentes_kw"]
    secado_kw = componentes["ventilador_secado"] + componentes["calentador_secado"]
    horno_kw = censo["OP-80"]["potencia_calefaccion_kw"]
    cnc = {r for grupo in planta.CON_HUSILLO.values() for r in grupo}
    lavadoras = {modelo["ruta"][op]["recurso"] for op in costes.PUESTOS_LAVADO}
    a, b = ventana.inicio_s, ventana.fin_s
    ocupacion = Counter()
    secado = horno = 0.0
    for e in fases:
        h = max(0, min(b, e["fin_s"]) - max(a, e["inicio_s"])) / 3600
        ocupacion[e["recurso"]] += h
        if not e["fase"]:
            continue
        op = e["operacion"]
        nombre = modelo["ruta"][op]["fases"][e["fase"] - 1]["nombre"]
        if op == "CUL-03" and nombre == "secado":
            secado += h * secado_kw
        if op == "OP-80" and nombre == "subida_y_meseta_de_revenido":
            horno += h * horno_kw
    unidades = Counter(u["recurso"] for u in modelo["unidades"])
    produccion = sum(ocupacion[r] for r in cnc)
    apertura = sum(unidades[r] for r in cnc) * (b - a) / 3600
    centros = (
        produccion * costes.CNC_KW["produccion"] + (apertura - produccion) * costes.CNC_KW["reposo"]
    )
    lavado_h = sum(ocupacion[r] for r in lavadoras)
    conformes = sum(v["buenas"] for v in balance.values())
    bandas = {}
    for extremo, kw, cuota in zip(
        ("inferior", "superior"), costes.LAVADORA_KW, costes.SERVICIOS_SOBRE_CNC, strict=True
    ):
        # El comparable de lavado ya incluye el secado de CUL-03.
        desglose = {
            "horno": horno,
            "secado": secado,
            "cnc": centros,
            "lavado_sin_secado_cul": max(0, lavado_h * kw - secado),
            "servicios": centros * cuota,
        }
        total = sum(desglose.values())
        bandas[extremo] = {
            "kwh": total,
            "kwh_por_conforme": total / conformes if conformes else None,
            "grupos_kwh": desglose,
        }
    return {
        "intervalo_s": [a, b],
        "conformes": conformes,
        "bandas": bandas,
        "cobertura": {
            "cnc": sorted(cnc),
            "lavadoras": sorted(lavadoras),
            "horno": "OP-80",
            "sin_estimacion": sorted(
                set(unidades) - cnc - lavadoras - {modelo["ruta"]["OP-80"]["recurso"]}
            ),
        },
        "criterio": "Potencia plena en fases térmicas. CNC comparable en trabajo y reposo durante el resto de la ventana. Lavado por hora ocupada y servicios sobre CNC. Sin transporte.",
    }
