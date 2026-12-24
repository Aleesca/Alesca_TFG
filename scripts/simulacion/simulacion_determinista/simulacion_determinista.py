"""Simulación determinista de las rutas de culata, tapa y cigüeñal.

Es el motor de la planta sin variación ni averías. Los tiempos salen de los
registros que leen ``vista_entradas_fabricacion`` y ``vista_balance_fabricacion``.

La corrida de contraste no adopta como dato de planta el transporte, el tamaño
de los buffers, la mano de obra, el laboratorio, el rechazo, ``OP-95`` ni el
enfriamiento exterior de ``OP-80``. La preparación se cobra una vez por lote
de piezas en cada grupo, con contador de planta: 9.000 no es múltiplo de
unidades por lote, y un contador por máquina cambiaría los segundos por pieza.
"""

from __future__ import annotations

from pathlib import Path

import almacen_datos as datos
from simulador.motor import FAMILIAS, Llegadas, Paso, Suboperacion, simular

ROOT = Path(__file__).resolve().parents[3]
CUL = "data/fabricacion/tiempos-ruta-estudio.json"
TAP = "data/fabricacion/resultados/balance-tapa.json"
CIG = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
RECUENTO = "data/fabricacion/resultados/recuento-puestos.json"

ENTRADAS_CONTRASTE = 9000
def construir_referencia(raiz: Path | None = None):
    """Lee el parque condicionado y separa los amarres que el registro agrupa."""
    raiz = ROOT if raiz is None else raiz
    culata = datos.load(raiz / CUL)
    tapa = datos.load(raiz / TAP)
    ciguenal = datos.load(raiz / CIG)
    recuento = datos.load(raiz / RECUENTO)
    programa = ciguenal["programa"]
    if programa["horas_nominales_anuales"] != recuento["horas_nominales_comunes"]:
        raise ValueError("Los calendarios no comparten apertura")
    intervalo = (
        programa["horas_nominales_anuales"]
        * 3600
        / programa["entradas_anuales_hipotesis"]
    )
    por_id = {op["id"]: op for op in culata["operaciones"]}
    grupos = recuento["preparaciones_culata_hipotesis"]

    def culata_paso(ids, recurso):
        ops = [por_id[identificador] for identificador in ids]
        grupo = next(item for item in grupos if item["operaciones"] == ids)
        if grupo["recurso"] != recurso:
            raise ValueError(recurso)
        sub = Suboperacion(
            "+".join(ids),
            sum(op["ocupacion_s_ciclo"] for op in ops),
            grupo["preparacion_s_lote"],
            grupo["piezas_lote_preparacion"],
            f"{recurso}:{grupo['caso']}",
        )
        return Paso(recurso, 1, (sub,))

    escenario = next(
        item for item in tapa["comparativa_escenarios_TAP_01"] if item["escenario"] == 1
    )
    if escenario["estado"] != "escenario_activo_validado_des":
        raise ValueError("TAP-01 E1 no figura como escenario activo validado")
    lote_tapa = tapa["campana_preparacion_piezas_hipotesis"]
    finales = {op["id"]: op for op in tapa["operaciones_finales_hipotesis"]}

    def tapa_paso(identificador):
        if identificador == "TAP-01":
            recurso, piezas = "centro_tapa", 1
            proceso = escenario["ciclo_s"]
            preparacion = tapa["preparacion_centro_s_campana"]
        else:
            op = finales[identificador]
            recurso, piezas = op["recurso"], op["piezas_ciclo"]
            proceso = op["ciclo_s"]
            preparacion = op["preparacion_s_campana"]
        sub = Suboperacion(
            identificador, proceso, preparacion, lote_tapa, f"tapa:{identificador}"
        )
        return Paso(recurso, piezas, (sub,))

    operaciones = {op["op"]: op for op in ciguenal["operaciones"]}

    def cig_paso(*ids):
        ops = [operaciones[identificador] for identificador in ids]
        recurso = ops[0]["recurso"]
        piezas = ops[0]["piezas_simultaneas"]
        if any(
            op["recurso"] != recurso or op["piezas_simultaneas"] != piezas for op in ops
        ):
            raise ValueError(f"Operaciones incompatibles en un mismo paso: {ids}")
        subs = tuple(
            Suboperacion(
                op["op"],
                op["ciclo_estacion_s"],
                op["prep_lote_s"],
                op["lote_prep"],
                f"{recurso}:{op['op']}",
            )
            for op in ops
        )
        return Paso(recurso, piezas, subs)

    parque = {
        puesto["recurso"]: puesto["unidades_con_calidad_y_disponibilidad_hipotesis"]
        for puesto in recuento["puestos"]
    }
    for puesto in ciguenal["puestos_funcionales"]:
        parque[puesto["recurso"]] = puesto["unidades_condicionadas_eta_A"]
    rutas = {
        "CUL": (
            culata_paso(["CUL-R"], "recepcion"),
            culata_paso(["CUL-01.1"], "centro_culata"),
            culata_paso(["CUL-01.2", "CUL-01.3", "CUL-01.4"], "centro_culata"),
            culata_paso(["CUL-01.5G", "CUL-01.5C"], "centro_culata"),
            culata_paso(["CUL-02"], "banco_culata"),
            culata_paso(["CUL-03"], "lavadora_culata"),
            culata_paso(["CUL-04"], "metrologia_culata"),
        ),
        "TAP": tuple(
            tapa_paso(op) for op in ("TAP-R", "TAP-01", "TAP-02", "TAP-03", "TAP-04")
        ),
        "CIG": (
            cig_paso("OP-10"),
            cig_paso("OP-20"),
            cig_paso("OP-30", "OP-40", "OP-50"),
            *(cig_paso(f"OP-{n}") for n in range(60, 141, 10)),
        ),
    }
    return {
        "intervalo_s": intervalo,
        "entradas_anuales": programa["entradas_anuales_hipotesis"],
        "rutas": rutas,
        "parque": parque,
        "carga_modelo_s": _cargas_modelo(rutas),
        "carga_publicada_s": _cargas_publicadas(recuento, ciguenal),
        "espera_tapa_publicada_s": tapa["residencia_fisica_serie_s"][
            "TAP_03_espera_formacion_lote_3_intervalos_s"
        ],
        "estado_tap01": escenario["estado"],
    }


def _cargas_modelo(rutas):
    """Suma por recurso la carga equivalente con proceso y preparación prorrateados."""
    cargas = {}
    for ruta in rutas.values():
        for paso in ruta:
            for sub in paso.suboperaciones:
                cargas[paso.recurso] = cargas.get(paso.recurso, 0.0) + (
                    sub.proceso_s / paso.piezas_ciclo
                    + sub.preparacion_s / sub.lote_preparacion
                )
    return cargas


def _cargas_publicadas(recuento, ciguenal):
    """Reúne las cargas por recurso de los registros de las tres familias."""
    cargas = {
        puesto["recurso"]: puesto["residencia_equivalente_s_pieza"]
        for puesto in recuento["puestos"]
    }
    for puesto in ciguenal["puestos_funcionales"]:
        cargas[puesto["recurso"]] = puesto["carga_equivalente_s_pieza"]
    return cargas


def ejecutar_referencia(piezas: int = ENTRADAS_CONTRASTE, *, comprobar=False):
    """Lanza ``piezas`` por familia, espaciadas con el takt efectivo, y vacía la planta."""
    if piezas % ENTRADAS_CONTRASTE:
        raise ValueError(
            f"El contraste pide un múltiplo de {ENTRADAS_CONTRASTE} para cerrar todos los lotes"
        )
    caso = construir_referencia()
    llegadas = [Llegadas(familia, piezas, caso["intervalo_s"]) for familia in FAMILIAS]
    resultado = simular(caso["rutas"], caso["parque"], llegadas, comprobar=comprobar)
    caso["resultado"] = resultado
    caso["piezas"] = piezas
    return caso


def main():
    """Ejecuta el caso determinista de referencia e imprime su contraste con el balance."""
    caso = ejecutar_referencia()
    resultado = caso["resultado"]
    print("Recurso | s/pz modelo | s/pz puesto | Delta | Util. reloj | Util. estática")
    print("--- | ---: | ---: | ---: | ---: | ---:")
    reloj = resultado.makespan_s
    for recurso, carga in caso["carga_publicada_s"].items():
        segundos = resultado.segundos_por_pieza(recurso, caso["piezas"])
        unidades = caso["parque"][recurso]
        estatica = carga / (unidades * caso["intervalo_s"])
        observada = (
            resultado.proceso_s[recurso] + resultado.preparacion_s[recurso]
        ) / (unidades * reloj)
        print(
            f"{recurso} | {segundos:.6f} | {carga:.6f} | {segundos - carga:.6f} | "
            f"{observada:.2%} | {estatica:.2%}"
        )
    print(
        f"\nTerminadas {resultado.terminadas}, en curso {resultado.en_curso}, "
        f"makespan {resultado.makespan_s:.3f} s."
    )
    print(
        "La utilización del reloj incluye arranque en vacío y vaciado. "
        "La estática es la del balance, carga / (unidades × takt efectivo)."
    )
    print(
        f"Espera de formación publicada de TAP-03: {caso['espera_tapa_publicada_s']} s. "
        "La corrida no la inserta como demora fija."
    )


if __name__ == "__main__":
    main()
