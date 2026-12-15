import numpy as np

import almacen_datos as datos
from contrastar_conductores_residuales import DESTINO, simular
from dimensionar_muelles_des_u45 import EscenarioDES, generar_camiones_campana


def test_se_mide_cada_servicio_auxiliar_y_el_tercer_conductor_no_los_retrasa():
    esc = EscenarioDES("d0", 0.0, 0.0, (0.0, 0.0), 0.0, 0.0, 1.0, 8.0, 0.0, None, 0.0, 0.0)
    rng = np.random.default_rng(1)
    camiones = generar_camiones_campana(esc, 1, rng, rng, rng)
    carga = {
        "s01_min_por_lote_camion_out": 12.0,
        "s02_min_por_lote_camion_in": 12.0,
        "lotes_auxiliares_planta_por_jornada": 24,
    }
    dos, tres = (
        simular(camiones, n, carga, 600.0, dias_warmup=0, dias_medicion=1) for n in (2, 3)
    )

    # Un lote por camión (vacíos) más los 24 de planta.
    assert dos["servicios_auxiliares"] == tres["servicios_auxiliares"] == len(camiones) + 24
    assert dos["espera_auxiliar_max_min"] > 0
    assert tres["espera_auxiliar_media_min"] <= dos["espera_auxiliar_media_min"]


def test_criterio_decision_conductores_parametrizado():
    criterio = datos.load(DESTINO, pointer="/criterio_decision")
    assert criterio["dotacion_base_adoptada_turno"] == 2
    assert criterio["parametro_alternativo_sensibilidad_turno"] == 3
    assert criterio["coste_adicional_central_eur_ano"] == 87992.1
    assert criterio["comparativa_s4_con_bolsa_1500_h"]["3_conductores"]["auxiliar_p95_min"] < 5.0
