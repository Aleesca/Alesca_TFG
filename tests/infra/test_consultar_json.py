"""Comprueba evidencias incompletas y el límite de la vista breve de emplazamiento."""

import pytest

import almacen_datos as datos
import consultar_json as consulta


def test_partial_composition_does_not_hide_missing_part(store):
    repo, _ = store
    archivo = consulta.BASE + "empleo-formacion-ayudas.json"
    datos.save(
        repo / archivo,
        {
            "formacion_pertinente": [{"nodo_ruta": "FOR-SINT"}],
            "empleo_industrial": {"espacios": [{"espacio_id": "SINT-01"}]},
        },
    )
    result = consulta.Pilot(repo).evidence(
        {
            "archivo": archivo,
            "selector": "formacion_pertinente[nodo_ruta=NO-EXISTE] y "
            "empleo_industrial.espacios[espacio_id=SINT-01]",
        }
    )
    assert result["estado"] == "no_resuelta"
    assert [p["estado"] for p in result["partes"]] == ["ausente", "resuelta"]
    assert result["partes"][0]["fragmentos"] == []


def test_absent_foundation_is_not_invented(store):
    repo, _ = store
    criterio = "Restricciones medioambientales"
    datos.save(repo / consulta.RULES, {"criterios": [{"nombre": criterio}]})
    datos.save(repo / consulta.PRE, {"finalistas": ["SINT-01"]})
    datos.save(repo / consulta.SELECTION, {"estado": "en_revision"})
    parcela = {
        "espacio_id": "SINT-01",
        "criterios_pendientes": [criterio],
        "evaluaciones": [{"criterio": criterio, "nota_o_intervalo": [0, 100]}],
        "evidencia_criterios": [{"criterio": "Precio Suelo"}],
    }
    datos.save(
        repo / consulta.MATRIX, {"pendientes_comunes": [], "parcelas": [parcela]}
    )
    result = consulta.Pilot(repo).criterion(criterio, detail=True)
    (row,) = result["parcelas"]
    assert row["fundamento"] == {"estado": "ausente"}
    assert row["evidencias"] == []
    assert row["valoracion"]["dato"]["nota_o_intervalo"] == [0, 100]
    assert criterio in row["criterios_pendientes"]["dato"]


def test_brief_overflow_fails_instead_of_truncating_conditions(store):
    repo, _ = store
    datos.save(repo / consulta.PRE, {"finalistas": []})
    datos.save(repo / consulta.SELECTION, {"condiciones": "x" * consulta.BRIEF_LIMIT})
    with pytest.raises(ValueError, match="No se ha truncado"):
        consulta.Pilot(repo).selection()
