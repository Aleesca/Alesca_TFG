"""Casos límite de contacto entre rectángulos y cobertura de pasillos."""

from calcular_encaje_espacial_iu import _rects_share_edge, _side_coverage


def test_contacto_en_esquina_no_cuenta_como_lado_compartido():
    a = {"x_m": 0, "y_m": 0, "ancho_m": 4, "alto_m": 3}
    esquina = {"x_m": 4, "y_m": 3, "ancho_m": 2, "alto_m": 2}
    lado = {"x_m": 4, "y_m": 2, "ancho_m": 2, "alto_m": 2}
    assert not _rects_share_edge(a, esquina)
    assert _rects_share_edge(a, lado)


def test_cobertura_cuenta_solo_tramo_comun_del_lado():
    bloque = {"x_m": 0, "y_m": 0, "ancho_m": 4, "alto_m": 3}
    pasillo = {"x_m": -2, "y_m": 2, "ancho_m": 2, "alto_m": 4}
    assert _side_coverage(bloque, [pasillo], "W") == 1
    assert _side_coverage(bloque, [pasillo], "E") == 0
