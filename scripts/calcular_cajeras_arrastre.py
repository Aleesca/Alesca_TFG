"""Dimensionado preliminar de la cajera R3 y diente; no adopta geometría.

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
    return {
        "estado": "Cajera/diente propuestos con Plura HD Ø4; sin adopción CAD ni capacidad acreditada",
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
        "tiempo_corte_cuatro_cajeras_toolguide_s_sin_adoptar": 4
        * source["toolguide"]["primera_solucion"]["tiempo_una_cajera_s"],
        "restricciones": [
            "El contacto útil 11x1.0 es una hipótesis de apoyo plano; radios, errores de orientación y presiones locales requieren contraste, no se deducen de la presión media.",
            "El modelo de raíz solo calcula tensiones de una sección rectangular maciza. Faltan material y tratamiento del diente, unión al plato y rigidez; no declara resistencia admisible.",
            "ToolGuide calcula 3.988 s por cajera para Plura HD. No acredita recorrido ni auxiliares ni el recurso de fresado de CIG-01.",
            "No sumar este tiempo al recorrido equivalente vigente ni adoptar radios hasta completar el conjunto cajera/diente, montaje, controles y herramienta en Fusion.",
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
