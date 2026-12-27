import numpy as np

from contrastar_conductores_residuales import simular
from dimensionar_muelles_des import EscenarioDES, generar_camiones_campana


def test_se_mide_cada_servicio_auxiliar_y_el_tercer_conductor_no_los_retrasa():
    esc = EscenarioDES("d0", sigma_cita_min=0.0, cv_servicio=0.0, cv_maniobra=0.0)
    rng = np.random.default_rng(1)
    camiones = generar_camiones_campana(esc, 1, rng, rng, rng)
    dos, tres = (simular(camiones, n, 24.0, 600.0, dias_warmup=0, dias_medicion=1) for n in (2, 3))

    # Un lote por camión de salida (llenos y vacíos de ALM-PT) más los 24 de planta.
    salidas = sum(c.flujo == "OUT" for c in camiones)
    assert dos["servicios_auxiliares"] == tres["servicios_auxiliares"] == salidas + 24
    assert dos["espera_auxiliar_max_min"] > 0
    assert tres["espera_auxiliar_media_min"] <= dos["espera_auxiliar_media_min"]
