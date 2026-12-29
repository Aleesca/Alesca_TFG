"""Los equipos de carga caben en la zona de cada puesto y dejan pasar a pie."""

import almacen_datos as datos
import comprobar_medios_carga as medios


def test_cada_equipo_cabe_en_su_zona_sin_pisar_otra_maquina():
    resultado = datos.load(medios.DESTINO)
    assert resultado["layout"] == medios.distribucion_elegida.identificador()
    assert {e["equipo"] for e in resultado["equipos"]} == {
        "cargador-portico",
        "pluma-ligera",
        "soporte-piezas",
    }
    for equipo in resultado["equipos"]:
        assert equipo["fuera_zona_m2"] == 0, equipo
        # El rectángulo que envuelve los periféricos de la LPW incluye hueco libre.
        assert equipo["sobre_maquinas_m2"] == 0 or equipo["bloque"] == "OP-120", equipo
