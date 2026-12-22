"""Fase 2 de los huecos de la simulación de U-45: lista cerrada de 27 años simulados.

Parte del diseño vigente (54,5 pz/h, cov4, reparto mecánico 100 % y bajas) y usa el
margen de la campaña de fiabilidad. Sin opciones solo lista los casos.

    ... ensayar_fase2_huecos_u45.py            # lista los casos, no simula
    ... ensayar_fase2_huecos_u45.py --lanzar   # años completos; reanuda los que falten
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import comprobar_entregas_cliente_u45 as entregas
import dimensionar_ajuste_minimo_u45 as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua_u45 as fiab
import piloto_integrado_u45 as piloto
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/fase2-huecos-u45.json"
SEMILLAS = (20263041, 20263019, 20263021)
CRITICA = SEMILLAS[0]

OP20 = "torno_pistas_OP20"
OP60_110 = "centro_taladrado_OP60_110"
MAQUINAS_AVERIA = {"OP20": OP20, "TAP03": "lavadora_tapa"}
DURACIONES_H = (8, 24, 48)
# Instantes en horas productivas. «Cierre»: cinco días productivos antes del final del año.
INSTANTES_H = {"mitad": ajuste.HORAS / 2, "cierre": ajuste.HORAS - 5 * 24}
RETRABAJOS = (0.005, 0.01, 0.02)
# Una puerta por familia, como (detección, destino) en índices de su ruta. TAP y CIG son puertas
# del ensayo de riesgos del piloto; CUL sigue la de TAP: tras CUL-02 se detecta y vuelve a él.
PUERTAS = {"CUL": (5, 4), "TAP": (3, 2), "CIG": (7, 6)}
CUARENTENA_S = 1800.0
EXTRA_S = {"CIG": 40.0}
# Familias del plan preventivo (en su orden) y recursos a los que corresponden sus 79 máquinas.
RECURSOS_PREVENTIVO = (
    ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "centro_tapa"),
    (OP20, "turn_mill_OP30_40_50", OP60_110, "rectificadora_cbn_OP90", "torno_extremos_OP100"),
    ("lavadora_culata", "lavadora_tapa", "desbarbado_lavado_OP120"),
    ("celda_induccion_OP70",),
    ("horno_revenido_OP80",),
    ("equilibradora_OP130",),
)
BLOQUES_TURNO = 4


def casos() -> list[dict]:
    """Los 27 casos, en orden de ejecución."""
    lista = [{"ensayo": "referencia", "clave": f"referencia_s{s}", "semilla": s} for s in SEMILLAS]
    lista += [
        {"ensayo": "recorridos", "clave": f"recorridos_{a}_s{s}", "semilla": s, "alcance": a}
        for a in ("op20_op60", "planta")
        for s in SEMILLAS
    ]
    lista += [
        {
            "ensayo": "averia",
            "clave": f"averia_{m}_{d}h_{i}_s{CRITICA}",
            "semilla": CRITICA,
            "maquina": m,
            "duracion_h": d,
            "instante": i,
        }
        for m in MAQUINAS_AVERIA
        for d in DURACIONES_H
        for i in INSTANTES_H
    ]
    lista += [{"ensayo": "preventivo", "clave": f"preventivo_s{s}", "semilla": s} for s in SEMILLAS]
    lista += [
        {"ensayo": "retrabajo", "clave": f"retrabajo_{t:g}_s{CRITICA}", "semilla": CRITICA, "tasa": t}
        for t in RETRABAJOS
    ]
    return lista


def recorridos_enteros(desplazamientos: dict, alcance: str) -> dict:
    """El modelo anda la mitad entre recursos: dobla un par de puestos o toda la planta."""
    par = {OP20, OP60_110}
    return {
        **desplazamientos,
        "distancias_entre_recursos_m": {
            a: {
                b: 2 * m if a != b and (alcance == "planta" or {a, b} == par) else m
                for b, m in fila.items()
            }
            for a, fila in desplazamientos["distancias_entre_recursos_m"].items()
        },
    }


def paradas_preventivo(parque: dict, plan: dict):
    """Todas las horas de turno de cada máquina en paradas repartidas por el año.

    Cada bloque dura como los del modelo (horas de turno anuales / 4 por turno). Las
    unidades de un recurso se desfasan entre sí por igual y ningún bloque pasa del fin
    de año ni cruza la pausa de agosto. Devuelve
    ``(recurso, unidad, hora_productiva, duracion_h)``.
    """
    bloque_h = plan["horas_lv_anuales"] / (ajuste.HORAS / 8 * BLOQUES_TURNO)
    familias = [f for f in plan["familias"] if f["bloque"] == "proceso"]
    pausa_h = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0] / 3600
    recursos_plan = [r for grupo in RECURSOS_PREVENTIVO for r in grupo]
    maquinas = []
    for familia, recursos in zip(familias, RECURSOS_PREVENTIVO, strict=True):
        unidades = [(r, i) for r in recursos for i in range(parque[r])]
        if len(unidades) != familia["unidades"]:
            raise ValueError(f"El parque no coincide con el plan preventivo: {familia['familia']}")
        maquinas += [(r, i, familia["horas_lv_por_unidad_anuales"]) for r, i in unidades]
    paradas = []
    for recurso, unidad, horas in maquinas:
        n = round(horas / bloque_h)
        intervalo, duracion = ajuste.HORAS / n, horas / n
        # Cada recurso empieza en un punto distinto para no apilar el parque.
        desfase = (recursos_plan.index(recurso) + 0.5) / len(recursos_plan)
        fase = (unidad + desfase) / parque[recurso]
        for k in range(n):
            inicio = k * intervalo + fase * (intervalo - duracion)
            if inicio < pausa_h < inicio + duracion:
                inicio = pausa_h - duracion
            paradas.append((recurso, unidad, inicio, duracion))
    return paradas


def opciones_caso(caso: dict, parque: dict) -> dict:
    """Cambios sobre las opciones del motor; la referencia no tiene ninguno."""
    ensayo = caso["ensayo"]
    pausa = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"]

    def fijadas(paradas):
        return tuple(
            (r, u, piloto._aplicar_pausa(h * 3600.0, pausa), d * 3600.0) for r, u, h, d in paradas
        )

    if ensayo == "recorridos":
        base = datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
        return {"desplazamientos": recorridos_enteros(base, caso["alcance"])}
    if ensayo == "averia":
        horas = INSTANTES_H[caso["instante"]]
        recurso = MAQUINAS_AVERIA[caso["maquina"]]
        return {"paradas_fijadas": fijadas([(recurso, 0, horas, caso["duracion_h"])])}
    if ensayo == "preventivo":
        plan = datos.load(piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado")
        cobertura = ajuste._cobertura(fiab.MANTENIMIENTO, fiab.REPARTO_NOMINAL, caso["semilla"])
        # Las horas de máquina pasan a ser paradas; las de vehículos solo ocupan técnico.
        cobertura["preventivo_lv_h"] = plan["horas_lv_anuales"] - plan["horas_proceso_lv_anuales"]
        return {
            "cobertura_mantenimiento": cobertura,
            "paradas_fijadas": fijadas(paradas_preventivo(parque, plan)),
        }
    if ensayo == "retrabajo":
        cada = round(1 / caso["tasa"])
        return {
            "retornos_calidad": tuple(
                piloto.RetornoCalidad(f, d, r, cada, CUARENTENA_S, EXTRA_S.get(f, 0.0))
                for f, (d, r) in PUERTAS.items()
            )
        }
    return {}


def tiempo_parado_s(hechas) -> float:
    """De cada petición al fin de la parada, sin contar dos veces las que se encadenan."""
    tramos, fin_unidad = [], {}
    for recurso, unidad, pedida, fin, _ in sorted(hechas, key=lambda p: p[2]):
        tramos.append(fin - max(pedida, fin_unidad.get((recurso, unidad), pedida)))
        fin_unidad[recurso, unidad] = fin
    return math.fsum(tramos)


def huella_fase2() -> str:
    """SHA-256 de la campaña y de los parámetros propios de la Fase 2."""
    configuracion = {
        "campana": fiab.huella_configuracion(),
        "desplazamientos": datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45"),
        "plan_preventivo": datos.load(
            piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado"
        ),
        "recursos_preventivo": RECURSOS_PREVENTIVO,
        "bloques_turno": BLOQUES_TURNO,
        "maquinas_averia": MAQUINAS_AVERIA,
        "duraciones_h": DURACIONES_H,
        "instantes_h": INSTANTES_H,
        "puertas": PUERTAS,
        "cuarentena_s": CUARENTENA_S,
        "extra_s": EXTRA_S,
        "semillas": SEMILLAS,
    }
    texto = json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def simular_caso(caso: dict) -> dict:
    """Un año con la simulación y el margen de la campaña."""
    parque = piloto._entradas()[1] if caso["ensayo"] == "preventivo" else None
    opciones = opciones_caso(caso, parque)
    captura = {}
    correr = piloto._correr

    def espiar(*args, **kwargs):
        resultado = correr(*args, **kwargs)
        captura.update(resumen=resultado[0], fines=resultado[1], pausa=kwargs["pausa_calendario"])
        return resultado

    piloto._correr = espiar
    try:
        fila = fiab._simular_tarea_worker(
            {
                "bloque": "F2",
                "clave": caso["clave"],
                "reparto": fiab.REPARTO_NOMINAL,
                "semilla": caso["semilla"],
                "opciones": opciones,
            }
        )["fila"]
    except ajuste.ColapsoCierreAgostoError as exc:
        # Es un resultado del caso, no un fallo del programa: se guarda y no se reintenta.
        return {
            "colapso_agosto": True,
            "cumple": False,
            "margen_h": None,
            "deficit_liberadas": None,
            "error": str(exc),
        }
    finally:
        piloto._correr = correr
    # Texto único por serie: como lista ocuparía una fila del almacén por hora.
    fila["liberadas_por_hora_pz"] = {
        f: " ".join(map(str, entregas.serie_desde_fines(fines, captura["pausa"], fila["vaciado_agosto_h"])))
        for f, fines in captura["fines"].items()
    }
    pedidas = len(opciones.get("paradas_fijadas", ()))
    if pedidas:
        hechas = captura["resumen"]["paradas_fijadas_hechas"]
        if len(hechas) != pedidas:
            raise RuntimeError(f"{caso['clave']}: {len(hechas)} paradas de {pedidas}")
        fila["paradas_fijadas"] = {
            "numero": pedidas,
            "reparacion_h": math.fsum(p[4] for p in hechas) / 3600,
            # Incluye la espera de técnico o de una avería en curso.
            "parada_h": tiempo_parado_s(hechas) / 3600,
        }
    if caso["ensayo"] == "retrabajo":
        fila["retrabajos_por_puerta"] = captura["resumen"]["calidad"]["retrabajos_por_puerta"]
    return fila


def ejecutar() -> None:
    """Simula los casos que falten y guarda cada uno al terminar."""
    huella = huella_fase2()
    registro = datos.load(DESTINO) if datos.exists(DESTINO) else {"casos": {}}
    for clave, fila in registro["casos"].items():
        if fila["huella_config"] != huella:
            raise ValueError(f"{clave} se simuló con otra configuración; no se mezcla ni se sobrescribe")
    pendientes = [c for c in casos() if c["clave"] not in registro["casos"]]
    print(f"Pendientes: {len(pendientes)}", flush=True)
    if not pendientes:
        return
    guardados = datos.load(fiab.DESTINO, pointer="/bloque_a_nominal_59/casos")
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    contexto = multiprocessing.get_context("spawn")
    afinidad = (
        (nucleos, contexto.Array("b", [1] * len(nucleos)), contexto.Lock())
        if nucleos
        else (None, None, None)
    )
    errores = []
    with ProcessPoolExecutor(
        max_workers=len(nucleos) or ajuste.PROCESOS_MAX,
        mp_context=contexto,
        initializer=fiab._init_worker,
        initargs=afinidad,
    ) as pool:
        futuros = {pool.submit(simular_caso, c): c for c in pendientes}
        for futuro in as_completed(futuros):
            caso = futuros[futuro]
            try:
                fila = futuro.result()
            except Exception as error:  # noqa: BLE001 - no perder los demás casos
                errores.append(f"{caso['clave']}: {error}")
                print("ERROR", errores[-1], flush=True)
                continue
            fila.update(caso=caso, huella_config=huella)
            if caso["ensayo"] == "referencia":
                guardado = guardados[plazo.clave_caso(fiab.REPARTO_NOMINAL, caso["semilla"], True)]
                fila["margen_guardado_h"] = guardado["margen_h"]
            registro["casos"][caso["clave"]] = fila
            datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
            print(
                f"{caso['clave']}: colapso en agosto"
                if fila.get("colapso_agosto")
                else f"{caso['clave']}: margen={fila['margen_h']:.2f} h "
                f"sin_liberar={sum(fila['deficit_liberadas'].values())}",
                flush=True,
            )
    if errores:
        raise SystemExit(f"{len(errores)} casos sin simular")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--lanzar", action="store_true", help="simula los años completos")
    args = parser.parse_args()
    if args.lanzar:
        ejecutar()
        return
    for i, caso in enumerate(casos(), 1):
        print(f"{i:2d} {caso['clave']}")
    print(f"{len(casos())} casos; no se ha simulado nada (--lanzar)")


if __name__ == "__main__":
    main()
