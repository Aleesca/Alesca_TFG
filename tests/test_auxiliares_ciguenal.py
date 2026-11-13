import math
from itertools import pairwise

import almacen_datos as datos
from calcular_auxiliares_ciguenal import inventario


def test_transferencias_solo_entre_munequillas_y_una_inversion():
    rows = inventario()["semipasadas"]
    transfers = [x for x in rows if x["transferencia_anillos_previa"]]
    assert [(x["munequilla"], x["anillos_activos"]) for x in transfers] == [
        (4, [4, 5]),
        (2, [2, 3]),
        (3, [3, 4]),
    ]
    assert [x["munequilla"] for x in rows if x["inversion_fase_previa"]] == [2]
    assert len({(x["munequilla"], x["capa"], x["signo"]) for x in rows}) == 72
    assert all(a["signo"] != b["signo"] for a, b in pairwise(rows))


def test_el_presupuesto_incluye_retorno_y_excluye_acabado():
    inv = inventario()
    assert inv["duraciones_s"] == {"aproximacion": 355.2, "cambios": 792, "manipulacion": 420, "control": 360}
    assert inv["eventos"]["cambios_a_plaquita_08_PM_consumidos"] == 0
    assert inv["eventos"]["relevos_MR1_180_grados"] == 71
    assert inv["eventos"]["relevos_MR1_retorno_estado_inicial"] == 1
    assert inv["cierre_ciclo_repetitivo"]["distancia_axial_centros_interna_mm"] == 684
    assert inv["cierre_ciclo_repetitivo"]["distancia_axial_cierre_mm"] == 228
    assert math.isclose(inv["distancia_radial_R3_total_mm"] / (240 / 60), 2412)


def test_corte_y_provisiones_se_consumen_una_vez_en_ruta_y_puestos():
    montaje = datos.load("data/fabricacion/comprobacion-montaje-excentrico.json")
    times = montaje["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"][
        "cuatro_munequillas_CIG_02M"
    ]
    ruta = datos.load("data/fabricacion/tiempos-ruta-estudio.json")
    # La ruta conserva una sola fila CIG-02M; el inventario carece de sumando propio.
    candidates = [v for v in ruta.values() if isinstance(v, list)]
    rows = [
        x
        for group in candidates
        for x in group
        if isinstance(x, dict) and x.get("id") == "CIG-02M"
    ]
    assert len(rows) == 1
    assert rows[0]["auxiliares_s"] == times["auxiliares_desglosados_s"]
    assert sum(rows[0]["auxiliares_s"].values()) == 1927.2
    assert rows[0]["residencia_s_pieza"] == round(
        times["corte_premecanizado_D60_6_s"] + 1927.2, 3
    )
    puestos = datos.load("data/fabricacion/resultados/recuento-puestos.json")["puestos"]
    puesto = next(x for x in puestos if x["recurso"] == "torno_excentrico")
    assert puesto["residencia_equivalente_s_pieza"] == rows[0]["residencia_s_pieza"] + rows[0]["preparacion_amortizada_s_pieza"]
