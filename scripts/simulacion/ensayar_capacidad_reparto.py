"""Ensayo de capacidad de repartos alternativos con semillas comunes.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto.py --nivel0
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto.py
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import piloto_integrado as piloto
import reparto as diseno
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos
from simulador import planta

DESTINO = "data/fabricacion/resultados/ensayo-capacidad-reparto.json"
DESTINO_NIVEL0 = "data/fabricacion/resultados/ensayo-capacidad-reparto-nivel0.json"
DESTINO_PERSONALIZADO = (
    "data/fabricacion/resultados/ensayo-capacidad-reparto-personalizado.json"
)
DESTINO_CONTINUA = (
    "data/fabricacion/resultados/capacidad-cobertura-continua-p08.json"
)
DESTINO_REPARTO_CONTINUA = (
    "data/fabricacion/resultados/ensayo-capacidad-reparto-continua.json"
)
CADENCIA_ENTRADA = 62.0
SEMILLAS = ajuste.SEMILLAS
RESERVA_COMPARACION = 0.01
VENTANA_INICIO_H = 16
# ``actual`` es el antecedente: otro reparto y el cigüeñal en una sola zona.
REPARTOS = {
    "actual": {
        "recepcion_comun": 8,
        "CUL": 39,
        "lavado_culata": 2,
        "TAP": 13,
        "CIG": 17,
    },
    "propuesto": diseno.DOTACION,
}
ZONAS = {"actual": dict.fromkeys(diseno.ZONA_POR_RECURSO, "CIG")}


def _correr_replica(semilla, piezas, ventana_h, **cambios):
    """Satura el taller desde ALM-ENT con una semilla común; se invoca en proceso independiente.

    La cadencia sintética de saturación (62 pz/h) mantiene abastecido ALM-ENT sin simular
    camiones a 62 pz/h en OP-IN, por lo que omite el tramo de frontera OP-IN -> ALM-ENT
    (L-01/L-03A), que sí entra en los ensayos anuales a cadencia nominal.
    """
    entradas = planta.entradas(
        cadencia=CADENCIA_ENTRADA,
        semilla=semilla,
        incluir_frontera_op_in=False,
        **cambios,
    )
    resumen, _, _ = piloto._correr(
        entradas,
        piezas,
        ajuste.politica_nominal(entradas[1]),
        next(flujos(semilla, 1)),
    )
    cortes = {round(fila["hora"]): fila for fila in resumen["cortes"]}
    inicio, fin = ventana_h
    if inicio not in cortes or fin not in cortes:
        raise RuntimeError(f"No se obtuvieron cortes completos en {inicio} y {fin} h")
    por_familia = {
        familia: {
            "salidas_ventana": cortes[fin]["salidas"][familia]
            - cortes[inicio]["salidas"][familia],
            "caudal_pz_h": (
                cortes[fin]["salidas"][familia] - cortes[inicio]["salidas"][familia]
            )
            / (fin - inicio),
        }
        for familia in det.FAMILIAS
    }
    return semilla, por_familia


def correr_caso(
    nombre: str,
    reparto: dict[str, int],
    piezas: int,
    semillas: tuple[int, ...],
    *,
    cadencia_evaluacion: float,
    zonas: dict[str, str] | None = None,
):
    """Corre las réplicas emparejadas y devuelve solo el resultado de capacidad."""
    return correr_casos(
        {nombre: reparto},
        piezas,
        semillas,
        cadencia_evaluacion=cadencia_evaluacion,
        zonas=zonas,
        procesos=len(semillas),
    )[nombre]


def correr_casos(
    casos: dict[str, dict[str, int]],
    piezas: int,
    semillas: tuple[int, ...],
    *,
    cadencia_evaluacion: float,
    zonas: dict[str, str] | None = None,
    procesos: int,
):
    """Reparte todos los pares caso y semilla en una sola cola de procesos."""
    if not casos:
        return {}
    fin_h = min(576, int(piezas / CADENCIA_ENTRADA / 8) * 8)
    if fin_h <= VENTANA_INICIO_H:
        raise ValueError("El ensayo necesita llegadas hasta al menos la hora 24")
    ventana_h = (VENTANA_INICIO_H, fin_h)
    resultados = {nombre: {} for nombre in casos}
    with ProcessPoolExecutor(max_workers=procesos) as executor:
        futuros = {
            executor.submit(
                _correr_replica, semilla, piezas, ventana_h, dotacion=reparto, zonas=zonas
            ): nombre
            for nombre, reparto in casos.items()
            for semilla in semillas
        }
        for futuro in as_completed(futuros):
            semilla, por_familia = futuro.result()
            resultados[futuros[futuro]][semilla] = por_familia
    return {
        nombre: _resumir_caso(
            reparto, zonas, piezas, semillas, ventana_h,
            resultados[nombre], cadencia_evaluacion,
        )
        for nombre, reparto in casos.items()
    }


# Cuantil bilateral t_{0.975, gl} para gl = n - 1 (n = 2..30); normal 1,96 para n > 30.
_T_975 = {
    1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706,
    6: 2.4469, 7: 2.3646, 8: 2.3060, 9: 2.2622, 10: 2.2281,
    11: 2.2010, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314,
    16: 2.1199, 17: 2.1098, 18: 2.1009, 19: 2.0930, 20: 2.0860,
    21: 2.0796, 22: 2.0739, 23: 2.0687, 24: 2.0639, 25: 2.0595,
    26: 2.0555, 27: 2.0518, 28: 2.0484, 29: 2.0452,
}
SEMILLAS_BAJAS = tuple(20261130 + i for i in range(20))


def ic95_inf(valores):
    """Límite inferior del IC95 bilateral de la media (t de Student); valor único si n=1."""
    n = len(valores)
    if n <= 1:
        return float(valores[0])
    media = statistics.mean(valores)
    sd = statistics.stdev(valores)
    t = _T_975.get(n - 1, 1.96)
    return media - t * sd / math.sqrt(n)


def _resumir_caso(
    reparto, zonas, piezas, semillas, ventana_h, resultados, cadencia_evaluacion
):
    replicas = [
        {"semilla": semilla, "por_familia": resultados[semilla]} for semilla in semillas
    ]
    familias = sorted({f for replica in replicas for f in replica["por_familia"]})
    resumen_familia = {}
    for familia in familias:
        valores = [replica["por_familia"][familia]["caudal_pz_h"] for replica in replicas]
        resumen_familia[familia] = {
            "media_semillas_pz_h": statistics.mean(valores),
            "minimo_semilla_pz_h": min(valores),
            "ic95_inf_pz_h": ic95_inf(valores),
        }
    return {
        "dotacion_efectiva_motor": dict(reparto),
        "zonas": {**diseno.ZONA_POR_RECURSO, **(zonas or {})},
        "regimen_pausas": "cobertura_continua",
        "politica": f"máquinas A_T={100 * piloto.CASO_BASE['disponibilidad_objetivo']:g} % del contraste anual cov4; preventivo cov4 con las máquinas paradas, reparto mecánico 70/30",
        "cadencia_entrada_saturada_pz_h": CADENCIA_ENTRADA,
        "cadencia_evaluacion_pz_h": cadencia_evaluacion,
        "piezas_por_familia": piezas,
        "ventana_evaluacion_h": list(ventana_h),
        "replicas": replicas,
        "resumen_por_familia": resumen_familia,
        **diagnostico(resumen_familia, cadencia_evaluacion),
    }


def diagnostico(resumen, cadencia, reserva=RESERVA_COMPARACION):
    """Sostiene admisión si el límite inferior del IC95 de la media supera la cadencia."""
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    margen = min(
        v.get("ic95_inf_pz_h", v["minimo_semilla_pz_h"]) for v in resumen.values()
    ) - cadencia
    return {
        "minimo_teorico_pz_h": {f: n / ajuste.HORAS for f, n in cupos.items()},
        "margen_minimo_sobre_admision_pz_h": margen,
        "sostiene_admision": margen >= 0,
        "criterio_admision": "ic95_inf_media >= cadencia",
        "reserva_comparacion": reserva,
        "alcanza_reserva": margen >= 0
        and all(
            v["media_semillas_pz_h"] >= cadencia * (1 + reserva)
            for v in resumen.values()
        ),
    }


def ejecutar(
    *,
    piezas: int,
    semillas: tuple[int, ...],
    casos: tuple[str, ...],
    destino=DESTINO_REPARTO_CONTINUA,
):
    if piezas < 1800:
        raise ValueError("Se necesitan al menos 1.800 entradas por familia")
    if not semillas:
        raise ValueError("Se necesita al menos una semilla")
    informe = {
        "metodo": "dimensionar_ajuste_minimo.simular_anual: entradas cov4; piloto_integrado._correr: motor",
        "semillas_comunes": list(semillas),
        "casos": {},
    }
    for nombre in casos:
        informe["casos"][nombre] = correr_caso(
            nombre,
            REPARTOS[nombre],
            piezas,
            semillas,
            cadencia_evaluacion=54.1 if nombre == "actual" else diseno.CADENCIA,
            zonas=ZONAS.get(nombre),
        )
    if destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite escritura con cobertura continua"
        )
    if destino == DESTINO_REPARTO_CONTINUA and (
        piezas != 36000 or semillas != SEMILLAS or set(casos) != set(REPARTOS)
    ):
        destino = DESTINO_PERSONALIZADO
    datos.save(destino, informe, ensure_ascii=False, indent=2)
    return informe


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--nivel0",
        action="store_true",
        help="caso mínimo completo; usa clave temporal que se retira al terminar",
    )
    p.add_argument("--piezas", type=int, default=36_000, help="entradas por familia")
    p.add_argument("--semillas", type=int, nargs="+", default=SEMILLAS)
    p.add_argument(
        "--casos", choices=tuple(REPARTOS), nargs="+", default=tuple(REPARTOS)
    )
    p.add_argument(
        "--reparto-json",
        type=Path,
        help="reparto personalizado por grupo, útil para barrido de ausencias",
    )
    p.add_argument(
        "--zonas-json",
        type=Path,
        help="objeto JSON recurso -> grupo para zonas personalizadas",
    )
    p.add_argument("--cadencia-evaluacion", type=float, default=54.1)
    p.add_argument(
        "--continua",
        action="store_true",
        help="reparto adoptado con cobertura continua; guarda en capacidad-cobertura-continua-p08.json",
    )
    a = p.parse_args()
    if a.reparto_json:
        reparto = json.loads(a.reparto_json.read_text(encoding="utf-8"))
        zonas = (
            json.loads(a.zonas_json.read_text(encoding="utf-8"))
            if a.zonas_json
            else None
        )
        semillas = (a.semillas[0],) if a.nivel0 else tuple(a.semillas)
        piezas = 1800 if a.nivel0 else a.piezas
        fila = correr_caso(
            "personalizado",
            reparto,
            piezas,
            semillas,
            cadencia_evaluacion=a.cadencia_evaluacion,
            zonas=zonas,
        )
        informe = {"casos": {"personalizado": fila}, "semillas_comunes": list(semillas)}
        destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_PERSONALIZADO
        datos.save(destino, informe, ensure_ascii=False, indent=2)
    elif a.continua:
        destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_CONTINUA
        informe = ejecutar(
            piezas=1800 if a.nivel0 else a.piezas,
            semillas=(a.semillas[0],) if a.nivel0 else tuple(a.semillas),
            casos=("propuesto",),
            destino=destino,
        )
        if not a.nivel0:
            informe = informe["casos"]["propuesto"]
            datos.save(destino, informe, ensure_ascii=False, indent=2)
    else:
        destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_REPARTO_CONTINUA
        informe = ejecutar(
            piezas=1800 if a.nivel0 else a.piezas,
            semillas=(a.semillas[0],) if a.nivel0 else tuple(a.semillas),
            casos=tuple(a.casos),
            destino=destino,
        )
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    if a.nivel0:
        datos.unlink(DESTINO_NIVEL0)


if __name__ == "__main__":
    main()
