import numpy as np

from contrastar_conductores_residuales import simular
from dimensionar_muelles_des_u45 import EscenarioDES, generar_camiones_campana


def test_se_mide_cada_servicio_auxiliar_y_el_tercer_conductor_no_los_retrasa():
    esc = EscenarioDES("d0", 0.0, 0.0, (0.0, 0.0), 0.0, 0.0, 1.0, 8.0, 0.0, None, 0.0, 0.0)
    rng = np.random.default_rng(1)
    camiones = generar_camiones_campana(esc, 1, rng, rng, rng)
    carga = {
        "s01_s02_min_por_lote_camion_out": 24.0,
        "lotes_auxiliares_planta_por_jornada": 24,
    }
    dos, tres = (
        simular(camiones, n, carga, 600.0, dias_warmup=0, dias_medicion=1) for n in (2, 3)
    )

    # Un lote por camión de salida (llenos y vacíos de ALM-PT) más los 24 de planta.
    salidas = sum(c.flujo == "OUT" for c in camiones)
    assert dos["servicios_auxiliares"] == tres["servicios_auxiliares"] == salidas + 24
    assert dos["espera_auxiliar_max_min"] > 0
    assert tres["espera_auxiliar_media_min"] <= dos["espera_auxiliar_media_min"]
