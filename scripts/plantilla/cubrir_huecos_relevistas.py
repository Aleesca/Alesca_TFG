"""Cubre los huecos de relevista con reserva propia o habilitaciones cruzadas y prueba ausencias fuera del modelo.

Reutiliza ``dimensionar_relevistas.bajas_relevistas``: mismo sorteo conjunto de titulares, relevistas y
cesiones, con personas adicionales por grupo, habilitaciones cruzadas entre grupos contiguos y, para el
segundo bloque, bajas largas o de causa común.
"""

import copy
import random
from concurrent.futures import ThreadPoolExecutor
from functools import cache

import almacen_datos as datos
import calcular_costes_complementarios as formacion
import cuadrante_anual as cuad
import dimensionar_relevistas as rel
import paralelo
import programacion_turnos as prog

DESTINO = "data/fabricacion/resultados/huecos-relevistas.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"
# Mismo tope que los relevistas. Se compara con el riesgo directo que el cuadrante de titulares ya asume
# con su reserva (`cuadrante-anual.json`).
OBJETIVO_PCT = rel.OBJETIVO_PCT
SENSIBILIDAD_PCT = (10.0, OBJETIVO_PCT, 1.0)
# Grupos contiguos en planta: REC-AL conecta culata y tapa; en cigüeñal, zonas consecutivas sin la térmica.
PARES = (
    ("recepcion_al", "culata_lavado"),
    ("recepcion_al", "tapa"),
    ("cig_op10_120_130_140", "cig_op20_60_110"),
    ("cig_op20_60_110", "cig_op30_50_90_100"),
)
HABILITADOS = (4, 8)  # personas de cada grupo habilitadas en su contiguo, por sentido
K_MAX = 14
K_TITULARES = 6
ROLES_DIRECTOS = {"culata": "culata_lavado", "tapa": "tapa", "ciguenal": "cig_op20_60_110"}
# Duraciones y fracciones sin dato publicado: sensibilidad de estudio. La parte larga es la de IT sobre las
# ausencias ampliadas del ETCL, como cota; la media de ausencia se conserva en las bajas largas.
ESCENARIOS = {
    "largas_30_dias": {"parte_larga": None, "duracion_larga": 30},
    "largas_90_dias": {"parte_larga": None, "duracion_larga": 90},
    "comun_10pct_5_dias": {"evento": (1, 5, 0.10)},
    "comun_25pct_5_dias": {"evento": (1, 5, 0.25)},
}
TURNO_H = int(prog.TURNO_H)


@cache
def _caso():
    return rel.calcular()


def _dias_abiertos():
    return len(rel.prog.construir_calendario_anual_2025()["fechas_abiertas"])


def parte_it():
    horas = datos.load(
        COSTES_LABORAL,
        pointer="/contraste_etcl_no_adoptado/tabla_6044_industria_espana_2025/sumas_anuales_h",
    )
    return horas["ETCL2383_it"] / horas["horas_ausencias_ampliadas"]


def cruces(m):
    return (
        {(a, b): m for origen, destino in PARES for a, b in ((origen, destino), (destino, origen))}
        if m
        else {}
    )


def _ejecutar(tarea):
    m, extra, escenario = tarea
    caso = _caso()
    r = rel.bajas_relevistas(caso, extra=dict(extra), cruces=cruces(m), **dict(escenario))
    etapa = "con_cruces" if m else "con_reserva_titulares"
    return {
        "grupos": {n: g[etapa]["turnos_con_hueco_pct"] for n, g in r["grupos"].items()},
        "totales": r["totales"],
    }


def _tarea(m, extra, escenario):
    return m, tuple(sorted(extra.items())), tuple(sorted(escenario.items()))


def barrido(pool, m, escenario):
    """Huecos por grupo con 0..K_MAX personas adicionales iguales en todos los grupos."""
    grupos = _caso()["grupos"]
    return list(
        pool.map(
            _ejecutar, [_tarea(m, dict.fromkeys(grupos, k), escenario) for k in range(K_MAX + 1)]
        )
    )


def _cumple(r, objetivo):
    return all(p <= objetivo for p in r["grupos"].values())


def _completar(pool, m, extra, escenario, objetivo):
    """Sube de uno en uno la reserva de los grupos que fallan hasta que todos cumplen."""
    extra = dict(extra)
    while True:
        r = pool.submit(_ejecutar, _tarea(m, extra, escenario)).result()
        fallan = [n for n, p in r["grupos"].items() if p > objetivo]
        if not fallan or max(extra[n] for n in fallan) > 2 * K_MAX:
            return extra, r
        for n in fallan:
            extra[n] += 1


def ajustar(pool, m, tabla, objetivo, escenario, referencia=None):
    """Reserva por grupo que cumple el objetivo, por heurística (no se prueba que sea el mínimo global).

    Parte de la menor reserva igual para todos que cumple por grupo en ``tabla`` y de ``referencia`` (la
    reserva adoptada, si se da), reajusta cada una con la simulación conjunta y se queda con la de menos
    personas; después retira de una en una a quien sobre mientras se siga cumpliendo.
    """
    inicial = {
        n: next((k for k, f in enumerate(tabla) if f["grupos"][n] <= objetivo), K_MAX + 1)
        for n in tabla[0]["grupos"]
    }
    candidatas = [
        _completar(pool, m, e, escenario, objetivo)
        for e in ([inicial] + ([referencia] if referencia else []))
    ]
    cumplen = [c for c in candidatas if _cumple(c[1], objetivo)] or candidatas
    extra, r = min(cumplen, key=lambda c: sum(c[0].values()))
    while _cumple(r, objetivo):
        pruebas = [{**extra, n: k - 1} for n, k in extra.items() if k]
        resultados = pool.map(_ejecutar, [_tarea(m, e, escenario) for e in pruebas])
        validas = [(e, x) for e, x in zip(pruebas, resultados, strict=True) if _cumple(x, objetivo)]
        if not validas:
            break
        extra, r = validas[0]
    return extra, r


def habilitaciones_efectivas(m, extra):
    """Habilitaciones cruzadas por sentido y par: ``m`` como máximo, o la nómina del grupo de origen si es menor."""
    grupos = _caso()["grupos"]
    nomina = lambda n: grupos[n]["nomina_reserva_ausencias"]["personas_nomina"] + extra.get(n, 0)
    return sum(min(m, nomina(o)) for a, b in PARES for o in (a, b))


def opcion(m, extra, r, objetivo):
    grupos = _caso()["grupos"]
    habilitaciones = habilitaciones_efectivas(m, extra)
    eur_h = formacion.FORMACION_EUR_H
    return {
        "habilitados_por_sentido": m,
        "extra_por_grupo": {n: k for n, k in extra.items() if k},
        "personas_extra": sum(extra.values()),
        "coste_anual_eur": round(
            sum(k * grupos[n]["coste_unitario_eur"] for n, k in extra.items()), 2
        ),
        "habilitaciones": habilitaciones,
        "coste_habilitacion_unico_eur": [
            round(habilitaciones * formacion.HABILITACION_H * e, 2) for e in eur_h
        ],
        "turnos_con_hueco_pct": r["grupos"],
        "turnos_con_hueco_algun_grupo_pct": r["totales"]["turnos_con_hueco_algun_grupo_pct"],
        "cumple": _cumple(r, objetivo),
    }


def _riesgo_directo(tarea):
    """Turnos que no sostienen la admisión con ``k`` titulares más en cada rol directo."""
    k, escenario = tarea
    cal = prog.construir_calendario_anual_2025()
    escenarios, _ = cuad.calcular_escenarios()
    base = copy.deepcopy(escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])])
    for rol in ROLES_DIRECTOS:
        base["roles"][rol]["personas_nomina"] += k
    generar = prog._preparar_generador(cuad._nominativo(base, cal), cal, prog.ensayo_ausencias())
    rng, sin = random.Random(rel.SEMILLA), 0
    for _ in range(rel.REPLICAS):
        sin += sum(
            not f["sostiene_admision_con_polivalencia"]
            for f in generar(base["ausencia"], rng, **dict(escenario))
        )
    return round(100 * sin / (rel.REPLICAS * cal["turnos_anuales"]), 3)


def titulares_necesarios(pool, escenario, objetivo):
    """Titulares adicionales por rol directo para volver al riesgo directo del cuadrante de partida."""
    tabla = list(
        pool.map(
            _riesgo_directo, [(k, tuple(sorted(escenario.items()))) for k in range(K_TITULARES + 1)]
        )
    )
    k = next((i for i, p in enumerate(tabla) if p <= objetivo), None)
    grupos = _caso()["grupos"]
    unitario = sum(grupos[g]["coste_unitario_eur"] for g in ROLES_DIRECTOS.values())
    return {
        "riesgo_directo_pct_sin_extra": tabla[0],
        "extra_por_rol_directo": k,
        "riesgo_directo_pct_con_extra": None if k is None else tabla[k],
        "coste_anual_eur": None if k is None else round(k * unitario, 2),
    }


def calcular():
    caso = _caso()
    # Cada hilo sigue un ajuste, que va paso a paso, y todos reparten sus simulaciones en ``pool``.
    with paralelo.abrir() as pool, ThreadPoolExecutor() as hilos:
        casos_m = (0, *HABILITADOS)
        tablas = dict(zip(casos_m, hilos.map(lambda m: barrido(pool, m, {}), casos_m), strict=True))
        ajustes = {
            (objetivo, m): hilos.submit(ajustar, pool, m, tablas[m], objetivo, {})
            for objetivo in SENSIBILIDAD_PCT
            for m in casos_m
        }
        objetivos = {}
        for objetivo in SENSIBILIDAD_PCT:
            opciones = {}
            for m in casos_m:
                extra, r = ajustes[objetivo, m].result()
                opciones["reserva_propia" if m == 0 else f"mixta_{m}_por_sentido"] = opcion(
                    m, extra, r, objetivo
                )
            validas = {k: v for k, v in opciones.items() if v["cumple"]}
            elegida = min(
                validas, key=lambda k: (validas[k]["coste_anual_eur"], validas[k]["habilitaciones"])
            )
            objetivos[str(objetivo)] = {**opciones, "menor_coste_anual": elegida}
        adoptada = objetivos[str(OBJETIVO_PCT)]
        mejor = adoptada[adoptada["menor_coste_anual"]]
        m = mejor["habilitados_por_sentido"]
        extra = {n: mejor["extra_por_grupo"].get(n, 0) for n in caso["grupos"]}
        base = tablas[0][0]
        solo_cruces = {str(m_): tablas[m_][0] for m_ in HABILITADOS}
        ref = _ejecutar(_tarea(m, extra, {}))
        objetivo_titulares = _riesgo_directo((0, ()))
        fuera = {
            "referencia": {
                "turnos_con_hueco_pct": ref["grupos"],
                **_titulares_de(ref),
                "riesgo_directo_objetivo_pct": objetivo_titulares,
            }
        }

        def fuera_del_modelo(escenario):
            """Bajas de un escenario con la reserva adoptada y la reserva que haría falta."""
            escenario = {k: parte_it() if v is None else v for k, v in escenario.items()}
            r = pool.submit(_ejecutar, _tarea(m, extra, escenario)).result()
            tabla = barrido(pool, m, escenario)
            necesaria, ra = ajustar(pool, m, tabla, OBJETIVO_PCT, escenario, extra)
            return {
                "escenario": {
                    k: list(v) if isinstance(v, tuple) else v for k, v in escenario.items()
                },
                **(
                    {
                        "turnos_del_episodio_pct": round(
                            100
                            * escenario["evento"][0]
                            * escenario["evento"][1]
                            / _dias_abiertos(),
                            2,
                        )
                    }
                    if "evento" in escenario
                    else {}
                ),
                "con_reserva_adoptada": {"turnos_con_hueco_pct": r["grupos"], **_titulares_de(r)},
                "extra_necesaria_por_grupo": {n: k for n, k in necesaria.items() if k},
                "personas_extra_necesarias": sum(necesaria.values()),
                "personas_extra_mas_que_adoptada": sum(necesaria.values()) - sum(extra.values()),
                "cumple_con_extra_necesaria": _cumple(ra, OBJETIVO_PCT),
                "titulares_necesarios": titulares_necesarios(pool, escenario, objetivo_titulares),
            }

        fuera |= zip(ESCENARIOS, hilos.map(fuera_del_modelo, ESCENARIOS.values()), strict=True)
    return {
        "hipotesis": {
            "objetivo_turnos_con_hueco_pct": OBJETIVO_PCT,
            "sensibilidad_pct": list(SENSIBILIDAD_PCT),
            "pares_contiguos": [list(p) for p in PARES],
            "habilitados_por_sentido": list(HABILITADOS),
            "extra_maximo_barrido": K_MAX,
            "parte_it_sobre_ausencias": round(parte_it(), 4),
            "horas_habilitacion": formacion.HABILITACION_H,
            "eur_hora_formacion": list(formacion.FORMACION_EUR_H),
            "turno_h": TURNO_H,
        },
        "base": {"turnos_con_hueco_pct": base["grupos"], "totales": base["totales"]},
        "solo_cruces": solo_cruces,
        "objetivos": objetivos,
        "ausencias_fuera_del_modelo": fuera,
    }


def _titulares_de(r):
    t = r["totales"]
    return {
        "sin_admision_pct": t["sin_admision_pct"],
        "bloqueo_indirectos_pct": t["bloqueo_indirectos_pct"],
        "servicios_sin_cubrir_pct": {
            s: t[f"servicio_{s}_sin_cubrir_pct"] for s in ("calidad", "manutencion", "coordinacion")
        },
        "servicios_bloqueados_pct": {
            s: t[f"bloqueo_{s}_pct"] for s in ("calidad", "manutencion", "coordinacion")
        },
        "servicios_dos_o_mas_sin_cubrir_pct": t["servicios_dos_o_mas_sin_cubrir_pct"],
        # Cota superior: cada turno con un servicio bloqueado detendría la producción todo el turno.
        "cota_horas_ano_servicios_bloqueados": round(
            sum(t[f"bloqueo_{s}_pct"] for s in ("calidad", "manutencion", "coordinacion"))
            / 100
            * _dias_abiertos()
            * 3
            * TURNO_H,
            1,
        ),
        "turnos_con_hueco_algun_grupo_pct": t["turnos_con_hueco_algun_grupo_pct"],
        "turnos_con_cesion_pct": t["turnos_con_cesion_pct"],
        "cesion_con_hueco_en_grupo_implicado_pct": t["cesion_con_hueco_en_grupo_implicado_pct"],
        "sin_admision_o_hueco_pct": t["sin_admision_o_hueco_pct"],
    }


if __name__ == "__main__":
    import json

    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(json.dumps({k: resultado[k] for k in ("base", "solo_cruces")}, ensure_ascii=False)[:1500])
    for objetivo, o in resultado["objetivos"].items():
        print(
            objetivo,
            {
                k: (v["personas_extra"], v["coste_anual_eur"], v["habilitaciones"], v["cumple"])
                for k, v in o.items()
                if k != "menor_coste_anual"
            },
            o["menor_coste_anual"],
        )
