"""Contraste anual orientativo de mandos sobre el calendario de referencia."""

import itertools
import json
import math
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import cache

import almacen_datos as datos
import cuadrante_anual as cuad
import dimensionar_ajuste_minimo as ajuste
import dimensionar_relevistas as rel
import programacion_turnos as prog
import reparto
from simulador import planta

DESTINO = "data/fabricacion/resultados/mandos-bajas.json"
# Hipótesis de estudio: tope de turnos con algún mando sin cubrir, igual al de relevistas.
OBJETIVO_PCT = 5.0
K_MAX = 8
# Minutos que un aviso ocupa al mando de su ámbito: sin dato publicado, sensibilidad.
ATENCION_MIN = (10, 20, 30)


def organigrama(puestos, roles):
    definiciones = rel.grupos_base(roles)
    relevistas = {k: math.ceil(n / rel.capacidad(rel.PAUSAS)) for k, (n, _) in definiciones.items()}
    nombres = (
        [f"culata_{i + 1}" for i in range(5)]
        + ["recepcion", "tapa_1", "tapa_2", "cig_OP10_120_130_140", "cig_resto_zonas"]
        if puestos == 10
        else [f"culata_{i + 1}" for i in range(3)] + ["recepcion", "tapa", "cig_todas_zonas"]
    )
    grupos = list(
        zip(
            nombres,
            a_cargo(
                puestos, {"bajas_con_polivalencia": {}}, dict.fromkeys(relevistas, 0), relevistas
            ),
            strict=True,
        )
    )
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
        sum(v["puestos_turno"] for k, v in roles.items() if k not in reparto.PUESTOS_DIRECTOS)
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
    assert len(mandos) == puestos and sum(x["subordinados"] for x in mandos) == produccion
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
            for p, q in itertools.batched(pareja["pausas"], 2, strict=True)
        )
    return {
        "mandos": mandos,
        "zonas_ciguenal": {
            k: n + relevistas[k] for k, (n, _) in definiciones.items() if k.startswith("cig_")
        },
        "relevistas_por_grupo": relevistas,
        "subordinados_produccion": produccion,
        "servicios_con_relevistas_sin_coordinador": servicios,
        "subordinados_coordinador": servicios + puestos,
        "parejas_suplentes": parejas,
        "intervalo_max_entre_pausas_min": max(
            b["intervalo_min"][0] - a["intervalo_min"][1]
            for pareja in parejas
            for mando in {x["mando"] for x in pareja["pausas"]}
            for a, b in itertools.pairwise([x for x in pareja["pausas"] if x["mando"] == mando])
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


def reparto_partes(total, k):
    return [total // k + (i < total % k) for i in range(k)]


def a_cargo(puestos, fila, huecos, relevistas):
    """Personas bajo cada mando (orden del organigrama) con las bajas y cesiones de un turno."""
    d = reparto.DOTACION
    n = lambda g: d[g] - fila["bajas_con_polivalencia"].get(g, 0)
    r = lambda g: relevistas[g] - huecos[g]
    cul = n("CUL") + n("lavado_culata") + r("culata_lavado")
    cig = sum(map(n, reparto.ZONAS_CIG)) + sum(
        map(r, {rel.grupo_relevo(g) for g in reparto.ZONAS_CIG})
    )
    primero = n("CIG_OP10_120_130_140") + r("cig_op10_120_130_140")
    tapa = n("TAP") + r("tapa")
    recepcion = n("recepcion_comun") + r("recepcion_al")
    if puestos == 10:
        return [
            *reparto_partes(cul, 5),
            recepcion,
            *reparto_partes(tapa, 2),
            primero,
            cig - primero,
        ]
    return [*reparto_partes(cul, 3), recepcion, tapa, cig]


def parejas_con_baja(caidos, huecos):
    """Mandos que siguen caídos en cada pareja tras la reserva.

    La reserva cubre primero un puesto de cada pareja caída entera, para no dejar parejas vacías mientras
    se pueda, y luego completa las parejas con un solo mando caído.
    """
    abajo = Counter(int(p.rsplit("_", 1)[1]) // 2 for p in caidos)
    cubiertos = len(caidos) - huecos
    for minimo in (2, 1):
        for pareja in sorted(abajo):
            if abajo[pareja] >= minimo and cubiertos:
                abajo[pareja] -= 1
                cubiertos -= 1
    return abajo


@cache
def _caso_relevistas():
    return rel.calcular()


def _grupo_mandos(puestos, extra):
    laboral = datos.load(cuad.COSTES_LABORAL)
    parametros = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[-1]]["parametros"]
    nomina = cuad.nomina_rol(
        puestos,
        0,
        prog.construir_calendario_anual_2025()["apertura_h_anuales"],
        parametros["jornada_h"],
        parametros["ausencia_a"],
    )["personas_nomina"]
    return {
        "rol_reserva": "mando",
        "titulares_por_turno": 3 * puestos,
        "relevistas_por_turno": puestos,
        "nomina_reserva_ausencias": {"personas_nomina": nomina + extra},
    }


def bajas_mandos(tarea):
    """Mandos con bajas, junto con los relevistas y las cesiones entre grupos de titulares."""
    puestos, extra = tarea
    caso = _caso_relevistas()
    relevistas = {n: g["relevistas_por_turno"] for n, g in caso["grupos"].items()}
    cont = Counter()

    def observar(dia, turno, caidos, huecos, fila):
        abajo = parejas_con_baja(caidos["mandos"], huecos["mandos"])
        cont["con_hueco"] += huecos["mandos"] > 0
        cont["pareja_vacia"] += 2 in abajo.values()
        cont["pareja_con_un_mando"] += 1 in abajo.values()
        cont["pausas_sin_suplente"] += 3 * sum(v == 1 for v in abajo.values())
        sizes = a_cargo(puestos, fila, huecos, relevistas)
        for pareja, n in abajo.items():
            if n == 1:
                cont["max_a_cargo_con_un_mando"] = max(
                    cont["max_a_cargo_con_un_mando"], sizes[2 * pareja] + sizes[2 * pareja + 1]
                )

    sim = {**caso, "grupos": {**caso["grupos"], "mandos": _grupo_mandos(puestos, extra)}}
    r = rel.bajas_relevistas(sim, observador=observar)
    anual = (
        r["replicas"]
        * len(prog.construir_calendario_anual_2025()["fechas_abiertas"])
        * len(prog.TURNOS)
    )
    return {
        "personas_extra": extra,
        "turnos_con_hueco_pct": round(100 * cont["con_hueco"] / anual, 3),
        "turnos_pareja_sin_mando_pct": round(100 * cont["pareja_vacia"] / anual, 3),
        "turnos_pareja_con_un_mando_pct": round(100 * cont["pareja_con_un_mando"] / anual, 3),
        "pausas_de_mando_sin_suplente_ano_media": round(
            cont["pausas_sin_suplente"] / r["replicas"], 1
        ),
        "maximo_a_cargo_con_un_mando_en_la_pareja": cont["max_a_cargo_con_un_mando"],
        "relevistas_con_hueco_pct": r["grupos"]["culata_lavado"]["con_reserva_titulares"][
            "turnos_con_hueco_pct"
        ],
        "sin_admision_pct": r["totales"]["sin_admision_pct"],
        "turnos_con_cesion_pct": r["totales"]["turnos_con_cesion_pct"],
        "turnos_con_hueco_algun_grupo_pct": r["totales"]["turnos_con_hueco_algun_grupo_pct"],
    }


def reserva_mandos():
    """Personas adicionales de mandos para cumplir el objetivo y su comportamiento con bajas."""
    laboral = datos.load(cuad.COSTES_LABORAL)
    unitario = laboral["coste_unitario_por_grupo_2026"]["3"]["coste_empresa_anual"]
    resultado = {}
    with ProcessPoolExecutor() as pool:
        for puestos in (6, 10):
            tabla = list(pool.map(bajas_mandos, [(puestos, k) for k in range(K_MAX + 1)]))
            k = next(
                (i for i, f in enumerate(tabla) if f["turnos_con_hueco_pct"] <= OBJETIVO_PCT), None
            )
            resultado[str(puestos)] = {
                "base": tabla[0],
                "minimo_extra_objetivo": k,
                "con_extra": None if k is None else tabla[k],
                "coste_extra_anual_eur": None if k is None else round(k * unitario, 2),
            }
    return resultado


def _tasas_avisos():
    """Fallos por hora de cada recurso con ley de fallo, con todas las unidades ocupadas (cota alta)."""
    parque = planta.entradas()[1]
    leyes = ajuste.politica_nominal(parque).leyes_por_recurso
    return {r: parque[r] * 3600 / ley.media_ttf_s for r, ley in leyes.items()}, {
        r: ley.media_reparacion_s / 3600 for r, ley in leyes.items()
    }


def ambitos(puestos, lam):
    """Fallos por hora de cada mando; las mitades de bahía de culata son provisionales."""
    bruto, a, cierres, lavado = (
        lam[x] for x in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "lavadora_culata")
    )
    tapa = lam["centro_tapa"] + lam["lavadora_tapa"]
    cig = {
        g: sum(lam.get(x, 0.0) for x in recursos) for g, (_, recursos) in reparto.ZONAS_CIG.items()
    }
    primero = cig["CIG_OP10_120_130_140"]
    if puestos == 10:
        return [
            bruto,
            a / 2,
            a / 2,
            cierres / 2,
            cierres / 2 + lavado,
            0.0,
            tapa / 2,
            tapa / 2,
            primero,
            sum(cig.values()) - primero,
        ]
    return [bruto + a / 2, a / 2 + cierres / 2, cierres / 2 + lavado, 0.0, tapa, sum(cig.values())]


def atencion_y_coordinacion():
    """Avisos por mando con su pareja y coincidencia de intervenciones abiertas que prioriza el coordinador."""
    lam, reparacion = _tasas_avisos()
    resultado = {}
    for puestos in (6, 10):
        por_mando = ambitos(puestos, lam)
        pareja = [a + b for a, b in itertools.batched(por_mando, 2, strict=True)]
        resultado[str(puestos)] = {
            "avisos_h_por_mando_max": round(max(por_mando), 3),
            "avisos_h_pareja_max": round(max(pareja), 3),
            "prob_solape_en_el_ambito_pct": {
                str(s): {
                    "mando": round(100 * (1 - math.exp(-max(por_mando) * s / 60)), 1),
                    "pareja_con_un_mando": round(100 * (1 - math.exp(-max(pareja) * s / 60)), 1),
                }
                for s in ATENCION_MIN
            },
        }
    carga = sum(lam[r] * reparacion[r] for r in lam)
    resultado["coordinacion"] = {
        "avisos_h_planta": round(sum(lam.values()), 3),
        "intervenciones_abiertas_media": round(carga, 3),
        "prob_dos_o_mas_abiertas_pct": round(100 * (1 - math.exp(-carga) * (1 + carga)), 1),
        "prob_cinco_o_mas_abiertas_pct": round(
            100 * (1 - math.exp(-carga) * sum(carga**k / math.factorial(k) for k in range(5))), 2
        ),
    }
    return resultado


if __name__ == "__main__":
    resultado = {
        "bajas": reserva_mandos(),
        "atencion": atencion_y_coordinacion(),
        "organigrama": calcular(),
    }
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(
        json.dumps({k: resultado[k] for k in ("bajas", "atencion")}, ensure_ascii=False, indent=2)
    )
