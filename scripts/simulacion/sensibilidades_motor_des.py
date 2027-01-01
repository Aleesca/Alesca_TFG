"""Contrastes del DES. Con --anual aísla el reglaje en la primera semilla de fiabilidad."""

import argparse
from bisect import bisect_right

import almacen_datos as datos
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import paralelo
import piloto_integrado as piloto
from corte_anual import horas_de_presencia, politica_nominal
from simulacion_estocastica.muestreo import flujos
from simulador import planta

DESTINO = "data/fabricacion/resultados/sensibilidades-motor-des.json"
PIEZAS = 2400
LOTE_HISTORICO_20 = {"CUL": None, "TAP": 1000, "CIG": 1000}
REGLAJE_BASE = {
    "referencia": {},
    "sin_verificar_reglaje": {"verificar_reglaje": False},
}
REGLAJE_HISTORICO = {
    "culata_20": {"lote_reglaje": LOTE_HISTORICO_20},
    "culata_1000": {"lote_reglaje": 1000},
    "culata_20_sin_verificar_reglaje": {
        "lote_reglaje": LOTE_HISTORICO_20,
        "verificar_reglaje": False,
    },
    "culata_1000_sin_verificar_reglaje": {
        "lote_reglaje": 1000,
        "verificar_reglaje": False,
    },
}


def medir(**opciones):
    entradas = planta.entradas(**opciones)
    _, parque, takt, config = entradas
    # Mantener los preventivos de la ventana sin procesar los del resto del año.
    config["paradas_fijadas"] = tuple(p for p in config["paradas_fijadas"] if p[2] < PIEZAS * takt)
    config["cobertura_mantenimiento"].pop("preventivo_hasta_h")
    # Incluir la siguiente apertura si se alcanza durante el vaciado.
    aperturas = config["aperturas_s"]
    config["aperturas_s"] = aperturas[: bisect_right(aperturas, PIEZAS * takt) + 1]
    resumen, _, res = piloto._correr(
        entradas, PIEZAS, politica_nominal(parque), next(flujos(planta.SEMILLA, 1)), comprobar=True
    )
    siguientes = aperturas[len(config["aperturas_s"]) :]
    if siguientes and resumen["horas_hasta_vaciado_operativo"] * 3600 >= siguientes[0]:
        raise ValueError("El vaciado supera el calendario del piloto")
    corte = res.instantaneas_cortes[-1]
    paradas = opciones.get("paradas_extra", ())
    if paradas:
        inicio, duracion = opciones["corte_electrico"]
        hechas = [
            (r, i)
            for r, i, t, fin, _, prev in res.paradas_hechas
            if not prev and t == inicio and fin >= inicio + duracion
        ]
        if sorted(hechas) != sorted(p[:2] for p in paradas):
            raise ValueError("El corte común no cubre las unidades previstas")
    return {
        "unidades_en_corte": len(paradas),
        "ultima_salida_h": resumen["horas_hasta_ultima_salida"],
        "salidas_al_corte": resumen["salidas_al_corte"],
        "wip_al_corte": resumen["wip_al_corte"],
        "marcha_s": res.caminata_s,
        "espera_personal_s": res.espera_personal_s,
        "cola_max": res.pico_cola_recurso,
        "corte_s": corte.instante_s,
        "preparacion_s": corte.preparacion_s,
        "utilizacion": {
            r: (corte.preparacion_s[r] + corte.proceso_s[r]) / (n * corte.instante_s)
            for r, n in parque.items()
        },
        "reparacion_s": corte.reparacion_por_recurso_s,
    }


def casos():
    yield from REGLAJE_BASE.items()
    yield "culata_20", REGLAJE_HISTORICO["culata_20"]
    yield "culata_1000", REGLAJE_HISTORICO["culata_1000"]
    yield from variantes_operativas()
    yield from cortes()


def variantes_operativas():
    yield "rotativo", {"reparto_rotativo": True}
    rutas, parque, _, _ = planta.entradas()
    husillos = {
        paso.suboperaciones[0].id: paso.recurso
        for familia, ruta in rutas.items()
        for paso in ruta
        if paso.recurso in planta.CON_HUSILLO[familia]
    }
    vida = 100
    if PIEZAS <= vida * max(parque[r] for r in husillos.values()):
        raise ValueError("No se garantiza una reposición en cada banco de mecanizado")
    banco = dict.fromkeys(("OP-60", "OP-110"), (vida, 300))
    for nombre, reglas in (
        ("taladrado", banco),
        ("mecanizado", dict.fromkeys(husillos, (vida, 60)) | banco),
    ):
        opciones = {"reposicion_herramienta": reglas}
        yield nombre, opciones
        yield nombre + "_escalonado", dict(opciones, escalonar_herramientas=True)

    aluminio = [op for op in husillos if op.startswith(("CUL-", "TAP-"))]
    for banda, vidas in (
        ("corta", (100, 330, 1200, 4200, 500, 300)),
        ("larga", (150, 500, 5000, 5900, 1500, 500)),
    ):
        profunda, brida, disco, muela, al, torno = vidas
        resto = {
            "OP-30": (disco, 900),
            "OP-90": (muela, 1200),
            **dict.fromkeys(aluminio, (2 * al, 120)),
            **dict.fromkeys(("OP-20", "OP-100"), (2 * torno, 120)),
        }
        for modo, juegos, segundos in (("manual", 1, 300), ("atc", 2, 120)):
            brocas = {"OP-60": (juegos * profunda, segundos), "OP-110": (juegos * brida, segundos)}
            gemelas = tuple(brocas) if modo == "atc" else ()
            for alcance, reglas in (("brocas", brocas), ("parque", resto | brocas)):
                yield (
                    f"{alcance}_{modo}_{banda}",
                    {
                        "reposicion_herramienta": reglas,
                        "recargas_preajustadas": gemelas
                        + ((*aluminio, "OP-20", "OP-100") if alcance == "parque" else ()),
                        "escalonar_herramientas": True,
                    },
                )


def cortes():
    parque = planta.entradas()[1]
    aluminio = planta.CON_HUSILLO["CUL"] + planta.CON_HUSILLO["TAP"]
    aceite = ("rectificadora_cbn_OP90",)
    acero = tuple(r for r in planta.CON_HUSILLO["CIG"] if r not in aceite)
    inicio, duracion = 5 * 3600, 3600
    for nombre, recursos in (
        ("taladrina_al", aluminio),
        ("taladrina_fe", acero),
        ("aceite_cbn", aceite),
        ("aire", aluminio + acero + aceite),
    ):
        corte = planta.corte_comun({r: parque[r] for r in recursos}, inicio, duracion)
        if nombre == "aire":
            corte["corte_cmm"] = True
        yield nombre, corte


def medir_anual(opciones):
    tarea = {"semilla": fiab.SEMILLA_INICIAL, "reparto": fiab.REPARTO_BASE, **opciones}
    with piloto.capturar() as captura:
        fila = fiab.simular_ano(tarea)
    campos = (
        "margen_h",
        "deficit_liberadas",
        "vaciado_agosto_h",
        "cabe_alm_pt_325",
        "espera_alm_ent_simultanea_max_bastidores",
        "error",
    )
    resultado = {k: fila[k] for k in campos if k in fila}
    if "error" not in fila:
        res = captura["resultado"]
        # Los tiempos acumulados incluyen el vaciado. Descontar solo el cierre sin actividad.
        ultima_s = max(fines[-1] for fines in captura["fines"].values())
        horas = horas_de_presencia(ultima_s, captura["pausa"], fila["vaciado_agosto_h"])
        parque = planta.entradas()[1]
        resultado.update(
            horas_hasta_ultima_salida=horas,
            utilizacion={
                r: (res.proceso_s[r] + res.preparacion_s[r]) / (n * horas * 3600)
                for r, n in parque.items()
            },
            cola_max=res.pico_cola_recurso,
            wip_max=res.pico_wip,
            marcha_s=res.caminata_s,
            proceso_s=res.proceso_s,
            preparacion_s=res.preparacion_s,
            espera_personal_s=res.espera_personal_s,
        )
    return resultado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anual", action="store_true")
    if parser.parse_args().anual:
        destino = "data/fabricacion/resultados/diagnostico-reglaje-anual.json"
        variantes = REGLAJE_BASE | REGLAJE_HISTORICO | dict(variantes_operativas())
        filas = paralelo.mapear(medir_anual, variantes.values())
        resultados = dict(zip(variantes, filas, strict=True))
        meta = {
            "semilla": fiab.SEMILLA_INICIAL,
            "reparto_mecanico": fiab.REPARTO_BASE,
            "huella_config": fiab.huella_configuracion(),
        }
    else:
        destino = DESTINO
        resultados = {nombre: medir(**opciones) for nombre, opciones in casos()}
        meta = {"semilla": planta.SEMILLA, "piezas_por_familia": PIEZAS}
    datos.save(destino, {**meta, "huella_planta": planta.huella(), "casos": resultados})
