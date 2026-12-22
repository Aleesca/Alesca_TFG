from collections import Counter

import dimensionar_relevistas_u45 as rel
import ensayar_personal_ciguenal_u45 as personal
import programacion_turnos_u45 as prog
import reparto_u45 as diseno


def test_solo_cede_a_la_zona_termica_quien_tiene_esa_competencia():
    sostiene, falla = {"sostiene_admision": True}, {"sostiene_admision": False}
    ensayo = {
        "tolerancia_individual_bajas": dict.fromkeys(diseno.DOTACION, 0),
        "casos": {
            "referencia": sostiene,
            "CUL=1": sostiene,
            "CIG_OP30_50_100=1": sostiene,
            "CIG_OP70_80_90=1": falla,
        },
    }
    cesiones = prog.preparar_cesiones(ensayo, cedentes=personal.ZONAS, exigir_termica=True)
    baja = Counter({"CIG_OP70_80_90": 1})
    sin_nadie = [("CUL", {"CUL", "CIG"}), *((z, {"CIG"}) for z in personal.ZONAS)]
    assert cesiones(sin_nadie, baja)["bajas_con_polivalencia"] == baja
    # OP-20/60/110 no puede ceder a nadie habilitado y OP-30–50/100 sí.
    habilitada = [*sin_nadie, (personal.ZONA_30, {"CIG", "OP-70/80"})]
    assert cesiones(habilitada, baja)["bajas_con_polivalencia"] == {"CIG_OP30_50_100": 1}


def test_el_reparto_alternativo_llega_a_cuadrante_y_relevistas_y_no_sale_del_ensayo():
    def estado():
        puestos = Counter(p for p, _, _ in prog._subpuestos_rol("ciguenal", sum(diseno.DOTACION[z] for z in diseno.GRUPOS_CIG)) if "OP30" in p)
        grupos = rel.calcular()["grupos"]
        return len(puestos), [
            (grupos[z.lower()]["titulares_por_turno"], grupos[z.lower()]["relevistas_por_turno"])
            for z in personal.ZONAS
        ]

    with personal.reparto((3, 3)):
        assert estado() == (3, [(3, 1), (3, 1)])
    assert estado() == (3, [(4, 2), (3, 1)])
