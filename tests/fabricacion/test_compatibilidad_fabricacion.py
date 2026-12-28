"""Contrastes geométricos del cierre de compatibilidad de fabricación."""

import math
from itertools import pairwise

import numpy as np
import pytest

from calcular_balance_tapa import evaluar_capacidad_tap01
from calcular_ciclo_tapa import (
    AP_MM,
    DC_MM,
    DCX_MM,
    MANDRINADO_Z,
    PLANO_CORTE,
    calcular_arco_abierto,
    recorrido_tap01,
)
from calcular_ciclo_tapa import calcular as calcular_ciclo_tapa
from comprobar_compatibilidad_fabricacion import corredores_libres, encaje_en_recinto
from util_tap01 import CARRERA_RETIRADA_MM, brazos
from verificar_suministro_preformas import sensibilidad_probeta_op10


def arco(desde, hasta, radio=73.5):
    puntos = [
        (radio * math.cos(math.radians(a)), radio * math.sin(math.radians(a)))
        for a in range(desde, hasta + 1)
    ]
    return list(pairwise(puntos))


def test_un_arco_cerrado_no_deja_salida_al_brazo_y_uno_abierto_si():
    assert corredores_libres((0.0, 0.0), arco(0, 360), 63.5) == []
    abierto = corredores_libres((0.0, 0.0), arco(0, 180), 63.5)
    assert 270 in abierto
    assert 90 not in abierto


def test_una_pieza_mas_larga_que_el_recinto_cabe_girada():
    vertices = np.array([[x, y, z] for x in (0.0, 726.7) for y in (0.0, 10.0) for z in (0.0, 10.0)])
    mejor = encaje_en_recinto(vertices, (700.0, 600.0, 700.0), "XY")
    assert mejor["holgura_por_cara_mm"] > 0
    assert 0 < mejor["angulo_deg"] < 90


def test_arco_abierto_R80_reduce_ciclo_y_da_ancho_brazo():
    base = calcular_ciclo_tapa()
    abierto = calcular_arco_abierto(80.0, 10.0)
    assert abierto["ancho_maximo_brazo_JI1_teorico_mm"] >= 24.0
    assert abierto["ciclo_e1_s"] < round(base["ciclo_s"] - 132.0, 3)


def test_tap01_cp_manual_salta_a_6_centros_y_4_operarios():
    ref_ok = evaluar_capacidad_tap01(303461, 5640, 302.242, 144.0, 1.2, 436.995)
    cierre_cp = evaluar_capacidad_tap01(303768, 5640, 302.242 + 30.0, 144.0 + 30.0, 1.2, 436.995)
    assert ref_ok["centros_vdi3423"] == 5
    assert ref_ok["operarios_locales_tap01"] == 3
    assert cierre_cp["centros_vdi3423"] == 6
    assert cierre_cp["operarios_locales_tap01"] == 4
    # Un puesto local adicional no cambia la bolsa agregada de 11 equivalentes manuales de tapa.
    assert (
        ref_ok["equivalentes_manuales_ruta_total"]
        == cierre_cp["equivalentes_manuales_ruta_total"]
        == 11
    )


def test_la_carrera_comun_retira_cada_apriete_tras_su_guia():
    for nombre, brazo in brazos().items():
        assert brazo["recorrido_minimo_mm"] <= CARRERA_RETIRADA_MM, nombre


def test_probeta_propia_solo_resta_entregas_si_no_se_repone():
    caso = {
        "precio": {"base": 100.0},
        "operario_s": 110.0,
        "entradas_requeridas": 1010,
        "brutas_que_caben": 1000,
        "muestras": 2,
        "buenas": 985,
        "rechazo": 0.01,
        "rechazo_superior": 0.012,
    }
    sin = sensibilidad_probeta_op10(0, **caso)
    con = sensibilidad_probeta_op10(10, **caso)
    assert con["con_reposicion"]["compra_total_preformas"] == 1020
    assert con["con_reposicion"]["coste_adicional_eur_ano"]["base"] == 1000.0
    assert (
        con["sin_reposicion"]["margen_entregables_esperado"]
        < sin["sin_reposicion"]["margen_entregables_esperado"]
    )
    assert con["sin_reposicion"]["probabilidad_p_U"] < sin["sin_reposicion"]["probabilidad_p_U"]


def test_el_recorrido_de_tap01_suma_el_presupuesto_y_baja_fuera_de_la_reserva():
    abierto = calcular_arco_abierto()
    radio_dc, radio_plaquita = DC_MM / 2, (DCX_MM - DC_MM) / 2
    x, y = np.meshgrid(np.arange(-376.0, 194.0, 2.0), np.arange(-103.0, 169.0, 2.0))
    reserva = np.full(x.shape, AP_MM)
    largo = 0.0

    def fondo(xy):
        """Altura de la plaquita redonda sobre la junta acabada con el eje en ``xy``."""
        fuera = np.maximum(np.hypot(x - xy[0], y - xy[1]) - radio_dc, 0.0)
        return radio_plaquita - np.sqrt(np.maximum(radio_plaquita**2 - fuera**2, 0.0))

    for fase, movimientos in recorrido_tap01().items():
        previo = (0.0, 0.0, 0.0)
        for *punto, avance, cx, cy in ([*m, None, None][:6] for m in movimientos):
            tramo = np.linspace(previo[:2], punto[:2], 400)
            if cx is None:
                largo += math.dist(previo, punto)
            else:
                radio = math.dist(previo[:2], (cx, cy))
                a = np.linspace(0.0, math.pi, 400)
                tramo = np.column_stack((cx + radio * np.cos(a), cy + radio * np.sin(a)))
                largo += math.pi * radio
            if fase.startswith("planeado") and punto[2] == PLANO_CORTE:
                assert avance, "La fresa llega a la junta en rápido"
                if previo[2] != PLANO_CORTE:
                    # Al bajar solo roza el filo que deja el cambio de recta a arco.
                    huella = np.hypot(x - punto[0], y - punto[1]) < DCX_MM / 2
                    tocada = np.count_nonzero(huella & (reserva - fondo(punto) > 0.05)) * 4.0
                    assert tocada < 0.05 * math.pi * (DCX_MM / 2) ** 2, punto
                for xy in tramo:
                    reserva = np.minimum(reserva, fondo(xy))
            previo = punto
    mandrinado = 21 * (MANDRINADO_Z[1] - MANDRINADO_Z[0])
    presupuesto = abierto["longitud_rapida_mm"] + abierto["longitud_avance_planeado_mm"]
    assert largo == pytest.approx(presupuesto + mandrinado, abs=0.002)
