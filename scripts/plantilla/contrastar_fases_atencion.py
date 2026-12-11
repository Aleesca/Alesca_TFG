"""Contraste determinista de la atención del catálogo frente a H-RES-01."""

from __future__ import annotations

import argparse
import math
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

import almacen_datos as datos
from catalogar_fases_atencion import ABS_TOL_S, leer_catalogo
from catalogar_fases_atencion import DESTINO as CATALOGO
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.personal_planta import (
    FaseAtencion,
    MotorPersonal,
    fases_reserva,
    pico_reserva,
)

DESTINO = "data/fabricacion/resultados/contraste-fases-atencion.json"
ENTRADAS_VENTANA = 540
CODIGO_CONTRASTE = (
    Path(__file__),
    datos.ROOT / "scripts/plantilla/catalogar_fases_atencion.py",
    datos.ROOT / "scripts/plantilla/dimensionar_cobertura.py",
    Path(det.__file__),
    datos.ROOT / "scripts/simulacion/simulacion_estocastica/personal_planta.py",
)


def adaptar_fases(catalogo, rutas):
    """Concilia el catálogo activo con las suboperaciones del motor determinista."""
    agrupadas = defaultdict(list)
    ajustes = {}
    grupos = {}
    escenario = catalogo["escenario_activo_tap01"]
    preparaciones = {(g["familia"], g["grupo"]): g for g in catalogo["preparaciones"]}
    for op in catalogo["operaciones"]:
        if op["escenario"] not in (None, escenario):
            continue
        sub = op["suboperacion_motor"]
        agrupadas[sub].extend(op["fases"])
        grupos[sub] = op["familia"], op["grupo_preparacion"]
        if op.get("residuo_redondeo_s"):
            ajustes[sub] = op["residuo_redondeo_s"]

    fases = {}
    grupos_comprobados = set()
    for familia, ruta in rutas.items():
        for paso in ruta:
            for sub in paso.suboperaciones:
                tramos = sorted(
                    agrupadas[sub.id],
                    key=lambda f: f.get("orden_en_suboperacion", f["orden"]),
                )
                if not tramos or any(
                    f["piezas_base"] != paso.piezas_ciclo for f in tramos
                ):
                    raise ValueError(f"Base de ciclo incompatible: {sub.id}")
                if any(
                    f["personas_requeridas"] not in (0, 1) or f["solapable"]
                    for f in tramos
                ):
                    raise ValueError(f"Fase incompatible con MotorPersonal: {sub.id}")
                adaptadas = [
                    FaseAtencion(f["duracion_s"], f["manual"], f["nombre"])
                    for f in tramos
                ]
                ajuste = ajustes.get(sub.id, 0.0)
                if ajuste:
                    if sub.id != "TAP-01" or abs(ajuste) > 0.0005:
                        raise ValueError(f"Residuo de redondeo inválido: {sub.id}")
                    indice = max(i for i, f in enumerate(adaptadas) if not f.manual)
                    tramo = adaptadas[indice]
                    adaptadas[indice] = FaseAtencion(
                        tramo.duracion_s + ajuste,
                        False,
                        tramo.fundamento + " (ajuste de precisión del motor)",
                    )
                if not math.isclose(
                    math.fsum(f.duracion_s for f in adaptadas),
                    sub.proceso_s,
                    rel_tol=0,
                    abs_tol=ABS_TOL_S,
                ):
                    raise ValueError(f"Ciclo incompatible: {sub.id}")
                fases[sub.id] = tuple(adaptadas)
                if sub.preparacion_s:
                    clave = grupos[sub.id]
                    grupo = preparaciones[clave]
                    if (
                        clave in grupos_comprobados
                        or clave[0] != familia
                        or grupo["piezas_base"] != sub.lote_preparacion
                        or grupo["preparacion_s_lote"] != sub.preparacion_s
                        or not all(
                            f["manual"] and f["personas_requeridas"] == 1
                            for f in grupo["fases"]
                        )
                    ):
                        raise ValueError(f"Preparación incompatible: {sub.id}")
                    grupos_comprobados.add(clave)
    if grupos_comprobados != preparaciones.keys() or fases.keys() != agrupadas.keys():
        raise ValueError("Catálogo y ruta tienen operaciones o preparaciones distintas")
    return fases


def ejecutar(caso, llegadas, dotacion, fases, *, grupo_por_recurso=None):
    """Simula una dotación y exige el vaciado completo de la ventana de referencia."""
    motor = MotorPersonal(
        caso["rutas"],
        caso["parque"],
        dotacion,
        fases,
        grupo_por_recurso=grupo_por_recurso,
    )
    resultado = motor.correr(llegadas, comprobar=True)
    comprobar_traza(motor.traza_personal)
    if (
        resultado.terminadas != dict.fromkeys(det.FAMILIAS, ENTRADAS_VENTANA)
        or resultado.en_curso
    ):
        raise ValueError("La prueba no completa la ventana de referencia")
    return motor, resultado


def resumir(motor, resultado, dotacion, corte):
    """Calcula salidas, estancias, esperas y ocupación humana para una ejecución."""
    terminadas_corte = dict.fromkeys(det.FAMILIAS, 0)
    espera_pieza = dict.fromkeys(det.FAMILIAS, 0.0)
    sobre_recurso = dict.fromkeys(det.FAMILIAS, 0.0)
    estancia = dict.fromkeys(det.FAMILIAS, 0.0)
    fin_por_familia = dict.fromkeys(det.FAMILIAS, 0.0)
    for clave, ficha in motor.piezas.items():
        familia, _ = clave
        terminadas_corte[familia] += ficha["fin"] <= corte + ABS_TOL_S
        espera_pieza[familia] += motor.espera_personal_pieza_s[clave]
        sobre_recurso[familia] += ficha["sobre_recurso"]
        estancia[familia] += ficha["fin"] - ficha["llegada"]
        fin_por_familia[familia] = max(fin_por_familia[familia], ficha["fin"])
    return {
        "puestos": sum(dotacion.values()),
        "dotacion": dotacion,
        "terminadas": resultado.terminadas,
        "terminadas_al_corte": terminadas_corte,
        "en_curso_final": resultado.en_curso,
        "fin_s": resultado.makespan_s,
        "fin_por_familia_s": fin_por_familia,
        "estancia_media_s_pieza": {
            f: estancia[f] / ENTRADAS_VENTANA for f in det.FAMILIAS
        },
        "espera_personal_por_peticion_total_s": math.fsum(
            motor.espera_personal_s.values()
        ),
        "peticiones_demoradas": sum(
            tramo["inicio_s"] > tramo["solicitud_s"] for tramo in motor.traza_personal
        ),
        "espera_personal_por_peticion_s_recurso": dict(motor.espera_personal_s),
        "espera_personal_media_s_pieza": {
            f: espera_pieza[f] / ENTRADAS_VENTANA for f in det.FAMILIAS
        },
        "sobre_recurso_medio_s_pieza": {
            f: sobre_recurso[f] / ENTRADAS_VENTANA for f in det.FAMILIAS
        },
        "sobre_recurso_sin_espera_personal_medio_s_pieza": {
            f: (sobre_recurso[f] - espera_pieza[f]) / ENTRADAS_VENTANA
            for f in det.FAMILIAS
        },
        "espera_fuera_de_recurso_media_s_pieza": resultado.espera_media_s,
        "formacion_cesta_media_s_pieza": resultado.formacion_media_s,
        "bloqueo_s_recurso": resultado.bloqueo_s,
        "reserva_persona_s_recurso": dict(motor.reserva_personal_s),
        "reserva_total_h_persona": math.fsum(motor.reserva_personal_s.values()) / 3600,
    }


def _reservas_por_recurso(catalogo):
    ciclos = defaultdict(float)
    preparaciones = defaultdict(float)
    for op in catalogo["operaciones"]:
        if op["escenario"] in (None, catalogo["escenario_activo_tap01"]):
            ciclos[op["recurso"]] += math.fsum(
                f["duracion_s"] * f["personas_requeridas"] / op["piezas_base"]
                for f in op["fases"]
                if f["manual"]
            )
    for grupo in catalogo["preparaciones"]:
        preparaciones[grupo["recurso"]] += math.fsum(
            f["duracion_s"] * f["personas_requeridas"] / grupo["piezas_base"]
            for f in grupo["fases"]
            if f["manual"]
        )
    return ciclos, preparaciones


def _cotas_por_recurso(reservas, intervalo, picos):
    ciclos, preparaciones = reservas
    cotas = {}
    for recurso, pico in picos.items():
        ciclo = ciclos.get(recurso, 0.0)
        preparacion = preparaciones.get(recurso, 0.0)
        cotas[recurso] = {
            "reserva_ciclo_s_persona_por_juego": ciclo,
            "reserva_preparacion_s_persona_por_juego": preparacion,
            "cota_ciclo_al_takt": math.ceil(ciclo / intervalo),
            "cota_ciclo_y_preparacion_al_takt": math.ceil(
                (ciclo + preparacion) / intervalo
            ),
            "pico_dedicado_en_ventana": pico,
        }
    return cotas


def _preparar_entradas():
    catalogo = leer_catalogo()
    caso = det.construir_referencia()
    return (
        caso,
        adaptar_fases(catalogo, caso["rutas"]),
        catalogo["escenario_activo_tap01"],
        _reservas_por_recurso(catalogo),
    )


def _clave_contraste(caso, fases, escenario, reservas):
    # El fundamento solo se usa para comprobar que la fase tiene nombre.
    fases_efectivas = {
        sub: [
            (
                fase.duracion_s,
                fase.manual,
                isinstance(fase.fundamento, str) and bool(fase.fundamento.strip()),
            )
            for fase in serie
        ]
        for sub, serie in fases.items()
    }
    return datos.clave_calculo(
        {
            "entradas_por_familia": ENTRADAS_VENTANA,
            "intervalo_s": caso["intervalo_s"],
            "parque": caso["parque"],
            "rutas": {f: [asdict(p) for p in ruta] for f, ruta in caso["rutas"].items()},
            "fases": fases_efectivas,
            "escenario_tap01": escenario,
            "reservas": reservas,
        },
        CODIGO_CONTRASTE,
    )


def calcular():
    """Ejecuta el contraste de dotaciones con las entradas actuales."""
    return _calcular(*_preparar_entradas())


def _calcular(caso, fases, escenario, reservas):
    parque = caso["parque"]
    llegadas = [
        det.Llegadas(f, ENTRADAS_VENTANA, caso["intervalo_s"]) for f in det.FAMILIAS
    ]
    corte = (ENTRADAS_VENTANA - 1) * caso["intervalo_s"]
    reserva, referencia = ejecutar(caso, llegadas, parque, fases_reserva(caso["rutas"]))
    completo, resultado_completo = ejecutar(caso, llegadas, parque, fases)

    if any(completo.espera_personal_s.values()) or any(
        reserva.espera_personal_s.values()
    ):
        raise ValueError(
            "La referencia con cobertura completa presenta espera de personal"
        )
    if any(
        not math.isclose(
            ficha["fin"], completo.piezas[clave]["fin"], rel_tol=0, abs_tol=ABS_TOL_S
        )
        for clave, ficha in reserva.piezas.items()
    ):
        raise ValueError(
            "El catálogo cambia una salida de referencia con cobertura completa"
        )
    for campo in ("proceso_s", "preparacion_s"):
        con_reserva = getattr(referencia, campo)
        con_catalogo = getattr(resultado_completo, campo)
        if any(
            not math.isclose(
                con_reserva[r], con_catalogo[r], rel_tol=0, abs_tol=ABS_TOL_S
            )
            for r in parque
        ):
            raise ValueError(f"El catálogo cambia la contabilidad de {campo}")
    picos = pico_reserva(completo.traza_personal, parque)
    dedicado, resultado_dedicado = ejecutar(caso, llegadas, picos, fases)
    if (
        any(dedicado.espera_personal_s.values())
        or resultado_dedicado.intervalos != resultado_completo.intervalos
    ):
        raise ValueError(
            "Los picos por recurso no reproducen los intervalos de atención"
        )
    casos = {
        "H-RES-01": resumir(reserva, referencia, parque, corte),
        "fases_grupos_dedicados": resumir(dedicado, resultado_dedicado, picos, corte),
    }
    grupo_por_recurso = {"recepcion": "recepcion_comun"}
    for familia, ruta in caso["rutas"].items():
        for paso in ruta:
            if (
                paso.recurso != "recepcion"
                and grupo_por_recurso.setdefault(paso.recurso, familia) != familia
            ):
                raise ValueError(
                    f"Recurso compartido sin grupo de atención explícito: {paso.recurso}"
                )
    picos_polivalentes = pico_reserva(
        (
            dict(fila, recurso=grupo_por_recurso[fila["recurso"]])
            for fila in completo.traza_personal
        ),
        tuple(dict.fromkeys(grupo_por_recurso.values())),
    )
    polivalente, resultado_polivalente = ejecutar(
        caso,
        llegadas,
        picos_polivalentes,
        fases,
        grupo_por_recurso=grupo_por_recurso,
    )
    if (
        any(polivalente.espera_personal_s.values())
        or resultado_polivalente.intervalos != resultado_completo.intervalos
    ):
        raise ValueError("La polivalencia no reproduce los intervalos de atención")
    casos["sensibilidad_polivalencia_por_familia"] = {
        **resumir(polivalente, resultado_polivalente, picos_polivalentes, corte),
        "grupo_por_recurso": grupo_por_recurso,
        "habilitacion": "Todos los puestos de la propia familia, con desplazamiento nulo. Recepción común de culata y tapa con grupo independiente.",
    }
    reducido = dict(picos, centro_culata=picos["centro_culata"] - 1)
    espera, resultado_espera = ejecutar(caso, llegadas, reducido, fases)
    casos["sensibilidad_una_persona_menos_en_centro_culata"] = resumir(
        espera,
        resultado_espera,
        reducido,
        corte,
    )
    return {
        "estado": "contraste_determinista_de_estudio",
        "entradas_por_familia": ENTRADAS_VENTANA,
        "intervalo_s": caso["intervalo_s"],
        "corte_ultima_entrada_s": corte,
        "escenario_tap01": escenario,
        "criterio": "Los picos dedicados reproducen los intervalos del catálogo sin espera en esta ventana.",
        "escenarios": casos,
        "cotas_por_recurso": _cotas_por_recurso(reservas, caso["intervalo_s"], picos),
        "fuentes_sha256": {
            p: datos.digest(p)
            for p in (
                CATALOGO,
                "scripts/plantilla/contrastar_fases_atencion.py",
                "scripts/simulacion/simulacion_estocastica/personal_planta.py",
                "scripts/simulacion/simulacion_determinista/simulacion_determinista.py",
            )
        },
    }


def main():
    """Publica el contraste determinista y muestra las esperas por perfil."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--forzar", action="store_true", help="ejecuta aunque coincidan las entradas"
    )
    args = parser.parse_args()
    revision = datos.revision_almacen()
    entradas = _preparar_entradas()
    clave = _clave_contraste(*entradas)
    contraste = None if args.forzar else datos.cargar_calculo(DESTINO, clave)
    if contraste is None:
        contraste = _calcular(*entradas)
        if clave != _clave_contraste(*entradas):
            raise RuntimeError("El modelo cambió durante el contraste")

        def revisar():
            if clave == _clave_contraste(*_preparar_entradas()):
                return contraste
            return None

        contraste = datos.guardar_calculo(
            DESTINO, contraste, clave, revision=revision, revisar=revisar
        )
    else:
        print("Contraste reutilizado desde SQLite.")
    for nombre, escenario in contraste["escenarios"].items():
        print(
            nombre,
            escenario["puestos"],
            escenario["fin_s"],
            escenario["espera_personal_por_peticion_total_s"],
        )


if __name__ == "__main__":
    main()
