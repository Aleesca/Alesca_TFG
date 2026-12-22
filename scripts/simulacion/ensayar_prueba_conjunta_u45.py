"""Prueba conjunta de U-45: tres repartos de cigüeñal y cuatro emergencias, 22 años simulados.

Cada año combina recorridos enteros, bajas del 7,71 %, preventivo que para la máquina y retrabajo
del 2 % en las tres puertas, con un torno ``OP-20`` produciendo. Los repartos se nombran como
personas en ``OP-20/60/110`` + ``OP-30–50/100``.

    ... ensayar_prueba_conjunta_u45.py            # lista los 18 casos y la evaluación guardada
    ... ensayar_prueba_conjunta_u45.py --nivel0   # recorre todas las variantes con pocas piezas, sin guardar
    ... ensayar_prueba_conjunta_u45.py --lanzar   # 18 años, elección y 4 emergencias; reanuda los que falten
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import almacen_datos as datos
import comprobar_reposicion_u45 as reposicion
import cuadrante_anual_u45 as cuadrante
import dimensionar_ajuste_minimo_u45 as ajuste
import ensayar_fase2_huecos_u45 as fase2
import ensayar_fiabilidad_plazo_cobertura_continua_u45 as fiab
import ensayar_personal_ciguenal_u45 as personal
import piloto_integrado_u45 as piloto
import programacion_turnos_u45 as prog
import reparto_u45 as diseno
import validar_plazo_cobertura_continua_u45 as continua
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/prueba-conjunta-u45.json"
SEMILLAS = (20263019, 20263021, 20263041)
DISPONIBILIDADES = (0.996, 0.98)
EXIGENTE = min(DISPONIBILIDADES)
# Cota anual de las paradas de fin de semana y festivos (``evaluar_parada_semanal_u45``).
COTA_SEMANAL_H = 20.9
# Zonas que ceden una persona en cada reparto, en el orden en que se prefieren los repartos.
CEDENTES = {(3, 3): personal.ZONAS, (4, 2): prog.CEDENTES_CIG, (4, 3): personal.ZONAS}
COMUNES = (
    {"ensayo": "recorridos", "alcance": "planta"},
    {"ensayo": "preventivo"},
    {"ensayo": "retrabajo", "tasa": 0.02},
)
CORTES_PREFORMAS = reposicion.CORTES_PEOR[-1]  # Dos de 48 h sin camiones: 25 h de admisión cada uno.
AVERIA_TAP03_H = 48
CORTE_ELECTRICO_H = 1
EMERGENCIAS = ("TAP03_48h_con_CUL03", "OP20_cambio_8h", "preformas_2x48h", "corte_electrico_1h")


class MotorCorteElectrico(reposicion.MotorConCola):
    """Las paradas pedidas en ``corte_electrico = (inicio_s, duracion_s)`` acaban a la vez y sin técnico."""

    def __init__(self, *args, corte_electrico, **kwargs):
        super().__init__(*args, **kwargs)
        self.corte_electrico = corte_electrico

    def _pedir_mantenimiento(self, nombre, indice):
        inicio, duracion = self.corte_electrico
        parada = self._parada_activa.get((nombre, indice))
        if parada is None or parada[2] or parada[0] != inicio:
            super()._pedir_mantenimiento(nombre, indice)
            return
        unidad = self.recursos[nombre].parque[indice]
        unidad.espera_desde = self.ahora
        unidad.mant_asignado = unidad.mant_especialidad = None
        # Una unidad bloqueada o en reparación puede llegar aquí con el corte ya terminado.
        unidad.reparacion_prevista = max(0.0, inicio + duracion - self.ahora)
        self._iniciar_reparacion(nombre, indice)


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
        for z in CEDENTES
        for a in DISPONIBILIDADES
        for s in SEMILLAS
    ]


def casos_emergencia(zonas, semilla) -> list[dict]:
    """Los cuatro años de emergencia sobre un reparto y una semilla, al 98 %."""
    return [
        {
            "ensayo": "emergencia",
            "clave": f"{e}_{personal.nombre(zonas)}_s{semilla}",
            "zonas": list(zonas),
            "a_t": EXIGENTE,
            "semilla": semilla,
            "emergencia": e,
        }
        for e in EMERGENCIAS
    ]


def ensayo_ausencias(zonas) -> dict:
    """Capacidad con bajas del reparto, según las personas que quedan en cada zona.

    Si esa dotación no se ha ensayado se usa el mayor caudal ensayado con menos personas.
    """
    ensayados = {
        tuple(fila["caso"]["zonas"][g] for g in diseno.GRUPOS_CIG): fila["caudal_pz_h"]["CIG"]["minimo"]
        for bloque in ("matriz", "bajas")
        for fila in datos.load(personal.DESTINO, pointer=f"/caudales/{bloque}").values()
        if fila["caso"]["tornos"] == 1
    }
    dotacion = {**diseno.DOTACION, **dict(zip(personal.ZONAS, zonas, strict=True))}
    bajas = {}
    for b in personal.bajas_ensayadas(zonas):
        quedan = tuple(dotacion[g] - b.get(g, 0) for g in diseno.GRUPOS_CIG)
        minimo = ensayados.get(quedan) or max(
            v for k, v in ensayados.items() if all(x <= y for x, y in zip(k, quedan, strict=True))
        )
        bajas[personal.clave_baja(zonas, b)] = {"caudal_pz_h": {"CIG": {"minimo": minimo}}}
    return personal.ensayo_ausencias(zonas, bajas)


def bajas_turnos(zonas, semilla) -> list[dict]:
    """Bajas por turno con el cuadrante, la nómina y las cesiones por competencia del reparto."""
    calendario = prog.construir_calendario_anual_2025()
    escenarios, _ = cuadrante._calcular_escenarios(
        datos.load(cuadrante.COSTES_LABORAL), datos.load(cuadrante.VALIDACION_SUP08)
    )
    caso = escenarios[plazo.ESCENARIO]
    rol = caso["roles"]["ciguenal"]
    with personal.reparto(zonas):
        caso["roles"]["ciguenal"] = cuadrante.nomina_rol(
            sum(diseno.DOTACION[g] for g in diseno.GRUPOS_CIG),
            rol["horas_relevo_presencial"],
            rol["horas_puesto_abierto"] / rol["puestos_turno"],
            rol["horas_contratadas"] / rol["personas_nomina"],
            caso["ausencia"],
        )
        generar = prog._preparar_generador(
            cuadrante._nominativo(caso, calendario),
            calendario,
            ensayo_ausencias(zonas),
            cedentes=CEDENTES[zonas],
            exigir_termica=True,
        )
        return list(generar(caso["ausencia"], random.Random(semilla)))


def paradas_emergencia(emergencia, parque) -> dict:
    """Paradas de máquina de una emergencia, en el formato de opciones del motor."""
    if emergencia == "TAP03_48h_con_CUL03":
        # Producción que se pierde con el lavado en CUL-03, como parada seguida de la lavadora.
        perdidas = reposicion.horas_perdidas(AVERIA_TAP03_H, reposicion.lavado_tapa_en_cul03())
        averia = {"maquina": "TAP03", "instante": "mitad", "duracion_h": perdidas}
    elif emergencia == "OP20_cambio_8h":
        cambio = next(c for c in fase2.CASOS_OP20_RES if c["nombre"] == "cambio_8h")
        averia = {"maquina": "OP20", **cambio}
    elif emergencia == "corte_electrico_1h":
        pausa = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"]
        inicio = piloto._aplicar_pausa(fase2.INSTANTES_H["mitad"] * 3600.0, pausa)
        duracion = CORTE_ELECTRICO_H * 3600.0
        return {
            "corte_electrico": (inicio, duracion),
            "paradas_fijadas": tuple((r, i, inicio, duracion) for r, n in parque.items() for i in range(n)),
        }
    else:
        return {"paradas_fijadas": ()}
    return fase2.opciones_caso({"ensayo": "averia", **averia}, parque)


def simular(caso: dict, **tarea) -> dict:
    """Un año con todas las condiciones a la vez y, si la hay, su emergencia."""
    zonas, emergencia = tuple(caso["zonas"]), caso.get("emergencia")
    parque = piloto._entradas()[1]
    opciones = {"bajas_turnos": bajas_turnos(zonas, caso["semilla"])}
    for comun in COMUNES:
        opciones |= fase2.opciones_caso({**comun, "semilla": caso["semilla"]}, parque)
    if emergencia:
        propias = paradas_emergencia(emergencia, parque)
        propias["paradas_fijadas"] += opciones["paradas_fijadas"]
        opciones |= propias
    cortes = tuple(
        (j * 24 * 3600.0, h * 3600.0) for j, h in (CORTES_PREFORMAS if emergencia == "preformas_2x48h" else ())
    )
    suministro = dict.fromkeys(piloto.det.FAMILIAS, reposicion._con_desplazamiento(cortes)) if cortes else None
    correr, captura = piloto._correr, {}

    def espiar(entradas, *args, **kwargs):
        resultado = correr(entradas, *args, interrupcion_suministro=suministro, **kwargs)
        captura.update(
            resumen=resultado[0], fines=resultado[1], takt=entradas[2], pausa=kwargs["pausa_calendario"]
        )
        return resultado

    motor = MotorCorteElectrico if "corte_electrico" in opciones else reposicion.MotorConCola
    with personal.reparto(zonas), patch.object(piloto, "_correr", espiar):
        fila = fase2.simular_caso(caso, opciones, motor, a_t=caso["a_t"], **tarea)
    if fila.get("colapso_agosto"):
        return fila
    # Cuenta el retraso de cada pieza desde su admisión real, también tras un corte de preformas.
    margenes = reposicion.margen_criterio(
        captura["fines"], captura["takt"], captura["pausa"], fila["vaciado_agosto_h"], cortes
    )
    fila["margen_por_familia_h"] = margenes
    fila["margen_h"] = min(margenes.values())
    fila["cumple"] = fila["margen_h"] >= 0 and not any(fila["deficit_liberadas"].values())
    esperas = captura["resumen"]["mantenimiento_detalle"]["espera_personal_por_recurso_h"]
    fila["espera_personal_ciguenal_h"] = {r: esperas.get(r, 0.0) for r in diseno.ZONA_POR_RECURSO}
    return fila


def acepta(fila) -> bool:
    """Cupos liberados, preformas dentro de ALM-ENT y margen por encima de las paradas semanales."""
    return (
        fila["margen_h"] is not None
        and not any(fila["deficit_liberadas"].values())
        and fila["cabe_almacen"]
        and fila["margen_h"] > COTA_SEMANAL_H
    )


def elegir(filas) -> dict:
    """Aplica la regla de personal a los 18 años.

    Sin ningún reparto aceptado, ``para_emergencias`` es el de mayor margen mínimo al 98 %.
    """

    def margen(fila):
        return float("-inf") if fila["margen_h"] is None else fila["margen_h"]

    grupos = {z: [f for f in filas if tuple(f["caso"]["zonas"]) == z] for z in CEDENTES}
    exigentes = {z: [f for f in g if f["caso"]["a_t"] == EXIGENTE] for z, g in grupos.items()}
    aceptados = {z: all(map(acepta, g)) for z, g in grupos.items()}
    elegido = next((z for z, si in aceptados.items() if si), None)
    usado = elegido or max(exigentes, key=lambda z: min(map(margen, exigentes[z])))
    return {
        "aceptados": {personal.nombre(z): si for z, si in aceptados.items()},
        "elegido": elegido and personal.nombre(elegido),
        "para_emergencias": list(usado),
        "semilla_critica": min(exigentes[usado], key=margen)["caso"]["semilla"],
    }


def huella() -> str:
    """SHA-256 de la campaña y de los parámetros propios de la prueba conjunta."""
    configuracion = {
        "fase2": fase2.huella_fase2(),
        "personal": datos.load(personal.DESTINO, pointer="/caudales"),
        "cedentes": {personal.nombre(z): c for z, c in CEDENTES.items()},
        "comunes": COMUNES,
        "emergencias": [EMERGENCIAS, CORTES_PREFORMAS, AVERIA_TAP03_H, CORTE_ELECTRICO_H],
        "lavado_tapa_en_cul03": reposicion.lavado_tapa_en_cul03(),
    }
    return hashlib.sha256(json.dumps(configuracion, sort_keys=True).encode("utf-8")).hexdigest()


def evaluar() -> dict:
    """Añade a los casos guardados el espacio de ALM-ENT y el margen restante, y elige el reparto."""
    registro = datos.load(DESTINO)
    niveles, huecos, _ = reposicion.niveles_y_huecos(continua.DESTINO)
    descargas = None
    for fila in registro["casos"].values():
        if fila["margen_h"] is None or "cabe_almacen" in fila:
            continue
        descargas = descargas or reposicion.retrasos_descarga()
        extremos = reposicion.extremos_conjuntos(
            descargas, niveles, reposicion.leer_colas(fila), reposicion.AVISO_H
        )
        fila["alm_ent"] = {"huecos_para_preformas": huecos, **extremos}
        fila["cabe_almacen"] = extremos["ocupados_max_conjunto"] <= huecos
        fila["margen_sobre_cota_semanal_h"] = fila["margen_h"] - COTA_SEMANAL_H
    registro["cota_semanal_h"] = COTA_SEMANAL_H
    registro["eleccion"] = elegir([registro["casos"][c["clave"]] for c in casos_base()])
    datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
    return registro


def mostrar(registro) -> None:
    for clave, f in registro["casos"].items():
        if f["margen_h"] is None:
            print(f"{clave}: colapso en agosto")
            continue
        print(
            f"{clave}: margen {f['margen_h']:.2f} h, sobre la cota {f['margen_sobre_cota_semanal_h']:+.2f} h, "
            f"sin liberar {sum(f['deficit_liberadas'].values())}, cola {f['espera_alm_ent_max_por_familia']}, "
            f"ALM-ENT {f['alm_ent']['ocupados_max_conjunto']}/{f['alm_ent']['huecos_para_preformas']}, "
            f"acepta {acepta(f)}"
        )
    print(registro["eleccion"])


def lanzar() -> None:
    """Simula lo que falte de los 18 años, elige el reparto y simula sus cuatro emergencias."""
    firma = huella()
    fase2.ejecutar(casos_base(), DESTINO, simular, firma)
    eleccion = evaluar()["eleccion"]
    emergencias = casos_emergencia(tuple(eleccion["para_emergencias"]), eleccion["semilla_critica"])
    fase2.ejecutar(emergencias, DESTINO, simular, firma)
    mostrar(evaluar())


def _nivel0(caso):
    fila = simular(caso, nivel0=True)
    return caso["clave"], fila["deficit_liberadas"], fila["paradas_fijadas"]


def nivel0() -> None:
    """Un caso de cada reparto y de cada emergencia con 1.800 piezas por familia, sin guardar nada."""
    lista = [c for c in casos_base() if c["semilla"] == SEMILLAS[0] and c["a_t"] == EXIGENTE]
    lista += casos_emergencia((3, 3), SEMILLAS[0])
    personal._fijar_nucleos()
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX, initializer=fiab._init_worker) as pool:
        for resultado in pool.map(_nivel0, lista):
            print(*resultado, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--nivel0", action="store_true", help="comprueba las variantes con pocas piezas")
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
