"""Equilibrio unilateral de los seis contactos nominales comprobados en Fusion.

Modelo rígido: calcula fuerzas y presión; no simula flexibilidad del CAD.
Los extremos por contacto pueden corresponder a cargas distintas.
"""

import itertools
import math

import numpy as np

COSTADO_Y_MM = 90.0  # Cara en bruto de los costados, donde apoyan topes y empujes.


def wrench(p, force, origin):
    """Combina una fuerza y su momento respecto del origen en seis componentes."""
    return np.r_[force, np.cross(np.array(p) - origin, force)]


def separating_translations(normals):
    """Traslaciones que abren o deslizan todos los contactos guardados.

    Una normal exterior apunta hacia el apoyo. La velocidad v penetra si
    v·n > 0. Si existe v distinta de cero con v·n <= 0 en todos los apoyos,
    esos apoyos no inmovilizan la traslación.
    """
    normals = np.asarray(normals, dtype=float)
    candidates = []
    for axis in range(3):
        for sign in (1.0, -1.0):
            vector = np.zeros(3)
            vector[axis] = sign
            candidates.append(vector)
    for normal in normals:
        candidates.append(-normal)
    for index, first in enumerate(normals):
        for second in normals[index + 1 :]:
            direction = np.cross(first, second)
            magnitude = np.linalg.norm(direction)
            if magnitude > 1e-12:
                candidates.extend((direction / magnitude, -direction / magnitude))
    found = []
    for vector in candidates:
        magnitude = np.linalg.norm(vector)
        if magnitude < 1e-12:
            continue
        vector = vector / magnitude
        if np.all(normals @ vector <= 1e-8) and not any(
            np.dot(vector, previous) > 0.999 for previous in found
        ):
            found.append(vector)
    return found


def translation_closure(setups, extra_key):
    """Comprueba si los contactos permiten traslaciones que los separen."""
    rows = []
    for setup in setups:
        normals = [contact["normal_exterior"] for contact in setup["contactos"]]
        normals.extend(
            contact["normal_exterior"] for contact in setup.get(extra_key, [])
        )
        motions = separating_translations(normals)
        rows.append(
            {
                "montaje": setup["montaje"],
                "apoyos_considerados": len(normals),
                "cierre_de_traslacion": not motions,
                "traslaciones_que_se_separan": [motion.tolist() for motion in motions],
            }
        )
    return rows


def system(contacts, clamps):
    """Resuelve el sistema de reacciones de contacto bajo la precarga definida."""
    origin = np.mean([c["punto_mm"] for c in contacts], axis=0)
    matrix = np.column_stack(
        [
            wrench(c["punto_mm"], -np.array(c["normal_exterior"]), origin)
            for c in contacts
        ]
    )
    scaled = matrix.copy()
    scaled[3:] /= 500
    assert np.linalg.matrix_rank(scaled) == 6
    inverse = np.linalg.inv(matrix)
    external = sum((wrench(p, f, origin) for p, f in clamps), start=np.zeros(6))
    baseline = -inverse @ external
    assert np.min(baseline) > 0
    return origin, inverse, baseline, float(np.linalg.cond(scaled))


def con_bridas_reales(setup, util):
    """Contactos y aprietes de un montaje, con sus bridas donde caben en la pieza.

    Los montajes sin posiciones definidas conservan las bridas ideales sobre los
    apoyos. En los demás se quita el apriete primario opuesto, que cae en la cara
    que se mecaniza. Con laterales propios, los topes quedan siempre en -Y y los
    empujes enfrente, a la misma altura.
    """
    reales = util["bridas_reales"].get(setup["montaje"])
    if reales is None:
        return setup
    normal = -np.array(setup["contactos"][0]["normal_exterior"], dtype=float)
    bridas_n = reales.get("bridas_N", util["bridas_N"])
    bridas = [
        {
            "punto_mm": punto,
            "normal_exterior": normal.tolist(),
            "tipo": "brida",
            "fuerza_N": fuerza,
        }
        for punto, fuerza in zip(reales["puntos_mm"], bridas_n, strict=True)
    ]
    contactos = setup["contactos"]
    resto = [
        c for c in setup["contrapuntos_apriete"] if c["tipo"] != "opuesto_primario"
    ]
    if lados := reales.get("laterales"):

        def en_lado(signo, **extra):
            return [
                {
                    "punto_mm": [x, signo * COSTADO_Y_MM, lados["z_mm"]],
                    "normal_exterior": [0, signo, 0],
                    **extra,
                }
                for x in lados["x_mm"]
            ]

        contactos = contactos[:3] + en_lado(-1) + contactos[5:]
        resto = [c for c in resto if c["tipo"] != "lateral"] + en_lado(
            1, tipo="lateral", fuerza_N=lados["fuerza_N"]
        )
    if axial := reales.get("axial_N"):
        resto = [{**c, "fuerza_N": axial} if c["tipo"] == "axial" else c for c in resto]
    return {
        **setup,
        "contactos": contactos,
        "contrapuntos_apriete": resto + bridas,
        "bridas_reales": reales,
    }


def flexion_marco(util, fases):
    """Tensión y flecha de los largueros del marco superior, biapoyados.

    Cada larguero recibe las bridas verticales de su lado y, en horizontal, la mayor
    reacción de los topes o el empuje. Se suman los máximos de ambos planos en la
    sección con el taladro del cilindro y en la aligerada, sin el empotramiento de
    los testeros ni concentración de tensión.
    """
    m = util["marco_superior"]
    x0, x1 = (sum(placa) / 2 for placa in m["placas_extremo_x_mm"])
    luz, b, h = x1 - x0, m["larguero_ancho_mm"], m["larguero_alto_mm"]
    hueco, vent = m["taladro_cilindro_diametro_mm"], m["ventana_ancho_mm"]
    dy = m["eje_y_mm"] - m["taladro_cilindro_y_mm"]
    area = h * (b - hueco)
    e = h * hueco * dy / area  # Desplazamiento del eje neutro por el taladro.
    i_z = h * b**3 / 12 - h * hueco**3 / 12 - h * hueco * dy**2 - area * e**2
    secciones = (  # Módulos resistentes en vertical y en horizontal.
        ((b - hueco) * h**2 / 6, i_z / (b / 2 + e)),
        ((b - vent) * h**2 / 6, h * (b**3 - vent**3) / (6 * b)),
    )

    def viga(cargas, inercia):
        xs = np.linspace(0, luz, 1321)
        momento = sum(
            f * np.where(xs < a, xs * (luz - a), a * (luz - xs)) / luz
            for a, f in cargas
        )
        flecha = sum(
            f
            * np.where(
                xs < a,
                (luz - a) * xs * (luz**2 - (luz - a) ** 2 - xs**2),
                a * (luz - xs) * (luz**2 - a**2 - (luz - xs) ** 2),
            )
            / (6 * luz * m["E_MPa"] * inercia)
            for a, f in cargas
        )
        return float(max(momento)), float(max(flecha))

    filas = []
    for fase in fases:
        reales = util["bridas_reales"].get(fase["montaje"], {})
        lados = reales.get("laterales")
        if not lados or reales.get("relevo_sobre_apoyos"):
            continue
        for signo in (-1, 1):
            topes = max(fase["reacciones_max_N"][3:5]) if signo < 0 else 0
            mv, fv = viga(
                [
                    (p[0] - x0, n)
                    for p, n in zip(reales["puntos_mm"], util["bridas_N"], strict=True)
                    if p[1] * signo > 0
                ],
                (b - vent) * h**3 / 12,
            )
            mh, fh = viga(
                [(x - x0, max(topes, lados["fuerza_N"])) for x in lados["x_mm"]],
                h * (b**3 - vent**3) / 12,
            )
            filas.append(
                {
                    "montaje": fase["montaje"],
                    "larguero": "topes" if signo < 0 else "empujes",
                    "tension_MPa": max(mv / wv + mh / wh for wv, wh in secciones),
                    "flecha_vertical_mm": fv,
                    "flecha_horizontal_mm": fh,
                }
            )
    return filas


def tension_raiz(fuerza_n, seccion):
    """Von Mises nominal en la raíz del saliente donde aprieta una brida.

    Voladizo rectangular con el ancho resistente, sin concentración de tensión.
    """
    ancho, espesor = seccion["ancho_mm"], seccion["espesor_mm"]
    flexion = 6 * fuerza_n * seccion["brazo_mm"] / (ancho * espesor**2)
    return math.hypot(flexion, math.sqrt(3) * fuerza_n / (ancho * espesor))


def comprobar_piezas_util(d, fases):
    """Comprueba bisagras, bulones, tornillos, placas, bases, palancas y cilindros."""
    p = d["piezas_util"]
    m = d["marco_superior"]
    cierres = next(f for f in fases if f["montaje"] == "CUL cierres")
    f_baja = max(d["bridas_reales"]["CUL cierres"].get("bridas_N", d["bridas_N"]))
    f_mont = max(cierres["reacciones_max_N"][3:5])
    r_apoyo_max = max(
        max(cierres["reacciones_max_N"][:3]),
        max(cierres.get("relevo", {}).get("reacciones_N", [0])[:3]),
    )
    e_acero = m["E_MPa"]
    lim_s355 = m["limite_elastico_MPa"] / 2

    # 1. Bisagras y bulones de bridas bajas (Ø12, reacción de fulcro con relación de palanca)
    #    y montantes abatibles (Ø16, EC3 doble cortadura (b+2a)/8 y cota puntual (b+a)/4).
    b_baja = p["bisagra_brida_baja"]
    f_pin12 = f_baja * (1.0 + b_baja["relacion_palanca_max"])
    a_pin12 = math.pi * b_baja["bulon_diametro_mm"] ** 2 / 4
    w_pin12 = math.pi * b_baja["bulon_diametro_mm"] ** 3 / 32
    tau_pin12 = f_pin12 / (2 * a_pin12)
    m_pin12_ec3 = f_pin12 * (b_baja["luz_horquilla_mm"] + 2 * b_baja["orejeta_espesor_mm"]) / 8
    m_pin12_conc = f_pin12 * (b_baja["luz_horquilla_mm"] + b_baja["orejeta_espesor_mm"]) / 4
    sig_pin12_ec3 = m_pin12_ec3 / w_pin12
    sig_pin12_conc = m_pin12_conc / w_pin12
    vm_pin12_ec3 = math.hypot(sig_pin12_ec3, math.sqrt(3) * tau_pin12)
    vm_pin12_conc = math.hypot(sig_pin12_conc, math.sqrt(3) * tau_pin12)
    aplast12 = f_pin12 / (2 * b_baja["orejeta_espesor_mm"] * b_baja["bulon_diametro_mm"])

    b_mont = p["bisagra_montante"]
    brazo_mont = d["bridas_reales"]["CUL cierres"]["laterales"]["z_mm"] - d["montante_abatible"]["z_eje_mm"]
    m_mont = f_mont * brazo_mont
    f_tope_bloq = m_mont / b_mont["brazo_tope_bloqueo_mm"]
    f_pin16 = f_tope_bloq + f_mont
    a_pin16 = math.pi * b_mont["bulon_diametro_mm"] ** 2 / 4
    w_pin16 = math.pi * b_mont["bulon_diametro_mm"] ** 3 / 32
    tau_pin16 = f_pin16 / (2 * a_pin16)
    m_pin16_ec3 = f_pin16 * (b_mont["luz_horquilla_mm"] + 2 * b_mont["orejeta_espesor_mm"]) / 8
    m_pin16_conc = f_pin16 * (b_mont["luz_horquilla_mm"] + b_mont["orejeta_espesor_mm"]) / 4
    sig_pin16_ec3 = m_pin16_ec3 / w_pin16
    sig_pin16_conc = m_pin16_conc / w_pin16
    vm_pin16_ec3 = math.hypot(sig_pin16_ec3, math.sqrt(3) * tau_pin16)
    vm_pin16_conc = math.hypot(sig_pin16_conc, math.sqrt(3) * tau_pin16)
    aplast16 = f_pin16 / (2 * b_mont["orejeta_espesor_mm"] * b_mont["bulon_diametro_mm"])
    aplast_tope = f_tope_bloq / (
        b_mont["tope_bloqueo_ancho_mm"] * b_mont["tope_bloqueo_altura_contacto_mm"]
    )

    # 2. Fijaciones del marco superior (4 x M10 cl. 10.9 como referencia resistente).
    #    Equilibrio estático de las 3 bridas verticales sobre las 4 esquinas (X_placas, ±eje_y)
    #    más la componente normal de corte FS=2 aplicada en la esquina más cargada.
    tm = p["tornillos_marco"]
    x_izq = sum(m["placas_extremo_x_mm"][0]) / 2.0
    x_der = sum(m["placas_extremo_x_mm"][1]) / 2.0
    lx_marco = x_der - x_izq
    xc_marco = (x_izq + x_der) / 2.0
    ly_marco = 2.0 * m["eje_y_mm"]
    bridas_marco = list(zip(d["apoyos_xy_mm"], d["bridas_N"], strict=True))
    f_marco_v = sum(f for _, f in bridas_marco)
    mx_marco = sum(f * y for (_, y), f in bridas_marco)
    my_marco = sum(f * (x - xc_marco) for (x, _), f in bridas_marco)
    reacciones_esquinas = [
        f_marco_v / 4.0 + sx * my_marco / (2.0 * lx_marco) + sy * mx_marco / (2.0 * ly_marco)
        for sx in (-1.0, 1.0)
        for sy in (-1.0, 1.0)
    ]
    f_corte_up = d["FS_cargas"] * d["corte_normal_N"]
    f_ext_tm = max(reacciones_esquinas) + f_corte_up
    phi_vdi = tm["factor_carga_vdi2230"]
    f_total_tm = tm["precarga_recomendada_N"] + phi_vdi * f_ext_tm
    f_residual_junta = tm["precarga_recomendada_N"] - (1.0 - phi_vdi) * f_ext_tm
    sig_tm_ext = f_ext_tm / tm["area_resistente_mm2"]
    sig_tm_total = f_total_tm / tm["area_resistente_mm2"]

    # 3. Placas de extremo (equilibrio real en X e Y entre las dos placas y 4 x M10 en Y=±65 mm).
    pe = p["placas_extremo"]
    f_placa_izq = sum(f * (x_der - x) / lx_marco for (x, _), f in bridas_marco)
    f_placa_der = f_marco_v - f_placa_izq
    f_placa_v = max(f_placa_izq, f_placa_der)
    mx_placa_izq = sum(f * y * (x_der - x) / lx_marco for (x, y), f in bridas_marco)
    mx_placa_der = mx_marco - mx_placa_izq
    m_placa_x = max(abs(mx_placa_izq), abs(mx_placa_der))
    lados_marco = d["bridas_reales"]["CUL primer lateral +Y"]["laterales"]
    f_lat_marco = lados_marco["fuerza_N"]
    f_lat_izq = sum(f_lat_marco * (x_der - x) / lx_marco for x in lados_marco["x_mm"])
    f_lat_der = 2 * f_lat_marco - f_lat_izq
    f_lat_placa = max(f_lat_izq, f_lat_der)
    sig_col = f_placa_v / (2 * pe["columna_espesor_mm"] * pe["columna_ancho_mm"]) + (
        f_lat_placa * pe["altura_mm"]
    ) / (2 * pe["columna_ancho_mm"] * pe["columna_espesor_mm"] ** 2 / 6)
    f_bolt_pe = f_placa_v / pe["tornillos_base_cantidad"] + m_placa_x / (
        pe["tornillos_base_cantidad"] * pe["tornillos_base_brazo_y_mm"]
    )
    sig_bolt_pe = f_bolt_pe / pe["tornillos_base_area_mm2"]

    # 4. Bases de apoyos A (zapata Ø12, cono Ø60->Ø28, 4 x M6 cl. 10.9).
    ba = p["bases_apoyos"]
    a_zap = math.pi * ba["zapata_diametro_mm"] ** 2 / 4
    i_zap = math.pi * ba["zapata_diametro_mm"] ** 4 / 64
    p_euler_zap = math.pi**2 * e_acero * i_zap / (2 * ba["zapata_altura_mm"]) ** 2
    f_bolt_ba = (d["friccion"] * r_apoyo_max * ba["altura_total_mm"]) / (
        2 * ba["tornillos_separacion_mm"]
    )
    sig_bolt_ba = f_bolt_ba / ba["tornillos_base_area_mm2"]

    # 5. Palancas laterales del marco (contacto Z=76,75, eje Z=94,5 Ø10, cilindro Z=110).
    pal = p["palancas_laterales"]
    b_cont = pal["z_eje_mm"] - lados_marco["z_mm"]
    b_cil = pal["z_cilindro_mm"] - pal["z_eje_mm"]
    f_cil_pal = f_lat_marco * b_cont / b_cil
    f_eje_pal = f_lat_marco + f_cil_pal
    tau_eje_pal = f_eje_pal / (2 * math.pi * pal["eje_diametro_mm"] ** 2 / 4)
    sig_brazo_pal = (f_lat_marco * b_cont) / (pal["ancho_mm"] * pal["espesor_brazo_mm"] ** 2 / 6)
    sig_pie_pal = f_lat_marco / (pal["ancho_mm"] * pal["espesor_pie_mm"]) + (
        d["friccion"] * f_lat_marco * pal["alcance_y_mm"]
    ) / (pal["ancho_mm"] * pal["espesor_pie_mm"] ** 2 / 6)

    # 6. Cilindros comerciales (presiones de trabajo para las fuerzas requeridas).
    cil_marco_v_bar = max(d["bridas_N"]) / p["cilindros"]["marco_vertical"]["fuerza_100bar_N"] * 100
    cil_marco_l_bar = f_cil_pal / p["cilindros"]["marco_lateral"]["fuerza_100bar_N"] * 100
    cil_baja_bar = f_baja / p["cilindros"]["brida_baja"]["fuerza_250bar_N"] * 250
    cil_emp_bar = (
        d["bridas_reales"]["CUL cierres"]["laterales"]["fuerza_N"]
        / p["cilindros"]["empujador_cierres"]["fuerza_500bar_N"]
        * 500
    )

    lim_pin12 = b_baja["Rp02_bulon_MPa"] / 2
    lim_pin16 = b_mont["Rp02_bulon_MPa"] / 2
    assert vm_pin12_ec3 <= lim_pin12
    assert aplast12 <= lim_s355
    assert vm_pin16_ec3 <= lim_pin16
    assert vm_pin16_conc <= lim_pin16
    assert aplast16 <= lim_s355
    assert aplast_tope <= lim_s355
    assert sig_tm_ext <= tm["Rp02_MPa"] / 2
    assert sig_tm_total <= 0.9 * tm["Rp02_MPa"]
    assert f_residual_junta > 0
    assert sig_col <= lim_s355
    assert sig_bolt_pe <= pe["tornillos_base_Rp02_MPa"] / 2
    assert r_apoyo_max / a_zap <= ba["Rp02_zapata_MPa"] / 2
    assert p_euler_zap > 10 * r_apoyo_max
    assert sig_bolt_ba <= ba["tornillos_base_Rp02_MPa"] / 2
    assert tau_eje_pal <= pal["Rp02_eje_MPa"] / (2 * math.sqrt(3))
    assert max(sig_brazo_pal, sig_pie_pal) <= lim_s355
    assert cil_marco_v_bar <= p["cilindros"]["marco_vertical"]["presion_max_bar"]
    assert cil_marco_l_bar <= p["cilindros"]["marco_lateral"]["presion_max_bar"]
    assert cil_baja_bar <= p["cilindros"]["brida_baja"]["presion_max_bar"]
    assert cil_emp_bar <= p["cilindros"]["empujador_cierres"]["presion_max_bar"]

    return {
        "bisagra_brida_baja": {
            "carga_brida_N": f_baja,
            "reaccion_fulcro_bulon_N": round(f_pin12, 1),
            "tau_bulon_MPa": round(tau_pin12, 2),
            "sigma_flexion_ec3_MPa": round(sig_pin12_ec3, 2),
            "von_mises_ec3_MPa": round(vm_pin12_ec3, 2),
            "von_mises_carga_puntual_L4_MPa": round(vm_pin12_conc, 2),
            "aplastamiento_orejeta_MPa": round(aplast12, 2),
            "cumple_ec3_repartido": bool(vm_pin12_ec3 <= lim_pin12 and aplast12 <= lim_s355),
            "cumple_carga_puntual_L4": bool(vm_pin12_conc <= lim_pin12),
            "pendiente_oferta": "Si no se usa Roemheld B1.827 autocontenido, el cubo de la brida debe repartir la carga en la luz de 42 mm (EC3) o subir el bulón a Ø14 mm para cubrir la cota puntual L/4.",
        },
        "bisagra_montante_abatible": {
            "carga_reaccion_max_N": round(f_mont, 1),
            "brazo_mm": round(brazo_mont, 1),
            "reaccion_tope_bloqueo_N": round(f_tope_bloq, 1),
            "aplastamiento_tope_bloqueo_MPa": round(aplast_tope, 2),
            "reaccion_bulon_N": round(f_pin16, 1),
            "tau_bulon_MPa": round(tau_pin16, 2),
            "sigma_flexion_ec3_MPa": round(sig_pin16_ec3, 2),
            "von_mises_ec3_MPa": round(vm_pin16_ec3, 2),
            "von_mises_carga_puntual_L4_MPa": round(vm_pin16_conc, 2),
            "aplastamiento_orejeta_MPa": round(aplast16, 2),
            "Rp02_bulon_requerido_MPa": b_mont["Rp02_bulon_MPa"],
            "cumple_nominal_verificado": bool(
                vm_pin16_ec3 <= lim_pin16 and vm_pin16_conc <= lim_pin16 and aplast16 <= lim_s355 and aplast_tope <= lim_s355
            ),
            "pendiente_oferta": "Soldadura/fijación constructiva del tope fijo y fatiga del bulón.",
        },
        "tornillos_marco": {
            "reaccion_esquina_precarga_max_N": round(max(reacciones_esquinas), 1),
            "traccion_ext_max_N": round(f_ext_tm, 1),
            "sigma_ext_MPa": round(sig_tm_ext, 2),
            "fuerza_total_vdi2230_N": round(f_total_tm, 1),
            "sigma_total_vdi2230_MPa": round(sig_tm_total, 2),
            "fuerza_residual_junta_N": round(f_residual_junta, 1),
            "cumple_referencia_4xM10": bool(
                sig_tm_ext <= tm["Rp02_MPa"] / 2 and sig_tm_total <= 0.9 * tm["Rp02_MPa"] and f_residual_junta > 0
            ),
            "alternativa_cierre_rapido": tm["alternativa_cierre_rapido"],
        },
        "placas_extremo": {
            "carga_vertical_placa_max_N": round(f_placa_v, 1),
            "momento_mx_placa_max_Nmm": round(m_placa_x, 1),
            "carga_lateral_placa_max_N": round(f_lat_placa, 1),
            "sigma_columna_MPa": round(sig_col, 2),
            "traccion_max_tornillo_base_N": round(f_bolt_pe, 1),
            "sigma_tornillo_base_MPa": round(sig_bolt_pe, 2),
            "cumple_nominal_verificado": bool(sig_col <= lim_s355 and sig_bolt_pe <= pe["tornillos_base_Rp02_MPa"] / 2),
            "pendiente_oferta": "Comprobación a cortante/aplastamiento de los 2 pasadores Ø8 y plano de mecanizado.",
        },
        "bases_apoyos_A": {
            "reaccion_max_N": round(r_apoyo_max, 1),
            "sigma_compresion_zapata_MPa": round(r_apoyo_max / a_zap, 2),
            "FS_pandeo_Euler_zapata": round(p_euler_zap / r_apoyo_max, 1),
            "traccion_max_tornillo_base_N": round(f_bolt_ba, 1),
            "sigma_tornillo_base_M6_MPa": round(sig_bolt_ba, 2),
            "cumple_nominal_verificado": bool(
                r_apoyo_max / a_zap <= ba["Rp02_zapata_MPa"] / 2
                and p_euler_zap > 10 * r_apoyo_max
                and sig_bolt_ba <= ba["tornillos_base_Rp02_MPa"] / 2
            ),
        },
        "palancas_laterales": {
            "brazo_contacto_mm": round(b_cont, 2),
            "brazo_cilindro_mm": round(b_cil, 2),
            "fuerza_cilindro_N": round(f_cil_pal, 1),
            "reaccion_eje_N": round(f_eje_pal, 1),
            "tau_eje_MPa": round(tau_eje_pal, 2),
            "sigma_brazo_MPa": round(sig_brazo_pal, 2),
            "sigma_pie_con_friccion_MPa": round(sig_pie_pal, 2),
            "cumple_nominal_verificado": bool(
                tau_eje_pal <= pal["Rp02_eje_MPa"] / (2 * math.sqrt(3))
                and max(sig_brazo_pal, sig_pie_pal) <= lim_s355
            ),
        },
        "cilindros_comerciales": {
            "marco_vertical_bar": round(cil_marco_v_bar, 1),
            "marco_lateral_bar": round(cil_marco_l_bar, 1),
            "brida_baja_bar": round(cil_baja_bar, 1),
            "empujador_cierres_bar": round(cil_emp_bar, 1),
            "referencias": p["cilindros"],
            "cumple_presiones_nominales": bool(
                cil_marco_v_bar <= p["cilindros"]["marco_vertical"]["presion_max_bar"]
                and cil_marco_l_bar <= p["cilindros"]["marco_lateral"]["presion_max_bar"]
                and cil_baja_bar <= p["cilindros"]["brida_baja"]["presion_max_bar"]
                and cil_emp_bar <= p["cilindros"]["empujador_cierres"]["presion_max_bar"]
            ),
            "pendiente_oferta": "Pérdidas de carga, muelles de retorno, regulación independiente de circuitos y adaptación de collarín Ø29 mm en 1430101.",
        },
        "mangueras_y_acoplamiento": p["mangueras_y_acoplamiento"],
        "limite": "Comprobaciones nominales de equilibrio y resistencia sin concentraciones de tensión ni fatiga; cilindros, racores, pasadores Ø8, cierres rápidos del marco y recorrido flexible quedan pendientes de oferta constructiva.",
    }


def comprobar_relevo_bridas(d, tiempos_ruta, flota_cul_a):
    """Suma el desglose elemental por fase (relevo, carga y descarga) y límite estático de CUL-A."""
    r = d["relevo_bridas"]
    relevo_rapido = sum(r["pasos_relevo_s"].values())
    relevo_m10 = (
        relevo_rapido
        - r["pasos_relevo_s"]["fijar_4_puntos_marco_rapido"]
        + r["alternativa_4xM10_s"]["apretar_4_tornillos"]
    )
    carga_s = sum(r["pasos_carga_inicial_s"].values())
    descarga_rapida = sum(r["pasos_descarga_inversa_s"].values())
    descarga_m10 = (
        descarga_rapida
        - r["pasos_descarga_inversa_s"]["soltar_4_puntos_marco_rapido"]
        + r["alternativa_4xM10_s"]["aflojar_4_tornillos"]
    )
    manip_rapida = carga_s + descarga_rapida
    manip_m10 = carga_s + descarga_m10
    pres_manip = r["presupuesto_carga_s"] + r["presupuesto_descarga_s"]

    ops_a = [op for op in tiempos_ruta["operaciones"] if op["caso"] == "CUL-A"]
    residencia_a = sum(op["residencia_s_pieza"] for op in ops_a)
    prep_amort = ops_a[0]["preparacion_amortizada_s_pieza"]
    relevo_base = next(
        op["auxiliares_s"]["relevo_bridas"]
        for op in ops_a
        if "relevo_bridas" in op["auxiliares_s"]
    )
    n_centros = flota_cul_a["centros_cul_a"]
    takt = flota_cul_a["horas_anuales"] * 3600.0 / flota_cul_a["entradas_brutas_anuales"]
    limites_estaticos = {}
    for at in r["disponibilidades_estaticas"]:
        cap = n_centros * takt * at
        margen = cap - (residencia_a + prep_amort)
        limites_estaticos[f"A_T_{at:.3f}"] = {
            "capacidad_s_pieza": round(cap, 2),
            "margen_extra_s_pieza": round(margen, 2),
            "relevo_maximo_s": round(relevo_base + margen, 2),
        }
    return {
        "relevo_intermedio_s": {
            "fijacion_rapida": round(relevo_rapido, 1),
            "tornillos_4xM10": round(relevo_m10, 1),
            "presupuesto_s": r["presupuesto_relevo_s"],
            "cumple_fijacion_rapida": bool(relevo_rapido <= r["presupuesto_relevo_s"]),
            "cumple_4xM10": bool(relevo_m10 <= r["presupuesto_relevo_s"]),
        },
        "carga_inicial_s": {
            "total_s": round(carga_s, 1),
            "presupuesto_s": r["presupuesto_carga_s"],
            "cumple": bool(carga_s <= r["presupuesto_carga_s"]),
        },
        "descarga_inversa_s": {
            "fijacion_rapida": round(descarga_rapida, 1),
            "tornillos_4xM10": round(descarga_m10, 1),
            "presupuesto_s": r["presupuesto_descarga_s"],
            "cumple_fijacion_rapida": bool(descarga_rapida <= r["presupuesto_descarga_s"]),
            "cumple_4xM10": bool(descarga_m10 <= r["presupuesto_descarga_s"]),
        },
        "manipulacion_total_s": {
            "fijacion_rapida": round(manip_rapida, 1),
            "tornillos_4xM10": round(manip_m10, 1),
            "presupuesto_s": pres_manip,
            "cumple_fijacion_rapida": bool(manip_rapida <= pres_manip),
            "cumple_4xM10": bool(manip_m10 <= pres_manip),
        },
        "cul_a_estatico": {
            "centros": n_centros,
            "takt_s_pieza": round(takt, 4),
            "residencia_base_s": round(residencia_a, 3),
            "preparacion_amortizada_s": prep_amort,
            "por_disponibilidad": limites_estaticos,
        },
        "limite": (
            "Desglose elemental de estudio sin cronometraje de taller. Con 4xM10 el relevo "
            "intermedio cabe en 90 s, pero la descarga inversa supera los 45 s; sostener 45+45 s "
            "exige amarres rápidos de alta capacidad (>= 10 kN/esquina) pendientes de oferta y "
            "actualización CAD. Este cálculo verifica solo capacidad estática de los 19 centros "
            "CUL-A; la sensibilidad de la plantilla manual se evalúa en simulación."
        ),
    }


def head_fixture(data, fusion, tiempos_ruta=None, flota_cul_a=None):
    """Evalúa el equilibrio rígido y los límites de los amarres de culata."""
    d = data["culata_util"]
    results = []
    area = math.pi * d["contacto_diametro_mm"] ** 2 / 4
    setups = [con_bridas_reales(setup, d) for setup in fusion["amarres_culata"]]
    for setup in setups:
        contacts = setup["contactos"]
        reales = setup.get("bridas_reales")
        sobre_apoyos = [
            (c["punto_mm"], np.array(c["normal_exterior"]) * n)
            for c, n in zip(contacts[:3], d["bridas_N"], strict=True)
        ]
        clamps = [] if reales else list(sobre_apoyos)
        opposed = setup["contrapuntos_apriete"]
        if opposed and "tipo" in opposed[0]:
            force_by_type = {
                "lateral": d["apriete_lateral_axial_N"][0],
                "axial": d["apriete_lateral_axial_N"][2],
                "opuesto_primario": d["apriete_opuesto_primario_N"],
            }
            for contact in opposed:
                force = contact.get("fuerza_N") or force_by_type[contact["tipo"]]
                clamps.append(
                    (
                        contact["punto_mm"],
                        -np.array(contact["normal_exterior"]) * force,
                    )
                )
        else:
            for contact, force in zip(
                opposed, d["apriete_lateral_axial_N"], strict=True
            ):
                clamps.append(
                    (
                        contact["punto_mm"],
                        -np.array(contact["normal_exterior"]) * force,
                    )
                )
        origin, inv, base, condition = system(contacts, clamps)
        # El desbaste de cierres usa su propia carga, no la común del estudio.
        carga = {**d, **((reales or {}).get("carga") or {})}
        caja = [list(p) for p in d["envolvente_corte_mm"]]
        if "z_mm" in carga:
            caja[0][2], caja[1][2] = carga["z_mm"]
        spans = []
        gain_z_list = []
        span_sin_z = []
        for p in itertools.product(*zip(*caja, strict=True)):
            force_map = np.column_stack([wrench(p, v, origin) for v in np.eye(3)])
            gain = inv @ force_map
            # Fxy en disco; Fz en intervalo; momento libre en bola, independientes.
            sin_z = d["FS_cargas"] * (
                carga["corte_tangencial_N"] * np.linalg.norm(gain[:, :2], axis=1)
                + carga["momento_adicional_Nm"]
                * 1000
                * np.linalg.norm(inv[:, 3:], axis=1)
            )
            gz = d["FS_cargas"] * np.abs(gain[:, 2])
            span_sin_z.append(sin_z)
            gain_z_list.append(gz)
            spans.append(sin_z + gz * carga["corte_normal_N"])
        excursion = np.max(spans, axis=0)
        low, high = base - excursion, base + excursion
        # Cota de fuerza axial (N) que abriría el primer contacto con el resto de cargas fijas.
        limites_z = [
            float((base[i] - s[i]) / gz[i])
            for s, gz in zip(span_sin_z, gain_z_list, strict=True)
            for i in range(6)
            if gz[i] > 1e-12
        ]
        fa_despegue = min(limites_z) if limites_z else None
        extra = {}
        if reales and "raiz_mm" in reales:
            bridas_n = reales.get("bridas_N", d["bridas_N"])
            extra["tension_raiz_bridas_MPa"] = [
                tension_raiz(n, s)
                for n, s in zip(bridas_n, reales["raiz_mm"], strict=True)
            ]
            if reales["relevo_sobre_apoyos"]:
                # Las bridas entrantes cierran antes de soltar las salientes.
                relevo = system(contacts, clamps + sobre_apoyos)[2]
                extra["relevo"] = {
                    "reacciones_N": relevo.tolist(),
                    "presion_max_MPa": float(max(relevo) / area),
                }
            if lados := reales.get("laterales"):
                montante = d["montante_abatible"]
                brazo = lados["z_mm"] - montante["z_eje_mm"]
                extra["tension_montante_MPa"] = float(
                    6
                    * max(high[3:5])
                    * brazo
                    / (montante["ancho_mm"] * montante["canto_mm"] ** 2)
                )
        results.append(
            {
                "montaje": setup["montaje"],
                "bridas": "posiciones_reales" if reales else "ideales_sobre_apoyos",
                "rango": 6,
                "condicion_matriz_normalizada": condition,
                "precarga_reacciones_N": base.tolist(),
                "reacciones_min_N": low.tolist(),
                "reacciones_max_N": high.tolist(),
                "sin_perdida_contacto_en_modelo": bool(min(low) > 0),
                "corte_normal_aplicado_N": float(carga["corte_normal_N"]),
                "corte_normal_despegue_FS2_N": round(fa_despegue, 1) if fa_despegue is not None else None,
                "presion_max_MPa": float(max(high) / area),
                **extra,
            }
        )
    marco = flexion_marco(d, results)
    limite_acero = d["marco_superior"]["limite_elastico_MPa"] / 2
    assert max(r["tension_MPa"] for r in marco) <= limite_acero
    assert max(r.get("tension_montante_MPa", 0) for r in results) <= limite_acero
    pmax = max(
        max(r["presion_max_MPa"] for r in results),
        max(r.get("relevo", {}).get("presion_max_MPa", 0.0) for r in results),
    )
    assert all(r["sin_perdida_contacto_en_modelo"] for r in results)
    assert pmax <= d["limite_compresion_elegido_MPa"]
    for r in results:
        assert (
            r.get("relevo", {}).get("presion_max_MPa", 0)
            <= d["limite_compresion_elegido_MPa"]
        )
        assert max(r.get("tension_raiz_bridas_MPa", [0])) <= d["Rp02_objetivo_MPa"]
    piezas = comprobar_piezas_util(d, results) if "piezas_util" in d else None
    relevo = (
        comprobar_relevo_bridas(d, tiempos_ruta, flota_cul_a)
        if "relevo_bridas" in d and tiempos_ruta is not None and flota_cul_a is not None
        else None
    )
    return {
        "modelo": "A=[n;r×n], seis reacciones normales unilaterales. A*R+W_apriete+W_corte=0. Extremos analíticos por contacto sobre disco Fxy, intervalo Fz y bola M; máximo en vértices de la caja de aplicación. Sin peso favorable ni fricción resistente.",
        "fases": results,
        "marco_superior": marco,
        **({"piezas_util": piezas} if piezas is not None else {}),
        **({"relevo_bridas": relevo} if relevo is not None else {}),
        "presion_media_max_apoyo_MPa": pmax,
        "compresion_bajo_limite_elegido": True,
        "resolucion_topes": {
            "capacidad_hipotetica_suficiente": True,
            "reaccion_resultante_por_estacion_cota_N": max(
                max(r["reacciones_max_N"][3:]) for r in results
            ),
            "tipo": "Dos topes laterales y uno longitudinal ya comprobados, con aprietes opuestos; no dos estaciones ficticias en el plano de apoyos.",
        },
        "cierre_de_traslacion": translation_closure(setups, "contrapuntos_apriete"),
        "limite": "Equilibrio rígido de seis reacciones con las precargas supuestas aplicadas en los contrapuntos medidos. Esas normales cierran las tres traslaciones en el modelo unilateral. Las bridas y topes son actuadores ideales, sin anclajes ni elasticidad validados.",
    }
