"""Aceptación del recorte interior y del caso mínimo de la especificación U-45."""

import gzip
import json
from collections import Counter

import exportar_turno as exportar
from simulador import motor, planta


def test_recorte_interior_conserva_visitas_y_ocupacion(tmp_path):
    # Cuatro horas bastan para cruzar una repetición de cesta. El visor prueba el turno completo.
    turno = exportar.calcular(ventana=exportar.Ventana(360, 7200, 21600))
    modelo = turno["modelo"]
    assert len(modelo["unidades"]) == 117
    assert modelo["ruta"]["OP-60"]["recurso"] == modelo["ruta"]["OP-110"]["recurso"]
    assert all(u["bloque"] != "OP-20-RES" for u in modelo["unidades"])
    assert all(b["inicial"] and b["final"] for b in turno["balance"].values())
    fases = turno["eventos"]["fases"]
    assert any(e["inicio_s"] < 7200 < e["fin_s"] for e in fases)
    lavado = [e for e in fases if e["operacion"] == "TAP-03"]
    assert any(2 in e["visitas"] for e in lavado)
    assert all(len(e["piezas"]) == 4 for e in lavado)
    ensayos = turno["eventos"]["ensayos"]
    assert {e["equipo"] for e in ensayos} >= {None, "CMM"}
    assert all(e["inicio_s"] <= e["libre_s"] <= e["fin_s"] for e in ensayos)
    preventivos = turno["eventos"]["preventivos"]
    assert preventivos and all(
        e["tecnico"] in motor.TECNICOS and e["fin_s"] > e["inicio_s"] for e in preventivos
    )
    assert all(
        e["tecnico"] in (*motor.TECNICOS, None) and isinstance(e["preventiva"], bool)
        for e in turno["eventos"]["incidentes"]
    )
    # Con desgaste nominal, la serialización tabular conserva las columnas opcionales alineadas.
    assert any(e.get("intervencion") for e in fases)
    exportar.guardar(turno, tmp_path, version=1)
    with gzip.open(tmp_path / "turno.jsonl.gz", "rt", encoding="utf-8") as archivo:
        archivo.readline()
        paquete = json.loads(archivo.readline())
    cols, *filas = paquete["eventos"]["fases"]
    assert "intervencion" in cols and "con_ajuste" in cols
    assert all(len(fila) == len(cols) for fila in filas)
    idx = cols.index("intervencion")
    assert any(fila[idx] in {"recarga", "sustitucion", "verificacion"} for fila in filas)


def test_cuatro_tapas_una_cesta():
    caso = planta.det.construir_referencia()
    ruta = planta.rutas_dedicadas(caso)["TAP"]
    r = motor.simular(
        {"TAP": ruta}, planta.parque_instalado(caso), [motor.Llegadas("TAP", 4, 67)], comprobar=True
    )
    pasos = Counter(p for viaje in r.intervalos.values() for p in viaje)
    assert pasos.total() == 20
    assert [n for (op, *_), n in pasos.items() if op == "TAP-03"] == [4]
