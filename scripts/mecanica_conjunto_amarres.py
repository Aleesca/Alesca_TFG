"""Coupled section-beam model and construction checks for the study fixtures.

All values use N, mm, MPa. The reduced model does not represent 3D stress
concentrations at disjoint sections, web junctions, or valve pockets.
"""

import hashlib
import itertools
import json
import math

import numpy as np

from mecanica_secciones_amarres import flat_punch, thick_ring_pressure, torsion_section


def section_torsions(definition):
    """Preserve raster sensitivity and CAD area discrepancy for every clip."""
    geometry = definition["geometria_torsion"]
    if geometry["estado"] != "completed":
        raise ValueError("Incomplete CAD contours")
    output = {}
    cache = {}
    for state, sections in geometry["secciones"].items():
        rows = []
        for section in sections:
            loops = section["contornos"]
            key = hashlib.sha256(json.dumps(loops, sort_keys=True).encode()).hexdigest()
            if key not in cache:
                meshes = [torsion_section(loops, pitch) for pitch in (2.0, 1.0)]
                relative = abs(meshes[1]["J_mm4"] / meshes[0]["J_mm4"] - 1)
                area_error = abs(
                    meshes[-1]["area_raster_mm2"] / section["area_tapa_mm2"] - 1
                )
                if relative > 0.05 or area_error > 0.03:
                    meshes.append(torsion_section(loops, 0.5))
                finest = meshes[-1]
                shifted = torsion_section(loops, finest["paso_mm"], (0.5, 0.5))
                meshes.append(shifted)
                values = [entry["J_mm4"] for entry in meshes[-2:]]
                cache[key] = {
                    "mallas": meshes,
                    "J_estudio_mm4": min(values),
                    "variacion_J_ultimos_pasos": relative
                    if len(meshes) == 3
                    else abs(meshes[-2]["J_mm4"] / meshes[-3]["J_mm4"] - 1),
                    "variacion_J_desfase": abs(values[1] / values[0] - 1),
                    "alabeo_no_plano_pv_mm2": max(
                        entry["alabeo_no_plano_pv_mm2"] for entry in meshes[-2:]
                    ),
                    "componentes_max": max(
                        entry["componentes_raster"] for entry in meshes
                    ),
                    "area_error_relativo": abs(
                        finest["area_raster_mm2"] / section["area_tapa_mm2"] - 1
                    ),
                }
            rows.append(
                {
                    "x_mm": section["x_mm"],
                    "x_tapa_mm": section["x_tapa_mm"],
                    "salto_union_strokes_max_mm": section["salto_union_strokes_max_mm"],
                    **cache[key],
                }
            )
        output[state] = rows
    return output


def section_matrix(station):
    """Axial/flexural area matrix about the shared global X reference line."""
    area = station["area"]
    y, z = station["centro"][1:]
    return np.array(
        [
            [area, -area * y, -area * z],
            [
                -area * y,
                station["int_y2"] + area * y**2,
                station["int_yz"] + area * y * z,
            ],
            [
                -area * z,
                station["int_yz"] + area * y * z,
                station["int_z2"] + area * z**2,
            ],
        ]
    )


def coupled_beam(stations, torsions, modulus, poisson, j_factor=1.0):
    """Euler beam: ux,uy,uz,rx,ry,rz; coupled axial/biaxial bending plus GJ.

    The section COM is not silently placed at the crank main axis. Products
    of area and COM offsets couple axial extension and the two bending planes.
    """
    count = len(stations)
    stiffness = np.zeros((6 * count, 6 * count))
    shear = modulus / (2 * (1 + poisson))
    xx = [row["x_mm"] for row in torsions]
    jj = [row["J_estudio_mm4"] * j_factor for row in torsions]
    gauss = [(-1 / math.sqrt(3), 1), (1 / math.sqrt(3), 1)]
    for index, (left, right) in enumerate(itertools.pairwise(stations)):
        length = right["x"] - left["x"]
        if length <= 0:
            raise ValueError("Section X positions must increase")
        dofs = np.r_[
            np.arange(6 * index, 6 * index + 6),
            np.arange(6 * index + 6, 6 * index + 12),
        ]
        local = np.zeros((12, 12))
        for coordinate, weight in gauss:
            t = (coordinate + 1) / 2
            curvature = np.array(
                [
                    (-6 + 12 * t) / length**2,
                    (-4 + 6 * t) / length,
                    (6 - 12 * t) / length**2,
                    (-2 + 6 * t) / length,
                ]
            )
            strain = np.zeros((3, 12))
            strain[0, [0, 6]] = [-1 / length, 1 / length]
            strain[1, [1, 5, 7, 11]] = curvature
            strain[2, [2, 4, 8, 10]] = curvature * [1, -1, 1, -1]
            area_matrix = (1 - t) * section_matrix(left) + t * section_matrix(right)
            local += modulus * length / 2 * weight * (strain.T @ area_matrix @ strain)
        ja, jb = np.interp([left["x"], right["x"]], xx, jj)
        equivalent_j = (
            float((jb - ja) / math.log(jb / ja))
            if abs(jb / ja - 1) > 1e-8
            else float((ja + jb) / 2)
        )
        derivative = np.zeros(12)
        derivative[[3, 9]] = [-1 / length, 1 / length]
        local += shear * equivalent_j * length * np.outer(derivative, derivative)
        stiffness[np.ix_(dofs, dofs)] += local
    return stiffness


def point_matrix(stations, point):
    """Physical 3D displacement of a section point; Hermite interpolation."""
    x, y, z = point
    xs = np.array([station["x"] for station in stations])
    index = min(max(int(np.searchsorted(xs, x) - 1), 0), len(xs) - 2)
    length = xs[index + 1] - xs[index]
    t = (x - xs[index]) / length
    hermite = np.array(
        [
            1 - 3 * t**2 + 2 * t**3,
            length * (t - 2 * t**2 + t**3),
            3 * t**2 - 2 * t**3,
            length * (-(t**2) + t**3),
        ]
    )
    derivative = np.array(
        [
            (-6 * t + 6 * t**2) / length,
            1 - 4 * t + 3 * t**2,
            (6 * t - 6 * t**2) / length,
            -2 * t + 3 * t**2,
        ]
    )
    out = np.zeros((3, len(xs) * 6))
    base = 6 * index
    out[0, [base, base + 6]] = [1 - t, t]
    vy = [base + 1, base + 5, base + 7, base + 11]
    wz = [base + 2, base + 4, base + 8, base + 10]
    out[1, vy] = hermite
    out[2, wz] = hermite * [1, -1, 1, -1]
    out[0, vy] -= y * derivative
    out[0, wz] -= z * derivative * [1, -1, 1, -1]
    out[1, [base + 3, base + 9]] = -z * np.array([1 - t, t])
    out[2, [base + 3, base + 9]] = y * np.array([1 - t, t])
    return out


def rotation_matrix(stations, x):
    """Rotations conjugate to externally applied moments about X/Y/Z."""
    xs = np.array([station["x"] for station in stations])
    index = min(max(int(np.searchsorted(xs, x) - 1), 0), len(xs) - 2)
    length = xs[index + 1] - xs[index]
    t = (x - xs[index]) / length
    derivative = np.array(
        [
            (-6 * t + 6 * t**2) / length,
            1 - 4 * t + 3 * t**2,
            (6 * t - 6 * t**2) / length,
            -2 * t + 3 * t**2,
        ]
    )
    out = np.zeros((3, len(xs) * 6))
    b = index * 6
    out[0, [b + 3, b + 9]] = [1 - t, t]
    out[1, [b + 2, b + 4, b + 8, b + 10]] = -derivative * [1, -1, 1, -1]
    out[2, [b + 1, b + 5, b + 7, b + 11]] = derivative
    return out


def rigid_point(point):
    """Map rigid translation/rotation to displacement at point."""
    x, y, z = point
    return np.array(
        [[1, 0, 0, 0, z, -y], [0, 1, 0, -z, 0, x], [0, 0, 1, y, -x, 0]], dtype=float
    )


def series(*stiffnesses):
    return 1 / sum(1 / stiffness for stiffness in stiffnesses)


def fixture_compliance(family, revised, steel, part, radius, normal, definition):
    """Compression, smooth indentation, post bending, base strip and closed joint."""
    modulus = steel["E_MPa"]
    nu = steel["nu"]
    if family == "culata":
        width, thickness, span = (120, 60, 140) if revised else (120, 40, 280)
        diameter, height = (50, 35) if revised else (40, 70)
        lateral_width, lateral_depth, lateral_height = (
            (60, 40, 35) if revised else (30, 40, 50)
        )
        area = math.pi * diameter**2 / 4
        post_inertia = math.pi * diameter**4 / 64
    else:
        width, thickness, span = (120, 60, 100) if revised else (80, 50, 500)
        diameter, height = (70, 45) if revised else (60, 80)
        lateral_width, lateral_depth, lateral_height = diameter, diameter, height
        area = diameter**2
        post_inertia = diameter**4 / 12
    post_axial = modulus * area / height
    post_lateral = (
        3
        * modulus
        * min(post_inertia, lateral_width * lateral_depth**3 / 12)
        / lateral_height**3
    )
    base_inertia = width * thickness**3 / 12
    base_vertical = 48 * modulus * base_inertia / span**3
    # Horizontal: bending of the upright. Pins carry shear; no friction stiffness
    # is invented. Vertical settlement is evaluated at the worst-loaded strip.
    vertical_weight = float(normal[2] ** 2)
    k_post = 1 / (vertical_weight / post_axial + (1 - vertical_weight) / post_lateral)
    punch = flat_punch(1, radius, part["E_MPa"], part["nu"], modulus, nu)
    button = modulus * math.pi * radius**2 / 8
    joint_radius = definition["construccion"]["radio_pie_contacto_mm"]
    joint = flat_punch(1, joint_radius, modulus, nu, modulus, nu)["k_N_mm"]
    # A strip model cannot account for cross-talk between neighboring anchor
    # stations. The definition specifies ribs so strips are independent models.
    k_base = (
        base_vertical if vertical_weight > 0.5 else modulus * width * thickness / span
    )
    return {
        "k_N_mm": series(k_post, punch["k_N_mm"], button, joint, k_base),
        "k_poste_N_mm": k_post,
        "k_indentacion_lisa_N_mm": punch["k_N_mm"],
        "k_boton_N_mm": button,
        "k_union_cerrada_N_mm": joint,
        "k_base_N_mm": k_base,
        "banda_base_mm": [width, thickness, span],
    }


def elastic_fixture(
    stations, torsions, setup, part, steel, definition, revised, j_factor=1
):
    """Grounded normal springs; closed-contact solution must be checked for lift."""
    family = "culata" if setup["familia"] == "amarres_culata" else "ciguenal"
    stiffness = coupled_beam(stations, torsions, part["E_MPa"], part["nu"], j_factor)
    locators = [entry for entry in setup["contactos"] if entry["grupo"] == "contactos"]
    maps, rigid_maps, compliance = [], [], []
    for contact in locators:
        original = contact["definicion_original"]
        normal = np.asarray(original["normal_exterior"], dtype=float)
        point = original["punto_mm"]
        radius = original.get("diametro_contacto_mm", 12) / 2
        spring = fixture_compliance(
            family, revised, steel, part, radius, normal, definition
        )
        # V: replace flat-punch compliance by tangent Hertz stiffness around
        # the actual normal preload in elastic_fixture_preload below.
        if family == "ciguenal" and abs(normal[0]) < 0.1:
            from calcular_rigidez_amarres import hertz_line

            force = 4800 / math.sqrt(2) if abs(normal[2]) > 0.2 else 2300
            length = (contact.get("zona_contacto") or {}).get(
                "generatriz_guardada_mm"
            ) or 30
            hertz = hertz_line(force, 32, length, part["E_MPa"], part["nu"])
            # d(delta)/dF = [log(4R/b)-1]/(pi E*L). Do not use a secant
            # stiffness as a measured tangent rough-interface stiffness.
            equivalent = part["E_MPa"] / (2 * (1 - part["nu"] ** 2))
            tangent = (
                math.pi * equivalent * length / (math.log(4 * 32 / hertz["b_mm"]) - 1)
            )
            spring["k_N_mm"] = series(
                spring["k_poste_N_mm"],
                spring["k_base_N_mm"],
                spring["k_union_cerrada_N_mm"],
                tangent,
            )
            spring["hertz_precarga"] = hertz
            spring["k_hertz_tangente_N_mm"] = tangent
        row = normal @ point_matrix(stations, point)
        stiffness += spring["k_N_mm"] * np.outer(row, row)
        maps.append(row)
        rigid_maps.append(normal @ rigid_point(point))
        compliance.append(spring)
    # No fictitious torsion spring or tied multi-node rigid journal is added.
    contact_matrix = np.asarray(maps)
    rigid_reference = np.linalg.pinv(np.asarray(rigid_maps)) @ contact_matrix
    if revised and family == "culata":
        state = definition["culata"]["estados"][setup["montaje"]]
        for pad in definition["geometria_torsion"]["apoyos_adicionales_culata"][state]:
            if not pad["valido"] or not pad.get("brida_coaxial_valida"):
                raise ValueError("Extra support or coaxial clamp not valid in CAD")
            normal = np.asarray(pad["normal_exterior"])
            spring = fixture_compliance(
                family, True, steel, part, 6, normal, definition
            )
            row = normal @ point_matrix(stations, pad["punto_mm"])
            stiffness += spring["k_N_mm"] * np.outer(row, row)
            maps.append(row)
            compliance.append(spring)
        contact_matrix = np.asarray(maps)
    return stiffness, contact_matrix, rigid_reference, compliance


def scalar_envelope(preload, responses, fn, ft, moment, normal):
    """Exact scalar envelope: normal interval, tangential disk, free-moment ball."""
    normal = np.asarray(normal, dtype=float)
    force = responses[..., :3]
    projected = force @ normal
    tangent = np.sqrt(np.maximum(np.sum(force**2, axis=-1) - projected**2, 0))
    if np.ndim(moment):
        moment_term = np.sum(np.abs(responses[..., 3:]) * np.asarray(moment), axis=-1)
    else:
        moment_term = moment * np.linalg.norm(responses[..., 3:], axis=-1)
    radius = fn * np.abs(projected) + ft * tangent + moment_term
    return np.abs(preload) + radius, radius


def variation_envelope(metric, displacement, responses, fn, ft, moment, normal):
    """Peak-to-valley upper envelope over one spatial point cloud."""
    pre = metric @ displacement
    transfer = metric @ responses
    delta_pre = pre[:, None] - pre[None, :]
    delta = transfer[:, None, :] - transfer[None, :, :]
    values, load = scalar_envelope(delta_pre, delta, fn, ft, moment, normal)
    index = np.unravel_index(int(np.argmax(values)), values.shape)
    return float(values[index]), float(np.ptp(pre)), float(load[index])


def relative_point(stations, point, reference):
    return point_matrix(stations, point) - rigid_point(point) @ reference


def friction_capacity_model(stiffness, stations, records, mu=0.15):
    """Admissible Coulomb force envelope; no invented tangential spring.

    Each record=(point,normal,N0,normal_increment_row). Tangential forces are
    independent disks |t_j|<=mu*N_j. Their induced changes of normal reactions
    are bounded by a nonnegative matrix A. If rho(mu*A)<1, solve
    Nmax=(I-mu*A)^-1(N0+N_ext_radius). This encloses compatible static friction
    states and may be conservative. It does not select a stick/slip history.
    """
    tangent_rows, normal_rows, n0 = [], [], []
    for point, normal, preload, row in records:
        normal = np.asarray(normal, dtype=float)
        seed = np.eye(3)[int(np.argmin(np.abs(normal)))]
        first = np.cross(normal, seed)
        first /= np.linalg.norm(first)
        second = np.cross(normal, first)
        physical = point_matrix(stations, point)
        tangent_rows.extend([first @ physical, second @ physical])
        normal_rows.append(row)
        n0.append(preload)
    normal_rows = np.asarray(normal_rows)
    influence = np.linalg.solve(stiffness, np.asarray(tangent_rows).T)
    count = len(records)
    normal_influence = normal_rows @ influence
    a = np.linalg.norm(normal_influence.reshape(count, count, 2), axis=-1)
    spectral = float(np.max(np.abs(np.linalg.eigvals(mu * a))))
    inverse = np.linalg.inv(np.eye(count) - mu * a) if spectral < 1 - 1e-8 else None
    return {"mu": mu, "N0": np.asarray(n0), "normal_rows": normal_rows, "U": influence,
            "A": a, "inverse": inverse, "spectral": spectral, "count": count}


def friction_capacity_at(model, responses, fn, ft, moment, normal, metric):
    """Bounds on normal reactions and requested displacement functionals."""
    if model["inverse"] is None:
        return None
    n0 = model["N0"]
    _, external_radius = scalar_envelope(n0, model["normal_rows"] @ responses, fn, ft, moment, normal)
    maximum = model["inverse"] @ (n0 + external_radius)
    if np.min(maximum) < 0:
        return None
    minimum = n0 - external_radius - model["mu"] * model["A"] @ maximum
    influence = np.atleast_2d(metric) @ model["U"]
    tangent = influence.reshape(len(influence), model["count"], 2)
    radius = model["mu"] * np.linalg.norm(tangent, axis=-1) @ maximum
    return {"Nmin": float(np.min(minimum)), "Nmax": float(np.max(maximum)), "error_radius": radius}


def head_friction_records(definition, state, setup, stations, contacts, compliance, reactions, locked, revised, flange_force=None):
    """All CAD-verified supports and clamp pads, including force-controlled ones."""
    records = []
    locators = [entry["definicion_original"] for entry in setup["contactos"] if entry["grupo"] == "contactos"]
    if revised:
        locators += definition["geometria_torsion"]["apoyos_adicionales_culata"][state]
    for index, locator in enumerate(locators):
        records.append((locator["punto_mm"], locator["normal_exterior"], reactions[index], compliance[index]["k_N_mm"] * contacts[index]))
    closing = {"lateral": 3000, "axial": 2000, "opuesto_primario": definition["construccion"]["revision_culata"]["precarga_contrapunto_primario_N"] if revised else 2500}
    for entry in setup["contactos"]:
        if entry["grupo"] == "contactos":
            continue
        clamp = entry["definicion_original"]
        row = np.zeros(stiffness_size := len(stations) * 6)
        match = next((record for record in locked if record["punto_mm"] == clamp["punto_mm"]), None)
        if match:
            row = match["k"] * match["map"]
        records.append((clamp["punto_mm"], clamp["normal_exterior"], closing[clamp["tipo"]], row))
    for primary in definition["geometria_torsion"]["bridas_primarias_culata"][state]:
        if not primary["valido"]:
            raise ValueError("Primary coaxial clamp has no verified surface")
        records.append((primary["punto_mm"], primary["normal_exterior"], 2500, np.zeros(stiffness_size)))
    if revised:
        for pad in definition["geometria_torsion"]["apoyos_adicionales_culata"][state]:
            clamp = pad["brida_coaxial"]
            coaxial = (
                definition["construccion"]["revision_culata"]["apoyos_adicionales"][
                    "precarga_brida_coaxial_N"
                ]
                if flange_force is None
                else flange_force
            )
            records.append((clamp["punto_mm"], clamp["normal_exterior"], coaxial, np.zeros(stiffness_size)))
    return records


def construct_checks(definition, study):
    """Required strengths, bolt opening/slip, pin shear/bearing and base strips."""
    steel = study["materiales_hipotesis"]["acero"]
    e = steel["E_MPa"]
    construction = definition["construccion"]
    bolts = construction["tornillos_pie"]
    rows = []
    for family, force, height, width, thickness, span in [
        ("CUL base", 10000, 70, 120, 40, 280),
        ("CUL revisión", 10000, 35, 120, 60, 140),
        ("CIG base", 12000, 80, 80, 50, 500),
        ("CIG revisión", 12000, 45, 80, 50, 100),
    ]:
        shear_force = 6000 if family.startswith("CUL") else 8000
        bending = shear_force * height + 88000
        diameter = 50 if family.startswith("CUL") else 70
        area = math.pi * diameter**2 / 4 if family.startswith("CUL") else diameter**2
        inertia = (
            math.pi * diameter**4 / 64 if family.startswith("CUL") else diameter**4 / 12
        )
        section_modulus = 2 * inertia / diameter
        stress = force / area + bending / section_modulus
        yield_required = 2 * stress
        strip_stress = 1.5 * force * span / (width * thickness**2)
        strip_k = 48 * e * width * thickness**3 / 12 / span**3
        bolt_lever = bolts["separacion_mm"] / 2
        # Four symmetric bolts: two on the tension edge and two opposite.
        max_increment = force / 4 + bending / (4 * bolt_lever)
        min_contact_reserve = bolts["precarga_por_tornillo_N"] - max_increment
        max_bolt = bolts["precarga_por_tornillo_N"] + max_increment
        bolt_stress = max_bolt / bolts["area_resistente_mm2"]
        pin_d = construction["pasadores_pie"]["diametro_mm"]
        count = construction["pasadores_pie"]["cantidad"]
        pin_force = shear_force / count
        pin_tau = pin_force / (math.pi * pin_d**2 / 4)
        bearing = pin_force / (
            pin_d * construction["pasadores_pie"]["espesor_portante_mm"]
        )
        rows.append(
            {
                "solucion": family,
                "F_compresion_envolvente_N": force,
                "F_cortante_envolvente_N": shear_force,
                "momento_Nmm": bending,
                "sigma_poste_MPa": stress,
                "Rp02_poste_requerido_FS2_MPa": yield_required,
                "sigma_banda_base_MPa": strip_stress,
                "k_banda_base_N_mm": strip_k,
                "flecha_banda_carga_envolvente_mm": force / strip_k,
                "incremento_traccion_tornillo_N": max_increment,
                "reserva_cierre_union_N_por_tornillo": min_contact_reserve,
                "sigma_tornillo_MPa": bolt_stress,
                "reserva_limite_tornillo_MPa": bolts["Rp02_requerido_MPa"]
                - bolt_stress,
                "tau_pasador_MPa": pin_tau,
                "presion_aplastamiento_pasador_MPa": bearing,
                "Rp02_pasador_requerido_FS2_MPa": 2 * math.sqrt(3) * pin_tau,
                "deslizamiento_mu0": "Dos pasadores ajustados transmiten cortante; no se atribuye rigidez a fricción seca medida.",
                "FS_compresion_poste_Euler": math.pi**2
                * e
                * inertia
                / (4 * height**2 * force),
            }
        )
    anchors = construction["anclajes_base"]
    # Resultant force and moment envelope includes simultaneous axial and torque.
    force = 36000
    moment = 1500000
    increment = force / anchors["cantidad"] + moment / (
        anchors["cantidad"] * anchors["brazo_min_mm"]
    )
    max_force = anchors["precarga_por_tornillo_N"] + increment
    return {
        "elementos": rows,
        "anclajes_base": {
            "envolvente_traccion_total_N": force,
            "envolvente_momento_Nmm": moment,
            "incremento_max_N": increment,
            "sigma_max_MPa": max_force / anchors["area_resistente_mm2"],
            "reserva_cierre_N": anchors["precarga_por_tornillo_N"] - increment,
            "Rp02_requerido_MPa": anchors["Rp02_requerido_MPa"],
            "condicion": "Estas envolventes deben contener las reacciones de cada caso. Mesa rígida es condición de contorno de estudio; ni sus ranuras ni sus tuercas se certifican con este cálculo.",
        },
    }


def preload_and_incremental(
    stations, torsions, setup, part, steel, study, definition, revised, j_factor,
    flange_override=None,
):
    """Preserve applied preload when an actuator is mechanically locked."""
    from calcular_rigidez_amarres import crank_clamps, head_clamps, sampling_contacts

    locators, clamps = sampling_contacts(setup)
    head = setup["familia"] == "amarres_culata"
    util = study["culata_util" if head else "ciguenal_util"]
    if revised and head:
        util = dict(util)
        util["apriete_opuesto_primario_N"] = definition["construccion"]["revision_culata"]["precarga_contrapunto_primario_N"]
    loads = head_clamps(locators, clamps, util) if head else crank_clamps(clamps, util)
    stiffness, contact_map, reference, compliance = elastic_fixture(
        stations, torsions, setup, part, steel, definition, revised, j_factor
    )
    force = np.zeros(len(stations) * 6)
    for point, vector in loads:
        force += point_matrix(stations, point).T @ vector
    if revised and head:
        for row in contact_map[6:]:
            coaxial = (
                definition["construccion"]["revision_culata"]["apoyos_adicionales"][
                    "precarga_brida_coaxial_N"
                ]
                if flange_override is None
                else flange_override
            )
            force += coaxial * row
    initial = np.linalg.solve(stiffness, force)
    initial_reactions = np.array([entry["k_N_mm"] for entry in compliance]) * (
        contact_map @ initial
    )
    height_sensitivity = None
    if revised and head:
        height_loads = np.array(
            [
                entry["k_N_mm"] * row
                for entry, row in zip(compliance[6:], contact_map[6:], strict=True)
            ]
        ).T
        heights = np.linalg.solve(stiffness, height_loads)
        reaction_heights = np.array([entry["k_N_mm"] for entry in compliance])[
            :, None
        ] * (contact_map @ heights)
        reaction_heights[6:] -= np.diag([entry["k_N_mm"] for entry in compliance[6:]])
        height_sensitivity = {
            "u_por_error_altura": heights,
            "R_por_error_altura": reaction_heights,
            "error_mm": 0.002,
        }
    loaded = stiffness.copy()
    locked = []
    if revised:
        for clamp in clamps:
            normal = np.asarray(clamp["normal_exterior"])
            row = normal @ point_matrix(stations, clamp["punto_mm"])
            spring = fixture_compliance(
                "culata" if head else "ciguenal",
                True,
                steel,
                part,
                6,
                normal,
                definition,
            )
            loaded += spring["k_N_mm"] * np.outer(row, row)
            locked.append(
                {
                    "punto_mm": clamp["punto_mm"],
                    "normal": normal,
                    "map": row,
                    "k": spring["k_N_mm"],
                    "tipo": clamp["tipo"],
                }
            )
    # Increments use locked K; initial preload is solved before locking.
    return (
        loaded,
        initial,
        contact_map,
        reference,
        compliance,
        initial_reactions,
        locked,
        height_sensitivity,
    )


def face_points(stations, setup, name):
    """Nominal face point cloud for a reduced beam, not invented CAD surfaces."""
    low, high = setup["cuerpo"]["envolvente_mm"]
    if "lateral" in name:
        normal = np.array([0, 1 if "+Y" in name else -1, 0], dtype=float)
        level = high[1] if "+Y" in name else low[1]
        points = [
            [x, level, z]
            for x in np.linspace(stations[0]["x"], stations[-1]["x"], 31)
            for z in np.linspace(low[2], high[2], 3)
        ]
        planar = [[point[0], point[2]] for point in points]
    elif "distribucion" in name:
        normal = np.array([-1, 0, 0], dtype=float)
        points = [
            [low[0], y, z]
            for y in np.linspace(low[1], high[1], 7)
            for z in np.linspace(low[2], high[2], 5)
        ]
        planar = [[point[1], point[2]] for point in points]
    else:
        normal = np.array(
            [0, 0, -1 if "inferior" in name or "guias" in name else 1], dtype=float
        )
        level = low[2] if normal[2] < 0 else high[2]
        points = [
            [x, y, level]
            for x in np.linspace(stations[0]["x"], stations[-1]["x"], 31)
            for y in np.linspace(low[1], high[1], 3)
        ]
        planar = [[point[0], point[1]] for point in points]
    return points, np.asarray(planar), normal


def head_cases_obsolete(definition, study, sampling, torsions, allowances):
    """All six head setups: simultaneous loads, springback and contact opening."""
    from calcular_rigidez_amarres import x_stations

    part = study["materiales_hipotesis"]["aluminio"]
    steel = study["materiales_hipotesis"]["acero"]
    util = study["culata_util"]
    fn = util["FS_cargas"] * util["corte_normal_N"]
    ft = util["FS_cargas"] * util["corte_tangencial_N"]
    moment = util["FS_cargas"] * util["momento_adicional_Nm"] * 1000
    output = []
    for setup in sampling["contactos"]:
        if setup["familia"] != "amarres_culata":
            continue
        name = setup["montaje"]
        state = definition["culata"]["estados"][name]
        stations = x_stations(sampling["secciones"][state], None)
        points, planar, normal = face_points(stations, setup, name)
        criterion = "CUL_caras_parciales_perfil_total"
        if name in definition["culata"]["caras"]:
            criterion = definition["culata"]["caras"][name]["criterio"]
        variants = []
        for revised, j_factor in ((False, 1), (True, 1), (True, 0.5)):
            (
                stiffness,
                initial,
                contact_map,
                reference,
                compliance,
                reactions,
                locked,
                heights,
            ) = preload_and_incremental(
                stations,
                torsions[state],
                setup,
                part,
                steel,
                study,
                definition,
                revised,
                j_factor,
            )
            field = np.array(
                [
                    normal @ relative_point(stations, point, reference)
                    for point in points
                ]
            )
            plane = np.column_stack((np.ones(len(planar)), planar))
            field_flat = field - plane @ np.linalg.lstsq(plane, field, rcond=None)[0]
            warp_gradient = np.zeros(len(initial))
            warp_pv = 0.0
            if abs(normal[0]) > 0.9:
                length = stations[1]["x"] - stations[0]["x"]
                warp_gradient[[3, 9]] = [-1 / length, 1 / length]
                warp_pv = max(
                    row["alabeo_no_plano_pv_mm2"] for row in torsions[state][:2]
                )
            # A face includes voids. This rectangular envelope does not claim
            # every point is material; it bounds the section model on that face.
            maximum = {"valor_mm": 0.0}
            max_relative = 0.0
            min_reaction = float(np.min(reactions))
            max_reaction = float(np.max(reactions))
            min_locked = math.inf
            residual = 0.0
            response_by_point = {}
            for point in points[::3]:
                load = np.column_stack(
                    (
                        point_matrix(stations, point).T,
                        rotation_matrix(stations, point[0]).T,
                    )
                )
                responses = np.linalg.solve(stiffness, load)
                response_by_point[tuple(point)] = responses
                residual = max(
                    residual,
                    float(
                        np.linalg.norm(stiffness @ responses - load)
                        / np.linalg.norm(load)
                    ),
                )
                flat, preload_flat, increment = variation_envelope(
                    field_flat, initial, responses, fn, ft, moment, normal
                )
                if warp_pv:
                    warp_total, warp_load = scalar_envelope(
                        np.array([warp_gradient @ initial]),
                        np.array([warp_gradient @ responses]),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    flat += warp_pv * float(warp_total[0])
                    preload_flat += warp_pv * abs(float(warp_gradient @ initial))
                    increment += warp_pv * float(warp_load[0])
                if flat > maximum["valor_mm"]:
                    maximum = {
                        "valor_mm": flat,
                        "solo_precarga_mm": preload_flat,
                        "incremento_cargas_mm": increment,
                        "punto_corte_mm": point,
                    }
                relative, _ = scalar_envelope(
                    field @ initial, field @ responses, fn, ft, moment, normal
                )
                max_relative = max(max_relative, float(np.max(relative)))
                increment_reactions = np.array(
                    [entry["k_N_mm"] for entry in compliance]
                )[:, None] * (contact_map @ responses)
                _, radius = scalar_envelope(
                    reactions, increment_reactions, fn, ft, moment, normal
                )
                min_reaction = min(min_reaction, float(np.min(reactions - radius)))
                max_reaction = max(max_reaction, float(np.max(reactions + radius)))
                for closure in locked:
                    kind = next(
                        entry["definicion_original"].get("tipo")
                        for entry in setup["contactos"]
                        if entry["definicion_original"]["punto_mm"]
                        == closure["punto_mm"]
                    )
                    preload = {
                        "lateral": 3000,
                        "axial": 2000,
                        "opuesto_primario": 2500,
                    }[kind]
                    _, change = scalar_envelope(
                        np.array([preload]),
                        np.array([-closure["k"] * closure["map"] @ responses]),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    min_locked = min(min_locked, float(preload - change[0]))
            # A true local flatness: plane residual over each <=100 mm X patch.
            # A slope in mm/100 mm is not substituted for form deviation.
            local = 0.0
            xs = np.asarray(points)[:, 0]
            if "distribucion" not in name:
                for start in np.unique(xs):
                    selected = (xs >= start) & (xs <= start + 100.0)
                    if np.sum(selected) < 6:
                        continue
                    local_plane = np.column_stack(
                        (np.ones(selected.sum()), planar[selected])
                    )
                    local_field = (
                        field[selected]
                        - local_plane
                        @ np.linalg.lstsq(local_plane, field[selected], rcond=None)[0]
                    )
                    for point in points[::6]:
                        load = np.column_stack(
                            (
                                point_matrix(stations, point).T,
                                rotation_matrix(stations, point[0]).T,
                            )
                        )
                        responses = response_by_point[tuple(point)]
                        value, _, _ = variation_envelope(
                            local_field, initial, responses, fn, ft, moment, normal
                        )
                        local = max(local, value)
            area = math.pi * 6**2
            height_shape = 0.0
            if heights is not None:
                effect = field_flat @ heights["u_por_error_altura"]
                height_shape = heights["error_mm"] * float(
                    np.max(
                        np.sum(np.abs(effect[:, None, :] - effect[None, :, :]), axis=-1)
                    )
                )
                if warp_pv:
                    height_shape += (
                        heights["error_mm"]
                        * warp_pv
                        * float(
                            np.sum(
                                np.abs(warp_gradient @ heights["u_por_error_altura"])
                            )
                        )
                    )
                reserve_height = heights["error_mm"] * np.sum(
                    np.abs(heights["R_por_error_altura"]), axis=1
                )
                min_reaction -= float(np.max(reserve_height))
                max_reaction += float(np.max(reserve_height))
            punch = flat_punch(
                max_reaction, 6, part["E_MPa"], part["nu"], steel["E_MPa"], steel["nu"]
            )
            min_contact = min(min_reaction, min_locked) if locked else min_reaction
            variants.append(
                {
                    "util": "UTIL-CUL-02" if revised else "UTIL-CUL-01",
                    "factor_J_sensibilidad": j_factor,
                    "cara_envolvente_modelo": "Rectángulo de la envolvente nominal; solo componente de viga con torsión/alabeo libre.",
                    "forma_residual": maximum,
                    "forma_mas_errores_altura_cota_mm": maximum["valor_mm"]
                    + height_shape,
                    "aportacion_errores_altura_2micras_mm": height_shape,
                    "max_desplazamiento_relativo_mm": max_relative,
                    "planitud_local_ventana100mm_mm": local,
                    "criterio": criterion,
                    "cuota_mm": allowances[criterion]["cuota"],
                    "componente_viga_en_cuota": maximum["valor_mm"]
                    <= allowances[criterion]["cuota"],
                    "reacciones_precarga_N": reactions.tolist(),
                    "reaccion_min_casos_N": min_reaction,
                    "reaccion_max_casos_N": max_reaction,
                    "cierre_min_contrapuntos_bloqueados_N": min_locked
                    if locked
                    else None,
                    "sin_apertura_en_envolvente": min_contact > 0,
                    "presion_media_boton_max_MPa": max_reaction / area,
                    "punzon_liso_boton_max": punch,
                    "componentes_flexibilidad_contactos": compliance,
                    "descarga": "Tras mecanizar cargado, el retorno elástico del modelo tiene el signo opuesto a u_precarga+u_corte; se comparan los mismos residuos respecto de referencias. No se equipara asentamiento plástico/rugoso a resorte lineal.",
                    "residuo_relativo_equilibrio_elastico": residual,
                    "conformidad_3d": False,
                }
            )
        output.append(
            {
                "montaje": name,
                "estado": state,
                "caras": setup["cuerpo"]["caras"],
                "casos": variants,
            }
        )
    return output


def crank_lands(definition, state):
    """Exact cylindrical face extents, retaining every distinct journal."""
    output = []
    for face in definition["geometria_torsion"]["cilindros_funcionales"][state]:
        axis = np.asarray(face["direccion_eje"])
        origin = np.asarray(face["origen_eje_mm"])
        length = np.ptp(face["intervalo_axial_mm"])
        radius = face["radio_mm"]
        if (
            abs(axis[0]) < 0.999
            or not 29 < radius < 35.1
            or length < 15
            or abs(origin[1]) > 0.01
        ):
            continue
        if min(abs(origin[2] - nominal) for nominal in [0, -44, 44]) > 0.01:
            continue
        xs = sorted(origin[0] + axis[0] * np.asarray(face["intervalo_axial_mm"]))
        output.append(
            {
                "cara_indice_0": face["cara_indice_0"],
                "x0": float(xs[0]),
                "x1": float(xs[1]),
                "x": float(np.mean(xs)),
                "y": float(origin[1]),
                "z": float(origin[2]),
                "radio_mm": radius,
                "longitud_mm": float(length),
            }
        )
    return sorted(output, key=lambda item: item["x"])


def phase_shoe_stiffness(definition, steel, radius):
    """Positive normal drive, with bar/joint/base and concave Hertz contact."""
    from calcular_rigidez_amarres import hertz_line

    phase = definition["construccion"]["revision_ciguenal"]["fase"]
    e, nu = steel["E_MPa"], steel["nu"]
    g = e / (2 * (1 + nu))
    j = 0.140577014955 * phase["lado_barra_mm"] ** 4
    arm = phase["brazo_mm"]
    k_bar = g * j / phase["longitud_barra_mm"] / arm**2
    load_max = phase["precarga_N"] + 88000 / arm
    shoe_radius = radius + phase["radio_cavidad_menos_radio_pieza_mm"]
    effective_radius = 1 / (1 / radius - 1 / shoe_radius)
    contact = hertz_line(
        load_max, effective_radius, phase["longitud_contacto_mm"], e, nu
    )
    # The line-contact approach depends on the finite body's remote datum.
    # Preserve an explicit sensitivity using the +/- reference term.
    delta = contact["delta_mm"] + contact["incertidumbre_referencia_mm"]
    k_contact_secant = load_max / delta
    k_joint = flat_punch(1, 40, e, nu, e, nu)["k_N_mm"]
    k_base = 8400000.0
    k = series(k_bar, k_contact_secant, k_joint, k_base)
    return {
        "k_N_mm": k,
        "k_barra_N_mm": k_bar,
        "k_contacto_cota_estudio_N_mm": k_contact_secant,
        "k_pie_N_mm": k_joint,
        "k_base_N_mm": k_base,
        "J_barra_mm4": j,
        "carga_contacto_max_N": load_max,
        "radio_equivalente_mm": effective_radius,
        "hertz": contact,
        "geometria_contacto": "Cavidad cóncava Rpieza+1mm, L10mm. Geometría propuesta, accesibilidad/transferencia aún requieren CAD.",
        "giro_por_delta_contacto_y_barra_grados": math.degrees((88000 / arm) / k / arm),
        "capacidad_friccion_2300N_dos_caras_Nm": 2 * 0.15 * 2300 * radius / 1000,
        "transmision": "Reacción normalY a brazo44mm; el par no lo transmite la fricción.",
    }


def web_drive(definition, state, target, steel):
    """Two opposite CAD normals on an adjacent web; no contact on cut journal."""
    from calcular_rigidez_amarres import hertz_line

    by_x = {}
    for face in definition["geometria_torsion"]["accionamientos_almas"][state]:
        for contact in face["candidatos_contacto"]:
            normal = contact["normal_exterior"]
            if abs(normal[2]) > 1e-6 or abs(abs(normal[1]) - 1) > 1e-6:
                continue
            by_x.setdefault(round(face["x_contacto_mm"], 5), []).append(
                {**contact, "cara_indice_0": face["cara_indice_0"]}
            )
    options = []
    for x, contacts in by_x.items():
        if len(contacts) != 2:
            continue
        z_pair = contacts[0]["punto_mm"][2] * contacts[1]["punto_mm"][2]
        same_web = z_pair > 0 and abs(
            abs(contacts[0]["punto_mm"][2]) - abs(contacts[1]["punto_mm"][2])
        ) <= 0.05
        opposite_arms = (
            contacts[0]["brazo_torsor_con_signo_mm"]
            * contacts[1]["brazo_torsor_con_signo_mm"]
            < 0
        )
        if same_web and opposite_arms:
            options.append((x, contacts))
    if not options:
        raise ValueError("No valid opposing web drive surfaces")
    x, contacts = min(options, key=lambda entry: abs(entry[0] - target["x"]))
    geometry = definition["construccion"]["fase_almas_ciguenal"]
    lever = min(abs(contact["brazo_torsor_con_signo_mm"]) for contact in contacts)
    e, nu = steel["E_MPa"], steel["nu"]
    preload = geometry["precarga_por_lado_N"]
    max_force = preload + 88000 / (2 * lever)
    radius_eff = 1 / (1 / 15 - 1 / geometry["radio_cavidad_zapata_mm"])
    hertz = hertz_line(max_force, radius_eff, geometry["longitud_contacto_mm"], e, nu)
    sensitivity = []
    for cavity in (15.5, 16.0, 16.5):
        equivalent_radius = 1 / (1 / 15 - 1 / cavity)
        probe = hertz_line(
            max_force, equivalent_radius, geometry["longitud_contacto_mm"], e, nu
        )
        sensitivity.append(
            {
                "radio_cavidad_mm": cavity,
                "R_estrella_mm": equivalent_radius,
                "delta_mm": probe["delta_mm"],
                "p0_MPa": probe["p0_MPa"],
                "k_secante_N_mm": probe["k_N_mm"],
            }
        )
    spans = [
        abs(face["intervalo_axial_mm"][1] - face["intervalo_axial_mm"][0])
        for face in definition["geometria_torsion"]["accionamientos_almas"][state]
        if abs(face["x_contacto_mm"] - x) < 1e-6
    ]
    web_span = min(spans) if spans else None
    margin = (
        None
        if web_span is None
        else (web_span - geometry["longitud_contacto_mm"]) / 2
    )
    # Closed-contact conservative secant at1N includes the uncertain remote
    # datum term. It is not a measured rough-contact stiffness.
    small = hertz_line(1, radius_eff, geometry["longitud_contacto_mm"], e, nu)
    k_contact = 1 / (small["delta_mm"] + small["incertidumbre_referencia_mm"])
    k_rod = (
        e
        * math.pi
        * geometry["portazapata_diametro_mm"] ** 2
        / (4 * geometry["longitud_elastica_mm"])
    )
    height = geometry["altura_eje_sobre_base_mm"] + contacts[0]["punto_mm"][2]
    inertia = (
        geometry["montantes_seccion_X_Y_mm"][0]
        * geometry["montantes_seccion_X_Y_mm"][1] ** 3
        / 12
    )
    k_post = 3 * e * inertia / height**3
    e_star = e / (2 * (1 - nu**2))
    k_foot_rotation = (
        8 / 3 * e_star * geometry["pie_radio_contacto_mm"] ** 3
    ) / height**2
    b, t, span = geometry["banda_base_mm"]
    k_base_rotation = (12 * e * b * t**3 / 12 / span) / height**2
    k = series(k_contact, k_rod, k_post, k_foot_rotation, k_base_rotation)
    contact_hertz_radius = hertz["b_mm"] / 15
    return {
        "id": geometry["id"],
        "x_alma_mm": x,
        "contactos": contacts,
        "brazo_efectivo_mm": lever,
        "distancia_alma_corte_mm": abs(x - target["x"]),
        "k_N_mm_por_lado": k,
        "k_contacto_estudio_N_mm": k_contact,
        "k_portazapata_N_mm": k_rod,
        "k_montante_N_mm": k_post,
        "k_giro_pie_equivalente_N_mm": k_foot_rotation,
        "k_giro_banda_equivalente_N_mm": k_base_rotation,
        "altura_real_montante_mm": height,
        "Hertz_fuerza_max": hertz,
        "R_estrella_nominal_mm": radius_eff,
        "sensibilidad_R15_R16": sensitivity,
        "intervalo_axial_alma_mm": web_span,
        "margen_contacto_por_lado_mm": margin,
        "semiancho_contacto_angular_grados": math.degrees(contact_hertz_radius),
        "precarga_por_lado_N": preload,
        "fuerza_max_por_par_mayorado_N": max_force,
        "presion_limite_elegida_MPa": 500,
        "presion_Hertz_en_limite": hertz["p0_MPa"] <= 500,
        "giro_util_solo_T_grados": math.degrees(88000 / (2 * k * lever**2)),
        "sigma_compresion_rodillo_MPa": max_force / (math.pi * 14**2 / 4),
        "sigma_montante_MPa": 6 * max_force * height / (60 * 140**2),
        "reserva_cierre_pie_sin_mesa_MPa": 4 * 45000 / (math.pi * 60**2)
        - 4 * max_force * height / (math.pi * 60**3),
        "referencia": geometry["referencia"],
        "contacto_no_sobre_munequilla": True,
        "limite": "Cilindro exteriorD14L30 libre comprobado; no es ensamblaje completo CAD ni cálculo local3D del alma. Pie sin abrir y mesa rígida son condiciones de estudio.",
    }


def torsion_path(torsions, start, end, torque, steel, j_factor=1):
    """Integrate compliance of linearly varying CAD J, free Saint-Venant warp."""
    low, high = sorted([start, end])
    shear = steel["E_MPa"] / (2 * (1 + steel["nu"]))
    angle = 0.0
    for first, last in itertools.pairwise(torsions):
        a, b = max(first["x_mm"], low), min(last["x_mm"], high)
        if b <= a:
            continue
        ja, jb = (
            np.interp(
                [a, b],
                [first["x_mm"], last["x_mm"]],
                [first["J_estudio_mm4"], last["J_estudio_mm4"]],
            )
            * j_factor
        )
        integral = (
            (b - a) * math.log(jb / ja) / (jb - ja)
            if abs(jb / ja - 1) > 1e-8
            else (b - a) / ((ja + jb) / 2)
        )
        angle += torque / shear * integral
    return math.degrees(angle)


def generated_journal_profile(stations, target, initial, reference, responses, fn, ft, torque):
    """Springback of a nominal circular cutter path, with an explicit load law.

    The cutting force is radial and rotates with the angular cutting position;
    its equivalent wrench is specified at the main X axis. Fixed rigid motion
    is removed by the final circle fit, never counted directly as roundness.
    The section beam has no local 3D diametric compression, reported separately.
    """
    from mecanica_secciones_amarres import fit_circle_metrics

    meshes = []
    for count in [64, 128]:
        worst = {"redondez_pv_mm": 0.0}
        diameter_max = 0.0
        for axial_sign, radial_sign, torque_sign in itertools.product([-1, 1], repeat=3):
            points = []
            for angle in np.linspace(0, 2 * math.pi, count, endpoint=False):
                radial = np.array([math.cos(angle), math.sin(angle)])
                point = [target["x"], *(np.array([target["y"], target["z"]]) + target["radio_mm"] * radial)]
                load_values = np.r_[axial_sign * fn, radial_sign * ft * radial, torque_sign * torque, 0, 0]
                displacement = relative_point(stations, point, reference) @ initial + point_matrix(stations, point) @ responses @ load_values
                points.append(np.array(point[1:]) - displacement[1:] - [target["y"], target["z"]])
            metrics = fit_circle_metrics(points, target["radio_mm"])
            diameter_max = max(diameter_max, abs(metrics["cambio_diametro_mm"]))
            if metrics["redondez_pv_mm"] >= worst["redondez_pv_mm"]:
                worst = metrics
        meshes.append({"puntos": count, "diametro_error_abs_max_mm": diameter_max, **worst})
    return {"mallas": meshes, "redondez_generacion_componente_mm": meshes[-1]["redondez_pv_mm"],
            "diametro_generacion_componente_mm": meshes[-1]["diametro_error_abs_max_mm"],
            "ley_de_carga": "Ftransversal radial de magnitud fija, rotando con la posición angular de corte; Fax y Tx constantes por contorno, ambos signos. Fuerza y par equivalentes referidos al eje principal, sin duplicar brazo44.",
            "limite": "Componente de error generado al cortar en marco máquina y descargar. No incluye ovalización local3D ni demuestra esa historia real de esfuerzo. Traslación de centro constante desaparece del ajuste de círculo.",
            "conformidad_redondez": False}


def crank_cases(definition, study, sampling, torsions, allowances):
    """Both crank states with axial, transverse and torsional load simultaneous."""
    from calcular_rigidez_amarres import x_stations

    steel = study["materiales_hipotesis"]["acero"]
    util = study["ciguenal_util"]
    fn = util["FS_cargas"] * util["fuerza_axial_servicio_N"]
    ft = util["FS_cargas"] * util["fuerza_transversal_servicio_N"]
    moment = [util["FS_cargas"] * util["torque_Nm"] * 1000, 0, 0]
    normal = [1, 0, 0]
    output = []
    for setup in sampling["contactos"]:
        if setup["familia"] != "amarres_ciguenal":
            continue
        state = definition["ciguenal"]["estados"][setup["montaje"]]
        stations = x_stations(sampling["secciones"][state], None)
        lands = crank_lands(definition, state)
        main = [land for land in lands if abs(land["z"]) < 1]
        datums = [
            min(main, key=lambda land: abs(land["x"] - x)) for x in util["apoyos_x_mm"]
        ]
        intermediate = [land for land in main if land not in datums]
        targets = [
            land for land in lands if -610 < land["x"] < -110 and land not in datums
        ]
        variants = []
        for revised, j_factor in ((False, 1), (True, 1), (True, 0.5)):
            (
                base,
                initial,
                locator_map,
                reference,
                compliance,
                reactions,
                locked,
                _heights,
            ) = preload_and_incremental(
                stations,
                torsions[state],
                setup,
                steel,
                steel,
                study,
                definition,
                revised,
                j_factor,
            )
            cases = []
            for target in targets:
                stiffness = base.copy()
                active = (
                    [land for land in intermediate if land is not target]
                    if revised
                    else []
                )
                steady_contacts = []
                lunette_preload = definition["construccion"]["revision_ciguenal"][
                    "precarga_luneta_por_contacto_N"
                ]
                for land in active:
                    # Two opposed shoes for each transverse direction. Equal
                    # preloads cancel in the beam resultant. Local distortion
                    # is assessed with the same preload, not with the cutting force.
                    for direction in [1, 2]:
                        point = [land["x"], 0, 0]
                        row = point_matrix(stations, point)[direction]
                        spring = fixture_compliance(
                            "ciguenal",
                            True,
                            steel,
                            steel,
                            6,
                            np.eye(3)[direction],
                            definition,
                        )
                        k = spring["k_N_mm"]
                        stiffness += 2 * k * np.outer(row, row)
                        steady_contacts.append((row, k))
                phase = None
                if revised and abs(target["z"]) > 1:
                    phase = web_drive(definition, state, target, steel)
                    stiffness -= compliance[5]["k_N_mm"] * np.outer(
                        locator_map[5], locator_map[5]
                    )
                    for closure in locked:
                        if closure["tipo"] == "fase_opuesta":
                            stiffness -= closure["k"] * np.outer(
                                closure["map"], closure["map"]
                            )
                    for contact in phase["contactos"]:
                        row = np.asarray(contact["normal_exterior"]) @ point_matrix(
                            stations, contact["punto_mm"]
                        )
                        stiffness += phase["k_N_mm_por_lado"] * np.outer(row, row)
                point = [target["x"], target["y"], target["z"]]
                load = np.column_stack(
                    (
                        point_matrix(stations, [point[0], 0, 0]).T,
                        rotation_matrix(stations, point[0]).T,
                    )
                )
                responses = np.linalg.solve(stiffness, load)
                relative = relative_point(stations, point, reference)
                center_bound, _ = scalar_envelope(
                    relative @ initial,
                    point_matrix(stations, point) @ responses,
                    fn,
                    ft,
                    moment,
                    normal,
                )
                dy, dz = center_bound[1:]
                eccentricity = max(
                    float(dz), math.hypot(44 + float(dz), float(dy)) - 44
                )
                phase_error = (
                    math.degrees(math.atan2(float(dy), max(44 - float(dz), 1e-9)))
                    if abs(target["z"]) > 1
                    else None
                )
                # The axial deviation of the section is not its non-planar warp.
                # Saint-Venant non-planar warping is theta' * omega, reported as
                # a separate axial contribution near faces/webs.
                nearest_t = min(
                    torsions[state], key=lambda row: abs(row["x_mm"] - target["x"])
                )
                warp = (
                    moment[0]
                    / (
                        steel["E_MPa"]
                        / (2 * (1 + steel["nu"]))
                        * nearest_t["J_estudio_mm4"]
                        * j_factor
                    )
                    * nearest_t["alabeo_no_plano_pv_mm2"]
                )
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
                moving_loads = np.column_stack(
                    [
                        np.column_stack(
                            (
                                point_matrix(stations, [p[0], 0, 0]).T,
                                rotation_matrix(stations, p[0]).T,
                            )
                        )
                        for p in axis_points
                    ]
                )
                moving_responses = np.linalg.solve(stiffness, moving_loads)
                residuals = []
                for direction in [1, 2]:
                    field = np.array(
                        [
                            relative_point(stations, p, reference)[direction]
                            for p in axis_points
                        ]
                    )
                    pre_values = field @ initial
                    cut_values = np.array(
                        [
                            point_matrix(stations, p)[direction]
                            @ moving_responses[:, 6 * i : 6 * i + 6]
                            for i, p in enumerate(axis_points)
                        ]
                    )
                    pre_values -= (
                        design @ np.linalg.lstsq(design, pre_values, rcond=None)[0]
                    )
                    cut_values -= (
                        design @ np.linalg.lstsq(design, cut_values, rcond=None)[0]
                    )
                    value, _, _ = field_variation(
                        pre_values, cut_values, fn, ft, moment, normal
                    )
                    residuals.append(value)
                cylinder_axis = 2 * math.hypot(*residuals)
                reaction_transfer = np.asarray(
                    [entry["k_N_mm"] for entry in compliance]
                )[:, None] * (locator_map @ responses)
                active_reactions = reactions.copy()
                if phase:
                    active_reactions[5] = 0
                    reaction_transfer[5] = 0
                _, reaction_change = scalar_envelope(
                    active_reactions, reaction_transfer, fn, ft, moment, normal
                )
                min_active_reaction = float(
                    np.min(
                        (active_reactions - reaction_change)[:5]
                        if phase
                        else active_reactions - reaction_change
                    )
                )
                min_steady = math.inf
                for row, k in steady_contacts:
                    _, change = scalar_envelope(
                        np.zeros(1),
                        np.array([k * row @ responses]),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    min_steady = min(min_steady, lunette_preload - float(change[0]))
                phase_min = None
                if phase:
                    phase_min = math.inf
                    for contact in phase["contactos"]:
                        row = np.asarray(contact["normal_exterior"]) @ point_matrix(
                            stations, contact["punto_mm"]
                        )
                        _, phase_change = scalar_envelope(
                            np.zeros(1),
                            np.array([phase["k_N_mm_por_lado"] * row @ responses]),
                            fn,
                            ft,
                            moment,
                            normal,
                        )
                        phase_min = min(
                            phase_min,
                            phase["precarga_por_lado_N"] - float(phase_change[0]),
                        )
                lateral = None
                if phase:
                    net = 0.0
                    for contact in phase["contactos"]:
                        row = np.asarray(contact["normal_exterior"]) @ point_matrix(
                            stations, contact["punto_mm"]
                        )
                        # Compression pushes the part opposite the outward normal.
                        net = net - contact["normal_exterior"][1] * (
                            phase["k_N_mm_por_lado"] * row
                        )
                    _, lateral_radius = scalar_envelope(
                        np.zeros(1),
                        np.atleast_2d(net @ responses),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    lateral = {
                        "precarga_resultante_Y_N": 0.0,
                        "incremento_max_N": float(lateral_radius[0]),
                        "sentidos_par": "La envolvente usa los dos signos de Tx, de Fax y de la fuerza transversal.",
                        "equilibrio": "La diferencia de las dos zapatas es fuerza lateral de la viga, junto con las V y el resto de cargas.",
                    }
                generation = generated_journal_profile(stations, target, initial, reference, responses, fn, ft, moment[0])
                finish = None
                if revised:
                    pre_center = relative @ initial
                    _, center_increment = scalar_envelope(np.zeros(3), point_matrix(stations, point) @ responses, fn, ft, moment, normal)
                    def position_ok(factor):
                        by, bz = np.abs(pre_center[1:]) + factor * center_increment[1:]
                        er = max(float(bz), math.hypot(44 + float(bz), float(by)) - 44)
                        ep = math.degrees(math.atan2(float(by), max(44 - float(bz), 1e-9)))
                        return er <= allowances["CIG_excentricidad"]["cuota"] and ep <= allowances["CIG_error_fase"]["cuota"]
                    upper = 1.0
                    if abs(target["z"]) > 1:
                        if not position_ok(0):
                            upper = 0.0
                        else:
                            lo, hi = 0.0, 1.0
                            for _ in range(40):
                                mid = (lo + hi) / 2
                                if position_ok(mid):
                                    lo = mid
                                else:
                                    hi = mid
                            upper = lo
                    for value, quota in [(generation["redondez_generacion_componente_mm"], allowances["CIG_redondez"]["cuota"]), (generation["diametro_generacion_componente_mm"], allowances["CIG_apoyos_diametro"]["cuota"]), (cylinder_axis, allowances["CIG_cilindricidad"]["cuota"])]:
                        if value > 1e-14:
                            upper = min(upper, quota / value)
                    factor = 0.8 * max(min(upper, 1), 0)
                    generated_finish = generated_journal_profile(stations, target, initial, reference, responses, factor * fn, factor * ft, factor * moment[0])
                    finish = {"factor_estudio_con_margen20porciento": factor,
                              "Ftransversal_mayorada_N": factor * ft, "Faxial_mayorada_N": factor * fn, "par_mayorado_Nm": factor * moment[0] / 1000,
                              "generacion_contorno": generated_finish,
                              "limite": "Propuesta condicional de acabado calculada en componente de viga y ley radial de corte declarada; no sustituye ovalización local3D, restricción de alabeo, medición de fuerzas o transferencia. No se declara límite operativo validado."}
                cases.append(
                    {
                        "objetivo": target,
                        "desplazamiento_centro_cota_xyz_mm": center_bound.tolist(),
                        "variacion_excentricidad_cota_mm": eccentricity
                        if abs(target["z"]) > 1
                        else None,
                        "error_fase_cota_grados": phase_error,
                        "cilindricidad_solo_linea_eje_cota_mm": cylinder_axis,
                        "alabeo_SaintVenant_axial_pv_mm": warp,
                        "reaccion_min_localizadores_N": min_active_reaction,
                        "reaccion_max_localizadores_N": float(
                            np.max(active_reactions + reaction_change)
                        ),
                        "reserva_lunetas_N": min_steady if steady_contacts else None,
                        "reserva_contacto_fase_N": phase_min,
                        "fuerza_lateral_zapatas": lateral,
                        "sin_apertura": min(
                            min_active_reaction,
                            min_steady,
                            phase_min if phase_min is not None else math.inf,
                        )
                        > 0,
                        "lunetas_activas_x_mm": [land["x"] for land in active],
                        "fase_positiva": phase,
                        "giro_SV_ruta_remota_desde_x610_grados": torsion_path(
                            torsions[state],
                            -610,
                            target["x"],
                            moment[0],
                            steel,
                            j_factor,
                        ),
                        "giro_SV_alma_a_corte_grados": torsion_path(
                            torsions[state],
                            phase["x_alma_mm"],
                            target["x"],
                            moment[0],
                            steel,
                            j_factor,
                        )
                        if phase
                        else None,
                        "F163_contactos_retirados_durante_corte": bool(phase),
                        "generacion_contorno_bajo_corte": generation,
                        "ventana_acabado_propuesta_componente": finish,
                        "en_cuota_excentricidad_componente": eccentricity
                        <= allowances["CIG_excentricidad"]["cuota"]
                        if abs(target["z"]) > 1
                        else None,
                        "en_cuota_fase_componente": phase_error
                        <= allowances["CIG_error_fase"]["cuota"]
                        if phase_error is not None
                        else None,
                        "residuo_relativo_equilibrio": float(
                            np.linalg.norm(stiffness @ responses - load)
                            / np.linalg.norm(load)
                        ),
                        "conformidad_3d": False,
                    }
                )
            variants.append(
                {
                    "util": "UTIL-CIG-03" if revised else "UTIL-CIG-01",
                    "factor_J_sensibilidad": j_factor,
                    "reacciones_precarga_N": reactions.tolist(),
                    "casos": cases,
                }
            )
        output.append(
            {
                "montaje": setup["montaje"],
                "estado": state,
                "caras": setup["cuerpo"]["caras"],
                "casos": variants,
            }
        )
    return output


def roundness_contact_cases(definition, study, allowances):
    """Contact loads are preload/reaction, not automatically the cutting force."""
    from calcular_rigidez_amarres import hertz_line
    from mecanica_secciones_amarres import balanced_disk

    steel = study["materiales_hipotesis"]["acero"]
    e, nu = steel["E_MPa"], steel["nu"]
    output = []
    for state in ["ciguenal_preforma", "ciguenal_entrega_PCIG5C"]:
        lands = crank_lands(definition, state)
        main = min(
            (land for land in lands if abs(land["z"]) < 1),
            key=lambda land: abs(land["x"] + 610),
        )
        pin = min(
            (land for land in lands if abs(land["z"]) > 1),
            key=lambda land: abs(land["x"] + 526),
        )
        lunette = definition["construccion"]["revision_ciguenal"][
            "precarga_luneta_por_contacto_N"
        ]
        for kind, land, normal_load, length in [
            ("V90_precarga4800", main, 4800, min(36, main["longitud_mm"])),
            ("fase_opuesta_precarga2300", pin, 2300, 30),
            ("fase_positiva_concava2300", pin, 2300, 10),
            ("luneta_cuatro_contactos", main, lunette, min(30, main["longitud_mm"])),
        ]:
            radius = land["radio_mm"]
            if kind.startswith("V90"):
                centers_forces = [
                    (math.pi / 2, normal_load),
                    (-math.pi / 4, normal_load / math.sqrt(2)),
                    (-3 * math.pi / 4, normal_load / math.sqrt(2)),
                ]
            elif kind.startswith("luneta"):
                centers_forces = [
                    (index * math.pi / 2, normal_load) for index in range(4)
                ]
            else:
                centers_forces = [(0, normal_load), (math.pi, normal_load)]
            contacts, hertz = [], []
            for angle, force in centers_forces:
                effective = radius * (radius + 1) if "concava" in kind else radius
                contact = hertz_line(force, effective, length, e, nu)
                contacts.append((angle, force / length, contact["b_mm"] / radius))
                hertz.append(contact)
            for plane in ["stress", "strain"]:
                meshes = [
                    balanced_disk(radius, e, nu, contacts, plane, n_theta=n, n_radial=r)
                    for n, r in [(96, 16), (192, 24), (256, 32)]
                ]
                change = abs(
                    meshes[-1]["redondez_pv_mm"] / meshes[-2]["redondez_pv_mm"] - 1
                )
                # Keep an explicit convergence flag. Do not infer an admissible
                # cutting force by scaling preload-only or unconverged results.
                value = meshes[-1]["redondez_pv_mm"]
                diameter = abs(meshes[-1]["cambio_diametro_ajustado_mm"])
                output.append(
                    {
                        "estado": state,
                        "caso": kind,
                        "plano": plane,
                        "radio_mm": radius,
                        "longitud_contacto_mm": length,
                        "carga_contacto_N": normal_load,
                        "contactos_angulos_cargas": [list(entry) for entry in contacts],
                        "hertz_contactos": hertz,
                        "mallas": meshes,
                        "variacion_ultimo_refinamiento": change,
                        "convergencia_5porciento": change <= 0.05,
                        "redondez_modelo_mm": value,
                        "cambio_diametro_modelo_mm": diameter,
                        "cuota_redondez_mm": allowances["CIG_redondez"]["cuota"],
                        "cuota_diametro_mm": allowances["CIG_apoyos_diametro"]["cuota"],
                        "componente_precarga_en_cuota_redondez": value
                        <= allowances["CIG_redondez"]["cuota"],
                        "componente_precarga_en_cuota_diametro": diameter
                        <= allowances["CIG_apoyos_diametro"]["cuota"],
                        "uso": (
                            "Ovalización local de la muñequilla bajo la mordaza cóncava. No se adopta. No es la redondez libre de una superficie que no se está cortando."
                            if "concava" in kind
                            else "Deformación local bajo la precarga periférica de la V. No es la redondez libre de una superficie que no se está cortando bajo esa V, ni un límite de fuerza de corte."
                            if kind.startswith("V90")
                            else "Deformación local reversible por precarga periférica. Retorno de signo opuesto al descargar. No incluye fuerza de corte desequilibrada ni geometría3D entre apoyos."
                        ),
                        "adoptada": False if "concava" in kind else None,
                        "fuerza_corte_admisible_N": None,
                        "conformidad_redondez": False,
                    }
                )
    return output


def local_bore_cases(definition, study, allowances):
    """Measured local annuli and their pressure compliance, all 30 surfaces."""
    aluminum = study["materiales_hipotesis"]["aluminio"]
    output = []
    for feature in definition["geometria_torsion"]["anillos_material_culata"]:
        a = feature["radio_mm"]
        if feature["tipo"] == "distribucion":
            criterion = "CUL_caras_parciales_perfil_total"
        elif abs(a - 3) < 1e-4:
            criterion = "CUL_guias_diametro"
        else:
            criterion = (
                "CUL_cajas31_diametro"
                if abs(a - 15.5) < 1e-4
                else "CUL_cajas35_diametro"
            )
        samples = []
        for layer in feature["laminas"]:
            ligament = layer["ligamento_completo_comprobado_mm"]
            if not ligament:
                samples.append(
                    {
                        "coordenada_axial_mm": layer["coordenada_axial_mm"],
                        "calculable": False,
                        "motivo": "No se acreditó anillo completo: hueco o error booleano. No hay espesor inferido desde sonda.",
                    }
                )
                continue
            pressure = thick_ring_pressure(
                a, a + ligament, 1, aluminum["E_MPa"], aluminum["nu"]
            )
            change = pressure["cambio_diametro_mm"]
            samples.append(
                {
                    "coordenada_axial_mm": layer["coordenada_axial_mm"],
                    "calculable": True,
                    "radio_interior_mm": a,
                    "ligamento_anular_comprobado_mm": ligament,
                    "cambio_diametro_por_MPa_mm": change,
                    "presion_uniforme_agota_cuota_MPa": allowances[criterion]["cuota"]
                    / change,
                    "sigma_circunferencial_por_MPa_MPa": pressure[
                        "sigma_circunferencial_interior_MPa"
                    ],
                }
            )
        output.append(
            {
                "cara_indice_0": feature["cara_indice_0"],
                "tipo": feature["tipo"],
                "radio_mm": a,
                "eje_origen_mm": feature["origen_eje_mm"],
                "eje_direccion": feature["direccion_eje"],
                "intervalo_axial_mm": feature["intervalo_axial_mm"],
                "criterio": criterion,
                "cuota_mm": allowances[criterion]["cuota"],
                "laminas": samples,
                "modelo": "Anillo libre Lamé en tensión plana; coeficiente bajo presión radial uniforme. Tres láminas nominales, no pared mínima continua ni resistencia de toda la culata.",
                "no_confundir_cargas": "Presión radial uniforme tiene resultante vectorial cero. No se obtiene dividiendo directamente la fuerza de corte axial/transversal entre área; falta campo local del cálculo3D.",
                "diametro_coaxialidad_profundidad_cerrados": False,
            }
        )
    return output


def end_cases(definition, study, torsions, allowances):
    """Develop distinct end fixtures for raw/delivery, without borrowing phase tolerance."""
    steel = study["materiales_hipotesis"]["acero"]
    e, nu = steel["E_MPa"], steel["nu"]
    fn, transverse, torque = 1000, 2000, 88000
    expected = definition["construccion"]["extremos_ciguenal"]
    rows = []
    for state in ["ciguenal_preforma", "ciguenal_entrega_PCIG5C"]:
        features = definition["geometria_torsion"]["cilindros_funcionales"][state]
        axial = []
        for feature in features:
            axis = feature["direccion_eje"]
            origin = feature["origen_eje_mm"]
            if abs(axis[0]) < 0.999 or math.hypot(origin[1], origin[2]) > 1e-4:
                continue
            xs = sorted(origin[0] + axis[0] * np.asarray(feature["intervalo_axial_mm"]))
            axial.append({**feature, "x0": float(xs[0]), "x1": float(xs[1])})
        nose = max(
            (
                face
                for face in axial
                if 15.9 <= face["radio_mm"] <= 18.1 and face["x1"] > 50
            ),
            key=lambda face: face["x1"],
        )
        flange = min(
            (
                face
                for face in axial
                if 70 < face["radio_mm"] < 79 and face["x0"] < -640
            ),
            key=lambda face: face["x0"],
        )
        radius = nose["radio_mm"]
        length = nose["x1"] - 60
        # A 6mm axial hole is conservatively retained in both end analogs.
        inertia = math.pi * ((2 * radius) ** 4 - 6**4) / 64
        polar = 2 * inertia  # Here the proposed circular annulus has analytic J.
        area = math.pi * (radius**2 - 3**2)
        bending = transverse * length**3 / (3 * e * inertia)
        shear = transverse * length / (0.85 * e / (2 * (1 + nu)) * area)
        twist = math.degrees(torque * length / (e / (2 * (1 + nu)) * polar))
        normal_total = 80000
        pressure = normal_total / (2 * math.pi * radius * 30)
        contraction = 2 * pressure * radius * (1 - nu) / e
        mu_required = math.hypot(torque / radius, fn) / normal_total
        stress_bend = transverse * length * radius / inertia
        tau_torsion = torque * radius / polar
        vm = math.sqrt((fn / area + stress_bend + pressure) ** 2 + 3 * tau_torsion**2)
        flange_thickness = flange["x1"] - flange["x0"]
        radial_span_no_ring = flange["radio_mm"] - 32
        radial_span_ring = max(flange["radio_mm"] - 66, 0)
        strip_width = 10
        plate_i = strip_width * flange_thickness**3 / 12
        no_ring = fn * radial_span_no_ring**3 / (3 * e * plate_i)
        backed = fn * radial_span_ring**3 / (3 * e * plate_i)
        ring_area = math.pi * (72**2 - 66**2)
        ring_compression = fn * 20 / (e * ring_area)
        rows.append(
            {
                "estado": state,
                "nariz": {
                    "cara_cilindrica_0": nose["cara_indice_0"],
                    "radio_mm": radius,
                    "intervalo_real_x_mm": [nose["x0"], nose["x1"]],
                    "pinza_x_mm": [30, 60],
                    "voladizo_mm": length,
                    "voladizo_definido_mm": expected[
                        "voladizo_preforma_mm"
                        if state == "ciguenal_preforma"
                        else "voladizo_entrega_mm"
                    ],
                    "voladizo_coincide": abs(
                        length
                        - expected[
                            "voladizo_preforma_mm"
                            if state == "ciguenal_preforma"
                            else "voladizo_entrega_mm"
                        ]
                    )
                    <= 0.05,
                    "ID": "UTIL-CIG-NARIZ-01",
                    "apoyo": "Pinza partida de longitud30mm, cavidad adaptada al diámetro de este estado, pared radial20mm, carcasa80x80x50, cuatroM16 clase8.8 y empuje normal total80kN de hipótesis; tope axial positivo.",
                    "cargas_simultaneas": {
                        "axial_N": fn,
                        "transversal_N": transverse,
                        "par_Nmm": torque,
                    },
                    "flecha_flexion_mm": bending,
                    "flecha_cortante_mm": shear,
                    "giro_tramo_voladizo_grados": twist,
                    "presion_pinza_media_MPa": pressure,
                    "contraccion_diametro_pinza_mm": contraction,
                    "mu_min_transmitir_sistema_mayorado": mu_required,
                    "mu_estudio": 0.15,
                    "par_transmisible_mu015_Nm": 0.15 * normal_total * radius / 1000,
                    "par_transmisible_mu0_Nm": 0,
                    "sigma_VM_analoga_MPa": vm,
                    "Rp02_requerido_FS2_MPa": 2 * vm,
                    "sin_deslizamiento_demostrado": False,
                    "limite": "La pinza necesita coeficiente de fricción real al menos mu_min y validación de holgura/contacto. Su apoyo radial no prueba transmisión. El giro no se compara con fase de muñequillas: no hay característica de nariz con esa tolerancia. Si la operación requiere fase, esta ruta puede resultar insuficiente.",
                    "cuota_aceptacion_extremo": None,
                },
                "brida": {
                    "cara_cilindrica_0": flange["cara_indice_0"],
                    "radio_mm": flange["radio_mm"],
                    "intervalo_real_x_mm": [flange["x0"], flange["x1"]],
                    "espesor_mm": flange_thickness,
                    "ID": "UTIL-CIG-BRIDA-01",
                    "respaldo": {
                        "plano_contacto_x_mm": flange["x1"],
                        "radio_interior_mm": 66,
                        "radio_exterior_mm": 72,
                        "altura_mm": 20,
                        "datos_CAD": definition["geometria_torsion"][
                            "respaldo_brida_preforma"
                            if state == "ciguenal_preforma"
                            else "respaldo_brida_ciguenal"
                        ],
                    },
                    "tira_radial_efectiva_mm": strip_width,
                    "flecha_axial_sin_respaldo_mm": no_ring,
                    "flecha_axial_con_respaldo_mm": backed,
                    "compresion_anillo_acero_mm": ring_compression,
                    "reaccion_tangencial_positiva_a_radio59_5_N": torque / 59.5,
                    "ruta_par": "Entrega: dos pasadoresØ10 ajustados en taladros existentes a R59.5, cortante/aplastamiento. Bruto macizo: mordaza de contorno positivo sobre contrapeso próximo; no se inventan taladros existentes ni se usa anillo axial como transmisión de par.",
                    "tau_pasador_dos_D10_MPa": torque
                    / 59.5
                    / 2
                    / (math.pi * 10**2 / 4),
                    "presion_aplastamiento_pasador_MPa": torque
                    / 59.5
                    / 2
                    / (10 * flange_thickness),
                    "ruta_par_por_almas": {
                        "desde_x_mm": -640.0,
                        "hasta_x_mm": -110.0,
                        "par_Nmm": torque,
                        "giro_grados": (
                            flange_angle := torsion_path(
                                torsions[state], -640.0, -110.0, torque, steel
                            )
                        ),
                        "cuota_grados": allowances["CIG_error_fase"]["cuota"],
                        "supera_cuota": flange_angle
                        > allowances["CIG_error_fase"]["cuota"],
                        "adoptada": flange_angle
                        <= allowances["CIG_error_fase"]["cuota"],
                        "motivo": "Giro acumulado con J de las secciones entre el plano de la brida y x=-110 mm. El anillo axial no es esta ruta.",
                    },
                    "limite": "Tira radial10mm es sensibilidad de placa, no solución3D de brida. Deben incluirse junta, postes y base; apoyo anular axial no recibe automáticamente fuerzas transversales/par. Cargas completas se conservan para dimensionar rutas separadas.",
                    "cuota_aceptacion_extremo": None,
                },
            }
        )
    return rows


def field_variation(preload, transfer, fn, ft, moment, normal):
    difference = preload[:, None] - preload[None, :]
    response = transfer[:, None, :] - transfer[None, :, :]
    total, increment = scalar_envelope(difference, response, fn, ft, moment, normal)
    index = np.unravel_index(int(np.argmax(total)), total.shape)
    return float(total[index]), float(np.ptp(preload)), float(increment[index])


def head_cases(definition, study, sampling, torsions, allowances):
    """Moving cutter, fixed machine after pre-cut datum probing, all6 setups."""
    from calcular_rigidez_amarres import x_stations

    part, steel = (study["materiales_hipotesis"][key] for key in ["aluminio", "acero"])
    util = study["culata_util"]
    fn, ft = (
        util["FS_cargas"] * util["corte_normal_N"],
        util["FS_cargas"] * util["corte_tangencial_N"],
    )
    moment = util["FS_cargas"] * util["momento_adicional_Nm"] * 1000
    output = []
    for setup in sampling["contactos"]:
        if setup["familia"] != "amarres_culata":
            continue
        name = setup["montaje"]
        state = definition["culata"]["estados"][name]
        stations = x_stations(sampling["secciones"][state], None)
        points, planar, normal = face_points(stations, setup, name)
        criterion = (
            definition["culata"]["caras"]
            .get(name, {})
            .get("criterio", "CUL_caras_parciales_perfil_total")
        )
        variants = []
        documented = definition["construccion"]["revision_culata"]["apoyos_adicionales"][
            "precarga_brida_coaxial_N"
        ]
        hypothesis = definition["construccion"]["revision_culata"]["apoyos_adicionales"][
            "hipotesis_distinta"
        ]["precarga_brida_coaxial_N"]
        for revised, j_factor, flange in (
            (False, 1, None),
            (True, 1, None),
            (True, 0.5, None),
            (True, 1, hypothesis),
        ):
            (
                stiffness,
                initial,
                contacts,
                reference,
                compliance,
                reactions,
                locked,
                heights,
            ) = preload_and_incremental(
                stations,
                torsions[state],
                setup,
                part,
                steel,
                study,
                definition,
                revised,
                j_factor,
                flange,
            )
            field_pre = np.array(
                [
                    normal @ relative_point(stations, point, reference)
                    for point in points
                ]
            )
            preload = field_pre @ initial
            transfer = []
            reaction_radius_max = np.zeros(len(reactions))
            closure_fraction = math.inf
            friction_model = friction_capacity_model(stiffness, stations, head_friction_records(definition, state, setup, stations, contacts, compliance, reactions, locked, revised, flange))
            friction_radii = []
            friction_min, friction_max = math.inf, 0.0
            residual = 0.0
            min_reaction, max_reaction = (
                float(np.min(reactions)),
                float(np.max(reactions)),
            )
            min_locked = math.inf
            warp_rate_max = 0.0
            warp_gradient = np.zeros(len(initial))
            warp_pv = 0.0
            if abs(normal[0]) > 0.9:
                length = stations[1]["x"] - stations[0]["x"]
                warp_gradient[[3, 9]] = [-1 / length, 1 / length]
                warp_pv = max(
                    row["alabeo_no_plano_pv_mm2"] for row in torsions[state][:2]
                )
            for point in points:
                physical = point_matrix(stations, point)
                load = np.column_stack(
                    (physical.T, rotation_matrix(stations, point[0]).T)
                )
                responses = np.linalg.solve(stiffness, load)
                transfer.append(normal @ physical @ responses)
                bound = friction_capacity_at(friction_model, responses, fn, ft, moment, normal, normal @ physical)
                if bound is not None:
                    friction_radii.append(float(bound["error_radius"][0]))
                    friction_min = min(friction_min, bound["Nmin"])
                    friction_max = max(friction_max, bound["Nmax"])
                residual = max(
                    residual,
                    float(
                        np.linalg.norm(stiffness @ responses - load)
                        / np.linalg.norm(load)
                    ),
                )
                normal_transfer = np.array([entry["k_N_mm"] for entry in compliance])[
                    :, None
                ] * (contacts @ responses)
                _, change = scalar_envelope(
                    reactions, normal_transfer, fn, ft, moment, normal
                )
                reaction_radius_max = np.maximum(reaction_radius_max, change)
                min_reaction = min(min_reaction, float(np.min(reactions - change)))
                max_reaction = max(max_reaction, float(np.max(reactions + change)))
                if warp_pv:
                    value, _ = scalar_envelope(
                        np.array([warp_gradient @ initial]),
                        np.array([warp_gradient @ responses]),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    warp_rate_max = max(warp_rate_max, float(value[0]))
                for closure in locked:
                    kind = next(
                        entry["definicion_original"].get("tipo")
                        for entry in setup["contactos"]
                        if entry["definicion_original"]["punto_mm"]
                        == closure["punto_mm"]
                    )
                    base_preload = {
                        "lateral": 3000,
                        "axial": 2000,
                        "opuesto_primario": 2500,
                    }[kind]
                    if revised and kind == "opuesto_primario":
                        base_preload = definition["construccion"]["revision_culata"]["precarga_contrapunto_primario_N"]
                    _, radius = scalar_envelope(
                        np.array([base_preload]),
                        np.array([closure["k"] * closure["map"] @ responses]),
                        fn,
                        ft,
                        moment,
                        normal,
                    )
                    min_locked = min(min_locked, base_preload - float(radius[0]))
                    if radius[0] > 1e-14:
                        closure_fraction = min(closure_fraction, base_preload / float(radius[0]))
            transfer = np.asarray(transfer)
            plane = np.column_stack((np.ones(len(planar)), planar))
            pre_flat = preload - plane @ np.linalg.lstsq(plane, preload, rcond=None)[0]
            cut_flat = (
                transfer - plane @ np.linalg.lstsq(plane, transfer, rcond=None)[0]
            )
            form, initial_form, cut_form = field_variation(
                pre_flat, cut_flat, fn, ft, moment, normal
            )
            warp_bound = warp_rate_max * warp_pv
            form += warp_bound
            absolute, radius = scalar_envelope(
                preload, transfer, fn, ft, moment, normal
            )
            independent_force_shape = (
                float(np.max(preload + radius) - np.min(preload - radius)) + warp_bound
            )
            friction_shape = None
            if len(friction_radii) == len(points):
                total_radius = radius + np.asarray(friction_radii)
                friction_shape = float(np.max(pre_flat + total_radius) - np.min(pre_flat - total_radius)) + warp_bound
            height_shape, height_position = 0.0, 0.0
            if heights:
                height_field = field_pre @ heights["u_por_error_altura"]
                height_position = heights["error_mm"] * float(
                    np.max(np.sum(np.abs(height_field), axis=1))
                )
                height_flat = (
                    height_field
                    - plane @ np.linalg.lstsq(plane, height_field, rcond=None)[0]
                )
                height_shape = heights["error_mm"] * float(
                    np.max(
                        np.sum(
                            np.abs(height_flat[:, None, :] - height_flat[None, :, :]),
                            axis=-1,
                        )
                    )
                )
                if warp_pv:
                    height_shape += (
                        heights["error_mm"]
                        * warp_pv
                        * float(
                            np.sum(
                                np.abs(warp_gradient @ heights["u_por_error_altura"])
                            )
                        )
                    )
                reaction_margin = heights["error_mm"] * np.sum(
                    np.abs(heights["R_por_error_altura"]), axis=1
                )
                min_reaction -= float(np.max(reaction_margin))
                max_reaction += float(np.max(reaction_margin))
            local = 0.0
            xs = np.asarray(points)[:, 0]
            for start in np.unique(xs):
                chosen = (xs >= start) & (xs <= start + 100)
                if chosen.sum() < 6:
                    continue
                patch = np.column_stack((np.ones(chosen.sum()), planar[chosen]))
                p = (
                    preload[chosen]
                    - patch @ np.linalg.lstsq(patch, preload[chosen], rcond=None)[0]
                )
                q = (
                    transfer[chosen]
                    - patch @ np.linalg.lstsq(patch, transfer[chosen], rcond=None)[0]
                )
                local = max(local, field_variation(p, q, fn, ft, moment, normal)[0])
            punch = flat_punch(
                max_reaction, 6, part["E_MPa"], part["nu"], steel["E_MPa"], steel["nu"]
            )
            finish = None
            if heights:
                epsilon = definition["construccion"]["revision_culata"]["error_altura_acabado_propuesto_mm"]
                height_pair = epsilon * np.sum(np.abs(height_flat[:, None, :] - height_flat[None, :, :]), axis=-1)
                # Fully varying force orientation from point to point. Keep
                # machine-frame incremental displacement; only the initial
                # probed rigid plane may be removed from the preload field.
                constants = np.abs(pre_flat[:, None] - pre_flat[None, :]) + height_pair
                coefficients = radius[:, None] + radius[None, :]
                if warp_pv:
                    warp_initial = abs(float(warp_gradient @ initial)) * warp_pv
                    constants += warp_initial
                    coefficients += max(warp_bound - warp_initial, 0)
                limits = [1.0, closure_fraction]
                positive = coefficients > 1e-14
                limits.append(float(np.min((allowances[criterion]["cuota"] - constants[positive]) / coefficients[positive])))
                reaction_margin_finish = epsilon * np.sum(np.abs(heights["R_por_error_altura"]), axis=1)
                active = reaction_radius_max > 1e-14
                limits.append(float(np.min((reactions[active] - reaction_margin_finish[active]) / reaction_radius_max[active])))
                # Position/depth uses its own allowance, not the flatness quota.
                position_key = "CUL_cierres_relacion_A" if "cierres" in name else ("CUL_laterales_error_posicion" if "lateral" in name else ("CUL_cajas_error_profundidad" if "guias" in name else criterion))
                position_margin = epsilon * np.sum(np.abs(height_field), axis=1)
                active = radius > 1e-14
                limits.append(float(np.min((allowances[position_key]["cuota"] - np.abs(preload[active]) - position_margin[active]) / radius[active])))
                factor = 0.8 * max(min(limits), 0)
                finish = {"factor_maximo_componente": max(min(limits), 0), "factor_propuesto_con_margen20porciento": factor,
                          "Fn_mayorada_N": factor * fn, "Ft_mayorada_N": factor * ft, "M_mayorado_Nm": factor * moment / 1000,
                          "error_altura_requerido_mm": epsilon,
                          "forma_cota_orientacion_variable_mm": float(np.max(constants + factor * coefficients)),
                          "reaccion_min_prevista_N": float(np.min(reactions - reaction_margin_finish - factor * reaction_radius_max)),
                          "criterio_posicion": position_key,
                          "limite": "Ventana de la componente de viga, con todas las cargas escaladas simultáneamente. No certifica fuerza real alcanzable, local de guía/caja, plastificación, secuencia de retirada de bridas ni forma3D. No se adopta como proceso validado."}
            variants.append(
                {
                    "util": (
                        "UTIL-CUL-02-hipotesis-brida-1000N"
                        if flange is not None
                        else "UTIL-CUL-02"
                        if revised
                        else "UTIL-CUL-01"
                    ),
                    "precarga_brida_coaxial_N": documented if flange is None else flange,
                    "factor_J_sensibilidad": j_factor,
                    "forma_residual": {
                        "valor_mm": form,
                        "solo_precarga_mm": initial_form,
                        "incremento_cargas_mm": cut_form,
                        "alabeo_axial_anadido_mm": warp_bound,
                    },
                    "forma_mas_errores_altura_cota_mm": form + height_shape,
                    "aportacion_errores_altura_2micras_mm": height_shape,
                    "cota_forma_orientacion_fuerza_variable_por_punto_mm": independent_force_shape
                    + height_shape,
                    "max_desplazamiento_relativo_mm": float(np.max(absolute))
                    + height_position
                    + warp_bound,
                    "planitud_local_ventana100mm_mm": local,
                    "criterio": criterion,
                    "cuota_mm": allowances[criterion]["cuota"],
                    "componente_viga_en_cuota": form + height_shape
                    <= allowances[criterion]["cuota"],
                    "reacciones_precarga_N": reactions.tolist(),
                    "reaccion_min_casos_N": min_reaction,
                    "reaccion_max_casos_N": max_reaction,
                    "sin_apertura_en_envolvente": min(min_reaction, min_locked) > 0,
                    "cierre_min_contrapuntos_bloqueados_N": min_locked
                    if locked
                    else None,
                    "presion_media_boton_max_MPa": max_reaction / (math.pi * 6**2),
                    "punzon_liso_boton_max": punch,
                    "componentes_flexibilidad_contactos": compliance,
                    "cinematica": "Palpado/alineado antes de cortar bajo precarga. Solo se elimina ese movimiento rígido inicial. El incremento de corte en marco fijo de máquina incluye asentamiento/traslación del útil. Cada punto se corta con la carga aplicada en ese punto. Orientación constante durante un pase para el valor de forma; se conserva cota adicional si cambia libremente entre puntos.",
                    "descarga": "Error de recuperación = -(u_pre relativa al datum palpado + u_corte en marco máquina). Retorno reversible; sin ensayo de histéresis/rugosidad/plastificación.",
                    "sensibilidad_alturas": "Cuatro alturas independientes±0.002mm, palpadas con pieza descargada antes de precargar; reparto elástico hiperestático y posible apertura comprobados.",
                    "residuo_relativo_equilibrio_elastico": residual,
                    "ventana_acabado_propuesta_componente": finish,
                    "friccion_coulomb_envolvente": {
                        "mu0": "Resultados de muelles normales sin rigidez tangencial inventada.",
                        "mu015_radio_espectral": friction_model["spectral"],
                        "mu015_cota_forma_incremental_mm_alturas_nominales": friction_shape,
                        "mu015_reaccion_min_cota_N": friction_min if math.isfinite(friction_min) else None,
                        "mu015_reaccion_max_cota_N": friction_max if friction_max else None,
                        "mu015_sin_apertura_acreditada_por_envolvente": friction_min > 0 and friction_shape is not None,
                        "ley": "Discos |t|<=muN y realimentación de reacciones normales; sin asignar k tangencial de contacto rugoso. Cada punto puede tener historia de fricción distinta. Es sobreenvolvente estática, no predicción de stick/slip.",
                        "limite": "Si rho>=1 o cota de reacción cruza0 no se acredita contacto cerrado; no significa apertura real demostrada. Estado inicial sin memoria tangencial de apriete; sin altura2micras combinada. La ventana de acabado propuesta usa mu0 y no se convierte en proceso validado con este contraste."
                    },
                    "conformidad_3d": False,
                }
            )
        output.append(
            {
                "montaje": name,
                "estado": state,
                "caras": setup["cuerpo"]["caras"],
                "casos": variants,
            }
        )
    return output


def closure_decision(head, crank, roundness, ends, allowances):
    """Separate a calculated proposal from an adoption. Beam quota is not 3D proof."""
    phase_quota = allowances["CIG_error_fase"]["cuota"]
    ecc_quota = allowances["CIG_excentricidad"]["cuota"]
    round_quota = allowances["CIG_redondez"]["cuota"]
    head_rows = []
    for setup in head:
        chosen = next(
            row
            for row in setup["casos"]
            if row["util"] == "UTIL-CUL-02" and row["factor_J_sensibilidad"] == 1
        )
        head_rows.append(
            {
                "montaje": setup["montaje"],
                "forma_mm": chosen["forma_residual"]["valor_mm"],
                "cuota_mm": chosen["cuota_mm"],
                "en_cuota": chosen["componente_viga_en_cuota"],
                "sin_apertura": chosen["sin_apertura_en_envolvente"],
            }
        )
    crank_rows = []
    for setup in crank:
        chosen = next(
            row
            for row in setup["casos"]
            if row["util"] == "UTIL-CIG-03" and row["factor_J_sensibilidad"] == 1
        )
        pins = [
            case
            for case in chosen["casos"]
            if case.get("error_fase_cota_grados") is not None
        ]
        crank_rows.append(
            {
                "montaje": setup["montaje"],
                "excentricidad_max_mm": max(
                    case["variacion_excentricidad_cota_mm"] for case in pins
                ),
                "fase_max_grados": max(case["error_fase_cota_grados"] for case in pins),
                "sin_apertura": all(case["sin_apertura"] for case in chosen["casos"]),
                "giro_alma_corte_max_grados": max(
                    case["giro_SV_alma_a_corte_grados"] for case in pins
                ),
            }
        )
    concave = max(
        row["redondez_modelo_mm"]
        for row in roundness
        if "concava" in row["caso"] and row["plano"] == "stress"
    )
    head_beam_ok = all(row["en_cuota"] and row["sin_apertura"] for row in head_rows)
    crank_beam_ok = all(
        row["excentricidad_max_mm"] <= ecc_quota
        and row["fase_max_grados"] <= phase_quota
        and row["sin_apertura"]
        for row in crank_rows
    )
    return {
        "culata": (
            "UTIL-CUL-02: la componente de viga cabe en la cuota y el contacto no abre. No adopta la planitud 3D."
            if head_beam_ok
            else "UTIL-CUL-02 calculada y no adoptada: la componente de viga o el contacto no cierra la cuota."
        ),
        "ciguenal": (
            "UTIL-CIG-03: la componente de viga cabe en fase y excentricidad. No es un útil validado."
            if crank_beam_ok
            else "UTIL-CIG-03 calculada y no adoptada: fase, excentricidad o contacto no cierran la cuota."
        ),
        "mordaza_concava_munequilla": {
            "id": "UTIL-CIG-02",
            "adoptada": False,
            "redondez_max_tension_plana_mm": concave,
            "cuota_mm": round_quota,
        },
        "ruta_brida": [
            {
                "estado": row["estado"],
                "giro_grados": row["brida"]["ruta_par_por_almas"]["giro_grados"],
                "adoptada": row["brida"]["ruta_par_por_almas"]["adoptada"],
                "voladizo_mm": row["nariz"]["voladizo_mm"],
                "voladizo_coincide": row["nariz"]["voladizo_coincide"],
            }
            for row in ends
        ],
        "culata_componente": head_rows,
        "ciguenal_componente": crank_rows,
        "planitud_3d_demostrada": False,
        "redondez_no_usa_traslacion": True,
        "limites_2214_y_633_N_retirados": True,
        "motivo_retirada": "El disco de centro fijo solo separa forma y traslación. 2214 N y 633 N no valen con la reacción en la V o en una luneta del mismo muñón.",
        "historico": "La adopción anterior de UTIL-CUL-01 y UTIL-CIG-01R era la del modelo de vigas previo. Este cálculo la sustituye y no la presenta como el útil vigente.",
        "estado_plan": "Siguen abiertos la transferencia 3D, el contacto rugoso medido y el suministro real.",
    }


def calculate(definition, study, sampling, allowances):
    """One authoritative result; no closure from an unverified reduced model."""
    print("Calculando J/alabeo en 186 contornos CAD", flush=True)
    torsions = section_torsions(definition)
    print("Calculando seis amarres culata y cargas simultáneas", flush=True)
    head = head_cases(definition, study, sampling, torsions, allowances)
    print("Calculando ambos estados cigüeñal y revisiones", flush=True)
    crank = crank_cases(definition, study, sampling, torsions, allowances)
    print("Calculando discos con tracciones periféricas y refinamiento", flush=True)
    roundness = roundness_contact_cases(definition, study, allowances)
    local = local_bore_cases(definition, study, allowances)
    ends = end_cases(definition, study, torsions, allowances)
    construction = construct_checks(definition, study)
    return {
        "version": 2,
        "decision": closure_decision(head, crank, roundness, ends, allowances),
        "modelo": {
            "pieza": "Viga acoplada6DOF/sección: área, centroides, Iyy/Izz/Iyz CAD, extensión y dos flexiones, Saint-Venant GJ de raster. No rigidiza varios nodos del muñón mediante penalización ni usa polar como J salvo anillo circular analítico.",
            "contornos": "Tapa x+1mm de clip2mm. Preserva huecos/islas y saltoentrecurvas. Raster Q4 Neumann con una constante por componente y BC natural libre en todos contornos. Minimo entre dos desfases es valor de estudio, no cota rigurosa CAD.",
            "cargas": "CUL: Fn±600N y Ft de norma1000N tangente a cara, simultáneos con momento libre norma50000Nmm. CIG: Fax±1000N, Ft norma2000N en YZ y Tx±88000Nmm simultáneos, fuerza en eje del muñón sin duplicar Tx por brazo44. Cada normal se conserva en el caso analizado.",
            "envolvente": "Envolvente exacta de cada funcional lineal sobre intervalo/disco/bola de cargas; PV máximo entre pares de puntos. Rectángulos de cara incluyen huecos y acotan el campo de viga, no superficies CAD3D.",
            "contactos": "Precarga antes del bloqueo mecánico; incremento de fuerza en muelles cerrados después. Punzon plano liso en serie con poste/botón/pie/base; V tangente de Hertz. Muelles no son curva medida de rugosidad. Apertura prevista invalida la solución bilateral; no se sigue llamando conformidad.",
            "base": "Bandas locales de viga simplemente apoyada; revisión especifica travesaños reales a mesa por apoyo. Interacción entre bandas, flexibilidad mesa, ranuras y tuercas no se inventan. Uniones cerradas por precarga y pasadores transmiten cortante a mu0.",
            "alabeo": "Se calcula omega variacional y T*PV(omega)/(GJ). Alabeo libre prismático; uniones/almas restringen omega y generan tensiones3D que el modelo de sección no resuelve.",
            "redondez": "Disco CST con tracciones Hertz-shaped periféricas autoequilibradas; centro y un giro son gauges con reacción comprobada≈0. Contacto de ancho físico fijo al refinar. PV radial tras círculo ajustado; diámetro ajustado y traslación se informan aparte. Casos de precarga local, no fuerza de corte confundida con reacción.",
            "descarga": "Retorno elástico reversible de signo contrario a la deformación cargada. Se conserva cada característica/cuota propia; no se atribuye residuo plástico, relajación de fundición, histéresis o repetibilidad a ensayo inexistente.",
            "materiales": definition["materiales"],
            "sensibilidad": "Se calcula además J×0.5 en las revisiones. Es sensibilidad declarada, no factor normativo ni sustituto de convergencia geométrica/3D.",
        },
        "cuotas": allowances,
        "torsion_secciones": torsions,
        "culata": head,
        "ciguenal": crank,
        "redondez_contactos": roundness,
        "culata_interfaces_locales": local,
        "extremos_ciguenal": ends,
        "resistencias_uniones_base": construction,
        "dependencias_internas": [
            {
                "tema": "transferencia_entre_islas_y_almas",
                "conclusion_impedida": "Planitud/alabeo3D y tensiones locales en cambios de sección; la viga no resuelve la unión entre islas.",
                "accion": "Definir la operación, el caso y el criterio de comprobación según docs/contexto-fabricacion.md antes de elegir o resolver el modelo 3D.",
            },
            {
                "tema": "guias_cajas_distribucion",
                "conclusion_impedida": "Diámetro, coaxialidad y profundidad libres bajo precarga+corte. La presión de anillo no se infiere de la fuerza axial.",
                "accion": "Aplicar campo local3D en todas características y estados; los coeficientes de anillo y ejes CAD ya se conservan.",
            },
            {
                "tema": "construccion_y_transferencia",
                "conclusion_impedida": "Rigidez completa de bandas compartidas, montaje de zapatas positivas y recuperación al trasladarlas.",
                "accion": "Verificar accesibilidad y contacto del útil propuesto y analizar transferencia con las mismas precargas/cargas.",
            },
            {
                "tema": "extremos",
                "conclusion_impedida": "Aceptación de nariz/brida sin tolerancias propias de esas superficies y sin cerrar ruta positiva del bruto.",
                "accion": "Definir características de extremo si la función las necesita; no copiar fase/diámetro de muñequillas a nariz.",
            },
        ],
        "dependencias_externas": [
            "Propiedades reales de AlSi7MgCu0.5 T5 y forja42CrMo4+QT, sin sustituir aleación/tratamiento ni tomar mínimos T6.",
            "Curvas carga-descarga y asentamiento de contacto real, coeficiente de fricción mínimo de pinza de nariz y holgura/repetibilidad del útil, cuando exista.",
            "Rigidez y resistencia reales de mesa/ranuras/tuercas; certificados de acero y tornillería frente a los mínimos propuestos.",
        ],
    }
