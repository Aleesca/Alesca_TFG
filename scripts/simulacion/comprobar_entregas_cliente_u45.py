"""Entregas de U-45-COM cita a cita: saldo de terminado, stock inicial y ocupación de ALM-PT.

No simula: recorre una serie de liberadas por hora de presencia. Los años guardados no conservan
esa serie, así que se usan una serie nominal y dos cotas deducidas de sus registros.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_entregas_cliente_u45.py
"""

from __future__ import annotations

import math
from bisect import bisect_left
from datetime import date, timedelta
from itertools import accumulate

import almacen_datos as datos
import cerrar_capacidad_u45 as cierre
import dimensionar_ajuste_minimo_u45 as ajuste
import modelo_rechazo_produccion as rechazo
from comprobar_jornada_muelles_u45 import citas_dia
from piloto_integrado_u45 import muestras_destructivas
from programacion_turnos_u45 import CALENDARIO_2025, construir_calendario_anual_2025

DESTINO = "data/fabricacion/resultados/entregas-cliente-u45.json"
FIABILIDAD = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json"
ENTREGAS_CLIENTE = "data/emplazamiento/entregas-cliente-2025.json"
PILOTO = "data/fabricacion/resultados/piloto-integrado-u45.json"
ENCAJE = "data/distribucion-planta/resultados/encaje-comercial.json"
SEMILLA = 20263041
PIEZAS_BASTIDOR = 12
BUENAS = rechazo.calcular()["buenas_por_familia"]
NOMBRES = {"CUL": "culata", "TAP": "tapa", "CIG": "cigüeñal"}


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
    saldos = [(hasta(t) - pedido[i + 1], t) for i, (t, _) in enumerate(citas)]
    saldo_min, instante = min(saldos)
    inicial = math.ceil(max(0, -saldo_min) / PIEZAS_BASTIDOR)

    retrasos, pico_cero, sin_servir, ultima_aplazada, servidas = [], 0, 0, None, 0
    for i, (t, _) in enumerate(citas):
        servicio = t
        if hasta(t) < pedido[i + 1]:
            hora = bisect_left(disponibles, pedido[i + 1])
            if hora > fin:
                sin_servir += 1
                continue
            servicio = max(t, hora)
            retrasos.append(servicio - t)
            ultima_aplazada = t
        pico_cero = max(pico_cero, hasta(servicio) - pedido[i])
        servidas = i + 1
    pico_cero = max(pico_cero, buenas[-1] - pedido[servidas])
    pico_inicial = max(
        inicial * PIEZAS_BASTIDOR + hasta(t) - pedido[i] for i, (t, _) in enumerate(citas)
    )
    final = buenas[-1] - pedido[-1]
    pico_inicial = max(pico_inicial, inicial * PIEZAS_BASTIDOR + final)

    return {
        "saldo_minimo_pz": saldo_min,
        "instante_saldo_minimo_h": instante,
        "stock_inicial_minimo_bastidores": inicial,
        "citas_aplazadas": len(retrasos) + sin_servir,
        "citas_sin_servir": sin_servir,
        "retraso_maximo_cita_h": max(retrasos, default=0.0),
        "ultima_cita_aplazada_h": ultima_aplazada,
        "pico_alm_pt_desde_cero_bastidores": math.ceil(pico_cero / PIEZAS_BASTIDOR),
        "pico_alm_pt_con_stock_inicial_bastidores": math.ceil(pico_inicial / PIEZAS_BASTIDOR),
        "saldo_final_desde_cero_pz": final,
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
    minutos = [
        v.cita for v in citas_dia() if v.flujo == "OUT" and v.familia == NOMBRES[familia]
    ]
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


def calcular():
    """Serie nominal y cotas de la semilla crítica y de los 59 años, en dos calendarios."""
    casos = datos.load(FIABILIDAD, pointer="/bloque_a_nominal_59/casos")
    meta = datos.load(FIABILIDAD, pointer="/meta")
    cupos, takt = meta["cupos_liberadas_nominal"], 3600 / meta["cadencia_pz_h"]
    critico = casos[f"c54.5_cov4_r100_s{SEMILLA}_bajas"]
    piloto = datos.load(PILOTO)
    nominal = piloto["nominal"]["arranque_y_vaciado"]
    cadencia_medida = piloto["entradas_pz_h"]
    retraso_nominal = {f: 24 - nominal[f]["salidas_24h"] / cadencia_medida for f in NOMBRES}
    vaciado_nominal = max(x["vaciado_desde_corte_h"] for x in nominal.values())
    pausa_s = cierre._calendario_anual_u45()["pausa_calendario_s"]
    fabrica = construir_calendario_anual_2025()["fechas_abiertas"]
    calendarios = {"fabrica_235": fabrica, "cliente_valladolid_235": dias_cliente()}
    calidad = rechazo.calcular()
    etas = {
        "eta_puntual": calidad["calidad_estimada"],
        "p_U": 1 - calidad["rechazo_limite_superior"],
    }
    series = {
        "nominal": (vaciado_nominal, retraso_nominal),
        "cota_inferior_semilla_critica": (
            critico["vaciado_agosto_h"],
            {f: retraso_maximo_acotado(critico, cupos[f], takt, pausa_s) for f in NOMBRES},
        ),
        # Liberación sin retraso (una hora antes, por el agrupado horario): cota de ocupación.
        "cota_superior_sin_retraso": (
            critico["vaciado_agosto_h"],
            dict.fromkeys(NOMBRES, -1.0),
        ),
    }
    resultados = {}
    for nombre, (vaciado, retrasos) in series.items():
        por_familia = {
            f: serie_retardada(cupos[f], takt, pausa_s, vaciado, retrasos[f]) for f in NOMBRES
        }
        resultados[nombre] = {
            "vaciado_agosto_h": vaciado,
            "retraso_flujo_h": retrasos,
            **{
                calendario: {
                    criterio: {
                        f: comprobar_entregas(
                            f, por_familia[f], citas_anuales(f, dias, fabrica, vaciado), eta
                        )
                        for f in NOMBRES
                    }
                    for criterio, eta in etas.items()
                }
                for calendario, dias in calendarios.items()
            },
        }

    # Stock que exige la cota inferior de liberadas sobre las liberaciones de la superior.
    inferior = resultados["cota_inferior_semilla_critica"]
    superior = resultados["cota_superior_sin_retraso"]
    stock, pico = "stock_inicial_minimo_bastidores", "pico_alm_pt_con_stock_inicial_bastidores"
    pico_cota = {
        calendario: {
            criterio: {
                f: superior[calendario][criterio][f][pico]
                - superior[calendario][criterio][f][stock]
                + inferior[calendario][criterio][f][stock]
                for f in NOMBRES
            }
            for criterio in etas
        }
        for calendario in calendarios
    }

    peor = {f: {"stock_inicial_minimo_bastidores": 0, "citas_aplazadas": 0} for f in NOMBRES}
    for clave, caso in casos.items():
        for f in NOMBRES:
            retraso = retraso_maximo_acotado(caso, cupos[f], takt, pausa_s)
            vaciado = caso["vaciado_agosto_h"]
            fila = comprobar_entregas(
                f,
                serie_retardada(cupos[f], takt, pausa_s, vaciado, retraso),
                citas_anuales(f, fabrica, fabrica, vaciado),
                etas["eta_puntual"],
            )
            if fila["stock_inicial_minimo_bastidores"] > peor[f]["stock_inicial_minimo_bastidores"]:
                peor[f] = {**fila, "caso": clave, "retraso_flujo_h": retraso}

    dia = 24 * meta["cadencia_pz_h"]
    return {
        "serie_temporal_guardada": False,
        "semilla_critica": SEMILLA,
        "cupos_liberadas": cupos,
        "demanda_diaria_pz": BUENAS / len(fabrica),
        "buenas_disponibles_dia_pz": {
            criterio: {
                f: dia * eta - muestras_destructivas(f, cupos[f]) / cupos[f] * dia
                for f in NOMBRES
            }
            for criterio, eta in etas.items()
        },
        "buenas_menos_demanda_al_cerrar_el_ano_pz": {
            criterio: {
                f: math.floor(cupos[f] * eta) - muestras_destructivas(f, cupos[f]) - BUENAS
                for f in NOMBRES
            }
            for criterio, eta in etas.items()
        },
        "alm_pt_huecos_por_familia": datos.load(
            ENCAJE, pointer="/programa_comercial/alm_pt/capacidad_bastidores"
        )
        // len(NOMBRES),
        "series": resultados,
        "pico_alm_pt_cota_semilla_critica_bastidores": pico_cota,
        "peor_cota_de_59_anos_fabrica_eta_puntual": peor,
    }


def main():
    """Publica el resultado y lo resume por consola."""
    informe = calcular()
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    for clave in (
        "demanda_diaria_pz",
        "buenas_disponibles_dia_pz",
        "buenas_menos_demanda_al_cerrar_el_ano_pz",
        "alm_pt_huecos_por_familia",
        "pico_alm_pt_cota_semilla_critica_bastidores",
    ):
        print(clave, informe[clave])
    for nombre, serie in informe["series"].items():
        print(nombre, serie["vaciado_agosto_h"], serie["retraso_flujo_h"])
        for calendario in ("fabrica_235", "cliente_valladolid_235"):
            for criterio, familias in serie[calendario].items():
                for f, fila in familias.items():
                    print(" ", calendario, criterio, f, fila)
    print(informe["peor_cota_de_59_anos_fabrica_eta_puntual"])


if __name__ == "__main__":
    main()
