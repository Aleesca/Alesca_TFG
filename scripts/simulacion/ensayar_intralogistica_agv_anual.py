"""Flota de aluminio y sensibilidades de intralogística AGV/AMR en el motor anual.

Compara sobre un lote de semillas emparejadas:
- Al = 6 activos frente a los 7 adoptados;
- sensibilidad de tráfico desacoplado inyectando únicamente ``retencion_en_origen`` media por flujo
  (obtenida de ``simular_trafico.py`` con los recorridos vacíos reales y tope 2 en ``TRUNK-CIG-M``);
- sensibilidad declarada de averías de AGV de 24 h y cota ``flota - 1`` sin reserva.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_intralogistica_agv_anual.py
"""

from __future__ import annotations

import json

import almacen_datos as datos
import corte_anual
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import paralelo
import piloto_integrado as piloto
import simular_trafico as trafico
from comprobar_entregas_cliente import peores_semillas
from simulador import planta

DESTINO = "data/fabricacion/resultados/cribado-agv-anual.json"
# Cuatro años de menor margen y dos de referencia, sin duplicar réplicas.
SEMILLAS = tuple(dict.fromkeys((*peores_semillas(4), *fiab.SEMILLAS)))[:6]
SEMILLA_CRITICA = SEMILLAS[0]
MITAD_ANO_S = (corte_anual.HORAS / 2.0) * 3600.0
BAJA_24H_S = 24.0 * 3600.0


def _variantes() -> dict[str, dict]:
    """Planta elegida y la misma con otro número de vehículos de aluminio."""
    base = planta.flota_adoptada()["Al"]
    return {f"al{n}": {"flota_extra": {"Al": n - base}} if n != base else {} for n in (6, 7)}


def _correr_variante(tarea: tuple[str, int, dict, dict]) -> tuple[str, int, dict]:
    """Ejecuta un año anual capturando métricas de plazo y desglose completo de flota AGV."""
    nombre, semilla, cambios, opciones_extra = tarea
    cota = fiab.cota_semanal_h()
    with piloto.capturar() as captura:
        fila = fiab.simular_ano(
            {
                "reparto": fiab.REPARTO_BASE,
                "semilla": semilla,
                "opciones": opciones_extra,
                **cambios,
            }
        )
    m = fila["margen_h"]
    if m is None:
        return (
            nombre,
            semilla,
            {
                "cumple": False,
                "colapso": True,
                "colapso_antes_agosto": fila.get("colapso_antes_agosto", False),
                "error": fila.get("error"),
                "margen_h": None,
                "margen_neto_semanal_h": None,
                "deficit_liberadas": None,
                "cabe_alm_pt_325": None,
                "espera_alm_ent_simultanea_max_bastidores": None,
                "disponibilidad_correctiva_pct": None,
                "flota_utilizacion_pct": {},
                "flota_desglose_h": {},
                "recargas_flota": {},
                "inactividad_maquinas_sin_medio_h": None,
                "espera_tramos_sin_medio_h": None,
            },
        )
    res_motor = captura["resultado"]
    manut = res_motor.manutencion
    util_pct = {
        g: None if u is None else round(100.0 * u, 2) for g, u in manut["flota_utilizacion"].items()
    }
    desglose_h = {
        g: {
            "cargado_h": round(d["cargado_s"] / 3600.0, 2),
            "devolucion_vacio_h": round(d["devolucion_vacio_s"] / 3600.0, 2),
            "aproximacion_vacia_h": round(d["aproximacion_vacia_s"] / 3600.0, 2),
            "recarga_h": round(d["recarga_s"] / 3600.0, 2),
            "averia_h": round(d["averia_s"] / 3600.0, 2),
            "pico_recargas_simultaneas": d["pico_recargas_simultaneas"],
        }
        for g, d in manut["flota_desglose"].items()
    }
    inact_sin_medio_h = round(sum(manut["inactividad_con_carga_sin_medio_s"].values()) / 3600.0, 2)
    sin_medio_tramos_h = round(sum(t["sin_medio_s"] for t in manut["tramos"].values()) / 3600.0, 2)
    resumen = {
        "cumple": fila["cumple"],
        "colapso": False,
        "margen_h": round(m, 3),
        "margen_neto_semanal_h": round(m - cota, 3),
        "deficit_liberadas": fila["deficit_liberadas"],
        "cabe_alm_pt_325": fila.get("cabe_alm_pt_325"),
        "espera_alm_ent_simultanea_max_bastidores": fila[
            "espera_alm_ent_simultanea_max_bastidores"
        ],
        "disponibilidad_correctiva_pct": round(fila["disponibilidad_correctiva_pct"], 4),
        "flota_utilizacion_pct": util_pct,
        "flota_desglose_h": desglose_h,
        "recargas_flota": res_motor.recargas_flota,
        "inactividad_maquinas_sin_medio_h": inact_sin_medio_h,
        "espera_tramos_sin_medio_h": sin_medio_tramos_h,
    }
    if semilla == SEMILLA_CRITICA:
        resumen["aproximacion_vacia_od"] = manut["aproximacion_vacia_od"]
    return nombre, semilla, resumen


def _resumir_lote(por_semilla: dict[str, dict]) -> dict:
    validas = [v for v in por_semilla.values() if v["margen_h"] is not None]
    margenes = [v["margen_h"] for v in validas]
    netos = [v["margen_neto_semanal_h"] for v in validas]
    grupos = list(validas[0]["flota_utilizacion_pct"]) if validas else []
    return {
        "n_semillas": len(por_semilla),
        "colapsos": len(por_semilla) - len(validas),
        "cumplen": sum(1 for v in validas if v["cumple"]),
        "cumplen_con_semanal": sum(
            1 for v in validas if v["cumple"] and v["margen_neto_semanal_h"] >= 0.0
        ),
        "cumplen_con_8h_netas": sum(
            1 for v in validas if v["cumple"] and v["margen_neto_semanal_h"] >= 8.0
        ),
        "todas_caben_alm_pt_325": len(validas) == len(por_semilla)
        and all(v["cabe_alm_pt_325"] for v in validas),
        "margen_min_h": min(margenes) if margenes else None,
        "margen_media_h": round(sum(margenes) / len(margenes), 3) if margenes else None,
        "margen_neto_min_h": min(netos) if netos else None,
        "espera_alm_ent_max_bastidores": max(
            (v["espera_alm_ent_simultanea_max_bastidores"] for v in validas),
            default=None,
        ),
        "flota_utilizacion_media_pct": {
            g: round(
                sum(v["flota_utilizacion_pct"][g] for v in validas) / len(validas),
                2,
            )
            for g in grupos
        },
        "pico_recargas_simultaneas_max": {
            g: max(v["flota_desglose_h"][g]["pico_recargas_simultaneas"] for v in validas)
            for g in grupos
        },
        "inactividad_maquinas_sin_medio_max_h": max(
            (v["inactividad_maquinas_sin_medio_h"] for v in validas),
            default=None,
        ),
    }


def _extraer_flujos_aproximacion(
    aprox_od: dict[str, dict[str, int]],
) -> list[tuple[str, str, str, str, int]]:
    """Convierte conteos OD de aproximación vacía de Al/Fe al formato ``flujos_extra`` de simular_trafico."""
    flujos_extra = []
    for grupo, pares in aprox_od.items():
        for par, viajes in sorted(pares.items()):
            origen, destino = par.split("->")
            if origen == destino or viajes <= 0:
                continue
            fid = f"APROX-{grupo}-{origen}-{destino}"
            flujos_extra.append((fid, grupo, origen, destino, int(viajes)))
    return flujos_extra


def calcular() -> dict:
    variantes = _variantes()
    tareas = [(nombre, s, cambios, {}) for nombre, cambios in variantes.items() for s in SEMILLAS]
    cribado: dict[str, dict[str, dict]] = {n: {} for n in variantes}
    for nombre, semilla, res in paralelo.mapear(_correr_variante, tareas):
        cribado[nombre][str(semilla)] = res

    # Tráfico desacoplado con las aproximaciones vacías de la planta elegida.
    aprox_od = cribado[f"al{planta.flota_adoptada()['Al']}"][str(SEMILLA_CRITICA)][
        "aproximacion_vacia_od"
    ]
    flujos_extra = _extraer_flujos_aproximacion(aprox_od)
    esc = trafico.escenario(
        trafico.Red(),
        trafico.flujos(),
        modo="alterno",
        vacios=True,
        portapiezas=True,
        relevos=True,
        w03b=True,
        flujos_extra=flujos_extra,
    )
    retencion = {
        k: v for k, v in esc["retencion_en_origen_por_flujo"].items() if not k.startswith("APROX-")
    }
    trafico_con_aprox = {
        "n_flujos_aproximacion": len(flujos_extra),
        "viajes_aproximacion_totales": sum(x[4] for x in flujos_extra),
        "subflotas": esc["subflotas"],
        "ocupacion_pasillos_pct": esc["ocupacion_pasillos_pct"],
        "flujos_mas_retenidos": esc["flujos_mas_retenidos"],
        "retencion_en_origen_por_flujo": retencion,
    }

    # Un año con la retención media de cada flujo, y otros con un vehículo averiado 24 h o de menos.
    ret_s = {k: v["media_s"] for k, v in retencion.items() if v["media_s"] > 0.0}
    casos = {"con_trafico": ({"retencion_trafico_por_flujo_s": ret_s}, {})}
    for sub in ("Al", "Fe"):
        casos[f"baja_24h_{sub}"] = {}, {"averias_flota": ((sub, 0, MITAD_ANO_S, BAJA_24H_S),)}
        casos[f"flota_menos_1_{sub}"] = {"flota_extra": {sub: -1}}, {}
    tareas_sens = [(n, SEMILLA_CRITICA, cambios, extra) for n, (cambios, extra) in casos.items()]

    sensibilidades: dict[str, dict] = {}
    for nombre, _semilla, res in paralelo.mapear(_correr_variante, tareas_sens):
        res.pop("aproximacion_vacia_od", None)
        sensibilidades[nombre] = res

    for nombre in cribado:
        cribado[nombre][str(SEMILLA_CRITICA)].pop("aproximacion_vacia_od", None)

    return {
        "hipotesis": {
            "semillas": list(SEMILLAS),
            "semilla_critica": SEMILLA_CRITICA,
            "espera_max_despacho_s": 1800.0,
            "recarga_escalonada_pct": 10.0,
            "duracion_recarga_s": 600.0,
            "cota_semanal_h": fiab.cota_semanal_h(),
            "nota_averias_agv": (
                "Sensibilidad declarada de baja explícita de 24 h sin reserva y cota flota-1; "
                "no extrapola el retardo de 120 s de ALM_5N ni presenta tasas de literatura como dato OEM."
            ),
        },
        "resumen_cribado": {n: _resumir_lote(v) for n, v in cribado.items()},
        "detalle_cribado": cribado,
        "trafico_desacoplado_con_aproximacion": trafico_con_aprox,
        "sensibilidades_trafico_y_averias": sensibilidades,
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(json.dumps(resultado["resumen_cribado"], ensure_ascii=False, indent=2))
    print("\nTráfico y averías")
    for k, v in resultado["sensibilidades_trafico_y_averias"].items():
        print(
            f"  {k:18s} | cumple={v['cumple']} | margen={v['margen_h']} h (neto {v['margen_neto_semanal_h']} h) "
            f"| alm_ent={v['espera_alm_ent_simultanea_max_bastidores']} bast | util={v['flota_utilizacion_pct']}"
        )
