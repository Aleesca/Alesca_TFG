from cuadrante_anual_u45 import cuadrante


def test_el_relevo_presencial_puede_exigir_otra_persona_solo_en_su_rol():
    # Caso inventado: tres personas de 1.880 h cubren justo un puesto de 5.640 h.
    base = cuadrante({"a": 1, "b": 1}, {}, 5640, 1 / 6, 1880)
    con_relevo = cuadrante({"a": 1, "b": 1}, {"a": 1}, 5640, 1 / 6, 1880)

    assert base["total"]["personas_nomina"] == 6
    assert con_relevo["roles"]["a"]["personas_nomina"] == 4
    assert con_relevo["roles"]["b"]["personas_nomina"] == 3
    assert con_relevo["total"]["horas_relevo_presencial"] == 117.5
