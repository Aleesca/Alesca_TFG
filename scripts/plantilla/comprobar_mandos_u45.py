"""Contraste anual orientativo de mandos sobre el calendario de referencia U-45."""

import itertools
import json
import math
from collections import Counter

import almacen_datos as datos
import cuadrante_anual_u45 as cuad
import dimensionar_relevistas_u45 as rel
import programacion_turnos_u45 as prog
import reparto_u45 as reparto


def organigrama(puestos, roles):
    definiciones = rel.grupos_base(roles)
    relevistas = {k: math.ceil(n / rel.capacidad(rel.PAUSAS)) for k, (n, _) in definiciones.items()}
    cig = {g: reparto.DOTACION[g] + relevistas[g.lower()] for g in reparto.ZONAS_CIG}
    cul = (
        reparto.DOTACION["CUL"]
        + reparto.DOTACION["lavado_culata"]
        + relevistas["culata_lavado"]
    )
    recepcion = reparto.DOTACION["recepcion_comun"] + relevistas["recepcion_al"]
    tapa = reparto.DOTACION["TAP"] + relevistas["tapa"]
    if puestos == 10:
        grupos = [(f"culata_{i + 1}", cul // 5 + (i < cul % 5)) for i in range(5)]
        grupos += [
            ("recepcion", recepcion),
            ("tapa_1", tapa // 2),
            ("tapa_2", tapa - tapa // 2),
            ("cig_OP10_120_130_140", cig["CIG_OP10_120_130_140"]),
            ("cig_resto_zonas", sum(cig.values()) - cig["CIG_OP10_120_130_140"]),
        ]
    else:
        grupos = [(f"culata_{i + 1}", cul // 3 + (i >= 3 - cul % 3)) for i in range(3)]
        grupos += [
            ("recepcion", recepcion),
            ("tapa", tapa),
            ("cig_todas_zonas", sum(cig.values())),
        ]
    mandos = [
        {"mando": f"mando_{i + 1}", "grupo": nombre, "subordinados": n}
        for i, (nombre, n) in enumerate(grupos)
    ]
    parejas = []
    for i in range(0, puestos, 2):
        a, b = mandos[i : i + 2]
        pausas, t = [], rel.FRANJA_SIN_PAUSA
        h = rel.holgura_por_bloque(
            rel.TURNO - 2 * rel.FRANJA_SIN_PAUSA,
            2 * sum(rel.FIJO + p for p in rel.PAUSAS),
            2 * len(rel.PAUSAS),
        )
        for ronda, p in enumerate(rel.PAUSAS):
            for mando, suplente in ((a, b), (b, a)):
                bloque = rel.FIJO + p
                pausas.append(
                    {
                        "ronda": ronda + 1,
                        "mando": mando["mando"],
                        "suplente": suplente["mando"],
                        "intervalo_min": [t, t + bloque],
                        "pausa_min": p,
                        "a_cargo": a["subordinados"] + b["subordinados"],
                    }
                )
                t += bloque + h
        parejas.append({"mandos": [a["mando"], b["mando"]], "pausas": pausas})
    produccion = sum(reparto.DOTACION.values()) + sum(
        relevistas[k]
        for k in relevistas
        if k in ("recepcion_al", "culata_lavado", "tapa") or k.startswith("cig_")
    )
    servicios = (
        sum(
            v["puestos_turno"]
            for k, v in roles.items()
            if k not in reparto.PUESTOS_DIRECTOS
        )
        - roles["coordinador_turno"]["puestos_turno"]
        + sum(
            relevistas[k]
            for k in (
                "conductores",
                "mantenimiento_multiespecialidad",
                "calidad_laboratorio_verificador",
                "utillaje_coordinacion",
            )
        )
    )
    assert (
        len(mandos) == puestos and sum(x["subordinados"] for x in mandos) == produccion
    )
    assert sum(reparto.DOTACION.values()) == sum(
        n
        for k, (n, _) in definiciones.items()
        if k in ("recepcion_al", "culata_lavado", "tapa") or k.startswith("cig_")
    )
    for pareja in parejas:
        assert rel.FRANJA_SIN_PAUSA <= pareja["pausas"][0]["intervalo_min"][0]
        assert pareja["pausas"][-1]["intervalo_min"][1] <= rel.TURNO - rel.FRANJA_SIN_PAUSA
        assert all(
            p["mando"] == q["suplente"] and p["intervalo_min"][1] <= q["intervalo_min"][0]
            for p, q in itertools.batched(pareja["pausas"], 2)
        )
    return {
        "mandos": mandos,
        "zonas_ciguenal": cig,
        "relevistas_por_grupo": relevistas,
        "subordinados_produccion": produccion,
        "servicios_con_relevistas_sin_coordinador": servicios,
        "subordinados_coordinador": servicios + puestos,
        "parejas_suplentes": parejas,
        "intervalo_max_entre_pausas_min": max(
            b["intervalo_min"][0] - a["intervalo_min"][1]
            for pareja in parejas
            for mando in {x["mando"] for x in pareja["pausas"]}
            for a, b in itertools.pairwise(
                [x for x in pareja["pausas"] if x["mando"] == mando]
            )
        ),
        "maximo_a_cargo_suplente": max(p["pausas"][0]["a_cargo"] for p in parejas),
        "nota": "Grupos y pausas propuestos; minutos desde inicio del turno, sin acreditar capacidad ni cobertura ante incidencias.",
    }


def calcular():
    laboral = datos.load(cuad.COSTES_LABORAL)
    parametros = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[-1]]["parametros"]
    calendario = prog.construir_calendario_anual_2025()
    unitario = laboral["coste_unitario_por_grupo_2026"]["3"]["coste_empresa_anual"]
    resultados = {}
    sup08 = datos.load(cuad.VALIDACION_SUP08)
    escenarios, _ = cuad._calcular_escenarios(laboral, sup08)
    roles = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]["roles"]
    for puestos in (6, 10):
        nomina = cuad.nomina_rol(
            puestos,
            0,
            calendario["apertura_h_anuales"],
            parametros["jornada_h"],
            parametros["ausencia_a"],
        )
        etiqueta = "mando"
        filas, personas = prog._programar_rol(
            etiqueta,
            puestos,
            nomina["personas_nomina"],
            calendario,
            subpuestos=[(f"mando_{i + 1}", False, etiqueta) for i in range(puestos)],
            competencias=[frozenset({etiqueta})] * nomina["personas_nomina"],
        )
        conteos = Counter((f["fecha"], f["turno"]) for f in filas)
        incompletos = sum(
            conteos.get((fecha, turno), 0) != puestos
            for fecha in calendario["fechas_abiertas"]
            for turno in prog.TURNOS
        )
        fuera = sum(
            p["horas_efectivas_h"] > prog.JORNADA_MAX_H
            or p["descanso_min_entre_jornadas_h"] < prog.DESCANSO_DIARIO_MIN_H
            or p["descanso_semanal_min_h"] < prog.DESCANSO_SEMANAL_MIN_H
            or p["dias_vacaciones_totales"] < prog.VACACIONES_MIN_DIAS
            for p in personas.values()
        )
        resultados[str(puestos)] = {
            "nomina": nomina,
            "coste_anual_eur": round(unitario * nomina["personas_nomina"], 2),
            "turnos_incompletos": incompletos,
            "personas_fuera_limites": fuera,
            "organigrama": organigrama(puestos, roles),
        }
    return {"calendario_referencia": calendario["anio"], "opciones": resultados}


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
