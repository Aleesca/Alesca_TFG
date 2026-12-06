"""Section warping and small elastic contact models, N--mm--MPa.

The torsion solver minimises integral[(w_y-z)^2+(w_z+y)^2] dA.
Natural (traction free) boundary conditions apply on every outer/inner loop.
Each connected component has its own additive gauge; holes are not grounded.
Raster geometry is an approximation, not a certified lower bound on CAD J.
"""

import itertools
import math

import numpy as np


def polygon_mask(points, loops):
    """Even/odd polygon occupancy, including holes and separate islands."""
    inside = np.zeros(len(points), dtype=bool)
    y, z = points.T
    for loop in loops:
        vertices = np.asarray(loop["yz_mm"], dtype=float)
        for first, second in zip(vertices, np.roll(vertices, -1, axis=0), strict=True):
            if abs(second[1] - first[1]) < 1e-14:
                continue
            hit = (first[1] > z) != (second[1] > z)
            crossing = first[0] + (z - first[1]) * (second[0] - first[0]) / (
                second[1] - first[1]
            )
            inside ^= hit & (y < crossing)
    return inside


def pcg(matvec, rhs, diagonal, fixed=(), rtol=1e-9, maxiter=12000):
    """Projected Jacobi-preconditioned CG; fail instead of accepting nonconvergence."""
    fixed = np.asarray(fixed, dtype=int)
    b = rhs.copy()
    b[fixed] = 0.0
    solution = np.zeros_like(b)
    residual = b.copy()
    if np.linalg.norm(b) == 0:
        return solution, 0, 0.0
    preconditioned = residual / diagonal
    direction = preconditioned.copy()
    product = float(residual @ preconditioned)
    norm = np.linalg.norm(b)
    for iteration in range(1, maxiter + 1):
        direction[fixed] = 0.0
        applied = matvec(direction)
        applied[fixed] = 0.0
        denominator = float(direction @ applied)
        if denominator <= 0:
            raise ArithmeticError("Elastic stiffness is not positive on free DOFs")
        step = product / denominator
        solution += step * direction
        residual -= step * applied
        relative = float(np.linalg.norm(residual) / norm)
        if relative <= rtol:
            return solution, iteration, relative
        preconditioned = residual / diagonal
        updated = float(residual @ preconditioned)
        direction = preconditioned + (updated / product) * direction
        product = updated
    raise ArithmeticError(f"CG did not converge: residual={relative:.3g}")


def torsion_section(loops, pitch, shift=(0.0, 0.0)):
    """Q4 Neumann warping on occupied square cells of side pitch (mm)."""
    boundary = np.concatenate([np.asarray(loop["yz_mm"]) for loop in loops])
    low = np.floor(boundary.min(axis=0) / pitch) * pitch + pitch * np.asarray(shift)
    high = boundary.max(axis=0) + pitch
    yy = np.arange(low[0], high[0], pitch)
    zz = np.arange(low[1], high[1], pitch)
    iy, iz = np.meshgrid(np.arange(len(yy)), np.arange(len(zz)), indexing="ij")
    indexes = np.column_stack((iy.ravel(), iz.ravel()))
    centers = low + (indexes + 0.5) * pitch
    occupied = polygon_mask(centers, loops)
    indexes, centers = indexes[occupied], centers[occupied]
    if not len(indexes):
        raise ValueError("Empty raster section")
    vertices = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
    full = (indexes[:, None, :] + vertices).reshape(-1, 2)
    unique, inverse = np.unique(full, axis=0, return_inverse=True)
    cells = inverse.reshape(-1, 4)
    centroid = centers.mean(axis=0)
    coordinates = low + unique * pitch - centroid
    centers -= centroid
    # Separate gauges for islands. This also makes disconnected sections explicit.
    parent = np.arange(len(unique))

    def root(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    for nodes in cells:
        first = root(nodes[0])
        for node in nodes[1:]:
            other = root(node)
            if first != other:
                parent[other] = first
    labels = np.array([root(index) for index in range(len(unique))])
    anchors = np.unique(labels)
    q = 1 / math.sqrt(3)
    signs = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
    ke = np.zeros((4, 4))
    local_rhs = np.zeros((len(cells), 4))
    gradients = []
    for xi in (-q, q):
        for eta in (-q, q):
            shape = (1 + signs[:, 0] * xi) * (1 + signs[:, 1] * eta) / 4
            derivative = np.column_stack(
                (
                    signs[:, 0] * (1 + signs[:, 1] * eta),
                    signs[:, 1] * (1 + signs[:, 0] * xi),
                )
            ) / (2 * pitch)
            weight = pitch**2 / 4
            ke += weight * derivative @ derivative.T
            at = np.einsum("i,eij->ej", shape, coordinates[cells])
            target = np.column_stack((at[:, 1], -at[:, 0]))
            local_rhs += weight * target @ derivative.T
            gradients.append((derivative, target, weight))
    flat = cells.ravel()
    size = len(unique)
    rhs = np.bincount(flat, weights=local_rhs.ravel(), minlength=size)
    diagonal = np.bincount(
        flat, weights=np.tile(np.diag(ke), len(cells)), minlength=size
    )

    def matvec(value):
        local = value[cells] @ ke.T
        return np.bincount(flat, weights=local.ravel(), minlength=size)

    warp, iterations, residual = pcg(matvec, rhs, diagonal, anchors)
    energy = 0.0
    max_shear_per_twist = 0.0
    for derivative, target, weight in gradients:
        shear = warp[cells] @ derivative - target
        energy += weight * float(np.sum(shear**2))
        max_shear_per_twist = max(
            max_shear_per_twist, float(np.max(np.linalg.norm(shear, axis=1)))
        )
    # Remove a separate affine axial displacement on each island. This does not
    # alter J; it identifies only non-planar warping, not section translation/tilt.
    nonplanar = np.zeros_like(warp)
    for label in anchors:
        selected = labels == label
        design = np.column_stack((np.ones(selected.sum()), coordinates[selected]))
        nonplanar[selected] = (
            warp[selected]
            - design @ np.linalg.lstsq(design, warp[selected], rcond=None)[0]
        )
    polar = pitch**2 * float(np.sum(np.sum(centers**2, axis=1) + pitch**2 / 6))
    return {
        "paso_mm": pitch,
        "desfase_malla": list(shift),
        "area_raster_mm2": len(cells) * pitch**2,
        "J_mm4": energy,
        "polar_raster_mm4": polar,
        "alabeo_no_plano_pv_mm2": float(np.ptp(nonplanar)),
        "alabeo_no_plano_max_mm2": float(np.max(np.abs(nonplanar))),
        "tension_tangencial_por_T_MPa_Nmm": max_shear_per_twist / energy,
        "componentes_raster": len(anchors),
        "nodos": size,
        "celdas": len(cells),
        "iteraciones": iterations,
        "residuo_relativo": residual,
    }


def flat_punch(force, radius, e_part, nu_part, e_tool, nu_tool):
    """Smooth elastic circular flat punch; no roughness/plasticity calibration."""
    inverse_modulus = (1 - nu_part**2) / e_part + (1 - nu_tool**2) / e_tool
    stiffness = 2 * radius / inverse_modulus
    return {
        "E_reducido_MPa": 1 / inverse_modulus,
        "k_N_mm": stiffness,
        "acercamiento_mm": force / stiffness,
        "presion_media_MPa": force / (math.pi * radius**2),
        "presion_borde": "Singularidad elástica de punzón plano ideal; presión media no demuestra ausencia de plastificación del borde.",
    }


def fit_circle_metrics(points, original_radius):
    """Separate rigid center shift, mean diameter change and radial form."""
    points = np.asarray(points)
    design = np.column_stack((2 * points, np.ones(len(points))))
    cx, cy, level = np.linalg.lstsq(design, np.sum(points**2, axis=1), rcond=None)[0]
    radius = math.sqrt(max(level + cx**2 + cy**2, 0))
    deviations = np.linalg.norm(points - [cx, cy], axis=1) - radius
    return {
        "redondez_pv_mm": float(np.ptp(deviations)),
        "cambio_diametro_mm": 2 * (radius - original_radius),
        "centro_ajustado_mm": [float(cx), float(cy)],
        "traslacion_centro_mm": math.hypot(cx, cy),
    }


def thick_ring_pressure(a, b, pressure, modulus, poisson, plane="stress"):
    """Lamé free outer boundary: bore expansion from uniform internal pressure.

    A prescribed annulus is an engineering analog; CAD must supply its actual
    uninterrupted ligament before using it as a quantitative bore prediction.
    """
    if not 0 < a < b:
        raise ValueError("Annulus requires 0 < inner < outer radius")
    constant = pressure * a**2 / (b**2 - a**2)
    inverse = pressure * a**2 * b**2 / (b**2 - a**2)
    if plane == "strain":
        displacement = (
            (1 + poisson) / modulus * ((1 - 2 * poisson) * constant * a + inverse / a)
        )
    else:
        displacement = (
            (1 - poisson) * constant * a + (1 + poisson) * inverse / a
        ) / modulus
    return {
        "cambio_diametro_mm": 2 * displacement,
        "sigma_circunferencial_interior_MPa": constant + inverse / a**2,
    }


def balanced_disk(
    radius, modulus, poisson, contacts, plane="stress", n_theta=64, n_radial=12
):
    """CST disk with self-equilibrated *peripheral* Hertz-shaped tractions.

    contacts=(angle radians, inward line resultant N/mm, half-contact angle).
    Contact width stays physical when the mesh changes. Three gauge DOFs only
    remove rigid motions; their reactions must be numerically zero.
    """
    angles = list(np.linspace(0, 2 * math.pi, n_theta, endpoint=False))
    for angle, _, half in contacts:
        angles.extend(
            (angle + half * value) % (2 * math.pi) for value in np.linspace(-1, 1, 9)
        )
    angles = np.array(sorted({round(angle, 12) for angle in angles}))
    count_theta = len(angles)
    # Cluster radial layers towards the contact boundary.
    radial = radius * (1 - (1 - np.linspace(0, 1, n_radial + 1)) ** 2)
    nodes = [[0.0, 0.0]]
    for value in radial[1:]:
        nodes.extend(np.column_stack((value * np.cos(angles), value * np.sin(angles))))
    nodes = np.asarray(nodes)
    triangles = [
        (0, 1 + index, 1 + (index + 1) % count_theta) for index in range(count_theta)
    ]
    for ring in range(1, n_radial):
        inner, outer = 1 + (ring - 1) * count_theta, 1 + ring * count_theta
        for index in range(count_theta):
            following = (index + 1) % count_theta
            triangles.extend(
                [
                    (inner + index, outer + index, outer + following),
                    (inner + index, outer + following, inner + following),
                ]
            )
    triangles = np.asarray(triangles)
    xy = nodes[triangles]
    twice = (xy[:, 1, 0] - xy[:, 0, 0]) * (xy[:, 2, 1] - xy[:, 0, 1]) - (
        xy[:, 2, 0] - xy[:, 0, 0]
    ) * (xy[:, 1, 1] - xy[:, 0, 1])
    if np.any(twice <= 0):
        raise ArithmeticError("Nonpositive disk triangle")
    area = twice / 2
    beta = (
        np.column_stack(
            (
                xy[:, 1, 1] - xy[:, 2, 1],
                xy[:, 2, 1] - xy[:, 0, 1],
                xy[:, 0, 1] - xy[:, 1, 1],
            )
        )
        / twice[:, None]
    )
    gamma = (
        np.column_stack(
            (
                xy[:, 2, 0] - xy[:, 1, 0],
                xy[:, 0, 0] - xy[:, 2, 0],
                xy[:, 1, 0] - xy[:, 0, 0],
            )
        )
        / twice[:, None]
    )
    strain = np.zeros((len(triangles), 3, 6))
    strain[:, 0, 0::2] = beta
    strain[:, 1, 1::2] = gamma
    strain[:, 2, 0::2] = gamma
    strain[:, 2, 1::2] = beta
    if plane == "strain":
        factor = modulus / ((1 + poisson) * (1 - 2 * poisson))
        constitutive = factor * np.array(
            [
                [1 - poisson, poisson, 0],
                [poisson, 1 - poisson, 0],
                [0, 0, (1 - 2 * poisson) / 2],
            ]
        )
    else:
        constitutive = (
            modulus
            / (1 - poisson**2)
            * np.array([[1, poisson, 0], [poisson, 1, 0], [0, 0, (1 - poisson) / 2]])
        )
    local = area[:, None, None] * np.einsum(
        "eai,ab,ebj->eij", strain, constitutive, strain
    )
    dofs = np.stack((2 * triangles, 2 * triangles + 1), axis=-1).reshape(-1, 6)
    size = 2 * len(nodes)
    flat = dofs.ravel()
    diagonal = np.bincount(
        flat, weights=np.diagonal(local, axis1=1, axis2=2).ravel(), minlength=size
    )

    def matvec(value):
        element = np.einsum("eij,ej->ei", local, value[dofs])
        return np.bincount(flat, weights=element.ravel(), minlength=size)

    load = np.zeros((len(nodes), 2))
    outer = 1 + (n_radial - 1) * count_theta
    for angle, resultant, half in contacts:
        delta = np.arctan2(np.sin(angles - angle), np.cos(angles - angle))
        selected = np.abs(delta) <= half + 1e-10
        sorted_indexes = np.where(selected)[0][np.argsort(delta[selected])]
        direction = np.array([math.cos(angle), math.sin(angle)])
        nodal = np.zeros((count_theta, 2))
        # Consistent nodal forces: integrate semi-elliptic traction with two
        # Gauss points on each small contact edge; normalized by actual resultant.
        for first, last in itertools.pairwise(sorted_indexes):
            a, b = delta[first], delta[last]
            for coordinate in (-1 / math.sqrt(3), 1 / math.sqrt(3)):
                t = (coordinate + 1) / 2
                at = a * (1 - t) + b * t
                weight = math.sqrt(max(1 - (at / half) ** 2, 0)) * (b - a) / 2
                vector = -weight * np.array(
                    [math.cos(angle + at), math.sin(angle + at)]
                )
                nodal[first] += (1 - t) * vector
                nodal[last] += t * vector
        magnitude = -float(np.sum(nodal, axis=0) @ direction)
        nodal *= resultant / magnitude
        # Symmetric contact integration should have zero tangential resultant.
        load[outer : outer + count_theta] += nodal
    force_sum = load.sum(axis=0)
    moment_sum = float(np.sum(nodes[:, 0] * load[:, 1] - nodes[:, 1] * load[:, 0]))
    norm_load = float(np.sum(np.linalg.norm(load, axis=1)))
    if (
        np.linalg.norm(force_sum) > 1e-7 * norm_load
        or abs(moment_sum) > 1e-7 * norm_load * radius
    ):
        raise ArithmeticError(
            f"Unbalanced peripheral traction: {force_sum}, {moment_sum}"
        )
    gauges = [0, 1, 2 * outer + 1]
    displacement, iterations, residual = pcg(
        matvec, load.ravel(), diagonal, gauges, rtol=2e-9, maxiter=20000
    )
    reactions = matvec(displacement) - load.ravel()
    reaction_ratio = float(np.linalg.norm(reactions[gauges]) / norm_load)
    if reaction_ratio > 2e-6:
        raise ArithmeticError("Gauge has become an artificial center support")
    xy = nodes[outer : outer + count_theta]
    moved = displacement.reshape(-1, 2)[outer : outer + count_theta]
    updated = xy + moved
    design = np.column_stack((2 * updated, np.ones(len(updated))))
    cx, cy, level = np.linalg.lstsq(design, np.sum(updated**2, axis=1), rcond=None)[0]
    fitted_radius = math.sqrt(level + cx**2 + cy**2)
    radial_residual = np.linalg.norm(updated - [cx, cy], axis=1) - fitted_radius
    return {
        "n_theta_base": n_theta,
        "n_radial": n_radial,
        "nodos": len(nodes),
        "redondez_pv_mm": float(np.ptp(radial_residual)),
        "cambio_diametro_ajustado_mm": 2 * (fitted_radius - radius),
        "traslacion_centro_mm": math.hypot(cx, cy),
        "reaccion_gauges_sobre_carga": reaction_ratio,
        "residuo_relativo": residual,
        "iteraciones": iterations,
        "resultante_fuerza_N_mm": force_sum.tolist(),
        "resultante_momento_N": moment_sum,
    }
