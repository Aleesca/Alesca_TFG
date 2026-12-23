"""Contraste estocástico de perfiles candidatos de personal (540 y 18.000 entradas)."""

from __future__ import annotations

import argparse
import math
import statistics
import time
from dataclasses import asdict
from pathlib import Path

import almacen_datos as datos
from catalogar_fases_atencion import ABS_TOL_S, leer_catalogo
from contrastar_disponibilidad_estocastica import (
    CALIDAD_ETA,
    CV_PROCESO_BASE,
    ESCENARIOS_DISPONIBILIDAD,
    MANTENEDORES,
    TAKT_NOMINAL_ENTRADAS_S,
    _politica_u45_disponibilidad,
    correr_replicas_largas,
    parques_comerciales_dedicados,
    programa_largo,
    rutas_comerciales_dedicadas,
)
from contrastar_fases_atencion import DESTINO as CONTRASTE_DET
from contrastar_fases_atencion import (
    adaptar_fases,
    nombre_polivalente,
)
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    FRACCION_PRECISION,
    PIEZAS_POR_FAMILIA,
    PILOTO,
    SEMILLA,
    PerfilPersonal,
    correr_perfiles,
    flujos_por_familia,
    llegadas_de,
    tiempo_flujo_medio,
    utilizacion,
    wip_por_familia,
)
from simulacion_estocastica.escenarios import (
    LIMITE_EVENTOS_DEFECTO,
    MAX_EVENTOS,
    MAX_FALLOS_CAMPANA_LARGA,
    MAX_REPLICAS,
)
from simulacion_estocastica.personal_planta import fases_reserva
from simulacion_estocastica.resultados import (
    estimar,
    fines_de,
    proporcion,
    recuperacion,
)
from simulacion_estocastica.ventanas import (
    BLOQUE_INTERVALOS,
    CICLO_PREPARACION,
    CORTE_CONTINUIDAD,
    PIEZAS_CAMPANA_LARGA,
    agregar_replicas_ventanas,
)

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-personal-estocastico.json"
DESTINO_LARGO = "data/fabricacion/resultados/contraste-personal-estocastico-largo.json"

CELDAS_CUL01 = ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES")


def construir_perfiles(
    rutas, parque, catalogo, contraste_det, *, comercial=False
) -> tuple[PerfilPersonal, ...]:
    """Construye los cuatro perfiles candidatos; ``comercial`` los adapta a U-45-COM."""
    fases_catalogo = adaptar_fases(catalogo, rutas)
    dedicado = contraste_det["escenarios"]["fases_grupos_dedicados"]
    polivalente = contraste_det["escenarios"]["sensibilidad_polivalencia_por_familia"]
    if sum(parque.values()) != 116:
        raise ValueError("H-RES-01 debe sumar 116 puestos")
    if sum(dedicado["dotacion"].values()) != 86:
        raise ValueError("dedicado_86 debe sumar 86 puestos")
    puestos_polivalente = sum(polivalente["dotacion"].values())
    grupos_dedicado = None
    grupos_polivalente = dict(polivalente["grupo_por_recurso"])
    if comercial:
        # Las tres celdas dedicadas de CUL-01 comparten la gente del centro agregado.
        grupos_dedicado = {
            recurso: "centro_culata" if recurso in CELDAS_CUL01 else recurso
            for recurso in parque
        }
        grupos_polivalente.pop("centro_culata", None)
        grupos_polivalente.update(dict.fromkeys(CELDAS_CUL01, "CUL"))
    u45, u45_com = ("_U45_COM", " en U-45-COM") if comercial else ("", "")
    return (
        PerfilPersonal(
            nombre="ilimitado",
            puestos=None,
            dotacion=None,
            fases=None,
            regla_fases="sin_restriccion_personal",
        ),
        PerfilPersonal(
            nombre="H-RES-01",
            puestos=116,
            dotacion=dict(parque),
            fases=fases_reserva(rutas),
            regla_fases=f"H-RES-01: reserva de ciclo completo y preparacion{u45_com}",
        ),
        PerfilPersonal(
            nombre="dedicado_86",
            puestos=86,
            dotacion=dict(dedicado["dotacion"]),
            fases=fases_catalogo,
            grupo_por_recurso=grupos_dedicado,
            regla_fases=f"catalogo_fases_grupos_dedicados{u45}",
        ),
        PerfilPersonal(
            nombre=nombre_polivalente(puestos_polivalente),
            puestos=puestos_polivalente,
            dotacion=dict(polivalente["dotacion"]),
            fases=fases_catalogo,
            grupo_por_recurso=grupos_polivalente,
            regla_fases=(
                f"catalogo_fases_polivalencia_intrafamilia{u45}_desplazamiento_nulo"
            ),
        ),
    )


def _definicion(perfil: PerfilPersonal) -> dict:
    """Parte publicable de un perfil; las fases se identifican por su regla."""
    return {
        "puestos": perfil.puestos,
        "dotacion": perfil.dotacion,
        "grupo_por_recurso": perfil.grupo_por_recurso,
        "regla_fases": perfil.regla_fases,
    }


def _estimar(valores) -> dict:
    """Media, desviación e intervalo entre réplicas en forma serializable."""
    return asdict(estimar(list(valores)))


def _exigir_iguales(etiqueta: str, valores: dict, referencia: dict, tolerancia=1e-5):
    """Exige que cada valor coincida con la referencia dentro de la tolerancia absoluta."""
    for clave, valor in valores.items():
        if not math.isclose(valor, referencia[clave], rel_tol=0.0, abs_tol=tolerancia):
            raise ValueError(f"{etiqueta} ({clave}): {valor} != {referencia[clave]}")


def _diferencias_pareadas_vs_ilimitado(
    res_perfil: list[dict], res_ilim: list[dict]
) -> dict:
    """Calcula diferencias CRN emparejadas por réplica frente a ``ilimitado``."""
    pares = list(zip(res_perfil, res_ilim, strict=True))

    def ciclo2(campo):
        return {
            fam: _estimar(
                rp["segundo_ciclo_9000_18000"]["por_familia"][fam][campo]
                - ri["segundo_ciclo_9000_18000"]["por_familia"][fam][campo]
                for rp, ri in pares
            )
            for fam in det.FAMILIAS
        }

    return {
        "duracion_total_campana_s": _estimar(
            rp["vaciado"]["duracion_total_campana_s"]
            - ri["vaciado"]["duracion_total_campana_s"]
            for rp, ri in pares
        ),
        "ciclo2_caudal_pzh": ciclo2("caudal_medio_pzh"),
        "ciclo2_estancia_cohorte_media_s": ciclo2("estancia_cohorte_media_s"),
    }


def calcular_largo(
    semilla: int = SEMILLA,
    piezas_por_familia: int = PIEZAS_CAMPANA_LARGA,
    replicas: int = 12,
    *,
    procesos: int = 1,
) -> dict:
    """Evalúa los perfiles continuos sobre U-45-COM en 18.000 entradas por familia."""
    caso = det.construir_referencia()
    rutas_com = rutas_comerciales_dedicadas(caso)
    parque_u45 = parques_comerciales_dedicados(caso)["U45_COM"]
    perfiles = construir_perfiles(
        rutas_com,
        parque_u45,
        leer_catalogo(),
        datos.load(ROOT / CONTRASTE_DET),
        comercial=True,
    )
    por_nombre = {perfil.nombre: perfil for perfil in perfiles}
    sin_hres = [perfil for perfil in perfiles if perfil.nombre != "H-RES-01"]
    llegadas, cortes_idx, cortes_s = programa_largo(piezas_por_familia)

    escenarios_out = {}
    coste_activacion = {}
    verif_hres = {}
    for esc in ESCENARIOS_DISPONIBILIDAD:
        esc_id = esc["id"]
        if esc_id not in ("R0_nominal", "A996_base", "A980_ZF"):
            continue
        es_r0 = esc_id == "R0_nominal"

        def correr(perfil, n, es_r0=es_r0, esc=esc):
            return correr_replicas_largas(
                rutas_com,
                parque_u45,
                llegadas,
                _politica_u45_disponibilidad(parque_u45, esc),
                semilla,
                range(n),
                procesos=procesos,
                medir_memoria=es_r0,
                cortes_s=cortes_s,
                limite_eventos=MAX_EVENTOS,
                registrar_traza=False,
                dotacion=perfil.dotacion,
                fases=perfil.fases,
                grupo_por_recurso=perfil.grupo_por_recurso,
            )

        n_rep = 1 if es_r0 else replicas
        res_por_perfil: dict[str, list[dict]] = {}
        tiempos_esc: dict[str, float] = {}
        for perfil in perfiles if es_r0 else sin_hres:
            t_p0 = time.perf_counter()
            res_por_perfil[perfil.nombre] = correr(perfil, n_rep)
            tiempos_esc[perfil.nombre] = time.perf_counter() - t_p0
        ilim_res = res_por_perfil["ilimitado"]

        # H-RES-01 debe coincidir con ilimitado en R0 y en la réplica 0 de A996_base.
        if es_r0:
            _verificar_equivalencia_hres(ilim_res[0], res_por_perfil["H-RES-01"][0], esc_id)
            verif_hres[esc_id] = {
                "equivalente_a_ilimitado": True,
                "espera_personal_s": 0.0,
                "replicas_comprobadas": 1,
            }
            eventos = res_por_perfil["dedicado_86"][0]["telemetria"]["eventos_procesados"]
            if eventos <= LIMITE_EVENTOS_DEFECTO:
                raise RuntimeError(
                    "Se esperaba que dedicado_86 superase 2.000.000 de eventos en 18.000 entradas"
                )
        elif esc_id == "A996_base":
            (hres,) = correr(por_nombre["H-RES-01"], 1)
            _verificar_equivalencia_hres(ilim_res[0], hres, f"{esc_id}[0]")
            verif_hres[esc_id] = {
                "equivalente_a_ilimitado": True,
                "espera_personal_s": hres["ventana_completa_0_18000"][
                    "espera_personal_total_s"
                ],
                "replicas_comprobadas": 1,
                "eventos_procesados_rep0": hres["telemetria"]["eventos_procesados"],
            }

        def pared_media(resumenes):
            return statistics.fmean(r["coste_computo"]["tiempo_wall_s"] for r in resumenes)

        escenarios_out[esc_id] = {}
        coste_activacion[esc_id] = {}
        ilim_ev_medio = statistics.fmean(
            r["telemetria"]["eventos_procesados"] for r in ilim_res
        )
        for nombre, resumenes in res_por_perfil.items():
            puestos = por_nombre[nombre].puestos
            agg = agregar_replicas_ventanas(resumenes)
            ciclo2 = agg["segundo_ciclo_9000_18000"]
            carga = None
            if puestos is not None:
                reserva_h = ciclo2["reserva_personal_total_h_persona"]["media"]
                carga = round(reserva_h / (puestos * (ciclo2["duracion_s"] / 3600.0)), 6)
            pico_mb = resumenes[0]["coste_computo"]["memoria_pico_mb"]
            ev_medio = agg["telemetria"]["eventos_procesados_media"]
            coste = {
                "tiempo_total_escenario_s": round(tiempos_esc[nombre], 3),
                "tiempo_replica_media_s": round(pared_media(resumenes), 3),
                "memoria_pico_replica0_mb": (
                    round(pico_mb, 2) if pico_mb is not None else None
                ),
                "eventos_procesados_max": agg["telemetria"]["eventos_procesados_max"],
                "eventos_procesados_media": round(ev_medio, 1),
                "ratio_tiempo_replica_vs_ilimitado": round(
                    pared_media(resumenes) / pared_media(ilim_res), 3
                ),
                "ratio_eventos_vs_ilimitado": round(ev_medio / ilim_ev_medio, 3),
            }
            agg["puestos"] = puestos
            agg["regla_fases"] = por_nombre[nombre].regla_fases
            agg["carga_operarios_ciclo2"] = carga
            agg["coste_computo"] = coste
            if nombre != "ilimitado" and n_rep >= 2:
                agg["diferencias_pareadas_vs_ilimitado"] = (
                    _diferencias_pareadas_vs_ilimitado(resumenes, ilim_res)
                )
            escenarios_out[esc_id][nombre] = agg
            coste_activacion[esc_id][nombre] = coste

    return {
        "estado": "contraste_estocastico_personal_campana_larga_18000",
        "alcance": (
            "Campaña Monte Carlo continua de 18.000 entradas por familia (54.000 totales, "
            "334,54 h de llegadas sobre reloj continuo de apertura) sobre U-45-COM con "
            "perfiles de cobertura continua (ilimitado, H-RES-01, dedicado_86 y polivalente), "
            "3 mantenedores y LeyFallo operativa (R0_nominal, A996_base y A980_ZF). "
            "Sin relevos ni desplazamientos en polivalencia."
        ),
        "parque_nombre": "U45_COM",
        "total_puestos": sum(parque_u45.values()),
        "parque": parque_u45,
        "programa": {
            "piezas_por_familia": piezas_por_familia,
            "piezas_totales": piezas_por_familia * len(det.FAMILIAS),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "bloque_intervalos": BLOQUE_INTERVALOS,
            "corte_llenado_continuidad": CORTE_CONTINUIDAD,
            "corte_inicio_ciclo2": CICLO_PREPARACION,
            "cortes_intervalos": cortes_idx,
            "semilla": semilla,
            "piloto_n": PILOTO,
            "replicas_estocasticas": replicas,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "max_fallos_por_unidad": MAX_FALLOS_CAMPANA_LARGA,
            "limite_eventos_defecto_previo": LIMITE_EVENTOS_DEFECTO,
            "limite_eventos_campana_larga_personal": MAX_EVENTOS,
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
        },
        "perfiles_definicion": {p.nombre: _definicion(p) for p in perfiles},
        "verificacion_h_res_01_vs_ilimitado": verif_hres,
        "comparativa_coste_activacion_personal": {
            "motivo_ampliacion_limite_eventos": (
                f"El tope por defecto de {LIMITE_EVENTOS_DEFECTO:,} eventos basta para la "
                "campaña larga sin personal (<= 458.772 eventos/réplica), pero al activar fases "
                "de atención de personal en 18.000 entradas se superan los 2.000.000 de eventos "
                f"(dedicado_86 alcanza {coste_activacion['R0_nominal']['dedicado_86']['eventos_procesados_max']:,} "
                f"en R0), por lo que se amplía MAX_EVENTOS a {MAX_EVENTOS:,} mediante parámetro explícito."
            ),
            "por_escenario": coste_activacion,
        },
        "escenarios": escenarios_out,
        "casos_limitados_a_540_entradas": [
            "data/fabricacion/resultados/contraste-personal-estocastico.json (S1 cv=0,10, S2 cv=0,30 y fallo explícito S3 sobre parque agregado)",
            "scripts/simulacion/simulacion_estocastica/campana.py (correr(): ventana de referencia 540 entradas con S1, S2 y S3)",
            "data/fabricacion/resultados/contraste-disponibilidad-estocastica.json (ensayos_parada_puntual y matriz histórica de parques)",
        ],
        "antecedente_campana_corta": DESTINO,
    }


def _verificar_equivalencia_hres(r_ilim: dict, r_hres: dict, etiqueta: str) -> None:
    """Verifica que ``H-RES-01`` coincide con ``ilimitado`` en duración, estancia y espera."""

    def magnitudes(resumen):
        familias = resumen["segundo_ciclo_9000_18000"]["por_familia"]
        return {
            "duración": resumen["vaciado"]["duracion_total_campana_s"],
            "espera de personal": resumen["ventana_completa_0_18000"][
                "espera_personal_total_s"
            ],
            **{f: familias[f]["estancia_cohorte_media_s"] for f in det.FAMILIAS},
        }

    _exigir_iguales(
        f"H-RES-01 diverge de ilimitado en {etiqueta}",
        magnitudes(r_hres),
        magnitudes(r_ilim),
        tolerancia=1e-6,
    )


def _medias_por_pieza(resultado, campo: str) -> dict[str, float]:
    """Media por pieza y familia de ``espera_personal_pieza_s`` o ``averia_pieza_s``."""
    por_pieza = getattr(resultado, campo)
    totales = dict.fromkeys(det.FAMILIAS, 0.0)
    for clave in resultado.base.intervalos:
        totales[clave[0]] += por_pieza.get(clave, 0.0)
    return {familia: total / PIEZAS_POR_FAMILIA for familia, total in totales.items()}


def _componentes(resultado) -> dict[str, dict[str, float]]:
    """Sumandos por familia de la estancia media, con su clave publicada."""
    return {
        "sobre_recurso_medio_s_pieza": dict(resultado.sobre_recurso_s),
        "espera_personal_media_s_pieza": _medias_por_pieza(
            resultado, "espera_personal_pieza_s"
        ),
        "averia_media_s_pieza": _medias_por_pieza(resultado, "averia_pieza_s"),
        "espera_fuera_de_recurso_media_s_pieza": dict(resultado.base.espera_media_s),
    }


def _validar_campana(
    campana: dict, caso: dict, catalogo: dict, contraste_det: dict
) -> None:
    """Valida conservación, trazas, equivalencia R0, H-RES-01 == ilimitado e identidad."""
    intervalo_s = caso["intervalo_s"]
    esperadas = dict.fromkeys(det.FAMILIAS, PIEZAS_POR_FAMILIA)
    if contraste_det["escenario_tap01"] != catalogo["escenario_activo_tap01"]:
        raise ValueError("El escenario TAP-01 del contraste determinista no coincide")

    referencia = det.simular(
        caso["rutas"], caso["parque"], llegadas_de(caso), comprobar=True
    )
    _exigir_iguales(
        "El fin determinista de referencia no concilia con contraste",
        {"fin_s": referencia.makespan_s},
        contraste_det["escenarios"]["H-RES-01"],
    )
    estancia_det = {
        familia: tiempo_flujo_medio(
            fines_de(referencia.intervalos, familia), intervalo_s, PIEZAS_POR_FAMILIA
        )
        for familia in det.FAMILIAS
    }

    def corridas(nombre):
        """Recorre ``(etiqueta, índice, réplica)`` de los cuatro escenarios del perfil."""
        for escenario, replicas in campana["resultados"][nombre].items():
            if escenario in ("R0", "S3"):
                replicas = [replicas]
            for indice, replica in enumerate(replicas):
                yield f"{nombre}/{escenario}[{indice}]", indice, replica

    def magnitudes(replica):
        return {
            "makespan": replica.base.makespan_s,
            **flujos_por_familia(replica, intervalo_s),
        }

    for perfil in campana["perfiles"]:
        for etiqueta, indice, replica in corridas(perfil.nombre):
            if replica.base.terminadas != esperadas or replica.base.en_curso != 0:
                raise ValueError(f"Conservación incumplida en {etiqueta}")
            if indice == 0 and perfil.dotacion is not None:
                if not replica.traza_personal:
                    raise ValueError(f"Traza vacía en {etiqueta}")
                comprobar_traza(replica.traza_personal)
            # La estancia se descompone exactamente en sus cuatro sumandos.
            sumandos = _componentes(replica).values()
            _exigir_iguales(
                f"Descuadre de identidad de estancia en {etiqueta}",
                flujos_por_familia(replica, intervalo_s),
                {f: sum(s[f] for s in sumandos) for f in det.FAMILIAS},
                tolerancia=1e-6,
            )
        r0 = campana["resultados"][perfil.nombre]["R0"]
        _exigir_iguales(
            f"R0 de {perfil.nombre} no reproduce el determinista",
            {**magnitudes(r0), "espera": math.fsum(r0.espera_personal_s.values())},
            {"makespan": referencia.makespan_s, **estancia_det, "espera": 0.0},
        )

    # Equivalencia de H-RES-01 e ilimitado en los cuatro escenarios.
    for (etiqueta, _, hres), (_, _, ilim) in zip(
        corridas("H-RES-01"), corridas("ilimitado"), strict=True
    ):
        if any(hres.espera_personal_s.values()):
            raise ValueError(f"Hay espera de personal en {etiqueta}")
        _exigir_iguales(
            f"{etiqueta} diverge de ilimitado", magnitudes(hres), magnitudes(ilim)
        )


def _resumir_unico(resultado, ilimitado, caso: dict, corte: float) -> dict:
    """Resume una corrida determinista única (R0 o base de S3) para un perfil."""
    parque = caso["parque"]
    intervalo_s = caso["intervalo_s"]
    base = resultado.base
    estancia = flujos_por_familia(resultado, intervalo_s)
    estancia_ilim = flujos_por_familia(ilimitado, intervalo_s)
    return {
        "terminadas": dict(base.terminadas),
        "terminadas_al_corte": {
            familia: sum(
                fin <= corte + ABS_TOL_S for fin in fines_de(base.intervalos, familia)
            )
            for familia in det.FAMILIAS
        },
        "en_curso": base.en_curso,
        "makespan_s": base.makespan_s,
        "estancia_media_s_pieza": estancia,
        "wip_medio": wip_por_familia(resultado, intervalo_s),
        **_componentes(resultado),
        "formacion_cesta_media_s_pieza": dict(base.formacion_media_s),
        "espera_personal_por_peticion_total_s": math.fsum(
            resultado.espera_personal_s.values()
        ),
        "espera_personal_por_peticion_s_recurso": {
            r: resultado.espera_personal_s.get(r, 0.0) for r in parque
        },
        "peticiones_demoradas_total": sum(resultado.peticiones_demoradas.values()),
        "peticiones_demoradas_recurso": {
            r: resultado.peticiones_demoradas.get(r, 0) for r in parque
        },
        "reserva_personal_total_h_persona": math.fsum(
            resultado.reserva_personal_s.values()
        )
        / 3600,
        "reserva_personal_s_recurso": {
            r: resultado.reserva_personal_s.get(r, 0.0) for r in parque
        },
        "utilizacion_reloj": utilizacion(resultado, parque),
        "delta_makespan_vs_ilimitado_s": base.makespan_s - ilimitado.base.makespan_s,
        "delta_estancia_vs_ilimitado_s_pieza": {
            familia: estancia[familia] - estancia_ilim[familia]
            for familia in det.FAMILIAS
        },
    }


def _resumir_s3(resultado, ilimitado, r0, fallo, caso: dict, corte: float) -> dict:
    """Resume el escenario de fallo S3 incluyendo métricas de recuperación frente a R0."""
    return {
        **_resumir_unico(resultado, ilimitado, caso, corte),
        "fallos": resultado.fallos,
        "reparacion_s": resultado.reparacion_s,
        "espera_mantenimiento_s": resultado.espera_mantenimiento_s,
        "recuperacion": {
            familia: asdict(
                recuperacion(
                    fines_de(r0.base.intervalos, familia),
                    fines_de(resultado.base.intervalos, familia),
                    t_reparacion=fallo.inicio_s + fallo.reparacion_s,
                    intervalo_s=caso["intervalo_s"],
                )
            )
            for familia in det.FAMILIAS
        },
    }


def _resumir_estocastico(reps: list, reps_ilim: list, r0, caso: dict) -> dict:
    """Resume S1 o S2 con intervalos IC95, identidad de estancia y diferencias CRN."""
    intervalo_s = caso["intervalo_s"]
    estancias_r0 = flujos_por_familia(r0, intervalo_s)
    estancias = [flujos_por_familia(rep, intervalo_s) for rep in reps]
    estancias_ilim = [flujos_por_familia(rep, intervalo_s) for rep in reps_ilim]

    def por_familia(filas):
        return {f: _estimar(fila[f] for fila in filas) for f in det.FAMILIAS}

    estancia_est = por_familia(estancias)
    for est in estancia_est.values():
        semiamplitud = (est["ic95_sup"] - est["ic95_inf"]) / 2
        est["semiamplitud_s"] = semiamplitud
        est["semiamplitud_relativa"] = (
            semiamplitud / est["media"] if est["media"] > 0 else 0.0
        )
        est["precision_5pct_alcanzada"] = (
            semiamplitud <= FRACCION_PRECISION * est["media"]
        )
    componentes = [_componentes(rep) for rep in reps]
    return {
        "replicas": len(reps),
        "makespan_s": _estimar(rep.base.makespan_s for rep in reps),
        "estancia_media_s_pieza": estancia_est,
        "wip_medio": por_familia([wip_por_familia(rep, intervalo_s) for rep in reps]),
        "proporcion_estancia_no_mayor_r0": {
            familia: proporcion(
                sum(fila[familia] <= estancias_r0[familia] for fila in estancias),
                len(reps),
            )
            for familia in det.FAMILIAS
        },
        **{clave: por_familia([c[clave] for c in componentes]) for clave in componentes[0]},
        "espera_personal_por_peticion_total_s": _estimar(
            math.fsum(rep.espera_personal_s.values()) for rep in reps
        ),
        "espera_personal_por_peticion_media_s_recurso": {
            r: statistics.fmean(rep.espera_personal_s.get(r, 0.0) for rep in reps)
            for r in caso["parque"]
        },
        "peticiones_demoradas_total": _estimar(
            sum(rep.peticiones_demoradas.values()) for rep in reps
        ),
        "reserva_personal_total_h_persona": _estimar(
            math.fsum(rep.reserva_personal_s.values()) / 3600 for rep in reps
        ),
        "delta_makespan_vs_ilimitado_s": _estimar(
            rep.base.makespan_s - ilim.base.makespan_s
            for rep, ilim in zip(reps, reps_ilim, strict=True)
        ),
        "delta_estancia_vs_ilimitado_s_pieza": por_familia(
            [
                {f: est[f] - ilim[f] for f in det.FAMILIAS}
                for est, ilim in zip(estancias, estancias_ilim, strict=True)
            ]
        ),
    }


def calcular() -> dict:
    """Ejecuta la campaña estocástica de los cuatro perfiles y construye el documento JSON."""
    caso = det.construir_referencia()
    catalogo = leer_catalogo()
    contraste_det = datos.load(ROOT / CONTRASTE_DET)
    perfiles = construir_perfiles(
        caso["rutas"], caso["parque"], catalogo, contraste_det
    )
    campana = correr_perfiles(caso, perfiles)
    _validar_campana(campana, caso, catalogo, contraste_det)

    intervalo_s = caso["intervalo_s"]
    corte = (PIEZAS_POR_FAMILIA - 1) * intervalo_s
    fallo = campana["fallo_s3"]
    ilim = campana["resultados"]["ilimitado"]
    perfiles_json = {}
    for perfil in perfiles:
        res = campana["resultados"][perfil.nombre]
        r0 = res["R0"]
        perfiles_json[perfil.nombre] = {
            **_definicion(perfil),
            "escenarios": {
                "R0": _resumir_unico(r0, ilim["R0"], caso, corte),
                "S1": _resumir_estocastico(res["S1"], ilim["S1"], r0, caso),
                "S2": _resumir_estocastico(res["S2"], ilim["S2"], r0, caso),
                "S3": _resumir_s3(res["S3"], ilim["S3"], r0, fallo, caso, corte),
            },
        }

    return {
        "estado": "contraste_estocastico_personal_de_estudio",
        "alcance": (
            "Los coeficientes de variación 0,10 y 0,30 y el fallo explícito S3 son "
            "hipótesis de sensibilidad sobre la ventana de 540 entradas por familia. "
            "Este contraste no elige una plantilla industrial ni una nómina, ni modela "
            "relevos o turnos, desplazamientos entre puestos, laboratorio compartido ni logística."
        ),
        "programa": {
            "entradas_por_familia": PIEZAS_POR_FAMILIA,
            "intervalo_s": intervalo_s,
            "corte_ultima_entrada_s": corte,
            "semilla": SEMILLA,
            "escenario_tap01": catalogo["escenario_activo_tap01"],
        },
        "decisiones_modelado": {
            "variabilidad_fases": (
                "Cada suboperación muestrea un único factor aleatorio proceso_unitario / "
                "sub.proceso_s aplicado por igual a sus fases, conservando la lognormal "
                "del ciclo y la secuencia de semillas común respecto al modo sin personal."
            ),
            "reanudacion_manual_tras_averia": (
                "Preempt-resume: una avería interrumpe el tramo en curso, libera de "
                "inmediato a la persona retenida o cancela la petición en cola, retiene "
                "la pieza en la máquina averiada y reanuda el trabajo restante tras la reparación."
            ),
            "regla_replicas_s2": (
                "Piloto inicial de 8 réplicas en S2 y ampliación secuencial común como "
                "criterio operativo hasta que las 12 combinaciones (perfil, familia) "
                "cumplan semiamplitud IC95 marginal <= 5 % de la media o se alcance "
                "MAX_REPLICAS = 128; S1 reutiliza el mismo tamaño final con semilla "
                "común por réplica. Los IC95 publicados son marginales (sin ajuste "
                "simultáneo ni por parada opcional)."
            ),
            "emparejamiento_semillas": (
                "Las réplicas comparten semilla por índice sobre el flujo global "
                "rng_ciclos del motor (sin sincronización por operación o familia). "
                "En H-RES-01 el orden de eventos coincide exactamente con ilimitado; "
                "en dedicado_86 y el perfil polivalente la primera demora de personal "
                "desincroniza las extracciones posteriores incluso en familias sin "
                "contención de personal, por lo que delta_*_vs_ilimitado debe leerse "
                "junto con espera_personal_* y reservar la afirmación de efecto a los "
                "casos cuyo IC95 excluye el cero con contención real."
            ),
        },
        "diseno_s2": {
            "piloto": PILOTO,
            "max_replicas": MAX_REPLICAS,
            "fraccion_precision": FRACCION_PRECISION,
            **{
                clave: campana[clave]
                for clave in (
                    "replicas_comunes",
                    "precision_alcanzada_global",
                    "perfil_cuello_precision",
                    "familia_cuello_precision",
                    "semiamplitud_relativa_max_s2",
                    "semiamplitud_s_cuello_s2",
                )
            },
        },
        "fallo_s3": asdict(fallo),
        "perfiles": perfiles_json,
    }


def main() -> None:
    """Calcula el contraste corto o largo de personal y lo publica en SQLite."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--modo",
        choices=("corto", "largo"),
        default="corto",
        help="Campaña corta de 540 entradas (por defecto) o campaña larga de 18.000 entradas en U-45-COM.",
    )
    parser.add_argument(
        "--procesos",
        type=int,
        default=1,
        help="Número de procesos paralelos para las réplicas del modo largo.",
    )
    args = parser.parse_args()
    if args.modo == "largo":
        resultado = calcular_largo(procesos=max(1, args.procesos))
        datos.save(
            ROOT / DESTINO_LARGO,
            resultado,
            ensure_ascii=False,
            indent=2,
            encoding="utf-8",
            suffix="\n",
        )
        print(f"Contraste largo de personal publicado en {DESTINO_LARGO}")
        for esc_id, bloque in resultado["escenarios"].items():
            print(f"=== {esc_id} ===")
            for nombre, p in bloque.items():
                c2 = p["segundo_ciclo_9000_18000"]
                cost = p["coste_computo"]
                print(
                    f"  {nombre:14s} | n={p['replicas']:2d} | esp_c2={c2['espera_personal_total_s']['media']:.1f}s "
                    f"| carga={p['carga_operarios_ciclo2']} | cau_CIG={c2['por_familia']['CIG']['caudal_medio_pzh']['media']:.3f} "
                    f"| est_CUL={c2['por_familia']['CUL']['estancia_cohorte_media_s']['media']:.1f}s "
                    f"| ev={cost['eventos_procesados_max']:,} | dt={cost['tiempo_replica_media_s']:.2f}s"
                )
        return

    resultado = calcular()
    datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    diseno = resultado["diseno_s2"]
    print(
        f"Contraste estocástico publicado en {DESTINO}: "
        f"{diseno['replicas_comunes']} réplicas comunes, "
        f"precisión global={diseno['precision_alcanzada_global']} "
        f"(cuello {diseno['perfil_cuello_precision']}/{diseno['familia_cuello_precision']}, "
        f"semiamplitud rel={diseno['semiamplitud_relativa_max_s2']:.4%})."
    )


if __name__ == "__main__":
    main()
