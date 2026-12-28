"""Prueba conjunta: tres repartos de cigüeñal y cuatro emergencias, 22 años simulados.

Cada año parte de la planta elegida y le añade las bajas del 7,71 %. El reparto se elige con la
disponibilidad base; los años con la exigente solo miden la sensibilidad. Los repartos se nombran
como personas en ``OP-20/60/110`` + ``OP-90/100``.

    ... ensayar_prueba_conjunta.py            # lista los 18 casos y la evaluación guardada
    ... ensayar_prueba_conjunta.py --nivel0   # recorre todas las variantes con pocas piezas, sin guardar
    ... ensayar_prueba_conjunta.py --lanzar   # 18 años, elección y 4 emergencias; reanuda los que falten
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from functools import partial

import almacen_datos as datos
import comprobar_reposicion as reposicion
import corte_anual
import dimensionar_relevistas as relevistas
import ensayar_averias_y_preventivo as ensayo_anual
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_personal_ciguenal as personal
import paralelo
import piloto_integrado as piloto
import programacion_turnos as prog
import reparto as diseno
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
EMERGENCIAS = ("TAP03_48h_con_CUL03", "OP20_cambio_8h", "preformas_2x48h", "corte_electrico_1h")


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


def bajas_turnos(zonas, semilla) -> list[dict]:
    """Bajas por turno con el cuadrante, la nómina y las cesiones por competencia del reparto."""
    with personal.reparto(zonas):
        titulares, ausencia = personal.cuadrante_titulares()
        ensayo = ensayo_ausencias(zonas)
        generar = prog._preparar_generador(
            titulares, prog.construir_calendario_anual_2025(), ensayo, exigir_termica=True
        )
        return list(
            relevistas.cubrir_puestos_ciguenal(
                generar(ausencia, random.Random(semilla)),
                ensayo["tolerancia_individual_bajas"],
                ausencia,
                random.Random(f"{semilla}:relevistas"),
            )
        )


def paradas_emergencia(emergencia, parque) -> dict:
    """Paradas de máquina de una emergencia, como cambios de ``planta.entradas``."""
    if emergencia == "TAP03_48h_con_CUL03":
        # Producción que se pierde con el lavado en CUL-03, como parada seguida de la lavadora.
        perdidas = reposicion.horas_perdidas(AVERIA_TAP03_H, planta.lavado_tapa_en_cul03())
        averia = {"maquina": "TAP03", "instante": "mitad", "duracion_h": perdidas}
    elif emergencia == "OP20_cambio_8h":
        averia = {"maquina": "OP20", **ensayo_anual.CAMBIO_OP20_RES}
    elif emergencia == "corte_electrico_1h":
        pausa = corte_anual.cierre._calendario_anual()["pausa_calendario_s"]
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
    fiab.huella_configuracion()  # La de la planta elegida: se guarda antes de cambiar el reparto.
    zonas, emergencia = tuple(caso["zonas"]), caso.get("emergencia")
    cambios = paradas_emergencia(emergencia, planta.entradas()[1]) if emergencia else {}
    bajas = bajas_turnos(zonas, caso["semilla"])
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
            caso, cambios, opciones={"bajas_turnos": bajas}, escenario=escenario, **tarea
        )
    if fila["margen_h"] is None:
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
        and fila["margen_h"] > fiab.cota_semanal_h()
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
    niveles, huecos, _ = reposicion.niveles_y_huecos()
    pendientes = [
        f for f in casos.values() if f["margen_h"] is not None and "cabe_almacen" not in f
    ]
    calculados = []
    if pendientes:
        with paralelo.abrir() as pool:
            conjunto = partial(
                reposicion.extremos_conjuntos, reposicion.repartir_descargas(pool), niveles
            )
            colas = [reposicion.leer_colas(f) for f in pendientes]
            calculados = list(pool.map(conjunto, colas))
    for fila, extremos in zip(pendientes, calculados, strict=True):
        fila["alm_ent"] = {"huecos_para_preformas": huecos, **extremos}
        fila["cabe_almacen"] = extremos["ocupados_max_conjunto"] <= huecos
        fila["margen_sobre_cota_semanal_h"] = fila["margen_h"] - fiab.cota_semanal_h()
    for fila in casos.values():
        fila["acepta_conjunta"] = acepta(fila)


def evaluar() -> dict:
    """Evalúa los 22 años guardados y elige el reparto."""
    registro = datos.load(DESTINO)
    evaluar_casos(registro["casos"])
    registro["cota_semanal_h"] = fiab.cota_semanal_h()
    registro["eleccion"] = elegir([registro["casos"][c["clave"]] for c in casos_base()])
    datos.save(DESTINO, registro)
    return registro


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
    for resultado in paralelo.mapear(_nivel0, lista):
        print(*resultado)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument(
        "--nivel0", action="store_true", help="comprueba las variantes con pocas piezas"
    )
    grupo.add_argument("--lanzar", action="store_true", help="simula los años completos que falten")
    args = parser.parse_args()
    if args.nivel0:
        nivel0()
    elif args.lanzar:
        lanzar()
    elif datos.exists(DESTINO):
        mostrar(datos.load(DESTINO))
    else:
        print(*(c["clave"] for c in casos_base()), sep="\n")


if __name__ == "__main__":
    main()
