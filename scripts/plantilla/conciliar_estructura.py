"""Concilia relevistas, mandos y estructura; emite JSON sin guardar resultados."""

import json

import almacen_datos as datos
import comprobar_mandos as mandos
import dimensionar_relevistas as rel
import estructura_ingenieria as ingenieria
import estructura_servicios as servicios


def coste_prevencion(personas):
    return round(personas * (3.28 + 4.59 + 2.53) * 12, 2)


def calcular():
    caso_relevistas = datos.load(rel.DESTINO)["zonas_separadas"]
    s, i, m = servicios.calcular(), ingenieria.calcular(), mandos.calcular()
    turnos_base = (
        caso_relevistas["hipotesis"]["puestos_directos"]
        + caso_relevistas["hipotesis"]["puestos_indirectos_cov4"]
        + caso_relevistas["totales"]["relevistas_por_turno"]
    )
    resultados = {}
    for nombre, ing in i["escenarios"].items():
        for puestos, mando in m["opciones"].items():
            for limpieza, servicio in s["alternativas"].items():
                propia = (
                    caso_relevistas["totales"]["personas_nomina_total_reserva"]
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
                coste_estructura = round(sum(partidas.values()), 2)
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
                    "total_p04_eur": coste_estructura,
                    "coste_mandos_p03_eur": coste_mandos,
                    "total_p03_mas_p04_eur": round(coste_mandos + coste_estructura, 2),
                    "p07_oficinas_puestos_propios": oficina,
                    "presencia_por_turno_manana_tarde_noche": presencia,
                }
    return {
        "p02_nomina_propia": caso_relevistas["totales"]["personas_nomina_total_reserva"],
        "casos": resultados,
        "limites": "Presencia simultánea máxima hipotética sin solapes de cambio de turno; oficinas de 08 a 16 y visitas de 09 a 13. Vigilancia en los tres turnos. Prevención histórica aplicada a toda la plantilla propia. La garita se contabiliza aparte en el cierre.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
