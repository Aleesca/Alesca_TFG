"""Comprueba fidelidad, fallos explícitos y límites del lector de emplazamiento."""

import importlib.util
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "consulta_json", ROOT / "scripts/infra/consultar_json.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.fixture(scope="module")
def pilot():
    return M.Pilot()


def _build_synthetic_store(base_dir: Path) -> Path:
    (base_dir / M.BASE).mkdir(parents=True, exist_ok=True)
    (base_dir / "scripts/infra").mkdir(parents=True, exist_ok=True)
    (base_dir / "scripts/infra/consultar_json.py").write_bytes(
        (ROOT / "scripts/infra/consultar_json.py").read_bytes()
    )
    rules = _datos_sqlite.load(ROOT / M.RULES)
    criteria_names = [c["nombre"] for c in rules["criterios"]]
    finalists = ["SINT-01", "SINT-02"]
    _datos_sqlite.save(base_dir / M.RULES, rules, ensure_ascii=False, suffix="\n")
    _datos_sqlite.save(
        base_dir / M.PRE,
        {"finalistas": finalists},
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.SELECTION,
        {
            "estado": "en_revision",
            "espacio_id": None,
            "condiciones": "Condición sintética de prueba",
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.IDENTITY,
        {"inmuebles": [{"id": eid} for eid in finalists]},
        ensure_ascii=False,
        suffix="\n",
    )
    prices_doc = {
        "inmuebles": [
            {"espacio_id": eid, "precio_por_m2_publicado_eur": 40} for eid in finalists
        ]
    }
    _datos_sqlite.save(
        base_dir / M.BASE / "precios-suelo.json",
        prices_doc,
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "carga-impositiva-municipios.json",
        {
            "iae_ponderacion_estatal": {"regla": "tramos"},
            "regla_iae_exenciones": {"regla": "dos años"},
            "recargo_provincial_iae": {"tipo": None},
            "municipios": [{"inmueble_id": eid, "ibi": 0.4} for eid in finalists],
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "empleo-formacion-ayudas.json",
        {
            "formacion_pertinente": [
                {"nodo_ruta": "FOR-SINT", "municipio": "Sintético"}
            ],
            "empleo_industrial": {
                "espacios": [{"espacio_id": eid} for eid in finalists]
            },
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "ecosistema-industrial.json",
        {"entidades": [{"nombre": "Taller sintético"}]},
        ensure_ascii=False,
        suffix="\n",
    )

    def make_parcel(eid, peso_map):
        evaluaciones = [
            {
                "criterio": name,
                "peso": peso_map[name],
                "nota_o_intervalo": [0, 100]
                if name == "Restricciones medioambientales"
                else 75,
                "estado": "sintetico",
            }
            for name in criteria_names
        ]
        evidencias = [
            {
                "criterio": "Precio Suelo",
                "medida": {"eur_m2": 40},
                "pendiente": "Oferta sintética",
                "evidencia": [
                    {
                        "archivo": M.BASE + "precios-suelo.json",
                        "selector": f"inmuebles[espacio_id={eid}]",
                    }
                ],
            },
            {
                "criterio": "Acceso a distribuidores",
                "pendiente": "Sin selector sintético",
                "evidencia": [
                    {
                        "archivo": M.BASE + "ecosistema-industrial.json",
                    }
                ],
            },
            {
                "criterio": "Carga impositiva",
                "pendiente": "Compuesta sintética",
                "evidencia": [
                    {
                        "archivo": M.BASE + "carga-impositiva-municipios.json",
                        "selector": "iae_ponderacion_estatal / regla_iae_exenciones / recargo_provincial_iae",
                    },
                    {
                        "archivo": M.BASE + "carga-impositiva-municipios.json",
                        "selector": f"municipios[inmueble_id={eid}]",
                    },
                ],
            },
            {
                "criterio": "Acceso a mano de obra cualificada",
                "pendiente": "Compuesta empleo/formación",
                "evidencia": [
                    {
                        "archivo": M.BASE + "empleo-formacion-ayudas.json",
                        "selector": f"formacion_pertinente[nodo_ruta=FOR-SINT] y empleo_industrial.espacios[espacio_id={eid}]",
                    }
                ],
            },
        ]
        return {
            "espacio_id": eid,
            "criterios_pendientes": ["Restricciones medioambientales"],
            "evaluaciones": evaluaciones,
            "evidencia_criterios": evidencias,
            "aptitud_fisica_y_legal": {
                "estado": "inconcluso",
                "requisitos": {
                    f"A-{i:02}": {"estado": "inconcluso"} for i in range(1, 8)
                },
            },
        }

    peso_map = {c["nombre"]: c["peso"] for c in rules["criterios"]}
    _datos_sqlite.save(
        base_dir / M.MATRIX,
        {
            "pendientes_comunes": [],
            "parcelas": [make_parcel(eid, peso_map) for eid in finalists],
        },
        ensure_ascii=False,
        suffix="\n",
    )
    return base_dir


@pytest.fixture
def synthetic_pilot(tmp_path):
    return M.Pilot(_build_synthetic_store(tmp_path))


def test_partial_composition_does_not_hide_missing_part(synthetic_pilot):
    relation = {
        "archivo": M.BASE + "empleo-formacion-ayudas.json",
        "selector": "formacion_pertinente[nodo_ruta=NO-EXISTE] y "
        "empleo_industrial.espacios[espacio_id=SINT-01]",
    }
    result = synthetic_pilot.evidence(relation)
    assert result["estado"] == "no_resuelta"
    assert [p["estado"] for p in result["partes"]] == ["ausente", "resuelta"]
    assert result["partes"][0]["fragmentos"] == []


def test_absent_foundation_is_not_invented(synthetic_pilot):
    result = synthetic_pilot.criterion("Restricciones medioambientales", detail=True)
    for row in result["parcelas"]:
        assert row["fundamento"] == {"estado": "ausente"}
        assert row["evidencias"] == []
        assert row["valoracion"]["dato"]["nota_o_intervalo"] == [0, 100]
        assert "Restricciones medioambientales" in row["criterios_pendientes"]["dato"]


def test_brief_overflow_fails_instead_of_truncating_conditions(pilot):
    fragment = pilot.fragment(M.SELECTION)
    fragment["dato"] = {"estado": "abierto", "condiciones": "x" * M.BRIEF_LIMIT}
    with pytest.raises(ValueError, match="No se ha truncado"):
        M.bounded({"seleccion": M.project(fragment)})
