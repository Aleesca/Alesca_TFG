"""Compara los parques de CUL-01 ante una misma parada puntual de CUL-A."""

from bisect import bisect_left, bisect_right
from itertools import pairwise

import almacen_datos as datos
import simular_reparto_local_culata as local
from simulacion_estocastica.campana import fallo_centro_culata

DESTINO = "data/distribucion-planta/resultados/parada-cul-a.json"
INICIO = 1_800
BLOQUE = 20  # Un reglaje de grupo y cinco cunas.
CASOS = {"I-45": (1, 1, 1, 1), "U-45": (1, 1, 1, 2)}


def _recuperacion(nominal, parada, *, intervalo, inicio_s, reparacion_s):
    """Mide el ritmo y el atraso frente al nominal emparejado."""
    inicio, cierre = local.VENTANA_DEFECTO
    cortes = list(range(inicio, cierre + 1, BLOQUE))
    n_nominal = [bisect_left(nominal, corte * intervalo) for corte in cortes]
    n_parada = [bisect_left(parada, corte * intervalo) for corte in cortes]
    saldo = [a - b for a, b in zip(n_nominal, n_parada, strict=True)]
    instantes = {t for t in (*nominal, *parada) if inicio_s <= t < cierre * intervalo}
    maximo = max(
        (bisect_right(nominal, t) - bisect_right(parada, t) for t in instantes),
        default=0,
    )
    # Dos bloques consecutivos con, al menos, las salidas del nominal en cada bloque.
    ritmo = next(
        (
            cortes[i + 2] * intervalo - reparacion_s
            for i, corte in enumerate(cortes[:-2])
            if corte * intervalo >= reparacion_s
            and saldo[i] >= saldo[i + 1] >= saldo[i + 2]
        ),
        None,
    )
    # La absorción debe persistir en todos los cortes hasta el final y tener
    # al menos un corte posterior de confirmación, mientras hay alimentación.
    ultimo_atraso = max((i for i, d in enumerate(saldo) if d > 0), default=-1)
    absorcion = next(
        (
            corte * intervalo - reparacion_s
            for i, corte in enumerate(cortes[:-1])
            if i > ultimo_atraso and corte * intervalo >= reparacion_s
        ),
        None,
    )
    return {
        "deficit_maximo_piezas": max(0, maximo, saldo[-1]),
        "saldo_al_cierre_piezas": saldo[-1],
        "ritmo_desde_reparacion_s": ritmo,
        "absorcion_desde_reparacion_s": absorcion,
        "cortes_entradas": cortes,
        "saldo_en_cortes_piezas": saldo,
        "salidas_parada_por_bloque": [b - a for a, b in pairwise(n_parada)],
    }


def calcular():
    """Simula el par nominal y con parada S3 en CUL-01 para los casos configurados."""
    encaje = datos.load(local.ROOT / local.ENCAJE_PATH)
    ref = local.det.construir_referencia()
    fases = local._cargar_fases_cul01(ref)
    intervalo = ref["intervalo_s"]
    inicio_s = INICIO * intervalo
    duracion = fallo_centro_culata(ref).reparacion_s
    resultados = {}
    for layout, medios in CASOS.items():
        geoms = {
            parque: local.extraer_geometria_local(
                layout, parque_49=parque == 44, encaje=encaje
            )
            for parque in (44, 45)
        }

        def simular(parque, parada):
            return local.simular_reparto_local(
                geoms[parque],
                ref,
                fases,
                n_medios_local=medios,
                parada=parada,
                registrar_salidas=True,
            )

        nominales = {parque: simular(parque, None) for parque in (44, 45)}
        # Se para el primer puesto de CUL-A que esté en fase automática a la
        # entrada INICIO en ambos parques.
        for puesto in geoms[45]["slots"]["CUL-01-A"]:
            if puesto not in geoms[44]["slots"]["CUL-01-A"]:
                continue
            try:
                paradas = {
                    parque: simular(
                        parque, local.ParadaCULA(puesto, inicio_s, duracion)
                    )
                    for parque in (44, 45)
                }
            except ValueError as error:
                if "fase automática activa" not in str(error):
                    raise
                continue
            break
        else:
            raise ValueError(f"Ningún puesto de CUL-A está mecanizando en {layout}")
        for parque in (44, 45):
            nominal, fallo = nominales[parque], paradas[parque]
            tiempos_nominal = nominal.pop("instantes_salida_s")
            tiempos_fallo = fallo.pop("instantes_salida_s")
            if (
                tiempos_nominal[: bisect_left(tiempos_nominal, inicio_s)]
                != tiempos_fallo[: bisect_left(tiempos_fallo, inicio_s)]
            ):
                raise AssertionError("La pareja de corridas difiere antes de la parada")
            resultados[f"{layout}_{parque}"] = {
                "puesto": puesto,
                "nominal": nominal,
                "parada": fallo,
                "recuperacion": _recuperacion(
                    tiempos_nominal,
                    tiempos_fallo,
                    intervalo=intervalo,
                    inicio_s=inicio_s,
                    reparacion_s=inicio_s + duracion,
                ),
            }
    return {
        "alcance": "Parada S3 añadida al reloj nominal en CUL-01 con descarga libre (44 vs 45 CNC). "
        "Se reanuda la fase automática interrumpida y se omite el puesto en nuevos despachos "
        "durante la parada. Se conservan las entregas previamente reservadas.",
        "intervalo_nominal_s": intervalo,
        "inicio_parada_s": inicio_s,
        "duracion_parada_s": duracion,
        "entradas_por_bloque": BLOQUE,
        "casos": resultados,
    }


def main():
    """Calcula y guarda en SQLite el contraste de parada puntual en CUL-A."""
    resultado = calcular()
    datos.save(local.ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    for nombre, caso in resultado["casos"].items():
        rec = caso["recuperacion"]
        print(
            f"{nombre}: máximo {rec['deficit_maximo_piezas']}, "
            f"saldo {rec['saldo_al_cierre_piezas']}, "
            f"ritmo {rec['ritmo_desde_reparacion_s']} s, "
            f"absorción {rec['absorcion_desde_reparacion_s']} s"
        )


if __name__ == "__main__":
    main()
