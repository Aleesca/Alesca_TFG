"""Comprueba referencias europeas contra la demanda y geometría del estudio.

No modifica la receta térmica: las comprobaciones de catálogo se guardan aparte.
Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_catalogos_bano_horno.py.
"""

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "data/fabricacion/catalogos-bano-horno.json"
SOLUTIONS = "data/fabricacion/soluciones-procesos-posteriores.json"
GEOMETRY = "data/fabricacion/geometria-termica-ciguenal.json"
OUTPUT = "data/fabricacion/verificacion-catalogos-bano-horno.json"


def leer(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def cono_necesario(radio_mm, semilargo_mm, distancia_mm, semisector_grados=45):
    """Máximo exacto del ángulo al cilindro en el sector de la boquilla cercana.

    tan²(theta)=(s²+r²*(1-u²))/(R-r*u)², u=cos(delta).
    Se comprueban extremos y el único estacionario interior.
    """
    if min(radio_mm, semilargo_mm, distancia_mm) <= 0:
        raise ValueError("Geometría de cono positiva requerida")
    r, s, R = radio_mm, semilargo_mm, radio_mm + distancia_mm
    u_min = math.cos(math.radians(semisector_grados))
    candidates = [u_min, 1.0]
    stationary = (s * s + r * r) / (r * R)
    if u_min < stationary < 1:
        candidates.append(stationary)
    tangent = max(
        math.sqrt(s * s + r * r * (1 - u * u)) / (R - r * u) for u in candidates
    )
    return 2 * math.degrees(math.atan(tangent)), R * u_min > r


def carga_guia(eje, masa, aceleracion):
    gravity, axial = masa * 9.80665, masa * aceleracion
    e = eje["envolvente_posicion_carga_m"]
    moments = {
        "Mx": gravity * abs(e["y"]),
        "My": gravity * abs(e["x"]) + axial * abs(e["z"]),
        "Mz": axial * abs(e["y"]),
    }
    utilization = eje["coeficiente_carga"] * (
        gravity / eje["Fz_max_N"]
        + sum(value / eje[key + "_max_Nm"] for key, value in moments.items())
    )
    return {
        "peso_N": gravity,
        "fuerza_inercial_N": axial,
        "momentos_Nm": moments,
        "factor_combinado_con_coeficiente": utilization,
        "cumple_carga_combinada_catalogo": utilization <= 1,
    }


def ajuste_horno(horno, masa):
    gaps = [
        inside - load
        for inside, load in zip(
            horno["camara_H_W_D_mm"],
            horno["envolvente_pieza_y_soportes_H_W_D_mm"],
            strict=True,
        )
    ]
    return {
        "holguras_totales_H_W_D_mm": gaps,
        "margen_carga_por_balda_kg": horno["capacidad_balda_kg"] - masa,
        "cumple_camara_y_carga_por_balda": min(gaps) >= 0
        and masa <= horno["capacidad_balda_kg"],
        "balda_a_incorporar": horno["baldas_incluidas"] == 0,
        "alcance": "Ajuste a cámara nominal y carga publicada. La envolvente del útil es una condición de diseño; no se conocen intrusiones de guías, balda y puerta ni dimensiones útiles de la balda.",
    }


def calcular(config, solutions, geometry):
    thermal = solutions["bano_horno"]
    zones = solutions["induccion"]["zonas"]
    shower, oven, axis, motor = (
        config[key] for key in ("ducha", "horno", "eje", "motor")
    )
    if shower["azimuts_grados"] != [0, 90, 180, 270] or shower["cantidad"] != 4:
        raise ValueError("Este cálculo geométrico exige cuatro boquillas cardinales")
    k = min(q / math.sqrt(p) for p, q in shower["caudal_agua_L_min_por_presion_bar"])
    flow = shower["cantidad"] * k * math.sqrt(4)
    low_flow = flow * (1 - shower["reserva_fraccional_caudal"])
    required = thermal["bano"]["distribucion"]["caudal_peor_zona_min_L_min"]
    tank_bound = thermal["bano"]["balance_dinamico_tanque"][
        "comprobacion_inicio_max_sin_enfriador"
    ]["temperatura_max_tanque_C"]
    return_window = thermal["bano"]["retorno_medio_10s_max_C"] - max(
        thermal["bano"]["banda_entrada_C"]
    )
    return_bound = tank_bound + return_window * required / low_flow
    body_radius = max(
        shower["diametro_cuerpo_mm"] / 2, shower["llave_mm"] / math.sqrt(3)
    )
    rows = []
    volume = geometry["volumen_mm3"]
    weighted = [volume * v for v in geometry["centro_volumen_mm"]]
    for i, zone in enumerate(zones, 1):
        r = zone["diametro_pre_rectificado_mm"] / 2
        width = zone["ancho_mm"]
        centre = [(zone["x_min_mm"] + zone["x_max_mm"]) / 2, *zone["origen_mm"][1:]]
        stock = math.pi * (r * r - (zone["diametro_nominal_mm"] / 2) ** 2) * width
        volume += stock
        weighted = [
            value + stock * c for value, c in zip(weighted, centre, strict=True)
        ]
        # Margen axial 1,5 mm por extremo, como el requisito existente.
        angle, visible = cono_necesario(
            r, (width + 3) / 2, shower["distancia_salida_a_llano_mm"]
        )
        positions = []
        for azimuth in shower["azimuts_grados"]:
            a = math.radians(azimuth)
            direction = [0, math.cos(a), math.sin(a)]
            tip = [
                c + (r + shower["distancia_salida_a_llano_mm"]) * d
                for c, d in zip(centre, direction, strict=True)
            ]
            # Cilindro exterior que contiene cuerpo y hexágono, radial hacia fuera.
            lower, upper = [], []
            for c, d in zip(tip, direction, strict=True):
                end = c + shower["longitud_BSP_mm"] * d
                lateral = body_radius * math.sqrt(max(0, 1 - d * d))
                lower.append(min(c, end) - lateral)
                upper.append(max(c, end) + lateral)
            gap = max(
                max(lo - bound_hi, bound_lo - hi)
                for lo, hi, bound_lo, bound_hi in zip(
                    lower, upper, geometry["min_mm"], geometry["max_mm"], strict=True
                )
            )
            positions.append(
                {
                    "azimut_grados": azimuth,
                    "salida_xyz_mm": tip,
                    "holgura_separacion_caja_global_mm": gap,
                }
            )
        rows.append(
            {
                "zona": i,
                "centro_xyz_mm": centre,
                "angulo_cono_requerido_grados": angle,
                "sector_visible_sin_autoocultacion_cilindro": visible,
                "cumple_cono_ideal": visible
                and angle <= shower["angulo_cono_lleno_grados"],
                "posiciones_boquillas": positions,
            }
        )
    mass = (
        thermal["horno"]["masa_pieza_con_reserva_kg"]
        + axis["masa_adaptadores_y_utiles_max_kg"]
    )
    guide = carga_guia(axis, mass, 0.25)
    pitch = axis["avance_mm_por_vuelta"] / 1000
    inertia_axis = (
        axis["inercia_base_L_kg_mm2"]
        + axis["inercia_por_m_carrera_kg_mm2"] * axis["carrera_mm"] / 1000
        + axis["inercia_por_kg_carga_kg_mm2"] * mass
    ) * 1e-6
    inertia_motor = (
        motor["inercia_salida_kg_cm2"] + motor["inercia_freno_kg_cm2"]
    ) * 1e-4
    inertia_adapter = motor["inercia_adaptador_kg_mm2"] * 1e-6
    torque = axis["coeficiente_carga"] * (
        axis["par_vacio_Nm"]
        + (inertia_axis + inertia_motor + inertia_adapter) * 2 * math.pi * 0.25 / pitch
    )
    stroke = axis["carrera_mm"] / 1000
    velocity, acceleration = 0.1, 0.25
    if stroke < velocity * velocity / acceleration:
        raise ValueError("Se requiere perfil triangular para esta carrera")
    travel = stroke / velocity + velocity / acceleration
    load_time = 2 * travel + 44
    segments = dict(thermal["horno"]["tramos_R_s"])
    segments.update(carga_s=load_time, descarga_s=load_time)
    return {
        "estado": "referencias_de_estudio_comprobadas_con_limites_explicitos",
        "ducha": {
            "modelo": shower["modelo"],
            "boquillas_activas": 4,
            "caudal_agua_interpolado_a_4bar_L_min": flow,
            "caudal_agua_tabla_a_5bar_L_min": 4 * 101.0,
            "caudal_inferior_con_reserva_L_min": low_flow,
            "caudal_termico_requerido_L_min": required,
            "margen_fraccional_sobre_requerido": low_flow / required - 1,
            "cumple_caudal_con_reserva_de_estudio": low_flow >= required,
            "caida_caudal_max_desde_agua_a_4bar_fraccion": 1 - required / flow,
            "cota_retorno_medio_C_inicio_30_7_sin_enfriador": return_bound,
            "fundamento_cota_retorno": "Máximo del tanque con toda la energía de diseño y sin enfriador, más la subida media de la peor zona al caudal inferior de catálogo. Combina máximos aunque ocurran en zonas distintas. Conserva tanque perfectamente mezclado, arranque <=30,7 °C y excluye calor auxiliar no medido. Condicionada a que el PAG entregue al menos este caudal y conserve la capacidad térmica de diseño.",
            "interfaz_bomba_en_5bar_L_min": 404.0,
            "potencia_hidraulica_ideal_5bar_kW": 404.0 / 60000 * 500000 / 1000,
            "holgura_min_cuerpos_a_caja_global_mm": min(
                p["holgura_separacion_caja_global_mm"]
                for z in rows
                for p in z["posiciones_boquillas"]
            ),
            "zonas": rows,
            "alcance": "Caudales de agua a presión en cada boquilla, un cabezal de cuatro salidas activo por zona. Cobertura de cilindro ideal; no asegura flujo incidente uniforme, ángulo con PAG ni cobertura real de radios. La holgura es de los cuerpos de boquilla, sin colector, racores, soporte o inductor. A 100 mm existe sobrepulverización: no se supone que todo el caudal moja el llano. La demanda térmica es del retorno recogido.",
        },
        "horno": {
            "modelo": oven["modelo"],
            **ajuste_horno(oven, mass),
            "uniformidad_a_temperatura_proceso_garantizada_por_esta_ficha": False,
            "velocidad_aire_proceso_publicada": False,
            "potencia_catalogo_kW": oven["potencia_electrica_max_kW"],
            "alcance_termico": "No se convierte el calentamiento vacío de 60 min ni ±5 °C a 250 °C en ciclo cargado o uniformidad a 177 °C. El R térmico sigue condicionado al contorno prescrito en condiciones-bano-horno.json.",
        },
        "manipulacion": {
            "modelo_eje": axis["modelo"],
            "modelo_motor_referencia": motor["modelo"],
            "masa_movil_max_kg": mass,
            "centro_masa_pieza_con_reserva_xyz_mm": [v / volume for v in weighted],
            "guia": guide,
            "inercia_eje_y_carga_kg_m2": inertia_axis,
            "inercia_motor_y_freno_incluida_kg_m2": inertia_motor,
            "inercia_adaptador_kg_m2": inertia_adapter,
            "par_con_coeficiente_Nm": torque,
            "velocidad_motor_rpm": velocity * 60 / pitch,
            "cumple_limite_par_eje": torque <= axis["par_accionamiento_max_Nm"],
            "cumple_limite_par_adaptador": torque <= motor["par_adaptador_max_Nm"],
            "interfaz_motor_adaptador": {
                "codigo_motor": motor["interfaz_salida_motor"],
                "codigo_adaptador": motor["interfaz_motor_adaptador"],
                "coinciden_codigos_publicados": motor["interfaz_salida_motor"]
                == motor["interfaz_motor_adaptador"],
                "combinacion_exacta_en_tabla_fabricante": False,
                "combinacion_homologada_acreditada": False,
                "limite": "Coincidencia de códigos documentados por separado; no acredita la combinación exacta ni el montaje integral. Comprobar planos e interfaz del conjunto antes de su adopción definitiva.",
            },
            "par_calculado_sin_coeficiente_Nm": torque / axis["coeficiente_carga"],
            "margen_par_nominal_motor_Nm": motor["par_nominal_Nm"] - torque,
            "margen_par_reposo_motor_Nm": motor["par_reposo_Nm"] - torque,
            "ambiente_motor_estudio_C": motor["temperatura_ambiente_estudio_C"],
            "ambiente_prescrito_dentro_de_limite_ficha": motor[
                "temperatura_ambiente_estudio_C"
            ]
            <= motor["temperatura_ambiente_max_C"],
            "condiciones_instalacion_motor_verificadas_fisicamente": False,
            "condiciones_instalacion_motor": "Ambiente 20 °C, altitud <=1000 m y montaje térmico equivalente a placa de acero 300x300x20 mm: condiciones prescritas, no mediciones ni montaje comprobado.",
            "carrera_min_para_franquear_pieza_mm": geometry["caja_mm"][0]
            + 2 * axis["holgura_frontal_min_mm"],
            "cumple_carrera_geometrica_minima": axis["carrera_mm"]
            >= geometry["caja_mm"][0] + 2 * axis["holgura_frontal_min_mm"],
            "tiempo_por_trayecto_s": travel,
            "carga_o_descarga_s": load_time,
            "alcance": "Transferencia horizontal a cota común, masa total móvil incluyendo útiles <=32,881 kg, ex<=0,6 m, |ey|<=0,005 m, ez<=0,2 m. Factor de carga 2 aplicado a la suma combinada de guía y al par. El par incluye las inercias de eje, carga, motor y adaptador; este motor no lleva freno y su término de inercia de freno es cero. No incluye fuerzas de proceso o choques. Motor fijo exterior: no se añade su masa al carro. Comparación de pares de ficha, sin curva continua del conjunto, disponibilidad o accionamiento eléctrico cualificados. Los 44 s auxiliares siguen siendo presupuesto, no cronometraje.",
        },
        "escenario_carrera_catalogo": {
            "tramos_R_s": segments,
            "R_condicionado_s": sum(segments.values()),
            "cambio_sobre_R_base_s": sum(segments.values())
            - thermal["horno"]["R_estudio_s"],
            "adoptado_como_R_base": False,
            "limite": "Solo sustituye recorridos de 0,8 por 1 m; conserva las hipótesis térmicas prescritas y 44 s auxiliares. No acredita el R del Carbolite.",
        },
        "pendientes_concretos": [
            "Mezcla PAG concreta: curva de caudal y ángulo de las cuatro boquillas con esa dilución a 4–5 bar; curva h(T) y respuesta metalúrgica.",
            "Colector, accesorios e inductor: comprobar la envolvente conjunta; la holgura mínima de 6,3 mm solo corresponde al cuerpo de boquilla.",
            "Horno: balda y soporte dentro de la envolvente prescrita; mapa cargado a 177 °C y velocidad local que respalden el R.",
            "Manipulación: plano de útil dentro de 5 kg y de la envolvente de carga; puerta/agarre/control dentro de 44 s; montaje térmico y compatibilidad eléctrica del EMMT antes de compra.",
        ],
    }


if __name__ == "__main__":
    result = calcular(leer(CONFIG), leer(SOLUTIONS), leer(GEOMETRY))
    result["entradas_sha256"] = {
        path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for path in (
            CONFIG,
            SOLUTIONS,
            GEOMETRY,
            "scripts/calcular_catalogos_bano_horno.py",
        )
    }
    (ROOT / OUTPUT).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(OUTPUT)
