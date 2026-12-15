"""Cuadrante anual por rol de U-45: nómina, relevo presencial, noches y taquillas.

Lee la dotación y las ausencias de `costes-laboral-v300000.json` y el relevo de
`validacion-sup08.json`. Publica `data/fabricacion/resultados/cuadrante-anual-u45.json`.
"""

from __future__ import annotations

import math

import almacen_datos as datos

DESTINO = "data/fabricacion/resultados/cuadrante-anual-u45.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"
VALIDACION_SUP08 = "data/distribucion-planta/resultados/validacion-sup08.json"

TURNO_H = 8.0
TURNOS_DIA = 3

# Rol de nómina en el que cae cada puesto con entrega presencial
ROL_RELEVO = {
    "lavado_continuo_cul03": "culata",
    "tratamiento_termico_op70_op80": "ciguenal",
    "calidad_lab_sup03": "calidad_lab_sup03",
    "calidad_verificador": "calidad_verificador",
    "coordinador_turno": "coordinador_turno",
    "mant_electrico_cnc": "mant_electrico_cnc",
}
# Cobertura de la pausa de los indirectos (hipótesis): quién cubre y en qué oleada
# de 20 min sale cada uno, sin coincidir las dos personas de una pareja.
PAUSA_INDIRECTOS = (
    ("conductor muelle IN", "conductor muelle OUT", 1),
    ("conductor muelle OUT", "conductor muelle IN", 2),
    ("mant_mecanico", "mant_polivalente", 1),
    ("mant_electrico_cnc", "mant_polivalente", 2),
    ("mant_polivalente", "mant_mecanico", 3),
    ("calidad_lab_sup03", "calidad_verificador", 1),
    ("calidad_verificador", "calidad_lab_sup03", 2),
    ("utillaje_sup04", "coordinador_turno", 1),
    ("coordinador_turno", "utillaje_sup04", 2),
)
ESCENARIOS_AUSENCIA = (
    "1_absentismo_it_pactadas_5_72pct",
    "2_absentismo_it_neta_6_39pct",
    "3_ausencias_ampliadas_neta_7_71pct",
)


def nomina_rol(
    puestos: int,
    relevo_h: float,
    apertura_h: float,
    jornada_h: float,
    ausencia: float = 0.0,
) -> dict:
    """Personas y saldo anual de un rol; vacaciones ya excluidas de la jornada.

    La pausa queda dentro de la presencia de 8 h: no se resta ni se suma aquí.
    """
    abiertas = puestos * apertura_h
    efectiva = jornada_h * (1.0 - ausencia)
    personas = math.ceil((abiertas + relevo_h) / efectiva)
    noches = puestos * apertura_h / (TURNO_H * TURNOS_DIA) / personas
    return {
        "puestos_turno": puestos,
        "horas_puesto_abierto": round(abiertas, 1),
        "horas_relevo_presencial": round(relevo_h, 1),
        "personas_nomina": personas,
        "correturnos_sobre_tres_equipos": personas - TURNOS_DIA * puestos,
        "horas_contratadas": round(personas * jornada_h, 1),
        "margen_h": round(personas * efectiva - abiertas - relevo_h, 1),
        "jornadas_de_puesto_por_persona": round((abiertas + relevo_h) / TURNO_H / personas, 1),
        "noches_por_persona": round(noches, 1),
    }


def cuadrante(
    puestos: dict[str, int],
    presencial: dict[str, int],
    apertura_h: float,
    solape_h: float,
    jornada_h: float,
    ausencia: float = 0.0,
) -> dict:
    """Cuadrante de todos los roles con el relevo imputado a quien lo hace."""
    turnos = apertura_h / TURNO_H
    roles = {
        rol: nomina_rol(
            n, presencial.get(rol, 0) * solape_h * turnos, apertura_h, jornada_h, ausencia
        )
        for rol, n in puestos.items()
    }
    total = {
        clave: round(sum(r[clave] for r in roles.values()), 1)
        for clave in (
            "puestos_turno",
            "horas_puesto_abierto",
            "horas_relevo_presencial",
            "personas_nomina",
            "correturnos_sobre_tres_equipos",
            "horas_contratadas",
            "margen_h",
        )
    }
    return {"ausencia": ausencia, "roles": roles, "total": total}


def calcular() -> dict:
    """Construye el cuadrante base, las ausencias y el tercer conductor."""
    laboral = datos.load(COSTES_LABORAL)
    sup08 = datos.load(VALIDACION_SUP08)
    entradas = laboral["parametros_internos_nivel_1"]
    puestos = {**entradas["puestos_turno"]["directos"], **entradas["puestos_turno"]["indirectos"]}
    relevo = sup08["conciliacion_relevo"]
    presencial: dict[str, int] = {}
    for puesto, n in relevo["organizacion"]["entrega_presencial"].items():
        rol = ROL_RELEVO[puesto]
        presencial[rol] = presencial.get(rol, 0) + n

    apertura = entradas["apertura_h_anuales"]
    solape_h = relevo["horas"]["relevo"]["solape_en_puesto_min"] / 60.0
    sensibilidades = laboral["sensibilidades"]
    jornada = sensibilidades[ESCENARIOS_AUSENCIA[0]]["parametros"]["jornada_h"]
    tercero = sensibilidades["7_intralogistica_residual_3_conductores"]
    con_tercero = {**puestos, "manutencion": tercero["parametros"]["manutencion_puestos_turno"]}
    peor = sensibilidades[ESCENARIOS_AUSENCIA[-1]]["parametros"]["ausencia_a"]

    definiciones = {"base_sin_ausencias": (puestos, 0.0)}
    definiciones |= {
        nombre: (puestos, sensibilidades[nombre]["parametros"]["ausencia_a"])
        for nombre in ESCENARIOS_AUSENCIA
    }
    definiciones["tres_conductores"] = (con_tercero, 0.0)
    definiciones["tres_conductores_con_ausencias_ampliadas"] = (con_tercero, peor)

    taquillas = sup08["aforos_y_recintos_pb"]["taquillas"]["diseno"]
    escenarios = {}
    for nombre, (dotacion, ausencia) in definiciones.items():
        caso = cuadrante(dotacion, presencial, apertura, solape_h, jornada, ausencia)
        caso["taquillas_libres"] = taquillas - caso["total"]["personas_nomina"]
        escenarios[nombre] = caso

    turnos = apertura / TURNO_H
    indirectos = sum(entradas["puestos_turno"]["indirectos"].values())
    pausa_min = relevo["horas"]["pausa"]["operativa_piloto_min"]
    return {
        "calendario": {
            "apertura_h_anuales": apertura,
            "jornada_efectiva_h": jornada,
            "turno_h": TURNO_H,
            "turnos_dia": TURNOS_DIA,
            "dias_abiertos": turnos / TURNOS_DIA,
            "turnos_anuales": turnos,
            "solape_relevo_min": solape_h * 60.0,
            "rotacion_hipotesis": "Tres equipos rotan cada semana mañana, tarde y noche; los correturnos cubren vacaciones y ausencias.",
            "vacaciones": "Fuera de la jornada efectiva: no se descuentan de nuevo.",
        },
        "relevo_presencial_por_rol": presencial,
        "pausa_indirectos": {
            "duracion_min": pausa_min,
            "horas_anuales_cubiertas_en_presencia": round(indirectos * pausa_min / 60.0 * turnos, 1),
            "cuadro": [
                {"sale": sale, "cubre": cubre, "oleada": oleada}
                for sale, cubre, oleada in PAUSA_INDIRECTOS
            ],
        },
        "taquillas_adoptadas": taquillas,
        "escenarios": escenarios,
        "alcance": (
            "Balance anual por rol. No asigna fechas ni nombres, ni reparte competencias entre "
            "roles; las noches y jornadas son medias por persona en nómina."
        ),
    }


def main() -> None:
    """Publica el cuadrante anual en SQLite."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    for nombre, caso in res["escenarios"].items():
        t = caso["total"]
        print(
            f"{nombre}: {t['personas_nomina']} personas | margen {t['margen_h']} h | "
            f"taquillas libres {caso['taquillas_libres']}"
        )


if __name__ == "__main__":
    main()
