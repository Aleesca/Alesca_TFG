"""La sensibilidad de pesos no sustituye la cota inferior del escenario base."""

import importlib.util
import json
from pathlib import Path

import emplazamiento_ahp

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "sensibilidad", ROOT / "scripts/calcular_sensibilidad_pesos_directos.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def cargar():
    return {
        nombre: json.loads((ROOT / ruta).read_text(encoding="utf-8"))
        for nombre, ruta in (
            ("balance", M.BALANCE),
            ("infra", M.INFRA),
            ("matriz", M.MATRIZ),
            ("encaje", M.ENCAJE),
            ("envolvente", M.ENVOLVENTE),
        )
    }


def test_la_propuesta_es_la_cota_inferior_base_y_no_elige():
    datos = cargar()
    resultado = M.calcular(
        datos["balance"],
        datos["infra"],
        datos["matriz"],
        datos["encaje"],
        datos["envolvente"],
    )
    assert resultado["emplazamiento_elegido"]["espacio_id"] == "ESP-CYL-01"
    assert resultado["veredictos"]["propuesta"]["espacio_id"] == "ESP-CYL-01"
    assert set(resultado["veredictos"]["propuesta"]["veredictos"].values()) == {
        "cumplimiento"
    }
    incompatibles = {
        fila["espacio_id"]
        for fila in resultado["veredictos"]["configuraciones_incompatibles"]
    }
    assert incompatibles == {"ESP-CYL-01", "ESP-CYL-02", "ESP-GAL-01"}
    base = resultado["sensibilidad"]["escenario_base"]
    assert base["maxima_cota_inferior"] == ["ESP-CYL-01"]
    # Las medidas de seguridad sin respaldo primario conservan intervalo;
    # la elección aceptada no exige una dominancia que ya no está demostrada.
    assert base["cota_inferior_supera_las_demas_superiores"] is False
    resumen = resultado["sensibilidad"]["resumen"]
    assert resumen["casos"] == 60
    assert resumen["casos_con_la_misma_lider"] == 60


def test_la_perturbacion_coincide_con_el_reeescalado_vigente():
    pesos = {"a": 0.2, "b": 0.3, "c": 0.5}
    assert M.perturbar(pesos, "a", 0.1) == emplazamiento_ahp.perturb(pesos, "a", 0.1)
    assert pesos == {"a": 0.2, "b": 0.3, "c": 0.5}
