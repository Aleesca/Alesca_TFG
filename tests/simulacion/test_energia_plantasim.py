from types import SimpleNamespace

import pytest

import energia_plantasim as energia


def test_cesta_unica_y_secado_incluido_una_sola_vez():
    modelo = {
        "ruta": {
            op: {"recurso": op, "fases": [{"nombre": nombre}]}
            for op, nombre in (
                ("OP-80", "subida_y_meseta_de_revenido"),
                ("CUL-03", "secado"),
                ("TAP-03", "lavado"),
                ("OP-120", "lavado"),
            )
        },
        "unidades": [{"recurso": "OP-80"}, {"recurso": "CUL-03"}],
    }
    fases = [
        {
            "operacion": op,
            "recurso": op,
            "fase": 1,
            "inicio_s": 0,
            "fin_s": 7200,
            "piezas": list(range(n)),
        }
        for op, n in (("OP-80", 36), ("CUL-03", 1))
    ]
    v = SimpleNamespace(inicio_s=1800, fin_s=5400)
    bandas = energia.estimar(modelo, fases, v, {"CIG": {"buenas": 0}})["bandas"]
    assert bandas["superior"]["kwh"] == pytest.approx(123.5)
    assert bandas["inferior"]["grupos_kwh"]["horno"] == 96
    assert bandas["superior"]["kwh_por_conforme"] is None
