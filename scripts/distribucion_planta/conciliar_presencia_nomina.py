"""Concilia la nómina de taller, estructura, mandos y manutención con la presencia por turno."""

import json

import almacen_datos as datos
import conciliar_estructura as estructura
import contrastar_presencia as presencia


def calcular():
    caso_relevistas = datos.load(presencia.rel.DESTINO)["zonas_separadas"]
    referencia = estructura.calcular()["casos"]
    manutencion = presencia.manutencion.calcular()["casos"]
    servicios = presencia.servicios.calcular()
    mandos = presencia.MANDOS_POR_TURNO
    aforos = presencia.calcular()["casos"][str(mandos)]["alternativas"]
    nomina_conductores = presencia.nomina_conductores(caso_relevistas)
    grupos_relevo = {k: g for k, g in caso_relevistas["grupos"].items() if k != "conductores"}
    competencias_relevo = {
        k: {
            "titulares_turno": g["titulares_por_turno"],
            "relevistas_turno": g["relevistas_por_turno"],
            "nomina_relevistas": g["nomina_reserva_ausencias"]["personas_nomina"],
        }
        for k, g in grupos_relevo.items()
    }
    resultados = {}
    for nombre, caso in aforos.items():
        grupos = manutencion[nombre]["grupos"]
        competencias = {
            k: {
                "titulares_turno": g["titulares_por_turno"],
                "relevistas_turno": g["relevistas_por_turno"],
                "nomina_titulares": g["titulares_nomina_con_reserva"]["personas_nomina"],
                "nomina_relevistas": g["nomina_reserva_ausencias"]["personas_nomina"],
            }
            for k, g in grupos.items()
        }
        nuevos = sum(g["nomina_titulares"] + g["nomina_relevistas"] for g in competencias.values())
        delta_nomina = nuevos - nomina_conductores
        delta_turno = presencia.personas_turno(grupos.values()) - presencia.personas_turno(
            [caso_relevistas["grupos"]["conductores"]]
        )
        titulares, relevistas = (
            sum(g[k] for g in (*competencias_relevo.values(), *competencias.values()))
            for k in ("titulares_turno", "relevistas_turno")
        )
        taquillas = caso["taquillas"]
        assert nuevos == taquillas["manutencion_p05"]
        resultados[nombre] = {}
        for limpieza in ("propia", "externa"):
            base = referencia[f"base_{mandos}_{limpieza}"]
            limpieza_externa = taquillas["limpieza"] if limpieza == "externa" else 0
            propios = base["plantilla_propia_anual"] + delta_nomina
            aforo = [n + delta_turno for n in base["presencia_por_turno_manana_tarde_noche"]]
            assert aforo == caso["presencia_por_turno"]
            assert propios == taquillas["demanda"] + caso["oficina"] - limpieza_externa
            resultados[nombre][limpieza] = {
                "competencias_p02_sin_conductores": competencias_relevo,
                "competencias_manutencion": competencias,
                "titulares_taller_por_turno": titulares,
                "relevistas_taller_por_turno": relevistas,
                "mandos_turno": mandos,
                "limpieza_por_turno": servicios["limpieza"]["presencia_por_turno"],
                "nomina_propia_incluida_oficina": propios,
                "sustitucion_conductores": {
                    "nomina_original": nomina_conductores,
                    "nomina_p05": nuevos,
                    "delta_nomina": delta_nomina,
                    "delta_turno": delta_turno,
                },
                "limpieza_externa_personas_equivalentes_estimadas": limpieza_externa,
                "vigilancia_externa_simultanea": servicios["p07"]["vigilancia_simultanea"],
                "aforo_por_turno": aforo,
                "taquillas": taquillas,
                "relevo_ocho_grupos": caso["relevo"]["ocho_grupos"],
            }
    return {
        "casos": resultados,
        "limites": "Reservas de ausencia estadísticas y competencias cruzadas supuestas; no prueban cobertura simultánea de bajas, pausas ni un cuadrante conjunto. El proveedor debe confirmar plantilla y turnos de limpieza y vigilancia. El aforo incluye visitas solo de mañana y vigilancia; la nómina externa de limpieza es una estimación equivalente, no un dato del proveedor.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
