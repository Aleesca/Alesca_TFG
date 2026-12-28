"""Compara el refuerzo interno de mantenimiento con externalizar el preventivo en turno.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/fabricacion/comparar_refuerzo_mantenimiento.py
"""

import almacen_datos as datos
import calcular_aparcamiento_operativo as parking
import calcular_costes_laboral as laboral
import corte_anual
import cuadrante_anual as cuadrante
import validar_plazo_cobertura_continua as plazo

ROOT = datos.ROOT
DESTINO = "results/costes/comparativa-refuerzo-mantenimiento-v300000.json"


def casos_sin_bajas(validacion):
    """Selecciona las trayectorias anuales nominales del reparto adoptado."""
    filas = [r for r in validacion["casos"].values() if not r["con_bajas"]]
    requeridos = {(r, s) for r in corte_anual.REPARTOS_MEC for s in corte_anual.SEMILLAS}
    if (
        len(filas) != len(requeridos)
        or {(r["reparto_mec"], r["semilla"]) for r in filas} != requeridos
    ):
        raise ValueError("Trayectorias nominales ausentes o duplicadas")
    return filas


def calcular():
    """Compara las alternativas de mantenimiento con la plantilla cov4 del cuadrante anual."""
    validacion = datos.load(plazo.DESTINO)
    lab = datos.load("results/costes/costes-laboral-v300000.json")
    mant = datos.load("results/costes/costes-mantenimiento-v300000.json")
    cuad = datos.load(cuadrante.DESTINO)
    aparc = datos.load(parking.DESTINO)
    sup = datos.load(cuadrante.VALIDACION_SUP08)
    entradas = lab["parametros_internos_nivel_1"]
    horas = entradas["mantenimiento_preventivo_h"]
    cuotas = corte_anual.criterio_riesgo()["cupos_liberadas"]

    filas = casos_sin_bajas(validacion)
    casos = {
        "origen": datos.logical_name(plazo.DESTINO),
        "cumplen": sum(r["cumple"] for r in filas),
        "total_casos": len(filas),
        "peor_margen_h": min(r["margen_h"] for r in filas),
    }

    escenarios = ("base_sin_ausencias", *cuadrante.ESCENARIOS_AUSENCIA)
    plantilla = {}
    for nombre in escenarios:
        base = cuad["escenarios"][nombre]
        reforzado = cuad["escenarios"][cuadrante.escenario_cov4(nombre)]
        tasa = base["ausencia"]
        total = int(base["total"]["personas_nomina"])
        incremento = int(reforzado["total"]["personas_nomina"]) - total
        costes = {}
        for i, esc in enumerate(laboral.ESCENARIOS):
            grupo = laboral.ENCUADRE["mant_polivalente"][i]
            unitario = laboral._coste_grupo(grupo, laboral.J_2026, laboral.TGSS_DIV29)[
                "coste_empresa_anual"
            ]
            costes[esc] = {
                "grupo": grupo,
                "coste_persona_eur": unitario,
                "incremento_eur": round(incremento * unitario, 2),
            }
        plantilla[nombre] = {
            "ausencia": tasa,
            "personas_base": total,
            "personas_cov4": total + incremento,
            "incremento_personas": incremento,
            "costes": costes,
            "taquillas_libres_base": base["taquillas_libres"],
            "taquillas_libres_cov4": reforzado["taquillas_libres"],
        }

    horas_base = float(horas["fuera_turno_bloque_4_4"])
    horas_trasladadas = float(horas["lv_anuales"])
    horas_totales = horas_base + horas_trasladadas
    tarifas = {
        ext: mant["escenarios"][ext]["partidas"]["preventivo_externo"]["lineas"]["con_capex"][
            "eur_unitario"
        ]
        for ext in ("min", "max")
    }
    externo = {
        ext: {
            "tarifa_eur_h": tarifa,
            "base_eur": round(horas_base * tarifa, 2),
            "traslado_adicional_eur": round(horas_trasladadas * tarifa, 2),
            "total_eur": round(horas_totales * tarifa, 2),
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
        "criterio": {
            "cadencia_pz_h": validacion["cadencia_pz_h"],
            "horas_limite": corte_anual.HORAS,
            "cupos_liberadas": cuotas,
        },
        "plazo_cov4": casos,
        "plantilla_y_coste_incremental_cov4": plantilla,
        "preventivo_externo": {
            "horas_base": horas_base,
            "horas_trasladadas": horas_trasladadas,
            "horas_totales": horas_totales,
            "escenarios": externo,
            "reparto_traslado": "Bolsa común: no se presupone reparto de horas L-V por familia.",
        },
        "aparcamiento": {
            "escenarios": aparcamiento,
            "plazas_trazadas": aparc["geometria_en_plano_banda_sur"]["plazas_totales_trazadas"],
        },
        "taquillas_totales": sup["aforos_y_recintos_pb"]["taquillas"]["diseno"],
        "limites": "La plantilla cov4 sale del cuadrante nominativo anual (`cuadrante-anual.json`, escenarios `cov4*`); los costes excluyen otras partidas comunes.",
    }


def main():
    """Publica la comparativa de refuerzo de mantenimiento en SQLite."""
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(f"Guardado {DESTINO}")


if __name__ == "__main__":
    main()
