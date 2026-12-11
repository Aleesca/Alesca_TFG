"""Reproducibilidad del Bloque 4.2b."""
from fractions import Fraction

import almacen_datos as datos
import calcular_costes_maquinaria_especial as mod


def test_resultados_guardados():
    entradas = mod.leer_entradas()
    assert datos.load(mod.DESTINO) == mod.calcular_modelo(entradas)
    assert datos.load(mod.DESTINO_CENSO) == mod.calcular_censo_electrico(entradas)


def test_parque_y_amortizacion():
    e = mod.leer_entradas()
    assert sum(e["parque"].values()) == 28
    modelo = mod.calcular_modelo(e)
    for resultado in [modelo["base"]] + [s["resultado"] for s in modelo["sensibilidades"].values()]:
        coef = Fraction(resultado["coeficiente_exacto"])
        lineas = resultado["lineas"]
        assert resultado["total"]["capex_eur"] == sum(x["capex_eur"] for x in lineas)
        assert resultado["total"]["amortizacion_anual_eur"] == round(sum(x["amortizacion_anual_eur"] for x in lineas), 2)
        for linea in lineas:
            assert linea["capex_eur"] == linea["unidades"] * linea["unitario_eur"]
            assert linea["amortizacion_anual_eur"] == round(float(Fraction(str(linea["capex_eur"])) * coef), 2)
        assert lineas[0]["unidades"] == 2
        assert resultado["familias"]["ciguenal"]["alcance_parcial"] is True
        assert "coste_eur_pieza_buena" not in resultado["total"]
    assert modelo["base"]["total"]["capex_eur"] == 2 * mod.PRECIO_HAAS_ST30L_EUR + 3999 + 4357 + 3000 + 10748


def test_censo():
    censo = mod.calcular_censo_electrico(mod.leer_entradas())
    for equipo in censo["equipos"]:
        assert all(equipo[k] is None for k in mod.CAMPOS_ENERGIA_PENDIENTES)
        assert equipo["potencia_acometida_kw"] is None
    assert censo["resumen"] == {"calefaccion_op80_kw": 288, "husillo_max_op100_kw": 44.8, "husillo_mollart_kw": 22.5, "cortadora_kw": 3}
    assert next(eq for eq in censo["equipos"] if eq["id"] == "OP-100")["aire_comprimido"] is None
    assert next(eq for eq in censo["equipos"] if eq["id"] == "OP-70")["salida_mf_kw_max"] == 1500
