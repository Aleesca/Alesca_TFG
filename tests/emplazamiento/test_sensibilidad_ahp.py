"""La sensibilidad no fabrica aptitud ni preferencia por una identidad concreta."""

import copy
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "sensibilidad", ROOT / "scripts/emplazamiento/calcular_sensibilidad_ahp.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def test_sin_candidaturas_no_hay_sensibilidad_ni_eleccion():
    result = M.calcular(
        {"parcelas": [], "pendientes_de_admisibilidad": [{"espacio_id": "OTRA"}]}
    )
    assert result["emplazamiento_elegido"] is None
    assert result["sensibilidad"]["estado"] == "no_calculable"
    assert result["sensibilidad"]["casos"] == []


def test_perturbacion_comun_sin_preferencia_arbitraria():
    pesos = {str(i): 1 / 15 for i in range(15)}
    notas = {
        "UNA": {str(i): [80, 100] for i in range(15)},
        "OTRA": {str(i): [20, 30] for i in range(15)},
    }
    result = M.sensibilidad(pesos, notas)
    assert len(result["casos"]) == 60
    assert all(c["dominantes"] == ["UNA"] for c in result["casos"])
    notas["OTRA"] = {str(i): [90, 100] for i in range(15)}
    assert M.sensibilidad(pesos, notas)["escenario_base"]["dominantes"] == []
    assert M.sensibilidad(pesos, {"UNA": notas["UNA"]})["estado"] == "no_calculable"


def test_balance_no_admitido_no_pasa_por_sensibilidad():
    balance = {
        "parcelas": [
            {
                "espacio_id": "OTRA",
                "aptitud": "inconcluso",
                "detalle": [
                    {"criterio": str(i), "peso": 1 / 15, "nota_o_intervalo": [50, 50]}
                    for i in range(15)
                ],
                "intervalo_balance_0_100": [50, 50],
            }
        ]
    }
    with pytest.raises(ValueError, match="admisibilidad"):
        M.cargar_balance(balance)
    balance["parcelas"][0]["aptitud"] = "cumple"
    assert M.cargar_balance(balance)[1]["OTRA"]["0"] == [50, 50]
    bad = copy.deepcopy(balance)
    bad["parcelas"][0]["intervalo_balance_0_100"] = [80, 80]
    with pytest.raises(ValueError, match="reproduce"):
        M.cargar_balance(bad)


def test_la_perturbacion_coincide_con_el_reescalado_vigente():
    pesos = {"a": 0.2, "b": 0.3, "c": 0.5}
    resultado = M.perturbar(pesos, "a", 0.1)
    assert resultado == pytest.approx({"a": 0.22, "b": 0.2925, "c": 0.4875})
    assert sum(resultado.values()) == pytest.approx(1)
    assert pesos == {"a": 0.2, "b": 0.3, "c": 0.5}


def test_inconclusas_solo_con_modo_academico_y_nunca_incumple():
    balance = {
        "modo": M.ACADEMIC_MODE,
        "parcelas": [
            {
                "espacio_id": "SINTETICA",
                "aptitud": "inconcluso",
                "detalle": [
                    {"criterio": str(i), "peso": 1 / 15, "nota_o_intervalo": [0, 100]}
                    for i in range(15)
                ],
                "intervalo_balance_0_100": [0, 100],
            }
        ],
    }
    assert M.cargar_balance(balance)[1]["SINTETICA"]["0"] == [0, 100]
    balance["emplazamiento_elegido"] = "SINTETICA"
    result = M.calcular(balance)
    assert result["emplazamiento_elegido"] == "SINTETICA"
    assert result["origen_eleccion"] == "juicio_academico_registrado_en_balance"
    assert result["sensibilidad"]["estado"] == "no_calculable"
    balance["parcelas"][0]["aptitud"] = "incumple"
    with pytest.raises(ValueError, match="admisibilidad"):
        M.cargar_balance(balance)


def test_logistica_varia_solo_su_nota_sin_imputar_medias():
    criterion = "Integración Logística"
    weights = {criterion: 0.2, **{str(i): 0.8 / 14 for i in range(14)}}
    notes = {
        "UNA": {criterion: [50, 50], **{str(i): [0, 100] for i in range(14)}},
        "OTRA": {criterion: [50, 50], **{str(i): [0, 100] for i in range(14)}},
    }
    matrix = {
        "parcelas": [
            {
                "espacio_id": identity,
                "evidencia_criterios": [
                    {
                        "criterio": criterion,
                        "medida": {
                            "escenarios": [
                                {
                                    "escenario": "BASE",
                                    "arcos_km": [50, 700, 300],
                                    "notas_por_arco": [100, 0, 50],
                                    "nota_referencia": 50,
                                },
                                {
                                    "escenario": "DESTINO_EUROPEO",
                                    "arcos_km": [50, 700, 1500],
                                    "notas_por_arco": [100, 0, 0],
                                    "nota_referencia": 25,
                                },
                            ]
                        },
                    }
                ],
            }
            for identity in notes
        ]
    }
    result = M.sensibilidad_logistica(weights, notes, matrix)
    assert len(result["casos"]) == 6
    european = result["casos"][3]
    assert european["escenario"] == "DESTINO_EUROPEO"
    assert european["detalle"]["UNA"]["nota_logistica"] == 37.5
    assert european["cotas"]["UNA"] == pytest.approx([7.5, 87.5])
    assert all(case["dominantes"] == [] for case in result["casos"])
    assert notes["UNA"][criterion] == [50, 50]
    notes["UNA"][criterion] = [25, 75]
    with pytest.raises(ValueError, match="BASE puntual"):
        M.sensibilidad_logistica(weights, notes, matrix)


def test_sesenta_vectores_conservan_pesos_y_las_dos_cotas():
    weights = {str(i): 1 / 15 for i in range(15)}
    notes = {identity: {k: [0, 100] for k in weights} for identity in ("A", "B")}
    result = M.sensibilidad(weights, notes)
    assert len(result["casos"]) == 60
    for case in result["casos"]:
        assert sum(case["pesos"].values()) == pytest.approx(1)
        assert case["cotas"]["A"] == pytest.approx([0, 100])
        assert case["dominantes"] == []
