"""Pruebas unitarias del renderizador nativo de gráficas de PlantaSim."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "plantasim_graficos",
    ROOT / "visor/kit/exts/plantasim.simulador/plantasim/simulador/graficos.py",
)
graficos = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(graficos)


def _informe_ejemplo():
    pares = [
        {
            "replica": i,
            "campana": "0123456789abcdef",
            "A": {
                "CUL": 430 + i,
                "TAP": 428,
                "CIG": 425,
                "bloqueo_min": 12.0 + i,
                "espera_mantenimiento_min": 4.0 + 0.5 * i,
            },
            "B": {
                "CUL": 430 + i,
                "TAP": 429,
                "CIG": 425,
                "bloqueo_min": 11.5 + i,
                "espera_mantenimiento_min": 3.2 + 0.4 * i,
            },
        }
        for i in range(6)
    ]
    difs = {}
    for k in graficos.CLAVES_KPI:
        deltas = [p["B"][k] - p["A"][k] for p in pares]
        media = sum(deltas) / len(deltas)
        difs[k] = {
            "media": media,
            "n": len(pares),
            "desviacion": 0.2,
            "ic95_inf": media - 0.3,
            "ic95_sup": media + 0.3,
        }
    return {"pares": pares, "diferencias": difs}


def test_todas_las_vistas_de_campana_renderizan_en_oscuro_y_claro():
    informe = _informe_ejemplo()
    for vista, _ in graficos.VISTAS_CAMPANA:
        for oscuro in (True, False):
            img = graficos.dibujar_campana(
                informe, "espera_mantenimiento_min", vista, ancho=800, alto=320, oscuro=oscuro
            )
            arr = graficos.como_rgba(img)
            assert arr.shape == (320, 800, 4)
            assert arr.dtype.name == "uint8"
            assert arr[:, :, :3].std() > 5.0


def test_smore_y_diferencias_soportan_cambio_constante_nulo():
    informe = _informe_ejemplo()
    for vista in ("diferencias", "distribucion", "smore"):
        img = graficos.dibujar_campana(informe, "CUL", vista, ancho=640, alto=280, oscuro=True)
        arr = graficos.como_rgba(img)
        assert arr.shape == (280, 640, 4)
        assert arr[:, :, :3].std() > 5.0


def test_vistas_de_turno_renderizan_con_datos_y_sin_colas():
    datos = {
        "familias": [
            {
                "nombre": "Culata",
                "paso": {"automatico": 900, "colas": 300, "misiones": 180},
                "tiempos": {"automatico": 7200, "manual": 1200, "libre": 6000},
            },
            {
                "nombre": "Tapa",
                "paso": {"automatico": 600, "colas": 200},
                "tiempos": {"automatico": 6000, "bloqueos": 900, "libre": 7500},
            },
            {
                "nombre": "Cigüeñal",
                "paso": {"automatico": 1500, "bloqueos": 400, "misiones": 240},
                "tiempos": {"automatico": 9000, "reparacion": 600, "libre": 4800},
            },
        ],
        "colas_horarias": {
            "series": [
                {"cola": "ALM-ENT/CUL", "horas": {"8": 12, "9": 15, "10": 9}},
                {"cola": "ALM-ENT/TAP", "horas": {"8": 8, "9": 10, "10": 7}},
            ]
        },
    }
    for vista, _ in graficos.VISTAS_TURNO:
        img = graficos.dibujar_turno(datos, vista, ancho=800, alto=260, oscuro=True)
        arr = graficos.como_rgba(img)
        assert arr.shape == (260, 800, 4)
        assert arr[:, :, :3].std() > 5.0
    vacio = graficos.dibujar_turno(
        {"familias": [], "colas_horarias": None}, "colas", ancho=400, alto=200
    )
    assert vacio.size == (400, 200)


def test_validacion_escenario_informe_y_csv():
    import pytest

    limpio, avisos = graficos.validar_escenario(
        {"retrabajo_cada": 50, "tecnicos": {"poli": 3}, "dotacion": {"TAP": 13}}
    )
    assert limpio["retrabajo_cada"] == 50
    assert any("cada 50" in a for a in avisos)
    assert any("puestos fijos" in a for a in avisos)
    assert any("numéricamente" in a for a in avisos)
    with pytest.raises(ValueError, match="desconocido"):
        graficos.validar_escenario({"parque_extra": {"centro_tapa": 1}})
    with pytest.raises(ValueError):
        graficos.validar_escenario({"retrabajo_cada": True})

    informe = _informe_ejemplo()
    informe["manifiesto"] = {"schemaVersion": 1, "base": "A996_base", "replicas": 6, "semilla": 1}
    assert graficos.validar_informe(informe) is informe
    csv = graficos.csv_pares(informe).splitlines()
    assert csv[0] == "replica,indicador,A,B,B-A"
    assert len(csv) == 1 + 6 * len(graficos.CLAVES_KPI)

    roto = {
        **informe,
        "diferencias": {
            **informe["diferencias"],
            "CUL": {**informe["diferencias"]["CUL"], "ic95_inf": 5.0},
        },
    }
    with pytest.raises(ValueError, match="incoherente"):
        graficos.validar_informe(roto)
