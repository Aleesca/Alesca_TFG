"""Qué hace que un cálculo se repita y qué no."""

import almacen_datos as datos
import comprobar_resultados
import regenerar

ENTRADA, SALIDA = "data/fabricacion/entrada.json", "results/fabricacion/salida.json"
ORDEN = "calculo.py"


def test_solo_repite_si_cambia_un_valor_leido_o_lo_guardado(store, tmp_path, monkeypatch):
    accesos = tmp_path / "accesos"
    accesos.mkdir()
    datos.save(ENTRADA, {"piezas": 12, "nota": "antigua"})
    with monkeypatch.context() as calculo:
        calculo.setenv(datos.REGISTRO, str(accesos))
        datos.save(SALIDA, {"doble": 2 * datos.load(ENTRADA, pointer="/piezas")})
    monkeypatch.setattr(regenerar, "huella_codigo", lambda orden: "igual")
    estado = {ORDEN: {"codigo": "igual", **regenerar.leer_accesos(accesos)}}
    assert regenerar.motivo(ORDEN, estado) is None

    datos.save(ENTRADA, {"piezas": 12, "nota": "nueva"})
    assert regenerar.motivo(ORDEN, estado) is None
    datos.save(ENTRADA, {"piezas": 13, "nota": "nueva"})
    assert "entrada.json/piezas" in regenerar.motivo(ORDEN, estado)
    datos.save(ENTRADA, {"piezas": 12})
    datos.save(SALIDA, {"doble": 25})
    assert "salida.json" in regenerar.motivo(ORDEN, estado)


def test_el_codigo_cambia_con_un_valor_y_no_con_un_comentario(tmp_path):
    def huella(nombre, texto):
        archivo = tmp_path / nombre
        archivo.write_text(texto, encoding="utf-8")
        return regenerar._analizar(archivo)[0]

    original = huella("a.py", 'def f():\n    """Suma."""\n    return 1 + 2\n')
    assert huella("b.py", 'def f():\n    """Otra."""\n    # nota\n    return (1 + 2)\n') == original
    assert huella("c.py", 'def f():\n    """Suma."""\n    return 1 + 3\n') != original


def test_regenera_todo_lo_que_comprueba_la_ci():
    ordenes = {
        parte for grupo in regenerar.TAREAS for orden in grupo for parte in orden.split(" && ")
    }
    assert set(comprobar_resultados.PRODUCTORES) <= ordenes
    assert set(regenerar.REANUDAN) <= ordenes
    assert all((datos.ROOT / "scripts" / orden.split()[0]).is_file() for orden in ordenes)
