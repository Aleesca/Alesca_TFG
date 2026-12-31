"""Escenario de ruta: corte, auxiliares, residencia y ocupación separados.

Ejecutar con scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_ruta_completa.py.
No adopta capacidades ni introduce tiempos en la simulación de planta.
"""

import json
import math

import almacen_datos as datos

ROOT = datos.ROOT
DATA = ROOT / "data/fabricacion"
DESCARGA_CULATA_S_HIPOTESIS = 30.0


def main():
    """Calcula y publica los tiempos de operación, residencia y ocupación."""
    inputs = datos.load("data/fabricacion/operaciones-estudio.json")
    guide = datos.load(inputs["fuentes"]["toolguide"])["consultas"]

    def guide_time(prefix):
        matches = [x for x in guide if x["operacion"].startswith(prefix)]
        assert len(matches) == 1, prefix
        m, s = matches[0]["resultado_primero"]["tiempo_toolguide"].split()[0].split(":")
        return 60 * float(m) + float(s)

    def feed_time(length, diameter, vc, fn):
        return 60 * length / (1000 * vc / (math.pi * diameter) * fn)

    results = []
    for op in inputs["operaciones"]:
        model, base = op["modelo"], op["base"]
        auxiliares = dict(op["auxiliares_s"])
        desglose = {}
        if model == "manual":
            t = base
            if op["id"] == "CUL-04":
                auxiliares["manipulacion"] -= DESCARGA_CULATA_S_HIPOTESIS
                assert auxiliares["manipulacion"] >= 0
        elif model == "inferior":
            t = guide_time("Planeado del plano inferior de culata")
        elif model == "cierres":
            # Las dos consultas de cierres ya están identificadas por huella.
            # El avance de cada consulta se reduce en proporción si su par
            # supera el par continuo del husillo.
            par_continuo = base["par_continuo_husillo_Nm"]
            cierres = [
                x
                for x in guide
                if "huella" in x["operacion"].lower() and "cierre" in x["operacion"].lower()
            ]
            assert cierres, "No se localizaron consultas de cierres"
            t = sum(
                guide_time(x["operacion"])
                * max(1, x["resultado_primero"]["desbaste"]["par_Nm"] / par_continuo)
                for x in cierres
            )
            # Las consultas no cubren las islas centrales: una pasada con la fresa de menor diámetro.
            menor = min((x["resultado_primero"] for x in cierres), key=lambda r: r["DCX_mm"])
            recorrido = base["longitud_islas_centrales_mm"] + menor["DCX_mm"]
            t += 60 * recorrido / menor["desbaste"]["vf_mm_min"]
        elif model == "fresado_laterales":
            lateral_toolguide = datos.load(inputs["fuentes"]["toolguide_lateral_ra"])
            # Planeado de bocas (25,369 s * 2) + desahogo local extremo con fresa Ø25 (6 s * 2 = 12 s)
            t = 2 * lateral_toolguide["resultado"]["tiempo_s_por_lateral"] + 12.0
        elif model == "fresado_juntas_nominal":
            geometry = datos.load("data/fabricacion/interfaces-laterales-culata.json")
            length = abs(
                geometry["fresado"]["centros_x_mm"][1] - geometry["fresado"]["centros_x_mm"][0]
            )
            assert math.isclose(length, base["longitud_por_pasada_mm"])
            assert all(r["reserva_fuera_barrido_mm3"] < 1e-6 for r in geometry["resultados"])
            t = (
                60
                * length
                * base["pasadas_totales"]
                / (base["rpm"] * base["filos"] * base["fz_mm"])
            )
        elif model == "laterales":
            lateral = datos.load("data/fabricacion/cierre-geometria-proceso.json")["intencion_1"]
            # Solo los dominios medidos de la esfera; queda reserva fuera.
            t = (
                60
                * lateral["area_barrida_centros_mm2"]
                * (lateral["capas_desbaste"] / lateral["pasos_mm"][0] + 1 / lateral["pasos_mm"][1])
                / lateral["avance_mm_min"]
            )
        elif model == "recorrido":
            t = feed_time(base["L_mm"], base["D_mm"], base["vc"], base["z"] * base["fz"])
        elif model == "guias":
            entrada = base["entrada_inclinada_mm"]
            t = 8 * (
                feed_time(entrada, 5.8, 80, 0.1 * base["factor_avance_entrada"])
                + feed_time(16 - entrada, 5.8, 80, 0.1)
                + feed_time(16, 6.005, 30, 0.05)
            )
        elif model == "cajas":
            t = datos.load("data/fabricacion/tiempos-cajas-preliminares.json")[
                "tiempo_corte_ocho_cajas_s"
            ]
        elif model == "lavado_culata":
            fuente = "data/fabricacion/soluciones-procesos-posteriores.json"
            puntero = "/lavado/culata/tiempos_s"
            lavado = datos.load(ROOT / fuente, pointer=puntero)
            carga = lavado["carga"]
            t = lavado["total"] - carga
            auxiliares["manipulacion"] += carga + DESCARGA_CULATA_S_HIPOTESIS
            desglose["manipulacion_lavado"] = {
                "carga_s": carga,
                "fuente_carga": f"{fuente}#{puntero}/carga",
                "descarga_s": DESCARGA_CULATA_S_HIPOTESIS,
                "criterio_descarga": "Hipótesis de simetría con la carga, trasladada desde la manipulación de CUL-04 (operaciones-estudio.json#/operaciones/9).",
            }
        else:
            raise ValueError(model)
        assert math.isfinite(t) and t >= 0
        residence = t + sum(auxiliares.values())
        batch = op["lote"]
        preparation_batch = batch if batch > 1 else 20
        results.append(
            {
                "id": op["id"],
                "recurso": op["recurso"],
                "caso": op["caso"],
                "proceso_s": round(t, 3),
                "auxiliares_s": auxiliares,
                **desglose,
                "residencia_s_pieza": round(residence, 3),
                "intervalo_escenario_s": [round(residence * f, 3) for f in (0.8, 1.5)],
                "piezas_simultaneas": batch,
                "ocupacion_s_ciclo": round(residence, 3),
                "ocupacion_equivalente_s_pieza": round(residence / batch, 3),
                "preparacion_s_lote": op["preparacion_s_lote"],
                "piezas_lote_preparacion": preparation_batch,
                "preparacion_amortizada_s_pieza": op["preparacion_s_lote"] / preparation_batch,
            }
        )
    assert len({x["id"] for x in results}) == len(results)
    cases = datos.load("data/fabricacion/casos-comprobacion-amarres.json")["definicion_operativa"]
    assert all(x["caso"] in cases for x in results)
    selected = [x for x in results if x["id"].startswith("CUL")]
    totals = {
        "CUL": {
            "residencia_secuencial_s_sin_colas": round(
                sum(x["residencia_s_pieza"] for x in selected), 3
            ),
            "preparacion_amortizada_s_pieza": sum(
                x["preparacion_amortizada_s_pieza"] for x in selected
            ),
            "adicion_no_resuelta": "esperas por recursos",
            "consumo": "Definicion nominal de culata para simulacion; CUL-01.3 usa huellas funcionales completas, PF-CUL-J y cuatro pasadas de estudio con plato funcional D63.",
            "ocupacion_por_recurso_s_pieza": {
                resource: round(
                    sum(
                        x["ocupacion_equivalente_s_pieza"]
                        for x in selected
                        if x["recurso"] == resource
                    ),
                    3,
                )
                for resource in sorted({x["recurso"] for x in selected})
            },
        }
    }
    limits = inputs["limites_esenciales"]
    area = sum(limits["lateral"]["areas_planas_mm2"])
    vf = 1000 * 100 / (math.pi * 5) * 2 * 0.02
    output = {
        "estado": inputs["estado"],
        "entrada": "data/fabricacion/operaciones-estudio.json",
        "modelo": "Sumas secuenciales sin solape de una pieza. Ocupación dividida por lote solo en recurso compartido. Preparación separada.",
        "limites": inputs["escenarios"],
        "operaciones": results,
        "totales": totals,
        "cribas_limites_esenciales": {
            "acabado_plano_por_area_s": round(60 * area / (0.1 * vf), 3),
            "alcance_area": "Solo A/p de acabado plano; excluye desbaste, bordes, entradas, huecos y transiciones. No es tiempo de operación ni cota rigurosa de trayectoria.",
        },
    }
    datos.save(DATA / "tiempos-ruta-estudio.json", output)
    print(json.dumps(totals, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
