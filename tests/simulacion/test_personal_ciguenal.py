from collections import Counter

import dimensionar_relevistas as rel
import ensayar_personal_ciguenal as personal
import programacion_turnos as prog
import reparto as diseno


def test_solo_cede_a_la_zona_termica_quien_tiene_esa_competencia():
    sostiene, falla = {"sostiene_admision": True}, {"sostiene_admision": False}
    ensayo = {
        "tolerancia_individual_bajas": dict.fromkeys(diseno.DOTACION, 0),
        "casos": {
            "referencia": sostiene,
            "CUL=1": sostiene,
            "CIG_OP90_100=1": sostiene,
            "CIG_OP70_80=1": falla,
        },
    }
    cesiones = prog.preparar_cesiones(ensayo, exigir_termica=True)
    baja = Counter({"CIG_OP70_80": 1})
    sin_nadie = [("CUL", {"CUL", "CIG"}), *((z, {"CIG"}) for z in personal.ZONAS)]
    assert cesiones(sin_nadie, baja)["bajas_con_polivalencia"] == baja
    # OP-20/60/110 no puede ceder a nadie habilitado y OP-90/100 sí.
    habilitada = [*sin_nadie, ("CIG_OP90_100", {"CIG", "OP-70/80"})]
    assert cesiones(habilitada, baja)["bajas_con_polivalencia"] == {"CIG_OP90_100": 1}


def test_el_reparto_alternativo_llega_a_cuadrante_y_relevistas_y_no_sale_del_ensayo():
    def estado():
        puestos = Counter(
            p
            for p, _, _ in prog._subpuestos_rol(
                "ciguenal", sum(diseno.DOTACION[z] for z in diseno.GRUPOS_CIG)
            )
            if "OP90" in p
        )
        grupos = rel.calcular()["grupos"]
        return len(puestos), [
            (grupos[g]["titulares_por_turno"], grupos[g]["relevistas_por_turno"])
            for g in map(rel.grupo_relevo, personal.ZONAS)
        ]

    # El relevista de OP-90/100 cubre también a las personas de OP-30–50.
    with personal.reparto((3, 3)):
        assert estado() == (3, [(3, 1), (5, 2)])
    assert estado() == (2, [(5, 2), (4, 2)])
