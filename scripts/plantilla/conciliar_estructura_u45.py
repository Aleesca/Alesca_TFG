"""Concilia P02, mandos P03 y estructura P04; emite JSON sin guardar resultados."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "infra"))
import almacen_datos as datos  # noqa: E402
import comprobar_mandos_u45 as mandos  # noqa: E402
import dimensionar_relevistas_u45 as rel  # noqa: E402
import estructura_ingenieria_u45 as ingenieria  # noqa: E402
import estructura_servicios_u45 as servicios  # noqa: E402


def coste_prevencion(personas):
    return round(personas * (3.28 + 4.59 + 2.53) * 12, 2)


def calcular():
    p02 = datos.load(rel.DESTINO)["zonas_separadas"]
    s, i, m = servicios.calcular(), ingenieria.calcular(), mandos.calcular()
    turnos_base = (
        p02["hipotesis"]["puestos_directos"]
        + p02["hipotesis"]["puestos_indirectos_cov4"]
        + p02["totales"]["relevistas_por_turno"]
    )
    resultados = {}
    for nombre, ing in i["escenarios"].items():
        for puestos, mando in m["opciones"].items():
            for limpieza, servicio in s["alternativas"].items():
                propia = (
                    p02["totales"]["personas_nomina_total_reserva"]
                    + mando["nomina"]["personas_nomina"]
                    + ing["personas"]
                    + servicio["nomina_total"]
                )
                prevencion = coste_prevencion(propia)
                partidas = {
                    "servicios": servicio["coste_anual_parcial_eur"],
                    "ingenieria": ing["coste_laboral_eur"],
                    "prevencion_externa": prevencion,
                }
                total_p04 = round(sum(partidas.values()), 2)
                coste_mandos = mando["coste_anual_eur"]
                oficina = s["p07"]["puestos_oficina_propios"] + ing["personas"]
                vigilancia = s["p07"]["vigilancia_simultanea"]
                presencia = [
                    turnos_base
                    + int(puestos)
                    + n
                    + vigilancia
                    + (oficina if turno < 2 else 0)
                    + (
                        s["p07"]["visitantes_simultaneos_hipotesis"]
                        if turno == 0
                        else 0
                    )
                    for turno, n in enumerate(s["limpieza"]["presencia_por_turno"])
                ]
                resultados[f"{nombre}_{puestos}_{limpieza}"] = {
                    "plantilla_propia_anual": propia,
                    "partidas_p04_eur": partidas,
                    "total_p04_eur": total_p04,
                    "coste_mandos_p03_eur": coste_mandos,
                    "total_p03_mas_p04_eur": round(coste_mandos + total_p04, 2),
                    "p07_oficinas_puestos_propios": oficina,
                    "presencia_por_turno_manana_tarde_noche": presencia,
                }
    return {
        "p02_nomina_propia": p02["totales"]["personas_nomina_total_reserva"],
        "casos": resultados,
        "limites": "Presencia simultánea máxima hipotética sin solapes de cambio de turno; oficinas de 08 a 16 y visitas de 09 a 13. Vigilancia en los tres turnos. Prevención histórica aplicada a toda la plantilla propia. La garita se contabiliza aparte en el cierre.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
