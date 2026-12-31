"""Contrastes cortos emparejados del DES. Sin calendario anual ni decisión de plazo."""

from bisect import bisect_right

import almacen_datos as datos
import piloto_integrado as piloto
from corte_anual import politica_nominal
from simulacion_estocastica.muestreo import flujos
from simulador import planta

DESTINO = "data/fabricacion/resultados/sensibilidades-motor-des.json"
PIEZAS = 2400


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
    yield "culata_1000", {"culata_lote_largo": True}
    yield "sin_verificar_reglaje", {"verificar_reglaje": False}
    yield "referencia", {}
    yield "rotativo", {"reparto_rotativo": True}
    yield "por_unidad", {"reglaje_por_unidad": True}
    yield "rotativo_por_unidad", {"reparto_rotativo": True, "reglaje_por_unidad": True}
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
    yield "taladrado", {"reposicion_herramienta": banco}
    yield "mecanizado", {"reposicion_herramienta": dict.fromkeys(husillos, (vida, 60)) | banco}

    aluminio = planta.CON_HUSILLO["CUL"] + planta.CON_HUSILLO["TAP"]
    aceite = ("rectificadora_cbn_OP90",)
    acero = tuple(r for r in planta.CON_HUSILLO["CIG"] if r not in aceite)
    inicio, duracion = 5 * 3600, 3600
    for nombre, recursos in (
        ("taladrina_al", aluminio),
        ("taladrina_fe", acero),
        ("aceite_cbn", aceite),
    ):
        yield nombre, planta.corte_comun({r: parque[r] for r in recursos}, inicio, duracion)
    yield (
        "aire",
        {
            **planta.corte_comun(
                {r: parque[r] for r in aluminio + acero + aceite}, inicio, duracion
            ),
            "corte_cmm": True,
        },
    )


if __name__ == "__main__":
    datos.save(
        DESTINO,
        {
            "piezas_por_familia": PIEZAS,
            "semilla": planta.SEMILLA,
            "huella_planta": planta.huella(),
            "casos": {nombre: medir(**opciones) for nombre, opciones in casos()},
        },
    )
