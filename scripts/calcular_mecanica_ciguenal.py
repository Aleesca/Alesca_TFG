"""Cálculos mecánicos conservadores de estudio (sin FEM) para el cigüeñal:
1) Par de corte frente a fricción de amarre (μ N R) usando Sandvik P2.5.Z.HT (kc1=2000, mc=0,25) como hipótesis.
2) Flecha elástica en viga biapoyada Ø64,8 mm (E = 210 GPa típico, no medido en el forjado) en vanos 247, 245 y 492 mm.
3) Envolventes de giro obtenidas del sólido de revolución de la preforma (Ø160 y Ø248 mm).
"""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
ZONAS = ROOT / "data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json"
DEST = ROOT / "data/fabricacion/resultados/mecanica-ciguenal.json"


def cutting_force_sandvik(ap_mm, fn_mm, kappa_deg=95.0, kc1=2000.0, mc=0.25):
    """Estima la fuerza tangencial a partir del espesor de viruta y la sección de corte."""
    h_mm = fn_mm * math.sin(math.radians(kappa_deg))
    kc = kc1 * (h_mm ** (-mc))
    fc_n = kc * ap_mm * fn_mm
    return {"h_mm": round(h_mm, 4), "kc_N_mm2": round(kc, 1), "Fc_N": round(fc_n, 1)}


def beam_deflection_mm(force_n, span_mm, diam_mm=64.8, e_mpa=210_000.0):
    """Estima la flecha central de una viga cilíndrica simplemente apoyada."""
    i_mm4 = math.pi * (diam_mm**4) / 64.0
    delta_mm = force_n * (span_mm**3) / (48.0 * e_mpa * i_mm4)
    return {
        "I_mm4": round(i_mm4, 2),
        "delta_mm": round(delta_mm, 6),
        "delta_um": round(delta_mm * 1000.0, 3),
    }


def main():
    """Publica las estimaciones de fuerza, amarre y flexión de la ruta de cigüeñal."""
    swing = datos.load(ZONAS, pointer="/swing_preform_mm")

    # 1. Par de corte y amarre
    # Desbaste de apoyos principales (Ø69 -> Ø64,8 mm, ap = 2,1 mm, fn = 0,25 mm/rev)
    corte_apoyo = cutting_force_sandvik(ap_mm=2.1, fn_mm=0.25, kappa_deg=95.0)
    r_apoyo_m = 0.0345
    t_apoyo_nm = round(corte_apoyo["Fc_N"] * r_apoyo_m, 2)
    r_amarre_m = 0.0324  # pista Ø64,8 mm (o Ø69 mm en OP-20: r=0,0345 m)
    # Con factor de seguridad SF = 2,0 y N = T_corte * SF / (mu * R_amarre)
    n_req_apoyo_mu015 = round(t_apoyo_nm * 2.0 / (0.15 * r_amarre_m), 1)
    n_req_apoyo_mu025 = round(t_apoyo_nm * 2.0 / (0.25 * r_amarre_m), 1)

    # Muñequillas en eje principal o torno excéntrico (radio máximo de corte respecto eje principal = 44 + 32,5 = 76,5 mm)
    # En fresado exterior de muñequillas (CoroMill / fresa disco Ø400-700, fuerza por filo ap=2,1 mm, fz=0,18 mm, zc=2 dientes en contacto):
    corte_mun_fresa = cutting_force_sandvik(ap_mm=2.1, fn_mm=0.18, kappa_deg=90.0)
    fc_mun_total = corte_mun_fresa["Fc_N"] * 2.0
    r_excentrico_m = 0.0765  # 44 + 32.5 mm peor caso sobre preforma Ø65
    t_mun_excentrico_nm = round(fc_mun_total * r_excentrico_m, 2)
    n_req_mun_mu015 = round(t_mun_excentrico_nm * 2.0 / (0.15 * r_amarre_m), 1)
    n_req_mun_mu025 = round(t_mun_excentrico_nm * 2.0 / (0.25 * r_amarre_m), 1)

    # 2. Flexión elástica de viga biapoyada Ø64,8 mm, E = 210 GPa
    # Fuerza radial conservadora de torneado Fr ~ 0,5 * Fc_apoyo = 750 N; fuerza radial de rectificado CBN ~ 200 N
    f_rad_torno = 750.0
    f_rad_cbn = 200.0
    flexion = {
        "diametro_eje_mm": 64.8,
        "E_MPa_hipotesis": 210_000.0,
        "nota_modelo": "Inercia del Ø64,8 mm y E=210 GPa típico de acero (no medido en el forjado); viga biapoyada en centro de vano.",
        "casos": [
            {
                "vano": "Pista -602 a pista central -355",
                "L_mm": 247.0,
                "operacion": "Torneado (Fr=750 N)",
                **beam_deflection_mm(f_rad_torno, 247.0),
            },
            {
                "vano": "Pista central -355 a pista -110",
                "L_mm": 245.0,
                "operacion": "Torneado (Fr=750 N)",
                **beam_deflection_mm(f_rad_torno, 245.0),
            },
            {
                "vano": "Sin apoyo central (-602 a -110)",
                "L_mm": 492.0,
                "operacion": "Torneado sin luneta (Fr=750 N)",
                **beam_deflection_mm(f_rad_torno, 492.0),
            },
            {
                "vano": "Pista -602 a pista central -355",
                "L_mm": 247.0,
                "operacion": "Rectificado CBN (Fr=200 N)",
                **beam_deflection_mm(f_rad_cbn, 247.0),
            },
        ],
        "comparacion_criterios": {
            "reserva_rectificado_mm": 0.30,
            "redondez_estudio_mm": 0.005,
            "dictamen": "Con apoyo en pista central -355 (vanos 245/247 mm), la flecha bajo 750 N (1,29 um) supone 0,43% de la reserva de rectificado y 25,8% de la banda de redondez; sin luneta central (492 mm) sube a 10,23 um (> 5 um), justificando el orden de pistas de OP-20 y el uso de luneta en OP-30/OP-90.",
        },
    }

    payload = {
        "alcance": "Modelos mecánicos conservadores sin FEM; las cifras de dureza/kc1, mu y E son hipótesis explícitas de estudio.",
        "fuente_zonas_dificiles": ZONAS.relative_to(ROOT).as_posix(),
        "fuente_zonas_dificiles_sha256": datos.digest(ZONAS),
        "hipotesis_fuerza_corte": {
            "referencia_catalogo": "Sandvik P2.5.Z.HT (330 HB nominal de catálogo, kc1=2000 N/mm², mc=0,25); NO representa dureza medida del lote +QT.",
            "factor_seguridad_amarre": 2.0,
            "mu_liso_hipotesis": 0.15,
            "mu_estriado_hipotesis": 0.25,
        },
        "par_y_amarre": {
            "torneado_apoyos_OP20_OP30": {
                **corte_apoyo,
                "ap_mm": 2.1,
                "fn_mm_rev": 0.25,
                "par_corte_Nm": t_apoyo_nm,
                "radio_amarre_m": r_amarre_m,
                "fuerza_normal_min_mu015_N": n_req_apoyo_mu015,
                "fuerza_normal_min_mu025_N": n_req_apoyo_mu025,
            },
            "mecanizado_munequillas_OP40": {
                **corte_mun_fresa,
                "dientes_activos_hipotesis": 2,
                "Fc_total_N": round(fc_mun_total, 1),
                "brazo_excentrico_max_m": r_excentrico_m,
                "par_resuelto_en_eje_principal_Nm": t_mun_excentrico_nm,
                "fuerza_normal_min_mu015_N": n_req_mun_mu015,
                "fuerza_normal_min_mu025_N": n_req_mun_mu025,
                "nota": (
                    f"Con par peor caso de {t_mun_excentrico_nm} N·m respecto al eje principal (brazo 76,5 mm), "
                    f"resistirlo solo por fricción en un apoyo Ø64,8 mm exigiría {n_req_mun_mu025 / 1000:.1f} kN (mu=0,25) a "
                    f"{n_req_mun_mu015 / 1000:.1f} kN (mu=0,15) normales con SF=2,0. Por ello OP-40 no se acredita por fricción pura "
                    "y requiere útil con arrastre positivo en brazo/contrapeso o doble agarre sincronizado en extremos."
                ),
            },
        },
        "flexion_viga": flexion,
        "envolventes_giro_preforma_mm": {
            "eje_principal_diam_mm": swing["main_axis_diam_mm"],
            "eje_munequillas_z_pos44_diam_mm": swing["pin_pos44_diam_mm"],
            "eje_munequillas_z_neg44_diam_mm": swing["pin_neg44_diam_mm"],
            "nota": "Solo sólido de revolución de la preforma; antes de elegir torno o rectificadora debe sumarse el voladizo radial de las garras y el útil.",
        },
    }
    datos.save(DEST, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
