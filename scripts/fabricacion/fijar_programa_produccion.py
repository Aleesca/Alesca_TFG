"""Programa de 300000 buenas y rendimiento de diseño extrapolado de Toyota."""


import almacen_datos as datos
from modelo_rechazo_produccion import calcular as modelo_rechazo
from programa_anual import BUENAS_ANUALES

ROOT = datos.ROOT
MODELO = modelo_rechazo()
RENDIMIENTO = MODELO["calidad_estimada"]


def main():
    """Aplica la demanda V300000 y publica la hipótesis de rendimiento en SQLite."""
    calendario = ROOT / "data/emplazamiento/calendario-2025.json"
    valor = datos.load(calendario)
    valor["volumenes_por_familia"] = [BUENAS_ANUALES]
    valor["volumen_referencia_por_familia"] = BUENAS_ANUALES
    valor["decision_demanda"] = (
        "Usuario: única demanda vigente de 300000 piezas buenas/año de culata, tapa de culata y cigüeñal. Se retiran los escenarios 240000 y 360000; eran demandas de salida, no entradas por rechazo."
    )
    datos.save(calendario, valor, ensure_ascii=False, indent=2)
    escenarios = ROOT / "data/emplazamiento/escenarios-produccion.json"
    valor = datos.load(escenarios)
    valor["escenarios"] = [
        e for e in valor["escenarios"] if e["piezas_anuales_por_familia"] == BUENAS_ANUALES
    ]
    assert len(valor["escenarios"]) == 1
    valor["escenarios"][0]["estado"] = "demanda_unica_requerida"
    valor["estado"] = "programa_300000_por_familia_rendimiento_diseno"
    datos.save(escenarios, valor, ensure_ascii=False, indent=2)
    operaciones = ROOT / "data/fabricacion/operaciones-estudio.json"
    valor = datos.load(operaciones)
    valor["dimensionamiento_culata"]["sensibilidad_salida_buena"] = RENDIMIENTO
    valor["dimensionamiento_culata"]["estado_rendimiento"] = (
        "Extrapolación binomial del recuento Toyota, con reserva estadística por separado; no OEE."
    )
    datos.save(operaciones, valor, ensure_ascii=False, indent=2)
    datos.save(
        ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json",
        {
            "estado": "hipotesis_diseno_adoptada_por_el_alumno",
            "definicion_requerida": "Piezas buenas liberadas / preformas admitidas a la ruta interna; separar rechazo de proveedor, retrabajo, FPY, disponibilidad y OEE.",
            "demanda_buena_anual_por_familia": BUENAS_ANUALES,
            "rendimiento_adoptado": dict.fromkeys(
                ("culata", "tapa", "ciguenal"), RENDIMIENTO
            ),
            "criterio_adopcion": "Autorización del alumno: extrapolar como diseño propio la calidad 99.06% de la línea de culatas Toyota a las tres rutas, sin retrabajo modelado. No adoptar su OEE ni sus A y P.",
            "media_adoptada": None,
            "modelo_estadistico": MODELO,
            "consecuencia": "Aplicar η=0.9906 como hipótesis propia a las tres rutas. No es OEE ni media industrial. Separar disponibilidad, velocidad y trabajo manual; no duplicar rechazo por operación ni en retornables de terminado.",
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    main()
