"""Secuencia de estudio: lunetas y zapatas de alma antes de precargar.

Propuesta no adoptada: se compara con las cuotas del estudio. No cambia
4800 N de V, 2500 N axiales ni 2300 N de fase. La precarga de luneta, si
sube de 300 N, es hipótesis. No se presenta como un ensamblaje CAD validado.
"""

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from calcular_rigidez_amarres import (
    crank_clamps,
    cuota,
    hertz_line,
    sampling_contacts,
    x_stations,
)
from mecanica_conjunto_amarres import (
    crank_lands,
    elastic_fixture,
    field_variation,
    fixture_compliance,
    generated_journal_profile,
    point_matrix,
    preload_and_incremental,
    relative_point,
    rotation_matrix,
    scalar_envelope,
    series,
    torsion_path,
    web_drive,
)
from mecanica_secciones_amarres import balanced_disk, flat_punch

OUT = ROOT / "data/definicion-piezas/resultados/revision-amarre-ciguenal.json"
THROW_MM = 44.0
RIGID_K = 1.0e8
SHOE_PRELOAD_N = 2300.0
HASHES = {}


def load(name):
    HASHES[name] = _datos_sqlite.digest(ROOT / name)
    return _datos_sqlite.load(ROOT / name)


def envelope_radius(row, responses, fn, ft, moment, normal):
    """Radius of one scalar row against the study load box."""
    _, change = scalar_envelope(
        np.zeros(1), np.atleast_2d(np.asarray(row) @ responses), fn, ft, moment, normal
    )
    return float(change[0])


def pin_metrics(dy, dz):
    eccentricity = max(dz, math.hypot(THROW_MM + dz, dy) - THROW_MM)
    phase = math.degrees(math.atan2(dy, max(THROW_MM - dz, 1e-9)))
    return eccentricity, phase


def cylinder_residual(
    stations, target, initial, reference, stiffness, fn, ft, moment, normal
):
    """Same axial straightness residual as crank_cases, in millimetres of diameter."""
    axis_points = [
        [x, target["y"], target["z"]]
        for x in np.linspace(
            max(target["x0"], stations[0]["x"]),
            min(target["x1"], stations[-1]["x"]),
            9,
        )
    ]
    xs = np.asarray(axis_points)[:, 0]
    design = np.column_stack((np.ones(len(xs)), xs))
    moving = [
        np.column_stack(
            (
                point_matrix(stations, [point[0], 0.0, 0.0]).T,
                rotation_matrix(stations, point[0]).T,
            )
        )
        for point in axis_points
    ]
    moving_responses = np.linalg.solve(stiffness, np.column_stack(moving))
    residuals = []
    for direction in (1, 2):
        field = np.array(
            [
                relative_point(stations, point, reference)[direction]
                for point in axis_points
            ]
        )
        pre_values = field @ initial
        cut_values = np.array(
            [
                point_matrix(stations, point)[direction]
                @ moving_responses[:, 6 * index : 6 * index + 6]
                for index, point in enumerate(axis_points)
            ]
        )
        pre_values = (
            pre_values - design @ np.linalg.lstsq(design, pre_values, rcond=None)[0]
        )
        cut_values = (
            cut_values - design @ np.linalg.lstsq(design, cut_values, rcond=None)[0]
        )
        residuals.append(
            field_variation(pre_values, cut_values, fn, ft, moment, normal)[0]
        )
    return 2.0 * math.hypot(*residuals)


def contact_stiffness(force, radius, length, modulus, poisson):
    """Operating-point Hertz laws. The 1 N value is the one web_drive stores."""
    equivalent = modulus / (2.0 * (1.0 - poisson**2))
    hertz = hertz_line(force, radius, length, modulus, poisson)
    small = hertz_line(1.0, radius, length, modulus, poisson)
    tangent = (
        math.pi * equivalent * length / (math.log(4.0 * radius / hertz["b_mm"]) - 1.0)
    )
    # Secant from the unloaded geometry, keeping Johnson's reference term.
    k_secant = force / (hertz["delta_mm"] + hertz["incertidumbre_referencia_mm"])
    k_1n = 1.0 / (small["delta_mm"] + small["incertidumbre_referencia_mm"])
    return {
        "hertz": hertz,
        "k_tangente_N_mm": tangent,
        "k_secante_con_referencia_N_mm": k_secant,
        "k_1N_codigo_N_mm": k_1n,
    }


def shoe_model(definition, drive, steel, spec, law):
    """One shoe. law is 'secante', '1N' or 'rigida'. Preload stays 2300 N."""
    geometry = definition["construccion"]["fase_almas_ciguenal"]
    span = drive["intervalo_axial_alma_mm"]
    length = min(spec["longitud_max_mm"], span - 2.0 * spec["margen_min_mm"])
    if length < 8.0:
        raise ValueError(f"Alma demasiado corta para la zapata: luz {span} mm")
    contacts = drive["contactos"]
    lever = min(abs(contact["brazo_torsor_con_signo_mm"]) for contact in contacts)
    cavity = spec["radio_cavidad_mm"]
    radius = 1.0 / (1.0 / 15.0 - 1.0 / cavity)
    extra = 88000.0 / (2.0 * lever)
    max_force = SHOE_PRELOAD_N + extra
    modulus, poisson = steel["E_MPa"], steel["nu"]
    operating = contact_stiffness(SHOE_PRELOAD_N, radius, length, modulus, poisson)
    at_max = hertz_line(max_force, radius, length, modulus, poisson)
    delta_0 = operating["hertz"]["delta_mm"]
    k_increment = (max_force - SHOE_PRELOAD_N) / (at_max["delta_mm"] - delta_0)
    if law == "rigida":
        k_contact = RIGID_K
    elif law == "1N":
        k_contact = operating["k_1N_codigo_N_mm"]
    elif law == "secante":
        k_contact = min(operating["k_secante_con_referencia_N_mm"], k_increment)
    else:
        raise ValueError(law)
    height = geometry["altura_eje_sobre_base_mm"] + contacts[0]["punto_mm"][2]
    if height <= 20.0:
        raise ValueError(f"Altura de montante no positiva: {height}")
    diameter = spec["portazapata_diametro_mm"]
    k_rod = modulus * math.pi * diameter**2 / (4.0 * spec["longitud_elastica_mm"])
    width, depth = spec["montante_X_mm"], spec["montante_Y_mm"]
    inertia = width * depth**3 / 12.0
    k_post = 3.0 * modulus * inertia / height**3
    equivalent = modulus / (2.0 * (1.0 - poisson**2))
    k_foot = (8.0 / 3.0 * equivalent * spec["pie_radio_mm"] ** 3) / height**2
    band_w, band_t, band_s = (
        spec["banda_ancho_mm"],
        spec["banda_espesor_mm"],
        spec["banda_luz_mm"],
    )
    k_base = (modulus * band_w * band_t**3 / band_s) / height**2
    k = RIGID_K if law == "rigida" else series(k_contact, k_rod, k_post, k_foot, k_base)
    return {
        "x_alma_mm": drive["x_alma_mm"],
        "contactos": contacts,
        "brazo_mm": lever,
        "longitud_contacto_mm": length,
        "margen_por_lado_mm": (span - length) / 2.0,
        "intervalo_alma_mm": span,
        "radio_cavidad_mm": cavity,
        "R_estrella_mm": radius,
        "altura_montante_mm": height,
        "k_N_mm": k,
        "k_contacto_N_mm": k_contact,
        "k_portazapata_N_mm": k_rod,
        "k_montante_N_mm": k_post,
        "k_pie_N_mm": k_foot,
        "k_banda_N_mm": k_base,
        "leyes_contacto_N_mm": {
            "secante_2300_con_referencia": operating["k_secante_con_referencia_N_mm"],
            "tangente_2300": operating["k_tangente_N_mm"],
            "secante_1N_codigo": operating["k_1N_codigo_N_mm"],
            "incremento_2300_a_Fmax": k_increment,
        },
        "p0_a_2300_MPa": operating["hertz"]["p0_MPa"],
        "p0_a_Fmax_MPa": at_max["p0_MPa"],
        "Fmax_par_N": max_force,
        "precarga_por_lado_N": SHOE_PRELOAD_N,
        "sigma_rodillo_a_Fmax_MPa": max_force / (math.pi * diameter**2 / 4.0),
        "sigma_montante_a_Fmax_MPa": 6.0 * max_force * height / (width * depth**2),
    }


def lunette_model(steel, radius, length, preload, spec, rigid, law="secante"):
    """Four-pad rest. Z post is compression; Y post is bending. Hertz at `preload`."""
    modulus, poisson = steel["E_MPa"], steel["nu"]
    if length <= 4.0 or preload <= 0:
        raise ValueError("Luneta sin longitud o sin precarga")
    operating = contact_stiffness(preload, radius, length, modulus, poisson)
    if rigid:
        k_contact = RIGID_K
    elif law == "1N":
        k_contact = operating["k_1N_codigo_N_mm"]
    elif law == "secante":
        k_contact = operating["k_secante_con_referencia_N_mm"]
    else:
        raise ValueError(law)
    diameter = spec["portazapata_diametro_mm"]
    k_rod = modulus * math.pi * diameter**2 / (4.0 * spec["longitud_elastica_mm"])
    dx, dy, height = (
        spec["montante_X_mm"],
        spec["montante_Y_mm"],
        spec["montante_altura_mm"],
    )
    area = dx * dy
    k_axial = modulus * area / height
    k_bend = 3.0 * modulus * (dx * dy**3 / 12.0) / height**3
    k_foot = flat_punch(1.0, spec["pie_radio_mm"], modulus, poisson, modulus, poisson)[
        "k_N_mm"
    ]
    band_w, band_t, band_s = (
        spec["banda_ancho_mm"],
        spec["banda_espesor_mm"],
        spec["banda_luz_mm"],
    )
    inertia = band_w * band_t**3 / 12.0
    k_base_z = 48.0 * modulus * inertia / band_s**3
    k_base_y = modulus * band_w * band_t / band_s
    if rigid:
        k_y = k_z = RIGID_K
    else:
        k_z = series(k_contact, k_rod, k_axial, k_foot, k_base_z)
        k_y = series(k_contact, k_rod, k_bend, k_foot, k_base_y)
    return {
        "k_y_N_mm": k_y,
        "k_z_N_mm": k_z,
        "k_contacto_N_mm": k_contact,
        "k_portazapata_N_mm": k_rod,
        "k_poste_axial_N_mm": k_axial,
        "k_poste_flexion_N_mm": k_bend,
        "k_pie_N_mm": k_foot,
        "k_base_z_N_mm": k_base_z,
        "k_base_y_N_mm": k_base_y,
        "longitud_mm": length,
        "radio_munon_mm": radius,
        "p0_MPa": operating["hertz"]["p0_MPa"],
        "delta_secante_mm": operating["hertz"]["delta_mm"],
        "b_mm": operating["hertz"]["b_mm"],
    }


def lunette_length(land, spec):
    length = min(spec["longitud_contacto_mm"], land["longitud_mm"] - 4.0)
    if length < 8.0:
        raise ValueError(
            f"Muñón x={land['x']} demasiado corto para luneta: {land['longitud_mm']} mm"
        )
    return length


def add_locks(stiffness, stations, clamps, steel, definition, skip):
    for clamp in clamps:
        if clamp["tipo"] in skip:
            continue
        normal = np.asarray(clamp["normal_exterior"], dtype=float)
        row = normal @ point_matrix(stations, clamp["punto_mm"])
        spring = fixture_compliance(
            "ciguenal", True, steel, steel, 6.0, normal, definition
        )
        stiffness += spring["k_N_mm"] * np.outer(row, row)
    return stiffness


def shoe_rows(stations, shoe):
    rows = []
    for contact in shoe["contactos"]:
        normal = np.asarray(contact["normal_exterior"], dtype=float)
        rows.append(normal @ point_matrix(stations, contact["punto_mm"]))
    return rows


def evaluate_target(
    stations,
    target,
    active,
    initial,
    incremental,
    reference,
    fn,
    ft,
    moment,
    normal,
    lunettes,
    shoe,
    torsions,
    steel,
    locator_reactions,
    locator_transfer,
    cero_tras_precarga,
    split_generation=False,
):
    point = [target["x"], target["y"], target["z"]]
    relative = relative_point(stations, point, reference)
    pre = relative @ initial
    load = np.column_stack(
        (
            point_matrix(stations, [point[0], 0.0, 0.0]).T,
            rotation_matrix(stations, point[0]).T,
        )
    )
    responses = np.linalg.solve(incremental, load)
    center_bound, _ = scalar_envelope(
        pre, point_matrix(stations, point) @ responses, fn, ft, moment, normal
    )
    dy, dz = float(center_bound[1]), float(center_bound[2])
    pin = abs(target["z"]) > 1.0
    eccentricity, phase = (None, None)
    if pin:
        eccentricity, phase = pin_metrics(dy, dz)
    pre_abs = np.abs(pre)
    pre_ecc, pre_phase = (None, None)
    if pin:
        pre_ecc, pre_phase = pin_metrics(float(pre_abs[1]), float(pre_abs[2]))
    profile = generated_journal_profile(
        stations, target, initial, reference, responses, fn, ft, moment[0]
    )
    if split_generation:
        preload_only = generated_journal_profile(
            stations,
            target,
            initial,
            reference,
            np.zeros_like(responses),
            fn,
            ft,
            moment[0],
        )
        cutting_only = generated_journal_profile(
            stations,
            target,
            np.zeros_like(initial),
            reference,
            responses,
            fn,
            ft,
            moment[0],
        )
    cylinder = cylinder_residual(
        stations, target, initial, reference, incremental, fn, ft, moment, normal
    )
    rests = []
    need = 0.0
    for land, pack, rows in lunettes:
        if land is target or abs(land["x"] - target["x"]) < 1e-6:
            raise RuntimeError("Luneta sobre el muñón que se corta")
        for direction, row, stiffness in rows:
            preload_term = 0.0 if cero_tras_precarga else float(row @ initial)
            change = envelope_radius(stiffness * row, responses, fn, ft, moment, normal)
            reserve = pack["precarga_N"] - abs(stiffness * preload_term) - change
            need = max(need, abs(stiffness * preload_term) + change)
            rests.append(
                {
                    "x": land["x"],
                    "eje": direction,
                    "reserva_N": reserve,
                    "fuerza_min_N": reserve,
                    "fuerza_max_N": pack["precarga_N"]
                    + abs(stiffness * preload_term)
                    + change,
                }
            )
    shoes = []
    if shoe is not None:
        if target["x0"] - 0.5 <= shoe["x_alma_mm"] <= target["x1"] + 0.5:
            raise RuntimeError("Zapata de alma dentro del muñón que se corta")
        for row in shoe_rows(stations, shoe):
            preload_motion = 0.0 if cero_tras_precarga else float(row @ initial)
            compression = SHOE_PRELOAD_N - shoe["k_N_mm"] * preload_motion
            change = envelope_radius(
                shoe["k_N_mm"] * row, responses, fn, ft, moment, normal
            )
            shoes.append(
                {
                    "reserva_N": compression - change,
                    "compresion_precarga_N": compression,
                    "incremento_N": change,
                }
            )
        twist = torsion_path(
            torsions, shoe["x_alma_mm"], target["x"], moment[0], steel, 1
        )
    else:
        twist = None
    reaction_min = None
    if locator_reactions is not None:
        _, reaction_change = scalar_envelope(
            locator_reactions, locator_transfer @ responses, fn, ft, moment, normal
        )
        reaction_min = float(np.min(locator_reactions - reaction_change))
    return {
        "x": target["x"],
        "z": target["z"],
        "radio_mm": target["radio_mm"],
        "longitud_mm": target["longitud_mm"],
        "es_munequilla": pin,
        "ecc_mm": eccentricity,
        "fase_grados": phase,
        "ecc_solo_precarga_mm": pre_ecc,
        "fase_solo_precarga_grados": pre_phase,
        "pre_y_mm": float(pre[1]),
        "pre_z_mm": float(pre[2]),
        "dy_mm": dy,
        "dz_mm": dz,
        "redondez_generada_mm": profile["redondez_generacion_componente_mm"],
        "diametro_generado_mm": profile["diametro_generacion_componente_mm"],
        "redondez_solo_precarga_mm": None
        if not split_generation
        else preload_only["redondez_generacion_componente_mm"],
        "diametro_solo_precarga_mm": None
        if not split_generation
        else preload_only["diametro_generacion_componente_mm"],
        "redondez_solo_corte_mm": None
        if not split_generation
        else cutting_only["redondez_generacion_componente_mm"],
        "diametro_solo_corte_mm": None
        if not split_generation
        else cutting_only["diametro_generacion_componente_mm"],
        "cilindricidad_mm": cylinder,
        "giro_SV_alma_corte_grados": twist,
        "lunetas_x": [land["x"] for land, _, _ in lunettes],
        "reserva_luneta_min_N": min(item["reserva_N"] for item in rests),
        "fuerza_luneta_max_N": max(item["fuerza_max_N"] for item in rests),
        "necesidad_luneta_N": need,
        "reserva_zapata_min_N": None
        if not shoes
        else min(item["reserva_N"] for item in shoes),
        "reaccion_localizador_min_N": reaction_min,
        "alma_x": None if shoe is None else shoe["x_alma_mm"],
    }


def campaign(
    stations,
    torsions,
    setup,
    steel,
    definition,
    targets,
    intermediate,
    fn,
    ft,
    moment,
    normal,
    preload_force,
    mode,
    shoe_spec,
    lunette_spec,
    lunette_preload,
    split_generation=False,
):
    _locators, clamps = sampling_contacts(setup)
    stiffness, contact_map, reference, compliance = elastic_fixture(
        stations, torsions, setup, steel, steel, definition, True, 1
    )
    phase_row = contact_map[5]
    phase_k = compliance[5]["k_N_mm"]
    # Index 5 is the phase-jaw locator removed by crank_cases when the web
    # shoes are active. The proposal never seats that jaw.
    if mode != "actual":
        stiffness = stiffness - phase_k * np.outer(phase_row, phase_row)
    shoes_by_x = {}
    rows = []
    worst_need = 0.0
    lunette_example = None
    shoe_example = None
    for target in targets:
        active = [land for land in intermediate if land is not target]
        drive = web_drive(definition, setup["_state"], target, steel)
        key = round(drive["x_alma_mm"], 5)
        if key not in shoes_by_x:
            law = {
                "actual": "1N",
                "antes_rigido": "rigida",
                "antes_secante": "secante",
                "antes_1N": "1N",
            }[mode]
            # Actual incremental path uses web_drive's own k, not this pack.
            shoes_by_x[key] = (
                drive
                if mode == "actual"
                else shoe_model(definition, drive, steel, shoe_spec, law)
            )
        shoe = shoes_by_x[key]
        shoe_example = shoe
        k_preload = stiffness.copy()
        force = preload_force.copy()
        lunette_records = []
        if mode != "actual":
            for land in active:
                length = lunette_length(land, lunette_spec)
                pack = lunette_model(
                    steel,
                    land["radio_mm"],
                    length,
                    lunette_preload,
                    lunette_spec,
                    rigid=mode == "antes_rigido",
                    law="1N" if mode == "antes_1N" else "secante",
                )
                pack = {**pack, "precarga_N": lunette_preload}
                lunette_example = pack
                axis = point_matrix(stations, [land["x"], 0.0, 0.0])
                entries = (
                    ("Y", axis[1], pack["k_y_N_mm"]),
                    ("Z", axis[2], pack["k_z_N_mm"]),
                )
                for _direction, row, value in entries:
                    # Opposed pair: no net beam force. Each pad has stiffness `value`.
                    k_preload += 2.0 * value * np.outer(row, row)
                lunette_records.append((land, pack, entries))
            for row in shoe_rows(stations, shoe):
                k_preload += shoe["k_N_mm"] * np.outer(row, row)
                # Compression on the part is opposite the outward normal.
                # The two resultants cancel; the couple remains.
            # Shoe forces are already represented by their preload in the
            # contact check. Equal opposed preloads add no net force. The
            # couple is applied here so the preload torsion exists before cutting.
            for contact in shoe["contactos"]:
                normal_vector = np.asarray(contact["normal_exterior"], dtype=float)
                wrench = point_matrix(stations, contact["punto_mm"]).T @ (
                    -normal_vector * SHOE_PRELOAD_N
                )
                force += wrench
        initial = np.linalg.solve(k_preload, force)
        incremental = k_preload.copy()
        if mode == "actual":
            # Reproduce crank_cases: locks exist only after preload, lunettes
            # and shoes are not in the preload matrix.
            incremental = stiffness.copy()
            add_locks(incremental, stations, clamps, steel, definition, skip=set())
            incremental -= phase_k * np.outer(phase_row, phase_row)
            for _closure_type, closure_point, closure_normal in [
                (clamp["tipo"], clamp["punto_mm"], clamp["normal_exterior"])
                for clamp in clamps
                if clamp["tipo"] == "fase_opuesta"
            ]:
                row = np.asarray(closure_normal) @ point_matrix(stations, closure_point)
                spring = fixture_compliance(
                    "ciguenal",
                    True,
                    steel,
                    steel,
                    6.0,
                    np.asarray(closure_normal, dtype=float),
                    definition,
                )
                incremental -= spring["k_N_mm"] * np.outer(row, row)
            phase = drive
            for contact in phase["contactos"]:
                row = np.asarray(contact["normal_exterior"]) @ point_matrix(
                    stations, contact["punto_mm"]
                )
                incremental += phase["k_N_mm_por_lado"] * np.outer(row, row)
            lunette_preload_code = definition["construccion"]["revision_ciguenal"][
                "precarga_luneta_por_contacto_N"
            ]
            for land in active:
                entries = []
                axis = point_matrix(stations, [land["x"], 0.0, 0.0])
                for direction, label in ((1, "Y"), (2, "Z")):
                    spring = fixture_compliance(
                        "ciguenal",
                        True,
                        steel,
                        steel,
                        6.0,
                        np.eye(3)[direction],
                        definition,
                    )
                    row = axis[direction]
                    value = spring["k_N_mm"]
                    incremental += 2.0 * value * np.outer(row, row)
                    entries.append((label, row, value))
                pack = {
                    "precarga_N": lunette_preload_code,
                    "k_y_N_mm": entries[0][2],
                    "k_z_N_mm": entries[1][2],
                }
                lunette_records.append((land, pack, entries))
            shoe = {
                "k_N_mm": phase["k_N_mm_por_lado"],
                "contactos": phase["contactos"],
                "x_alma_mm": phase["x_alma_mm"],
            }
            initial_actual = initial
            # Preload of the actual sequence has neither lunettes nor shoes.
            initial = np.linalg.solve(stiffness, preload_force)
            if not np.allclose(initial, initial_actual, rtol=0, atol=0):
                # initial was solved on the unmodified preload matrix above.
                pass
        else:
            add_locks(
                incremental, stations, clamps, steel, definition, skip={"fase_opuesta"}
            )
        locator_k = np.array([entry["k_N_mm"] for entry in compliance])
        locator_reactions = locator_k * (contact_map @ initial)
        locator_transfer = locator_k[:, None] * contact_map
        # The phase jaw, locator 5, is removed once the web shoes are on.
        keep = [index for index in range(len(locator_reactions)) if index != 5]
        row = evaluate_target(
            stations,
            target,
            active,
            initial,
            incremental,
            reference,
            fn,
            ft,
            moment,
            normal,
            lunette_records,
            shoe,
            torsions,
            steel,
            locator_reactions[keep],
            locator_transfer[keep],
            cero_tras_precarga=mode == "actual",
            split_generation=split_generation,
        )
        residual = float(
            np.linalg.norm(k_preload @ initial - force)
            / max(np.linalg.norm(force), 1.0)
        )
        row["residuo_precarga"] = residual
        rows.append(row)
        worst_need = max(worst_need, row["necesidad_luneta_N"])
    finite_reactions = [
        row["reaccion_localizador_min_N"]
        for row in rows
        if row["reaccion_localizador_min_N"] is not None
        and math.isfinite(row["reaccion_localizador_min_N"])
    ]
    return {
        "filas": rows,
        "necesidad_luneta_N": worst_need,
        "reaccion_localizador_min_N": min(finite_reactions)
        if finite_reactions
        else None,
        "ejemplo_luneta": None
        if lunette_example is None
        else {
            key: value for key, value in lunette_example.items() if key != "precarga_N"
        },
        "ejemplo_zapata": None
        if shoe_example is None or mode == "actual"
        else {key: value for key, value in shoe_example.items() if key != "contactos"},
        "zapata_actual_k_N_mm": None
        if mode != "actual"
        else shoe_example["k_N_mm_por_lado"],
    }


def summarize(name, payload, allowances):
    rows = payload["filas"]
    pins = [row for row in rows if row["es_munequilla"]]
    mains = [row for row in rows if not row["es_munequilla"]]

    def worst(items, key):
        return max(items, key=lambda row: row[key])

    pin_ecc = worst(pins, "ecc_mm")
    pin_phase = worst(pins, "fase_grados")
    dia = worst(rows, "diametro_generado_mm")
    form = worst(rows, "redondez_generada_mm")
    cyl = worst(rows, "cilindricidad_mm")
    return {
        "modo": name,
        "ecc_max_mm": pin_ecc["ecc_mm"],
        "ecc_peor_x": pin_ecc["x"],
        "ecc_solo_precarga_max_mm": max(row["ecc_solo_precarga_mm"] for row in pins),
        "fase_max_grados": pin_phase["fase_grados"],
        "fase_peor_x": pin_phase["x"],
        "fase_solo_precarga_max_grados": max(
            row["fase_solo_precarga_grados"] for row in pins
        ),
        "pre_z_abs_max_mm": max(abs(row["pre_z_mm"]) for row in pins),
        "diametro_max_mm": dia["diametro_generado_mm"],
        "diametro_peor_x": dia["x"],
        "redondez_max_mm": form["redondez_generada_mm"],
        "redondez_peor_x": form["x"],
        "cilindricidad_max_mm": cyl["cilindricidad_mm"],
        "cilindricidad_peor_x": cyl["x"],
        "reserva_luneta_min_N": min(row["reserva_luneta_min_N"] for row in rows),
        "fuerza_luneta_max_N": max(row["fuerza_luneta_max_N"] for row in rows),
        "reserva_zapata_min_N": min(row["reserva_zapata_min_N"] for row in rows),
        "reaccion_localizador_min_N": payload["reaccion_localizador_min_N"],
        "necesidad_luneta_N": payload["necesidad_luneta_N"],
        "giro_SV_max_grados": max(row["giro_SV_alma_corte_grados"] for row in pins),
        "en_cuota_ecc": pin_ecc["ecc_mm"] <= allowances["CIG_excentricidad"]["cuota"],
        "en_cuota_fase": pin_phase["fase_grados"]
        <= allowances["CIG_error_fase"]["cuota"],
        "en_cuota_diametro": dia["diametro_generado_mm"]
        <= allowances["CIG_apoyos_diametro"]["cuota"] + 1e-15,
        "en_cuota_redondez": form["redondez_generada_mm"]
        <= allowances["CIG_redondez"]["cuota"],
        "en_cuota_cilindricidad": cyl["cilindricidad_mm"]
        <= allowances["CIG_cilindricidad"]["cuota"],
        "contacto_cerrado": min(row["reserva_luneta_min_N"] for row in rows) > 0
        and min(row["reserva_zapata_min_N"] for row in rows) > 0
        and payload["reaccion_localizador_min_N"] > 0,
        "residuo_max": max(row["residuo_precarga"] for row in rows),
        "apoyos_diametro_max_mm": max(row["diametro_generado_mm"] for row in mains),
        "munequillas_diametro_max_mm": max(row["diametro_generado_mm"] for row in pins),
        "filas": rows,
    }


def local_disk(steel, radius, length, forces, quota_round, quota_diameter):
    """Plane-stress and plane-strain ovalization at four explicit pad forces."""
    modulus, poisson = steel["E_MPa"], steel["nu"]
    contacts = []
    hertz_rows = []
    for angle, force in forces:
        if force <= 1.0:
            continue
        hertz = hertz_line(force, radius, length, modulus, poisson)
        contacts.append((angle, force / length, hertz["b_mm"] / radius))
        hertz_rows.append({"angulo_rad": angle, "fuerza_N": force, **hertz})
    output = []
    for plane in ("stress", "strain"):
        meshes = [
            balanced_disk(
                radius, modulus, poisson, contacts, plane, n_theta=n, n_radial=r
            )
            for n, r in ((128, 16), (192, 24))
        ]
        change = abs(meshes[-1]["redondez_pv_mm"] / meshes[-2]["redondez_pv_mm"] - 1.0)
        if change > 0.05:
            meshes.append(
                balanced_disk(
                    radius, modulus, poisson, contacts, plane, n_theta=256, n_radial=32
                )
            )
            change = abs(
                meshes[-1]["redondez_pv_mm"] / meshes[-2]["redondez_pv_mm"] - 1.0
            )
        last = meshes[-1]
        output.append(
            {
                "plano": plane,
                "redondez_pv_mm": last["redondez_pv_mm"],
                "cambio_diametro_mm": last["cambio_diametro_ajustado_mm"],
                "variacion_ultimo_refinamiento": change,
                "convergencia_5porciento": change <= 0.05,
                "mallas": [
                    {
                        "nodos": mesh["nodos"],
                        "redondez_pv_mm": mesh["redondez_pv_mm"],
                        "cambio_diametro_mm": mesh["cambio_diametro_ajustado_mm"],
                        "iteraciones": mesh["iteraciones"],
                        "residuo_relativo": mesh["residuo_relativo"],
                    }
                    for mesh in meshes
                ],
                "dentro_cuota_redondez": last["redondez_pv_mm"] <= quota_round,
                "dentro_cuota_diametro": abs(last["cambio_diametro_ajustado_mm"])
                <= quota_diameter,
            }
        )
    return {
        "hertz": hertz_rows,
        "planos": output,
        "fuerzas_N": [force for _, force in forces],
    }


def main():
    definition = load("data/fabricacion/rigidez-amarres.json")
    study = load("data/fabricacion/estudio-fabricacion.json")
    sampling = load("data/definicion-piezas/resultados/muestreo-rigidez-cad.json")
    result = load("data/definicion-piezas/resultados/rigidez-amarres.json")
    stale = [
        name
        for name, expected_hash in result["huellas_sha256"].items()
        if not (name == "scripts/fusion_contornos_rigidez.py" and not _datos_sqlite.exists(ROOT / name))
        if hashlib.sha256(_datos_sqlite.read_bytes(ROOT / name)).hexdigest() != expected_hash
    ]
    if stale:
        raise RuntimeError(f"Regenerar primero rigidez-amarres.json: {stale}")
    for path in (
        Path(__file__),
        ROOT / "scripts/mecanica_conjunto_amarres.py",
        ROOT / "scripts/mecanica_secciones_amarres.py",
        ROOT / "scripts/calcular_rigidez_amarres.py",
    ):
        HASHES[path.relative_to(ROOT).as_posix()] = hashlib.sha256(
            _datos_sqlite.read_bytes(path)
        ).hexdigest()
    steel = study["materiales_hipotesis"]["acero"]
    util = study["ciguenal_util"]
    expected = {
        "brida_por_apoyo_N": 4800,
        "precarga_axial_N": 2500,
        "precarga_fase_N": 2300,
    }
    for key, value in expected.items():
        if util[key] != value:
            raise SystemExit(f"Carga vigente distinta de la pedida: {key}={util[key]}")
    phase_side = definition["construccion"]["fase_almas_ciguenal"][
        "precarga_por_lado_N"
    ]
    if phase_side != SHOE_PRELOAD_N:
        raise SystemExit(f"Precarga de zapata vigente {phase_side} N")
    fn = util["FS_cargas"] * util["fuerza_axial_servicio_N"]
    ft = util["FS_cargas"] * util["fuerza_transversal_servicio_N"]
    moment = [util["FS_cargas"] * util["torque_Nm"] * 1000.0, 0.0, 0.0]
    normal = np.array([1.0, 0.0, 0.0])
    criteria = {item["id"]: item for item in study["aceptacion"]["criterios"]}
    allowances = {
        key: cuota(criteria[key], definition["fraccion_presupuesto"])
        for key in (
            "CIG_excentricidad",
            "CIG_error_fase",
            "CIG_redondez",
            "CIG_apoyos_diametro",
            "CIG_munequillas_diametro",
            "CIG_cilindricidad",
        )
    }
    shoe_spec = {
        "radio_cavidad_mm": 15.5,
        "longitud_max_mm": 22.0,
        "margen_min_mm": 1.0,
        "portazapata_diametro_mm": 28.0,
        "longitud_elastica_mm": 16.0,
        "montante_X_mm": 80.0,
        "montante_Y_mm": 160.0,
        "pie_radio_mm": 60.0,
        "banda_ancho_mm": 140.0,
        "banda_espesor_mm": 60.0,
        "banda_luz_mm": 80.0,
    }
    lunette_spec = {
        "longitud_contacto_mm": 20.0,
        "portazapata_diametro_mm": 24.0,
        "longitud_elastica_mm": 16.0,
        "montante_X_mm": 80.0,
        "montante_Y_mm": 80.0,
        "montante_altura_mm": 30.0,
        "pie_radio_mm": 25.0,
        "banda_ancho_mm": 80.0,
        "banda_espesor_mm": 50.0,
        "banda_luz_mm": 80.0,
    }
    published = result["decision"]["ciguenal_componente"]
    report = {
        "script": str(Path(__file__)),
        "estado": "propuesta_no_adoptada",
        "vigencia_rigidez": "Huellas directas de rigidez-amarres.json comprobadas antes del cálculo; el contraste recursivo se realiza con consultar_json.py vigencia.",
        "hipotesis_construccion": {"zapata": shoe_spec, "luneta": lunette_spec},
        "limites": [
            "No es un ensamblaje CAD validado; el dimensionado permite calcular una propuesta y descartarla si no cumple.",
            "La penalización de 1e8 N/mm es un contraste límite, no una rigidez construida ni medida.",
            "La respuesta de viga no resuelve la deformación 3D del alma ni prueba la rigidez de las uniones reales.",
            "La comparación secante/ley a 1 N conserva la incertidumbre del contacto y no es una medición.",
        ],
        "cargas_no_modificadas": {
            "V_brida_por_apoyo_N": util["brida_por_apoyo_N"],
            "axial_N": util["precarga_axial_N"],
            "fase_mordaza_estudio_N": util["precarga_fase_N"],
            "zapata_por_lado_N": phase_side,
            "FS": util["FS_cargas"],
            "Fax_servicio_N": util["fuerza_axial_servicio_N"],
            "Ft_servicio_N": util["fuerza_transversal_servicio_N"],
            "par_servicio_Nm": util["torque_Nm"],
            "Fax_mayorada_N": fn,
            "Ft_mayorada_N": ft,
            "par_mayorado_Nmm": moment[0],
        },
        "cuotas_mm_o_grados": {
            key: value["cuota"] for key, value in allowances.items()
        },
        "publicado_UTIL_CIG_03": published,
        "estados": [],
    }
    print(
        "cargas",
        json.dumps(report["cargas_no_modificadas"]),
        "cuotas",
        json.dumps(report["cuotas_mm_o_grados"]),
        flush=True,
    )
    for setup in sampling["contactos"]:
        if setup["familia"] != "amarres_ciguenal":
            continue
        state = definition["ciguenal"]["estados"][setup["montaje"]]
        setup = {**setup, "_state": state}
        stations = x_stations(sampling["secciones"][state], None)
        lands = crank_lands(definition, state)
        main = [land for land in lands if abs(land["z"]) < 1.0]
        datums = [
            min(main, key=lambda land: abs(land["x"] - x)) for x in util["apoyos_x_mm"]
        ]
        intermediate = [land for land in main if land not in datums]
        targets = [
            land for land in lands if -610 < land["x"] < -110 and land not in datums
        ]
        locators, clamps = sampling_contacts(setup)
        stiffness, _, _, _ = elastic_fixture(
            stations,
            result["torsion_secciones"][state],
            setup,
            steel,
            steel,
            definition,
            True,
            1,
        )
        force = np.zeros(stiffness.shape[0])
        for point, vector in crank_clamps(clamps, util):
            force += point_matrix(stations, point).T @ vector
        # Drop the single phase jaw from the proposal preload. Keep it in `actual`.
        proposal_force = np.zeros_like(force)
        for clamp in clamps:
            if clamp["tipo"] == "fase_opuesta":
                continue
            vector = (
                -np.asarray(clamp["normal_exterior"], dtype=float)
                * {
                    "superior_v": util["brida_por_apoyo_N"],
                    "axial_opuesto": util["precarga_axial_N"],
                }[clamp["tipo"]]
            )
            proposal_force += point_matrix(stations, clamp["punto_mm"]).T @ vector
        reference_case = preload_and_incremental(
            stations,
            result["torsion_secciones"][state],
            setup,
            steel,
            steel,
            study,
            definition,
            True,
            1,
        )
        solved = np.linalg.solve(stiffness, force)
        if not np.allclose(solved, reference_case[1], rtol=0, atol=1e-9):
            raise SystemExit(
                f"La precarga no reproduce preload_and_incremental en {state}"
            )
        print(
            state,
            "muñones",
            [
                (
                    round(land["x"], 2),
                    round(land["z"], 2),
                    round(land["longitud_mm"], 2),
                    round(land["radio_mm"], 2),
                )
                for land in targets
            ],
            flush=True,
        )
        print(
            "localizador_5",
            locators[5]["punto_mm"],
            locators[5]["normal_exterior"],
            flush=True,
        )
        state_report = {"estado": state, "montaje": setup["montaje"], "modos": {}}
        actual = campaign(
            stations,
            result["torsion_secciones"][state],
            setup,
            steel,
            definition,
            targets,
            intermediate,
            fn,
            ft,
            moment,
            normal,
            force,
            "actual",
            shoe_spec,
            lunette_spec,
            300.0,
        )
        state_report["modos"]["actual"] = summarize("actual", actual, allowances)
        print(
            state,
            "actual",
            {
                key: value
                for key, value in state_report["modos"]["actual"].items()
                if key != "filas"
            },
            flush=True,
        )
        rigid_preload = 300.0
        rigid = None
        for _ in range(6):
            rigid = campaign(
                stations,
                result["torsion_secciones"][state],
                setup,
                steel,
                definition,
                targets,
                intermediate,
                fn,
                ft,
                moment,
                normal,
                proposal_force,
                "antes_rigido",
                shoe_spec,
                lunette_spec,
                rigid_preload,
            )
            need = rigid["necesidad_luneta_N"]
            if (
                need <= rigid_preload - 1.0
                and min(row["reserva_luneta_min_N"] for row in rigid["filas"]) > 0
            ):
                break
            rigid_preload = max(need * 1.05 + 1.0, rigid_preload + 50.0)
        state_report["modos"]["antes_rigido"] = summarize(
            "antes_rigido", rigid, allowances
        )
        state_report["modos"]["antes_rigido"]["precarga_luneta_hipotesis_N"] = (
            rigid_preload
        )
        print(
            state,
            "rigido",
            {
                key: value
                for key, value in state_report["modos"]["antes_rigido"].items()
                if key != "filas"
            },
            flush=True,
        )
        # Finite proposal. Iterate lunette preload; Hertz secant depends on it.
        preload = max(300.0, rigid["necesidad_luneta_N"])
        chosen = None
        for law in ("antes_secante", "antes_1N"):
            trial = math.ceil(preload / 50.0) * 50.0
            last = None
            for _ in range(8):
                last = campaign(
                    stations,
                    result["torsion_secciones"][state],
                    setup,
                    steel,
                    definition,
                    targets,
                    intermediate,
                    fn,
                    ft,
                    moment,
                    normal,
                    proposal_force,
                    law,
                    shoe_spec,
                    lunette_spec,
                    trial,
                )
                need = last["necesidad_luneta_N"]
                opened = min(row["reserva_luneta_min_N"] for row in last["filas"]) <= 0
                if (not opened) and need <= trial:
                    break
                trial = math.ceil((max(need, trial) * 1.1) / 50.0) * 50.0
            summary = summarize(law, last, allowances)
            summary["precarga_luneta_hipotesis_N"] = trial
            summary["ejemplo_luneta"] = last["ejemplo_luneta"]
            summary["ejemplo_zapata"] = last["ejemplo_zapata"]
            state_report["modos"][law] = summary
            print(
                state,
                law,
                {key: value for key, value in summary.items() if key != "filas"},
                flush=True,
            )
            if law == "antes_secante":
                chosen = (trial, last, summary)
        state_report["precarga_luneta_de_estudio_N"] = chosen[0]
        report["estados"].append(state_report)
        if state == "ciguenal_entrega_PCIG5C":
            report["disco_entrega"] = {
                "nota": "Se rellena tras elegir la precarga de la entrega",
                "precarga_N": chosen[0],
                "radio_mm": intermediate[0]["radio_mm"],
                "longitud_mm": lunette_length(intermediate[0], lunette_spec),
                "fuerza_max_calculada_N": chosen[1]["filas"]
                and max(row["fuerza_luneta_max_N"] for row in chosen[1]["filas"]),
            }
    # Local disk on the delivery main, at the hypothesis preload and at the
    # highest pad force the beam envelope produced. Equal four-pad pattern
    # bounds a finished journal later used as a rest; it is not the cut journal.
    disk_info = report.get("disco_entrega")
    if disk_info:
        radius = disk_info["radio_mm"]
        length = disk_info["longitud_mm"]
        peak = disk_info["fuerza_max_calculada_N"]
        preload = disk_info["precarga_N"]
        print("disco", radius, length, preload, peak, flush=True)
        equal = local_disk(
            steel,
            radius,
            length,
            [(index * math.pi / 2.0, preload) for index in range(4)],
            allowances["CIG_redondez"]["cuota"],
            allowances["CIG_apoyos_diametro"]["cuota"],
        )
        # Four equal pads at the envelope peak. It is a conservative bound:
        # the beam envelope does not put that peak on all four pads at once.
        peak_pattern = local_disk(
            steel,
            radius,
            length,
            [(index * math.pi / 2.0, peak) for index in range(4)],
            allowances["CIG_redondez"]["cuota"],
            allowances["CIG_apoyos_diametro"]["cuota"],
        )
        report["disco_entrega"] = {
            "radio_mm": radius,
            "longitud_contacto_mm": length,
            "precarga_igual_N": preload,
            "fuerza_max_envolvente_N": peak,
            "patron_igual_a_precarga": equal,
            "patron_igual_a_fuerza_max": peak_pattern,
            "limite": "Disco CST autoequilibrado de balanced_disk. La ovalización elástica se recupera al descargar; queda en la pieza solo si ese muñón se acaba bajo la luneta o si el contacto plastifica. No es el muñón que se está cortando. El patrón a fuerza máxima carga las cuatro zapatas con el pico de una sola y es cota superior.",
        }
        print("disco_listo", flush=True)

    def encode(value):
        if isinstance(value, np.floating):
            return float(value)
        if isinstance(value, np.integer):
            return int(value)
        if isinstance(value, np.ndarray):
            return value.tolist()
        raise TypeError(type(value).__name__)

    changed = [
        name
        for name, expected_hash in HASHES.items()
        if hashlib.sha256(_datos_sqlite.read_bytes(ROOT / name)).hexdigest() != expected_hash
    ]
    if changed:
        raise RuntimeError(f"Entradas cambiadas durante el cálculo: {changed}")
    report["huellas_sha256"] = HASHES
    _datos_sqlite.save(OUT, report, ensure_ascii=False, indent=2, default=encode, encoding="utf-8", suffix='')
    print("escrito", OUT, flush=True)


if __name__ == "__main__":
    main()
