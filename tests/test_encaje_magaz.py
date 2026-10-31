"""Contención, balance sin duplicados y cota rectangular en giro libre."""

import importlib.util
import json
import math
import sys
from pathlib import Path

import pytest

pytest.importorskip("shapely", reason="requiere uv run --group geometria")
pytest.importorskip("matplotlib", reason="requiere uv run --group geometria")
from shapely.affinity import rotate
from shapely.geometry import Polygon, shape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "encaje_magaz", ROOT / "scripts/calcular_encaje_magaz.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.fixture
def config():
    return json.loads((ROOT / M.CONFIG).read_text(encoding="utf-8"))


def test_resumen_conserva_el_balance_auxiliar():
    full = json.loads(
        (ROOT / "results/emplazamiento/encaje-magaz.json").read_text(encoding="utf-8")
    )
    saved = json.loads(
        (ROOT / "results/emplazamiento/encaje-magaz-resumen.json").read_text(
            encoding="utf-8"
        )
    )
    assert saved == M.magaz_summary(full)


def test_balance_contencion_y_segregacion(config):
    result, shapes, _, _, bays, _ = M.calculate(config)
    b = result["balance_m2"]
    assert b["nave"] == 7850
    assert b["almacen"] == pytest.approx(4811.06)
    assert b["adicional_cubierto"] == pytest.approx(3038.94)
    assert b["suma_sin_duplicar"] == pytest.approx(result["area_cartografica_m2"])
    # La banda 3200–4800 m² exigía el patio este, junto al mecanizado.
    # El frente oeste del almacén deja la reserva por debajo de ese intervalo.
    assert shapes["patio_oriental"].bounds[2] <= 15 + 1e-6
    assert b["camiones_sin_duplicar"] == pytest.approx(2697.19, abs=0.05)
    assert b["camiones_sin_duplicar"] < 3200
    assert len(bays) == 32
    assert sum(p.area for p in bays) == 32 * 2.5 * 5
    assert result["verificaciones"]["reserva_giro_contenida"] is False
    assert shapes["retorno"].difference(shapes["parcela"]).area > 0
    assert shapes["retorno"].intersection(shapes["nave"]).area > 0
    assert shapes["camiones_union"].geom_type == "Polygon"
    assert shapes["circuito"].geom_type == "Polygon"
    assert len(shapes["circuito"].interiors) == 1
    for key in ("nave", "camiones_union", "personal_union"):
        assert shapes["parcela"].buffer(1e-6).covers(shapes[key])
    for a, other in (
        ("nave", "camiones_union"),
        ("personal_union", "camiones_union"),
        ("personal_union", "nave"),
        ("drop", "circuito"),
        ("espera", "circuito"),
    ):
        assert shapes[a].intersection(shapes[other]).area < 1e-6
    assert result["colindancias"][0]["longitud_m"] == pytest.approx(129.93, abs=0.01)
    assert result["colindancias"][1]["longitud_m"] == pytest.approx(106.61, abs=0.01)
    assert result["frentes"]["Quinones"]["longitud_m"] == pytest.approx(
        193.75, abs=0.01
    )
    assert b["techo_ficha_base_catastral"] == pytest.approx(13363.84)


def test_distancias_independientes_y_transformacion_utm(config):
    result, shapes, _, _, _, _ = M.calculate(config)
    # Distancia punto-segmento con producto escalar, sin usar distance de GEOS.
    building_vertices = list(shapes["nave"].exterior.coords)
    for key, data in result["frentes"].items():
        lines = shape(data["geometria_local"])
        lines = list(lines.geoms) if hasattr(lines, "geoms") else [lines]
        distances = []
        for p in building_vertices:
            for line in lines:
                a, b = list(line.coords)
                dx, dy = b[0] - a[0], b[1] - a[1]
                t = max(
                    0,
                    min(
                        1,
                        ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy),
                    ),
                )
                distances.append(math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
        assert min(distances) >= config["retranqueos_m"][key]
        assert min(distances) == pytest.approx(
            result["separaciones_nave"][key]["minima_m"]
        )
    world = shape(result["geometrias"]["nave"]["utm"])
    assert world.area == pytest.approx(shapes["nave"].area, abs=1e-6)
    assert world.bounds[0] > 379000
    assert world.bounds[1] > 4649000


def test_cota_rectangular_con_caso_analitico():
    # Triángulo rectángulo isósceles de área 5000: máximo rectangular = 2500.
    triangle = Polygon([(0, 0), (100, 0), (0, 100)])
    bound = M.rectangular_bound(triangle)
    assert bound["maximo_muestreado_trapecio_m2"] == pytest.approx(2500)
    assert 2500 <= bound["cota_superior_giro_libre_m2"] < 2550
    for angle in (7.37, 24.12, 71.73):
        rotated = rotate(triangle, angle, origin=(0, 0))
        bound = M.rectangular_bound(rotated)
        assert bound["cota_superior_giro_libre_m2"] >= 2500
        assert Polygon(bound["trapecio_exterior_local_m"]).buffer(1e-6).covers(rotated)


def test_magaz_descarta_rectangulo_unico_sin_descartar_variante(config):
    result = M.calculate(config)[0]
    bound = result["cota_nave_rectangular"]
    assert bound["cota_superior_giro_libre_m2"] < 6801
    assert bound["nave_escenario_compacto_m2"] == pytest.approx(7451.06)
    assert bound["rectangulo_unico_descartado_bajo_hipotesis"]
    assert result["verificaciones"]["contencion_y_retranqueos_nave"]
    assert not result["verificaciones"]["nave_rectangular_completa"]
    assert not result["verificaciones"]["barrido_vehiculos_validado"]
    programme = result["contraste_programa_actual"]
    assert programme["reservas_adicionales_m2"] == [2640, 4868.06]
    assert programme["escenario_cubierto_inicial_m2"] == pytest.approx(
        [7451.06, 9679.12]
    )
    assert programme["escenario_compacto_cubierto_por_area"]
    assert not programme["escenario_holgado_cubierto_por_area"]
    assert programme["margen_frente_escenario_holgado_m2"] == pytest.approx(-1829.12)
    assert not programme["distribucion_funcional_validada"]


@pytest.mark.parametrize(
    "field,value,error",
    [
        (
            "retranqueos_m",
            {"Quinones": 14, "La_Montana_y_testero": 10, "vecino_oeste": 5},
            "retranqueos",
        ),
        ("aparcamiento_caja_m", [20, 20, 60, 36], "solapado"),
        ("almacen_origen_local_m", [100, 50], "almacén"),
        ("drop_caja_m", [90, 4, 130, 8], "calzada"),
        ("funciones_adicionales_m2", [2000, 4000], "desfasado"),
    ],
)
def test_rechaza_invasiones_o_fuente_desfasada(config, field, value, error):
    config[field] = value
    with pytest.raises(ValueError, match=error):
        M.calculate(config)


def test_rechaza_identidad_de_parcela(config):
    config["parcelas"][0]["rc"] = "OTRA"
    with pytest.raises(ValueError, match="Identidad"):
        M.calculate(config)
