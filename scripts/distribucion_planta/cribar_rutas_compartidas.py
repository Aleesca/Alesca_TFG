"""Cribado espacial y de coincidencia de rutas, no simulación dinámica."""

import json
from itertools import pairwise

import almacen_datos as datos
import distribucion_elegida
from _encaje_iu_grafo import construir_red
from replantear_muelles import BANDA_PEATONAL_M

ROOT = datos.ROOT
import dimensionar_intralogistica as motor

RESULTADOS = ROOT / "data/distribucion-planta/resultados"
INTRALOGISTICA = ROOT / "data/fabricacion/resultados/intralogistica-automatizada.json"
CUNAS_VACIAS_M2 = 9.6
CARGADOR_MIR_FRENTE_M = 4.0
CARGADOR_MIR_PROFUNDIDAD_M = 4.6


def _mapear_cruces_por_flujo(
    encaje_com: dict, flujos_medidos: list[dict]
) -> dict[str, tuple[str, ...]]:
    """Asigna a cada flujo O-D los cruces CR-U-COM-01..08 y fondo de saco TRUNK-DIV-W que atraviesa."""
    distribucion = distribucion_elegida.cargar(encaje_com)
    layout = distribucion["layout"]
    cruces = distribucion["cruces_catalogados"]["cruces"]
    graph, bay_ports, _, points_per_aisle, *_ = construir_red(layout)
    mapa: dict[str, tuple[str, ...]] = {}
    for fila in flujos_medidos:
        fid = fila["id"]
        nodo_o = motor._mapear_nodo(fila["origen"], True, fid)
        nodo_d = motor._mapear_nodo(fila["destino"], False, fid)
        if nodo_o not in bay_ports or nodo_d not in bay_ports:
            continue
        tr = motor._trazar_ruta_corta(
            graph,
            bay_ports,
            points_per_aisle,
            nodo_o,
            nodo_d,
        )
        tocados: list[str] = []
        nodos = tr["nodos"]
        for c in cruces:
            cx, cy = c["ubicacion_m"]
            for (x1, y1), (x2, y2) in pairwise(nodos):
                if (
                    min(x1, x2) - 3.0 <= cx <= max(x1, x2) + 3.0
                    and min(y1, y2) - 3.0 <= cy <= max(y1, y2) + 3.0
                ):
                    tocados.append(c["id"])
                    break
        if "TRUNK-DIV-W" in tr["pasillos"]:
            tocados.append("TRUNK-DIV-W")
        # Interacciones en cabeceras Este frente a PED-E (CR-U-COM-06..08)
        if any(x >= 165.0 for x, _ in nodos):
            for pasillo, cruce in (
                ("TRUNK-SEP-FE", "CR-U-COM-06"),
                ("TRUNK-CIG-M", "CR-U-COM-07"),
                ("TRUNK-N", "CR-U-COM-08"),
            ):
                if pasillo in tr["pasillos"]:
                    tocados.append(cruce)
        mapa[fid] = tuple(dict.fromkeys(tocados))
    return mapa


def calcular():
    encaje = datos.load(RESULTADOS / "encaje-comercial.json")
    layout = distribucion_elegida.cargar(encaje)["layout"]
    por_id = {e["id"]: e for e in layout["elementos"]}
    flota = datos.load(INTRALOGISTICA)
    flujos = flota["desglose_cargas_y_flujos"]["flujos_od_medidos"]
    cruces = _mapear_cruces_por_flujo(encaje, flujos)
    graph, ports, _, points, *_ = construir_red(layout)
    grupos = {
        "Al": motor.FLUJOS_AL_TALLER,
        "Fe": motor.FLUJOS_FE_TALLER,
        "Termico": motor.FLUJOS_TERMICO,
        "Manual": {"W-01", "W-02", "W-03A", "W-03B"},
    }
    tramos = {}
    conflictos = {
        c["id"]: {} for c in distribucion_elegida.cargar(encaje)["cruces_catalogados"]["cruces"]
    }
    for f in flujos:
        fid = f["id"]
        grupo = next((g for g, ids in grupos.items() if fid in ids), None)
        if grupo is None:
            continue
        origen = motor._mapear_nodo(f["origen"], True, fid)
        destino = motor._mapear_nodo(f["destino"], False, fid)
        if origen not in ports or destino not in ports:
            continue
        ruta = motor._trazar_ruta_corta(graph, ports, points, origen, destino)
        for p in ruta["pasillos"]:
            tramos.setdefault(p, {}).setdefault(grupo, []).append(fid)
        for c in cruces.get(fid, ()):
            conflictos.setdefault(c, {}).setdefault(grupo, []).append(fid)
    anchos = {}
    for p in (
        "TRUNK-MID1",
        "TRUNK-MID2",
        "TRUNK-DIV-W",
        "TRUNK-SEP-FE",
        "TRUNK-CIG-M",
        "BR-AL1N",
    ):
        e = por_id[p]
        ancho = min(e["ancho_m"], e["alto_m"])
        anchos[p] = {
            "ancho_m": ancho,
            "flujos": tramos.get(p, {}),
            "si_banda_peatonal_1_2_m": {
                "vehicular_m": round(ancho - BANDA_PEATONAL_M, 2),
                "margen_mir_doble_plena_m": round(ancho - BANDA_PEATONAL_M - 3.8, 2),
                "margen_mir_doble_reducida_m": round(ancho - BANDA_PEATONAL_M - 2.9, 2),
            },
        }
        # Referencias de una sola maniobra, no carriles para tráfico simultáneo.
        if any(g in tramos.get(p, {}) for g in ("Al", "Fe")):
            anchos[p]["cribado_mir_giro_90_m"] = round(ancho - 1.90, 2)
        if "Termico" in tramos.get(p, {}):
            anchos[p]["cribado_mp2000_giro_90_m"] = round(ancho - 2.0, 2)
        if p == "BR-AL1N":
            anchos[p]["cribado_t300_paso_m"] = round(ancho - 0.60, 2)
    base = por_id["BASE-MAN-CUL"]["superficie_m2"]
    almacenes = flota["desglose_cargas_y_flujos"]["almacenes_5n"]
    zonas_pd = {
        nombre: almacenes[clave] for nombre, clave in (("ENT", "alm_ent"), ("PT", "alm_pt"))
    }
    subflotas = {
        s["id"]: {
            "activos": s["activos_base"],
            "reserva": s["standby_fisico_n_mas_1"],
            "fisicos": s["parque_fisico_total"],
        }
        for s in flota["subflotas_agv_amr"]
    }
    return {
        "tramos": anchos,
        "cruces_y_flujos": conflictos,
        "subflotas": subflotas,
        "base_cul": {
            "superficie_m2": base,
            "cunas_vacias_m2": CUNAS_VACIAS_M2,
            "resto_aritmetico_m2": round(base - CUNAS_VACIAS_M2, 2),
        },
        "pd_almacenes": {
            "huecos_propuestos_por_almacen": {
                n: z["huecos_nivel_1_pd_propuestos"] for n, z in zonas_pd.items()
            },
            "margen_antes": {n: z["margen_huecos_sobre_minimo"] for n, z in zonas_pd.items()},
            "margen_despues": {
                n: z["huecos_netos_tras_pd_nivel1"] - z["huecos_minimos_requeridos"]
                for n, z in zonas_pd.items()
            },
            "ubicacion_acotada": False,
            "simultaneidad_acreditada": False,
        },
        "alternativas_almacen": {
            "automatico": {
                "reserva_almacen": subflotas["ALM_5N_RETRACTIL"]["reserva"],
                "recarga": "Autocarga fuera de maniobras; número y ubicación no definidos.",
            },
            "tripulado": {
                "reserva_retractil_comun": 1,
                "recarga": "Según batería; estudiar local ventilado para plomo.",
            },
            "comun": "Restantes reservas por subflota en subflotas; no se acreditan emplazamientos ni número de cargadores.",
        },
        "cargador_mir": {
            "frente_m": CARGADOR_MIR_FRENTE_M,
            "profundidad_libre_m": CARGADOR_MIR_PROFUNDIDAD_M,
            "superficie_rectangular_referencia_m2": CARGADOR_MIR_FRENTE_M
            * CARGADOR_MIR_PROFUNDIDAD_M,
        },
        "limites": [
            "Las rutas de menor distancia son ejes O-D; no son trayectorias ni garantizan simultaneidad.",
            "W-03B es sensibilidad sin frecuencia conocida; S-01/S-02 y cuarentenas no están aquí mapeados como rutas manuales completas.",
            "La banda de 1,20 m es una hipótesis de cribado, no una implantación; PED-E es independiente.",
            "Los anchos MiR solo aplican si se selecciona ese modelo; no incluyen barrido de giro ni franja de protección.",
            "Las comparaciones de giro no prueban envolvente cargada, esquina ni funcionamiento simultáneo; T300 sin radio de giro en los datos.",
            "El resto de BASE-MAN-CUL es aritmético y no acredita plazas ni acceso.",
            "No hay emplazamientos acotados de P&D, reserva, ni cargadores; no se certifica capacidad espacial.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
