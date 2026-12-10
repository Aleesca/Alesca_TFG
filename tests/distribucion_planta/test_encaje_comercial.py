"""Verifica el redibujo comercial compactado en paridad de I-45 y U-45."""

import importlib.util
import re
import sys
from math import isclose
from pathlib import Path

import almacen_datos as datos
import calcular_encaje_espacial_iu as iu

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "encaje_comercial", ROOT / "scripts/distribucion_planta/calcular_encaje_comercial.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _es_un_unico_componente_peatonal(layout: dict, cruces: list[dict]) -> bool:
    """Comprueba continuidad peatonal uniendo tramos en contacto y pasos peatonales catalogados."""
    peds = [
        b
        for b in layout["elementos"]
        if b["categoria"] == "aisle" and b["corriente"] == "peaton"
    ]
    if not peds:
        return False
    adj = {i: set() for i in range(len(peds))}
    for i, a in enumerate(peds):
        for j in range(i + 1, len(peds)):
            b = peds[j]
            ox = min(a["x_m"] + a["ancho_m"], b["x_m"] + b["ancho_m"]) - max(a["x_m"], b["x_m"])
            oy = min(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"]) - max(a["y_m"], b["y_m"])
            if (ox > 0.1 and oy >= -0.05) or (oy > 0.1 and ox >= -0.05):
                adj[i].add(j)
                adj[j].add(i)
                continue
            for cr in cruces:
                cx, cy = cr["ubicacion_m"]
                if (
                    ox >= 0.5
                    and a["x_m"] <= cx <= a["x_m"] + a["ancho_m"]
                    and b["x_m"] <= cx <= b["x_m"] + b["ancho_m"]
                    and min(a["y_m"], b["y_m"]) <= cy <= max(a["y_m"] + a["alto_m"], b["y_m"] + b["alto_m"])
                    and -6.5 <= oy <= 0.05
                ):
                    adj[i].add(j)
                    adj[j].add(i)
                    break
    vistos = {0}
    cola = [0]
    while cola:
        u = cola.pop()
        for v in adj[u]:
            if v not in vistos:
                vistos.add(v)
                cola.append(v)
    return len(vistos) == len(peds)


def test_encaje_comercial_compactado_iu_en_paridad():
    """Comprueba invariantes geométricas, continuidad peatonal, SVG, CUL-01 local y cribado."""
    res = datos.load(MODULE.DESTINO)
    prog = res["programa_comercial"]
    i_info = res["layouts"]["I-45"]
    u_info = res["layouts"]["U-45"]

    for info in (i_info, u_info):
        layout = info["layout"]
        assert layout["superficie_construida_total_m2"] >= layout["superficie_bruta_m2"] > 0

        val = info["validacion_geometrica"]
        assert val["bloques_funcionales_m2"] == prog["superficie_neta_pb_m2"]
        assert val["pasillos_vehiculares_conexos"] is True
        assert val["pasillos_maquina_sin_fondo_saco"] is True
        assert val["ramales_maquina_sin_hojas_en_grafo_ejes"] is True
        assert val["separacion_minima_bloques_al_fe_m"] >= 5.0
        assert val["almacenes_en_fachada_muelles"]["sin_troncal_interpuesto"] is True
        assert _es_un_unico_componente_peatonal(
            layout, info["cruces_catalogados"]["cruces"]
        )

        hojas = val["nodos_hoja_grafo_ejes"]
        assert not any(any(aid.startswith("BR-") for aid in h["aisles"]) for h in hojas)
        audit = val["extremos_troncales_perimetrales_en_fondo_saco"]
        assert audit["hojas_en_ramales_maquina_br"] == []

        blocks = {b["id"]: b for b in layout["elementos"]}
        cul03 = blocks["CUL-03"]
        br5 = blocks["BR-AL5"]
        assert isclose(iu._side_coverage(cul03, [br5], "W"), cul03["alto_m"], abs_tol=1e-9)

        contraste = info["contraste_parcela"]
        assert (
            contraste["rectangulo_cribado_334pl"]["superficie_m2"]
            > contraste["rectangulo_cribado_base"]["superficie_m2"]
            > 0
        )

    html = (ROOT / MODULE.HTML).read_text(encoding="utf-8")
    assert html == MODULE.render(res)
    for info in (i_info, u_info):
        ancho = info["layout"]["ancho_m"]
        for cr in info["cruces_catalogados"]["cruces"]:
            cx_exp = round(cr["ubicacion_m"][0] * 4.0, 1)
            cy_exp = round((ancho - cr["ubicacion_m"][1]) * 4.0, 1)
            patron = (
                rf'data-id="{re.escape(cr["id"])}"><circle cx="{cx_exp}" cy="{cy_exp}"'
            )
            assert re.search(patron, html), f"Marcador SVG desalineado para {cr['id']}"

    reval_u = u_info["revalidacion_local_cul01"]
    assert reval_u["caudal_y_wip"]["deficit"] <= 1
    assert reval_u["caudal_y_wip"]["wip_max"] - reval_u["caudal_y_wip"]["wip_min"] <= 10
    assert reval_u["balance_vaciado"]["limites_plazas_respetados"] is True
    assert all(u < 90.0 for u in reval_u["utilizacion_reparto_local_pct"].values())
