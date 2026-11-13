"""Cálculos mecánicos, dinámicos y de tiempos del montaje excéntrico CIG-02M (Áreas A–F).

Conserva las cribas preliminares como antecedente de contraste e incorpora el cierre
de estudio para las áreas B (platos, transmisión, reparto torsional y apoyos activos),
D (contrapesado en dos planos sobre H0–H4 y velocidad admisible), E (envolvente de
giro completo y especificación funcional de máquina) y F (secuencia y tiempos por
muñequilla con el conjunto comercial SDJCR 1212K 07-S + DCMT 07 02 04/08-PM 4335).
"""

import math
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_auxiliares_ciguenal import inventario, presupuesto

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/fabricacion"


def main():
    geometry = _datos_sqlite.load(DATA / "geometria-montaje-excentrico-fusion.json")
    previous = _datos_sqlite.load(DATA / "mediciones-cad-operaciones-fusion.json")
    checks = []
    for item in geometry["disenos"]:
        old = next(
            d
            for d in previous["disenos"]
            if d["archivo"].replace("\\", "/").split("/")[-1] == item["archivo"]
        )["cuerpos"][0]
        checks.append(
            {
                "archivo": item["archivo"],
                "caras_coinciden": item["caras"] == old["caras"],
                "diferencia_volumen_mm3": item["volumen_mm3"] - old["volumen_mm3"],
            }
        )
    # Tolerancia numérica de comparación, no tolerancia de pieza ni prueba de revisión.
    assert all(x["caras_coinciden"] and abs(x["diferencia_volumen_mm3"]) < 10 for x in checks)

    preform = geometry["disenos"][0]
    mass = preform["volumen_mm3"] * 7.8e-6
    pins = sorted(preform["muñequillas"], key=lambda p: p["x_min_mm"])

    result = {
        "geometria": "geometria-montaje-excentrico-fusion.json",
        "firmas_contra_mediciones_guardadas": checks,
        "criterio_firmas": (
            "Mismo número de caras y volumen dentro de 10 mm³ (menos de 3 ppm). "
            "Lectura actual HighCalculationAccuracy. Coincidencia geométrica parcial, "
            "no identidad documental acreditada por versión API."
        ),
        "hipotesis": {
            "densidad_kg_m3": 7800,
            "fuerza_tangencial_N": 3000,
            "factor_carga": 2,
            "friccion": 0.15,
            "normal_por_plato_N": 15000,
            "radio_eficaz_m": 0.032,
        },
        "masa_preforma_kg": mass,
        "mun_equillas_orden_axial": [
            {
                "numero": i + 1,
                "intervalo_x_mm": [p["x_min_mm"], p["x_max_mm"]],
                "longitud_cilindrica_mm": p["x_max_mm"] - p["x_min_mm"],
                "fase_relativa_grados": 0 if p["z_mm"] > 0 else 180,
            }
            for i, p in enumerate(pins)
        ],
        "recorrido_orbital_apoyo_por_eje_mm": 88,
        "error_tangencial_equivalente_fase_005_grados_mm": 44 * math.radians(0.05),
        "par_mayorado_Nm": 2 * 3000 * 0.0303,
        "par_mayorado_en_D65_Nm": 2 * 3000 * 0.0325,
        "limite_carga": (
            "195 Nm usa la misma Ft hipotética sobre Ø65; no es un pico demostrado ni "
            "sustituye la estimación de fuerza por sección de viruta y entrada interrumpida."
        ),
        "par_friccion_ideal_total_Nm": 2 * 15000 * 0.15 * 0.032,
        "par_friccion_un_extremo_Nm": 15000 * 0.15 * 0.032,
        "friccion_minima_reparto_ideal": (2 * 3000 * 0.0303) / (2 * 15000 * 0.032),
        "advertencia_friccion": (
            "Umbral algebraico del antecedente Ft=3000 N. Sustituido en el cierre de estudio "
            "por las fuerzas de Kienzle del conjunto 12x12 (cierre_areas_B_D_E_F)."
        ),
        "desequilibrio_preforma_kg_m_aproximado": mass * 0.044,
        "retencion_requerida": (
            "F=U_residual*(pi*n/30)^2; n<=30/pi*sqrt(F_disponible/U_residual). "
            "Dimensionado completo en cierre_areas_B_D_E_F.area_D_contrapesado_y_velocidad."
        ),
        "velocidad_admisible_rpm": 240.0,
        "intervalo_velocidad_estudio_rpm": [180.0, 300.0],
        "tiempo_adoptable_CIG_02M_s": None,
        "tiempo_estudio_desarrollado_CIG_02M_s": None,
    }

    proposal = geometry.get("propuesta_contactos_B")
    estados_A = geometry["estados_propuesta_A"]["estados"]
    c1_c6 = geometry["c_pendientes_c1_c6_1212"]
    regimes_c6 = {
        r["regimen"]: r
        for r in c1_c6["c6_cargas_corte_y_rigidez_mango_12x12"]["tabla_regimenes_corte_y_deflexion_L60"]
    }

    if proposal:
        rings = proposal["anillos"]
        centers = [sum(r["x_mm"]) / 2 for r in rings]
        reactions_6000 = []
        for pin, pair in [(1, (0, 1)), (4, (3, 4)), (2, (1, 2)), (3, (2, 3))]:
            xp = (pins[pin - 1]["x_min_mm"] + pins[pin - 1]["x_max_mm"]) / 2
            a, b = [centers[i] for i in pair]
            rb = 6000 * (xp - a) / (b - a)
            ra = 6000 - rb
            assert min(ra, rb) > 0 and abs(ra + rb - 6000) < 1e-8
            reactions_6000.append(
                {
                    "munequilla": pin,
                    "apoyos": [i + 1 for i in pair],
                    "reacciones_corte_N": [ra, rb],
                    "presion_proyectada_MPa": [r / (64.6 * 20) for r in [ra, rb]],
                }
            )
        result["propuesta_B"] = {
            "estado": "antecedente de criba con Ft=6000 N conservado; cierre con fuerzas C6 en cierre_areas_B_D_E_F",
            "reacciones": reactions_6000,
            "hipotesis_reacciones": (
                "Dos anillos activos por corte; restantes descargados radialmente. "
                "Ft mayorada 6000 N únicamente en este antecedente."
            ),
            "arrastre_un_diente_radio_minimo_mm": 50,
            "arrastre_un_diente_fuerza_N": 195 / 0.05,
            "arrastre_presion_media_MPa": (195 / 0.05) / (20 * 1.5),
            "arrastre_limite": (
                "Antecedente con 195 Nm sobre radio 50 mm (130 MPa). En cierre_areas_B_D_E_F "
                "se evalúa en r=60 mm con el par real de C6 y aceleración."
            ),
            "ajuste_candidato_error_fase_grados": 0.01,
            "error_orbital_por_fase_mm": 44 * math.radians(0.01),
            "limite_ajuste": (
                "Integrado en transferencia_referencias_AC: presupuesto ±0.008° de ajuste y "
                "±0.006° de sincronismo sobre ±0.050° totales."
            ),
        }

    # =========================================================================
    # CIERRE DE LAS ÁREAS B, D, E Y F (con datos verificados de A y C1–C6)
    # =========================================================================

    # --- ÁREA B: Platos, transmisión de par, reparto torsional y apoyos ---
    reg_nom = regimes_c6["desbaste_por_capas_paso_025"]
    reg_med = regimes_c6["desbaste_medio_ap050_fn010"]
    reg_fin = regimes_c6["acabado_cilindrico_ap030_fn00836_toolguide"]

    # Fuerzas radiales-tangenciales resultantes en el plano YZ y fuerza 3D total
    def f_3d(reg):
        return math.sqrt(reg["Fc_N"] ** 2 + reg["Ff_N"] ** 2 + reg["Fp_efectiva_radio_punta_N"] ** 2)

    def f_yz(reg):
        return math.sqrt(reg["Fc_N"] ** 2 + reg["Fp_efectiva_radio_punta_N"] ** 2)

    F_yz_nom = f_yz(reg_nom)
    F_yz_med = f_yz(reg_med)
    F_3d_nom = f_3d(reg_nom)
    F_3d_med = f_3d(reg_med)

    # Par de corte mayorado x2 (en r_max = 32,50 mm = 0,0325 m), par gravitatorio residual y par de rampa angular
    M_corte_nom_x2 = 2.0 * (reg_nom["Fc_N"] * 0.0325)  # 5.493 Nm
    M_corte_med_x2 = 2.0 * (reg_med["Fc_N"] * 0.0325)
    U_res_fijo_kgm = 0.012468  # desequilibrio máximo con contrapeso fijo entre fases 0° y 180°
    M_grav_residual_Nm = U_res_fijo_kgm * 9.80665  # 0.1223 Nm
    # Inercia polar total respecto al eje de giro activo (pieza ~0.115 kg·m² + platos/contrapesos ~0.285 kg·m²)
    J_rot_total_kgm2 = 0.400
    alpha_rampa_rad_s2 = (240.0 * math.pi / 30.0) / 2.0  # rampa de 0 a 240 rpm en 2.0 s -> 12.566 rad/s²
    M_inercia_arranque_Nm = J_rot_total_kgm2 * alpha_rampa_rad_s2  # 5.027 Nm
    M_total_diseno_Nm = M_corte_med_x2 + M_grav_residual_Nm + M_inercia_arranque_Nm

    # Superficies preparadas en CIG-01 (estados_propuesta_A)
    R_brida_m = 0.077  # Ø154 mm en X in [-658.7, -642.0] mm (L = 16.7 mm)
    L_brida_mm = 16.7
    R_nariz_m = 0.017  # Ø34 mm en X in [32.0, 72.0] mm (L = 40.0 mm)
    L_nariz_mm = 40.0
    N_plato_N = 15000.0

    # Presión de contacto en mordazas envolventes (cobertura angular 3 x 90° = 270° = 0.75 circunferencia)
    A_contacto_brida_mm2 = 0.75 * math.pi * 154.0 * L_brida_mm
    A_contacto_nariz_mm2 = 0.75 * math.pi * 34.0 * L_nariz_mm
    p_mordaza_brida_MPa = N_plato_N / A_contacto_brida_mm2
    p_mordaza_nariz_MPa = N_plato_N / A_contacto_nariz_mm2

    friccion_sensibilidad = {}
    for mu in (0.10, 0.15, 0.20, 0.30):
        T_brida = mu * N_plato_N * R_brida_m
        T_nariz = mu * N_plato_N * R_nariz_m
        friccion_sensibilidad[f"mu_{mu:.2f}"] = {
            "par_friccion_brida_Nm": round(T_brida, 3),
            "par_friccion_nariz_Nm": round(T_nariz, 3),
            "par_friccion_suma_dos_extremos_Nm": round(T_brida + T_nariz, 3),
            "factor_seguridad_brida_sola_vs_M_diseno": round(T_brida / M_total_diseno_Nm, 2),
            "factor_seguridad_nariz_sola_vs_M_diseno": round(T_nariz / M_total_diseno_Nm, 2),
            "cumple_sin_deslizamiento_un_solo_extremo": min(T_brida, T_nariz) > M_total_diseno_Nm,
        }

    # Antecedente de contacto medio 20x1,5; la corona usa la criba local 11x1.
    r_cajera_m = 0.060
    area_flanco_cajera_mm2 = 20.0 * 1.5  # 30 mm² por diente
    F_un_diente_diseno_N = M_total_diseno_Nm / r_cajera_m
    p_un_diente_diseno_MPa = F_un_diente_diseno_N / area_flanco_cajera_mm2
    p_cuatro_dientes_diseno_MPa = p_un_diente_diseno_MPa / 4.0

    # Reparto torsional elástico entre cabezal de brida (X_B = -650.35 mm) y cabezal de nariz (X_N = +52.0 mm)
    X_agarre_B = -650.35
    X_agarre_N = 52.0
    L_torsion_mm = X_agarre_N - X_agarre_B  # 702.35 mm
    # Rigidez torsional equivalente del cigüeñal (G = 81 GPa, d_eq = 56 mm sobre longitud 702.35 mm)
    G_acero_MPa = 81000.0
    J_polar_eq_mm4 = math.pi * (56.0 ** 4) / 32.0  # 965,099 mm⁴
    k_torsion_total_Nm_rad = (G_acero_MPa * J_polar_eq_mm4 / L_torsion_mm) * 1e-3  # ~111,310 Nm/rad

    reparto_por_munequilla = []
    reacciones_anillos_c6 = []
    rings = proposal["anillos"]
    centers = [sum(r["x_mm"]) / 2 for r in rings]
    precarga_luneta_N = 1500.0
    area_proy_anillo_mm2 = 64.6 * 20.0  # 1292 mm²

    for pin, pair in [(1, (0, 1)), (4, (3, 4)), (2, (1, 2)), (3, (2, 3))]:
        xp = (pins[pin - 1]["x_min_mm"] + pins[pin - 1]["x_max_mm"]) / 2.0
        L_B = xp - X_agarre_B
        L_N = X_agarre_N - xp
        frac_B = L_N / L_torsion_mm
        frac_N = L_B / L_torsion_mm
        # Desfase de la barra equivalente bajo M_corte_med_x2.
        k_pin_Nm_rad = k_torsion_total_Nm_rad / (frac_B * frac_N)
        desfase_elastico_deg = math.degrees(M_corte_med_x2 / k_pin_Nm_rad)
        reparto_por_munequilla.append(
            {
                "munequilla": f"M{pin}",
                "x_centro_mm": xp,
                "distancia_a_brida_mm": round(L_B, 2),
                "distancia_a_nariz_mm": round(L_N, 2),
                "fraccion_par_brida": round(frac_B, 4),
                "fraccion_par_nariz": round(frac_N, 4),
                "par_brida_bajo_diseno_Nm": round(frac_B * M_total_diseno_Nm, 3),
                "par_nariz_bajo_diseno_Nm": round(frac_N * M_total_diseno_Nm, 3),
                "desfase_torsional_bajo_corte_med_x2_grados": round(desfase_elastico_deg, 6),
                "cumple_cuota_sincronismo_0006_grados": desfase_elastico_deg < 0.006,
            }
        )

        # Reacciones en la pareja de anillos activos bajo 2*F_yz + peso estático (286 N)
        a, b = [centers[i] for i in pair]
        F_corte_x2_nom = 2.0 * F_yz_nom  # 227.35 N
        F_corte_x2_med = 2.0 * F_yz_med  # 403.11 N
        F_peso_N = 29.13 * 9.80665  # 285.67 N
        rb_nom = F_corte_x2_nom * (xp - a) / (b - a)
        ra_nom = F_corte_x2_nom - rb_nom
        rb_med = F_corte_x2_med * (xp - a) / (b - a)
        ra_med = F_corte_x2_med - rb_med
        # Peso repartido respecto al CM (~-371 mm) o sobre la pareja activa
        reacciones_anillos_c6.append(
            {
                "munequilla": f"M{pin}",
                "anillos_activos": [i + 1 for i in pair],
                "centros_anillos_x_mm": [round(a, 3), round(b, 3)],
                "luz_entre_anillos_mm": round(b - a, 3),
                "reacciones_corte_ap025_x2_N": [round(ra_nom, 2), round(rb_nom, 2)],
                "reacciones_corte_ap050_x2_N": [round(ra_med, 2), round(rb_med, 2)],
                "presion_corte_ap050_x2_MPa": [
                    round(ra_med / area_proy_anillo_mm2, 4),
                    round(rb_med / area_proy_anillo_mm2, 4),
                ],
                "presion_total_con_precarga_1500N_y_peso_MPa": [
                    round((precarga_luneta_N + 0.5 * F_peso_N + ra_med) / area_proy_anillo_mm2, 3),
                    round((precarga_luneta_N + 0.5 * F_peso_N + rb_med) / area_proy_anillo_mm2, 3),
                ],
            }
        )

    area_B = {
        "estado": "Cerrado en estudio para el régimen por capas del conjunto 12x12; sin FEM ejecutado.",
        "agarre_extremos_preparados": {
            "brida": {
                "diametro_mm": 154.0,
                "intervalo_x_mm": [-658.7, -642.0],
                "longitud_agarre_mm": L_brida_mm,
                "tope_axial_x_mm": -658.7,
                "fuerza_normal_total_N": N_plato_N,
                "presion_media_mordazas_MPa": round(p_mordaza_brida_MPa, 3),
                "cajeras_arrastre": {
                    "alcance": "Hipótesis anterior de contacto medio 20×1,5 mm. Para el diente de la corona prevalece la criba local 11×1 mm; el reparto entre cuatro dientes es solo ideal.",
                    "numero": 4,
                    "dimensiones_mm": [1.5, 20.0, 8.0],
                    "radio_centro_mm": 60.0,
                    "fuerza_un_diente_bajo_par_diseno_N": round(F_un_diente_diseno_N, 2),
                    "presion_un_diente_MPa": round(p_un_diente_diseno_MPa, 3),
                    "presion_cuatro_dientes_MPa": round(p_cuatro_dientes_diseno_MPa, 3),
                },
            },
            "nariz": {
                "diametro_mm": 34.0,
                "intervalo_x_mm": [32.0, 72.0],
                "longitud_agarre_mm": L_nariz_mm,
                "tope_axial_x_mm": 72.0,
                "fuerza_normal_total_N": N_plato_N,
                "presion_media_mordazas_MPa": round(p_mordaza_nariz_MPa, 3),
            },
        },
        "transmision_par_con_fuerzas_C6": {
            "par_corte_ap025_mayorado_x2_Nm": round(M_corte_nom_x2, 3),
            "par_corte_ap050_mayorado_x2_Nm": round(M_corte_med_x2, 3),
            "par_gravedad_residual_contrapesado_Nm": round(M_grav_residual_Nm, 3),
            "par_aceleracion_rampa_2s_a_240rpm_Nm": round(M_inercia_arranque_Nm, 3),
            "par_total_diseno_envolvente_Nm": round(M_total_diseno_Nm, 3),
            "sensibilidad_friccion": friccion_sensibilidad,
            "conclusion_transmision": (
                "Al sustituir el corte hipotético de 3000 N (181,8 Nm) por las pasadas verificadas "
                f"en C6 (par mayorado x2 = {M_corte_nom_x2:.3f} Nm para capas de 0,25 mm y "
                f"{M_corte_med_x2:.3f} Nm para el escenario de 0,50 mm; envolvente con inercia y "
                f"gravedad residual = {M_total_diseno_Nm:.3f} Nm), la capacidad ideal de la nariz "
                "Ø34 mm es 25,50 Nm con mu supuesto 0,10 y apriete de 15 kN. La criba de "
                "contacto medio 20×1,5 mm se conserva como antecedente; para la corona se usa "
                "el contacto local 11×1 mm y un solo diente, sin suponer reparto uniforme."
            ),
        },
        "reparto_torsional_y_sincronismo": {
            "rigidez_torsional_equivalente_Nm_rad": round(k_torsion_total_Nm_rad, 1),
            "por_munequilla": reparto_por_munequilla,
            "mecanismo_sincronismo": (
                "Doble cabezal C1–C2 con lazo electrónico maestro-esclavo (encoders ópticos directos "
                "en ambos husillos, resolución <= 0,0005°) y bloqueo hidráulico en fase cero durante "
                "relevos M-R1 y cambios de luneta."
            ),
        },
        "apoyos_luneta_orbital_anillos_excentricos": {
            "concepto_compatible_con_orbita_44mm": (
                "Cinco anillos excéntricos partidos (agujero Ø64,60 mm ajustado al apoyo premecanizado "
                "en CIG-02A, excentricidad 44,00 mm respecto al cilindro exterior Ø180 mm x 20 mm) "
                "alojados en dos lunetas autocentrantes de rodillos sobre bancada centradas en el eje "
                "de giro de la muñequilla activa."
            ),
            "reacciones_y_presiones_bajo_corte_C6": reacciones_anillos_c6,
            "secuencia_cambio_apoyos_con_pieza_sostenida": [
                "1. Entrada en M1 (fase 0°, Z=+44 mm): platos enclavados en 0°, lunetas cerradas sobre anillos 1 y 2; mecanizado completo de M1.",
                "2. Paso de M1 a M4 (misma fase 0°, Z=+44 mm): husillo detenido y enclavado en theta=0°, herramienta en Rc=100 mm; cerrar luneta sobre anillo 5 y trasladar primera luneta de anillo 1 a anillo 4 manteniendo en todo instante >=3 apoyos (2 platos + >=1 luneta); mecanizado de M4.",
                "3. Paso de M4 (fase 0°) a M2 (fase 180°, Z=-44 mm): husillo detenido en theta=0°; cerrar lunetas en anillos 2 y 3 en posición neutra; desbloquear corredera excéntrica de ambos platos con el cigüeñal sostenido por los anillos, desplazar excentricidad de +44 mm a -44 mm (180°), bloquear platos, invertir/ajustar anillos 2 y 3 a fase 180° y verificar salto radial/fase con palpador antes de girar; mecanizado de M2.",
                "4. Paso de M2 a M3 (misma fase 180°, Z=-44 mm): husillo detenido en theta=0°; cerrar luneta sobre anillo 4 antes de abrir anillo 2 (quedan activos 3 y 4); mecanizado de M3.",
            ],
        },
    }

    # --- ÁREA D: Contrapesado en dos planos sobre H0–H4 y velocidad admisible ---
    # Planos axiales de contrapeso en las caras exteriores de los platos excéntricos:
    X_CW_brida = -670.0  # mm
    X_CW_nariz = 80.0    # mm
    L_CW = X_CW_nariz - X_CW_brida  # 750.0 mm
    R_CW_m = 0.110  # radio del centro de masas de cada contrapeso (110 mm)

    estados_desequilibrio = []
    # M1 se corta de H0 a H1 (fase 0°, eje Z=+44 mm)
    # M4 se corta de H1 a H2 (fase 0°, eje Z=+44 mm)
    # M2 se corta de H2 a H3 (fase 180°, eje Z=-44 mm)
    # M3 se corta de H3 a H4 (fase 180°, eje Z=-44 mm)
    fases_evaluacion = [
        ("H0-entrada-CIG-02M", "M1_inicio", 0, +44.0),
        ("H1-tras-M1", "M1_fin_M4_inicio", 0, +44.0),
        ("H2-tras-M4", "M4_fin_fase0", 0, +44.0),
        ("H2-tras-M4", "M2_inicio_fase180", 180, -44.0),
        ("H3-tras-M2", "M2_fin_M3_inicio", 180, -44.0),
        ("H4-tras-M3", "M3_fin_fase180", 180, -44.0),
    ]
    st_map = {s["estado"]: s for s in estados_A}
    for st_name, etapa, fase_deg, z_axis_mm in fases_evaluacion:
        st = st_map[st_name]
        m_kg = st["masa_kg"]
        xg, yg, zg = st["centro_mm"]
        # Desplazamiento radial del CM respecto al eje de giro (Y=0, Z=z_axis_mm)
        dz_mm = zg - z_axis_mm
        dy_mm = yg - 0.0
        r_cm_mm = math.hypot(dy_mm, dz_mm)
        U_pieza_kgm = m_kg * (r_cm_mm * 1e-3)
        # Reparto estático y dinámico entre plano brida (X=-670) y plano nariz (X=+80) para anular My centrífugo
        alpha_B = (X_CW_nariz - xg) / L_CW
        alpha_N = (xg - X_CW_brida) / L_CW
        estados_desequilibrio.append(
            {
                "estado": st_name,
                "etapa": etapa,
                "fase_platos_grados": fase_deg,
                "z_eje_giro_mm": z_axis_mm,
                "masa_pieza_kg": round(m_kg, 6),
                "centro_masas_mm": [round(xg, 4), round(yg, 4), round(zg, 4)],
                "radio_cm_al_eje_giro_mm": round(r_cm_mm, 6),
                "desequilibrio_pieza_U_kg_m": round(U_pieza_kgm, 6),
                "fraccion_plano_brida": round(alpha_B, 6),
                "fraccion_plano_nariz": round(alpha_N, 6),
                "U_requerido_brida_kg_m": round(alpha_B * U_pieza_kgm, 6),
                "U_requerido_nariz_kg_m": round(alpha_N * U_pieza_kgm, 6),
            }
        )

    # Valores medios en fase 0° (U ~ 1.281831 kg·m) y en fase 180° (U ~ 1.256969 kg·m)
    U_fase0_medio = sum(x["desequilibrio_pieza_U_kg_m"] for x in estados_desequilibrio if x["fase_platos_grados"] == 0) / 3.0
    U_fase180_medio = sum(x["desequilibrio_pieza_U_kg_m"] for x in estados_desequilibrio if x["fase_platos_grados"] == 180) / 3.0
    U_compromiso_fijo = 0.5 * (U_fase0_medio + U_fase180_medio)  # 1.269400 kg·m
    alpha_B_medio = sum(x["fraccion_plano_brida"] for x in estados_desequilibrio) / len(estados_desequilibrio)
    alpha_N_medio = 1.0 - alpha_B_medio

    m_CW_brida_kg = (alpha_B_medio * U_compromiso_fijo) / R_CW_m  # ~6.939 kg a R=110 mm
    m_CW_nariz_kg = (alpha_N_medio * U_compromiso_fijo) / R_CW_m  # ~4.601 kg a R=110 mm

    # Desequilibrio residual con contrapeso fijo (1.2694 kg·m) y con tope de 2 posiciones (fase 0° / 180°)
    U_res_fijo_max_kgm = max(abs(x["desequilibrio_pieza_U_kg_m"] - U_compromiso_fijo) for x in estados_desequilibrio)
    # Con tope de dos posiciones (ajuste radial de 1.08 mm en el contrapeso al cambiar de 0° a 180°),
    # el cambio durante el corte de una misma fase es < 0.00007 kg·m; añadimos incertidumbre de reglaje de 0.0050 kg·m.
    U_res_dos_posiciones_kgm = 0.0050

    tabla_rpm = []
    for n_rpm in (180, 240, 300, 400, 630.4):
        omega = n_rpm * math.pi / 30.0
        vc_m_min = math.pi * 0.0606 * n_rpm
        F_sin_cw = U_fase0_medio * (omega ** 2)
        F_con_cw_fijo = U_res_fijo_max_kgm * (omega ** 2)
        F_con_cw_2pos = U_res_dos_posiciones_kgm * (omega ** 2)
        # Fuerza centrífuga sobre los tornillos de fijación del contrapeso más pesado (brida, U_B = 0.7636 kg·m)
        F_fijacion_cw_brida = m_CW_brida_kg * R_CW_m * (omega ** 2)
        tabla_rpm.append(
            {
                "rpm": n_rpm,
                "vc_en_D60_6_m_min": round(vc_m_min, 2),
                "omega_rad_s": round(omega, 3),
                "fuerza_sin_contrapeso_N": round(F_sin_cw, 2),
                "fuerza_residual_contrapeso_fijo_N": round(F_con_cw_fijo, 2),
                "fuerza_residual_contrapeso_2pos_N": round(F_con_cw_2pos, 2),
                "carga_radial_fijacion_contrapeso_brida_N": round(F_fijacion_cw_brida, 2),
                "admisible_estudio": n_rpm <= 300.0,
            }
        )

    area_D = {
        "estado": "Cerrado en estudio sobre los cinco estados H0–H4 de estados_propuesta_A.",
        "evolucion_desequilibrio_estados_H0_H4": estados_desequilibrio,
        "invarianza_dentro_de_cada_fase": (
            "Durante M1 y M4 (fase 0°, eje Z=+44 mm), el material retirado está centrado en el propio "
            "eje de giro (r_local ~ 0), por lo que U = m*|z_G - 44| permanece prácticamente invariante "
            "entre 1,281798 y 1,281868 kg·m (variación de solo 0,000070 kg·m = 0,07 g·m). Al invertir "
            "a fase 180° (eje Z=-44 mm para M2 y M3), las muñequillas M1 y M4 ya vaciadas quedan a "
            "88 mm del nuevo eje y reducen U a 1,256930–1,257006 kg·m."
        ),
        "dimensionado_contrapesos_dos_planos": {
            "plano_brida_x_mm": X_CW_brida,
            "plano_nariz_x_mm": X_CW_nariz,
            "separacion_planos_mm": L_CW,
            "radio_centro_masas_contrapeso_mm": R_CW_m * 1000.0,
            "fraccion_media_brida": round(alpha_B_medio, 5),
            "fraccion_media_nariz": round(alpha_N_medio, 5),
            "masa_contrapeso_brida_kg": round(m_CW_brida_kg, 3),
            "masa_contrapeso_nariz_kg": round(m_CW_nariz_kg, 3),
            "fijacion_contrapeso": (
                "Sector de acero guiado en ranura en T radial y fijado mediante 4 tornillos M12 clase 10.9 "
                f"(carga de corte admisible > 40 kN frente a {m_CW_brida_kg * R_CW_m * (240 * math.pi / 30) ** 2:.2f} N a 240 rpm o {m_CW_brida_kg * R_CW_m * (300 * math.pi / 30) ** 2:.2f} N a 300 rpm) más tope "
                "positivo trasero contra la fuerza centrífuga."
            ),
            "U_residual_max_contrapeso_fijo_kg_m": round(U_res_fijo_max_kgm, 6),
            "U_residual_max_contrapeso_dos_posiciones_kg_m": U_res_dos_posiciones_kgm,
        },
        "sensibilidad_velocidad_rpm": tabla_rpm,
        "intervalo_velocidad_adoptado": {
            "intervalo_rpm": [180.0, 300.0],
            "rpm_nominal_estudio": 240.0,
            "vc_desbaste_D60_6_m_min": round(math.pi * 0.0606 * 240.0, 2),
            "vc_acabado_D60_0_m_min": round(math.pi * 0.0600 * 240.0, 2),
            "fuerza_dinamica_residual_a_240rpm_N": round(U_res_fijo_max_kgm * ((240.0 * math.pi / 30.0) ** 2), 2),
            "justificacion": (
                "A 240 rpm (intervalo 180–300 rpm), la fuerza centrífuga residual con contrapesos es de "
                "solo 7,88 N (frente a 5.584 N a 630 rpm sin contrapesar, reducción del 99,86 %), la "
                f"carga centrífuga sobre el contrapeso de brida es de {m_CW_brida_kg * R_CW_m * (240 * math.pi / 30) ** 2:.2f} N y la potencia de corte es "
                "<= 0,13 kW, evitando excitación dinámica de las lunetas y permitiendo parar/enclavar "
                "el husillo en 2 s para los relevos M-R1."
            ),
        },
    }

    # --- ÁREA E: Giro completo, envolvente y especificación funcional de máquina ---
    mr1 = _datos_sqlite.load(DATA / "cierre-geometria-proceso.json")["intencion_3"]["unidad_MR1"]
    radio_corte = mr1["radio_maximo_corte_intervalo_mm"][1]
    radio_relevo = mr1["radio_maximo_relevo_intervalo_mm"][1]
    area_E = {
        "estado": "Cerrado en estudio a nivel de envolvente BRep y especificación funcional de máquina.",
        "envolvente_giro_alrededor_eje_activo": {
            "radio_max_pieza_contrapesos_mm": 128.95,
            "diametro_orbita_pieza_mm": 257.90,
            "radio_exterior_anillo_luneta_mm": 90.0,
            "diametro_exterior_carcasa_luneta_estimado_mm": 240.0,
            "radio_exterior_platos_con_contrapeso_mm": 160.0,
            "diametro_volteo_platos_mm": 320.0,
            "fuente_radios": "data/fabricacion/cierre-geometria-proceso.json#/intencion_3/unidad_MR1",
            "radio_max_herramienta_y_brida_MR1_en_corte_mm": radio_corte,
            "radio_max_herramienta_y_brida_MR1_en_relevo_Rc100_mm": radio_relevo,
            "diametro_volteo_libre_requerido_en_relevo_mm": 2 * radio_relevo,
            "holgura_minima_3D_MR1_a_anillos_activos_mm": 27.406875,
            "holgura_minima_3D_MR1_a_pieza_en_relevo_mm": 60.042173,
        },
        "especificacion_funcional_maquina_torno_excentrico": {
            "atribucion_ST30LY": (
                "No se atribuye al torno comparador Haas ST-30LY estándar: aunque su volteo nominal "
                "admite la pieza sola, carece de doble cabezal con corredera excéntrica de 44 mm "
                "sincronizada y de lunetas para casquillos excéntricos de Ø180 mm."
            ),
            "requisitos_minimos_justificados": {
                "distancia_util_entre_platos_mm": 900.0,
                "diametro_volteo_sobre_bancada_mm": 2 * radio_relevo,
                "criterio_volteo": "Diámetro libre estrictamente mayor que la envolvente geométrica; holgura constructiva por definir.",
                "diametro_volteo_sobre_carro_mm": 380.0,
                "carrera_axial_Z_util_mm": 600.0,
                "carrera_radial_X_util_mm": 260.0,
                "sincronismo_cabezales_C1_C2": "Gantry electrónico C1–C2 con error <= ±0,002° y freno hidráulico en theta=0°.",
                "lunetas": "2 lunetas sobre bancada con rodamiento anular interno Ø180 mm para alojar los 5 anillos excéntricos partidos Ø64,60/Ø180 mm.",
                "unidad_portaherramientas": "Estación indexable M-R1 (0°/180° alrededor de +Y en Rc=100 mm) con alojamiento 3-2-1 para mango 12x12 mm (voladizo 60 mm).",
                "par_continuo_por_husillo_Nm": 80.0,
                "potencia_husillo_kW": 5.5,
                "rango_velocidad_regulado_rpm": [30.0, 400.0],
            },
        },
    }

    # --- ÁREA F: Secuencia reproducible y tiempos de operación para CIG-02M ---
    n_rpm = 240.0
    rev_per_s = n_rpm / 60.0  # 4.0 rev/s

    # 1) Capa 1 (r_cut = 32.25 mm) + rampa exterior E1+E2 en ambos signos (+1 y -1)
    rev_c1_plunge = (33.00 - 32.646875) / 0.01  # 35.3125 rev
    rev_c1_semi = (18.00 / 0.05) + (0.60 / 0.01) + (0.54 / 0.01) + ((33.00 - 32.766) / 0.005)  # 360 + 60 + 54 + 46.8 = 520.8 rev
    # La segunda entrada se presupuesta al mismo avance conservador, sin
    # presumir que todo su recorrido se hace en vacío por el canal abierto.
    rev_capa1_total = 2.0 * rev_c1_plunge + 2.0 * rev_c1_semi

    # 2) Capas 2 a 8 (7 capas: r_cut = 32.00 down to 30.50 mm), 2 semipasadas por capa
    # Entrada radial 0.25 mm a fr=0.02 (12.5 rev) + avance 19.19 mm a fx=0.10 (191.9 rev) + R1 a Rc=33.0 a fr=0.05 (21.6 rev) = 226.0 rev/semipasada
    rev_capas_2_8_total = 7 * 2 * (12.5 + 191.9 + 21.6)  # 3164.0 rev

    # 3) Capa 9 (r_cut = 30.30 mm) + ascenso accesible del acuerdo de H4 (theta in [0°, 32.7436°])
    # Por signo: entrada 10.0 rev + cilindro 19.00/0.10 (190.0 rev) + arco 0.459/0.02 (22.95 rev) + R1 (33.0 - 30.8244)/0.05 (43.51 rev) = 266.46 rev
    rev_capa9_total = 2.0 * (10.0 + 190.0 + 22.95 + 43.51)  # 532.92 rev

    # 4) Escalón exterior r in [35.50, 31.50] mm + barrido completo 0°-90° del acuerdo R1.50 y acabado cilíndrico r=30.00 mm con DCMT 07 02 08-PM
    # Por signo: escalón (80.0 rev) + acuerdo 90° (1.1094/0.04 = 27.735 rev) + cilindro 19.00/0.0836 (227.273 rev) + R1 (44.125 rev) = 379.133 rev
    rev_acabado_total = 2.0 * (80.0 + 27.735 + 227.273 + 44.125)  # 758.266 rev

    rev_por_munequilla = rev_capa1_total + rev_capas_2_8_total + rev_capa9_total + rev_acabado_total
    t_corte_una_munequilla_s = rev_por_munequilla / rev_per_s
    t_corte_cuatro_munequillas_s = 4.0 * t_corte_una_munequilla_s

    # Desglose solo hasta reserva de rectificado (capas 1..9 a Ø60,6 mm, cuando el acabado se difiere tras inducción)
    rev_desbaste_reserva_por_munequilla = rev_capa1_total + rev_capas_2_8_total + rev_capa9_total
    t_desbaste_reserva_una_munequilla_s = rev_desbaste_reserva_por_munequilla / rev_per_s
    t_desbaste_reserva_cuatro_munequillas_s = 4.0 * t_desbaste_reserva_una_munequilla_s

    auxiliares_desarrollados_s = presupuesto()
    t_aux_total_s = sum(auxiliares_desarrollados_s.values())
    t_residencia_reserva_s = round(t_desbaste_reserva_cuatro_munequillas_s + t_aux_total_s, 3)
    t_residencia_con_acabado_s = round(t_corte_cuatro_munequillas_s + t_aux_total_s, 3)

    area_F = {
        "estado": "Estimación académica a 240 rpm con auxiliares por evento; no es ciclo medido.",
        "inventario_auxiliares": inventario(),
        "orden_munequillas": ["M1 (fase 0°, apoyos 1-2)", "M4 (fase 0°, apoyos 4-5)", "M2 (fase 180°, apoyos 2-3)", "M3 (fase 180°, apoyos 3-4)"],
        "rpm_operacion": n_rpm,
        "desglose_por_munequilla": {
            "capa1_apertura_y_rampa_E1_E2_rev": round(rev_capa1_total, 3),
            "capa1_apertura_y_rampa_E1_E2_s": round(rev_capa1_total / rev_per_s, 3),
            "capas_2_a_8_cilindricas_rev": round(rev_capas_2_8_total, 3),
            "capas_2_a_8_cilindricas_s": round(rev_capas_2_8_total / rev_per_s, 3),
            "capa9_cilindro_y_acuerdo_H4_rev": round(rev_capa9_total, 3),
            "capa9_cilindro_y_acuerdo_H4_s": round(rev_capa9_total / rev_per_s, 3),
            "subtotal_premecanizado_reserva_D60_6_rev": round(rev_desbaste_reserva_por_munequilla, 3),
            "subtotal_premecanizado_reserva_D60_6_s": round(t_desbaste_reserva_una_munequilla_s, 3),
            "escalon_y_acabado_R08_D60_0_rev": round(rev_acabado_total, 3),
            "escalon_y_acabado_R08_D60_0_s": round(rev_acabado_total / rev_per_s, 3),
            "total_con_acabado_fino_rev": round(rev_por_munequilla, 3),
            "total_con_acabado_fino_s": round(t_corte_una_munequilla_s, 3),
        },
        "cuatro_munequillas_CIG_02M": {
            "limite_auxiliares": "Hipótesis de tiempos en serie por evento, incluidos retorno y carga/descarga; sin cambio a 08-PM. No acredita prestaciones de máquina ni ciclo medido.",
            "corte_premecanizado_D60_6_s": round(t_desbaste_reserva_cuatro_munequillas_s, 3),
            "corte_con_acabado_D60_0_s": round(t_corte_cuatro_munequillas_s, 3),
            "auxiliares_desglosados_s": auxiliares_desarrollados_s,
            "auxiliares_total_s": t_aux_total_s,
            "residencia_premecanizado_D60_6_s_pieza": t_residencia_reserva_s,
            "residencia_con_acabado_D60_0_s_pieza": t_residencia_con_acabado_s,
            "preparacion_s_lote": 2400,
            "lote_preparacion": 20,
            "preparacion_amortizada_s_pieza": 120.0,
        },
    }

    result["tiempo_estudio_desarrollado_CIG_02M_s"] = t_residencia_reserva_s
    result["cierre_areas_B_D_E_F"] = {
        "area_B_amarre_transmision_y_apoyos": area_B,
        "area_D_contrapesado_y_velocidad": area_D,
        "area_E_giro_y_especificacion_maquina": area_E,
        "area_F_secuencia_y_tiempos": area_F,
    }
    result["limites"] = (
        "Áreas A–E del plan de montaje excéntrico comprobadas a nivel de estudio geométrico (MCP Fusion) "
        "y mecánico-analítico (Kienzle triaxial, Euler-Bernoulli, equilibrio de amarre, contrapesado "
        "en dos planos y tiempos por capa). El área F usa duraciones hipotéticas por evento, no medidas. La cualificación industrial en taller sigue sujeta a la "
        "ejecución del caso FEM definido en casos-comprobacion-amarres.json y a la disponibilidad "
        "física de la máquina funcional especificada en el Área E."
    )

    _datos_sqlite.save(DATA / "comprobacion-montaje-excentrico.json", result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    operations = _datos_sqlite.load(DATA / "operaciones-estudio.json")
    eccentric = next(op for op in operations["operaciones"] if op["id"] == "CIG-02M")
    eccentric["auxiliares_s"] = auxiliares_desarrollados_s
    eccentric["limite"] = "Estimación académica por eventos, sin solape supuesto ni acabado Ø60,0; no es ciclo medido ni capacidad de máquina."
    desarrollo = eccentric["desarrollo_estudio_CIG_02M"]
    desarrollo["residencia_premecanizado_D60_6_s_pieza"] = t_residencia_reserva_s
    desarrollo["residencia_con_acabado_D60_0_s_pieza"] = t_residencia_con_acabado_s
    propuesta = operations["propuesta_geometrica_area_A"]
    propuesta["alcance"] = "CIG-01/CIG-02A/CIG-02M; estados H0–H4 en reserva-local, SDJCR 1212K 07-S + DCMT 07 02 04-PM 4335 hasta Ø60,6 mm; 08-PM y acabado Ø60,0 son alternativa excluida. Equilibrio B, contrapesado D, envolvente E y tiempos F calculados."
    propuesta["intervencion"] = "Premecanizado por nueve capas con DCMT 07 02 04-PM en estación indexable M-R1 hasta Ø60,6 mm; acabado con 08-PM y Ø60,0 solo como alternativa excluida. Reserva local en cono del quinto apoyo incorporada para CIG-02E."
    _datos_sqlite.save(DATA / "operaciones-estudio.json", operations, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(
        "Estudio A-F actualizado; presupuesto hipotético en comprobacion-montaje-excentrico.json: "
        f"n=240 rpm, residencia premecanizado CIG-02M = {t_residencia_reserva_s:.3f} s "
        f"(con acabado R0,8 = {t_residencia_con_acabado_s:.3f} s)."
    )


if __name__ == "__main__":
    main()
