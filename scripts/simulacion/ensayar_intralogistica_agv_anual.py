"""Cribado emparejado y sensibilidades de intralogística AGV/AMR en el motor anual.

Compara sobre un lote de semillas emparejadas:
- regla previa sin matriz de posiciones ni recarga;
- posición individual + aproximación vacía + recarga escalonada del 10 % (con y sin L-01/L-03A);
- despacho por carga más cercana con tope de espera frente a zonificación 3+3 en Aluminio;
- Al = 6 activos frente a Al = 7 activos;
- sensibilidad de tráfico desacoplado inyectando únicamente ``retencion_en_origen`` media por flujo
  (obtenida de ``simular_trafico.py`` con los recorridos vacíos reales y tope 2 en ``TRUNK-CIG-M``);
- sensibilidad declarada de averías de AGV de 24 h y cota ``flota - 1`` sin reserva.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_intralogistica_agv_anual.py
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import piloto_integrado as piloto
import simular_trafico as trafico
from simulador import planta

DESTINO = "data/fabricacion/resultados/cribado-agv-anual.json"
SEMILLAS = (20263054, 20263035, 20263033, 20263055, 20263001, 20263002)
SEMILLA_CRITICA = 20263054
MITAD_ANO_S = (ajuste.HORAS / 2.0) * 3600.0
BAJA_24H_S = 24.0 * 3600.0


def _variantes() -> dict[str, dict]:
    """Construye las variantes del cribado con valores explícitos respecto a la flota adoptada."""
    al_base = planta.flota_adoptada()["Al"]
    d6 = {"Al": 6 - al_base} if al_base != 6 else {}
    d7 = {"Al": 7 - al_base} if al_base != 7 else {}
    return {
        "legacy_sin_matriz": {
            "modelo_agv_posiciones": False,
            "incluir_frontera_op_in": False,
            **({"flota_extra": d6} if d6 else {}),
        },
        "pos_cercana_al6": {
            "modelo_agv_posiciones": True,
            "despacho_agv": "cercana",
            "incluir_frontera_op_in": False,
            **({"flota_extra": d6} if d6 else {}),
        },
        "pos_cercana_al6_frontera": {
            "modelo_agv_posiciones": True,
            "despacho_agv": "cercana",
            "incluir_frontera_op_in": True,
            **({"flota_extra": d6} if d6 else {}),
        },
        "pos_zonif_3_3_al6": {
            "modelo_agv_posiciones": True,
            "despacho_agv": "zonificada_al",
            "incluir_frontera_op_in": False,
            **({"flota_extra": d6} if d6 else {}),
        },
        "pos_cercana_al7": {
            "modelo_agv_posiciones": True,
            "despacho_agv": "cercana",
            "incluir_frontera_op_in": False,
            **({"flota_extra": d7} if d7 else {}),
        },
        "pos_cercana_al7_frontera": {
            "modelo_agv_posiciones": True,
            "despacho_agv": "cercana",
            "incluir_frontera_op_in": True,
            **({"flota_extra": d7} if d7 else {}),
        },
    }


def _correr_variante(tarea: tuple[str, int, dict, dict]) -> tuple[str, int, dict]:
    """Ejecuta un año anual capturando métricas de plazo y desglose completo de flota AGV."""
    nombre, semilla, cambios, opciones_extra = tarea
    t0 = time.perf_counter()
    cota = fiab._cota_semanal_h()
    with piloto.capturar() as captura:
        res_w = fiab._simular_tarea_worker(
            {
                "bloque": "C_AGV",
                "clave": f"{nombre}_s{semilla}",
                "reparto": fiab.REPARTO_BASE,
                "semilla": semilla,
                "escenario": piloto.CASO_BASE["id"],
                "cambios": cambios,
                "opciones": opciones_extra,
            }
        )
    fila = res_w["fila"]
    m = fila.get("margen_h")
    if m is None or "resultado" not in captura:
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
                "duracion_s": round(time.perf_counter() - t0, 2),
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
        "espera_alm_ent_simultanea_max_bastidores": fila.get(
            "espera_alm_ent_simultanea_max_bastidores",
            fila.get("espera_alm_ent_simultanea_bastidores"),
        ),
        "disponibilidad_correctiva_pct": round(fila["disponibilidad_correctiva_pct"], 4),
        "flota_utilizacion_pct": util_pct,
        "flota_desglose_h": desglose_h,
        "recargas_flota": res_motor.recargas_flota,
        "inactividad_maquinas_sin_medio_h": inact_sin_medio_h,
        "espera_tramos_sin_medio_h": sin_medio_tramos_h,
        "duracion_s": round(time.perf_counter() - t0, 2),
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
    mapa_grupo = {"Al": "Al", "Fe": "Fe"}
    flujos_extra = []
    for grupo, pares in aprox_od.items():
        g_traf = mapa_grupo.get(grupo)
        if not g_traf:
            continue
        for par, viajes in sorted(pares.items()):
            origen, destino = par.split("->")
            if origen == destino or viajes <= 0:
                continue
            # El grafo de tráfico agrupa CUL-01-BRUTO y CUL-01-CIERRES bajo CUL-01 salvo por _mapear_nodo.
            fid = f"APROX-{g_traf}-{origen}-{destino}"
            flujos_extra.append((fid, g_traf, origen, destino, int(viajes)))
    return flujos_extra


def calcular(procesos: int = 8) -> dict:
    variantes = _variantes()
    tareas = [(nombre, s, cambios, {}) for nombre, cambios in variantes.items() for s in SEMILLAS]
    cribado: dict[str, dict[str, dict]] = {n: {} for n in variantes}
    with ProcessPoolExecutor(max_workers=procesos, initializer=fiab._init_worker) as pool:
        for nombre, semilla, res in pool.map(_correr_variante, tareas):
            cribado[nombre][str(semilla)] = res

    # Tráfico desacoplado con las aproximaciones vacías del cribado (Al=6 y Al=7 con frontera).
    red = trafico.Red()
    f_traf = trafico.flujos()
    trafico_con_aprox = {}
    retenciones_por_caso = {}
    for caso_ref, activos_al in (("pos_cercana_al7", 7), ("pos_cercana_al7_frontera", 7)):
        aprox_od = cribado[caso_ref][str(SEMILLA_CRITICA)].get("aproximacion_vacia_od") or {}
        if not aprox_od:
            continue
        flujos_extra = _extraer_flujos_aproximacion(aprox_od)
        f_mod = {**f_traf, "activos": {**f_traf["activos"], "TALLER_AL_HORIZ": activos_al}}
        esc = trafico.escenario(
            red,
            f_mod,
            modo="alterno",
            vacios=True,
            portapiezas=True,
            relevos=True,
            w03b=True,
            flujos_extra=flujos_extra,
        )
        trafico_con_aprox[caso_ref] = {
            "n_flujos_aproximacion": len(flujos_extra),
            "viajes_aproximacion_totales": sum(x[4] for x in flujos_extra),
            "subflotas": esc["subflotas"],
            "ocupacion_pasillos_pct": esc["ocupacion_pasillos_pct"],
            "flujos_mas_retenidos": esc["flujos_mas_retenidos"],
            "retencion_en_origen_por_flujo": {
                k: v
                for k, v in esc["retencion_en_origen_por_flujo"].items()
                if not k.startswith("APROX-")
            },
        }
        retenciones_por_caso[caso_ref] = {
            k: v["media_s"]
            for k, v in esc["retencion_en_origen_por_flujo"].items()
            if not k.startswith("APROX-") and v["media_s"] > 0.0
        }

    # Sensibilidad anual inyectando exclusivamente retencion_en_origen media por flujo + averías AGV 24h / flota-1.
    tareas_sens = []
    for caso_ref in ("pos_cercana_al7", "pos_cercana_al7_frontera"):
        base_c = dict(variantes[caso_ref])
        if caso_ref in retenciones_por_caso:
            tareas_sens.append(
                (
                    f"{caso_ref}_con_trafico",
                    SEMILLA_CRITICA,
                    {**base_c, "retencion_trafico_por_flujo_s": retenciones_por_caso[caso_ref]},
                    {},
                )
            )
        for sub in ("Al", "Fe"):
            tareas_sens.append(
                (
                    f"{caso_ref}_baja_24h_{sub}",
                    SEMILLA_CRITICA,
                    base_c,
                    {"averias_flota": ((sub, 0, MITAD_ANO_S, BAJA_24H_S),)},
                )
            )
            flota_m1 = dict(base_c.get("flota_extra") or {})
            flota_m1[sub] = flota_m1.get(sub, 0) - 1
            tareas_sens.append(
                (
                    f"{caso_ref}_cota_flota_menos_1_{sub}",
                    SEMILLA_CRITICA,
                    {**base_c, "flota_extra": flota_m1},
                    {},
                )
            )

    sensibilidades: dict[str, dict] = {}
    with ProcessPoolExecutor(max_workers=procesos, initializer=fiab._init_worker) as pool:
        for nombre, _semilla, res in pool.map(_correr_variante, tareas_sens):
            res.pop("aproximacion_vacia_od", None)
            sensibilidades[nombre] = res

    # Quitar el diccionario grande de OD de cada trayectoria del resumen general; dejar solo resumen compacto.
    for nombre in cribado:
        cribado[nombre][str(SEMILLA_CRITICA)].pop("aproximacion_vacia_od", None)

    return {
        "hipotesis": {
            "semillas": list(SEMILLAS),
            "semilla_critica": SEMILLA_CRITICA,
            "espera_max_despacho_s": 1800.0,
            "recarga_escalonada_pct": 10.0,
            "duracion_recarga_s": 600.0,
            "cota_semanal_h": fiab._cota_semanal_h(),
            "nota_averias_agv": (
                "Sensibilidad declarada de baja explícita de 24 h sin reserva y cota flota-1; "
                "no extrapola el retardo de 120 s de ALM_5N ni presenta tasas de literatura como dato OEM."
            ),
        },
        "resumen_cribado": {n: _resumir_lote(v) for n, v in cribado.items()},
        "detalle_cribado": cribado,
        "trafico_desacoplado_con_aproximacion": trafico_con_aprox,
        "sensibilidades_trafico_y_averias_s20263054": sensibilidades,
    }


if __name__ == "__main__":
    resultado = calcular(procesos=8)
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(json.dumps(resultado["resumen_cribado"], ensure_ascii=False, indent=2))
    print("\n=== SENSIBILIDADES TRAFICO Y AVERIAS (s20263054) ===")
    for k, v in resultado["sensibilidades_trafico_y_averias_s20263054"].items():
        print(
            f"  {k:44s} | cumple={v['cumple']} | margen={v['margen_h']} h (neto {v['margen_neto_semanal_h']} h) "
            f"| alm_ent={v['espera_alm_ent_simultanea_max_bastidores']} bast | util={v['flota_utilizacion_pct']}"
        )
