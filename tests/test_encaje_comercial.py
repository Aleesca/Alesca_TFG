"""Verifica el redibujo comercial compactado en paridad de I-45 y U-45."""

import importlib.util
import re
import sys
from math import isclose
from pathlib import Path

import almacen_datos as datos
import calcular_encaje_espacial_iu as iu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "encaje_comercial", ROOT / "scripts/calcular_encaje_comercial.py"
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
    """Comprueba geometría compactada, equipos comerciales, CUL-01 local, SVG y cribado de parcela."""
    res = datos.load(MODULE.DESTINO)
    assert res["estado"] == "encaje_comercial_compactado_iu_5n_5n_u45"

    prog = res["programa_comercial"]
    assert prog["puestos_base_totales"] == 116
    assert prog["superficie_neta_pb_m2"] == 14323.72
    assert prog["superficie_neta_construida_m2"] == 15763.72
    assert prog["ahorro_almacenes_vs_3n_2n_4_2m_m2"] == 4862.98

    i_info = res["layouts"]["I-45"]
    u_info = res["layouts"]["U-45"]

    assert (i_info["layout"]["largo_m"], i_info["layout"]["ancho_m"]) == (204.6, 116.2)
    assert i_info["layout"]["superficie_bruta_m2"] == 23774.52
    assert i_info["layout"]["superficie_construida_total_m2"] == 25214.52

    assert (u_info["layout"]["largo_m"], u_info["layout"]["ancho_m"]) == (193.0, 125.2)
    assert u_info["layout"]["superficie_bruta_m2"] == 24163.60
    assert u_info["layout"]["superficie_construida_total_m2"] == 25603.60

    assert i_info["geometria_local_cul01"]["layout_id"] == "I-45-COM"
    assert u_info["geometria_local_cul01"]["layout_id"] == "U-45-COM"

    for info in (i_info, u_info):
        val = info["validacion_geometrica"]
        assert val["bloques_funcionales_m2"] == 14323.72
        assert val["pasillos_vehiculares_conexos"] is True
        assert val["pasillos_maquina_sin_fondo_saco"] is True
        assert val["ramales_maquina_sin_hojas_en_grafo_ejes"] is True
        assert val["separacion_minima_bloques_al_fe_m"] >= 5.0
        assert val["almacenes_en_fachada_muelles"]["sin_troncal_interpuesto"] is True
        assert _es_un_unico_componente_peatonal(
            info["layout"], info["cruces_catalogados"]["cruces"]
        )

        hojas = val["nodos_hoja_grafo_ejes"]
        assert len(hojas) == 3
        assert not any(any(aid.startswith("BR-") for aid in h["aisles"]) for h in hojas)
        audit = val["extremos_troncales_perimetrales_en_fondo_saco"]
        assert audit["hojas_en_ramales_maquina_br"] == []

        blocks = {b["id"]: b for b in info["layout"]["elementos"]}
        assert "OP-20-1" in blocks and "OP-20-RES" in blocks
        assert {"RES-TAP-01", "RES-CUL-BRUTO", "RES-CUL-A", "RES-CUL-CIERRES", "RES-OP-60"} <= set(blocks)
        assert blocks["OP-30-50"]["unidades_subbloque"] == 4
        cul03 = blocks["CUL-03"]
        br5 = next(b for b in info["layout"]["elementos"] if b["id"] == "BR-AL5")
        assert isclose(iu._side_coverage(cul03, [br5], "W"), cul03["alto_m"], abs_tol=1e-9)

    assert i_info["validacion_geometrica"]["separacion_op70_op90_m"] == 34.56
    assert u_info["validacion_geometrica"]["separacion_op70_op90_m"] == 6.00
    assert i_info["validacion_geometrica"]["fachada_muelles"]["contacto_interno_ENT_IN_m"] == 12.0
    assert i_info["validacion_geometrica"]["fachada_muelles"]["contacto_interno_PT_OUT_m"] == 50.0
    assert u_info["validacion_geometrica"]["fachada_muelles"]["contacto_interno_ENT_IN_m"] == 42.0
    assert u_info["validacion_geometrica"]["fachada_muelles"]["contacto_interno_PT_OUT_m"] == 50.0
    assert (
        i_info["validacion_geometrica"]["extremos_troncales_perimetrales_en_fondo_saco"][
            "tramos_troncales_perimetrales"
        ][0]["longitud_fondo_saco_m"]
        == 37.5
    )
    assert (
        u_info["validacion_geometrica"]["extremos_troncales_perimetrales_en_fondo_saco"][
            "tramos_troncales_perimetrales"
        ][0]["longitud_fondo_saco_m"]
        == 42.4
    )

    assert len(i_info["cruces_catalogados"]["cruces"]) == 6
    cruces_u = {c["id"]: c for c in u_info["cruces_catalogados"]["cruces"]}
    assert len(cruces_u) == 8
    assert cruces_u["CR-U-COM-07"]["ubicacion_m"] == [192.25, 98.5]
    assert cruces_u["CR-U-COM-08"]["ubicacion_m"] == [192.25, 112.7]

    html = (ROOT / MODULE.HTML).read_text(encoding="utf-8")
    assert html == MODULE.render(res)
    plano_u = html.split("<h2>U-45 comercial", 1)[1].split("</section>", 1)[0]
    assert "<b>228 plazas</b>" in plano_u
    assert "<b>264 plazas</b>" in plano_u
    assert "274 plazas, incluidas 9 accesibles" in plano_u
    assert "35 m de patio / 334 plazas" in plano_u
    assert "EXT-AL (aluminio) y EXT-FE (acero)" in plano_u
    assert "Torno con cargador pórtico integrado" in plano_u
    assert "101 operarios por turno, frente a 108 de diseño" in html
    for info in (i_info, u_info):
        ancho = info["layout"]["ancho_m"]
        for cr in info["cruces_catalogados"]["cruces"]:
            cx_exp = round(cr["ubicacion_m"][0] * 4.0, 1)
            cy_exp = round((ancho - cr["ubicacion_m"][1]) * 4.0, 1)
            patron = (
                rf'data-id="{re.escape(cr["id"])}"><circle cx="{cx_exp}" cy="{cy_exp}"'
            )
            assert re.search(patron, html), f"Marcador SVG desalineado para {cr['id']}"

    od_res = res["intralogistica_y_distancias"]["resumen_recorridos_totales_cuantificados"]
    assert od_res["I_km_anuales_ida"] == 40731.52
    assert od_res["U_km_anuales_ida"] == 43144.57
    w01 = next(
        r for r in res["intralogistica_y_distancias"]["matriz_origen_destino"] if r["id"] == "W-01"
    )
    assert (w01["distancia_I_m"], w01["distancia_U_m"]) == (123.74, 170.04)

    assert i_info["revalidacion_local_cul01"]["invariancia_local_cul01_m"] == 0.0
    reval_u = u_info["revalidacion_local_cul01"]
    assert reval_u["revalidacion_requerida"] is True
    assert reval_u["n_medios_local"] == [1, 1, 1, 1]
    assert reval_u["caudal_y_wip"]["deficit"] <= 1
    assert reval_u["caudal_y_wip"]["wip_max"] - reval_u["caudal_y_wip"]["wip_min"] <= 10
    assert reval_u["balance_vaciado"]["limites_plazas_respetados"] is True
    assert all(u < 90.0 for u in reval_u["utilizacion_reparto_local_pct"].values())

    pi = i_info["contraste_parcela"]
    pu = u_info["contraste_parcela"]
    assert pi["comparacion_banda_43m_fijos_base_m2"] == 49985.52
    assert pi["finalistas_aragon"]["ESP-ARA-01"]["margen_ocupacion_pb_m2"] == 865.73
    assert pi["finalistas_aragon"]["ESP-ARA-03"]["margen_ocupacion_pb_m2"] == 1555.23
    assert pu["finalistas_aragon"]["ESP-ARA-01"]["margen_ocupacion_pb_m2"] == 476.65
    assert pu["finalistas_aragon"]["ESP-ARA-03"]["margen_ocupacion_pb_m2"] == 1166.15

    assert pi["rectangulo_cribado_base"]["superficie_m2"] == 49408.32
    assert pi["rectangulo_cribado_sensibilidad_35m_334pl"]["superficie_m2"] == 52792.32
    assert pu["rectangulo_cribado_base"]["superficie_m2"] == 44151.20
    assert pu["rectangulo_cribado_sensibilidad_35m_334pl"]["superficie_m2"] == 46652.80
