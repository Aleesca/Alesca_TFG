"""Section warping and small elastic contact models, N--mm--MPa.

The torsion solver minimises integral[(w_y-z)^2+(w_z+y)^2] dA.
Natural (traction free) boundary conditions apply on every outer/inner loop.
Each connected component has its own additive gauge; holes are not grounded.
Raster geometry is an approximation, not a certified lower bound on CAD J.
"""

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
