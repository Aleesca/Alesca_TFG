"""Equilibrio rígido de las hipótesis de amarre del cigüeñal."""

import importlib.util
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts/calcular_equilibrio_amarres_ciguenal.py"
)
SPEC = importlib.util.spec_from_file_location("equilibrio_amarres", SCRIPT)
equilibrium = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(equilibrium)


def test_unfavorable_hypotheses_stay_unfavorable_and_rough_pressure_stays_open():
    result = equilibrium.calcular()
    assert result["capacidad_acreditada"] is False
    assert result["CIG-EXC"]["tiempo_adoptable_s"] is None
    tor = result["CIG-TOR"]["transmision"]
    assert tor[0]["dos_extremos_cubren_el_par"] is False
    assert tor[1]["dos_extremos_cubren_el_par"] is True
    assert result["CIG-TOR"]["lunetas"]["reserva_N"] == 0
    rect = result["CIG-RECT"]["lunetas"]
    assert rect["una_luneta_cubre_la_fuerza_sin_mayoracion"] is False
    assert rect["numero"] is None
    tal = result["CIG-TAL"]
    assert tal["friccion"][0]["dos_V_cubren_el_modulo_de_avance"] is False
    assert tal["avance_escrito_N"] == 1358
    assert tal["el_tope_cubre_la_componente_X_maxima"] is True
    deb = result["CIG-DEB"]["comprobaciones_separadas"][0]
    assert deb["cubre_el_corte_mayorado"] is True
    assert result["CIG-EXT"]["agarre_bruto"]["presion_MPa"] is None
    seat = result["CIG-EXT"]["asiento_PF_CIG_02"]["extremos"]
    assert seat["brida"]["longitud_mm"] == 19.7
    assert seat["brida"]["presion_media_MPa"] == 2.072
    assert seat["nariz"]["presion_media_MPa"] == 4.421
    assert result["CIG-TOR"]["lunetas"]["patin_de_estudio"]["presion_media_MPa"] == 3.75
    assert result["CIG-RECT"]["lunetas"]["patin_de_estudio"]["presion_media_MPa"] == 2.5
    assert result["CIG-TERM"]["reacciones_de_peso"] is None
    assert result["CIG-TERM"]["precarga_no_usada_N"] == 5000


def test_rectificado_uses_finished_end_diameters_after_CIG_02E():
    result = equilibrium.calcular()["CIG-RECT"]
    # At mu=0.10 and 10 kN per end, Ø152/32 give 76/16 Nm.
    # Ø154/34 from the earlier eccentric operation would give 77/17 Nm.
    for family in result["familias"]:
        row = family["transmision"][0]
        assert row["par_brida_Nm"] == 76.0
        assert row["par_nariz_Nm"] == 16.0
    assert result["presion_mordazas_MPa"]["brida"] == round(
        equilibrium.pressure_mpa(10000, 152, 16.7), 3
    )
    assert result["presion_mordazas_MPa"]["nariz"] == round(
        equilibrium.pressure_mpa(10000, 32, 40), 3
    )
