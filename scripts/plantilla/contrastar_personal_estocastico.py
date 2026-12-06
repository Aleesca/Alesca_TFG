"""Contraste estocástico de perfiles candidatos de personal (540 y 18.000 entradas)."""

from __future__ import annotations

import argparse
import math
import statistics
import time
import tracemalloc
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import almacen_datos as datos
from catalogar_fases_atencion import ABS_TOL_S, leer_catalogo
from contrastar_disponibilidad_estocastica import (
    CALIDAD_ETA,
    CV_PROCESO_BASE,
    ESCENARIOS_DISPONIBILIDAD,
    MANTENEDORES,
    RECURSOS_MANUALES,
    TAKT_NOMINAL_ENTRADAS_S,
    parques_comerciales_dedicados,
    rutas_comerciales_dedicadas,
)
from contrastar_fases_atencion import DESTINO as CONTRASTE_DET
from contrastar_fases_atencion import adaptar_fases
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    FRACCION_PRECISION,
    PIEZAS_POR_FAMILIA,
    PILOTO,
    SEMILLA,
    PerfilPersonal,
    caso_referencia,
    correr_perfiles,
    llegadas_de,
    tiempo_flujo_medio,
    utilizacion,
    wip_medio,
)
from simulacion_estocastica.escenarios import (
    LIMITE_EVENTOS_DEFECTO,
    MAX_EVENTOS,
    MAX_FALLOS_CAMPANA_LARGA,
    MAX_REPLICAS,
    RELOJ_OPERATIVO,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.motor import MotorEstocastico
from simulacion_estocastica.muestreo import flujos_rango
from simulacion_estocastica.personal_planta import fases_reserva
from simulacion_estocastica.resultados import (
    Estimacion,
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
    cortes_campana,
    resumir_replica_ventanas,
)

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-personal-estocastico.json"
DESTINO_LARGO = "data/fabricacion/resultados/contraste-personal-estocastico-largo.json"

FUENTES_SHA256 = (
    "data/fabricacion/resultados/fases-atencion.json",
    CONTRASTE_DET,
    "scripts/plantilla/catalogar_fases_atencion.py",
    "scripts/plantilla/contrastar_fases_atencion.py",
    "scripts/plantilla/dimensionar_cobertura.py",
    "scripts/simulacion/simulacion_determinista/simulacion_determinista.py",
    "scripts/simulacion/simulacion_estocastica/escenarios.py",
    "scripts/simulacion/simulacion_estocastica/muestreo.py",
    "scripts/simulacion/simulacion_estocastica/motor.py",
    "scripts/simulacion/simulacion_estocastica/experimentos.py",
    "scripts/simulacion/simulacion_estocastica/resultados.py",
    "scripts/simulacion/simulacion_estocastica/personal_planta.py",
    "scripts/simulacion/simulacion_estocastica/campana.py",
    "scripts/plantilla/contrastar_personal_estocastico.py",
)
FUENTES_SHA256_LARGO = (
    *FUENTES_SHA256,
    "scripts/simulacion/contrastar_disponibilidad_estocastica.py",
    "scripts/simulacion/simulacion_estocastica/ventanas.py",
)


def construir_perfiles_u45_com(
    caso, catalogo, contraste_det
) -> tuple[dict, dict[str, int], tuple[PerfilPersonal, ...]]:
    """Adapta los cuatro perfiles de cobertura continua a las rutas y parque U-45-COM."""
    rutas_com = rutas_comerciales_dedicadas(caso)
    parque_u45 = parques_comerciales_dedicados(caso)["U45_COM"]
    fases_catalogo = adaptar_fases(catalogo, rutas_com)
    escenarios_det = contraste_det["escenarios"]

    dotacion_h_res = dict(parque_u45)
    if sum(dotacion_h_res.values()) != 116:
        raise ValueError("H-RES-01 en U-45-COM debe sumar 116 puestos")

    dotacion_dedicado = dict(escenarios_det["fases_grupos_dedicados"]["dotacion"])
    if sum(dotacion_dedicado.values()) != 86:
        raise ValueError("dedicado_86 debe sumar 86 puestos")
    grupos_dedicado = {
        recurso: (
            "centro_culata"
            if recurso in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES")
            else recurso
        )
        for recurso in parque_u45
    }

    polivalente_det = escenarios_det["sensibilidad_polivalencia_por_familia"]
    dotacion_polivalente = dict(polivalente_det["dotacion"])
    if sum(dotacion_polivalente.values()) != 72:
        raise ValueError("polivalente_72 debe sumar 72 puestos")
    grupos_polivalente = dict(polivalente_det["grupo_por_recurso"])
    grupos_polivalente.pop("centro_culata", None)
    for recurso in ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"):
        grupos_polivalente[recurso] = "CUL"

    perfiles = (
        PerfilPersonal(
            nombre="ilimitado",
            puestos=None,
            dotacion=None,
            fases=None,
            grupo_por_recurso=None,
            regla_fases="sin_restriccion_personal",
        ),
        PerfilPersonal(
            nombre="H-RES-01",
            puestos=116,
            dotacion=dotacion_h_res,
            fases=fases_reserva(rutas_com),
            grupo_por_recurso=None,
            regla_fases="H-RES-01: reserva de ciclo completo y preparacion en U-45-COM",
        ),
        PerfilPersonal(
            nombre="dedicado_86",
            puestos=86,
            dotacion=dotacion_dedicado,
            fases=fases_catalogo,
            grupo_por_recurso=grupos_dedicado,
            regla_fases="catalogo_fases_grupos_dedicados_U45_COM",
        ),
        PerfilPersonal(
            nombre="polivalente_72",
            puestos=72,
            dotacion=dotacion_polivalente,
            fases=fases_catalogo,
            grupo_por_recurso=grupos_polivalente,
            regla_fases="catalogo_fases_polivalencia_intrafamilia_U45_COM_desplazamiento_nulo",
        ),
    )
    return rutas_com, parque_u45, perfiles


def _politica_u45_disponibilidad(parque: dict[str, int], esc: dict) -> Politica:
    """Construye la política VDI 3423 de la campaña larga sobre U-45-COM."""
    if esc["mttf_op_s"] is None:
        return Politica(cv_proceso=esc["cv_proceso"], mantenedores=MANTENEDORES)
    ley = LeyFallo(
        media_ttf_s=esc["mttf_op_s"],
        media_reparacion_s=esc["mttr_s"],
        max_fallos_por_unidad=MAX_FALLOS_CAMPANA_LARGA,
        reloj=RELOJ_OPERATIVO,
    )
    leyes = {recurso: ley for recurso in parque if recurso not in RECURSOS_MANUALES}
    return Politica(
        cv_proceso=esc["cv_proceso"],
        mantenedores=MANTENEDORES,
        leyes_por_recurso=leyes,
    )


def _correr_replica_larga_personal(args: tuple) -> dict:
    """Ejecuta y resume en streaming una réplica larga con un perfil de personal."""
    (
        rutas_com,
        parque_u45,
        llegadas,
        politica,
        perfil,
        semilla,
        indice,
        cortes_s,
        piezas_por_familia,
        limite_eventos,
        medir_memoria,
    ) = args
    rng_ciclos, rng_fallos, _rng_transporte = next(
        flujos_rango(semilla, indice, indice + 1)
    )
    if medir_memoria:
        tracemalloc.start()
    t0 = time.perf_counter()
    motor = MotorEstocastico(
        rutas_com,
        parque_u45,
        None,
        politica,
        rng_ciclos=rng_ciclos,
        rng_fallos=rng_fallos,
        dotacion=perfil.dotacion,
        fases=perfil.fases,
        grupo_por_recurso=perfil.grupo_por_recurso,
        registrar_traza=False,
        cortes_s=cortes_s,
        conservar_intervalos=False,
    )
    res = motor.correr(llegadas, limite_eventos=limite_eventos)
    duracion_wall_s = time.perf_counter() - t0
    memoria_pico_mb = None
    if medir_memoria:
        _cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memoria_pico_mb = peak / 1e6
    resumen = resumir_replica_ventanas(
        res,
        parque_u45,
        intervalo_s=TAKT_NOMINAL_ENTRADAS_S,
        piezas_por_familia=piezas_por_familia,
        bloque=BLOQUE_INTERVALOS,
        corte_ciclo2=CICLO_PREPARACION,
        recursos_manuales=RECURSOS_MANUALES,
        calidad_eta=CALIDAD_ETA,
    )
    resumen["coste_computo"] = {
        "tiempo_wall_s": duracion_wall_s,
        "memoria_pico_mb": memoria_pico_mb,
    }
    return resumen


def _ejecutar_lote_personal_largo(
    rutas_com: dict,
    parque_u45: dict[str, int],
    llegadas: list,
    politica: Politica,
    perfil: PerfilPersonal,
    semilla: int,
    replicas: int,
    cortes_s: list[float],
    piezas_por_familia: int,
    *,
    limite_eventos: int,
    procesos: int,
    medir_memoria_en: int | None = None,
) -> list[dict]:
    """Ejecuta ``replicas`` réplicas en paralelo o secuencial resumiendo cada una."""
    tareas = [
        (
            rutas_com,
            parque_u45,
            llegadas,
            politica,
            perfil,
            semilla,
            idx,
            cortes_s,
            piezas_por_familia,
            limite_eventos,
            medir_memoria_en == idx,
        )
        for idx in range(replicas)
    ]
    if procesos > 1 and len(tareas) > 1:
        with ProcessPoolExecutor(max_workers=min(procesos, len(tareas))) as pool:
            return list(pool.map(_correr_replica_larga_personal, tareas))
    return [_correr_replica_larga_personal(t) for t in tareas]


def _diferencias_pareadas_vs_ilimitado(
    res_perfil: list[dict], res_ilim: list[dict]
) -> dict:
    """Calcula diferencias CRN emparejadas por réplica frente a ``ilimitado``."""
    familias = det.FAMILIAS
    delta_dur = estimar(
        [
            rp["vaciado"]["duracion_total_campana_s"]
            - ri["vaciado"]["duracion_total_campana_s"]
            for rp, ri in zip(res_perfil, res_ilim, strict=True)
        ]
    )
    delta_caudal = {
        fam: _estimacion_dict(
            estimar(
                [
                    rp["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "caudal_medio_pzh"
                    ]
                    - ri["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "caudal_medio_pzh"
                    ]
                    for rp, ri in zip(res_perfil, res_ilim, strict=True)
                ]
            )
        )
        for fam in familias
    }
    delta_estancia = {
        fam: _estimacion_dict(
            estimar(
                [
                    rp["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "estancia_cohorte_media_s"
                    ]
                    - ri["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "estancia_cohorte_media_s"
                    ]
                    for rp, ri in zip(res_perfil, res_ilim, strict=True)
                ]
            )
        )
        for fam in familias
    }
    return {
        "duracion_total_campana_s": _estimacion_dict(delta_dur),
        "ciclo2_caudal_pzh": delta_caudal,
        "ciclo2_estancia_cohorte_media_s": delta_estancia,
    }


def calcular_largo(
    semilla: int = SEMILLA,
    piezas_por_familia: int = PIEZAS_CAMPANA_LARGA,
    replicas: int = 12,
    *,
    procesos: int = 1,
) -> dict:
    """Evalúa los perfiles continuos sobre U-45-COM en 18.000 entradas por familia."""
    caso = caso_referencia()
    catalogo = leer_catalogo()
    contraste_det = datos.load(ROOT / CONTRASTE_DET)
    rutas_com, parque_u45, perfiles = construir_perfiles_u45_com(
        caso, catalogo, contraste_det
    )
    por_nombre = {perfil.nombre: perfil for perfil in perfiles}
    llegadas = [
        det.Llegadas(familia, piezas_por_familia, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]
    medio = (CICLO_PREPARACION + piezas_por_familia) // 2
    cortes_idx, cortes_s = cortes_campana(
        piezas_por_familia,
        TAKT_NOMINAL_ENTRADAS_S,
        bloque=BLOQUE_INTERVALOS,
        extra_cortes=(
            CORTE_CONTINUIDAD,
            CICLO_PREPARACION,
            medio,
            piezas_por_familia,
        ),
    )

    escenarios_objetivo = [
        esc
        for esc in ESCENARIOS_DISPONIBILIDAD
        if esc["id"] in ("R0_nominal", "A996_base", "A980_ZF")
    ]
    limite_largo = MAX_EVENTOS
    escenarios_out = {}
    coste_activacion = {}
    verif_hres = {}

    for esc in escenarios_objetivo:
        esc_id = esc["id"]
        pol = _politica_u45_disponibilidad(parque_u45, esc)
        n_rep = 1 if esc_id == "R0_nominal" else replicas
        perfiles_esc = (
            perfiles
            if esc_id == "R0_nominal"
            else (
                por_nombre["ilimitado"],
                por_nombre["dedicado_86"],
                por_nombre["polivalente_72"],
            )
        )

        res_por_perfil: dict[str, list[dict]] = {}
        tiempos_esc: dict[str, float] = {}
        for perfil in perfiles_esc:
            t_p0 = time.perf_counter()
            resumenes = _ejecutar_lote_personal_largo(
                rutas_com,
                parque_u45,
                llegadas,
                pol,
                perfil,
                semilla,
                n_rep,
                cortes_s,
                piezas_por_familia,
                limite_eventos=limite_largo,
                procesos=1 if n_rep == 1 else procesos,
                medir_memoria_en=0 if esc_id == "R0_nominal" else None,
            )
            tiempos_esc[perfil.nombre] = time.perf_counter() - t_p0
            if any(r["telemetria"]["tope_fallos_alcanzado"] for r in resumenes):
                raise RuntimeError(
                    f"Se alcanzó max_fallos_por_unidad={MAX_FALLOS_CAMPANA_LARGA} en {esc_id}/{perfil.nombre}"
                )
            res_por_perfil[perfil.nombre] = resumenes

        # Verificar equivalencia exacta H-RES-01 == ilimitado en R0 y en réplica 0 de A996_base
        if esc_id == "R0_nominal":
            for nombre_p in ("ilimitado", "H-RES-01"):
                r_list = res_por_perfil[nombre_p]
                if not math.isclose(
                    r_list[0]["ventana_completa_0_18000"]["espera_personal_total_s"],
                    0.0,
                    abs_tol=1e-9,
                ):
                    raise ValueError(f"R0_nominal presenta espera de personal en {nombre_p}")
            r_ilim = res_por_perfil["ilimitado"][0]
            r_hres = res_por_perfil["H-RES-01"][0]
            _verificar_equivalencia_hres(r_ilim, r_hres, esc_id)
            verif_hres[esc_id] = {
                "equivalente_a_ilimitado": True,
                "espera_personal_s": 0.0,
                "replicas_comprobadas": 1,
            }
            if (
                (r_list := res_por_perfil["dedicado_86"])
                and r_list[0]["telemetria"]["eventos_procesados"]
                <= LIMITE_EVENTOS_DEFECTO
            ):
                raise RuntimeError(
                        "Se esperaba que dedicado_86 superase 2.000.000 de eventos en 18.000 entradas"
                    )
        elif esc_id == "A996_base":
            hres_rep0 = _ejecutar_lote_personal_largo(
                rutas_com,
                parque_u45,
                llegadas,
                pol,
                por_nombre["H-RES-01"],
                semilla,
                1,
                cortes_s,
                piezas_por_familia,
                limite_eventos=limite_largo,
                procesos=1,
                medir_memoria_en=None,
            )[0]
            _verificar_equivalencia_hres(
                res_por_perfil["ilimitado"][0], hres_rep0, f"{esc_id}[0]"
            )
            verif_hres[esc_id] = {
                "equivalente_a_ilimitado": True,
                "espera_personal_s": hres_rep0["ventana_completa_0_18000"][
                    "espera_personal_total_s"
                ],
                "replicas_comprobadas": 1,
                "eventos_procesados_rep0": hres_rep0["telemetria"]["eventos_procesados"],
            }

        ilim_res = res_por_perfil["ilimitado"]
        ilim_wall_medio = statistics.fmean(
            [r["coste_computo"]["tiempo_wall_s"] for r in ilim_res]
        )
        ilim_ev_medio = statistics.fmean(
            [r["telemetria"]["eventos_procesados"] for r in ilim_res]
        )

        perfiles_esc_out = {}
        coste_esc = {}
        for perfil in perfiles_esc:
            resumenes = res_por_perfil[perfil.nombre]
            agg = agregar_replicas_ventanas(
                resumenes, piloto_n=PILOTO, fraccion_precision=FRACCION_PRECISION
            )
            dur_c2_h = agg["segundo_ciclo_9000_18000"]["duracion_s"] / 3600.0
            res_h_media = agg["segundo_ciclo_9000_18000"][
                "reserva_personal_total_h_persona"
            ]["media"]
            carga_media = (
                res_h_media / (perfil.puestos * dur_c2_h)
                if perfil.puestos is not None and dur_c2_h > 0
                else None
            )
            wall_reps = [r["coste_computo"]["tiempo_wall_s"] for r in resumenes]
            pico_mb = resumenes[0]["coste_computo"]["memoria_pico_mb"]
            wall_medio = statistics.fmean(wall_reps)
            ev_medio = agg["telemetria"]["eventos_procesados_media"]
            coste_perfil = {
                "tiempo_total_escenario_s": round(tiempos_esc[perfil.nombre], 3),
                "tiempo_replica_media_s": round(wall_medio, 3),
                "memoria_pico_replica0_mb": (
                    round(pico_mb, 2) if pico_mb is not None else None
                ),
                "eventos_procesados_max": agg["telemetria"]["eventos_procesados_max"],
                "eventos_procesados_media": round(ev_medio, 1),
                "ratio_tiempo_replica_vs_ilimitado": round(
                    wall_medio / ilim_wall_medio, 3
                ),
                "ratio_eventos_vs_ilimitado": round(ev_medio / ilim_ev_medio, 3),
            }
            agg["puestos"] = perfil.puestos
            agg["regla_fases"] = perfil.regla_fases
            agg["carga_operarios_ciclo2"] = (
                round(carga_media, 6) if carga_media is not None else None
            )
            agg["coste_computo"] = coste_perfil
            if perfil.nombre != "ilimitado" and n_rep >= 2:
                agg["diferencias_pareadas_vs_ilimitado"] = (
                    _diferencias_pareadas_vs_ilimitado(resumenes, ilim_res)
                )
            perfiles_esc_out[perfil.nombre] = agg
            coste_esc[perfil.nombre] = coste_perfil

        escenarios_out[esc_id] = perfiles_esc_out
        coste_activacion[esc_id] = coste_esc

    return {
        "estado": "contraste_estocastico_personal_campana_larga_18000",
        "alcance": (
            "Campaña Monte Carlo continua de 18.000 entradas por familia (54.000 totales, "
            "334,54 h de llegadas sobre reloj continuo de apertura) sobre U-45-COM con "
            "perfiles de cobertura continua (ilimitado, H-RES-01, dedicado_86 y polivalente_72), "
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
            "limite_eventos_campana_larga_personal": limite_largo,
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
        },
        "perfiles_definicion": {
            p.nombre: {
                "puestos": p.puestos,
                "dotacion": None if p.dotacion is None else dict(p.dotacion),
                "grupo_por_recurso": (
                    None if p.grupo_por_recurso is None else dict(p.grupo_por_recurso)
                ),
                "regla_fases": p.regla_fases,
            }
            for p in perfiles
        },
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
        "huellas_sha256": {
            ruta: datos.digest(ROOT / ruta) for ruta in FUENTES_SHA256_LARGO
        },
    }


def _verificar_equivalencia_hres(r_ilim: dict, r_hres: dict, etiqueta: str) -> None:
    """Verifica que ``H-RES-01`` coincide con ``ilimitado`` en duración, estancia y espera."""
    if not math.isclose(
        r_hres["vaciado"]["duracion_total_campana_s"],
        r_ilim["vaciado"]["duracion_total_campana_s"],
        rel_tol=0.0,
        abs_tol=1e-6,
    ):
        raise ValueError(f"H-RES-01 diverge de ilimitado en duración ({etiqueta})")
    if not math.isclose(
        r_hres["ventana_completa_0_18000"]["espera_personal_total_s"],
        0.0,
        abs_tol=1e-9,
    ):
        raise ValueError(f"H-RES-01 presenta espera de personal ({etiqueta})")
    for fam in det.FAMILIAS:
        e_h = r_hres["segundo_ciclo_9000_18000"]["por_familia"][fam][
            "estancia_cohorte_media_s"
        ]
        e_i = r_ilim["segundo_ciclo_9000_18000"]["por_familia"][fam][
            "estancia_cohorte_media_s"
        ]
        if not math.isclose(e_h, e_i, rel_tol=0.0, abs_tol=1e-6):
            raise ValueError(
                f"H-RES-01 diverge de ilimitado en estancia {fam} ({etiqueta})"
            )


def construir_perfiles(caso, catalogo, contraste_det) -> tuple[PerfilPersonal, ...]:
    """Construye los cuatro perfiles candidatos de personal desde las fuentes canónicas."""
    rutas = caso["rutas"]
    parque = caso["parque"]
    fases_catalogo = adaptar_fases(catalogo, rutas)
    escenarios_det = contraste_det["escenarios"]

    dotacion_h_res = dict(parque)
    if sum(dotacion_h_res.values()) != 116:
        raise ValueError("H-RES-01 debe sumar 116 puestos")

    dotacion_dedicado = dict(escenarios_det["fases_grupos_dedicados"]["dotacion"])
    if sum(dotacion_dedicado.values()) != 86:
        raise ValueError("dedicado_86 debe sumar 86 puestos")

    polivalente_det = escenarios_det["sensibilidad_polivalencia_por_familia"]
    dotacion_polivalente = dict(polivalente_det["dotacion"])
    if sum(dotacion_polivalente.values()) != 72:
        raise ValueError("polivalente_72 debe sumar 72 puestos")
    grupo_polivalente = dict(polivalente_det["grupo_por_recurso"])

    return (
        PerfilPersonal(
            nombre="ilimitado",
            puestos=None,
            dotacion=None,
            fases=None,
            grupo_por_recurso=None,
            regla_fases="sin_restriccion_personal",
        ),
        PerfilPersonal(
            nombre="H-RES-01",
            puestos=116,
            dotacion=dotacion_h_res,
            fases=fases_reserva(rutas),
            grupo_por_recurso=None,
            regla_fases="H-RES-01: reserva de ciclo completo y preparacion",
        ),
        PerfilPersonal(
            nombre="dedicado_86",
            puestos=86,
            dotacion=dotacion_dedicado,
            fases=fases_catalogo,
            grupo_por_recurso=None,
            regla_fases="catalogo_fases_grupos_dedicados",
        ),
        PerfilPersonal(
            nombre="polivalente_72",
            puestos=72,
            dotacion=dotacion_polivalente,
            fases=fases_catalogo,
            grupo_por_recurso=grupo_polivalente,
            regla_fases="catalogo_fases_polivalencia_intrafamilia_desplazamiento_nulo",
        ),
    )


def _estancia_por_familia(
    resultado, familias: tuple[str, ...], piezas: int, intervalo_s: float
) -> dict[str, float]:
    """Calcula la estancia media por familia de una réplica."""
    return {
        familia: tiempo_flujo_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            piezas,
        )
        for familia in familias
    }


def _medias_pieza_por_familia(
    resultado, familias: tuple[str, ...], piezas: int
) -> tuple[dict[str, float], dict[str, float]]:
    """Extrae por familia las medias por pieza de espera de personal y avería."""
    espera = dict.fromkeys(familias, 0.0)
    averia = dict.fromkeys(familias, 0.0)
    for familia, _identificador in resultado.base.intervalos:
        clave = (familia, _identificador)
        espera[familia] += resultado.espera_personal_pieza_s.get(clave, 0.0)
        averia[familia] += resultado.averia_pieza_s.get(clave, 0.0)
    return (
        {familia: espera[familia] / piezas for familia in familias},
        {familia: averia[familia] / piezas for familia in familias},
    )


def _comprobar_identidad_replica(
    resultado,
    familias: tuple[str, ...],
    piezas: int,
    intervalo_s: float,
    *,
    etiqueta: str,
) -> None:
    """Verifica el cierre exacto de la descomposición de estancia en una réplica."""
    estancia = _estancia_por_familia(resultado, familias, piezas, intervalo_s)
    espera_personal, averia = _medias_pieza_por_familia(resultado, familias, piezas)
    for familia in familias:
        reconstruida = (
            resultado.sobre_recurso_s[familia]
            + espera_personal[familia]
            + averia[familia]
            + resultado.base.espera_media_s[familia]
        )
        if not math.isclose(estancia[familia], reconstruida, rel_tol=0.0, abs_tol=1e-6):
            raise ValueError(
                f"Descuadre de identidad de estancia en {etiqueta} ({familia}): "
                f"{estancia[familia]} != {reconstruida}"
            )


def _wip_de_resultado(
    resultado, familias: tuple[str, ...], piezas: int, intervalo_s: float
) -> dict[str, float]:
    """Calcula el WIP medio por familia usando ``piezas`` y ``intervalo_s`` explícitos."""
    return {
        familia: wip_medio(
            fines_de(resultado.base.intervalos, familia),
            intervalo_s,
            piezas,
            resultado.base.makespan_s,
        )
        for familia in familias
    }


def _validar_campana(
    campana: dict, caso: dict, catalogo: dict, contraste_det: dict
) -> None:
    """Valida conservación, trazas, equivalencia R0, H-RES-01 == ilimitado e identidad."""
    familias = campana["familias"]
    intervalo_s = caso["intervalo_s"]
    esperadas = dict.fromkeys(familias, PIEZAS_POR_FAMILIA)
    resultados = campana["resultados"]

    if contraste_det["escenario_tap01"] != catalogo["escenario_activo_tap01"]:
        raise ValueError("El escenario TAP-01 del contraste determinista no coincide")

    det_ref = det.simular(
        caso["rutas"], caso["parque"], llegadas_de(caso), comprobar=True
    )
    fin_det = contraste_det["escenarios"]["H-RES-01"]["fin_s"]
    if not math.isclose(det_ref.makespan_s, fin_det, rel_tol=0.0, abs_tol=1e-5):
        raise ValueError("El fin determinista de referencia no concilia con contraste")
    estancia_det = {
        familia: tiempo_flujo_medio(
            fines_de(det_ref.intervalos, familia),
            intervalo_s,
            PIEZAS_POR_FAMILIA,
        )
        for familia in familias
    }

    for perfil in campana["perfiles"]:
        nombre = perfil.nombre
        datos_perfil = resultados[nombre]

        for escenario in ("R0", "S3"):
            res = datos_perfil[escenario]
            if res.base.terminadas != esperadas or res.base.en_curso != 0:
                raise ValueError(f"Conservación incumplida en {nombre}/{escenario}")
            if perfil.dotacion is not None:
                if not res.traza_personal:
                    raise ValueError(f"Traza vacía en {nombre}/{escenario}")
                comprobar_traza(res.traza_personal)
            _comprobar_identidad_replica(
                res,
                familias,
                PIEZAS_POR_FAMILIA,
                intervalo_s,
                etiqueta=f"{nombre}/{escenario}",
            )

        res_r0 = datos_perfil["R0"]
        if not math.isclose(
            res_r0.base.makespan_s, det_ref.makespan_s, rel_tol=0.0, abs_tol=1e-5
        ):
            raise ValueError(f"R0 de {nombre} no reproduce el makespan determinista")
        estancia_r0 = _estancia_por_familia(
            res_r0, familias, PIEZAS_POR_FAMILIA, intervalo_s
        )
        for familia in familias:
            if not math.isclose(
                estancia_r0[familia], estancia_det[familia], rel_tol=0.0, abs_tol=1e-5
            ):
                raise ValueError(
                    f"R0 de {nombre} no reproduce la estancia determinista en {familia}"
                )
        if math.fsum(res_r0.espera_personal_s.values()) != 0.0:
            raise ValueError(f"R0 de {nombre} presenta espera de personal")

        for escenario in ("S1", "S2"):
            reps = datos_perfil[escenario]
            if len(reps) != campana["replicas_comunes"]:
                raise ValueError(
                    f"Número de réplicas inconsistente en {nombre}/{escenario}"
                )
            for indice, rep in enumerate(reps):
                if rep.base.terminadas != esperadas or rep.base.en_curso != 0:
                    raise ValueError(
                        f"Conservación incumplida en {nombre}/{escenario}[{indice}]"
                    )
                if indice == 0 and perfil.dotacion is not None:
                    if not rep.traza_personal:
                        raise ValueError(f"Traza vacía en {nombre}/{escenario}[0]")
                    comprobar_traza(rep.traza_personal)
                _comprobar_identidad_replica(
                    rep,
                    familias,
                    PIEZAS_POR_FAMILIA,
                    intervalo_s,
                    etiqueta=f"{nombre}/{escenario}[{indice}]",
                )

    # Equivalencia exacta H-RES-01 == ilimitado en los cuatro escenarios.
    ilim = resultados["ilimitado"]
    hres = resultados["H-RES-01"]
    for escenario in ("R0", "S3"):
        r_i = ilim[escenario]
        r_h = hres[escenario]
        if math.fsum(r_h.espera_personal_s.values()) != 0.0:
            raise ValueError(f"H-RES-01 tiene espera de personal en {escenario}")
        if not math.isclose(
            r_h.base.makespan_s, r_i.base.makespan_s, rel_tol=0.0, abs_tol=1e-5
        ):
            raise ValueError(f"H-RES-01 diverge de ilimitado en makespan ({escenario})")
        est_i = _estancia_por_familia(r_i, familias, PIEZAS_POR_FAMILIA, intervalo_s)
        est_h = _estancia_por_familia(r_h, familias, PIEZAS_POR_FAMILIA, intervalo_s)
        for familia in familias:
            if not math.isclose(
                est_h[familia], est_i[familia], rel_tol=0.0, abs_tol=1e-5
            ):
                raise ValueError(
                    f"H-RES-01 diverge de ilimitado en estancia {familia} ({escenario})"
                )

    for escenario in ("S1", "S2"):
        reps_i = ilim[escenario]
        reps_h = hres[escenario]
        medias_i: dict[str, list[float]] = {f: [] for f in familias}
        medias_h: dict[str, list[float]] = {f: [] for f in familias}
        for idx, (r_i, r_h) in enumerate(zip(reps_i, reps_h, strict=True)):
            if math.fsum(r_h.espera_personal_s.values()) != 0.0:
                raise ValueError(
                    f"H-RES-01 tiene espera de personal en {escenario}[{idx}]"
                )
            if not math.isclose(
                r_h.base.makespan_s, r_i.base.makespan_s, rel_tol=0.0, abs_tol=1e-5
            ):
                raise ValueError(
                    f"H-RES-01 diverge de ilimitado en makespan ({escenario}[{idx}])"
                )
            est_i = _estancia_por_familia(
                r_i, familias, PIEZAS_POR_FAMILIA, intervalo_s
            )
            est_h = _estancia_por_familia(
                r_h, familias, PIEZAS_POR_FAMILIA, intervalo_s
            )
            for familia in familias:
                if not math.isclose(
                    est_h[familia], est_i[familia], rel_tol=0.0, abs_tol=1e-5
                ):
                    raise ValueError(
                        f"H-RES-01 diverge de ilimitado en {familia} ({escenario}[{idx}])"
                    )
                medias_i[familia].append(est_i[familia])
                medias_h[familia].append(est_h[familia])
        for familia in familias:
            if not math.isclose(
                statistics.fmean(medias_h[familia]),
                statistics.fmean(medias_i[familia]),
                rel_tol=0.0,
                abs_tol=1e-5,
            ):
                raise ValueError(
                    f"H-RES-01 diverge en media de {familia} ({escenario})"
                )


def _estimacion_dict(est: Estimacion) -> dict:
    """Convierte una ``Estimacion`` en diccionario serializable."""
    return {
        "media": float(est.media),
        "n": int(est.n),
        "desviacion": float(est.desviacion),
        "ic95_inf": None if est.ic95_inf is None else float(est.ic95_inf),
        "ic95_sup": None if est.ic95_sup is None else float(est.ic95_sup),
    }


def _estimacion_estancia_dict(est: Estimacion) -> dict:
    """Convierte una ``Estimacion`` de estancia añadiendo semiamplitud y precisión."""
    base = _estimacion_dict(est)
    if est.ic95_inf is not None and est.ic95_sup is not None:
        semiamplitud_s = (est.ic95_sup - est.ic95_inf) / 2
        semiamplitud_rel = semiamplitud_s / est.media if est.media > 0 else 0.0
        alcanzada = bool(semiamplitud_s <= FRACCION_PRECISION * est.media)
    else:
        semiamplitud_s = None
        semiamplitud_rel = None
        alcanzada = False
    base["semiamplitud_s"] = semiamplitud_s
    base["semiamplitud_relativa"] = semiamplitud_rel
    base["precision_5pct_alcanzada"] = alcanzada
    return base


def _resumir_unico(
    resultado,
    resultado_ilim,
    *,
    caso: dict,
    intervalo_s: float,
    corte: float,
    familias: tuple[str, ...],
    piezas_por_familia: int,
) -> dict:
    """Resume una corrida determinista única (R0 o base de S3) para un perfil."""
    parque = caso["parque"]
    estancia = _estancia_por_familia(
        resultado, familias, piezas_por_familia, intervalo_s
    )
    estancia_ilim = _estancia_por_familia(
        resultado_ilim, familias, piezas_por_familia, intervalo_s
    )
    espera_personal, averia = _medias_pieza_por_familia(
        resultado, familias, piezas_por_familia
    )
    terminadas_corte = {
        familia: sum(
            fin <= corte + ABS_TOL_S
            for fin in fines_de(resultado.base.intervalos, familia)
        )
        for familia in familias
    }
    return {
        "terminadas": dict(resultado.base.terminadas),
        "terminadas_al_corte": terminadas_corte,
        "en_curso": int(resultado.base.en_curso),
        "makespan_s": float(resultado.base.makespan_s),
        "estancia_media_s_pieza": estancia,
        "wip_medio": _wip_de_resultado(
            resultado, familias, piezas_por_familia, intervalo_s
        ),
        "sobre_recurso_medio_s_pieza": dict(resultado.sobre_recurso_s),
        "espera_personal_media_s_pieza": espera_personal,
        "averia_media_s_pieza": averia,
        "espera_fuera_de_recurso_media_s_pieza": dict(resultado.base.espera_media_s),
        "formacion_cesta_media_s_pieza": dict(resultado.base.formacion_media_s),
        "espera_personal_por_peticion_total_s": float(
            math.fsum(resultado.espera_personal_s.values())
        ),
        "espera_personal_por_peticion_s_recurso": {
            recurso: float(resultado.espera_personal_s.get(recurso, 0.0))
            for recurso in parque
        },
        "peticiones_demoradas_total": int(sum(resultado.peticiones_demoradas.values())),
        "peticiones_demoradas_recurso": {
            recurso: int(resultado.peticiones_demoradas.get(recurso, 0))
            for recurso in parque
        },
        "reserva_personal_total_h_persona": float(
            math.fsum(resultado.reserva_personal_s.values()) / 3600
        ),
        "reserva_personal_s_recurso": {
            recurso: float(resultado.reserva_personal_s.get(recurso, 0.0))
            for recurso in parque
        },
        "utilizacion_reloj": utilizacion(resultado, parque),
        "delta_makespan_vs_ilimitado_s": float(
            resultado.base.makespan_s - resultado_ilim.base.makespan_s
        ),
        "delta_estancia_vs_ilimitado_s_pieza": {
            familia: float(estancia[familia] - estancia_ilim[familia])
            for familia in familias
        },
    }


def _resumir_s3(
    resultado,
    resultado_ilim,
    r0_propio,
    fallo,
    *,
    caso: dict,
    intervalo_s: float,
    corte: float,
    familias: tuple[str, ...],
    piezas_por_familia: int,
) -> dict:
    """Resume el escenario de fallo S3 incluyendo métricas de recuperación frente a R0."""
    resumen = _resumir_unico(
        resultado,
        resultado_ilim,
        caso=caso,
        intervalo_s=intervalo_s,
        corte=corte,
        familias=familias,
        piezas_por_familia=piezas_por_familia,
    )
    t_reparacion = fallo.inicio_s + fallo.reparacion_s
    resumen["fallos"] = int(resultado.fallos)
    resumen["reparacion_s"] = float(resultado.reparacion_s)
    resumen["espera_mantenimiento_s"] = float(resultado.espera_mantenimiento_s)
    resumen["recuperacion"] = {}
    for familia in familias:
        rec = recuperacion(
            fines_de(r0_propio.base.intervalos, familia),
            fines_de(resultado.base.intervalos, familia),
            t_reparacion=t_reparacion,
            intervalo_s=intervalo_s,
        )
        resumen["recuperacion"][familia] = {
            "absorcion_s": rec.absorcion_s,
            "ritmo_s": rec.ritmo_s,
            "deficit_final": int(rec.deficit_final),
        }
    return resumen


def _resumir_estocastico(
    reps: list,
    reps_ilim: list,
    r0_propio,
    *,
    caso: dict,
    intervalo_s: float,
    familias: tuple[str, ...],
    piezas_por_familia: int,
) -> dict:
    """Resume S1 o S2 con intervalos IC95, identidad de estancia y diferencias CRN."""
    parque = caso["parque"]
    estancias_r0 = _estancia_por_familia(
        r0_propio, familias, piezas_por_familia, intervalo_s
    )
    estancias_reps = [
        _estancia_por_familia(rep, familias, piezas_por_familia, intervalo_s)
        for rep in reps
    ]
    estancias_ilim = [
        _estancia_por_familia(rep, familias, piezas_por_familia, intervalo_s)
        for rep in reps_ilim
    ]
    wips_reps = [
        _wip_de_resultado(rep, familias, piezas_por_familia, intervalo_s)
        for rep in reps
    ]
    medias_pieza_reps = [
        _medias_pieza_por_familia(rep, familias, piezas_por_familia) for rep in reps
    ]
    esperas_fam_reps = [item[0] for item in medias_pieza_reps]
    averias_fam_reps = [item[1] for item in medias_pieza_reps]

    sobre_recurso_est = {
        familia: _estimacion_dict(
            estimar([rep.sobre_recurso_s[familia] for rep in reps])
        )
        for familia in familias
    }
    espera_personal_est = {
        familia: _estimacion_dict(estimar([item[familia] for item in esperas_fam_reps]))
        for familia in familias
    }
    averia_est = {
        familia: _estimacion_dict(estimar([item[familia] for item in averias_fam_reps]))
        for familia in familias
    }
    espera_fuera_est = {
        familia: _estimacion_dict(
            estimar([rep.base.espera_media_s[familia] for rep in reps])
        )
        for familia in familias
    }
    estancia_est = {
        familia: _estimacion_estancia_dict(
            estimar([item[familia] for item in estancias_reps])
        )
        for familia in familias
    }
    for familia in familias:
        reconstruida = (
            sobre_recurso_est[familia]["media"]
            + espera_personal_est[familia]["media"]
            + averia_est[familia]["media"]
            + espera_fuera_est[familia]["media"]
        )
        if not math.isclose(
            estancia_est[familia]["media"],
            reconstruida,
            rel_tol=0.0,
            abs_tol=1e-6,
        ):
            raise ValueError(
                f"Descuadre agregado de identidad de estancia en {familia}: "
                f"{estancia_est[familia]['media']} != {reconstruida}"
            )

    return {
        "replicas": len(reps),
        "makespan_s": _estimacion_dict(estimar([rep.base.makespan_s for rep in reps])),
        "estancia_media_s_pieza": estancia_est,
        "wip_medio": {
            familia: _estimacion_dict(estimar([item[familia] for item in wips_reps]))
            for familia in familias
        },
        "proporcion_estancia_no_mayor_r0": {
            familia: proporcion(
                sum(item[familia] <= estancias_r0[familia] for item in estancias_reps),
                len(reps),
            )
            for familia in familias
        },
        "sobre_recurso_medio_s_pieza": sobre_recurso_est,
        "espera_personal_media_s_pieza": espera_personal_est,
        "averia_media_s_pieza": averia_est,
        "espera_fuera_de_recurso_media_s_pieza": espera_fuera_est,
        "espera_personal_por_peticion_total_s": _estimacion_dict(
            estimar([math.fsum(rep.espera_personal_s.values()) for rep in reps])
        ),
        "espera_personal_por_peticion_media_s_recurso": {
            recurso: float(
                statistics.fmean(
                    [rep.espera_personal_s.get(recurso, 0.0) for rep in reps]
                )
            )
            for recurso in parque
        },
        "peticiones_demoradas_total": _estimacion_dict(
            estimar([float(sum(rep.peticiones_demoradas.values())) for rep in reps])
        ),
        "reserva_personal_total_h_persona": _estimacion_dict(
            estimar([math.fsum(rep.reserva_personal_s.values()) / 3600 for rep in reps])
        ),
        "delta_makespan_vs_ilimitado_s": _estimacion_dict(
            estimar(
                [
                    rep.base.makespan_s - rep_ilim.base.makespan_s
                    for rep, rep_ilim in zip(reps, reps_ilim, strict=True)
                ]
            )
        ),
        "delta_estancia_vs_ilimitado_s_pieza": {
            familia: _estimacion_dict(
                estimar(
                    [
                        est_rep[familia] - est_ilim[familia]
                        for est_rep, est_ilim in zip(
                            estancias_reps, estancias_ilim, strict=True
                        )
                    ]
                )
            )
            for familia in familias
        },
    }


def calcular() -> dict:
    """Ejecuta la campaña estocástica de los cuatro perfiles y construye el documento JSON."""
    caso = caso_referencia()
    catalogo = leer_catalogo()
    contraste_det = datos.load(ROOT / CONTRASTE_DET)
    perfiles = construir_perfiles(caso, catalogo, contraste_det)
    campana = correr_perfiles(
        caso,
        perfiles,
        cerrar_precision=True,
        comprobar_muestra=True,
    )
    _validar_campana(campana, caso, catalogo, contraste_det)

    intervalo_s = caso["intervalo_s"]
    corte = (PIEZAS_POR_FAMILIA - 1) * intervalo_s
    familias = campana["familias"]
    fallo = campana["fallo_s3"]
    resultados = campana["resultados"]
    ilim = resultados["ilimitado"]

    perfiles_json = {}
    for perfil in perfiles:
        res_perfil = resultados[perfil.nombre]
        perfiles_json[perfil.nombre] = {
            "puestos": perfil.puestos,
            "dotacion": None if perfil.dotacion is None else dict(perfil.dotacion),
            "grupo_por_recurso": (
                None
                if perfil.grupo_por_recurso is None
                else dict(perfil.grupo_por_recurso)
            ),
            "regla_fases": perfil.regla_fases,
            "escenarios": {
                "R0": _resumir_unico(
                    res_perfil["R0"],
                    ilim["R0"],
                    caso=caso,
                    intervalo_s=intervalo_s,
                    corte=corte,
                    familias=familias,
                    piezas_por_familia=PIEZAS_POR_FAMILIA,
                ),
                "S1": _resumir_estocastico(
                    res_perfil["S1"],
                    ilim["S1"],
                    res_perfil["R0"],
                    caso=caso,
                    intervalo_s=intervalo_s,
                    familias=familias,
                    piezas_por_familia=PIEZAS_POR_FAMILIA,
                ),
                "S2": _resumir_estocastico(
                    res_perfil["S2"],
                    ilim["S2"],
                    res_perfil["R0"],
                    caso=caso,
                    intervalo_s=intervalo_s,
                    familias=familias,
                    piezas_por_familia=PIEZAS_POR_FAMILIA,
                ),
                "S3": _resumir_s3(
                    res_perfil["S3"],
                    ilim["S3"],
                    res_perfil["R0"],
                    fallo,
                    caso=caso,
                    intervalo_s=intervalo_s,
                    corte=corte,
                    familias=familias,
                    piezas_por_familia=PIEZAS_POR_FAMILIA,
                ),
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
                "en dedicado_86 y polivalente_72 la primera demora de personal "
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
            "replicas_comunes": campana["replicas_comunes"],
            "precision_alcanzada_global": campana["precision_alcanzada_global"],
            "perfil_cuello_precision": campana["perfil_cuello_precision"],
            "familia_cuello_precision": campana["familia_cuello_precision"],
            "semiamplitud_relativa_max_s2": campana["semiamplitud_relativa_max_s2"],
            "semiamplitud_s_cuello_s2": campana["semiamplitud_s_cuello_s2"],
        },
        "fallo_s3": {
            "recurso": fallo.recurso,
            "unidad": int(fallo.unidad),
            "inicio_s": float(fallo.inicio_s),
            "reparacion_s": float(fallo.reparacion_s),
        },
        "perfiles": perfiles_json,
        "fuentes_sha256": {ruta: datos.digest(ROOT / ruta) for ruta in FUENTES_SHA256},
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
