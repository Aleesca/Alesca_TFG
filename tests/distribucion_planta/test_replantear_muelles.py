"""Regresiones del replanteo de OP-IN y OP-OUT."""

from shapely.geometry import box

import geometria_logistica as geometria
import replantear_muelles as op_in


def test_el_replanteo_cabe_y_absorbe_un_camion_con_90_min_de_retraso():
    r = op_in.calcular()  # Falla si una zona se sale de OP-IN/OP-OUT o pisa a otra.
    assert r["posiciones_llenos"] >= op_in.PUERTAS * op_in.LLENOS_POR_PUERTA
    ocupacion = r["ocupacion_vacios"]["retraso_90_min"]["por_familia"]
    assert max(ocupacion.values()) <= r["posiciones_vacios_por_familia"]


def test_un_corte_de_24_h_acumula_su_consumo_y_desborda_el_carril():
    r = op_in.calcular()
    corte = op_in.ocupacion_carril(24 * 60)["por_familia"]
    assert min(corte.values()) > r["posiciones_vacios_por_familia"]
    assert r["retraso_maximo_sin_desbordar_min"] < 24 * 60


def test_op_out_libra_pilares_en_pasillos_cubre_dos_frentes_y_abre_a_alm_pt():
    r_in, r_out = op_in.replanteo()["zonas"], op_in.replanteo_out()["zonas"]
    px, py = geometria.PILAR_M
    pilares = [
        box(x - px / 2, y - py / 2, x + px / 2, y + py / 2)
        for k, (x, y) in geometria.pilares().items()
        if k[0].isdigit()
    ]
    pasillos = (
        r_in["frente_puertas"],
        r_in["pasillo_central"],
        r_in["pasillo_de_vacios"],
        r_out["frente_puertas"],
        r_out["pasillo_central"],
        r_out["pasillo_segregacion"],
    )
    assert all(p.intersection(z.caja).area == 0 for p in pilares for z in pasillos)

    suelo = geometria.suelo()
    for prefijo in ("PEDIDO-1/", "PEDIDO-2/", "RETORNO-1/", "RETORNO-2/"):
        assert sum(k.startswith(prefijo) for k in suelo) >= op_in.LLENOS_POR_PUERTA

    huecos = geometria.huecos()
    xs_pt = [huecos[h][0] for h in geometria.transferencias()["PT", "muelle"]]
    pasillo = r_out["pasillo_central"]
    assert pasillo.x0 <= min(xs_pt) and max(xs_pt) <= pasillo.x1
    assert r_out["pedido"].x1 < r_out["retorno"].x0
