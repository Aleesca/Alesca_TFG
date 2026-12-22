"""Cuadrante anual por rol y asignación nominativa día a día de U-45.

Lee la dotación y las ausencias de `costes-laboral-v300000.json`, el relevo de
`validacion-sup08.json` y el calendario laboral de Tarancón 2025. Construye y
verifica la asignación persona × fecha × turno, las sustituciones por competencia
y la matriz mínima de polivalencia ante absentismo. Publica
`data/fabricacion/resultados/cuadrante-anual-u45.json`.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import almacen_datos as datos
import programacion_turnos_u45 as prog

DESTINO = "data/fabricacion/resultados/cuadrante-anual-u45.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"
VALIDACION_SUP08 = "data/distribucion-planta/resultados/validacion-sup08.json"

TURNO_H = 8.0
TURNOS_DIA = 3
# Dotación adoptada cov4: un mantenimiento polivalente más, sin entrega presencial
REFUERZO_COV4_PUESTOS = 1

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
# de 20 min sale cada uno, sin coincidir las dos personas de una pareja. Cada
# mantenedor sale en su propia oleada; el segundo polivalente de cov4 sale en la 4.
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
PAUSA_POLIVALENTE_ADICIONAL = ("mant_polivalente", "mant_electrico_cnc", 4)
ESCENARIOS_AUSENCIA = (
    "1_absentismo_it_pactadas_5_72pct",
    "2_absentismo_it_neta_6_39pct",
    "3_ausencias_ampliadas_neta_7_71pct",
)


def pausa_indirectos(puestos: dict[str, int]) -> tuple[tuple[str, str, int], ...]:
    """Cuadro de pausas con una fila más por cada polivalente a partir del segundo."""
    return PAUSA_INDIRECTOS + (PAUSA_POLIVALENTE_ADICIONAL,) * (puestos["mant_polivalente"] - 1)


def escenario_cov4(base: str) -> str:
    """Nombre del escenario con el refuerzo cov4 que corresponde a uno de la base."""
    return "cov4" if base == "base_sin_ausencias" else f"cov4_{base}"


def personas_por_turnos_enteros(puestos: int, apertura_h: float, jornada_h: float) -> int:
    """Personas mínimas si cada una solo trabaja turnos completos dentro de su jornada anual."""
    return math.ceil(puestos * (apertura_h / TURNO_H) / (jornada_h // TURNO_H))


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
    personas = max(
        math.ceil((abiertas + relevo_h) / efectiva),
        personas_por_turnos_enteros(puestos, apertura_h, jornada_h),
    )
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


def presencial_por_rol(entrega_presencial: dict[str, int]) -> dict[str, int]:
    presencial: dict[str, int] = {}
    for puesto, n in entrega_presencial.items():
        rol = ROL_RELEVO[puesto]
        presencial[rol] = presencial.get(rol, 0) + n
    return presencial


def _calcular_escenarios(laboral: dict, sup08: dict) -> tuple[dict, dict]:
    entradas = laboral["parametros_internos_nivel_1"]
    puestos = {**entradas["puestos_turno"]["directos"], **entradas["puestos_turno"]["indirectos"]}
    relevo = sup08["conciliacion_relevo"]
    presencial = presencial_por_rol(relevo["organizacion"]["entrega_presencial"])
    apertura = entradas["apertura_h_anuales"]
    solape_h = relevo["horas"]["relevo"]["solape_en_puesto_min"] / 60.0
    sensibilidades = laboral["sensibilidades"]
    jornada = sensibilidades[ESCENARIOS_AUSENCIA[0]]["parametros"]["jornada_h"]
    tercero = sensibilidades["7_intralogistica_residual_3_conductores"]
    con_tercero = {**puestos, "manutencion": tercero["parametros"]["manutencion_puestos_turno"]}
    peor = sensibilidades[ESCENARIOS_AUSENCIA[-1]]["parametros"]["ausencia_a"]

    ausencias = {"base_sin_ausencias": 0.0} | {
        nombre: sensibilidades[nombre]["parametros"]["ausencia_a"] for nombre in ESCENARIOS_AUSENCIA
    }
    definiciones = {nombre: (puestos, ausencia) for nombre, ausencia in ausencias.items()}
    definiciones["tres_conductores"] = (con_tercero, 0.0)
    definiciones["tres_conductores_con_ausencias_ampliadas"] = (con_tercero, peor)
    con_refuerzo = {
        **puestos,
        "mant_polivalente": puestos["mant_polivalente"] + REFUERZO_COV4_PUESTOS,
    }
    definiciones |= {
        escenario_cov4(nombre): (con_refuerzo, ausencia) for nombre, ausencia in ausencias.items()
    }

    taquillas = sup08["aforos_y_recintos_pb"]["taquillas"]["diseno"]
    escenarios = {}
    for nombre, (dotacion, ausencia) in definiciones.items():
        caso = cuadrante(dotacion, presencial, apertura, solape_h, jornada, ausencia)
        caso["taquillas_libres"] = taquillas - caso["total"]["personas_nomina"]
        escenarios[nombre] = caso
    return escenarios, presencial


def _nominativo(caso: dict, calendario: dict) -> dict:
    puestos = {r: v["puestos_turno"] for r, v in caso["roles"].items()}
    nomina = {r: v["personas_nomina"] for r, v in caso["roles"].items()}
    return prog.construir_y_verificar_cuadrante(puestos, nomina, pausa_indirectos(puestos), calendario)


def construir_cuadrante_escenario(nombre: str, calendario: dict) -> dict:
    """Genera asignaciones y competencias de un solo escenario del cuadrante."""
    escenarios, _ = _calcular_escenarios(datos.load(COSTES_LABORAL), datos.load(VALIDACION_SUP08))
    return _nominativo(escenarios[nombre], calendario)


def calcular() -> dict:
    """Construye el cuadrante base, las ausencias y el tercer conductor."""
    laboral = datos.load(COSTES_LABORAL)
    sup08 = datos.load(VALIDACION_SUP08)
    entradas = laboral["parametros_internos_nivel_1"]
    relevo = sup08["conciliacion_relevo"]["horas"]
    apertura = entradas["apertura_h_anuales"]
    solape_h = relevo["relevo"]["solape_en_puesto_min"] / 60.0
    escenarios, presencial = _calcular_escenarios(laboral, sup08)
    jornada = laboral["sensibilidades"][ESCENARIOS_AUSENCIA[0]]["parametros"]["jornada_h"]
    peor = escenarios[ESCENARIOS_AUSENCIA[-1]]["ausencia"]
    taquillas = sup08["aforos_y_recintos_pb"]["taquillas"]["diseno"]
    turnos = apertura / TURNO_H
    indirectos = sum(entradas["puestos_turno"]["indirectos"].values())
    pausa_min = relevo["pausa"]["operativa_piloto_min"]

    calendario_2025 = prog.construir_calendario_anual_2025()
    if calendario_2025["turnos_anuales"] != turnos:
        raise ValueError("El calendario operativo no concilia con los turnos anuales")

    # La nómina cov4 de la validación de SUP-08 y la del cuadrante salen de la misma regla
    nomina_sup08 = sup08["aforos_y_recintos_pb"]["taquillas"]["nomina_cov4_por_escenario"]
    for nombre in ("base_sin_ausencias", *ESCENARIOS_AUSENCIA):
        if nomina_sup08[nombre] != escenarios[escenario_cov4(nombre)]["total"]["personas_nomina"]:
            raise ValueError(f"La nómina cov4 de SUP-08 no concilia con el cuadrante en {nombre}")

    verificacion_nominativa = {}
    for nombre_esc in (
        "base_sin_ausencias",
        "3_ausencias_ampliadas_neta_7_71pct",
        "tres_conductores",
        "tres_conductores_con_ausencias_ampliadas",
        *(escenario_cov4(nombre) for nombre in ("base_sin_ausencias", *ESCENARIOS_AUSENCIA)),
    ):
        cuad_nom = _nominativo(escenarios[nombre_esc], calendario_2025)
        verificacion_nominativa[nombre_esc] = {
            "personas_nomina": escenarios[nombre_esc]["total"]["personas_nomina"],
            "taquillas_libres": escenarios[nombre_esc]["taquillas_libres"],
            "verificacion": cuad_nom["verificacion"],
            "resumen_por_rol": cuad_nom["resumen_por_rol"],
        }

    puestos_base = {r: v["puestos_turno"] for r, v in escenarios["base_sin_ausencias"]["roles"].items()}
    nom_base = {r: v["personas_nomina"] for r, v in escenarios["base_sin_ausencias"]["roles"].items()}
    nom_abs = {
        r: v["personas_nomina"]
        for r, v in escenarios["3_ausencias_ampliadas_neta_7_71pct"]["roles"].items()
    }
    absentismo_2_cond = prog.simular_absentismo_y_polivalencia(
        puestos_base, nom_base, nom_abs, peor, pausa_indirectos(puestos_base), calendario_2025
    )

    puestos_3c = {r: v["puestos_turno"] for r, v in escenarios["tres_conductores"]["roles"].items()}
    nom_3c = {r: v["personas_nomina"] for r, v in escenarios["tres_conductores"]["roles"].items()}
    nom_3c_abs = {
        r: v["personas_nomina"]
        for r, v in escenarios["tres_conductores_con_ausencias_ampliadas"]["roles"].items()
    }
    absentismo_3_cond = prog.simular_absentismo_y_polivalencia(
        puestos_3c, nom_3c, nom_3c_abs, peor, pausa_indirectos(puestos_3c), calendario_2025
    )

    cov4 = escenarios[escenario_cov4("base_sin_ausencias")]
    cov4_peor = escenarios[escenario_cov4(ESCENARIOS_AUSENCIA[-1])]
    puestos_cov4 = {r: v["puestos_turno"] for r, v in cov4["roles"].items()}
    absentismo_cov4 = prog.simular_absentismo_y_polivalencia(
        puestos_cov4,
        {r: v["personas_nomina"] for r, v in cov4["roles"].items()},
        {r: v["personas_nomina"] for r, v in cov4_peor["roles"].items()},
        peor,
        pausa_indirectos(puestos_cov4),
        calendario_2025,
    )

    cal_export = {k: v for k, v in calendario_2025.items() if not k.startswith("_")}
    return {
        "calendario": {
            "apertura_h_anuales": apertura,
            "jornada_efectiva_h": jornada,
            "turno_h": TURNO_H,
            "turnos_dia": TURNOS_DIA,
            "dias_abiertos": turnos / TURNOS_DIA,
            "turnos_anuales": turnos,
            "solape_relevo_min": solape_h * 60.0,
            "rotacion_hipotesis": (
                "Semana de domingo 22 h a viernes 22 h: cada día productivo empieza con su noche (22-06) "
                "la víspera. Tres cohortes rotan semanalmente mañana -> tarde -> noche; los puestos de 1-3 por turno "
                "aplican ciclo semanal fijo con semanas libres de correturno y los correturnos cubren "
                "vacaciones y absentismo."
            ),
            "vacaciones": (
                "14 días laborables no festivos en cierre 1-21 agosto + bloque continuo de 10 días "
                "fuera de agosto (>= 24 días de vacaciones >= 22 legales) y días de ajuste para "
                "respetar <= 1.774 h/año."
            ),
        },
        "calendario_operativo_2025": cal_export,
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
        "verificacion_nominativa_por_escenario": verificacion_nominativa,
        "absentismo_y_polivalencia": {
            "dos_conductores": absentismo_2_cond,
            "tres_conductores": absentismo_3_cond,
            "cov4": absentismo_cov4,
            "matriz_minima_polivalencia": absentismo_2_cond["matriz_minima_polivalencia"],
        },
        "alcance": (
            "Cuadrante anual por rol y asignación nominativa persona × fecha × turno sobre los 235 "
            "días productivos de Tarancón 2025 (705 turnos), verificando 1.774 h/año, descansos de "
            "12 h / 36 h, vacaciones, los 7 relevos presenciales (822,5 h) y la polivalencia mínima "
            "ante el 7,71 % de absentismo, también para la dotación adoptada cov4 (4 mantenedores "
            "por turno)."
        ),
    }


def exportar_asignaciones_csv(escenario: str, destino: Path) -> int:
    """Genera en disco el detalle persona × fecha × turno del escenario indicado."""
    cuad = construir_cuadrante_escenario(escenario, prog.construir_calendario_anual_2025())
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "fecha",
                "turno",
                "rol",
                "puesto",
                "competencia",
                "relevo_presencial",
                "persona",
                "horas_turno",
                "horas_relevo",
            ],
        )
        writer.writeheader()
        writer.writerows(cuad["asignaciones"])
    return len(cuad["asignaciones"])


def main() -> None:
    """Publica el cuadrante anual y su verificación nominativa en SQLite."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exportar-csv", type=Path, default=None)
    parser.add_argument("--escenario", default="3_ausencias_ampliadas_neta_7_71pct")
    args = parser.parse_args()

    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    for nombre, caso in res["escenarios"].items():
        t = caso["total"]
        print(
            f"{nombre}: {t['personas_nomina']} personas | margen {t['margen_h']} h | "
            f"taquillas libres {caso['taquillas_libres']}"
        )
    for nombre, ver in res["verificacion_nominativa_por_escenario"].items():
        v = ver["verificacion"]
        print(
            f"Verificación {nombre}: {v['asignaciones_persona_fecha_turno']} asignaciones | "
            f"max {v['max_horas_efectivas_persona_h']} h | incumplimientos={v['incumplimientos_legales_totales']}"
        )
    if args.exportar_csv is not None:
        n_filas = exportar_asignaciones_csv(args.escenario, args.exportar_csv)
        print(f"CSV exportado: {args.exportar_csv} ({n_filas} filas)")


if __name__ == "__main__":
    main()
