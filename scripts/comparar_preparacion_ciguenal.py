"""Compara el recuento de cigüeñal con la preparación registrada, sin guardar datos."""

from copy import deepcopy
from decimal import Decimal

import almacen_datos as datos
import calcular_recuento_puestos as recuento


def comparar(entradas):
    base = recuento.calcular(**entradas)
    preparada = deepcopy(base)
    por_recurso = {fila["recurso"]: fila for fila in preparada["puestos"]}
    for op in entradas["ruta"]["operaciones"]:
        if not op["id"].startswith("CIG-"):
            continue
        fila = por_recurso[op["recurso"]]
        carga = Decimal(str(fila["residencia_equivalente_s_pieza"]))
        carga += Decimal(str(op["preparacion_amortizada_s_pieza"]))
        fila["residencia_equivalente_s_pieza"] = float(carga)

    horas = preparada["horas_nominales_comunes"]
    for fila in preparada["puestos"]:
        carga = Decimal(str(fila["residencia_equivalente_s_pieza"]))
        fila["unidades_nominales"] = recuento.numero_unidades(carga, horas)
        fila["unidades_con_calidad_y_disponibilidad_hipotesis"] = int(
            (Decimal(fila["entradas_anuales_hipotesis"]) * carga
             / (Decimal(str(horas)) * 3600 * Decimal("0.85")))
            .to_integral_value(rounding="ROUND_CEILING")
        )
    return base, preparada


def main():
    entradas = {k: datos.load(recuento.ROOT / v) for k, v in recuento.ENTRADAS.items()}
    base, preparada = comparar(entradas)
    anteriores = {f["recurso"]: f for f in base["puestos"]}
    print("Recuento con preparación CIG registrada; escenario de comparación, no dotación adoptada.")
    print("| Recurso | Carga sin / con preparación CIG (s/pieza) | Nominal sin / con | Con pérdidas sin / con |")
    print("| --- | ---: | ---: | ---: |")
    for fila in preparada["puestos"]:
        anterior = anteriores[fila["recurso"]]
        if fila["residencia_equivalente_s_pieza"] == anterior["residencia_equivalente_s_pieza"]:
            continue
        print(f"| {fila['puesto']} | {anterior['residencia_equivalente_s_pieza']:.3f} / "
              f"{fila['residencia_equivalente_s_pieza']:.3f} | "
              f"{anterior['unidades_nominales']} / {fila['unidades_nominales']} | "
              f"{anterior['unidades_con_calidad_y_disponibilidad_hipotesis']} / "
              f"{fila['unidades_con_calidad_y_disponibilidad_hipotesis']} |")


if __name__ == "__main__":
    main()
