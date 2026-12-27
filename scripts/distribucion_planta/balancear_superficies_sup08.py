"""Balance preliminar de superficies de SUP-08 PB con la plantilla ampliada; salida JSON."""

import json

import contrastar_presencia as presencia
import validar_sup08 as sup


def calcular():
    casos = {}
    areas = {
        "vestuario": sup.AREA_VESTUARIOS_M2,
        "duchas": sup.AREA_DUCHAS_M2,
        "aseos": sup.AREA_ASEOS_M2,
    }
    disponible = sum(areas.values())
    for mandos, grupo in presencia.calcular()["casos"].items():
        casos[mandos] = {}
        for nombre, caso in grupo["alternativas"].items():
            n = caso["turno_taquilla_asumido"]
            taquillas = caso["taquillas"]
            adicionales = max(0, -taquillas["margen"])
            dotacion = sup.dotacion_fija(n)
            duchas = dotacion["superficie_duchas_requerida_m2"]
            aseos = sup.superficie_aseos_pb(dotacion)
            escenarios = {}
            for relevo, resultado in caso["relevo"].items():
                vestuario_optimista = resultado["cola_duchas_optimista"][
                    "vestuario_entrantes_y_salientes"
                ]["superficie_requerida_m2"]
                entrega = (
                    n
                    if relevo == "coincidencia"
                    else sum(sup.ENTREGA_PRESENCIAL.values())
                )
                repartos = {}
                for reparto, fraccion in sup.FRACCIONES_HOMBRES.items():
                    grupos = presencia.repartir_por_sexo(
                        n, resultado["desfases_min"], resultado["desfases_relevistas_min"], entrega, fraccion
                    )
                    h, m = (
                        presencia.cola_duchas(len(personas), personas, entregas, duchas_sexo)
                        for (personas, entregas), duchas_sexo in zip(
                            grupos, presencia.duchas_por_sexo(dotacion), strict=True
                        )
                    )
                    recinto = (
                        h["punta_recinto_con_aparcamiento"]
                        + m["punta_recinto_con_aparcamiento"]
                    )
                    base = resultado["cola_duchas_optimista"][
                        "punta_recinto_con_aparcamiento"
                    ]
                    parking = {
                        k: recinto + v - base
                        for k, v in resultado["parking_sin_visitas"]["1.0"].items()
                    }
                    repartos[reparto] = {
                        "hombres_punta": h["punta_vestuario_total"],
                        "mujeres_punta": m["punta_vestuario_total"],
                        "espera_max_h_min": h["espera_max_min"],
                        "espera_max_m_min": m["espera_max_min"],
                        "entregas_h": grupos[0][1],
                        "entregas_m": grupos[1][1],
                        "parking_cota_superior": {
                            "recinto_suma_puntas": recinto,
                            "demanda": parking,
                            "margen_273": {
                                k: presencia.parking.PLAZAS_CON_ACERA - v for k, v in parking.items()
                            },
                        },
                    }
                plazas_h = max(r["hombres_punta"] for r in repartos.values())
                plazas_m = max(r["mujeres_punta"] for r in repartos.values())
                vestuario = (plazas_h + plazas_m) * sup.M2_VESTUARIO_PERSONA
                variantes = {}
                for variante, huella in [
                    ("incremental", adicionales * sup.M2_TAQUILLA),
                    ("completa", taquillas["demanda"] * sup.M2_TAQUILLA),
                ]:
                    requeridas = {
                        "vestuario": round(vestuario + huella, 1),
                        "duchas": duchas,
                        "aseos": aseos,
                    }
                    margenes = {
                        k: round(areas[k] - v, 1) for k, v in requeridas.items()
                    }
                    total = round(sum(requeridas.values()), 1)
                    deficit = max(0, round(total - disponible, 1))
                    variantes[variante] = {
                        "superficies_m2": requeridas,
                        "margenes_m2": margenes,
                        "total_m2": total,
                        "margen_total_m2": round(disponible - total, 1),
                        "ampliacion_minima_m2": deficit,
                        "reasignacion_minima_m2": round(
                            sum(max(0, -m) for m in margenes.values()) - deficit, 1
                        ),
                    }
                escenarios[relevo] = {
                    "vestuario_cola_m2": vestuario,
                    "vestuario_cota_optimista_m2": vestuario_optimista,
                    "repartos": repartos,
                    "variantes": variantes,
                }
            casos[mandos][nombre] = {
                "turno": n,
                "taquillas": taquillas,
                "huella_adicional_m2": round(adicionales * sup.M2_TAQUILLA, 1),
                "huella_completa_m2": round(taquillas["demanda"] * sup.M2_TAQUILLA, 1),
                "duchas_cabinas_dotacion": dotacion["duchas_total"],
                "relevo": escenarios,
            }
    return {
        "areas_disponibles_m2": areas,
        "casos": casos,
        "limites": "El módulo de 2 m²/plaza dimensiona el vestuario por ocupación simultánea y no desglosa taquillas. Incremental supone incorporadas las taquillas base; completa añade toda su huella y puede contar dos veces. Huellas netas sin pasillos adicionales ni verificación geométrica. Colas por sexo con duchas asignadas según dotación fija, incluyendo una accesible por sexo; grupos equilibrados y entregas repartidas proporcionalmente. Se dimensiona cada vestuario por el máximo entre repartos. La cota optimista sin separación se conserva como comparación. No valida factibilidad de escalonamientos ni accesibilidad.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
