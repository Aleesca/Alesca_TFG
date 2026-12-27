"""Entregas cita a cita: saldo de terminado, stock inicial y ocupación de ALM-PT.

No simula: recorre una serie de liberadas por hora de presencia. Los años de la campaña no conservan
esa serie, así que se acota con el mayor retraso de flujo deducido de sus registros. Los de
``ensayar_recorridos_y_preventivo.py`` y las averías previas a agosto sí la guardan y fijan la
reserva con el calendario del cliente.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_entregas_cliente.py
"""

from __future__ import annotations

import json
import math
from bisect import bisect_left
from datetime import date, timedelta
from itertools import accumulate

import almacen_datos as datos
import cerrar_capacidad as cierre
import dimensionar_ajuste_minimo as ajuste
import modelo_rechazo_produccion as rechazo
from comprobar_jornada_muelles import citas_dia
from piloto_integrado import muestras_destructivas
from programa_anual import PIEZAS_BASTIDOR
from programacion_turnos import CALENDARIO_2025, construir_calendario_anual_2025

DESTINO = "data/fabricacion/resultados/entregas-cliente.json"
FIABILIDAD = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua.json"
ANOS_CON_SERIE = (
    "data/fabricacion/resultados/fase2-huecos.json",
    "data/fabricacion/resultados/averias-preagosto.json",
)
# Avería temprana: toda la producción del año sale este tiempo más tarde, sin recuperarlo.
RETRASO_AVERIA_H = 24
ENTREGAS_CLIENTE = "data/emplazamiento/entregas-cliente-2025.json"
ENCAJE = "data/distribucion-planta/resultados/encaje-comercial.json"
BUENAS = rechazo.calcular()["buenas_por_familia"]
NOMBRES = {"CUL": "culata", "TAP": "tapa", "CIG": "cigüeñal"}


def peores_semillas(n):
    """Las ``n`` semillas de la campaña guardada con menos margen, de menor a mayor."""
    casos = datos.load(FIABILIDAD, pointer="/bloque_a_nominal_59/casos")
    claves = sorted(casos, key=lambda c: casos[c]["margen_h"])[:n]
    return tuple(int(c.removesuffix("_bajas").rsplit("_s", 1)[1]) for c in claves)


def semillas_cola_maxima(n=1):
    """Las ``n`` semillas del Bloque A con mayor pico simultáneo en ALM-ENT."""
    casos = datos.load(FIABILIDAD, pointer="/bloque_a_nominal_59/casos")
    claves = sorted(
        casos,
        key=lambda c: (
            casos[c].get("espera_alm_ent_simultanea_max")
            if casos[c].get("espera_alm_ent_simultanea_max") is not None
            else casos[c]["espera_alm_ent_max"]
        ),
        reverse=True,
    )[:n]
    return tuple(int(c.removesuffix("_bajas").rsplit("_s", 1)[1]) for c in claves)


def comprobar_entregas(familia, liberadas_por_hora, citas, eta):
    """Cruza la serie de una familia con sus citas, servidas en orden y con bastidores completos.

    ``liberadas_por_hora[h]`` son las piezas liberadas en la hora de presencia ``[h, h+1)``,
    utilizables desde ``h+1``. ``citas`` da ``(hora_de_presencia, bastidores)`` en orden.
    Las buenas son ``eta`` de las liberadas menos las muestras destructivas.
    """
    liberadas = [0, *accumulate(liberadas_por_hora)]
    buenas = [math.floor(n * eta) - muestras_destructivas(familia, n) for n in liberadas]
    fin = len(liberadas) - 1
    disponibles = list(accumulate(buenas, max))  # primera hora en que se alcanza una cifra

    def hasta(hora):
        return buenas[min(int(hora), fin)]

    pedido = [0, *accumulate(n * PIEZAS_BASTIDOR for _, n in citas)]
    saldo_min = min(hasta(t) - pedido[i + 1] for i, (t, _) in enumerate(citas))
    inicial = math.ceil(max(0, -saldo_min) / PIEZAS_BASTIDOR)

    retrasos, sin_servir = [], 0
    for i, (t, _) in enumerate(citas):
        if hasta(t) < pedido[i + 1]:
            hora = bisect_left(disponibles, pedido[i + 1])
            if hora > fin:
                sin_servir += 1
            else:
                retrasos.append(max(t, hora) - t)
    pico = inicial * PIEZAS_BASTIDOR + max(
        buenas[-1] - pedido[-1], *(hasta(t) - pedido[i] for i, (t, _) in enumerate(citas))
    )
    return {
        "stock_inicial_minimo_bastidores": inicial,
        "citas_aplazadas": len(retrasos) + sin_servir,
        "citas_sin_servir": sin_servir,
        "retraso_maximo_cita_h": max(retrasos, default=0.0),
        "pico_alm_pt_con_stock_inicial_bastidores": math.ceil(pico / PIEZAS_BASTIDOR),
    }


def serie_desde_fines(fines_s, pausa_s, vaciado_h):
    """Liberadas por hora de presencia a partir de los fines (s) de una familia en una trayectoria."""
    horas = [int(ajuste.horas_de_presencia(t, pausa_s, vaciado_h)) for t in fines_s]
    serie = [0] * (max(horas) + 1)
    for h in horas:
        serie[h] += 1
    return serie


def serie_retardada(cupo, takt, pausa_s, vaciado_h, retraso_h):
    """Cada entrada admitida al takt se libera ``retraso_h`` horas de presencia después."""
    inicio, fin = pausa_s
    fines = []
    for k in range(cupo):
        t = k * takt
        t += fin - inicio if t >= inicio else 0.0
        fines.append(max(0.0, ajuste.horas_de_presencia(t, pausa_s, vaciado_h) + retraso_h))
    serie = [0] * (int(max(fines)) + 1)
    for h in fines:
        serie[int(h)] += 1
    return serie


def retraso_maximo_acotado(caso, cupo, takt, pausa_s):
    """Cota del retraso de flujo de cualquier pieza, deducida de la holgura guardada del año."""
    inicio, fin = pausa_s
    t = (cupo - 1) * takt
    t += fin - inicio if t >= inicio else 0.0
    ultima = ajuste.horas_de_presencia(t, pausa_s, caso["vaciado_agosto_h"])
    return ajuste.HORAS - caso["holgura_sobre_retraso_maximo_h"] - ultima


def dias_cliente():
    """Entregas de lunes a viernes de Valladolid 2025 con suspensión del 1 al 21 de agosto."""
    calendario = datos.load(CALENDARIO_2025)
    cliente = datos.load(ENTREGAS_CLIENTE)
    festivos = {*calendario["regiones"][cliente["region_cliente"]], *cliente["festivos_locales"]}
    cierre_ini, cierre_fin = calendario["cierres"]["BASE"]
    dias = (date(2025, 1, 1) + timedelta(days=i) for i in range(365))
    return [
        d.isoformat()
        for d in dias
        if d.weekday() < 5
        and d.isoformat() not in festivos
        and not cierre_ini <= d.isoformat() <= cierre_fin
    ]


def citas_anuales(familia, dias_entrega, dias_fabrica, vaciado_h):
    """Cinco citas OUT por día, en horas de presencia; la carga reparte el año en bastidores."""
    minutos = [v.cita for v in citas_dia() if v.flujo == "OUT" and v.familia == NOMBRES[familia]]
    total, n = BUENAS // PIEZAS_BASTIDOR, len(dias_entrega) * len(minutos)
    abiertos = set(dias_fabrica)
    citas, hechos = [], 0
    for dia in dias_entrega:
        previos = bisect_left(dias_fabrica, dia)
        base = 24 * previos + (vaciado_h if dia > "2025-08-01" else 0.0)
        for minuto in minutos:
            # Sin producción ese día, la presencia no avanza.
            hora = base + (minuto / 60 if dia in abiertos else 0.0)
            i = len(citas) + 1
            acumulado = (i * total + n // 2) // n
            citas.append((hora, acumulado - hechos))
            hechos = acumulado
    return citas


def reserva_series(anos, dias, fabrica, eta, retraso_h=0):
    """Reserva por familia que evita aplazar citas en todos los ``anos`` y pico de ALM-PT con ella."""
    familias = {}
    for f in NOMBRES:
        filas = []
        for clave, ano in anos.items():
            serie = [0] * retraso_h + [int(n) for n in ano["liberadas_por_hora_pz"][f].split()]
            citas = citas_anuales(f, dias, fabrica, ano["vaciado_agosto_h"])
            filas.append(comprobar_entregas(f, serie, citas, eta) | {"caso": clave})
        familias[f] = filas
    stock, pico = "stock_inicial_minimo_bastidores", "pico_alm_pt_con_stock_inicial_bastidores"
    peor = {f: max(filas, key=lambda x: x[stock]) for f, filas in familias.items()}
    comun = max(x[stock] for x in peor.values())
    return {
        "anos": len(anos),
        "reserva_comun_bastidores": comun,
        "por_familia": {
            f: {"reserva_bastidores": x[stock], "caso": x["caso"]} for f, x in peor.items()
        },
        "pico_alm_pt_con_reserva_comun_bastidores": max(
            x[pico] - x[stock] + comun for filas in familias.values() for x in filas
        ),
    }


def calcular():
    """Cota de la semilla crítica en dos calendarios y peor cota de los 59 años."""
    casos = datos.load(FIABILIDAD, pointer="/bloque_a_nominal_59/casos")
    meta = datos.load(FIABILIDAD, pointer="/meta")
    cupos, takt = meta["cupos_liberadas_nominal"], 3600 / meta["cadencia_pz_h"]
    pausa_s = cierre._calendario_anual()["pausa_calendario_s"]
    fabrica = construir_calendario_anual_2025()["fechas_abiertas"]
    calendarios = {"fabrica_235": fabrica, "cliente_valladolid_235": dias_cliente()}
    eta = rechazo.calcular()["calidad_estimada"]

    def comprobar(f, caso, retraso_h, dias):
        vaciado = caso["vaciado_agosto_h"]
        serie = serie_retardada(cupos[f], takt, pausa_s, vaciado, retraso_h)
        return comprobar_entregas(f, serie, citas_anuales(f, dias, fabrica, vaciado), eta)

    critico = min(casos.values(), key=lambda c: c["margen_h"])
    retrasos = {f: retraso_maximo_acotado(critico, cupos[f], takt, pausa_s) for f in NOMBRES}
    inferior = {
        c: {f: comprobar(f, critico, retrasos[f], dias) for f in NOMBRES}
        for c, dias in calendarios.items()
    }
    # Stock que exige la cota inferior de liberadas sobre las liberaciones sin retraso, que acotan la
    # ocupación (retraso de una hora negativa por el agrupado horario).
    stock, pico = "stock_inicial_minimo_bastidores", "pico_alm_pt_con_stock_inicial_bastidores"
    pico_cota = {}
    for c, dias in calendarios.items():
        superior = {f: comprobar(f, critico, -1.0, dias) for f in NOMBRES}
        pico_cota[c] = {
            f: superior[f][pico] - superior[f][stock] + inferior[c][f][stock] for f in NOMBRES
        }

    def peor_ano(f):
        filas = []
        for clave, caso in casos.items():
            retraso = retraso_maximo_acotado(caso, cupos[f], takt, pausa_s)
            filas.append(
                comprobar(f, caso, retraso, fabrica) | {"caso": clave, "retraso_flujo_h": retraso}
            )
        return max(filas, key=lambda x: x[stock])

    anos = {
        k: ano
        for destino in ANOS_CON_SERIE
        for k, ano in datos.load(destino, pointer="/casos").items()
    }
    con_serie = {
        c: {
            "simulados": reserva_series(anos, dias, fabrica, eta),
            f"retraso_de_{RETRASO_AVERIA_H}h_desde_el_inicio": reserva_series(
                anos, dias, fabrica, eta, RETRASO_AVERIA_H
            ),
        }
        for c, dias in calendarios.items()
    }

    dia = 24 * meta["cadencia_pz_h"]
    return {
        "demanda_diaria_pz": BUENAS / len(fabrica),
        "buenas_disponibles_dia_pz": {
            f: dia * eta - muestras_destructivas(f, cupos[f]) / cupos[f] * dia for f in NOMBRES
        },
        "alm_pt_huecos_por_familia": datos.load(
            ENCAJE, pointer="/programa_comercial/alm_pt/capacidad_bastidores"
        )
        // len(NOMBRES),
        "series": {
            "cota_inferior_semilla_critica": {
                "vaciado_agosto_h": critico["vaciado_agosto_h"],
                "retraso_flujo_h": retrasos,
                **inferior,
            }
        },
        "pico_alm_pt_cota_semilla_critica_bastidores": pico_cota,
        "reserva_con_series_simuladas": con_serie,
        "peor_cota_de_59_anos_fabrica_eta_puntual": {f: peor_ano(f) for f in NOMBRES},
    }


def main():
    """Publica el resultado y lo muestra."""
    informe = calcular()
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
