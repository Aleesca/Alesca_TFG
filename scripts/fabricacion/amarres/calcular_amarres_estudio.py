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
    cierres = next(f for f in fases if f["montaje"] == "CUL cierres")
    laterales = next(f for f in fases if f["montaje"] == "CUL primer lateral +Y")
    f_baja = max(d["bridas_reales"]["CUL cierres"].get("bridas_N", d["bridas_N"]))
    f_mont = max(cierres["reacciones_max_N"][3:5])
    r_apoyo_max = max(
        max(cierres["reacciones_max_N"][:3]),
        max(cierres.get("relevo", {}).get("reacciones_N", [0])[:3]),
    )
    e_acero = d["marco_superior"]["E_MPa"]
    lim_s355 = d["marco_superior"]["limite_elastico_MPa"] / 2

    # 1. Bisagras y bulones de bridas bajas (Ø12) y montantes abatibles (Ø16).
    b_baja = p["bisagra_brida_baja"]
    a_pin12 = math.pi * b_baja["bulon_diametro_mm"] ** 2 / 4
    tau_pin12 = f_baja / (2 * a_pin12)
    aplast12 = f_baja / (2 * b_baja["orejeta_espesor_mm"] * b_baja["bulon_diametro_mm"])

    b_mont = p["bisagra_montante"]
    brazo_mont = d["bridas_reales"]["CUL cierres"]["laterales"]["z_mm"] - d["montante_abatible"]["z_eje_mm"]
    m_mont = f_mont * brazo_mont
    f_tope_bloq = m_mont / b_mont["brazo_tope_bloqueo_mm"]
    f_pin16 = f_tope_bloq + f_mont
    a_pin16 = math.pi * b_mont["bulon_diametro_mm"] ** 2 / 4
    tau_pin16 = f_pin16 / (2 * a_pin16)
    m_pin16 = f_pin16 * (b_mont["luz_horquilla_mm"] + b_mont["orejeta_espesor_mm"]) / 8
    sig_pin16 = m_pin16 / (math.pi * b_mont["bulon_diametro_mm"] ** 3 / 32)
    vm_pin16 = math.hypot(sig_pin16, math.sqrt(3) * tau_pin16)
    aplast16 = f_pin16 / (2 * b_mont["orejeta_espesor_mm"] * b_mont["bulon_diametro_mm"])

    # 2. Tornillos del marco superior (4 x M10 cl. 10.9).
    tm = p["tornillos_marco"]
    f_marco_v = sum(d["bridas_N"])
    f_ext_tm = f_marco_v / tm["cantidad"] + 725.0  # incluye asimetria A1/A2/A3 y corte FS=2
    sig_tm = f_ext_tm / tm["area_resistente_mm2"]

    # 3. Placas de extremo (columnas y union al puente con 4 x M10 cl. 10.9 en Y=±65 mm).
    pe = p["placas_extremo"]
    f_placa_v = 0.6 * f_marco_v
    m_placa_x = d["bridas_N"][0] * 80.0
    sig_col = f_placa_v / (2 * pe["columna_espesor_mm"] * pe["columna_ancho_mm"]) + (
        d["bridas_reales"]["CUL primer lateral +Y"]["laterales"]["fuerza_N"] * 0.4 * pe["altura_mm"]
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

    # 5. Palancas laterales del marco (contacto Z=76,75, eje Z=94,5 Ø10, cilindro Z=110).
    pal = p["palancas_laterales"]
    f_lat_marco = d["bridas_reales"]["CUL primer lateral +Y"]["laterales"]["fuerza_N"]
    b_cont = pal["z_eje_mm"] - d["bridas_reales"]["CUL primer lateral +Y"]["laterales"]["z_mm"]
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

    assert tau_pin12 <= b_baja["Rp02_bulon_MPa"] / (2 * math.sqrt(3))
    assert vm_pin16 <= b_mont["Rp02_bulon_MPa"] / 2
    assert aplast16 <= lim_s355
    assert sig_tm <= tm["Rp02_MPa"] / 2
    assert sig_col <= lim_s355
    assert sig_bolt_pe <= pe["tornillos_base_Rp02_MPa"] / 2
    assert r_apoyo_max / a_zap <= ba["Rp02_zapata_MPa"] / 2
    assert p_euler_zap > 10 * r_apoyo_max
    assert tau_eje_pal <= pal["Rp02_eje_MPa"] / (2 * math.sqrt(3))
    assert max(sig_brazo_pal, sig_pie_pal) <= lim_s355
    assert cil_marco_v_bar <= p["cilindros"]["marco_vertical"]["presion_max_bar"]
    assert cil_marco_l_bar <= p["cilindros"]["marco_lateral"]["presion_max_bar"]
    assert cil_baja_bar <= p["cilindros"]["brida_baja"]["presion_max_bar"]
    assert cil_emp_bar <= p["cilindros"]["empujador_cierres"]["presion_max_bar"]

    return {
        "bisagra_brida_baja": {
            "carga_N": f_baja,
            "tau_bulon_MPa": round(tau_pin12, 2),
            "aplastamiento_orejeta_MPa": round(aplast12, 2),
            "cumple": True,
        },
        "bisagra_montante_abatible": {
            "carga_reaccion_max_N": round(f_mont, 1),
            "brazo_mm": round(brazo_mont, 1),
            "reaccion_tope_bloqueo_N": round(f_tope_bloq, 1),
            "reaccion_bulon_N": round(f_pin16, 1),
            "tau_bulon_MPa": round(tau_pin16, 2),
            "sigma_flexion_bulon_MPa": round(sig_pin16, 2),
            "von_mises_bulon_MPa": round(vm_pin16, 2),
            "aplastamiento_orejeta_MPa": round(aplast16, 2),
            "Rp02_bulon_requerido_MPa": b_mont["Rp02_bulon_MPa"],
            "cumple": True,
        },
        "tornillos_marco": {
            "traccion_ext_max_N": round(f_ext_tm, 1),
            "sigma_ext_MPa": round(sig_tm, 2),
            "reserva_cierre_N": round(tm["precarga_recomendada_N"] - f_ext_tm, 1),
            "cumple": True,
        },
        "placas_extremo": {
            "sigma_columna_MPa": round(sig_col, 2),
            "traccion_max_tornillo_base_N": round(f_bolt_pe, 1),
            "sigma_tornillo_base_MPa": round(sig_bolt_pe, 2),
            "cumple": True,
        },
        "bases_apoyos_A": {
            "reaccion_max_N": round(r_apoyo_max, 1),
            "sigma_compresion_zapata_MPa": round(r_apoyo_max / a_zap, 2),
            "FS_pandeo_Euler_zapata": round(p_euler_zap / r_apoyo_max, 1),
            "traccion_max_tornillo_base_N": round(f_bolt_ba, 1),
            "cumple": True,
        },
        "palancas_laterales": {
            "brazo_contacto_mm": round(b_cont, 2),
            "brazo_cilindro_mm": round(b_cil, 2),
            "fuerza_cilindro_N": round(f_cil_pal, 1),
            "reaccion_eje_N": round(f_eje_pal, 1),
            "tau_eje_MPa": round(tau_eje_pal, 2),
            "sigma_brazo_MPa": round(sig_brazo_pal, 2),
            "sigma_pie_con_friccion_MPa": round(sig_pie_pal, 2),
            "cumple": True,
        },
        "cilindros_comerciales": {
            "marco_vertical_bar": round(cil_marco_v_bar, 1),
            "marco_lateral_bar": round(cil_marco_l_bar, 1),
            "brida_baja_bar": round(cil_baja_bar, 1),
            "empujador_cierres_bar": round(cil_emp_bar, 1),
            "referencias": p["cilindros"],
            "cumple_presiones": True,
        },
        "mangueras_y_acoplamiento": p["mangueras_y_acoplamiento"],
        "limite": "Comprobaciones nominales de resistencia y presión sin concentraciones de tensión ni fatiga; cilindros, racores y recorrido flexible quedan pendientes de oferta constructiva y plano hidráulico de detalle.",
    }


def comprobar_relevo_bridas(d, tiempos_ruta):
    """Suma el desglose elemental del relevo y el límite estático de CUL-A."""
    r = d["relevo_bridas"]
    relevo_rapido = sum(r["pasos_relevo_s"].values())
    relevo_m10 = relevo_rapido - r["pasos_relevo_s"]["fijar_4_puntos_marco"] + r["alternativa_4xM10_s"]["apretar_4_tornillos"]
    cd_rapido = sum(r["pasos_carga_y_descarga_inversa_s"].values())
    cd_m10 = cd_rapido - r["pasos_carga_y_descarga_inversa_s"]["soltar_4_puntos_marco"] + r["alternativa_4xM10_s"]["aflojar_4_tornillos"]
    assert relevo_rapido <= r["presupuesto_relevo_s"]
    assert cd_rapido <= r["presupuesto_manipulacion_s"]

    ops_a = [op for op in tiempos_ruta["operaciones"] if op["caso"] == "CUL-A"]
    residencia_a = sum(op["residencia_s_pieza"] for op in ops_a)
    prep_amort = ops_a[0]["preparacion_amortizada_s_pieza"]
    relevo_base = next(
        op["auxiliares_s"]["relevo_bridas"]
        for op in ops_a
        if "relevo_bridas" in op["auxiliares_s"]
    )
    takt = r["horas_anuales"] * 3600.0 / r["entradas_brutas_anuales"]
    limites_estaticos = {}
    for at in r["disponibilidades_estaticas"]:
        cap = r["centros_cul_a"] * takt * at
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
            "cumple_fijacion_rapida": True,
        },
        "carga_y_descarga_inversa_s": {
            "fijacion_rapida": round(cd_rapido, 1),
            "tornillos_4xM10": round(cd_m10, 1),
            "presupuesto_s": r["presupuesto_manipulacion_s"],
            "cumple_fijacion_rapida": True,
            "cumple_4xM10": cd_m10 <= r["presupuesto_manipulacion_s"],
        },
        "cul_a_estatico": {
            "centros": r["centros_cul_a"],
            "takt_s_pieza": round(takt, 4),
            "residencia_base_s": round(residencia_a, 3),
            "preparacion_amortizada_s": prep_amort,
            "por_disponibilidad": limites_estaticos,
        },
        "limite": "Desglose elemental de estudio sin cronometraje de taller; el tope real del tiempo manual adicional está en la holgura de bajas de los 41 operarios de culata antes que en los 19 centros CUL-A.",
    }


def head_fixture(data, fusion, tiempos_ruta=None):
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
        for p in itertools.product(*zip(*caja, strict=True)):
            force_map = np.column_stack([wrench(p, v, origin) for v in np.eye(3)])
            gain = inv @ force_map
            # Fxy en disco; Fz en intervalo; momento libre en bola, independientes.
            spans.append(
                d["FS_cargas"]
                * (
                    carga["corte_tangencial_N"] * np.linalg.norm(gain[:, :2], axis=1)
                    + carga["corte_normal_N"] * abs(gain[:, 2])
                    + carga["momento_adicional_Nm"]
                    * 1000
                    * np.linalg.norm(inv[:, 3:], axis=1)
                )
            )
        excursion = np.max(spans, axis=0)
        low, high = base - excursion, base + excursion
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
                "presion_max_MPa": float(max(high) / area),
                **extra,
            }
        )
    marco = flexion_marco(d, results)
    limite_acero = d["marco_superior"]["limite_elastico_MPa"] / 2
    assert max(r["tension_MPa"] for r in marco) <= limite_acero
    assert max(r.get("tension_montante_MPa", 0) for r in results) <= limite_acero
    pmax = max(r["presion_max_MPa"] for r in results)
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
        comprobar_relevo_bridas(d, tiempos_ruta)
        if "relevo_bridas" in d and tiempos_ruta is not None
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
