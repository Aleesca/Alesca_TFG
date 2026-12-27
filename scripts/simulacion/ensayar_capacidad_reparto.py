"""Capacidad del taller saturado con el reparto adoptado y con el antecedente.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto.py --nivel0
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto.py

``--adoptado`` y ``--con-bajas`` corren solo el reparto adoptado, el segundo descontando las bajas
netas del escenario de plazo.
"""

import argparse
import json
import statistics

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import paralelo
import piloto_integrado as piloto
import reparto as diseno
import validar_plazo_reparto as plazo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.resultados import estimar
from simulador import planta

DESTINO = "data/fabricacion/resultados/ensayo-capacidad-reparto-continua.json"
DESTINO_ADOPTADO = "data/fabricacion/resultados/capacidad-cobertura-continua-p08.json"
DESTINO_CON_BAJAS = "data/fabricacion/resultados/capacidad-cobertura-continua-bajas.json"
CADENCIA_ENTRADA = 62.0
SEMILLAS = ajuste.SEMILLAS
SEMILLAS_BAJAS = tuple(20261130 + i for i in range(20))
PIEZAS = 36_000
RESERVA_COMPARACION = 0.01
# Reparto y admisión de cada caso. ``actual`` es el antecedente: otro reparto y el cigüeñal en una
# sola zona.
CASOS = {
    "actual": (
        {
            "dotacion": {
                "recepcion_comun": 8,
                "CUL": 39,
                "lavado_culata": 2,
                "TAP": 13,
                "CIG": 17,
            },
            "zonas": dict.fromkeys(diseno.ZONA_POR_RECURSO, "CIG"),
        },
        54.1,
    ),
    "propuesto": ({"dotacion": diseno.DOTACION}, diseno.CADENCIA),
}


def ventana_h(piezas=PIEZAS):
    """Horas entre las que se mide el caudal: tras dos turnos y con la línea aún alimentada."""
    return 16, min(576, int(piezas / CADENCIA_ENTRADA / 8) * 8)


def correr_replica(semilla, piezas=PIEZAS, *, con_bajas=False, **cambios):
    """Satura el taller desde ALM-ENT con una semilla común; se invoca en proceso independiente.

    La cadencia sintética de saturación (62 pz/h) mantiene abastecido ALM-ENT sin simular
    camiones a 62 pz/h en OP-IN, por lo que omite el tramo de frontera OP-IN -> ALM-ENT
    (L-01/L-03A), que sí entra en los ensayos anuales a cadencia nominal.
    """
    if con_bajas:
        cambios["bajas_turnos"] = plazo.bajas_turnos(semilla)
    entradas = planta.entradas(
        cadencia=CADENCIA_ENTRADA, semilla=semilla, incluir_frontera_op_in=False, **cambios
    )
    resumen, _, _ = piloto._correr(
        entradas, piezas, ajuste.politica_nominal(entradas[1]), next(flujos(semilla, 1))
    )
    salidas = {round(fila["hora"]): fila["salidas"] for fila in resumen["cortes"]}
    inicio, fin = ventana_h(piezas)
    en_ventana = {f: salidas[fin][f] - salidas[inicio][f] for f in det.FAMILIAS}
    return {
        f: {"salidas_ventana": n, "caudal_pz_h": n / (fin - inicio)} for f, n in en_ventana.items()
    }


def correr_casos(casos, piezas, semillas, cadencia):
    """Corre con las mismas semillas cada caso, dado por sus cambios sobre la planta elegida."""
    with paralelo.abrir() as pool:
        futuros = {
            nombre: [pool.submit(correr_replica, s, piezas, **cambios) for s in semillas]
            for nombre, cambios in casos.items()
        }
        return {
            nombre: _resumir_caso(
                casos[nombre], piezas, semillas, [f.result() for f in replicas], cadencia
            )
            for nombre, replicas in futuros.items()
        }


def ic95_inf(valores):
    """Límite inferior del IC95 bilateral de la media (t de Student); valor único si n=1."""
    est = estimar(list(valores))
    return float(est.media if est.ic95_inf is None else est.ic95_inf)


def _resumir_caso(cambios, piezas, semillas, replicas, cadencia):
    """Caudal por familia y si sostiene la admisión con el IC95 inferior de la media."""
    por_familia = {}
    for f in sorted(det.FAMILIAS):
        valores = [replica[f]["caudal_pz_h"] for replica in replicas]
        por_familia[f] = {
            "media_semillas_pz_h": statistics.mean(valores),
            "minimo_semilla_pz_h": min(valores),
            "ic95_inf_pz_h": ic95_inf(valores),
        }
    margen = min(v["ic95_inf_pz_h"] for v in por_familia.values()) - cadencia
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    return {
        "dotacion_efectiva_motor": cambios["dotacion"],
        "zonas": {**diseno.ZONA_POR_RECURSO, **cambios.get("zonas", {})},
        "cadencia_entrada_saturada_pz_h": CADENCIA_ENTRADA,
        "cadencia_evaluacion_pz_h": cadencia,
        "piezas_por_familia": piezas,
        "ventana_evaluacion_h": ventana_h(piezas),
        "replicas": [
            {"semilla": s, "por_familia": r} for s, r in zip(semillas, replicas, strict=True)
        ],
        "resumen_por_familia": por_familia,
        "minimo_teorico_pz_h": {f: n / ajuste.HORAS for f, n in cupos.items()},
        "margen_minimo_sobre_admision_pz_h": margen,
        "sostiene_admision": margen >= 0,
        "criterio_admision": "ic95_inf_media >= cadencia",
        "reserva_comparacion": RESERVA_COMPARACION,
        "alcanza_reserva": margen >= 0
        and all(
            v["media_semillas_pz_h"] >= cadencia * (1 + RESERVA_COMPARACION)
            for v in por_familia.values()
        ),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nivel0", action="store_true", help="caso corto, sin guardar")
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--adoptado", action="store_true")
    modo.add_argument("--con-bajas", action="store_true")
    a = p.parse_args()
    piezas, semillas = (1800, SEMILLAS[:1]) if a.nivel0 else (PIEZAS, SEMILLAS)
    casos = CASOS
    if a.adoptado or a.con_bajas:
        cambios, cadencia = CASOS["propuesto"]
        casos = {"propuesto": (cambios | {"con_bajas": a.con_bajas}, cadencia)}
    filas = {}
    for nombre, (cambios, cadencia) in casos.items():
        filas |= correr_casos({nombre: cambios}, piezas, semillas, cadencia)
    if a.con_bajas:
        bajas = {"con_bajas": True, "escenario_bajas": plazo.ESCENARIO}
        destino, informe = DESTINO_CON_BAJAS, filas["propuesto"] | bajas
    elif a.adoptado:
        destino, informe = DESTINO_ADOPTADO, filas["propuesto"]
    else:
        destino, informe = DESTINO, {"semillas_comunes": semillas, "casos": filas}
    if not a.nivel0:
        datos.save(destino, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
