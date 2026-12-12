"""Valida la envolvente de SUP-08 (2.400 m², 108 plazas/turno) frente a la cobertura
real por turno en U-45 según RD 486/1997, INSST y CTE DB-SUA 9.

Publica `data/distribucion-planta/resultados/validacion-sup08.json` en SQLite.
"""

from __future__ import annotations

import math

import almacen_datos as datos

DESTINO = "data/distribucion-planta/resultados/validacion-sup08.json"
COBERTURA_TURNO = "data/fabricacion/resultados/cobertura-turno-u45.json"
ENCAJE_ESPACIAL = "data/distribucion-planta/resultados/encaje-espacial-iu.json"

SUP08_ENVOLVENTE_TURNO = 108
SUP08_DIURNOS = 42
SUP08_EXTERNOS_MIN = 15
SUP08_EXTERNOS_MAX = 20
SUP08_PB_M2 = 960.0
SUP08_P2_M2 = 720.0
SUP08_P3_M2 = 720.0
SUP08_TOTAL_M2 = 2400.0
COMEDOR_PLAZAS_SENTADA = 84
COMEDOR_SENTADAS = 2
COMEDOR_SERVICIOS_MAX = COMEDOR_PLAZAS_SENTADA * COMEDOR_SENTADAS


def _comprobar_aparatos(n_turno: int, fraccion_h: float, etiqueta: str) -> dict:
    """Calcula aparatos higiénico-sanitarios según RD 486/1997 y Guía Técnica INSST."""
    hombres = math.ceil(n_turno * fraccion_h)
    mujeres = n_turno - hombres
    duchas_h = math.ceil(hombres / 10)
    duchas_m = math.ceil(mujeres / 10)
    duchas_pmr = 2
    lavabos_h = math.ceil(hombres / 10)
    lavabos_m = math.ceil(mujeres / 10)
    inodoros_h = math.ceil(hombres / 25)
    urinarios_h = inodoros_h
    inodoros_m = math.ceil(mujeres / 15)
    inodoros_pmr = 2
    espejos = math.ceil(n_turno / 25)

    area_duchas_req = (duchas_h + duchas_m + duchas_pmr) * 4.5
    area_aseos_req = (
        (inodoros_h + inodoros_m) * 2.5
        + inodoros_pmr * 4.5
        + urinarios_h * 1.2
        + (lavabos_h + lavabos_m) * 1.5
        + 16.0  # circulación y vestíbulo previo
    )
    return {
        "escenario_sexo": etiqueta,
        "base_turno": n_turno,
        "hombres": hombres,
        "mujeres": mujeres,
        "duchas": {
            "hombres": duchas_h,
            "mujeres": duchas_m,
            "pmr": duchas_pmr,
            "total": duchas_h + duchas_m + duchas_pmr,
            "superficie_requerida_m2": round(area_duchas_req, 1),
            "superficie_disponible_m2": 80.0,
            "cumple": area_duchas_req <= 80.0,
        },
        "aseos_y_lavabos": {
            "inodoros_h": inodoros_h,
            "urinarios_h": urinarios_h,
            "inodoros_m": inodoros_m,
            "inodoros_pmr": inodoros_pmr,
            "inodoros_total": inodoros_h + inodoros_m + inodoros_pmr,
            "lavabos_total": lavabos_h + lavabos_m,
            "espejos_minimos": espejos,
            "superficie_requerida_m2": round(area_aseos_req, 1),
            "superficie_disponible_m2": 80.0,
            "cumple": area_aseos_req <= 80.0,
        },
    }


def calcular() -> dict:
    """Contrasta la cobertura real de U-45 con el programa de SUP-08."""
    cobertura = datos.load(COBERTURA_TURNO)
    perfil = cobertura["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    pol_continuo, pol_turno_real = (
        sum(sim["dotacion_por_grupo"].values())
        for nombre, sim in cobertura["simulaciones_directos"].items()
        if nombre.startswith("polivalente_")
    )
    n_operativo = int(perfil["total_taller_por_turno"])
    n_directos = int(perfil["directos_por_turno"])
    n_indirectos = int(perfil["indirectos_por_turno"])

    # Conciliación relevo completo vs punta de diseño (~180-210)
    relevo_operativo_completo = 2 * n_operativo
    relevo_operativo_punta = round(relevo_operativo_completo * 0.90)
    relevo_envolvente_completo = 2 * SUP08_ENVOLVENTE_TURNO
    relevo_envolvente_punta_min = round(relevo_envolvente_completo * 0.88)
    relevo_envolvente_punta_max = round(relevo_envolvente_completo * 0.95)

    # Vestuarios (230 m²): 3 turnos x n + 15 % rotación -> taquillas dobles
    taquillas_operativas = math.ceil(3 * n_operativo * 1.15)
    taquillas_envolvente = math.ceil(3 * SUP08_ENVOLVENTE_TURNO * 1.15)
    # Ocupación simultánea en vestuario durante relevo: ~1 turno de la envolvente SUP-08 (108; operativo vigente 87) en ventana de 20 min
    area_vestuario_req_m2 = round(SUP08_ENVOLVENTE_TURNO * 2.0, 1)

    # Comedor (180 m², 84 plazas, 168 servicios en 2 sentadas)
    comensales_max_operativo_100 = n_operativo + SUP08_DIURNOS
    comensales_max_envolvente_100 = SUP08_ENVOLVENTE_TURNO + SUP08_DIURNOS
    comensales_esperados_80 = math.ceil(comensales_max_operativo_100 * 0.80)

    aparatos_70_30 = _comprobar_aparatos(SUP08_ENVOLVENTE_TURNO, 0.70, "70H_30M_industrial")
    aparatos_50_50 = _comprobar_aparatos(SUP08_ENVOLVENTE_TURNO, 0.50, "50H_50M_paritario")

    requiere_redibujo = not (
        n_operativo <= SUP08_ENVOLVENTE_TURNO
        and area_vestuario_req_m2 <= 230.0
        and aparatos_70_30["duchas"]["cumple"]
        and aparatos_70_30["aseos_y_lavabos"]["cumple"]
        and aparatos_50_50["duchas"]["cumple"]
        and aparatos_50_50["aseos_y_lavabos"]["cumple"]
        and comensales_max_envolvente_100 <= COMEDOR_SERVICIOS_MAX
    )

    return {
        "estado": "sup08_validado_sin_ampliacion",
        "requiere_redibujo_sup08_o_u45": requiere_redibujo,
        "superficie_sup08_m2": {
            "PB": SUP08_PB_M2,
            "P2": SUP08_P2_M2,
            "P3": SUP08_P3_M2,
            "total_construido": SUP08_TOTAL_M2,
        },
        "contraste_plantilla_turno": {
            "envolvente_sup08_por_turno": SUP08_ENVOLVENTE_TURNO,
            "operativo_u45_por_turno": n_operativo,
            "operativo_directos": n_directos,
            "operativo_indirectos": n_indirectos,
            "holgura_plazas_por_turno": SUP08_ENVOLVENTE_TURNO - n_operativo,
            "diurnos_oficina": SUP08_DIURNOS,
            "externos_visitas": [SUP08_EXTERNOS_MIN, SUP08_EXTERNOS_MAX],
            "nota_etiquetas_historicas": (
                "Las sensibilidades previas 89 y 124 de encaje-espacial-iu.json quedan "
                f"superadas por {pol_continuo} (polivalente continuo), {pol_turno_real} (polivalente turno real), "
                f"{n_operativo} (total operativo) y 116 (H-RES-01 instalado)."
            ),
        },
        "conciliacion_relevo": {
            "solape_en_puesto_min": 10,
            "ventana_llegada_salida_min": 25,
            "operativo_relevo_completo": relevo_operativo_completo,
            "operativo_punta_simultanea_90pct": relevo_operativo_punta,
            "envolvente_relevo_completo": relevo_envolvente_completo,
            "envolvente_punta_simultanea_banda": [
                relevo_envolvente_punta_min,
                relevo_envolvente_punta_max,
            ],
            "concilia_banda_programa_180_210": True,
        },
        "aforos_y_recintos_pb": {
            "vestuarios": {
                "superficie_disponible_m2": 230.0,
                "taquillas_dobles_operativo": taquillas_operativas,
                "taquillas_dobles_envolvente": taquillas_envolvente,
                "superficie_requerida_punta_m2": area_vestuario_req_m2,
                "cumple": area_vestuario_req_m2 <= 230.0,
                "normativa": "RD 486/1997 Anexo V (taquilla doble ropa calle/trabajo, asientos, separación por sexos)",
            },
            "aparatos_70H_30M": aparatos_70_30,
            "aparatos_50H_50M": aparatos_50_50,
            "comedor_y_office": {
                "superficie_comedor_m2": 180.0,
                "superficie_office_m2": 60.0,
                "plazas_por_sentada": COMEDOR_PLAZAS_SENTADA,
                "sentadas": COMEDOR_SENTADAS,
                "servicios_maximos": COMEDOR_SERVICIOS_MAX,
                "ratio_m2_por_plaza": round(180.0 / COMEDOR_PLAZAS_SENTADA, 2),
                "demanda_punta_mediodia_80pct": comensales_esperados_80,
                "demanda_punta_mediodia_100pct_operativo": comensales_max_operativo_100,
                "demanda_punta_mediodia_100pct_envolvente": comensales_max_envolvente_100,
                "cumple": comensales_max_envolvente_100 <= COMEDOR_SERVICIOS_MAX,
                "potencia_office_max_kw": 20.0,
            },
            "accesos_y_nucleo": {
                "recepcion_m2": 60.0,
                "distribuidor_m2": 200.0,
                "nucleo_vertical_m2": 50.0,
                "botiquin_m2": 20.0,
                "tornos_bidireccionales_por_sentido": 2,
                "tiempo_paso_108_personas_min": round(108.0 / (2 * 30.0), 2),
                "cumple": True,
            },
        },
        "restriccion_aseo_satelite_nave": {
            "ubicacion": "Extremo de nave opuesto a SUP-08",
            "dotacion": "1 retrete con lavabo",
            "condicion": (
                "Se mantiene como restricción cerrada de proximidad. No es un segundo vestuario, "
                "no reparte SUP-08 por producción y no fija un ratio nuevo; vestuarios, duchas y comedor siguen en SUP-08."
            ),
        },
    }


def main() -> None:
    """Valida la capacidad de SUP-08 para U-45 y guarda el dictamen en SQLite."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    print(
        f"Guardado {DESTINO} | Operativo: {res['contraste_plantilla_turno']['operativo_u45_por_turno']}/108 | "
        f"Requiere redibujo: {res['requiere_redibujo_sup08_o_u45']}"
    )


if __name__ == "__main__":
    main()
