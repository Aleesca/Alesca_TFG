"""Contrastes cortos emparejados del DES. Sin calendario anual ni decisión de plazo."""

import almacen_datos as datos
import piloto_integrado as piloto
from corte_anual import politica_nominal
from simulacion_estocastica.muestreo import flujos
from simulador import planta

DESTINO = "data/fabricacion/resultados/sensibilidades-motor-des.json"
PIEZAS = 1200


def medir(**opciones):
    entradas = planta.entradas(**opciones)
    parque = entradas[1]
    resumen, _, res = piloto._correr(
        entradas, PIEZAS, politica_nominal(parque), next(flujos(planta.SEMILLA, 1)), comprobar=True
    )
    return {
        "ultima_salida_h": resumen["horas_hasta_ultima_salida"],
        "salidas_al_corte": resumen["salidas_al_corte"],
        "wip_al_corte": resumen["wip_al_corte"],
        "marcha_s": res.caminata_s,
        "cola_max": res.pico_cola_recurso,
        "preparacion_s": res.preparacion_s,
        "utilizacion": {
            r: (res.preparacion_s[r] + res.proceso_s[r]) / (n * res.makespan_s)
            for r, n in parque.items()
        },
        "reparacion_s": res.reparacion_por_recurso_s,
    }


def casos():
    yield "culata_1000", {"culata_lote_largo": True}
    yield "sin_verificar_reglaje", {"verificar_reglaje": False}
    yield "referencia", {}
    yield "rotativo", {"reparto_rotativo": True}
    yield "por_unidad", {"reglaje_por_unidad": True}
    yield "rotativo_por_unidad", {"reparto_rotativo": True, "reglaje_por_unidad": True}
    banco = {"OP-60": (100, 300), "OP-110": (100, 300)}
    yield "taladrado", {"reposicion_herramienta": banco}
    otros = {
        paso.suboperaciones[0].id: (100, 60)
        for familia, ruta in planta.entradas()[0].items()
        for paso in ruta
        if paso.recurso in planta.CON_HUSILLO[familia] and paso.suboperaciones[0].id not in banco
    }
    yield "mecanizado", {"reposicion_herramienta": banco | otros}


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
