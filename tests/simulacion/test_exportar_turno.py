"""Aceptación del recorte interior y del caso mínimo de la especificación U-45."""

from collections import Counter

import exportar_turno as exportar
from simulador import motor, planta


def test_recorte_interior_conserva_visitas_y_ocupacion(monkeypatch):
    # Cuatro horas bastan para cruzar una repetición de cesta. El visor prueba el turno completo.
    monkeypatch.setattr(exportar, "N", 360)
    monkeypatch.setattr(exportar, "A", 7200)
    monkeypatch.setattr(exportar, "B", 21600)
    turno = exportar.calcular()
    modelo = turno["modelo"]
    assert len(modelo["unidades"]) == 116
    assert modelo["ruta"]["OP-60"]["recurso"] == modelo["ruta"]["OP-110"]["recurso"]
    assert all(u["bloque"] != "OP-20-RES" for u in modelo["unidades"])
    assert all(b["inicial"] and b["final"] for b in turno["balance"].values())
    fases = turno["eventos"]["fases"]
    assert any(e["inicio_s"] < exportar.A < e["fin_s"] for e in fases)
    lavado = [e for e in fases if e["operacion"] == "TAP-03"]
    assert any(2 in e["visitas"] for e in lavado)
    assert all(len(e["piezas"]) == 4 for e in lavado)


def test_cuatro_tapas_una_cesta():
    caso = planta.det.construir_referencia()
    ruta = planta.rutas_dedicadas(caso)["TAP"]
    r = motor.simular(
        {"TAP": ruta}, planta.parque_instalado(caso), [motor.Llegadas("TAP", 4, 67)], comprobar=True
    )
    pasos = Counter(p for viaje in r.intervalos.values() for p in viaje)
    assert pasos.total() == 20
    assert [n for (op, *_), n in pasos.items() if op == "TAP-03"] == [4]
