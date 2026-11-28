"""Contraste Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo operativa.

Sustituye la interpretación de 0,85 como disponibilidad de máquina por leyes
explícitas de avería en reloj operativo (busy-time, VDI 3423; Chwif et al., 2014)
y compara el parque de referencia (F_cap = 0,85, 124 puestos) frente al techo
estático al 99,6 % en equipos (111 puestos, manteniendo f = 0,85 en puestos
manuales). Publica métricas de flujo de planta (nivel de servicio, caudal,
estancia media y P95, WIP, cuello de botella) y KPI diagnósticos por estación
(disponibilidad técnica realizada VDI 3423 y eficiencia técnica ISO 22400-2).

Ejecutar con:
    bash scripts/uv.sh run --locked python scripts/contrastar_disponibilidad_estocastica.py
"""

from __future__ import annotations

import hashlib
import math
import statistics
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import almacen_datos as datos
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import PIEZAS_POR_FAMILIA, SEMILLA, caso_referencia
from simulacion_estocastica.escenarios import RELOJ_OPERATIVO, LeyFallo, Politica
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.resultados import estimar

ROOT = Path(__file__).resolve().parents[1]
DESTINO = "data/fabricacion/resultados/contraste-disponibilidad-estocastica.json"

HORAS_ANUALES = 5640
ENTRADAS_ANUALES = 303461
CALIDAD_ETA = 1.0 - 164.0 / 17441.0
TAKT_NOMINAL_ENTRADAS_S = HORAS_ANUALES * 3600.0 / ENTRADAS_ANUALES
TAKT_NOMINAL_BUENAS_S = HORAS_ANUALES * 3600.0 / 300000.0

REPLICAS = 12
MANTENEDORES = 3
CV_PROCESO_BASE = 0.05

# Puestos manuales/recepción/control sin avería mecánica CNC (conservan f = 0,85).
RECURSOS_MANUALES = frozenset(
    {
        "recepcion",
        "banco_culata",
        "banco_tapa",
        "control_tapa",
        "recepcion_ciguenal",
        "control_final_OP140",
    }
)

# Escenarios de disponibilidad técnica VDI 3423 (reloj operativo / busy-time).
ESCENARIOS_DISPONIBILIDAD = (
    {
        "id": "R0_nominal",
        "descripcion": "Referencia determinista sobre reloj nominal (66,908 s/entrada), sin averías ni dispersión.",
        "disponibilidad_objetivo": 1.0,
        "mttr_s": 0.0,
        "mttf_op_s": None,
        "cv_proceso": 0.0,
        "replicas": 1,
    },
    {
        "id": "A996_base",
        "descripcion": "Hipótesis base del alumno: A_T = 99,6 % (VDI 3423), MTTR = 30 min, MTTF_op = 124,5 h, CV ciclo = 0,05.",
        "disponibilidad_objetivo": 0.996,
        "mttr_s": 1800.0,
        "mttf_op_s": 1800.0 * 0.996 / 0.004,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A980_ZF",
        "descripcion": "Sensibilidad contractual ZF Friedrichshafen AG (2022) §1.5.3 / VDI 3423: A_T = 98,0 %, MTTR = 45 min, MTTF_op = 36,75 h, CV = 0,05.",
        "disponibilidad_objetivo": 0.980,
        "mttr_s": 2700.0,
        "mttf_op_s": 2700.0 * 0.980 / 0.020,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A950_estres",
        "descripcion": "Sensibilidad de estrés de línea (referencia líneas automotrices Toyota/bloques): A_T = 95,0 %, MTTR = 60 min, MTTF_op = 19,0 h, CV = 0,05.",
        "disponibilidad_objetivo": 0.950,
        "mttr_s": 3600.0,
        "mttf_op_s": 3600.0 * 0.950 / 0.050,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
)

FUENTES_SHA256 = (
    "scripts/simulacion_determinista/simulacion_determinista.py",
    "scripts/simulacion_estocastica/escenarios.py",
    "scripts/simulacion_estocastica/muestreo.py",
    "scripts/simulacion_estocastica/motor.py",
    "scripts/simulacion_estocastica/experimentos.py",
    "scripts/simulacion_estocastica/resultados.py",
    "scripts/contrastar_disponibilidad_estocastica.py",
)


def parque_estatico_maquinas(caso: dict, disponibilidad_maquina: float) -> dict[str, int]:
    """Calcula el techo estático de equipos para ``disponibilidad_maquina`` conservando f=0,85 en manuales."""
    if not 0 < disponibilidad_maquina <= 1.0:
        raise ValueError("disponibilidad_maquina fuera de (0, 1]")
    parque: dict[str, int] = {}
    takt = Decimal(str(TAKT_NOMINAL_ENTRADAS_S))
    disp = Decimal(str(disponibilidad_maquina))
    for recurso, unidades_base in caso["parque"].items():
        if recurso in RECURSOS_MANUALES:
            parque[recurso] = unidades_base
            continue
        carga = Decimal(str(caso["carga_modelo_s"][recurso]))
        parque[recurso] = int(
            (carga / (takt * disp)).to_integral_value(rounding=ROUND_CEILING)
        )
    return parque


def _percentil(valores: list[float], p: float) -> float:
    """Calcula un percentil lineal simple sobre una lista no vacía."""
    if not valores:
        return 0.0
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return ordenados[0]
    pos = (len(ordenados) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return ordenados[lo]
    return ordenados[lo] + (ordenados[hi] - ordenados[lo]) * (pos - lo)


def _politica_escenario(parque: dict[str, int], esc: dict) -> Politica:
    """Construye la política estocástica con LeyFallo operativa solo en máquinas."""
    if esc["mttf_op_s"] is None:
        return Politica(cv_proceso=esc["cv_proceso"], mantenedores=MANTENEDORES)
    ley = LeyFallo(
        media_ttf_s=esc["mttf_op_s"],
        media_reparacion_s=esc["mttr_s"],
        max_fallos_por_unidad=100,
        reloj=RELOJ_OPERATIVO,
    )
    leyes = {
        recurso: ley for recurso in parque if recurso not in RECURSOS_MANUALES
    }
    return Politica(
        cv_proceso=esc["cv_proceso"],
        mantenedores=MANTENEDORES,
        leyes_por_recurso=leyes,
    )


def _resumir_corrida(
    parque: dict[str, int],
    salidas: list,
    ref_makespan_s: float,
) -> dict:
    """Calcula métricas de flujo de planta y KPI diagnósticos VDI 3423 / ISO 22400-2."""
    makespans = [r.base.makespan_s for r in salidas]
    fallos_tot = [float(r.fallos) for r in salidas]
    rep_tot_h = [r.reparacion_s / 3600.0 for r in salidas]
    esp_mant_h = [r.espera_mantenimiento_s / 3600.0 for r in salidas]

    # Cumplimiento de ritmo: terminar las 540 entradas por familia con retraso <= 5 % del makespan nominal.
    umbral_plazo_s = ref_makespan_s * 1.05
    cumple_plazo = sum(1 for t in makespans if t <= umbral_plazo_s)

    por_familia = {}
    for fam in det.FAMILIAS:
        estancias_medias = []
        estancias_p95 = []
        wips = []
        caudales_pzh = []
        for r in salidas:
            # Estancia individual por pieza terminada desde los intervalos de operación.
            t_piezas = []
            for (f_id, idx), ops in r.base.intervalos.items():
                if f_id != fam or not ops:
                    continue
                llegada_s = idx * TAKT_NOMINAL_ENTRADAS_S
                fin_s = max(tramo[2] for tramo in ops)
                t_piezas.append(fin_s - llegada_s)
            estancias_medias.append(statistics.fmean(t_piezas))
            estancias_p95.append(_percentil(t_piezas, 0.95))
            wips.append(sum(t_piezas) / r.base.makespan_s)
            caudales_pzh.append(r.base.terminadas[fam] * 3600.0 / r.base.makespan_s)
        est_media = estimar(estancias_medias)
        semi_est = (
            0.0 if est_media.ic95_sup is None else est_media.ic95_sup - est_media.media
        )
        por_familia[fam] = {
            "estancia_media_s": round(est_media.media, 3),
            "estancia_ic95_semi_s": round(semi_est, 3),
            "estancia_p95_s": round(statistics.fmean(estancias_p95), 3),
            "wip_medio_piezas": round(statistics.fmean(wips), 3),
            "caudal_medio_pzh": round(statistics.fmean(caudales_pzh), 3),
        }

    # KPI diagnósticos por estación (ISO 22400-2 y VDI 3423 como salida del DES).
    estaciones = {}
    for recurso, uds in parque.items():
        util_reloj = []
        disp_tec_vdi = []
        ef_tec_iso = []
        oee_diag = []
        fallos_rec = []
        for r in salidas:
            apt = r.base.proceso_s[recurso]
            aust = r.base.preparacion_s[recurso]
            t_op = apt + aust
            t_rep = r.reparacion_por_recurso_s.get(recurso, 0.0)
            t_esp = r.espera_mantenimiento_por_recurso_s.get(recurso, 0.0)
            t_av = t_rep + t_esp
            denom_reloj = r.base.makespan_s * uds
            util_reloj.append(t_op / denom_reloj if denom_reloj > 0 else 0.0)
            disp_vdi = t_op / (t_op + t_av) if (t_op + t_av) > 0 else 1.0
            disp_tec_vdi.append(disp_vdi)
            ef_iso = apt / (apt + t_av) if (apt + t_av) > 0 else 1.0
            ef_tec_iso.append(ef_iso)
            oee_diag.append(disp_vdi * CALIDAD_ETA)
            fallos_rec.append(float(r.fallos_por_recurso.get(recurso, 0)))
        estaciones[recurso] = {
            "unidades": uds,
            "es_maquina": recurso not in RECURSOS_MANUALES,
            "utilizacion_reloj_media": round(statistics.fmean(util_reloj), 4),
            "disponibilidad_tecnica_vdi3423": round(statistics.fmean(disp_tec_vdi), 5),
            "eficiencia_tecnica_iso22400": round(statistics.fmean(ef_tec_iso), 5),
            "oee_diagnostico_estacion": round(statistics.fmean(oee_diag), 5),
            "fallos_medios": round(statistics.fmean(fallos_rec), 3),
        }

    cuello = max(
        estaciones.items(), key=lambda kv: kv[1]["utilizacion_reloj_media"]
    )
    est_ms = estimar(makespans)
    semi_ms = 0.0 if est_ms.ic95_sup is None else est_ms.ic95_sup - est_ms.media
    return {
        "replicas": len(salidas),
        "makespan_medio_s": round(est_ms.media, 3),
        "makespan_ic95_semi_s": round(semi_ms, 3),
        "makespan_max_s": round(max(makespans), 3),
        "cumplimiento_plazo_5pct": f"{cumple_plazo}/{len(salidas)}",
        "tasa_cumplimiento_plazo_5pct": round(cumple_plazo / len(salidas), 4),
        "fallos_medios_planta": round(statistics.fmean(fallos_tot), 3),
        "reparacion_media_h": round(statistics.fmean(rep_tot_h), 4),
        "espera_mantenimiento_media_h": round(statistics.fmean(esp_mant_h), 4),
        "cuello_botella_reloj": {
            "recurso": cuello[0],
            "utilizacion_reloj_media": cuello[1]["utilizacion_reloj_media"],
        },
        "por_familia": por_familia,
        "estaciones": estaciones,
    }


def ejecutar_contraste(semilla: int = SEMILLA) -> dict:
    """Ejecuta la matriz comparativa parques × escenarios de disponibilidad."""
    caso = caso_referencia()
    rutas = caso["rutas"]
    llegadas = [
        det.Llegadas(familia, PIEZAS_POR_FAMILIA, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]

    parques = {
        "parque_base_F085": dict(caso["parque"]),
        "parque_estatico_996": parque_estatico_maquinas(caso, 0.996),
    }

    resultados_parques = {}
    for nombre_parque, parque in parques.items():
        # Referencia determinista del propio parque en reloj nominal.
        salidas_r0 = ejecutar(
            rutas,
            parque,
            llegadas,
            politica=_politica_escenario(parque, ESCENARIOS_DISPONIBILIDAD[0]),
            semilla=semilla,
            replicas=1,
            comprobar=True,
        )
        ref_makespan_s = salidas_r0[0].base.makespan_s
        esc_out = {
            "R0_nominal": _resumir_corrida(parque, salidas_r0, ref_makespan_s)
        }
        for esc in ESCENARIOS_DISPONIBILIDAD[1:]:
            salidas = ejecutar(
                rutas,
                parque,
                llegadas,
                politica=_politica_escenario(parque, esc),
                semilla=semilla,
                replicas=esc["replicas"],
                comprobar=False,
            )
            esc_out[esc["id"]] = _resumir_corrida(parque, salidas, ref_makespan_s)
        resultados_parques[nombre_parque] = {
            "total_puestos": sum(parque.values()),
            "parque": parque,
            "escenarios": esc_out,
        }

    diferencias_parque = {
        r: parques["parque_estatico_996"][r] - parques["parque_base_F085"][r]
        for r in parques["parque_base_F085"]
        if parques["parque_estatico_996"][r] != parques["parque_base_F085"][r]
    }

    return {
        "estado": "contraste_estocastico_disponibilidad_reloj_nominal",
        "criterio": (
            "Opción A aprobada por el alumno: retirar 0,85 como disponibilidad de máquina, "
            "simular sobre reloj nominal de entradas (66,908 s/entrada) con LeyFallo en "
            "reloj operativo (busy-time, VDI 3423) y contrastar el parque vigente (F_cap=0,85) "
            "frente al techo estático al 99,6 % antes de reabrir el layout U-50."
        ),
        "parametros_comunes": {
            "horas_anuales": HORAS_ANUALES,
            "demanda_buenas_por_familia": 300000,
            "entradas_anuales_por_familia": ENTRADAS_ANUALES,
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
            "takt_nominal_buenas_s": round(TAKT_NOMINAL_BUENAS_S, 6),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "piezas_por_familia_ventana": PIEZAS_POR_FAMILIA,
            "semilla": semilla,
            "replicas_estocasticas": REPLICAS,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "reloj_fallo": RELOJ_OPERATIVO,
            "politica_interrupcion": "preempt-resume",
            "recursos_manuales_sin_averia_cnc": sorted(RECURSOS_MANUALES),
        },
        "escenarios_definicion": list(ESCENARIOS_DISPONIBILIDAD),
        "diferencias_parque_estatico_996_vs_base": diferencias_parque,
        "resultados": resultados_parques,
        "limites": [
            "Ventana de 540 entradas/familia con arranque en vacío y vaciado completo (misma ventana base de campana.py); compara comportamiento relativo de parques y escenarios, no sustituye una simulación anual de 5.640 h con turnos y manutención física.",
            "MTTR (30/45/60 min) y MTTF_op son parámetros de escenario coherentes con A_T = 99,6 % (hipótesis base), 98,0 % (ZF Friedrichshafen AG 2022 §1.5.3 / VDI 3423) y 95,0 % (estrés de línea), no mediciones de taller.",
            "El OEE diagnóstico por estación se calcula como salida (A_T_real × η) sin factor P adicional, porque ATC, indexado y reglajes ya constan en la carga estándar (ISO 22400-2:2014).",
        ],
        "huellas_sha256": {
            ruta: hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
            for ruta in FUENTES_SHA256
        },
    }


def main() -> None:
    """Ejecuta el contraste, guarda el JSON canónico en SQLite y muestra resumen."""
    resultado = ejecutar_contraste()
    datos.save(
        ROOT / DESTINO,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print(f"Guardado en {DESTINO}")
    print("Diferencias parque_estatico_996 vs parque_base_F085:", resultado["diferencias_parque_estatico_996_vs_base"])
    for nombre_p, bloque in resultado["resultados"].items():
        print(f"\n=== {nombre_p} ({bloque['total_puestos']} puestos) ===")
        for esc_id, m in bloque["escenarios"].items():
            cul = m["por_familia"]["CUL"]
            tap = m["por_familia"]["TAP"]
            cig = m["por_familia"]["CIG"]
            print(
                f"  {esc_id:12s} | makespan={m['makespan_medio_s']:9.1f}s (max {m['makespan_max_s']:9.1f}s) "
                f"| plazo<=5%: {m['cumplimiento_plazo_5pct']:5s} "
                f"| fallos={m['fallos_medios_planta']:5.1f} "
                f"| cuello={m['cuello_botella_reloj']['recurso']}({m['cuello_botella_reloj']['utilizacion_reloj_media']*100:.1f}%) "
                f"| est(CUL/TAP/CIG)={cul['estancia_media_s']:.0f}/{tap['estancia_media_s']:.0f}/{cig['estancia_media_s']:.0f}s "
                f"| P95(CIG)={cig['estancia_p95_s']:.0f}s"
            )


if __name__ == "__main__":
    main()
