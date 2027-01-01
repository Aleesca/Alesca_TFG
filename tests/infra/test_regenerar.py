"""Qué hace que un cálculo se repita y qué no."""

import pytest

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


def test_se_detiene_si_dos_calculos_no_dejan_de_cambiarse(store, monkeypatch):
    """Cada uno lee lo que escribe el otro y ninguno se estabiliza."""
    ejecutados = []
    monkeypatch.setattr(regenerar, "TAREAS", (("a.py", "b.py"), ("c.py",)))
    monkeypatch.setattr(regenerar, "motivo", lambda orden, estado: orden != "c.py" and "cambia")
    monkeypatch.setattr(regenerar, "ejecutar", lambda o: ejecutados.append(o) or {"segundos": 0})
    monkeypatch.setattr("sys.argv", ["regenerar.py"])
    with pytest.raises(SystemExit, match="a.py, b.py"):
        regenerar.main()
    assert sorted(ejecutados) == sorted(["a.py", "b.py"] * regenerar.VECES_MAX)


def test_anota_tambien_los_documentos_leidos_enteros_y_los_archivos(store, tmp_path, monkeypatch):
    """Regresión: un cálculo que solo usaba los bytes o la huella no se repetía al cambiar."""
    accesos = tmp_path / "accesos"
    accesos.mkdir()
    solido = tmp_path / "pieza.step"
    solido.write_text("primera", encoding="utf-8")
    datos.save(ENTRADA, {"piezas": 12})
    with monkeypatch.context() as calculo:
        calculo.setenv(datos.REGISTRO, str(accesos))
        datos.read_bytes(ENTRADA)
        datos.digest(solido)
    leidos = {nombre: huella for nombre, _, huella in regenerar.leer_accesos(accesos)["lee"]}
    assert leidos == {ENTRADA: datos.digest(ENTRADA), str(solido): datos.digest(solido)}


def test_sigue_los_modulos_importados_con_ruta_relativa(tmp_path):
    (tmp_path / "vecino.py").write_text("X = 1\n", encoding="utf-8")
    guion = tmp_path / "guion.py"
    guion.write_text("from .vecino import X\nfrom . import vecino\n", encoding="utf-8")
    assert regenerar._analizar(guion)[1] == {tmp_path / "vecino.py"}


def test_dag_ejecuta_en_paralelo_independientes_y_respeta_dependencias(store, monkeypatch):
    import threading
    import time

    estado_inicial = {
        "a.py": {"lee": [], "escribe": [["doc_a.json", None, "h1"]], "segundos": 10.0},
        "b.py": {"lee": [], "escribe": [["doc_b.json", None, "h2"]], "segundos": 10.0},
        "c.py": {
            "lee": [["doc_a.json", None, "h1"]],
            "escribe": [["doc_c.json", None, "h3"]],
            "segundos": 1.0,
        },
    }
    memoria = datos.database_path().parent / "regenerar.json"
    memoria.write_text(__import__("json").dumps(estado_inicial), encoding="utf-8")

    monkeypatch.setattr(regenerar, "TAREAS", (("a.py",), ("b.py",), ("c.py",)))
    monkeypatch.setattr(regenerar, "_es_paralelo", lambda o: o in ("a.py", "b.py"))

    hechos = set()
    activos = 0
    max_activos = 0
    orden_c = []
    candado = threading.Lock()

    def falso_motivo(orden, estado):
        return None if orden in hechos else "pendiente"

    def falso_ejecutar(orden):
        nonlocal activos, max_activos
        with candado:
            activos += 1
            max_activos = max(max_activos, activos)
            if orden == "c.py":
                orden_c.append("a.py" in hechos)
        time.sleep(0.05)
        with candado:
            activos -= 1
            hechos.add(orden)
        return estado_inicial[orden]

    monkeypatch.setattr(regenerar, "motivo", falso_motivo)
    monkeypatch.setattr(regenerar, "ejecutar", falso_ejecutar)
    monkeypatch.setattr("sys.argv", ["regenerar.py"])
    regenerar.main()

    assert hechos == {"a.py", "b.py", "c.py"}
    assert max_activos == 2  # a.py y b.py se solaparon (4+4 = 8 slots)
    assert orden_c == [True]  # c.py esperó a que terminase a.py
