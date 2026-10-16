"""Comprueba soportes exteriores, identidad y limite rectangular independiente del giro."""

import importlib.util
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "cota_rectangular", ROOT / "scripts/calcular_cota_rectangular.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.mark.parametrize("angle", [0, 0.47, 2.1])
def test_triangulo_conocido_rotado(angle):
    # Triangulo horario de area 30 m2; el giro no debe cambiar la cota.
    points = [[0, 0], [0, 6], [10, 0]]
    c, s = math.cos(angle), math.sin(angle)
    points = [[x * c - y * s, x * s + y * c] for x, y in points]
    _, _, area = M.enclosing_triangle(points, [[0, 1], [1, 2], [2, 0]])
    assert area / 2 == pytest.approx(15)


def test_soporte_contiene_saliente_exterior():
    points = [[0, 0], [0, 6], [10, 0], [-0.1, 3]]
    _, planes, area = M.enclosing_triangle(points, [[0, 1], [1, 2], [2, 0]])
    assert area > 30
    for n, bound in planes:
        assert all(M.dot(n, p) >= bound - 1e-7 for p in points)


def test_direcciones_sin_cierre_se_rechazan():
    with pytest.raises(ValueError, match="no encierran|Triangulo degenerado"):
        M.enclosing_triangle([[0, 0], [0, 6], [10, 0]], [[0, 1], [1, 2], [0, 2]])


def test_identidad_incompatible():
    config = json.loads((ROOT / M.CONFIG).read_text(encoding="utf-8"))
    config["referencia_catastral"] = "OTRA"
    with pytest.raises(ValueError, match="Referencia o CRS"):
        M.calculate(config)


def test_magaz_cota_conservadora_y_bloques_actuales():
    config = json.loads((ROOT / M.CONFIG).read_text(encoding="utf-8"))
    result = M.calculate(config)
    origin = result["origen_local_utm_m"]
    triangle = [
        [p[i] - origin[i] for i in range(2)] for p in result["triangulo_vertices_utm_m"]
    ]
    # Verificacion por productos vectoriales, distinta del producto escalar usado.
    for point in result["parcela_vertices_utm_m"]:
        px, py = (point[i] - origin[i] for i in range(2))
        crosses = [
            (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])
            for a, b in zip(triangle, triangle[1:] + triangle[:1], strict=True)
        ]
        assert all(c >= -1e-6 for c in crosses) or all(c <= 1e-6 for c in crosses)
    assert result["vertices_catastrales_comprobados"] == 20
    assert result["area_catastral_declarada_m2"] == 7538
    assert result["cota_superior_rectangulo_m2"] < 3987.5
    assert all(row["excede_cota_cualquier_giro"] for row in result["comparaciones"])
