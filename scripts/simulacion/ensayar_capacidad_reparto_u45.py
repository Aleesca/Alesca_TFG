"""Ensayo de capacidad de repartos alternativos en U-45 con semillas comunes.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto_u45.py --nivel0
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_capacidad_reparto_u45.py
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

import almacen_datos as datos
import dimensionar_ajuste_minimo_u45 as ajuste
import piloto_integrado_u45 as piloto
import reparto_u45 as diseno
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import MAX_FALLOS_POR_UNIDAD
from simulacion_estocastica.muestreo import flujos

DESTINO = "data/fabricacion/resultados/ensayo-capacidad-reparto-u45.json"
DESTINO_NIVEL0 = "data/fabricacion/resultados/ensayo-capacidad-reparto-u45-nivel0.json"
DESTINO_PERSONALIZADO = (
    "data/fabricacion/resultados/ensayo-capacidad-reparto-u45-personalizado.json"
)
DESTINO_CONTINUA = (
    "data/fabricacion/resultados/capacidad-cobertura-continua-p08.json"
)
DESTINO_REPARTO_CONTINUA = (
    "data/fabricacion/resultados/ensayo-capacidad-reparto-continua-u45.json"
)
CADENCIA_ENTRADA = 62.0
SEMILLAS = ajuste.SEMILLAS
RESERVA_COMPARACION = 0.01
VENTANA_INICIO_H = 16
REPARTOS = {
    "actual": {
        "recepcion_comun": 8,
        "CUL": 39,
        "lavado_culata": 2,
        "TAP": 13,
        "CIG": 17,
    },
    "propuesto": diseno.DOTACION,
    "continuidad": diseno.DOTACION,
}


def unir_manuales(fases):
    """Mantiene la reserva en fases manuales contiguas de una suboperación."""
    bloques = []
    for fase in fases:
        if fase.manual and bloques and bloques[-1].manual:
            anterior = bloques[-1]
            bloques[-1] = replace(
                anterior, duracion_s=anterior.duracion_s + fase.duracion_s
            )
        else:
            bloques.append(fase)
    return tuple(bloques)


def _plazas_y_colas(parque_extra=None):
    """Devuelve las plazas finitas usadas en el contraste de ocupación."""
    _, parque, _, opciones = ajuste.piloto._entradas(
        enlaces_cul01_completos=True, parque_extra=parque_extra
    )
    plazas = {
        "CUL-01-CIERRES:salida": ajuste.piloto.SOPORTES_LOCALES_CUL01
        * parque["CUL-01-CIERRES"],
        "CUL-01-BRUTO:entrada": ajuste.piloto.SOPORTES_LOCALES_CUL01
        * parque["CUL-01-BRUTO"],
        "CUL-02:salida": opciones["plazas"]["CUL-03:salida"],
    }
    return {"banco_culata": ajuste.piloto.PIEZAS_CUNA}, plazas, parque


COLAS_CULATA, PLAZAS_CULATA, _ = _plazas_y_colas()


def configurar_entradas(
    reparto: dict[str, int],
    zonas: dict[str, str] | None = None,
    *,
    semilla: int,
    relevo_lavado: bool = False,
    cobertura_continua: bool = True,
    parque_extra: dict[str, int] | None = None,
    marcha_anticipada: tuple[str, ...] = (),
):
    """Aplica el reparto al caso anual cov4 y conserva sus entradas finitas."""
    # Los soportes van por máquina: al cambiar el parque cambian sus plazas.
    plazas = _plazas_y_colas(parque_extra)[1] if parque_extra else PLAZAS_CULATA
    entradas = list(
        piloto._entradas(
            lavado_dedicado=True,
            enlaces_cul01_completos=True,
            flota_cul01_pool=True,
            con_retencion_max=True,
            agrupacion_traslado_lab=4,
            permitir_ultima_carga_parcial=True,
            cola_max_extra=COLAS_CULATA,
            plazas_extra=plazas,
            relevo_lavado=relevo_lavado,
            cobertura_continua=cobertura_continua,
            parque_extra=parque_extra,
        )
    )
    _, _, _, opciones = entradas
    dotacion = dict(reparto)
    grupos = dict(opciones["grupo_por_recurso"])
    if zonas:
        desconocidos = zonas.keys() - grupos.keys()
        if desconocidos:
            raise ValueError(f"Recursos desconocidos en zonas: {sorted(desconocidos)}")
        grupos.update(zonas)
    elif any(nombre.startswith("CIG_OP") for nombre in dotacion):
        grupos.update(diseno.ZONA_POR_RECURSO)
    if any(n < 0 for n in dotacion.values()):
        raise ValueError("La dotación no puede ser negativa")
    if set(grupos.values()) - dotacion.keys():
        raise ValueError("Falta dotación para uno o más grupos de personal")
    if marcha_anticipada:
        # El operario cambia de máquina durante el ciclo automático y ya espera en ella.
        marchas = opciones["desplazamientos"]
        opciones["desplazamientos"] = {
            **marchas,
            "tiempos_intra_celda_s": {
                **marchas["tiempos_intra_celda_s"],
                **dict.fromkeys(marcha_anticipada, 0.0),
            },
        }
    opciones["dotacion"] = dotacion
    opciones["grupo_por_recurso"] = grupos
    opciones["cobertura_mantenimiento"] = ajuste._cobertura("cov4", 0.70, semilla)
    entradas[2] = 3600.0 / CADENCIA_ENTRADA
    return tuple(entradas)


def _preparar_politica(parque, paradas_h=None):
    """Política A_T=98 % de las trayectorias cov4, con ``paradas_h`` repartidas entre las averías."""
    politica = piloto._politica_u45_disponibilidad(parque, piloto.CASOS_ALEATORIOS[1])
    return replace(
        politica,
        leyes_por_recurso={
            recurso: replace(
                ley,
                max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD,
                media_reparacion_s=ley.media_reparacion_s
                + ley.media_ttf_s * (paradas_h or {}).get(recurso, 0.0) / ajuste.HORAS,
            )
            for recurso, ley in politica.leyes_por_recurso.items()
        },
    )


def _correr_replica(argumentos, **cambios):
    """Ejecuta una semilla común; se invoca en proceso independiente."""
    nombre, reparto, zonas, relevo, piezas, semilla, ventana_h = argumentos
    entradas = configurar_entradas(
        reparto,
        zonas,
        semilla=semilla,
        relevo_lavado=relevo,
        **cambios,
    )
    if nombre == "continuidad":
        opciones = entradas[3]
        opciones["fases"] = {k: unir_manuales(v) for k, v in opciones["fases"].items()}
    resumen, _, _ = piloto._correr(
        entradas,
        piezas,
        _preparar_politica(entradas[1]),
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
    relevo_lavado: bool | None = None,
    cobertura_continua: bool = True,
):
    """Corre las réplicas emparejadas y devuelve solo el resultado de capacidad."""
    return correr_casos(
        {nombre: reparto},
        piezas,
        semillas,
        cadencia_evaluacion=cadencia_evaluacion,
        zonas=zonas,
        relevo_lavado=relevo_lavado,
        cobertura_continua=cobertura_continua,
        procesos=len(semillas),
    )[nombre]


def correr_casos(
    casos: dict[str, dict[str, int]],
    piezas: int,
    semillas: tuple[int, ...],
    *,
    cadencia_evaluacion: float,
    zonas: dict[str, str] | None = None,
    relevo_lavado: bool | None = None,
    cobertura_continua: bool = True,
    procesos: int,
):
    """Reparte todos los pares caso y semilla en una sola cola de procesos."""
    if not casos:
        return {}
    fin_h = min(576, int(piezas / CADENCIA_ENTRADA / 8) * 8)
    if fin_h <= VENTANA_INICIO_H:
        raise ValueError("El ensayo necesita llegadas hasta al menos la hora 24")
    ventana_h = (VENTANA_INICIO_H, fin_h)
    entradas = {
        nombre: _opciones_caso(nombre, reparto, zonas, relevo_lavado)
        for nombre, reparto in casos.items()
    }
    resultados = {nombre: {} for nombre in casos}
    with ProcessPoolExecutor(max_workers=procesos) as executor:
        futuros = {
            executor.submit(
                _correr_replica, (nombre, *opciones, piezas, semilla, ventana_h),
                cobertura_continua=cobertura_continua,
            ): nombre
            for nombre, opciones in entradas.items()
            for semilla in semillas
        }
        for futuro in as_completed(futuros):
            semilla, por_familia = futuro.result()
            resultados[futuros[futuro]][semilla] = por_familia
    return {
        nombre: _resumir_caso(
            nombre, *entradas[nombre], piezas, semillas, ventana_h,
            resultados[nombre], cadencia_evaluacion, cobertura_continua,
        )
        for nombre in casos
    }


def _opciones_caso(nombre, reparto, zonas, relevo_lavado):
    if zonas is None and nombre in ("propuesto", "continuidad"):
        zonas = diseno.ZONA_POR_RECURSO
    if relevo_lavado is None:
        relevo_lavado = nombre != "actual" and diseno.RELEVO_LAVADO
    return reparto, zonas, relevo_lavado


def _resumir_caso(
    nombre, reparto, zonas, relevo_lavado, piezas, semillas, ventana_h,
    resultados, cadencia_evaluacion, cobertura_continua,
):
    replicas = [
        {"semilla": semilla, "por_familia": resultados[semilla]} for semilla in semillas
    ]
    familias = sorted({f for replica in replicas for f in replica["por_familia"]})
    resumen_familia = {
        familia: {
            "media_semillas_pz_h": sum(
                replica["por_familia"][familia]["caudal_pz_h"] for replica in replicas
            )
            / len(replicas),
            "minimo_semilla_pz_h": min(
                replica["por_familia"][familia]["caudal_pz_h"] for replica in replicas
            ),
        }
        for familia in familias
    }
    return {
        "fases_manuales_unidas": nombre == "continuidad",
        "dotacion_efectiva_motor": configurar_entradas(
            reparto,
            zonas,
            semilla=semillas[0],
            relevo_lavado=relevo_lavado,
        )[3]["dotacion"],
        "zonas": zonas or {},
        "regimen_pausas": "cobertura_continua" if cobertura_continua else "oleadas_sin_cobertura",
        "relevo_cul03": relevo_lavado and not cobertura_continua,
        "politica": "máquinas A_T=98 % del contraste anual cov4; preventivo cov4, reparto mecánico 70/30",
        "colas_y_plazas_culata": {"colas": COLAS_CULATA, "plazas": PLAZAS_CULATA},
        "cadencia_entrada_saturada_pz_h": CADENCIA_ENTRADA,
        "cadencia_evaluacion_pz_h": cadencia_evaluacion,
        "piezas_por_familia": piezas,
        "ventana_evaluacion_h": list(ventana_h),
        "replicas": replicas,
        "resumen_por_familia": resumen_familia,
        **diagnostico(resumen_familia, cadencia_evaluacion),
    }


def diagnostico(resumen, cadencia, reserva=RESERVA_COMPARACION):
    """La reserva compara alternativas. El plazo depende del calendario y de los cupos."""
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    margen = min(v["minimo_semilla_pz_h"] for v in resumen.values()) - cadencia
    return {
        "minimo_teorico_pz_h": {f: n / ajuste.HORAS for f, n in cupos.items()},
        "margen_minimo_sobre_admision_pz_h": margen,
        "sostiene_admision": margen >= 0,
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
    destino=DESTINO,
    cobertura_continua=False,
):
    if piezas < 1800:
        raise ValueError("Se necesitan al menos 1.800 entradas por familia")
    if not semillas:
        raise ValueError("Se necesita al menos una semilla")
    informe = {
        "metodo": "dimensionar_ajuste_minimo_u45.simular_anual: entradas cov4; piloto_integrado_u45._correr: motor",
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
            cobertura_continua=cobertura_continua,
        )
    if destino == DESTINO and cobertura_continua:
        raise ValueError("ensayo-capacidad-reparto-u45.json solo admite pausas en oleadas")
    if destino == DESTINO and any(
        caso["regimen_pausas"] != "oleadas_sin_cobertura"
        for caso in informe["casos"].values()
    ):
        raise ValueError("ensayo-capacidad-reparto-u45.json solo admite pausas en oleadas")
    if destino in (DESTINO, DESTINO_REPARTO_CONTINUA) and (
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
    p.add_argument("--relevo-cul03", action="store_true",
                   help="reparto personalizado histórico con oleadas y cesión desde CUL")
    p.add_argument(
        "--continua",
        action="store_true",
        help="reparto adoptado con cobertura continua; no pisa el registro de oleadas",
    )
    p.add_argument(
        "--continua-comparativa",
        action="store_true",
        help="compara actual, propuesto y continuidad con cobertura continua en destino propio",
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
            relevo_lavado=a.relevo_cul03,
            cobertura_continua=not a.relevo_cul03,
        )
        informe = {"casos": {"personalizado": fila}, "semillas_comunes": list(semillas)}
        destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_PERSONALIZADO
        datos.save(destino, informe, ensure_ascii=False, indent=2)
    else:
        if a.continua_comparativa:
            destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_REPARTO_CONTINUA
            informe = ejecutar(
                piezas=1800 if a.nivel0 else a.piezas,
                semillas=(a.semillas[0],) if a.nivel0 else tuple(a.semillas),
                casos=tuple(a.casos),
                destino=destino,
                cobertura_continua=True,
            )
        elif a.continua:
            destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO_CONTINUA
            informe = ejecutar(
                piezas=1800 if a.nivel0 else a.piezas,
                semillas=(a.semillas[0],) if a.nivel0 else tuple(a.semillas),
                casos=("propuesto",),
                destino=destino,
                cobertura_continua=True,
            )
            if not a.nivel0:
                informe = informe["casos"]["propuesto"]
                datos.save(destino, informe, ensure_ascii=False, indent=2)
        else:
            destino = DESTINO_NIVEL0 if a.nivel0 else DESTINO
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
