import almacen_datos as datos
import calcular_costes_estanterias_manutencion as mod


def test_resultado_publicado_coincide():
    assert datos.load(mod.DESTINO) == mod.calcular_modelo(mod._leer_entradas())
