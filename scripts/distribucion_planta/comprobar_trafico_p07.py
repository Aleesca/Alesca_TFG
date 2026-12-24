"""Cribado espacial y de coincidencia de rutas, no simulación dinámica."""

import json
import sys
from pathlib import Path

import almacen_datos as datos
import distribucion_elegida

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/simulacion"))
import dimensionar_intralogistica as motor  # noqa: E402

RESULTADOS = ROOT / "data/distribucion-planta/resultados"
INTRALOGISTICA = (
    ROOT / "data/fabricacion/resultados/intralogistica-automatizada.json"
)
BANDA_PEATONAL_M = 1.2
CUNAS_VACIAS_M2 = 9.6
CARGADOR_MIR_FRENTE_M = 4.0
CARGADOR_MIR_PROFUNDIDAD_M = 4.6


def calcular():
    encaje = datos.load(RESULTADOS / "encaje-comercial.json")
    layout = distribucion_elegida.cargar(encaje)["layout"]
    por_id = {e["id"]: e for e in layout["elementos"]}
    flota = datos.load(INTRALOGISTICA)
    flujos = flota["desglose_cargas_y_flujos"]["flujos_od_medidos"]
    cruces = motor._mapear_cruces_por_flujo(encaje, flujos)
    graph, ports, _, points, _, _ = motor._construir_grafo_detalle(layout)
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
        nombre: almacenes[clave]
        for nombre, clave in (("ENT", "alm_ent"), ("PT", "alm_pt"))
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
            "margen_antes": {
                n: z["margen_huecos_sobre_minimo"] for n, z in zonas_pd.items()
            },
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
