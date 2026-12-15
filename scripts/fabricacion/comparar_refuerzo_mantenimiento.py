"""Compara refuerzo interno y traslado del preventivo para el corte anual.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/fabricacion/comparar_refuerzo_mantenimiento.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(str(ROOT / "scripts" / p) for p in ("plantilla", "distribucion_planta", "simulacion"))
import almacen_datos as datos
import calcular_aparcamiento_operativo as parking
import calcular_costes_laboral as laboral
import cuadrante_anual_u45 as cuadrante
import dimensionar_ajuste_minimo_u45 as ajuste

DESTINO = "results/costes/comparativa-refuerzo-mantenimiento-v300000.json"


def calcular():
    sim = datos.load("data/fabricacion/resultados/ajuste-minimo-u45.json")
    lab = datos.load("results/costes/costes-laboral-v300000.json")
    mant = datos.load("results/costes/costes-mantenimiento-v300000.json")
    cuad = datos.load(cuadrante.DESTINO)
    aparc = datos.load(parking.DESTINO)
    sup = datos.load(cuadrante.VALIDACION_SUP08)
    entradas = lab["parametros_internos_nivel_1"]
    horas = entradas["mantenimiento_preventivo_h"]
    criterio_riesgo = sim["criterio_riesgo"]
    cuotas = criterio_riesgo["cupos_liberadas"]
    limite = sim["horas_anuales"]

    casos = {}
    for nombre in ("cov3", "cov3_vent", "cov4"):
        filas = [r for r in sim["des_anual"].values() if r["cadencia_pz_h"] == 54.1 and r["mantenimiento"] == nombre]
        if not filas or len({(r["semilla"], r["reparto_mec"]) for r in filas}) != len(filas):
            raise ValueError(f"Simulaciones ausentes o duplicadas para {nombre}")
        resultados = []
        for r in sorted(filas, key=lambda x: (x["reparto_mec"], x["semilla"])):
            ev = ajuste.evaluar(r, criterio_riesgo)
            faltan = {k: int(ev["por_familia"][k]["deficit_liberadas"]) for k in cuotas}
            resultados.append(
                {
                    "semilla": r["semilla"],
                    "reparto_mecanico": r["reparto_mec"],
                    "margen_h": ev["margen_criterio_h"],
                    "piezas_sin_liberar": faltan,
                    "cumple": bool(ev["cumple"]),
                }
            )
        casos[nombre] = {
            "simulaciones": resultados,
            "cumplen": sum(r["cumple"] for r in resultados),
            "total_casos": len(resultados),
            "peor_margen_h": min(r["margen_h"] for r in resultados),
        }

    escenarios = ("base_sin_ausencias", *cuadrante.ESCENARIOS_AUSENCIA)
    plantilla = {}
    for nombre in escenarios:
        base = cuad["escenarios"][nombre]
        tasa = base["ausencia"]
        rol = base["roles"]["mant_polivalente"]
        reforzado = cuadrante.nomina_rol(
            rol["puestos_turno"] + 1,
            rol["horas_relevo_presencial"],
            entradas["apertura_h_anuales"],
            laboral.J_2026,
            tasa,
        )
        incremento = reforzado["personas_nomina"] - rol["personas_nomina"]
        costes = {}
        for i, esc in enumerate(laboral.ESCENARIOS):
            grupo = laboral.ENCUADRE["mant_polivalente"][i]
            unitario = laboral._coste_grupo(grupo, laboral.J_2026, laboral.TGSS_DIV29)["coste_empresa_anual"]
            costes[esc] = {
                "grupo": grupo,
                "coste_persona_eur": unitario,
                "incremento_eur": round(incremento * unitario, 2),
            }
        total = int(base["total"]["personas_nomina"])
        plantilla[nombre] = {
            "ausencia": tasa,
            "personas_base": total,
            "personas_cov4": total + incremento,
            "incremento_personas": incremento,
            "costes": costes,
            "taquillas_libres_base": base["taquillas_libres"],
            "taquillas_libres_cov4": base["taquillas_libres"] - incremento,
        }

    horas_base = float(horas["fuera_turno_bloque_4_4"])
    horas_trasladadas = float(horas["lv_anuales"])
    horas_totales = horas_base + horas_trasladadas
    tarifas = {
        ext: mant["escenarios"][ext]["partidas"]["preventivo_externo"]["lineas"]["con_capex"]["eur_unitario"]
        for ext in ("min", "max")
    }
    externo = {
        ext: {
            "tarifa_eur_h": tarifa,
            "base_eur": round(horas_base * tarifa, 2),
            "traslado_adicional_eur": round(horas_trasladadas * tarifa, 2),
            "cov3_vent_total_eur": round(horas_totales * tarifa, 2),
        }
        for ext, tarifa in tarifas.items()
    }
    base_parking = aparc["escenarios_demanda"]["operativo_base"]
    diurnos = base_parking["diurnos_oficina"]
    n = base_parking["plantilla_taller_por_turno"]
    aparcamiento = {
        str(alpha): {
            "base": parking._calcular_escenario("base", n, diurnos, alpha),
            "cov4": parking._calcular_escenario("cov4", n + 1, diurnos, alpha),
        }
        for alpha in (parking.ALPHA_OPERATIVO, parking.ALPHA_CONSERVADOR)
    }
    return {
        "criterio": {"cadencia_pz_h": 54.1, "horas_limite": limite, "cupos_liberadas": cuotas},
        "alternativas": casos,
        "plantilla_y_coste_incremental_cov4": plantilla,
        "preventivo_externo": {
            "horas_base": horas_base,
            "horas_trasladadas": horas_trasladadas,
            "horas_totales_cov3_vent": horas_totales,
            "escenarios": externo,
            "reparto_traslado": "Bolsa común: no se presupone reparto de horas L-V por familia.",
        },
        "aparcamiento": {
            "escenarios": aparcamiento,
            "plazas_trazadas": aparc["geometria_en_plano_banda_sur_u45"]["plazas_totales_trazadas"],
        },
        "taquillas_totales": sup["aforos_y_recintos_pb"]["taquillas"]["diseno"],
        "limites": "El cálculo de nómina por rol no verifica un cuadrante nominativo para cov4; los costes excluyen otras partidas comunes.",
    }


def main():
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO}")


if __name__ == "__main__":
    main()
