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
    """Calcula la rigidez equivalente de un conjunto de resortes en serie."""
    return 1 / sum(1 / stiffness for stiffness in stiffnesses)


def fixture_compliance(family, revised, steel, part, radius, normal, definition):
    """Compression, smooth indentation, post bending, base strip and closed joint."""
    if family != "culata":
        raise ValueError(f"Unsupported fixture family: {family}")
    modulus = steel["E_MPa"]
    nu = steel["nu"]
    width, thickness, span = (120, 60, 140) if revised else (120, 40, 280)
    diameter, height = (50, 35) if revised else (40, 70)
    lateral_width, lateral_depth, lateral_height = (
        (60, 40, 35) if revised else (30, 40, 50)
    )
    area = math.pi * diameter**2 / 4
    post_inertia = math.pi * diameter**4 / 64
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
    if setup["familia"] != "amarres_culata":
        raise ValueError(f"Unsupported setup family: {setup['familia']}")
    stiffness = coupled_beam(stations, torsions, part["E_MPa"], part["nu"], j_factor)
    locators = [entry for entry in setup["contactos"] if entry["grupo"] == "contactos"]
    maps, rigid_maps, compliance = [], [], []
    for contact in locators:
        original = contact["definicion_original"]
        normal = np.asarray(original["normal_exterior"], dtype=float)
        point = original["punto_mm"]
        radius = original.get("diametro_contacto_mm", 12) / 2
        spring = fixture_compliance(
            "culata", revised, steel, part, radius, normal, definition
        )
        row = normal @ point_matrix(stations, point)
        stiffness += spring["k_N_mm"] * np.outer(row, row)
        maps.append(row)
        rigid_maps.append(normal @ rigid_point(point))
        compliance.append(spring)
    # No fictitious torsion spring or tied multi-node rigid journal is added.
    contact_matrix = np.asarray(maps)
    rigid_reference = np.linalg.pinv(np.asarray(rigid_maps)) @ contact_matrix
    if revised:
        state = definition["culata"]["estados"][setup["montaje"]]
        for pad in definition["geometria_torsion"]["apoyos_adicionales_culata"][state]:
            if not pad["valido"] or not pad.get("brida_coaxial_valida"):
                raise ValueError("Extra support or coaxial clamp not valid in CAD")
            normal = np.asarray(pad["normal_exterior"])
            spring = fixture_compliance(
                "culata", True, steel, part, 6, normal, definition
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


def relative_point(stations, point, reference):
    """Expresa el desplazamiento del punto respecto al movimiento rígido de referencia."""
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
    return {
        "mu": mu,
        "N0": np.asarray(n0),
        "normal_rows": normal_rows,
        "U": influence,
        "A": a,
        "inverse": inverse,
        "spectral": spectral,
        "count": count,
    }


def friction_capacity_at(model, responses, fn, ft, moment, normal, metric):
    """Bounds on normal reactions and requested displacement functionals."""
    if model["inverse"] is None:
        return None
    n0 = model["N0"]
    _, external_radius = scalar_envelope(
        n0, model["normal_rows"] @ responses, fn, ft, moment, normal
    )
    maximum = model["inverse"] @ (n0 + external_radius)
    if np.min(maximum) < 0:
        return None
    minimum = n0 - external_radius - model["mu"] * model["A"] @ maximum
    influence = np.atleast_2d(metric) @ model["U"]
    tangent = influence.reshape(len(influence), model["count"], 2)
    radius = model["mu"] * np.linalg.norm(tangent, axis=-1) @ maximum
    return {
        "Nmin": float(np.min(minimum)),
        "Nmax": float(np.max(maximum)),
        "error_radius": radius,
    }


def head_friction_records(
    definition,
    state,
    setup,
    stations,
    contacts,
    compliance,
    reactions,
    locked,
    revised,
    flange_force=None,
):
    """All CAD-verified supports and clamp pads, including force-controlled ones."""
    records = []
    locators = [
        entry["definicion_original"]
        for entry in setup["contactos"]
        if entry["grupo"] == "contactos"
    ]
    if revised:
        locators += definition["geometria_torsion"]["apoyos_adicionales_culata"][state]
    for index, locator in enumerate(locators):
        records.append(
            (
                locator["punto_mm"],
                locator["normal_exterior"],
                reactions[index],
                compliance[index]["k_N_mm"] * contacts[index],
            )
        )
    closing = {
        "lateral": 3000,
        "axial": 2000,
        "opuesto_primario": definition["construccion"]["revision_culata"][
            "precarga_contrapunto_primario_N"
        ]
        if revised
        else 2500,
    }
    for entry in setup["contactos"]:
        if entry["grupo"] == "contactos":
            continue
        clamp = entry["definicion_original"]
        row = np.zeros(stiffness_size := len(stations) * 6)
        match = next(
            (record for record in locked if record["punto_mm"] == clamp["punto_mm"]),
            None,
        )
        if match:
            row = match["k"] * match["map"]
        records.append(
            (clamp["punto_mm"], clamp["normal_exterior"], closing[clamp["tipo"]], row)
        )
    for primary in definition["geometria_torsion"]["bridas_primarias_culata"][state]:
        if not primary["valido"]:
            raise ValueError("Primary coaxial clamp has no verified surface")
        records.append(
            (
                primary["punto_mm"],
                primary["normal_exterior"],
                2500,
                np.zeros(stiffness_size),
            )
        )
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
            records.append(
                (
                    clamp["punto_mm"],
                    clamp["normal_exterior"],
                    coaxial,
                    np.zeros(stiffness_size),
                )
            )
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
    ]:
        shear_force = 6000
        bending = shear_force * height + 88000
        diameter = 50
        area = math.pi * diameter**2 / 4
        inertia = math.pi * diameter**4 / 64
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
    stations,
    torsions,
    setup,
    part,
    steel,
    study,
    definition,
    revised,
    j_factor,
    flange_override=None,
):
    """Preserve applied preload when an actuator is mechanically locked."""
    from calcular_rigidez_amarres import head_clamps, sampling_contacts

    locators, clamps = sampling_contacts(setup)
    util = study["culata_util"]
    if revised:
        util = dict(util)
        util["apriete_opuesto_primario_N"] = definition["construccion"][
            "revision_culata"
        ]["precarga_contrapunto_primario_N"]
    loads = head_clamps(locators, clamps, util)
    stiffness, contact_map, reference, compliance = elastic_fixture(
        stations, torsions, setup, part, steel, definition, revised, j_factor
    )
    force = np.zeros(len(stations) * 6)
    for point, vector in loads:
        force += point_matrix(stations, point).T @ vector
    if revised:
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
    if revised:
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
                "culata",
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


def field_variation(preload, transfer, fn, ft, moment, normal):
    """Obtiene la envolvente de diferencias de desplazamiento dentro del campo."""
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
        documented = definition["construccion"]["revision_culata"][
            "apoyos_adicionales"
        ]["precarga_brida_coaxial_N"]
        hypothesis = definition["construccion"]["revision_culata"][
            "apoyos_adicionales"
        ]["hipotesis_distinta"]["precarga_brida_coaxial_N"]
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
            friction_model = friction_capacity_model(
                stiffness,
                stations,
                head_friction_records(
                    definition,
                    state,
                    setup,
                    stations,
                    contacts,
                    compliance,
                    reactions,
                    locked,
                    revised,
                    flange,
                ),
            )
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
                bound = friction_capacity_at(
                    friction_model, responses, fn, ft, moment, normal, normal @ physical
                )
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
                        base_preload = definition["construccion"]["revision_culata"][
                            "precarga_contrapunto_primario_N"
                        ]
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
                        closure_fraction = min(
                            closure_fraction, base_preload / float(radius[0])
                        )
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
                friction_shape = (
                    float(
                        np.max(pre_flat + total_radius)
                        - np.min(pre_flat - total_radius)
                    )
                    + warp_bound
                )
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
                epsilon = definition["construccion"]["revision_culata"][
                    "error_altura_acabado_propuesto_mm"
                ]
                height_pair = epsilon * np.sum(
                    np.abs(height_flat[:, None, :] - height_flat[None, :, :]), axis=-1
                )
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
                limits.append(
                    float(
                        np.min(
                            (allowances[criterion]["cuota"] - constants[positive])
                            / coefficients[positive]
                        )
                    )
                )
                reaction_margin_finish = epsilon * np.sum(
                    np.abs(heights["R_por_error_altura"]), axis=1
                )
                active = reaction_radius_max > 1e-14
                limits.append(
                    float(
                        np.min(
                            (reactions[active] - reaction_margin_finish[active])
                            / reaction_radius_max[active]
                        )
                    )
                )
                # Position/depth uses its own allowance, not the flatness quota.
                position_key = (
                    "CUL_cierres_relacion_A"
                    if "cierres" in name
                    else (
                        "CUL_laterales_error_posicion"
                        if "lateral" in name
                        else (
                            "CUL_cajas_error_profundidad"
                            if "guias" in name
                            else criterion
                        )
                    )
                )
                position_margin = epsilon * np.sum(np.abs(height_field), axis=1)
                active = radius > 1e-14
                limits.append(
                    float(
                        np.min(
                            (
                                allowances[position_key]["cuota"]
                                - np.abs(preload[active])
                                - position_margin[active]
                            )
                            / radius[active]
                        )
                    )
                )
                factor = 0.8 * max(min(limits), 0)
                finish = {
                    "factor_maximo_componente": max(min(limits), 0),
                    "factor_propuesto_con_margen20porciento": factor,
                    "Fn_mayorada_N": factor * fn,
                    "Ft_mayorada_N": factor * ft,
                    "M_mayorado_Nm": factor * moment / 1000,
                    "error_altura_requerido_mm": epsilon,
                    "forma_cota_orientacion_variable_mm": float(
                        np.max(constants + factor * coefficients)
                    ),
                    "reaccion_min_prevista_N": float(
                        np.min(
                            reactions
                            - reaction_margin_finish
                            - factor * reaction_radius_max
                        )
                    ),
                    "criterio_posicion": position_key,
                    "limite": "Ventana de la componente de viga, con todas las cargas escaladas simultáneamente. No certifica fuerza real alcanzable, local de guía/caja, plastificación, secuencia de retirada de bridas ni forma3D. No se adopta como proceso validado.",
                }
            variants.append(
                {
                    "util": (
                        "UTIL-CUL-02-hipotesis-brida-1000N"
                        if flange is not None
                        else "UTIL-CUL-02"
                        if revised
                        else "UTIL-CUL-01"
                    ),
                    "precarga_brida_coaxial_N": documented
                    if flange is None
                    else flange,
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
                        "mu015_reaccion_min_cota_N": friction_min
                        if math.isfinite(friction_min)
                        else None,
                        "mu015_reaccion_max_cota_N": friction_max
                        if friction_max
                        else None,
                        "mu015_sin_apertura_acreditada_por_envolvente": friction_min > 0
                        and friction_shape is not None,
                        "ley": "Discos |t|<=muN y realimentación de reacciones normales; sin asignar k tangencial de contacto rugoso. Cada punto puede tener historia de fricción distinta. Es sobreenvolvente estática, no predicción de stick/slip.",
                        "limite": "Si rho>=1 o cota de reacción cruza0 no se acredita contacto cerrado; no significa apertura real demostrada. Estado inicial sin memoria tangencial de apriete; sin altura2micras combinada. La ventana de acabado propuesta usa mu0 y no se convierte en proceso validado con este contraste.",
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


def closure_decision(head):
    """Separate a calculated proposal from an adoption. Beam quota is not 3D proof."""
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
    head_beam_ok = all(row["en_cuota"] and row["sin_apertura"] for row in head_rows)
    return {
        "culata": (
            "UTIL-CUL-02: la componente de viga cabe en la cuota y el contacto no abre. No adopta la planitud 3D."
            if head_beam_ok
            else "UTIL-CUL-02 calculada y no adoptada: la componente de viga o el contacto no cierra la cuota."
        ),
        "culata_componente": head_rows,
        "planitud_3d_demostrada": False,
        "historico": "La adopción anterior de UTIL-CUL-01 era la del modelo de vigas previo. Este cálculo la sustituye y no la presenta como el útil vigente.",
        "estado_plan": "Siguen abiertos la transferencia 3D, el contacto rugoso medido y el suministro real.",
    }


def real_positions_and_vibration(definition, study, sampling, torsions, allowances):
    """Rigidez con posiciones reales (resaltes, ala, marco y montantes) y frecuencias propias."""
    from calcular_amarres_estudio import COSTADO_Y_MM
    from calcular_rigidez_amarres import sampling_contacts, x_stations

    part = study["materiales_hipotesis"]["aluminio"]
    steel = study["materiales_hipotesis"]["acero"]
    util = study["culata_util"]
    m = util["marco_superior"]
    e_s = m["E_MPa"]
    x0, x1 = (sum(placa) / 2 for placa in m["placas_extremo_x_mm"])
    luz_marco = x1 - x0
    b_m, h_m, vent = m["larguero_ancho_mm"], m["larguero_alto_mm"], m["ventana_ancho_mm"]
    i_v = (b_m - vent) * h_m**3 / 12.0
    i_h = h_m * (b_m**3 - vent**3) / 12.0

    def k_viga(a, luz, inercia, empotrada=False):
        b = luz - a
        if empotrada:
            return 3.0 * e_s * inercia * luz**3 / (a**3 * b**3)
        return 3.0 * e_s * inercia * luz / (a**2 * b**2)

    mont = util["montante_abatible"]
    l_mont = util["bridas_reales"]["CUL cierres"]["laterales"]["z_mm"] - mont["z_eje_mm"]
    i_mont = mont["ancho_mm"] * mont["canto_mm"]**3 / 12.0
    k_mont = 3.0 * e_s * i_mont / l_mont**3

    def flecha_voladizo_al(fuerza, brazo, ancho, espesor):
        inercia = ancho * espesor**3 / 12.0
        g_al = part["E_MPa"] / (2 * (1 + part["nu"]))
        return fuerza * (
            brazo**3 / (3 * part["E_MPa"] * inercia) + 1.2 * brazo / (g_al * ancho * espesor)
        )

    casos = []
    for setup in sampling["contactos"]:
        if setup["familia"] != "amarres_culata":
            continue
        name = setup["montaje"]
        reales = util["bridas_reales"].get(name)
        if reales is None:
            continue
        state = definition["culata"]["estados"][name]
        stations = x_stations(sampling["secciones"][state], None)
        points, planar, face_normal = face_points(stations, setup, name)
        criterion = (
            definition["culata"]["caras"]
            .get(name, {})
            .get("criterio", "CUL_caras_parciales_perfil_total")
        )
        cuota_mm = allowances[criterion]["cuota"]

        locators_orig, clamps_orig = sampling_contacts(setup)
        locators = [dict(c) for c in locators_orig]
        clamps = [dict(c) for c in clamps_orig if c["tipo"] != "opuesto_primario"]
        if lados := reales.get("laterales"):
            for idx, x in enumerate(lados["x_mm"]):
                locators[3 + idx] = {
                    **locators[3 + idx],
                    "punto_mm": [x, -COSTADO_Y_MM, lados["z_mm"]],
                    "normal_exterior": [0, -1, 0],
                }
            clamps = [c for c in clamps if c["tipo"] != "lateral"] + [
                {
                    "punto_mm": [x, COSTADO_Y_MM, lados["z_mm"]],
                    "normal_exterior": [0, 1, 0],
                    "tipo": "lateral",
                    "fuerza_N": lados["fuerza_N"],
                }
                for x in lados["x_mm"]
            ]
        if axial_n := reales.get("axial_N"):
            clamps = [
                {**c, "fuerza_N": axial_n} if c["tipo"] == "axial" else c
                for c in clamps
            ]

        bridas_n = reales.get("bridas_N", util["bridas_N"])
        prim_normal = -np.asarray(locators[0]["normal_exterior"], dtype=float)
        bridas = [
            {
                "punto_mm": pt,
                "normal_exterior": prim_normal.tolist(),
                "tipo": "brida",
                "fuerza_N": fn_b,
            }
            for pt, fn_b in zip(reales["puntos_mm"], bridas_n, strict=True)
        ]

        def flexibilidad_viga_2x2(a1, a2, luz, ei):
            def c_ij(u, v):
                p, q = (u, v) if u <= v else (v, u)
                b = luz - q
                return p * b * (luz**2 - p**2 - b**2) / (6.0 * ei * luz)
            return np.array(
                [[c_ij(a1, a1), c_ij(a1, a2)], [c_ij(a2, a1), c_ij(a2, a2)]],
                dtype=float,
            )

        stiffness = coupled_beam(stations, torsions[state], part["E_MPa"], part["nu"], 1.0)
        maps, rigid_maps = [], []
        k_loc = np.zeros((len(locators), len(locators)), dtype=float)
        sps = []
        for idx, loc in enumerate(locators):
            nvec = np.asarray(loc["normal_exterior"], dtype=float)
            pt = loc["punto_mm"]
            sp = fixture_compliance("culata", False, steel, part, 6.0, nvec, definition)
            sps.append(sp)
            k_eff = sp["k_N_mm"]
            if idx in (3, 4) and reales.get("laterales") and name == "CUL cierres":
                k_eff = series(k_mont, sp["k_indentacion_lisa_N_mm"], sp["k_boton_N_mm"])
            k_loc[idx, idx] = k_eff
            row = nvec @ point_matrix(stations, pt)
            maps.append(row)
            rigid_maps.append(nvec @ rigid_point(pt))

        if reales.get("laterales") and name != "CUL cierres":
            # Matriz de flexibilidad 2x2 acoplada del larguero del marco superior + contacto local.
            a1 = locators[3]["punto_mm"][0] - x0
            a2 = locators[4]["punto_mm"][0] - x0
            c_marco = flexibilidad_viga_2x2(a1, a2, luz_marco, e_s * i_h)
            for j, idx in enumerate((3, 4)):
                c_marco[j, j] += 1.0 / sps[idx]["k_indentacion_lisa_N_mm"] + 1.0 / sps[idx]["k_boton_N_mm"]
            k_loc[3:5, 3:5] = np.linalg.inv(c_marco)

        contact_map = np.asarray(maps)
        stiffness += contact_map.T @ k_loc @ contact_map
        reference = np.linalg.pinv(np.asarray(rigid_maps)) @ contact_map
        f_pre = np.zeros(len(stations) * 6)
        ft_map = {
            "lateral": util["apriete_lateral_axial_N"][0],
            "axial": util["apriete_lateral_axial_N"][2],
        }
        for c in clamps + bridas:
            f_val = c.get("fuerza_N", ft_map.get(c["tipo"], 0.0))
            vec = -np.asarray(c["normal_exterior"], dtype=float) * f_val
            f_pre += point_matrix(stations, c["punto_mm"]).T @ vec
        u_pre = np.linalg.solve(stiffness, f_pre)
        r_pre = k_loc @ (contact_map @ u_pre)

        carga = {**util, **(reales.get("carga") or {})}
        fn = util["FS_cargas"] * carga["corte_normal_N"]
        ft = util["FS_cargas"] * carga["corte_tangencial_N"]
        mom = util["FS_cargas"] * carga["momento_adicional_Nm"] * 1000.0

        field_pre = np.array(
            [face_normal @ relative_point(stations, pt, reference) for pt in points]
        )
        preload_vals = field_pre @ u_pre
        transfer = []
        min_r = float(np.min(r_pre))
        for pt in points:
            phys = point_matrix(stations, pt)
            load = np.column_stack((phys.T, rotation_matrix(stations, pt[0]).T))
            resp = np.linalg.solve(stiffness, load)
            transfer.append(face_normal @ phys @ resp)
            nt = k_loc @ (contact_map @ resp)
            _, chg = scalar_envelope(r_pre, nt, fn, ft, mom, face_normal)
            min_r = min(min_r, float(np.min(r_pre - chg)))
        transfer = np.asarray(transfer)
        plane = np.column_stack((np.ones(len(planar)), planar))
        pre_flat = preload_vals - plane @ np.linalg.lstsq(plane, preload_vals, rcond=None)[0]
        cut_flat = transfer - plane @ np.linalg.lstsq(plane, transfer, rcond=None)[0]
        diff_pre = pre_flat[:, None] - pre_flat[None, :]
        diff_cut = cut_flat[:, None, :] - cut_flat[None, :, :]
        tot_mat, inc_mat = scalar_envelope(diff_pre, diff_cut, fn, ft, mom, face_normal)
        idx_max = np.unravel_index(int(np.argmax(tot_mat)), tot_mat.shape)
        form_tot = float(tot_mat[idx_max])
        form_pre = float(np.ptp(pre_flat))
        form_cut_indep = float(np.max(inc_mat))

        flecha_local_saliente_mm = 0.0
        if "raiz_mm" in reales:
            flecha_local_saliente_mm = max(
                flecha_voladizo_al(f_b, s["brazo_mm"], s["ancho_mm"], s["espesor_mm"])
                for f_b, s in zip(bridas_n, reales["raiz_mm"], strict=True)
            )
        # Cota superior sumando la flecha local en voladizo de resaltes/ala a la deformación de viga.
        form_pre_con_local = form_pre + flecha_local_saliente_mm
        form_tot_con_local = form_tot + flecha_local_saliente_mm
        factor_acabado_max = (
            max((cuota_mm - form_pre_con_local) / form_cut_indep, 0.0)
            if form_cut_indep > 1e-12
            else None
        )
        casos.append(
            {
                "montaje": name,
                "criterio": criterion,
                "cuota_mm": cuota_mm,
                "forma_total_viga_mm": round(form_tot, 6),
                "forma_precarga_viga_mm": round(form_pre, 6),
                "forma_corte_FS2_max_mm": round(form_cut_indep, 6),
                "flecha_local_saliente_mm": round(flecha_local_saliente_mm, 6),
                "forma_precarga_con_local_mm": round(form_pre_con_local, 6),
                "forma_total_con_local_mm": round(form_tot_con_local, 6),
                "reaccion_min_N": round(min_r, 1),
                "cumple_cuota_desbaste_FS2": bool(form_tot_con_local <= cuota_mm),
                "cumple_cuota_solo_precarga": bool(form_pre_con_local <= cuota_mm),
                "factor_corte_max_para_cuota": round(factor_acabado_max, 3)
                if factor_acabado_max is not None
                else None,
            }
        )

    # Frecuencias propias estimadas del marco superior y montante abatible vs paso de filos y armónicos (1x-3x).
    m_larg = m.get("masa_fusion_kg", 19.786) / 2.0
    mu_n = (m_larg / luz_marco) * 1e-3  # N·s^2/mm^2
    f1_marco_v_pin = (math.pi / (2 * luz_marco**2)) * math.sqrt(e_s * i_v / mu_n)
    f1_marco_v_fix = (22.373 / (2 * math.pi * luz_marco**2)) * math.sqrt(e_s * i_v / mu_n)
    f1_marco_h_pin = (math.pi / (2 * luz_marco**2)) * math.sqrt(e_s * i_h / mu_n)
    f1_marco_h_fix = (22.373 / (2 * math.pi * luz_marco**2)) * math.sqrt(e_s * i_h / mu_n)

    m_mont_eff = (0.24 * 0.84 + 0.60) * 1e-3  # Rayleigh voladizo + cabeza/cilindro
    f1_mont = (1.0 / (2 * math.pi)) * math.sqrt(k_mont / m_mont_eff)

    paso_filos_hz = {
        "CUL_01_2_cierres_D125_z12": round(2030.0 * 12 / 60.0, 1),
        "CUL_01_2_cierres_D76_z8": round(3420.0 * 8 / 60.0, 1),
        "CUL_01_3_laterales_D63_z5": round(3000.0 * 5 / 60.0, 1),
        "CUL_01_4_distribucion_D5_z2": round((1000 * 100 / (math.pi * 5)) * 2 / 60.0, 1),
    }

    def solapa_banda(f_lo, f_hi, freqs, ordenes=(1,), margen_rel=0.10):
        return any(
            (1.0 - margen_rel) * f_lo <= k * f <= (1.0 + margen_rel) * f_hi
            for f in freqs
            for k in ordenes
        )

    freqs_marco = (
        paso_filos_hz["CUL_01_3_laterales_D63_z5"],
        paso_filos_hz["CUL_01_4_distribucion_D5_z2"],
    )
    freqs_cierres = (
        paso_filos_hz["CUL_01_2_cierres_D125_z12"],
        paso_filos_hz["CUL_01_2_cierres_D76_z8"],
    )
    marco_solapa_1x = solapa_banda(f1_marco_v_pin, f1_marco_v_fix, freqs_marco, (1,)) or solapa_banda(
        f1_marco_h_pin, f1_marco_h_fix, freqs_marco, (1,)
    )
    marco_solapa_3x = solapa_banda(f1_marco_v_pin, f1_marco_v_fix, freqs_marco, (1, 2, 3)) or solapa_banda(
        f1_marco_h_pin, f1_marco_h_fix, freqs_marco, (1, 2, 3)
    )
    mont_solapa_1x = solapa_banda(f1_mont, f1_mont, freqs_cierres, (1,))
    mont_solapa_3x = solapa_banda(f1_mont, f1_mont, freqs_cierres, (1, 2, 3))

    vibracion = {
        "marco_superior": {
            "luz_mm": luz_marco,
            "masa_total_kg": m.get("masa_fusion_kg", 19.786),
            "f1_vertical_biapoyado_Hz": round(f1_marco_v_pin, 1),
            "f1_vertical_biempotrado_Hz": round(f1_marco_v_fix, 1),
            "f1_horizontal_biapoyado_Hz": round(f1_marco_h_pin, 1),
            "f1_horizontal_biempotrado_Hz": round(f1_marco_h_fix, 1),
            "solapa_fundamental_laterales_o_distribucion": bool(marco_solapa_1x),
            "solapa_armonicos_1x_3x": bool(marco_solapa_3x),
        },
        "montante_abatible": {
            "voladizo_mm": l_mont,
            "rigidez_N_mm": round(k_mont, 1),
            "f1_Hz": round(f1_mont, 1),
            "margen_sobre_fundamental_cierres": round(f1_mont / max(freqs_cierres), 2),
            "solapa_fundamental_cierres": bool(mont_solapa_1x),
            "solapa_armonicos_1x_3x_cierres": bool(mont_solapa_3x),
        },
        "paso_filos_Hz": paso_filos_hz,
        "limite": "Estimación analítica de viga homogénea con tolerancia ±10 % frente a armónicos 1x–3x, sin acoplamiento elástico de la culata ni rigidez medida de bisagras/uniones atornilladas; no sustituye a una prueba de corte ni a ensayo modal.",
    }
    return {
        "modelo": "Viga acoplada con posiciones reales de bridas y topes, matriz de flexibilidad 2x2 acoplada en los largueros del marco superior (laterales/distribución), rigidez de montantes abatibles (cierres) y suma conservadora de flecha local en voladizo de resaltes y ala. La flexibilidad vertical del marco y la compresibilidad del circuito hidráulico no están acopladas en este modelo 1D.",
        "casos": casos,
        "resumen": {
            "todos_cumplen_cuota_desbaste_FS2": all(c["cumple_cuota_desbaste_FS2"] for c in casos),
            "montajes_que_cumplen_desbaste_FS2": [c["montaje"] for c in casos if c["cumple_cuota_desbaste_FS2"]],
            "montajes_que_cumplen_solo_precarga": [c["montaje"] for c in casos if c["cumple_cuota_solo_precarga"]],
            "montajes_incumplen_solo_precarga": [c["montaje"] for c in casos if not c["cumple_cuota_solo_precarga"]],
        },
    }, vibracion


def calculate(definition, study, sampling, allowances):
    """One authoritative result; no closure from an unverified reduced model."""
    print("Calculando J/alabeo en contornos CAD de culata", flush=True)
    torsions = section_torsions(definition)
    print("Calculando seis amarres culata y cargas simultáneas", flush=True)
    head = head_cases(definition, study, sampling, torsions, allowances)
    print("Calculando rigidez con posiciones reales y frecuencias propias", flush=True)
    real_stiffness, vibration = real_positions_and_vibration(
        definition, study, sampling, torsions, allowances
    )
    local = local_bore_cases(definition, study, allowances)
    construction = construct_checks(definition, study)
    return {
        "version": 2,
        "decision": closure_decision(head),
        "modelo": {
            "pieza": "Viga acoplada6DOF/sección: área, centroides, Iyy/Izz/Iyz CAD, extensión y dos flexiones, Saint-Venant GJ de raster.",
            "contornos": "Tapa x+1mm de clip2mm. Preserva huecos/islas y saltoentrecurvas. Raster Q4 Neumann con una constante por componente y BC natural libre en todos contornos. Minimo entre dos desfases es valor de estudio, no cota rigurosa CAD.",
            "cargas": "CUL: Fn±600N y Ft de norma1000N tangente a cara, simultáneos con momento libre norma50000Nmm. Cada normal se conserva en el caso analizado.",
            "envolvente": "Envolvente exacta de cada funcional lineal sobre intervalo/disco/bola de cargas; PV máximo entre pares de puntos. Rectángulos de cara incluyen huecos y acotan el campo de viga, no superficies CAD3D.",
            "contactos": "Precarga antes del bloqueo mecánico; incremento de fuerza en muelles cerrados después. Punzon plano liso en serie con poste/botón/pie/base. Muelles no son curva medida de rugosidad. Apertura prevista invalida la solución bilateral; no se sigue llamando conformidad.",
            "base": "Bandas locales de viga simplemente apoyada; revisión especifica travesaños reales a mesa por apoyo. Interacción entre bandas, flexibilidad mesa, ranuras y tuercas no se inventan. Uniones cerradas por precarga y pasadores transmiten cortante a mu0.",
            "alabeo": "Se calcula omega variacional y T*PV(omega)/(GJ). Alabeo libre prismático; uniones/almas restringen omega y generan tensiones3D que el modelo de sección no resuelve.",
            "descarga": "Retorno elástico reversible de signo contrario a la deformación cargada. Se conserva cada característica/cuota propia; no se atribuye residuo plástico, relajación de fundición, histéresis o repetibilidad a ensayo inexistente.",
            "materiales": definition["materiales"],
            "sensibilidad": "Se calcula además J×0.5 en las revisiones. Es sensibilidad declarada, no factor normativo ni sustituto de convergencia geométrica/3D.",
        },
        "cuotas": allowances,
        "torsion_secciones": torsions,
        "culata": head,
        "culata_posiciones_reales": real_stiffness,
        "vibracion_marco_y_montantes": vibration,
        "culata_interfaces_locales": local,
        "resistencias_uniones_base": construction,
        "dependencias_internas": [
            {
                "tema": "transferencia_entre_islas_y_almas",
                "conclusion_impedida": "Planitud/alabeo3D y tensiones locales en cambios de sección; la viga no resuelve la unión entre islas.",
                "accion": "Definir la operación, el caso y el criterio de comprobación según docs/diseno-fabricacion-estudio.md#método-de-definición-y-comprobación antes de elegir o resolver el modelo 3D.",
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
        ],
        "dependencias_externas": [
            "Propiedades reales de AlSi7MgCu0.5 T5, sin sustituir aleación/tratamiento ni tomar mínimos T6.",
            "Curvas carga-descarga y asentamiento de contacto real, y holgura/repetibilidad del útil, cuando exista.",
            "Rigidez y resistencia reales de mesa/ranuras/tuercas; certificados de acero y tornillería frente a los mínimos propuestos.",
        ],
    }
