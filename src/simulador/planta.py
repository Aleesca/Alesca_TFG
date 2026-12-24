"""Configuración de la planta: máquinas, rutas, personal, flota, plazas y laboratorio.

Es el único sitio donde se elige la configuración. Los tiempos, distancias y dotaciones se
leen del almacén SQLite; aquí quedan las unidades del parque y las opciones que la definen.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from dataclasses import replace

import almacen_datos as datos
import distribucion_elegida
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from simulacion_determinista import simulacion_determinista as det
from simulador.motor import Auditoria, Tramo
from simular_cobertura_turno import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    METODO_SUP03,
)
from simular_cobertura_turno import (
    DESTINO as COBERTURA_TURNO,
)
from simular_reparto_local_culata import (
    PIEZAS_CUNA,
    PLAZAS_EXTREMO,
    _tiempos_enlace_desde_distancias,
)

ENCAJE_INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada.json"

# Centros de CUL-01 por estación.
ESTACIONES_CUL01 = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
ENFRIAMIENTO_BASE_S = 3600.0
RETENCION_MAX_BASE = {"CUL": 63, "TAP": 72, "CIG": 62}
SOPORTES_LOCALES_CUL01 = 2
COLA_MAX_ABIERTAS = {
    "lavadora_culata": 12,
    "banco_tapa": 12,
    "centro_taladrado_OP60_110": 12,
}
# Cola de ALM-ENT ante la primera máquina de cada familia, con máximo horario. La entrada de
# TAP-01 no tiene plazas en el modelo: lo que espera ante ella sigue en ALM-ENT.
COLAS_ALM_ENT = {("CUL", 1, 1): None, ("TAP", 1, 1): "centro_tapa", ("CIG", 1, 1): None}


def rutas_dedicadas(caso: dict) -> dict[str, tuple]:
    """Construye las rutas con bahías dedicadas en CUL-01 y TAP-01 E1 (ATC)."""
    rutas = dict(caso["rutas"])
    cul_ruta = list(rutas["CUL"])
    cul_ruta[1] = replace(cul_ruta[1], recurso="CUL-01-BRUTO")
    cul_ruta[2] = replace(cul_ruta[2], recurso="CUL-01-A")
    cul_ruta[3] = replace(cul_ruta[3], recurso="CUL-01-CIERRES")
    rutas["CUL"] = tuple(cul_ruta)

    tapa = datos.load(det.TAP)
    esc_e1 = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
    tap_ruta = list(rutas["TAP"])
    sub_tap01 = replace(tap_ruta[1].suboperaciones[0], proceso_s=esc_e1["ciclo_s"])
    tap_ruta[1] = replace(tap_ruta[1], suboperaciones=(sub_tap01,))
    rutas["TAP"] = tuple(tap_ruta)
    return rutas


def parque_instalado(caso: dict) -> dict[str, int]:
    """Unidades de cada recurso, con las estaciones de CUL-01 separadas."""
    return {
        **{k: v for k, v in caso["parque"].items() if k != "centro_culata"},
        "metrologia_culata": 12,
        **ESTACIONES_CUL01,
        "lavadora_culata": 4,
        "centro_tapa": 5,
        "torno_pistas_OP20": 1,
        "centro_taladrado_OP60_110": 3,
        "rectificadora_cbn_OP90": 4,
        "equilibradora_OP130": 2,
    }


def entradas(
    *,
    lavado_dedicado=True,
    enlaces_cul01_completos=True,
    flota_cul01_pool=True,
    con_retencion_max=True,
    retencion_q_tap_bastidores=None,
    cola_max_extra=None,
    plazas_extra=None,
    agrupacion_traslado_lab=4,
    sin_desplazamientos=False,
    parque_extra=None,
    dotacion_extra=None,
    permitir_ultima_carga_parcial=True,
    **opciones_motor,
):
    """Rutas, parque, intervalo entre entradas y opciones del motor.

    Sin argumentos es la configuración elegida; cada argumento ensaya un cambio sobre ella y
    ``opciones_motor`` se añade tal cual.
    """
    caso = det.construir_referencia()
    rutas = rutas_dedicadas(caso)
    parque = parque_instalado(caso)
    for recurso, unidades in (parque_extra or {}).items():
        parque[recurso] = parque.get(recurso, 0) + unidades
    id_perfil = datos.load(
        COBERTURA_TURNO,
        pointer="/resumen_plantilla_turno/perfil_operativo_recomendado/id",
    )
    dotacion = dict(
        datos.load(
            COBERTURA_TURNO,
            pointer=f"/simulaciones_directos/{id_perfil}/dotacion_por_grupo",
        )
    )
    for grupo, personas in (dotacion_extra or {}).items():
        dotacion[grupo] = dotacion.get(grupo, 0) + personas
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos["recepcion"] = "recepcion_comun"
    if lavado_dedicado:
        # Dos personas de la misma dotación cubren el lavado. El parque y las plazas no cambian.
        dotacion["CUL"] -= 2
        dotacion["lavado_culata"] = 2
        grupos["lavadora_culata"] = "lavado_culata"

    manut = datos.load(CONTRASTE_MANUT, pointer=f"/layouts/{distribucion_elegida.identificador()}")
    cadenas = {}
    for clave, cadena in manut["cadenas"].items():
        familia, paso = clave.split("/")
        cadenas[familia, int(paso)] = tuple(
            Tramo(**{k: v for k, v in t.items() if k not in {"id_od", "distancia_ida_m"}})
            for t in cadena
        )
    termico, *resto = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(termico, espera_destino_s=ENFRIAMIENTO_BASE_S), *resto)
    plazas = dict(manut["ensayos"]["base"]["capacidad_piezas"])
    flota = dict(manut["flota_base_85"])
    _enlazar_cul01(
        cadenas,
        plazas,
        flota,
        parque,
        caso["intervalo_s"],
        completos=enlaces_cul01_completos,
        pool=enlaces_cul01_completos and flota_cul01_pool,
    )
    plazas.update(plazas_extra or {})

    desplazamientos = dict(datos.load(COBERTURA_TURNO, pointer="/desplazamientos"))
    if sin_desplazamientos:
        desplazamientos["tiempos_intra_celda_s"] = dict.fromkeys(
            desplazamientos["tiempos_intra_celda_s"], 0.0
        )
        desplazamientos["distancias_entre_recursos_m"] = {
            r: dict.fromkeys(d, 0.0)
            for r, d in desplazamientos["distancias_entre_recursos_m"].items()
        }

    retencion_max = None
    if con_retencion_max or retencion_q_tap_bastidores is not None:
        q_tap = datos.load(ENCAJE_COMERCIAL, pointer="/retencion_q_tap")
        bastidores = retencion_q_tap_bastidores
        if bastidores is None:
            bastidores = q_tap["capacidad_bastidores"]
        retencion_max = {
            **RETENCION_MAX_BASE,
            "TAP": int(bastidores) * int(q_tap["piezas_por_bastidor"]),
        }

    traslado_lab_s = 0.0
    if agrupacion_traslado_lab > 1:
        reconc = datos.load(
            ENCAJE_INTRALOGISTICA,
            pointer="/operacion_tripulada_residual/reconciliacion_calidad_sup03",
        )
        muestras = sum(f["muestras_anuales_sup03"] for f in reconc["detalle_flujos_qs"])
        traslado_lab_s = round(
            reconc["horas_transporte_1_a_1_cota_superior"] * 3600.0 / muestras, 3
        )

    return (
        rutas,
        parque,
        caso["intervalo_s"],
        {
            "dotacion": dotacion,
            "fases": adaptar_fases(leer_catalogo(), rutas),
            "grupo_por_recurso": grupos,
            "desplazamientos": desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": {**COLA_MAX_ABIERTAS, **(cola_max_extra or {})},
            "colas_horarias": COLAS_ALM_ENT,
            "auditorias": _auditorias(rutas),
            "retencion_max": retencion_max,
            "agrupacion_traslado_lab": agrupacion_traslado_lab,
            "tiempo_traslado_grupo_lab_s": traslado_lab_s,
            "permitir_ultima_carga_parcial": permitir_ultima_carga_parcial,
            **opciones_motor,
        },
    )


def _enlazar_cul01(cadenas, plazas, flota, parque, takt, *, completos, pool):
    """Añade los dos enlaces internos de CUL-01, solos o con sus traspasos a máquina.

    Con ``pool`` una flota común de la celda hace todos los tramos; sin ella, cada tramo
    tiene su propio medio.
    """
    encaje = distribucion_elegida.cargar()
    distancias = encaje["geometria_local_cul01"]["distancias_traspaso"]
    utilizacion = encaje["revalidacion_local_cul01"]["utilizacion_reparto_local_pct"]
    enlaces = distancias["L1_BRUTO_A"], distancias["L2_A_CIERRES"]
    if pool:
        flota["CUL01_CELDA"] = 6
    else:
        flota.update((enlace["origen"], 1) for enlace in enlaces)

    def tramo_local(origen, destino, medio, recogida, deposito):
        ciclo = utilizacion[medio] / 100.0 * PIEZAS_CUNA * takt
        ida = max(2.0, ciclo - recogida - deposito) / 2.0
        if pool:
            medio = "CUL01_CELDA"
        else:
            flota[medio] = 1
        return Tramo(origen, destino, medio, PIEZAS_CUNA, ida, ida, recogida, deposito)

    if completos:
        plazas.update(
            (f"{maquina}:{lado}", SOPORTES_LOCALES_CUL01 * parque[maquina])
            for maquina, lado in (
                ("CUL-01-BRUTO", "salida"),
                ("CUL-01-A", "entrada"),
                ("CUL-01-A", "salida"),
                ("CUL-01-CIERRES", "entrada"),
            )
        )
    for paso, previa, siguiente, enlace, (recogida, entrega), retorno in zip(
        (2, 3),
        ("BRUTO", "A"),
        ("A", "CIERRES"),
        enlaces,
        *_tiempos_enlace_desde_distancias(distancias),
        strict=True,
    ):
        origen, destino = enlace["origen"], enlace["destino"]
        plazas.update(dict.fromkeys((origen, destino), PLAZAS_EXTREMO * PIEZAS_CUNA))
        cadena = (
            Tramo(
                origen,
                destino,
                "CUL01_CELDA" if pool else origen,
                PIEZAS_CUNA,
                entrega - recogida,
                math.fsum(retorno),
                recogida,
                0.0,
            ),
        )
        if completos:
            acopio = f"CUL-{previa}_a_{origen}"
            reparto = f"{destino}_a_CUL-{siguiente}"
            cadena = (
                tramo_local(f"CUL-01-{previa}:salida", origen, acopio, 60.0, 15.0),
                *cadena,
                tramo_local(destino, f"CUL-01-{siguiente}:entrada", reparto, 15.0, 60.0),
            )
        cadenas["CUL", paso] = cadena


def _auditorias(rutas):
    """Lee las auditorías de SUP-03 que siguen a cada paso de la ruta."""
    laboratorio = datos.load(METODO_SUP03, pointer="/laboratorio_sup03")
    margen = (
        1
        + laboratorio["carga_humana_total"]["margen_blancos_arranques_calibracion_pct"]
        / 100
    )
    auditorias = defaultdict(list)
    for fila in laboratorio["auditorias"]:
        familia = fila["familia"]
        origen = fila["operacion_origen"].split("/")[-1]
        paso = next(
            i + 1
            for i, p in enumerate(rutas[familia])
            if any(s.id == origen for s in p.suboperaciones)
        )
        cada = re.search(r"(?:cada|de) (\d[\d.]*)", fila["frecuencia"])[1]
        auditorias[familia, paso].append(
            Auditoria(
                fila["equipo"],
                int(cada.replace(".", "")),
                fila["ocupacion_equipo_s_muestra"],
                fila["atencion_humana_s_muestra"] * margen,
            )
        )
    return dict(auditorias)


def limites_culata(parque_extra=None):
    """Cola ante CUL-02 y plazas de la línea de culata cuando sus buffers son finitos.

    Los soportes van por máquina: al cambiar el parque cambian sus plazas.
    """
    _, parque, _, opciones = entradas(parque_extra=parque_extra)
    plazas = {
        "CUL-01-CIERRES:salida": SOPORTES_LOCALES_CUL01 * parque["CUL-01-CIERRES"],
        "CUL-01-BRUTO:entrada": SOPORTES_LOCALES_CUL01 * parque["CUL-01-BRUTO"],
        "CUL-02:salida": opciones["plazas"]["CUL-03:salida"],
    }
    return {"banco_culata": PIEZAS_CUNA}, plazas
