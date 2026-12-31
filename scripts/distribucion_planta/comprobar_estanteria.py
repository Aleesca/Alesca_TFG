"""Contrasta la carga de los largueros y los bastidores de almacén con una estantería de catálogo."""

import almacen_datos as datos
import geometria_logistica as geometria

DESTINO = "data/distribucion-planta/resultados/capacidad-estanteria.json"
ALMACENAMIENTO = "data/emplazamiento/almacenamiento-preliminar.json"
BASTIDORES_POR_TRAMO = 2
MONTANTE_MM = 90
# PR 600 de SSI Schäfer: luz libre, carga por par de largueros y carga por bastidor en kg.
# La luz y la separación de niveles se redondean a la fila mayor, que admite menos carga.
LUZ_MM = 2200
LARGUEROS_KG = {"CE 80/40": 2200, "CE 100/40": 3150, "CE 110/40": 3550}
SEPARACION_MM = 2000
BASTIDORES_KG = {"P73": 5350, "P93": 7550, "P95": 9450}
# La tabla de bastidores vale para filas de cinco tramos o más con este larguero.
LARGUERO_TABLA = "CE 110/40"


def _uso(admisible, carga):
    return {
        k: {"admisible_kg": v, "uso_pct": round(100 * carga / v, 1)} for k, v in admisible.items()
    }


def main():
    unidad = datos.load(
        ALMACENAMIENTO, pointer="/politica_entrada_y_retornables/limite_masa_unidad_kg"
    )
    almacenes = geometria.almacenes()
    niveles = {a["niveles"] for a in almacenes.values()}
    if len(niveles) != 1:
        raise ValueError("Los almacenes no tienen los mismos niveles")
    # El primer nivel descansa en el suelo.
    con_larguero = niveles.pop() - 1
    por_par = BASTIDORES_POR_TRAMO * unidad
    por_tramo = por_par * con_larguero
    paso = round(1000 * BASTIDORES_POR_TRAMO * geometria.PASO_COLUMNA_M)
    separacion = round(1000 * geometria.PASO_NIVEL_M)
    if separacion > SEPARACION_MM or paso - MONTANTE_MM > LUZ_MM:
        raise ValueError("La geometría del almacén sale de las filas de la tabla")
    bastidores = _uso(BASTIDORES_KG, por_tramo)
    resultado = {
        "unidad_kg": unidad,
        "niveles_con_larguero": con_larguero,
        "separacion_niveles_mm": separacion,
        "carga_por_par_kg": por_par,
        "carga_por_tramo_kg": por_tramo,
        "largueros": _uso(LARGUEROS_KG, por_par),
        "bastidores": bastidores,
        "seleccion": {
            "larguero": LARGUERO_TABLA,
            "bastidor": next(k for k, b in bastidores.items() if b["uso_pct"] <= 100),
        },
        "luz": {
            "paso_del_plano_mm": paso,
            "luz_libre_del_plano_mm": paso - MONTANTE_MM,
            "luz_de_catalogo_mm": LUZ_MM,
            "falta_por_tramo_mm": LUZ_MM + MONTANTE_MM - paso,
            "falta_por_fila_m": {
                k: round(
                    a["columnas"] / BASTIDORES_POR_TRAMO * (LUZ_MM + MONTANTE_MM - paso) / 1000, 2
                )
                for k, a in almacenes.items()
            },
        },
    }
    datos.save(DESTINO, resultado)
    print(resultado)


if __name__ == "__main__":
    main()
