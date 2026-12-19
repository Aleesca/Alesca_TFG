"""Concilia P02, P03, P04 y P05 con las presencias de P07."""

import conciliar_estructura_u45 as estructura
import contrastar_presencia_p07 as p07


def calcular():
    p02 = p07.datos.load(p07.rel.DESTINO)["zonas_separadas"]
    referencia = estructura.calcular()["casos"]
    manutencion = p07.manutencion.calcular()["casos"]
    servicios = p07.servicios.calcular()
    aforos = p07.calcular()["casos"]["10"]["alternativas"]
    clave = p02["base_nomina"]["clave"].split("#")
    cuadro = p07.datos.load(clave[0], pointer=clave[1])
    conductores = p02["grupos"]["conductores"]
    nomina_conductores = (
        cuadro["roles"]["manutencion"]["personas_nomina"]
        + conductores["nomina_reserva_ausencias"]["personas_nomina"]
    )
    competencias_p02 = {
        k: {
            "titulares_turno": g["titulares_por_turno"],
            "relevistas_turno": g["relevistas_por_turno"],
            "nomina_relevistas": g["nomina_reserva_ausencias"]["personas_nomina"],
        }
        for k, g in p02["grupos"].items()
        if k != "conductores"
    }
    resultados = {}
    for nombre, caso in aforos.items():
        competencias = {
            k: {
                "titulares_turno": g["titulares_por_turno"],
                "relevistas_turno": g["relevistas_por_turno"],
                "nomina_titulares": g["titulares_nomina_con_reserva"][
                    "personas_nomina"
                ],
                "nomina_relevistas": g["nomina_reserva_ausencias"]["personas_nomina"],
            }
            for k, g in manutencion[nombre]["grupos"].items()
        }
        nuevos = sum(
            g["nomina_titulares"] + g["nomina_relevistas"]
            for g in competencias.values()
        )
        delta_nomina = nuevos - nomina_conductores
        delta_turno = (
            sum(
                g["titulares_turno"] + g["relevistas_turno"]
                for g in competencias.values()
            )
            - conductores["titulares_por_turno"]
            - conductores["relevistas_por_turno"]
        )
        titulares = sum(g["titulares_turno"] for g in competencias_p02.values()) + sum(
            g["titulares_turno"] for g in competencias.values()
        )
        relevistas = sum(
            g["relevistas_turno"] for g in competencias_p02.values()
        ) + sum(g["relevistas_turno"] for g in competencias.values())
        taquillas = caso["taquillas"]
        assert nuevos == taquillas["manutencion_p05"]
        resultados[nombre] = {}
        for limpieza in ("propia", "externa"):
            base = referencia[f"base_10_{limpieza}"]
            propios = base["plantilla_propia_anual"] + delta_nomina
            presencia = [
                n + delta_turno for n in base["presencia_por_turno_manana_tarde_noche"]
            ]
            assert presencia == caso["presencia_por_turno"]
            assert propios == taquillas["demanda"] + caso["oficina"] - (
                taquillas["limpieza"] if limpieza == "externa" else 0
            )
            resultados[nombre][limpieza] = {
                "competencias_p02_sin_conductores": competencias_p02,
                "competencias_manutencion": competencias,
                "titulares_taller_por_turno": titulares,
                "relevistas_taller_por_turno": relevistas,
                "mandos_turno": 10,
                "limpieza_por_turno": servicios["limpieza"]["presencia_por_turno"],
                "nomina_propia_incluida_oficina": propios,
                "sustitucion_conductores": {
                    "nomina_original": nomina_conductores,
                    "nomina_p05": nuevos,
                    "delta_nomina": delta_nomina,
                    "delta_turno": delta_turno,
                },
                "limpieza_externa_personas_equivalentes_estimadas": taquillas[
                    "limpieza"
                ]
                if limpieza == "externa"
                else 0,
                "vigilancia_externa_simultanea": servicios["p07"][
                    "vigilancia_simultanea"
                ],
                "aforo_por_turno": presencia,
                "taquillas": taquillas,
                "relevo_ocho_grupos": caso["relevo"]["ocho_grupos"],
            }
    return {
        "casos": resultados,
        "limites": "Reservas de ausencia estadísticas y competencias cruzadas supuestas; no prueban cobertura simultánea de bajas, pausas ni un cuadrante conjunto. El proveedor debe confirmar plantilla y turnos de limpieza y vigilancia. El aforo incluye visitas solo de mañana y vigilancia; la nómina externa de limpieza es una estimación equivalente, no un dato del proveedor.",
    }


if __name__ == "__main__":
    import json

    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
