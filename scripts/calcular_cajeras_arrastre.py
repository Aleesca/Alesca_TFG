"""Dimensionado de estudio de la cajera R3, diente y fresado.

Usa el par C6 registrado y conserva nulas las comprobaciones sin entradas.
"""

import math

import almacen_datos as datos

SOURCE = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-cajeras-ciguenal.json"


def calcular():
    source = datos.load(SOURCE)
    mounting = datos.load("data/fabricacion/comprobacion-montaje-excentrico.json")
    geometry = datos.load("data/fabricacion/geometria-montaje-excentrico-fusion.json")
    torque = mounting["cierre_areas_B_D_E_F"]["area_B_amarre_transmision_y_apoyos"][
        "transmision_par_con_fuerzas_C6"
    ]["par_total_diseno_envolvente_Nm"]
    length, width, depth, radius = 20, 8, 1.5, 3
    # Hipótesis geométrica para contraste; diente centrado en r60, sin contacto
    # de fondo, y con 0.10 mm libres de arista por extremo de la altura útil.
    tooth_length, tooth_width, tooth_height = 11, 7.95, 1.2
    contact_height = tooth_height - 2 * 0.1
    rmin = 60 - tooth_length / 2
    force = torque * 1000 / rmin
    pressure = force / (tooth_length * contact_height)
    gap = width - tooth_width
    phase = geometry["transferencia_referencias_AC"]["fase_grados"]
    root_area = tooth_length * tooth_width
    modulus = tooth_length * tooth_width**2 / 6
    shear = force / root_area
    bending = force * tooth_height / modulus
    # Dimensiones límite de estudio, en mm. Los errores de posición tangencial
    # individuales de cada cajera y cada diente se acotan en ±0,02 mm.
    slot_width = (8.000, 8.020)
    master_width = (7.940, 7.960)
    follower_width = (7.490, 7.510)
    position_error = 0.020
    master_gap_min = slot_width[0] - master_width[1]
    master_gap_max = slot_width[1] - master_width[0]
    follower_clearance = (
        (slot_width[0] - follower_width[1]) / 2
        - master_gap_max / 2
        - 4 * position_error
    )
    bottom_clearance_min = 1.45 - 1.25
    assert master_gap_min > 0 and follower_clearance > 0 and bottom_clearance_min > 0
    # Centro de fresa: hélice Ø3 y una vuelta hasta 1,5; enlace 0,5 mm
    # y perímetro del dominio de centros 16×4 R1. Longitudes en mm.
    helix_length = math.hypot(math.pi * 3, depth)
    contour_length = 2 * (16 + 4 - 4) + 2 * math.pi
    cut_time = 4 * 60 * (helix_length / 545 + (0.5 + contour_length) / 1300)
    auxiliaries = {"cambio_herramienta": 20, "indexado_cuatro_posiciones": 32,
                   "aproximaciones_retiradas": 24, "limpieza": 15, "control_cajeras": 60}
    return {
        "estado": "R3 adoptado en estados de estudio; tiempos hipotéticos, sin capacidad acreditada",
        "fuente_catalogos": SOURCE,
        "cajera_mm": [length, width, depth],
        "radio_planta_mm": radius,
        "diametro_fresa_mm": 4,
        "cumple_criterio_D_no_mayor_1_5_R": 4 <= 1.5 * radius,
        "longitud_flanco_recto_mm": length - 2 * radius,
        "volumen_teorico_una_cajera_mm3": (length * width - (4 - math.pi) * radius**2)
        * depth,
        "diente_radial_tangencial_axial_mm": [tooth_length, tooth_width, tooth_height],
        "holgura_fondo_nominal_mm": depth - tooth_height,
        "holgura_tangencial_total_mm": gap,
        "radio_minimo_contacto_mm": rmin,
        "area_util_supuesta_mm2": tooth_length * contact_height,
        "par_C6_registrado_Nm": torque,
        "fuerza_un_diente_N": force,
        "presion_media_un_diente_MPa": pressure,
        "cortante_medio_raiz_diente_MPa": shear,
        "flexion_raiz_carga_en_punta_MPa": bending,
        "von_mises_raiz_modelo_voladizo_MPa": math.sqrt(bending**2 + 3 * shear**2),
        "resistencia_diente_acreditada": None,
        "aceptacion_contacto_real": None,
        "cuota_ajuste_fase_grados": phase["limites"]["ajuste"],
        "juego_angular_entre_flancos_grados": math.degrees(gap / 60),
        "arco_a_60mm_para_cuota_ajuste_mm": 60
        * math.radians(phase["limites"]["ajuste"]),
        "condicion_asiento": "Asentar contra un único flanco maestro antes de cerrar mordazas y medir fase bajo bloqueo. La holgura libre no garantiza la cuota; no suponer contacto simultáneo ni reparto entre cuatro dientes.",
        "definicion_estudio_diente": {
            "estado": "Definición de estudio del diente; no cualificada físicamente",
            "material_y_union": "Corona con dientes mecanizados integralmente en 42CrMo4 +QT; objetivo de suministro Rp0,2 >=650 MPa certificado para la sección real. La unión de la corona al plato sigue por diseñar y comprobar.",
            "ancho_cajera_limites_mm": slot_width,
            "ancho_diente_maestro_limites_mm": master_width,
            "ancho_otros_dientes_limites_mm": follower_width,
            "posicion_tangencial_individual_max_mm": position_error,
            "hipotesis_posicion": "Cada error se refiere a su patrón nominal común, en la tangente de su cajera, tras fijación. Se presupuestan cuatro errores independientes desfavorables: cajera y diente maestros y cajera y diente considerados. No acredita el patrón real ni giro, deformación, forma o rebabas.",
            "holgura_total_maestro_min_max_mm": [master_gap_min, master_gap_max],
            "holgura_minima_flanco_de_otro_diente_mm": follower_clearance,
            "altura_diente_limites_mm": [1.15, 1.25],
            "profundidad_cajera_limites_mm": [1.45, 1.55],
            "holgura_fondo_minima_mm": bottom_clearance_min,
            "control_ajuste": "Con flanco maestro asentado y mordazas bloqueadas, exigir |fase medida - fase nominal| + Uajuste <= 0,008 grados. Se especifica Uajuste <= 0,002 grados como requisito de estudio; demostrar incertidumbre en el volumen y montaje reales. La U <= 0,010 grados de aceptación final no acredita este control intermedio.",
            "limite": "Las holguras son aritméticas y condicionales a las cotas y errores especificados, no un análisis de tolerancias geométricas completo ni una prueba de rigidez o presión local. Validar montaje de cuatro dientes, corona al plato, flancos, carga y fase; medir repetibilidad y capacidad antes de adoptar.",
        },
        "tiempo_corte_cuatro_cajeras_toolguide_s_sin_adoptar": 4
        * source["toolguide"]["primera_solucion"]["tiempo_una_cajera_s"],
        "fresado_estudio": {
            "geometria": "Centro de fresa: hélice de diámetro 3 mm centrada en (−6,0) de la cajera; una vuelta desciende 1,5 mm. Enlazar 0,5 mm al contorno de centros 16×4 R1 y recorrerlo completo en el fondo. El barrido de Ø4 cubre la cajera 20×8 R3.",
            "longitud_helice_mm": helix_length,
            "longitud_contorno_mm": contour_length,
            "avance_helice_centro_mm_min": 545,
            "avance_contorno_mm_min": 1300,
            "corte_cuatro_s": cut_time,
            "auxiliares_s": auxiliaries,
            "total_s": cut_time + sum(auxiliaries.values()),
            "recurso": "Torno de extremos con eje C y herramienta motorizada axial de estudio, 13000 rpm; no se acredita máquina comercial.",
            "limite": "Estimación geométrica con avances ToolGuide, sin aceleraciones ni medición; desbarbado y control de cotas incluidos en auxiliares. Helice y contorno requieren verificar ejecución, portaherramientas y estabilidad antes de fabricar."
        },
        "restricciones": [
            "El contacto útil 11x1.0 es una hipótesis de apoyo plano; radios, errores de orientación y presiones locales requieren contraste, no se deducen de la presión media.",
            "El modelo de raíz solo calcula tensiones de una sección rectangular maciza. Faltan material y tratamiento del diente, unión al plato y rigidez; no declara resistencia admisible.",
            "ToolGuide calcula 3.988 s por cajera; se conserva como comparación, no se suma al recorrido de estudio.",
        ],
    }


def main():
    result = calcular()
    datos.save(
        "data/fabricacion/cajeras-arrastre-ciguenal.json",
        result,
        ensure_ascii=False,
        indent=2,
    )
    print(
        {
            k: result[k]
            for k in [
                "presion_media_un_diente_MPa",
                "juego_angular_entre_flancos_grados",
                "resistencia_diente_acreditada",
            ]
        }
    )


if __name__ == "__main__":
    main()
