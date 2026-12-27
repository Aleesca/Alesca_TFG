"""Prueba conjunta: tres repartos de cigüeñal y cuatro emergencias, 22 años simulados.

Cada año parte de la planta elegida y le añade las bajas del 7,71 %. El reparto se elige con la
disponibilidad base; los años con la exigente solo miden la sensibilidad. Los repartos se nombran
como personas en ``OP-20/60/110`` + ``OP-90/100``.

    ... ensayar_prueba_conjunta.py            # lista los 18 casos y la evaluación guardada
    ... ensayar_prueba_conjunta.py --nivel0   # recorre todas las variantes con pocas piezas, sin guardar
    ... ensayar_prueba_conjunta.py --lanzar   # 18 años, elección y 4 emergencias; reanuda los que falten
    ... ensayar_prueba_conjunta.py --contraste-crn   # 12 años emparejados de 4+2 y 4+3, en /contraste_crn

En ``--contraste-crn`` cada rol sortea sus bajas con su propio generador, así que los dos repartos
comparten las de todos los roles menos cigüeñal, cuya nómina cambia.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import almacen_datos as datos
import comprobar_reposicion as reposicion
import dimensionar_ajuste_minimo as ajuste
import dimensionar_relevistas as relevistas
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_personal_ciguenal as personal
import ensayar_recorridos_y_preventivo as ensayo_anual
import evaluar_parada_semanal as parada
import piloto_integrado as piloto
import programacion_turnos as prog
import reparto as diseno
import validar_plazo_cobertura_continua as continua
from simulacion_estocastica.resultados import estimar
from simulador import planta

DESTINO = "data/fabricacion/resultados/prueba-conjunta.json"
SEMILLAS = tuple(sorted(ensayo_anual.SEMILLAS))
BASE, EXIGENTE = DISPONIBILIDADES = tuple(
    c["disponibilidad_objetivo"] for c in piloto.CASOS_ALEATORIOS
)
REPARTOS = personal.MATRIZ  # En el orden en que se prefieren.
# Dos de 48 h sin camiones: 25 h de admisión cada uno.
CORTES_PREFORMAS = reposicion.CORTES_PEOR[-1]
AVERIA_TAP03_H = 48
CORTE_ELECTRICO_H = 1
REPARTOS_CRN = (personal.ELEGIDO, (4, 3))
BLOQUE_CRN = "contraste_crn"
EMERGENCIAS = ("TAP03_48h_con_CUL03", "OP20_cambio_8h", "preformas_2x48h", "corte_electrico_1h")


def cota_semanal_h() -> float:
    """Pérdida anual máxima de una familia en las paradas de fin de semana y festivos, a la décima."""
    registro = datos.load(parada.DESTINO)
    perdida_min = max(f["perdida_total_min"] for f in registro["familias"].values())
    return round(registro["paradas"]["numero_sin_agosto"] * perdida_min / 60, 1)


COTA_SEMANAL_H = cota_semanal_h()


def casos_base() -> list[dict]:
    """Los 18 años: reparto, disponibilidad y semilla."""
    return [
        {
            "ensayo": "conjunta",
            "clave": f"{personal.nombre(z)}_a{round(1000 * a)}_s{s}",
            "zonas": list(z),
            "a_t": a,
            "semilla": s,
        }
        for z in REPARTOS
        for a in DISPONIBILIDADES
        for s in SEMILLAS
    ]


def casos_crn(semillas=SEMILLAS, disponibilidades=DISPONIBILIDADES) -> list[dict]:
    """Años del contraste emparejado 4+2 frente a 4+3 con un generador de bajas por rol."""
    return [
        {
            "ensayo": BLOQUE_CRN,
            "clave": f"{personal.nombre(z)}_a{round(1000 * a)}_s{s}",
            "zonas": list(z),
            "a_t": a,
            "semilla": s,
            "crn_por_rol": True,
        }
        for z in REPARTOS_CRN
        for a in disponibilidades
        for s in semillas
    ]


def semillas_crn(parejas: int) -> tuple[int, ...]:
    """Selecciona ``parejas`` semillas distintas empezando por las críticas de la prueba conjunta."""
    todas = tuple(dict.fromkeys((*SEMILLAS, *fiab.SEMILLAS_BLOQUE_A)))
    if not 1 <= parejas <= len(todas):
        raise ValueError(f"parejas debe estar entre 1 y {len(todas)}")
    return todas[:parejas]


def casos_emergencia(zonas, semilla) -> list[dict]:
    """Los cuatro años de emergencia sobre un reparto y una semilla, con la disponibilidad base."""
    return [
        {
            "ensayo": "emergencia",
            "clave": f"{e}_{personal.nombre(zonas)}_s{semilla}",
            "zonas": list(zonas),
            "a_t": BASE,
            "semilla": semilla,
            "emergencia": e,
        }
        for e in EMERGENCIAS
    ]


def ensayo_ausencias(zonas) -> dict:
    """Capacidad con bajas del reparto con los caudales guardados."""
    return personal.ensayo_ausencias(zonas, datos.load(personal.DESTINO, pointer="/caudales"))


def bajas_turnos(zonas, semilla, *, crn_por_rol=False) -> list[dict]:
    """Bajas por turno con el cuadrante, la nómina y las cesiones por competencia del reparto.

    Con ``crn_por_rol`` cada rol tiene un generador propio que solo depende de la semilla y su nombre.
    """
    with personal.reparto(zonas):
        titulares, ausencia = personal.cuadrante_titulares()
        ensayo = ensayo_ausencias(zonas)
        generar = prog._preparar_generador(
            titulares, prog.construir_calendario_anual_2025(), ensayo, exigir_termica=True
        )
        rng = (
            {rol: random.Random(f"{semilla}:{rol}") for rol in prog.DESGLOSE_PUESTOS_ROL}
            if crn_por_rol
            else random.Random(semilla)
        )
        return list(
            relevistas.cubrir_puestos_ciguenal(
                generar(ausencia, rng),
                ensayo["tolerancia_individual_bajas"],
                ausencia,
                random.Random(f"{semilla}:relevistas"),
            )
        )


def comprobar_emparejamiento(semilla) -> dict:
    """Exige las mismas bajas en los dos repartos del contraste, turno a turno, fuera de cigüeñal.

    Antes de las cesiones coinciden todos los roles. Después puede cambiar ``CUL``, que cede personas
    a cigüeñal según las bajas de este: es una respuesta al reparto y no una diferencia del sorteo.
    """
    a, b = (bajas_turnos(z, semilla, crn_por_rol=True) for z in REPARTOS_CRN)

    def distintos(clave, excluidos):
        return sum(
            any(
                x[clave].get(g, 0) != y[clave].get(g, 0)
                for g in {*x[clave], *y[clave]} - {*excluidos}
            )
            for x, y in zip(a, b, strict=True)
        )

    cig = diseno.GRUPOS_CIG
    if distintos("bajas_sin_polivalencia", cig) or distintos(
        "bajas_con_polivalencia", (*cig, "CUL")
    ):
        raise RuntimeError(f"Semilla {semilla}: las bajas ajenas a cigüeñal no están emparejadas")
    return {
        "turnos": len(a),
        "turnos_con_bajas_por_grupo": {
            g: sum(g in t["bajas_sin_polivalencia"] for t in a)
            for g in (
                *diseno.GRUPOS_AL,
                *(r for r in prog.DESGLOSE_PUESTOS_ROL if r not in diseno.PUESTOS_DIRECTOS),
            )
        },
        "turnos_con_bajas_mantenimiento": sum(
            any(r in t["bajas_con_polivalencia"] for r in prog.ROLES_MANTENIMIENTO) for t in a
        ),
        "turnos_con_distinta_cesion_de_CUL": distintos("bajas_con_polivalencia", cig),
    }


def paradas_emergencia(emergencia, parque) -> dict:
    """Paradas de máquina de una emergencia, como cambios de ``planta.entradas``."""
    if emergencia == "TAP03_48h_con_CUL03":
        # Producción que se pierde con el lavado en CUL-03, como parada seguida de la lavadora.
        perdidas = reposicion.horas_perdidas(AVERIA_TAP03_H, planta.lavado_tapa_en_cul03())
        averia = {"maquina": "TAP03", "instante": "mitad", "duracion_h": perdidas}
    elif emergencia == "OP20_cambio_8h":
        averia = {"maquina": "OP20", **ensayo_anual.CAMBIO_OP20_RES}
    elif emergencia == "corte_electrico_1h":
        pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
        inicio = piloto.aplicar_pausa(ensayo_anual.INSTANTES_H["mitad"] * 3600.0, pausa)
        duracion = CORTE_ELECTRICO_H * 3600.0
        return {
            "corte_electrico": (inicio, duracion),
            "paradas_extra": tuple(
                (r, i, inicio, duracion) for r, n in parque.items() for i in range(n)
            ),
        }
    else:
        return {}
    return ensayo_anual.cambios_caso({"ensayo": "averia", **averia})


def simular(caso: dict, **tarea) -> dict:
    """Un año con todas las condiciones a la vez y, si la hay, su emergencia."""
    zonas, emergencia = tuple(caso["zonas"]), caso.get("emergencia")
    cambios = paradas_emergencia(emergencia, planta.entradas()[1]) if emergencia else {}
    opciones = {
        "bajas_turnos": bajas_turnos(
            zonas, caso["semilla"], crn_por_rol=caso.get("crn_por_rol", False)
        )
    }
    cortes = tuple(
        (j * 24 * 3600.0, h * 3600.0)
        for j, h in (CORTES_PREFORMAS if emergencia == "preformas_2x48h" else ())
    )
    suministro = (
        dict.fromkeys(piloto.det.FAMILIAS, reposicion._con_desplazamiento(cortes))
        if cortes
        else None
    )
    escenario = piloto.CASO_EXIGENTE["id"] if caso["a_t"] == EXIGENTE else piloto.CASO_BASE["id"]
    with personal.reparto(zonas), piloto.capturar(interrupcion_suministro=suministro) as captura:
        fila = ensayo_anual.simular_caso(
            caso, cambios, opciones, a_t=caso["a_t"], escenario=escenario, **tarea
        )
    if fila.get("colapso_agosto"):
        return fila
    # Margen de plazo por familia según la liberación real del cupo.
    margenes = reposicion.margen_criterio(
        captura["resultado"].salidas_piezas, captura["pausa"], fila["vaciado_agosto_h"]
    )
    fila["margen_por_familia_h"] = margenes
    fila["margen_h"] = min(margenes.values())
    # Solo plazo y cupos; la aceptación conjunta la decide ``acepta`` al evaluar.
    fila["cumple"] = fila["margen_h"] >= 0 and not any(fila["deficit_liberadas"].values())
    esperas = captura["resumen"]["mantenimiento_detalle"]["espera_personal_por_recurso_h"]
    fila["espera_personal_ciguenal_h"] = {r: esperas.get(r, 0.0) for r in diseno.ZONA_POR_RECURSO}
    return fila


def acepta(fila) -> bool:
    """Aceptación conjunta: plazo por encima de las paradas semanales, cupos liberados y ALM-ENT.

    En ALM-ENT las preformas deben caber y ninguna familia puede quedarse sin bastidores liberados.
    ``cumple`` solo mira el plazo y los cupos, sin descontar las paradas semanales.
    """
    return (
        fila["margen_h"] is not None
        and not any(fila["deficit_liberadas"].values())
        and fila["cabe_almacen"]
        and min(n for k, n in fila["alm_ent"].items() if k.startswith("liberados_min_")) >= 0
        and fila["margen_h"] > COTA_SEMANAL_H
    )


def elegir(filas) -> dict:
    """Elige el primer reparto aceptado en todos los años con la disponibilidad base.

    Sin ningún reparto aceptado, ``para_emergencias`` es el de mayor margen mínimo.
    """

    def margen(fila):
        return float("-inf") if fila["margen_h"] is None else fila["margen_h"]

    grupos = {
        z: [f for f in filas if tuple(f["caso"]["zonas"]) == z and f["caso"]["a_t"] == BASE]
        for z in REPARTOS
    }
    aceptados = {z: all(map(acepta, g)) for z, g in grupos.items()}
    elegido = next((z for z, si in aceptados.items() if si), None)
    usado = elegido or max(grupos, key=lambda z: min(map(margen, grupos[z])))
    return {
        "aceptados": {personal.nombre(z): si for z, si in aceptados.items()},
        "elegido": elegido and personal.nombre(elegido),
        "para_emergencias": list(usado),
        "semilla_critica": min(grupos[usado], key=margen)["caso"]["semilla"],
    }


def huella() -> str:
    """SHA-256 de la campaña y de los parámetros propios de la prueba conjunta."""
    configuracion = {
        "fase2": ensayo_anual.huella_ensayo(),
        "personal": datos.load(personal.DESTINO, pointer="/caudales"),
        "cedentes": prog.CEDENTES_CIG,
        "emergencias": [EMERGENCIAS, CORTES_PREFORMAS, AVERIA_TAP03_H, CORTE_ELECTRICO_H],
        "lavado_tapa_en_cul03": planta.lavado_tapa_en_cul03(),
    }
    return hashlib.sha256(json.dumps(configuracion, sort_keys=True).encode("utf-8")).hexdigest()


def evaluar_casos(casos) -> None:
    """Añade a cada año guardado ALM-ENT, el margen restante y la aceptación."""
    niveles, huecos, _ = reposicion.niveles_y_huecos(continua.DESTINO)
    pendientes = [
        f for f in casos.values() if f["margen_h"] is not None and "cabe_almacen" not in f
    ]
    calculados = []
    if pendientes:
        with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
            conjunto = partial(
                reposicion.extremos_conjuntos, reposicion.repartir_descargas(pool), niveles
            )
            colas = [reposicion.leer_colas(f) for f in pendientes]
            calculados = list(pool.map(conjunto, colas, [reposicion.AVISO_H] * len(colas)))
    for fila, extremos in zip(pendientes, calculados, strict=True):
        fila["alm_ent"] = {"huecos_para_preformas": huecos, **extremos}
        fila["cabe_almacen"] = extremos["ocupados_max_conjunto"] <= huecos
        fila["margen_sobre_cota_semanal_h"] = fila["margen_h"] - COTA_SEMANAL_H
    for fila in casos.values():
        fila["acepta_conjunta"] = acepta(fila)


def evaluar() -> dict:
    """Evalúa los 22 años guardados y elige el reparto."""
    registro = datos.load(DESTINO)
    evaluar_casos(registro["casos"])
    registro["cota_semanal_h"] = COTA_SEMANAL_H
    registro["eleccion"] = elegir([registro["casos"][c["clave"]] for c in casos_base()])
    datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
    return registro


def comparar_crn(casos, semillas=None, disponibilidades=None) -> dict:
    """Diferencia de margen de ``4+3`` menos ``4+2`` por semilla y su intervalo t al 95 % por disponibilidad."""
    filas = {
        (tuple(f["caso"]["zonas"]), f["caso"]["a_t"], f["caso"]["semilla"]): f
        for f in casos.values()
    }
    base, ampliado = REPARTOS_CRN
    disps = DISPONIBILIDADES if disponibilidades is None else tuple(disponibilidades)
    resultado = {}
    for a in disps:
        sems = (
            tuple(semillas)
            if semillas is not None
            else tuple(
                sorted(
                    {
                        s
                        for (z, at, s) in filas
                        if at == a and (base, a, s) in filas and (ampliado, a, s) in filas
                    }
                )
            )
        )
        if not sems:
            continue
        deltas = {
            str(s): filas[ampliado, a, s]["margen_h"] - filas[base, a, s]["margen_h"]
            for s in sems
            if filas[ampliado, a, s]["margen_h"] is not None
            and filas[base, a, s]["margen_h"] is not None
        }
        colapsos = {
            personal.nombre(z): sum(filas[z, a, s]["margen_h"] is None for s in sems)
            for z in REPARTOS_CRN
        }
        ic = estimar(list(deltas.values())) if len(deltas) >= 2 else None
        resultado[f"a{round(1000 * a)}"] = {
            "n_parejas": len(sems),
            "n_parejas_validas": len(deltas),
            "delta_margen_h_por_semilla": deltas,
            "media_h": None if ic is None else ic.media,
            "desviacion_h": None if ic is None else ic.desviacion,
            "ic95_h": None if ic is None else [ic.ic95_inf, ic.ic95_sup],
            "colapsos": colapsos,
            "aceptados": {
                personal.nombre(z): sum(filas[z, a, s]["acepta_conjunta"] for s in sems)
                for z in REPARTOS_CRN
            },
        }
    return resultado


def lanzar_crn(parejas: int = 15, incluir_exigente: bool = False) -> None:
    """Simula los años emparejados (``parejas`` semillas) y guarda el contraste sin tocar ``/casos``."""
    sems = semillas_crn(parejas)
    disps = DISPONIBILIDADES if incluir_exigente else (BASE,)
    emparejamiento = {str(s): comprobar_emparejamiento(s) for s in sems}
    firma = hashlib.sha256(f"{huella()}:{BLOQUE_CRN}".encode()).hexdigest()
    if datos.exists(DESTINO):
        doc = datos.load(DESTINO)
        prev = (doc.get(BLOQUE_CRN) or {}).get("casos") or {}
        if prev and any(f.get("huella_config") != firma for f in prev.values()):
            doc[BLOQUE_CRN] = {"casos": {}}
            datos.save(DESTINO, doc, ensure_ascii=False, indent=2)
    ensayo_anual.ejecutar(casos_crn(sems, disps), DESTINO, simular, firma, BLOQUE_CRN)
    registro = datos.load(DESTINO)
    bloque = registro[BLOQUE_CRN]
    for clave, fila in bloque["casos"].items():
        s = str(fila["caso"]["semilla"])
        if s not in emparejamiento:
            continue
        esperado = emparejamiento[s]["turnos_con_bajas_mantenimiento"]
        if fila["turnos_con_bajas_mantenimiento"] != esperado:
            raise RuntimeError(f"{clave}: el año no usó las bajas emparejadas")
    evaluar_casos(bloque["casos"])
    bloque["semillas"] = list(sems)
    bloque["emparejamiento"] = emparejamiento
    bloque["diferencia_4+3_menos_4+2"] = comparar_crn(bloque["casos"], sems, disps)
    datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
    mostrar_casos(bloque["casos"])
    print(
        json.dumps({k: v for k, v in bloque.items() if k != "casos"}, ensure_ascii=False, indent=1)
    )


def mostrar_casos(casos) -> None:
    for clave, f in casos.items():
        if f["margen_h"] is None:
            print(f"{clave}: colapso en agosto")
            continue
        print(
            f"{clave}: margen {f['margen_h']:.2f} h, sobre la cota {f['margen_sobre_cota_semanal_h']:+.2f} h, "
            f"sin liberar {sum(f['deficit_liberadas'].values())}, cola {f['espera_alm_ent_max_por_familia']}, "
            f"ALM-ENT {f['alm_ent']['ocupados_max_conjunto']}/{f['alm_ent']['huecos_para_preformas']}, "
            f"cumple plazo {f['cumple']}, acepta_conjunta {f['acepta_conjunta']}"
        )


def mostrar(registro) -> None:
    mostrar_casos(registro["casos"])
    print(registro["eleccion"])


def lanzar() -> None:
    """Simula lo que falte de los 18 años, elige el reparto y simula sus cuatro emergencias."""
    firma = huella()
    ensayo_anual.ejecutar(casos_base(), DESTINO, simular, firma)
    eleccion = evaluar()["eleccion"]
    emergencias = casos_emergencia(tuple(eleccion["para_emergencias"]), eleccion["semilla_critica"])
    ensayo_anual.ejecutar(emergencias, DESTINO, simular, firma)
    mostrar(evaluar())


def _nivel0(caso):
    fila = simular(caso, nivel0=True)
    return caso["clave"], fila["deficit_liberadas"], fila["paradas_fijadas"]


def nivel0() -> None:
    """Un caso de cada reparto y de cada emergencia con 1.800 piezas por familia, sin guardar nada."""
    lista = [c for c in casos_base() if c["semilla"] == SEMILLAS[0] and c["a_t"] == EXIGENTE]
    lista += casos_emergencia(personal.ELEGIDO, SEMILLAS[0])
    personal._fijar_nucleos()
    with ProcessPoolExecutor(
        max_workers=ajuste.PROCESOS_MAX, initializer=fiab._init_worker
    ) as pool:
        for resultado in pool.map(_nivel0, lista):
            print(*resultado, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument(
        "--nivel0", action="store_true", help="comprueba las variantes con pocas piezas"
    )
    grupo.add_argument("--lanzar", action="store_true", help="simula los años completos que falten")
    grupo.add_argument(
        "--contraste-crn", action="store_true", help="simula 4+2 y 4+3 con bajas emparejadas"
    )
    parser.add_argument(
        "--parejas", type=int, default=15, help="número de parejas de semillas para --contraste-crn"
    )
    parser.add_argument(
        "--incluir-exigente", action="store_true", help="incluye también A980_ZF en --contraste-crn"
    )
    args = parser.parse_args()
    if args.contraste_crn:
        lanzar_crn(parejas=args.parejas, incluir_exigente=args.incluir_exigente)
    elif args.nivel0:
        nivel0()
    elif args.lanzar:
        lanzar()
    elif datos.exists(DESTINO):
        mostrar(datos.load(DESTINO))
    else:
        print(*(c["clave"] for c in casos_base()), sep="\n")


if __name__ == "__main__":
    main()
