"""Elasticidad lineal 3D de la culata y contraste con bloque y viga.

El sólido es la entrega STEP. Los apoyos son discos de 12 mm con muelle
normal unilateral. No usa Fusion y no escribe los archivos de rigidez.
"""

import argparse
import gzip
import hashlib
import inspect
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from scipy import __version__ as SCIPY_VERSION
from scipy.sparse import coo_matrix, diags, triu
from scipy.sparse.linalg import LinearOperator, cg, gmres, spilu, spsolve

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/fabricacion/elasticidad-solida.json"
OUT = ROOT / "results/definicion-piezas/elasticidad-solida.json"
MESH_DIR = ROOT / "results/definicion-piezas/mallas"
A_TET = 0.5854101966249685
B_TET = 0.1381966011250105
GAUSS_TET = np.array(
    [
        [B_TET, B_TET, B_TET],
        [A_TET, B_TET, B_TET],
        [B_TET, A_TET, B_TET],
        [B_TET, B_TET, A_TET],
    ]
)
WEIGHT_TET = np.full(4, 0.25 / 6.0)
EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))
TRI_EDGES = ((0, 1), (1, 2), (2, 0))
GAUSS_TRI = np.array(
    [[1.0 / 6.0, 1.0 / 6.0], [2.0 / 3.0, 1.0 / 6.0], [1.0 / 6.0, 2.0 / 3.0]]
)
WEIGHT_TRI = np.full(3, 1.0 / 6.0)
DIRECT_RUNTIME = None


def configure_direct_solver(spec):
    """Localiza el runtime MKL instalado con ANSYS; no inicia un solver de ANSYS."""
    global DIRECT_RUNTIME
    if spec.get("solver", {}).get("metodo") != "pardiso":
        return
    import ctypes

    root_ansys = Path(os.environ.get("AWP_ROOT261", ""))
    directory = root_ansys / "tp/IntelMKL/2024.2.3/winx64"
    library = directory / "mkl_rt.2.dll"
    if not library.exists():
        raise RuntimeError("No está disponible el runtime MKL 2024.2.3 de ANSYS")
    os.environ["PYPARDISO_MKL_RT"] = str(library)
    os.environ["PATH"] = str(directory) + os.pathsep + os.environ.get("PATH", "")
    os.environ["MKL_THREADING_LAYER"] = "SEQUENTIAL"
    import pypardiso

    probe = pypardiso.PyPardisoSolver(mtype=2)
    buffer = ctypes.create_string_buffer(256)
    probe.libmkl.MKL_Get_Version_String(buffer, ctypes.c_int(256))
    DIRECT_RUNTIME = {
        "metodo": "pardiso_spd",
        "pypardiso": pypardiso.__version__,
        "biblioteca": str(library),
        "version_mkl": buffer.value.decode("ascii"),
        "sha256_biblioteca": sha256(library),
        "paralelismo": "secuencial",
    }


def solve_pardiso(matrix, load):
    from pypardiso import PyPardisoSolver

    # Equilibrado simétrico. El residuo se comprueba en el sistema original.
    scale = 1.0 / np.sqrt(np.abs(matrix.diagonal()))
    normalized = matrix.copy()
    normalized.data *= np.repeat(scale, np.diff(normalized.indptr))
    normalized.data *= scale[normalized.indices]
    upper = triu(normalized, format="csr")
    del normalized
    solver = PyPardisoSolver(mtype=2, size_limit_storage=0)
    started = time.monotonic()
    try:
        solution = solver.solve(upper, scale * load) * scale
    finally:
        solver.free_memory(everything=True)
    residual = float(
        np.linalg.norm(matrix @ solution - load) / max(np.linalg.norm(load), 1e-30)
    )
    if not np.all(np.isfinite(solution)) or residual > 1e-5:
        raise RuntimeError(f"PARDISO sin residuo admisible: {residual}")
    return solution, {
        "metodo": "pardiso_spd",
        "info": 0,
        "residuo_relativo": residual,
        "tiempo_s": time.monotonic() - started,
    }


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tet10_basis(points):
    """Funciones y derivadas en (r, s, t), con L1 = 1-r-s-t."""
    r, s, t = points[:, 0], points[:, 1], points[:, 2]
    bary = np.stack((1.0 - r - s - t, r, s, t), axis=1)
    gradient = np.array(
        [[-1.0, -1.0, -1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    )
    shape = np.zeros((len(points), 10))
    deriv = np.zeros((len(points), 10, 3))
    for index in range(4):
        value = bary[:, index]
        shape[:, index] = value * (2.0 * value - 1.0)
        deriv[:, index, :] = (4.0 * value - 1.0)[:, None] * gradient[index]
    for slot, (first, second) in enumerate(EDGES, start=4):
        shape[:, slot] = 4.0 * bary[:, first] * bary[:, second]
        deriv[:, slot, :] = 4.0 * (
            bary[:, first, None] * gradient[second]
            + bary[:, second, None] * gradient[first]
        )
    return shape, deriv


def isotropic(modulus, poisson):
    lam = modulus * poisson / ((1.0 + poisson) * (1.0 - 2.0 * poisson))
    mu = modulus / (2.0 * (1.0 + poisson))
    matrix = np.zeros((6, 6))
    matrix[:3, :3] = lam
    matrix[np.diag_indices(3)] += 2.0 * mu
    matrix[3, 3] = matrix[4, 4] = matrix[5, 5] = mu
    return matrix


def orient_tets(coords, nodes):
    """Vértices y aristas 01, 12, 20, 03, 13, 23 con volumen positivo."""
    out = nodes.copy()
    corner = coords[out[:, :4]]
    volume = np.einsum(
        "ei,ei->e",
        corner[:, 1] - corner[:, 0],
        np.cross(corner[:, 2] - corner[:, 0], corner[:, 3] - corner[:, 0]),
    )
    flip = volume < 0.0
    if np.any(flip):
        n1, n2 = out[flip, 1].copy(), out[flip, 2].copy()
        e01, e20 = out[flip, 4].copy(), out[flip, 6].copy()
        e13, e23 = out[flip, 8].copy(), out[flip, 9].copy()
        out[flip, 1], out[flip, 2] = n2, n1
        out[flip, 4], out[flip, 6] = e20, e01
        out[flip, 8], out[flip, 9] = e23, e13
    return out, int(np.count_nonzero(flip))


def element_matrices(coords, elasticity, deriv, weights):
    jac = np.einsum("gak,eam->egkm", deriv, coords)
    det = np.linalg.det(jac)
    if np.min(det) <= 0.0:
        raise RuntimeError(f"Jacobiano no positivo: {float(np.min(det))}")
    inverse = np.linalg.inv(jac)
    # jac[k, c] = dx_c / dξ_k. La derivada cartesiana usa la traspuesta del inverso.
    dndx = np.einsum("gak,egmk->egam", deriv, inverse)
    count, gauss = coords.shape[0], deriv.shape[0]
    strain = np.zeros((count, gauss, 6, 30))
    for node in range(10):
        col = 3 * node
        dx, dy, dz = dndx[:, :, node, 0], dndx[:, :, node, 1], dndx[:, :, node, 2]
        strain[:, :, 0, col] = dx
        strain[:, :, 1, col + 1] = dy
        strain[:, :, 2, col + 2] = dz
        strain[:, :, 3, col] = dy
        strain[:, :, 3, col + 1] = dx
        strain[:, :, 4, col + 1] = dz
        strain[:, :, 4, col + 2] = dy
        strain[:, :, 5, col] = dz
        strain[:, :, 5, col + 2] = dx
    stressed = np.einsum("ab,egbj->egaj", elasticity, strain)
    stiff = np.einsum("g,eg,egka,egkb->eab", weights, det, strain, stressed)
    volumes = det @ weights
    return stiff, volumes, strain


def assemble(coords, elements, elasticity):
    _, deriv = tet10_basis(GAUSS_TET)
    # Reducir por niveles evita mantener y volver a concatenar 900 coeficientes
    # COO por tetraedro de todo el sólido a la vez.
    levels, volumes = [], []
    for start in range(0, len(elements), 400):
        batch = elements[start : start + 400]
        stiff, volume, _ = element_matrices(
            coords[batch], elasticity, deriv, WEIGHT_TET
        )
        dofs = np.repeat(batch * 3, 3, axis=1)
        dofs[:, 1::3] += 1
        dofs[:, 2::3] += 2
        block = coo_matrix(
            (
                stiff.ravel(),
                (
                    np.repeat(dofs[:, :, None], 30, axis=2).ravel(),
                    np.repeat(dofs[:, None, :], 30, axis=1).ravel(),
                ),
            ),
            shape=(len(coords) * 3, len(coords) * 3),
        ).tocsr()
        level = 0
        while level < len(levels) and levels[level] is not None:
            block = levels[level] + block
            levels[level] = None
            level += 1
        if level == len(levels):
            levels.append(block)
        else:
            levels[level] = block
        volumes.append(volume)
    matrix = sum(block for block in levels if block is not None)
    matrix.sum_duplicates()
    return matrix, np.concatenate(volumes)


def solve_spd(matrix, load):
    if DIRECT_RUNTIME is not None and matrix.shape[0] > 30000:
        return solve_pardiso(matrix, load)
    scale = max(float(np.linalg.norm(load)), 1e-30)

    def residual_of(vector):
        return float(np.linalg.norm(matrix @ vector - load) / scale)

    diagonal = np.abs(matrix.diagonal())
    diagonal[diagonal < 1e-18] = 1.0
    kwargs = {"maxiter": 8000}
    parameters = inspect.signature(cg).parameters
    kwargs["rtol" if "rtol" in parameters else "tol"] = 1e-8
    displacement, info = cg(matrix, load, M=diags(1.0 / diagonal), **kwargs)
    residual = residual_of(displacement)
    method = "cg-jacobi"
    if info != 0 or residual > 1e-6:
        try:
            factor = spilu(matrix.tocsc(), drop_tol=1e-4, fill_factor=12)
            operator = LinearOperator(matrix.shape, matvec=factor.solve)
            # ILU no es necesariamente SPD: usar GMRES, no el CG de la rama Jacobi.
            other, other_info = gmres(
                matrix, load, M=operator, rtol=1e-8, restart=50, maxiter=300
            )
            other_residual = residual_of(other)
        except RuntimeError, ValueError:
            other, other_info, other_residual = None, info, residual
        if other is not None and other_residual < residual:
            displacement, info, residual = other, other_info, other_residual
            method = "gmres-spilu"
    if residual > 1e-5:
        if matrix.shape[0] > 120000:
            raise RuntimeError(
                f"Solver sin convergencia ({method}, info={info}, residuo={residual})"
            )
        displacement = np.asarray(spsolve(matrix.tocsc(), load), dtype=float)
        residual = residual_of(displacement)
        method = "superlu"
        info = 0
    if residual > 1e-5:
        raise RuntimeError(
            f"Solver sin convergencia ({method}, info={info}, residuo={residual})"
        )
    return displacement, {
        "metodo": method,
        "info": int(info),
        "residuo_relativo": residual,
    }


def reduce_and_solve(matrix, load, values):
    """values[d] es el desplazamiento impuesto, o NaN si el grado queda libre."""
    free = np.isnan(values)
    known = np.zeros(matrix.shape[0])
    known[~free] = values[~free]
    rhs = load[free] - matrix[free][:, ~free] @ known[~free]
    solved, report = solve_spd(matrix[free][:, free], rhs)
    known[free] = solved
    report["grados_libres"] = int(np.count_nonzero(free))
    return known, report


def check_basis():
    moduli = np.linalg.eigvalsh(isotropic(70000.0, 0.33))
    if np.min(moduli) <= 0.0:
        raise RuntimeError(f"La matriz elástica no es definida positiva: {moduli}")
    shape, deriv = tet10_basis(GAUSS_TET)
    unity = np.max(np.abs(shape.sum(axis=1) - 1.0))
    partition = np.max(np.abs(deriv.sum(axis=1)))
    if unity > 1e-12 or partition > 1e-12:
        raise RuntimeError(f"Base tet10 inconsistente: {unity}, {partition}")
    coords = np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [0.5, 0.0, 0.0],
            [0.5, 0.5, 0.0],
            [0.0, 0.5, 0.0],
            [0.0, 0.0, 0.5],
            [0.5, 0.0, 0.5],
            [0.0, 0.5, 0.5],
        ]
    )
    _, _, strain = element_matrices(
        coords[None, :, :], isotropic(70000.0, 0.33), deriv, WEIGHT_TET
    )
    nodal = np.zeros(30)
    nodal[0::3] = coords[:, 0]
    nodal[1::3] = 0.2 * coords[:, 1]
    nodal[2::3] = -0.1 * coords[:, 2]
    got = np.einsum("gka,a->gk", strain[0], nodal)
    target = np.tile(np.array([1.0, 0.2, -0.1, 0.0, 0.0, 0.0]), (4, 1))
    error = float(np.max(np.abs(got - target)))
    if error > 1e-9:
        raise RuntimeError(f"Deformación del tet10 lineal incorrecta: {error}")
    corners = np.array(
        [
            [0.2, -0.4, 0.1],
            [1.3, 0.2, -0.3],
            [0.1, 1.1, 0.4],
            [-0.2, 0.3, 1.2],
        ]
    )
    skewed = np.vstack([corners, *[0.5 * (corners[a] + corners[b]) for a, b in EDGES]])
    _, _, skewed_strain = element_matrices(
        skewed[None, :, :], isotropic(70000.0, 0.33), deriv, WEIGHT_TET
    )
    skewed_u = np.zeros(30)
    skewed_u[0::3] = skewed[:, 0]
    skewed_u[1::3] = 0.2 * skewed[:, 1]
    skewed_u[2::3] = -0.1 * skewed[:, 2]
    skewed_got = np.einsum("gka,a->gk", skewed_strain[0], skewed_u)
    skewed_error = float(np.max(np.abs(skewed_got - target)))
    if skewed_error > 1e-9:
        raise RuntimeError(f"Deformación del tet10 sesgado incorrecta: {skewed_error}")
    return {
        "particion_unidad": unity,
        "error_deformacion_lineal": error,
        "error_deformacion_sesgada": skewed_error,
    }


def gmsh_orders(gmsh):
    gmsh.model.add("orden")
    gmsh.model.occ.addBox(0, 0, 0, 1, 1, 1)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 2.0)
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tags, coord, _ = gmsh.model.mesh.getNodes()
    xyz = coord.reshape(-1, 3)
    index = {int(tag): i for i, tag in enumerate(tags)}
    _, _, nodes = gmsh.model.mesh.getElements(3)
    tet = np.array([index[int(tag)] for tag in nodes[0][:10]])
    mids = {}
    for i in range(10):
        for j in range(i + 1, 10):
            mid = 0.5 * (xyz[tet[i]] + xyz[tet[j]])
            for k in range(10):
                if k not in (i, j) and np.linalg.norm(xyz[tet[k]] - mid) < 1e-6:
                    mids[k] = tuple(sorted((i, j)))
    if set(mids) != set(range(4, 10)) or set().union(*mids.values()) != set(range(4)):
        raise RuntimeError(f"Orden de nodos Gmsh no reconocido: {mids}")
    edge_at = {pair: slot for slot, pair in mids.items()}
    perm = [0, 1, 2, 3] + [edge_at[tuple(sorted(edge))] for edge in EDGES]
    _, _, faces = gmsh.model.mesh.getElements(2)
    tri = np.array([index[int(tag)] for tag in faces[0][:6]])
    tri_mids = {}
    for i in range(6):
        for j in range(i + 1, 6):
            mid = 0.5 * (xyz[tri[i]] + xyz[tri[j]])
            for k in range(6):
                if k not in (i, j) and np.linalg.norm(xyz[tri[k]] - mid) < 1e-6:
                    tri_mids[k] = tuple(sorted((i, j)))
    if set(tri_mids) != {3, 4, 5}:
        raise RuntimeError(f"Orden de triángulo Gmsh no reconocido: {tri_mids}")
    tri_at = {pair: slot for slot, pair in tri_mids.items()}
    tri_perm = [0, 1, 2] + [tri_at[tuple(sorted(edge))] for edge in TRI_EDGES]
    gmsh.model.remove()
    return perm, tri_perm


def mesh_occ(gmsh, shape, size, order_perm, tri_perm):
    gmsh.model.add("pieza")
    kind, tag = shape
    if kind == "box":
        gmsh.model.occ.addBox(*tag)
    else:
        gmsh.model.occ.importShapes(tag)
    gmsh.model.occ.synchronize()
    volumes = gmsh.model.getEntities(3)
    if len(volumes) != 1:
        raise RuntimeError(f"El STEP no tiene un único sólido: {len(volumes)}")
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMin", size)
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("General.NumThreads", 1)
    for name in (
        "Mesh.MaxNumThreads1D",
        "Mesh.MaxNumThreads2D",
        "Mesh.MaxNumThreads3D",
    ):
        gmsh.option.setNumber(name, 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tags, coord, _ = gmsh.model.mesh.getNodes()
    xyz = coord.reshape(-1, 3)
    index = {int(tag): i for i, tag in enumerate(tags)}
    types, _, connectivity = gmsh.model.mesh.getElements(3)
    slot = list(types).index(11)
    raw = np.array(
        [index[int(tag)] for tag in connectivity[slot]], dtype=np.int32
    ).reshape(-1, 10)
    elements, flipped = orient_tets(xyz, raw[:, order_perm])
    stypes, _, sconn = gmsh.model.mesh.getElements(2)
    triangles = np.zeros((0, 6), dtype=np.int32)
    if 9 in list(stypes):
        block = list(stypes).index(9)
        triangles = np.array(
            [index[int(tag)] for tag in sconn[block]], dtype=np.int32
        ).reshape(-1, 6)
        triangles = triangles[:, tri_perm]
    mass = gmsh.model.occ.getMass(3, volumes[0][1])
    gmsh.model.remove()
    return (
        xyz,
        elements,
        triangles,
        {"volumen_occ_mm3": float(mass), "tets_reorientados": flipped},
    )


def narrow_bore_fields(gmsh, first_id, size, divisions=4):
    """Tamaño constante en galerías y sus bordes, sin engrosar los agujeros.

    Constant/IncludeBoundary evita evaluar una expresión por cilindro y punto.
    El valor se combina por Min; Max anularía el refinamiento de la galería.
    """
    ids = []
    galleries = []
    field_id = first_id
    for _dim, tag in gmsh.model.getEntities(2):
        if gmsh.model.getType(2, tag) != "Cylinder":
            continue
        xmin, ymin, zmin, xmax, ymax, zmax = gmsh.model.getBoundingBox(2, tag)
        spans = [
            (xmax - xmin, (1.0, 0.0, 0.0)),
            (ymax - ymin, (0.0, 1.0, 0.0)),
            (zmax - zmin, (0.0, 0.0, 1.0)),
        ]
        spans.sort(key=lambda item: item[0], reverse=True)
        length, axis = spans[0]
        cross = max(spans[1][0], spans[2][0])
        if length < 70.0 or cross > 14.0:
            continue
        uv_min, uv_max = gmsh.model.getParametrizationBounds(2, tag)
        uv = (np.asarray(uv_min) + np.asarray(uv_max)) / 2
        curvature = float(gmsh.model.getCurvature(2, tag, uv)[0])
        radius = 1.0 / abs(curvature)
        cmax, cmin, dmax, dmin = gmsh.model.getPrincipalCurvatures(tag, uv)
        axis = np.asarray(dmax if abs(cmax[0]) < abs(cmin[0]) else dmin, dtype=float)
        axis /= np.linalg.norm(axis)
        h = min(size, 2.0 * radius / divisions)
        gmsh.model.mesh.field.add("Constant", field_id)
        gmsh.model.mesh.field.setNumber(field_id, "VIn", h)
        gmsh.model.mesh.field.setNumber(field_id, "VOut", 1e22)
        gmsh.model.mesh.field.setNumber(field_id, "IncludeBoundary", 1)
        gmsh.model.mesh.field.setNumbers(field_id, "SurfacesList", [tag])
        point = np.asarray(gmsh.model.getValue(2, tag, uv))
        normal = np.asarray(gmsh.model.getNormal(tag, uv))
        # El signo de la normal paramétrica se comprueba con el centro del bbox.
        center = np.array([(xmin + xmax) / 2, (ymin + ymax) / 2, (zmin + zmax) / 2])
        candidates = [point - radius * normal, point + radius * normal]
        axis = np.asarray(axis)
        origin = min(
            candidates, key=lambda p: np.linalg.norm(np.cross(p - center, axis))
        )
        galleries.append(
            {
                "cara_gmsh": tag,
                "radio_mm": radius,
                "h_mm": h,
                "origen_mm": origin.tolist(),
                "eje": axis.tolist(),
            }
        )
        ids.append(field_id)
        field_id += 1
    return ids, field_id, galleries


def check_gallery_triangles(gmsh, galleries):
    """Rechaza triángulos que abarcan el agujero en vez de seguir su pared."""
    tags, coords, _ = gmsh.model.mesh.getNodes()
    xyz = np.asarray(coords).reshape(-1, 3)
    index = {int(tag): i for i, tag in enumerate(tags)}
    checks = []
    for gallery in galleries:
        types, _, connect = gmsh.model.mesh.getElements(2, gallery["cara_gmsh"])
        block = list(types).index(2)
        nodes = np.asarray([index[int(t)] for t in connect[block]]).reshape(-1, 3)
        radial = xyz[nodes] - np.asarray(gallery["origen_mm"])
        axis = np.asarray(gallery["eje"])
        radial -= (radial @ axis)[..., None] * axis
        radius = gallery["radio_mm"]
        norms = np.linalg.norm(radial, axis=2)
        unit = radial / norms[..., None]
        cosines = np.stack(
            [
                np.sum(unit[:, i] * unit[:, j], axis=1)
                for i, j in ((0, 1), (1, 2), (2, 0))
            ]
        )
        max_angle = float(np.degrees(np.arccos(np.clip(cosines.min(), -1, 1))))
        radius_error = float(np.max(np.abs(norms - radius)))
        if radius_error > 0.01 or max_angle >= 90.0:
            raise RuntimeError(
                f"Galería {gallery['cara_gmsh']}: triángulos no admisibles, "
                f"ángulo {max_angle:.3f}°, error radial {radius_error:.4g} mm"
            )
        checks.append(
            {
                **gallery,
                "triangulos": len(nodes),
                "angulo_max_arista_grados": max_angle,
                "error_radial_vertices_mm": radius_error,
                "sin_triangulos_que_atraviesan_agujero": True,
            }
        )
    return checks


def field_mesh(gmsh, step, sizes, balls, order_perm, tri_perm, path, options=None):
    options = options or {}
    gmsh.model.add("culata")
    gmsh.model.occ.importShapes(str(step))
    gmsh.model.occ.synchronize()
    volumes = gmsh.model.getEntities(3)
    if len(volumes) != 1:
        raise RuntimeError(f"Culata STEP con {len(volumes)} sólidos")
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5)
    gmsh.option.setNumber("Mesh.MeshSizeMax", max(sizes))
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.option.setNumber("Mesh.Algorithm", 5)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    # La costura periódica es la parametrización OCC del cilindro, no una condición del sólido.
    gmsh.option.setNumber("Mesh.IgnorePeriodicity", 1)
    gmsh.option.setNumber("General.NumThreads", 1)
    for name in (
        "Mesh.MaxNumThreads1D",
        "Mesh.MaxNumThreads2D",
        "Mesh.MaxNumThreads3D",
    ):
        gmsh.option.setNumber(name, 1)
    ids = []
    for number, (center, radius, inner) in enumerate(balls, start=1):
        gmsh.model.mesh.field.add("Ball", number)
        gmsh.model.mesh.field.setNumber(number, "VIn", inner)
        gmsh.model.mesh.field.setNumber(number, "VOut", sizes[0])
        gmsh.model.mesh.field.setNumber(number, "XCenter", float(center[0]))
        gmsh.model.mesh.field.setNumber(number, "YCenter", float(center[1]))
        gmsh.model.mesh.field.setNumber(number, "ZCenter", float(center[2]))
        gmsh.model.mesh.field.setNumber(number, "Radius", radius)
        gmsh.model.mesh.field.setNumber(number, "Thickness", radius)
        ids.append(number)
    box = len(ids) + 1
    gmsh.model.mesh.field.add("Box", box)
    gmsh.model.mesh.field.setNumber(box, "VIn", sizes[1])
    gmsh.model.mesh.field.setNumber(box, "VOut", sizes[0])
    gmsh.model.mesh.field.setNumber(box, "XMin", -570.0)
    gmsh.model.mesh.field.setNumber(box, "XMax", -530.0)
    gmsh.model.mesh.field.setNumber(box, "YMin", -120.0)
    gmsh.model.mesh.field.setNumber(box, "YMax", 160.0)
    gmsh.model.mesh.field.setNumber(box, "ZMin", -20.0)
    gmsh.model.mesh.field.setNumber(box, "ZMax", 100.0)
    gmsh.model.mesh.field.setNumber(box, "Thickness", 12.0)
    ids.append(box)
    merged = box + 1
    gmsh.model.mesh.field.add("Min", merged)
    gmsh.model.mesh.field.setNumbers(merged, "FieldsList", ids)
    bore_ids, capped, galleries = narrow_bore_fields(
        gmsh, merged + 1, sizes[0], options.get("divisiones_galeria", 4)
    )
    if bore_ids:
        gmsh.model.mesh.field.add("Min", capped)
        gmsh.model.mesh.field.setNumbers(capped, "FieldsList", [merged, *bore_ids])
        gmsh.model.mesh.field.setAsBackgroundMesh(capped)
    else:
        gmsh.model.mesh.field.setAsBackgroundMesh(merged)
    print(f"Mallando {path.name}", flush=True)
    try:
        gmsh.model.mesh.generate(2)
        gallery_checks = check_gallery_triangles(gmsh, galleries)
        print(f"Superficie comprobada: {len(gallery_checks)} galerías", flush=True)
        gmsh.model.mesh.generate(3)
    except Exception as exc:
        gmsh.model.remove()
        raise RuntimeError(str(exc)) from exc
    straight = options.get("geometria_afin", False)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", int(straight))
    gmsh.model.mesh.setOrder(2)
    if not straight:
        gmsh.model.mesh.optimize("HighOrder")
    tags, coord, _ = gmsh.model.mesh.getNodes()
    xyz = coord.reshape(-1, 3)
    index = {int(tag): i for i, tag in enumerate(tags)}
    types, _, connectivity = gmsh.model.mesh.getElements(3)
    slot = list(types).index(11)
    raw = np.array(
        [index[int(tag)] for tag in connectivity[slot]], dtype=np.int32
    ).reshape(-1, 10)
    elements, flipped = orient_tets(xyz, raw[:, order_perm])
    stypes, _, sconn = gmsh.model.mesh.getElements(2)
    block = list(stypes).index(9)
    triangles = np.array(
        [index[int(tag)] for tag in sconn[block]], dtype=np.int32
    ).reshape(-1, 6)
    triangles = triangles[:, tri_perm]
    _, deriv = tet10_basis(GAUSS_TET)
    minimum_jacobian = float("inf")
    invalid_count = 0
    for start in range(0, len(elements), 1000):
        jac = np.einsum("gak,eam->egkm", deriv, xyz[elements[start : start + 1000]])
        det = np.linalg.det(jac)
        minimum_jacobian = min(minimum_jacobian, float(det.min()))
        invalid_count += int(np.count_nonzero(np.any(det <= 0, axis=1)))
    mass = float(gmsh.model.occ.getMass(3, volumes[0][1]))
    quality = {
        "jacobiano_min_gauss_mm3": minimum_jacobian,
        "tetraedros_jacobiano_no_positivo": invalid_count,
    }
    if invalid_count:
        gmsh.model.remove()
        raise RuntimeError(
            f"Malla cuadrática no utilizable: {invalid_count} tetraedros "
            f"con jacobiano no positivo; mínimo {minimum_jacobian:g} mm³"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(str(path))
    gmsh.model.remove()
    return (
        xyz,
        elements,
        triangles,
        {
            "volumen_occ_mm3": mass,
            "tets_reorientados": flipped,
            "malla": str(path.relative_to(ROOT)).replace("\\", "/"),
            "galerias": gallery_checks,
            "calidad": quality,
            "geometria_afin": straight,
        },
    )


def bounded_field_mesh(spec, sizes, balls, perm, tri_perm, path):
    """Aísla Gmsh para poder interrumpir un mallado nativo que no regresa."""
    timeout = float(spec.get("tiempo_max_mallado_s", 300))
    with tempfile.TemporaryDirectory(prefix="tfg-malla-") as temporary:
        request = Path(temporary) / "entrada.json"
        result = Path(temporary) / "malla.npz"
        request.write_text(
            json.dumps(
                {
                    "step": str(ROOT / spec["solido"]),
                    "sizes": sizes,
                    "balls": [(np.asarray(p).tolist(), r, h) for p, r, h in balls],
                    "perm": perm,
                    "tri_perm": tri_perm,
                    "path": str(path),
                    "result": str(result),
                    "options": spec.get("opciones_mallado_activas", {}),
                }
            ),
            encoding="utf-8",
        )
        started = time.monotonic()
        process = subprocess.Popen(
            [sys.executable, str(Path(__file__)), "--malla-worker", str(request)]
        )
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            # Los launchers de Python en Windows pueden crear un proceso hijo.
            # Terminar solo el launcher deja Gmsh consumiendo recursos sin control.
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                    capture_output=True,
                    check=False,
                )
            else:
                process.kill()
            process.wait()
            raise RuntimeError(
                f"Mallado interrumpido tras {timeout:g} s; sin casos de carga"
            ) from exc
        if process.returncode != 0 or not result.exists():
            error_path = result.with_suffix(".error.json")
            if error_path.exists():
                raise RuntimeError(load_json(error_path)["error"])
            raise RuntimeError(f"Mallado no completado (código {process.returncode})")
        with np.load(result, allow_pickle=False) as arrays:
            info = json.loads(str(arrays["info"]))
            info["tiempo_mallado_s"] = time.monotonic() - started
            return arrays["xyz"], arrays["elements"], arrays["triangles"], info


def mesh_worker(request_path):
    import gmsh

    request = load_json(Path(request_path))
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 3)
    try:
        xyz, elements, triangles, info = field_mesh(
            gmsh,
            Path(request["step"]),
            request["sizes"],
            request["balls"],
            request["perm"],
            request["tri_perm"],
            Path(request["path"]),
            request.get("options", {}),
        )
        np.savez_compressed(
            request["result"],
            xyz=xyz,
            elements=elements,
            triangles=triangles,
            info=json.dumps(info),
        )
    except Exception as exc:
        Path(request["result"]).with_suffix(".error.json").write_text(
            json.dumps({"error": str(exc)}, ensure_ascii=False), encoding="utf-8"
        )
        raise
    finally:
        gmsh.finalize()


def tri6_basis(points):
    r, s = points[:, 0], points[:, 1]
    bary = np.stack((1.0 - r - s, r, s), axis=1)
    gradient = np.array([[-1.0, -1.0], [1.0, 0.0], [0.0, 1.0]])
    shape = np.zeros((len(points), 6))
    deriv = np.zeros((len(points), 6, 2))
    for index in range(3):
        value = bary[:, index]
        shape[:, index] = value * (2.0 * value - 1.0)
        deriv[:, index, :] = (4.0 * value - 1.0)[:, None] * gradient[index]
    for slot, (first, second) in enumerate(TRI_EDGES, start=3):
        shape[:, slot] = 4.0 * bary[:, first] * bary[:, second]
        deriv[:, slot, :] = 4.0 * (
            bary[:, first, None] * gradient[second]
            + bary[:, second, None] * gradient[first]
        )
    return shape, deriv


def surface_patch(coords, triangles, point, normal, radius, plane_tol=0.3):
    """Presión consistente en triángulos de 6 nodos cuyo plano contiene el disco."""
    shape, deriv = tri6_basis(GAUSS_TRI)
    chosen = []
    area = 0.0
    nodal = {}
    for tri in triangles:
        xyz = coords[tri]
        jac = np.einsum("gak,am->gkm", deriv, xyz)
        crossed = np.cross(jac[:, 0, :], jac[:, 1, :])
        scale = np.linalg.norm(crossed, axis=1)
        if np.any(scale <= 0.0):
            continue
        tri_area = float(scale @ WEIGHT_TRI)
        gauss_x = np.einsum("ga,ai->gi", shape, xyz)
        gauss_dist = np.abs((gauss_x - point) @ normal)
        centroid = gauss_x.mean(axis=0)
        delta = centroid - point
        dist = float(delta @ normal)
        radial = float(np.linalg.norm(delta - dist * normal))
        if gauss_dist.max() > plane_tol or radial > radius:
            continue
        weights = shape.T @ (WEIGHT_TRI * scale)
        for local, node in enumerate(tri):
            nodal[int(node)] = nodal.get(int(node), 0.0) + float(weights[local])
        area += tri_area
        chosen.append(tri)
    return nodal, area, len(chosen)


def add_rank_one(active, normal, weights, stiffness, rows, cols, data):
    normal = np.asarray(normal, dtype=float)
    outer = np.outer(normal, normal)
    for node, weight in weights.items():
        if node not in active:
            continue
        value = stiffness * weight * outer
        base = 3 * node
        for i in range(3):
            for j in range(3):
                rows.append(base + i)
                cols.append(base + j)
                data.append(value[i, j])


def analytical(gmsh, perm, tri_perm, elasticity):
    report = {"base": check_basis()}
    xyz, elements, triangles, info = mesh_occ(
        gmsh, ("box", (0, 0, 0, 10, 10, 10)), 2.5, perm, tri_perm
    )
    matrix, volumes = assemble(xyz, elements, elasticity)
    report["bloque_volumen_error"] = float(abs(volumes.sum() - 1000.0) / 1000.0)
    if (
        report["bloque_volumen_error"] > 0.02
        or abs(info["volumen_occ_mm3"] - 1000.0) > 1e-6
    ):
        raise RuntimeError(f"Volumen del bloque incorrecto: {volumes.sum()} {info}")
    load = np.zeros(len(xyz) * 3)
    prescribed = np.full(len(xyz) * 3, np.nan)
    top = np.where(np.abs(xyz[:, 2] - 10.0) < 1e-6)[0]
    bottom = np.where(np.abs(xyz[:, 2]) < 1e-6)[0]
    side = np.where(np.abs(xyz[:, 0] - 10.0) < 1e-6)[0]
    force = -70000.0
    weights, area, count = surface_patch(
        xyz, triangles, np.array([5.0, 5.0, 10.0]), np.array([0.0, 0.0, 1.0]), 20.0
    )
    if count < 4 or abs(area - 100.0) / 100.0 > 0.05:
        raise RuntimeError(
            f"Cara superior del bloque no cubierta: area={area}, n={count}"
        )
    scale = force / sum(weights.values())
    for node, weight in weights.items():
        load[3 * node + 2] += scale * weight
    for node in bottom:
        prescribed[3 * node + 2] = 0.0
    origin = int(np.argmin(np.linalg.norm(xyz, axis=1)))
    prescribed[3 * origin] = 0.0
    prescribed[3 * origin + 1] = 0.0
    far = int(np.argmin(np.linalg.norm(xyz - np.array([10.0, 0.0, 0.0]), axis=1)))
    prescribed[3 * far + 1] = 0.0
    solved, solver = reduce_and_solve(matrix, load, prescribed)
    uz = solved.reshape(-1, 3)[top, 2]
    ux = solved.reshape(-1, 3)[side, 0]
    expected_z = force / (70000.0 * 100.0) * 10.0
    expected_x = -0.33 * expected_z
    report["bloque"] = {
        "h_mm": 2.5,
        "uz_medio_mm": float(uz.mean()),
        "uz_analitico_mm": expected_z,
        "error_uz": float(abs(uz.mean() - expected_z) / abs(expected_z)),
        "ux_medio_mm": float(ux.mean()),
        "ux_analitico_mm": expected_x,
        "error_ux": float(abs(ux.mean() - expected_x) / abs(expected_x)),
        "solver": solver,
        "volumen_fem_mm3": float(volumes.sum()),
    }
    if report["bloque"]["error_uz"] > 0.02 or report["bloque"]["error_ux"] > 0.05:
        raise RuntimeError(f"Bloque analítico fuera de tolerancia: {report['bloque']}")

    length, width, height, tip = 200.0, 20.0, 10.0, -100.0
    beam_rows = []
    for size in (5.0, 2.5):
        xyz, elements, triangles, _ = mesh_occ(
            gmsh, ("box", (0, 0, 0, length, width, height)), size, perm, tri_perm
        )
        matrix, volumes = assemble(xyz, elements, elasticity)
        load = np.zeros(len(xyz) * 3)
        prescribed = np.full(len(xyz) * 3, np.nan)
        weights, area, count = surface_patch(
            xyz,
            triangles,
            np.array([length, width / 2.0, height / 2.0]),
            np.array([1.0, 0.0, 0.0]),
            30.0,
        )
        if count < 4:
            raise RuntimeError("La cara extrema de la viga no tiene nodos")
        scale = tip / sum(weights.values())
        for node, weight in weights.items():
            load[3 * node + 2] += scale * weight
        for node in np.where(xyz[:, 0] < 1e-6)[0]:
            prescribed[3 * node : 3 * node + 3] = 0.0
        solved, solver = reduce_and_solve(matrix, load, prescribed)
        target = np.array([length, width / 2.0, height / 2.0])
        node = int(np.argmin(np.linalg.norm(xyz - target, axis=1)))
        inertia = width * height**3 / 12.0
        shear = 70000.0 / (2.0 * (1.0 + 0.33))
        analytical_tip = tip * length**3 / (
            3.0 * 70000.0 * inertia
        ) + 1.2 * tip * length / (shear * width * height)
        beam_rows.append(
            {
                "h_mm": size,
                "nodos": len(xyz),
                "uz_punta_mm": float(solved.reshape(-1, 3)[node, 2]),
                "uz_eb_cortante_mm": float(analytical_tip),
                "error": float(
                    abs(solved.reshape(-1, 3)[node, 2] - analytical_tip)
                    / abs(analytical_tip)
                ),
                "volumen_error": float(
                    abs(volumes.sum() - length * width * height)
                    / (length * width * height)
                ),
                "solver": solver,
            }
        )
    report["viga"] = beam_rows
    if beam_rows[-1]["error"] > 0.08:
        raise RuntimeError(f"La viga fina no converge al valor analítico: {beam_rows}")
    return report


def series_stiffness(spec):
    terms = (
        spec["util"]["k_punzon_liso_D12_N_por_mm"],
        spec["util"]["k_base_N_por_mm"],
        spec["util"]["k_pie_contacto_N_por_mm"],
    )
    return 1.0 / sum(1.0 / value for value in terms)


def quotas(spec, study):
    fraction = spec["cuotas"]["fraccion"]
    found = {item["id"]: item for item in study["aceptacion"]["criterios"]}
    rows = []
    for name in spec["cuotas"]["criterios"]:
        item = found[name]
        if item["tipo"] == "max":
            span = item["limite"] - item["U"]
            base = "limite-U"
        else:
            span = 0.5 * (item["limites"][1] - item["limites"][0]) - item["U"]
            base = "semiancho-U"
        rows.append(
            {
                "id": name,
                "base_mm": span,
                "regla": base,
                "cuota_mm": fraction * span,
                "U_mm": item["U"],
            }
        )
    return rows


def assert_inputs(spec, study):
    material = study["materiales_hipotesis"]["aluminio"]
    tool = study["culata_util"]
    if (
        material["E_MPa"] != spec["material"]["E_MPa"]
        or material["nu"] != spec["material"]["nu"]
    ):
        raise RuntimeError(
            "El material del archivo de elasticidad no coincide con el estudio"
        )
    factor = tool["FS_cargas"]
    expected = {
        "corte_tangencial_factorizado_N": factor * tool["corte_tangencial_N"],
        "corte_normal_factorizado_N": factor * tool["corte_normal_N"],
        "momento_factorizado_Nmm": factor * tool["momento_adicional_Nm"] * 1000.0,
    }
    for key, value in expected.items():
        if abs(spec["cargas"][key] - value) > 1e-9:
            raise RuntimeError(f"Carga factorizada distinta del estudio: {key}")
    if spec["cargas"]["bridas_primarias_N"] != tool["bridas_N"]:
        raise RuntimeError("Las bridas no coinciden con el estudio")
    if spec["cargas"]["laterales_N"] != tool["apriete_lateral_axial_N"][:2]:
        raise RuntimeError("Los aprietes laterales no coinciden con el estudio")
    if spec["cargas"]["axial_N"] != tool["apriete_lateral_axial_N"][2]:
        raise RuntimeError("El apriete axial no coincide con el estudio")
    if spec["cargas"]["opuesto_primario_N"] != tool["apriete_opuesto_primario_N"]:
        raise RuntimeError("El contrapunto primario no coincide con el estudio")
    construction = load_json(ROOT / "data/fabricacion/rigidez-amarres.json")[
        "construccion"
    ]["revision_culata"]
    documented = spec["caso_documentado"]
    pads = construction["apoyos_adicionales"]
    if documented["bridas_coaxiales_nuevas_N"] != pads["precarga_brida_coaxial_N"]:
        raise RuntimeError("La brida coaxial documentada no es la de la construcción")
    if (
        documented["bridas_coaxiales_nuevas_N"]
        != spec["revision_apoyos"]["brida_coaxial_N"]
    ):
        raise RuntimeError("La brida coaxial del caso y la de la revisión no coinciden")
    if (
        documented["contrapunto_primario_N"]
        != construction["precarga_contrapunto_primario_N"]
    ):
        raise RuntimeError("El contrapunto documentado no es el de la construcción")
    hypothesis = spec["hipotesis_brida_1000N"]["bridas_coaxiales_nuevas_N"]
    if hypothesis == documented["bridas_coaxiales_nuevas_N"]:
        raise RuntimeError("La hipótesis de 1000 N no puede ser el mismo caso")
    if hypothesis != pads["hipotesis_distinta"]["precarga_brida_coaxial_N"]:
        raise RuntimeError("La hipótesis de 1000 N no está en la construcción")


def exterior_contours(geometry, station):
    section = next(
        row
        for row in geometry["secciones"]["culata_entrega_801"]
        if abs(row["x_mm"] - station) < 1e-6
    )
    loops = []
    for loop in section["contornos"]:
        if not loop["exterior"]:
            continue
        yz = np.asarray(loop["yz_mm"], dtype=float)
        y, z = yz[:, 0], yz[:, 1]
        y2, z2 = np.roll(y, -1), np.roll(z, -1)
        cross = y * z2 - y2 * z
        area = float(cross.sum() / 2.0)
        center = np.array(
            [
                float(((y + y2) * cross).sum() / (6.0 * area)),
                float(((z + z2) * cross).sum() / (6.0 * area)),
            ]
        )
        loops.append({"centro_yz_mm": center, "area_mm2": abs(area)})
    gap = None
    samples = []
    for loop in section["contornos"]:
        if loop["exterior"]:
            samples.append(
                np.asarray(loop["yz_mm"], dtype=float)[
                    :: max(1, len(loop["yz_mm"]) // 80)
                ]
            )
    if len(samples) > 1:
        gap = min(
            float(np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2).min())
            for i, a in enumerate(samples)
            for b in samples[i + 1 :]
        )
    return {
        "x_mm": section["x_mm"],
        "lumps_clip": section["lumps_clip"],
        "contornos_exteriores": len(loops),
        "area_tapa_mm2": section["area_tapa_mm2"],
        "separacion_min_muestreada_mm": gap,
        "bucles": loops,
    }


def choose_features(rings, station):
    guides = [
        item
        for item in rings
        if item["tipo"] == "valvula" and abs(item["radio_mm"] - 3.0) < 1e-9
    ]
    guide = min(guides, key=lambda item: abs(item["origen_eje_mm"][0] - station))
    # Los orígenes de una misma estación difieren unos micrómetros en el CAD.
    same_station = 1e-3
    boxes = [
        item
        for item in rings
        if abs(item["radio_mm"] - 15.5) < 1e-9
        and abs(item["origen_eje_mm"][0] - guide["origen_eje_mm"][0]) < same_station
    ]
    if len(boxes) != 1:
        raise RuntimeError(f"Cajas 15.5 en el x de la guía: {len(boxes)}")
    short = [
        item
        for item in rings
        if abs(item["radio_mm"] - 17.5) < 1e-9
        and abs(item["origen_eje_mm"][0] - guide["origen_eje_mm"][0]) < same_station
    ]
    return guide, boxes[0], short


def feature_point(feature):
    origin = np.asarray(feature["origen_eje_mm"], dtype=float)
    axis = np.asarray(feature["direccion_eje"], dtype=float)
    axis = axis / np.linalg.norm(axis)
    station = float(np.mean(feature["intervalo_axial_mm"]))
    return origin + axis * station, axis


def cylinder_sector(coords, triangles, feature, half_angle):
    origin = np.asarray(feature["origen_eje_mm"], dtype=float)
    axis = np.asarray(feature["direccion_eje"], dtype=float)
    axis = axis / np.linalg.norm(axis)
    seed = (
        np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    )
    tangent = np.cross(axis, seed)
    tangent /= np.linalg.norm(tangent)
    bitangent = np.cross(axis, tangent)
    low, high = feature["intervalo_axial_mm"]
    corners = coords[triangles[:, :3]]
    centroids = corners.mean(axis=1)
    relative = centroids - origin
    axial = relative @ axis
    radial = relative - axial[:, None] * axis
    angle = np.arctan2(radial @ bitangent, radial @ tangent)
    chosen = (
        cylinder_skin_mask(coords, triangles, feature)
        & (axial >= low - 0.3)
        & (axial <= high + 0.3)
        & (np.abs(angle) <= np.deg2rad(half_angle))
    )
    shape, deriv = tri6_basis(GAUSS_TRI)
    weights = {}
    for tri in triangles[chosen]:
        xyz = coords[tri]
        jac = np.einsum("gak,am->gkm", deriv, xyz)
        scale = np.linalg.norm(np.cross(jac[:, 0, :], jac[:, 1, :]), axis=1)
        if np.any(scale <= 0.0):
            continue
        nodal = shape.T @ (WEIGHT_TRI * scale)
        for local, node in enumerate(tri):
            weights[int(node)] = weights.get(int(node), 0.0) + float(nodal[local])
    return weights, int(np.count_nonzero(chosen)), tangent, bitangent, axis


def cylinder_skin_mask(coords, triangles, feature):
    """Cara cilíndrica por sus vértices y normal; excluye volumen y tapas."""
    origin = np.asarray(feature["origen_eje_mm"], dtype=float)
    axis = np.asarray(feature["direccion_eje"], dtype=float)
    axis /= np.linalg.norm(axis)
    corners = coords[triangles[:, :3]]
    relative = corners - origin
    axial = relative @ axis
    radial = relative - axial[..., None] * axis
    radius_error = np.max(
        np.abs(np.linalg.norm(radial, axis=2) - feature["radio_mm"]), axis=1
    )
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    projection = np.abs(normals @ axis) / np.maximum(lengths, 1e-30)
    low, high = feature["intervalo_axial_mm"]
    return (
        (radius_error < 0.02)
        & (projection < 0.1)
        & (axial.min(axis=1) >= low - 0.02)
        & (axial.max(axis=1) <= high + 0.02)
    )


def wrench_forces(coords, weights, force, moment, center):
    nodes = np.array(sorted(weights), dtype=int)
    raw = np.array([weights[int(node)] for node in nodes])
    raw = raw / raw.sum()
    forces = raw[:, None] * force
    moment_now = np.zeros(3)
    for node, nodal in zip(nodes, forces, strict=True):
        moment_now += np.cross(coords[node] - center, nodal)
    residual = moment - moment_now
    columns = 3 * len(nodes)
    system = np.zeros((6, columns))
    rhs = np.zeros(6)
    rhs[3:] = residual
    for index, node in enumerate(nodes):
        rx, ry, rz = coords[node] - center
        system[0:3, 3 * index : 3 * index + 3] = np.eye(3)
        system[3:6, 3 * index : 3 * index + 3] = np.array(
            [[0.0, -rz, ry], [rz, 0.0, -rx], [-ry, rx, 0.0]]
        )
    correction, _, _, _ = np.linalg.lstsq(system, rhs, rcond=None)
    forces = forces + correction.reshape(-1, 3)
    net = forces.sum(axis=0)
    mom = sum(
        (
            np.cross(coords[node] - center, nodal)
            for node, nodal in zip(nodes, forces, strict=True)
        ),
        start=np.zeros(3),
    )
    return {int(node): forces[index] for index, node in enumerate(nodes)}, {
        "error_fuerza_N": float(np.linalg.norm(net - force)),
        "error_momento_Nmm": float(np.linalg.norm(mom - moment)),
        "nodos": len(nodes),
    }


def bore_measure(coords, displacement, feature, triangles):
    origin = np.asarray(feature["origen_eje_mm"], dtype=float)
    axis = np.asarray(feature["direccion_eje"], dtype=float)
    axis = axis / np.linalg.norm(axis)
    relative = coords - origin
    axial = relative @ axis
    radial = relative - axial[:, None] * axis
    radius = np.linalg.norm(radial, axis=1)
    low, high = feature["intervalo_axial_mm"]
    skin = triangles[cylinder_skin_mask(coords, triangles, feature)]
    picked = np.unique(skin.ravel())
    picked = picked[(axial[picked] >= low - 0.02) & (axial[picked] <= high + 0.02)]
    if len(picked) < 4:
        return {"nodos": len(picked), "diametro_resuelto": False}
    radial_u = np.einsum(
        "ij,ij->i",
        displacement.reshape(-1, 3)[picked],
        radial[picked] / radius[picked, None],
    )
    seed = (
        np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    )
    tangent = np.cross(axis, seed)
    tangent /= np.linalg.norm(tangent)
    bitangent = np.cross(axis, tangent)
    direction = radial[picked] / radius[picked, None]
    angle = np.arctan2(direction @ bitangent, direction @ tangent)
    bins = []
    for center in np.linspace(-np.pi, np.pi, 8, endpoint=False):
        group = np.where(np.abs(np.angle(np.exp(1j * (angle - center)))) < np.pi / 8.0)[
            0
        ]
        if len(group):
            opposite = np.where(
                np.abs(np.angle(np.exp(1j * (angle - center - np.pi)))) < np.pi / 8.0
            )[0]
            if len(opposite):
                bins.append(float(radial_u[group].mean() + radial_u[opposite].mean()))
    return {
        "nodos": len(picked),
        "cobertura_angular_bins": len(bins),
        "diametro_resuelto": len(bins) >= 4,
        "delta_diametro_max_mm": None if not bins else float(np.max(np.abs(bins))),
        "delta_diametro_medio_mm": None if not bins else float(np.mean(bins)),
        "desplazamiento_medio_mm": displacement.reshape(-1, 3)[picked]
        .mean(axis=0)
        .tolist(),
    }


def islands(coords, elements, displacement, station, cad):
    parent = np.arange(len(elements))

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def unite(left, right):
        left, right = find(left), find(right)
        if left != right:
            parent[right] = left

    crossing = []
    for index, tet in enumerate(elements):
        span = coords[tet[:4], 0]
        if span.min() <= station <= span.max():
            crossing.append(index)
    local = {element: i for i, element in enumerate(crossing)}
    parent = np.arange(len(crossing))
    faces = {}
    for element in crossing:
        corners = elements[element, :4]
        for face in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)):
            key = tuple(sorted(int(v) for v in corners[list(face)]))
            if key in faces:
                unite(local[element], local[faces[key]])
            else:
                faces[key] = element
    groups = {}
    for element in crossing:
        groups.setdefault(find(local[element]), []).append(element)
    rows = []
    field = displacement.reshape(-1, 3)
    for members in groups.values():
        points, moves = [], []
        for element in members:
            corners = elements[element, :4]
            for first, second in EDGES:
                a, b = int(corners[first]), int(corners[second])
                xa, xb = coords[a, 0], coords[b, 0]
                if (xa - station) * (xb - station) < 0.0:
                    mix = (station - xa) / (xb - xa)
                    points.append((1.0 - mix) * coords[a] + mix * coords[b])
                    moves.append((1.0 - mix) * field[a] + mix * field[b])
        if len(points) < 3:
            continue
        points = np.asarray(points)
        moves = np.asarray(moves)
        rows.append(
            {
                "centro_yz_mm": [
                    float(points[:, 1].mean()),
                    float(points[:, 2].mean()),
                ],
                "desplazamiento_medio_mm": moves.mean(axis=0).tolist(),
                "cruces": len(points),
            }
        )
    for row in rows:
        center = np.asarray(row["centro_yz_mm"])
        nearest = min(
            cad["bucles"],
            key=lambda item: np.linalg.norm(item["centro_yz_mm"] - center),
        )
        row["distancia_a_bucle_cad_mm"] = float(
            np.linalg.norm(nearest["centro_yz_mm"] - center)
        )
        row["bucle_cad_yz_mm"] = nearest["centro_yz_mm"].tolist()
    return rows


def support_relative(delta, feature, supports, xyz, elements, station, cad, triangles):
    """Quita el movimiento rígido de los discos primarios al desplazamiento relativo."""
    points, moves = [], []
    field = delta.reshape(-1, 3)
    for name, disk in supports.items():
        if not name.startswith("primario"):
            continue
        nodes = np.array(sorted(disk["pesos"]))
        weight = np.array([disk["pesos"][int(node)] for node in nodes])
        points.append(np.average(xyz[nodes], axis=0, weights=weight))
        moves.append(np.average(field[nodes], axis=0, weights=weight))
    coef, fitted = rigid_fit(points, moves)
    rows = []
    for row in islands(xyz, elements, delta, station, cad):
        point = np.array([station, *row["centro_yz_mm"]])
        prediction = coef[:3] + np.cross(coef[3:], point)
        residual = np.asarray(row["desplazamiento_medio_mm"]) - prediction
        rows.append(
            {
                **row,
                "residual_respecto_apoyos_mm": residual.tolist(),
                "norma_residual_mm": float(np.linalg.norm(residual)),
            }
        )
    spread = None
    if len(rows) >= 2:
        norms = [item["norma_residual_mm"] for item in rows]
        spread = float(max(norms) - min(norms))
    return {
        "islas": rows,
        "variacion_entre_islas_mm": spread,
        "taladro": bore_measure(xyz, delta, feature, triangles),
        "ajuste_rigido_apoyos": {
            "traslacion_mm": coef[:3].tolist(),
            "rotacion_rad": coef[3:].tolist(),
            "error_ajuste_mm": float(
                np.max(np.linalg.norm(np.asarray(moves) - fitted, axis=1))
            ),
        },
    }


def rigid_fit(points, moves):
    points = np.asarray(points, dtype=float)
    moves = np.asarray(moves, dtype=float)
    system = np.zeros((3 * len(points), 6))
    for index, point in enumerate(points):
        system[3 * index : 3 * index + 3, 0:3] = np.eye(3)
        rx, ry, rz = point
        system[3 * index : 3 * index + 3, 3:6] = np.array(
            [[0.0, rz, -ry], [-rz, 0.0, rx], [ry, -rx, 0.0]]
        )
    coef, _, _, _ = np.linalg.lstsq(system, moves.reshape(-1), rcond=None)
    fitted = (system @ coef).reshape(-1, 3)
    return coef, fitted


def head_case(
    matrix,
    coords,
    elements,
    supports,
    applied,
    stiffness,
    stab_nodes,
    gaps=None,
):
    gaps = gaps or {}
    active = {name: set(disk["pesos"]) for name, disk in supports.items()}
    history = []
    solved = None
    report = None
    converged = False
    for _ in range(32):
        pen_rows, pen_cols, pen_data = [], [], []
        load = applied.copy()
        for name, disk in supports.items():
            weights = {node: disk["pesos"][node] for node in active[name]}
            add_rank_one(
                active[name],
                disk["normal"],
                weights,
                stiffness,
                pen_rows,
                pen_cols,
                pen_data,
            )
            gap = float(gaps.get(name, 0.0))
            if gap != 0.0:
                for node, weight in weights.items():
                    load[3 * node : 3 * node + 3] += (
                        stiffness * weight * gap * disk["normal"]
                    )
        for node in stab_nodes:
            for axis in range(3):
                pen_rows.append(3 * node + axis)
                pen_cols.append(3 * node + axis)
                pen_data.append(1.0)
        penalty = coo_matrix(
            (pen_data, (pen_rows, pen_cols)), shape=matrix.shape
        ).tocsr()
        solved, report = solve_spd(matrix + penalty, load)
        field = solved.reshape(-1, 3)
        changed = False
        tensions = []
        for name, disk in supports.items():
            closing = []
            gap = float(gaps.get(name, 0.0))
            for node in disk["pesos"]:
                approach = float(field[node] @ disk["normal"] - gap)
                closing.append(approach)
                if node in active[name] and approach < -1e-8:
                    active[name].remove(node)
                    changed = True
                elif node not in active[name] and approach > 1e-8:
                    active[name].add(node)
                    changed = True
            tensions.append(
                {
                    "disco": name,
                    "aproximacion_min_mm": float(min(closing)),
                    "activos": len(active[name]),
                }
            )
        history.append(tensions)
        if not changed:
            converged = True
            break
    if not converged:
        raise RuntimeError("Contacto unilateral sin convergencia en 32 iteraciones")
    field = solved.reshape(-1, 3)
    reactions = []
    force_sum = applied.reshape(-1, 3).sum(axis=0)
    spring_sum = np.zeros(3)
    for name, disk in supports.items():
        compression = 0.0
        gap = float(gaps.get(name, 0.0))
        for node in active[name]:
            approach = float(field[node] @ disk["normal"] - gap)
            compression += stiffness * disk["pesos"][node] * approach
        spring_sum -= compression * disk["normal"]
        reactions.append(
            {
                "disco": name,
                "compresion_N": compression,
                "nodos_activos": len(active[name]),
                "nodos_disco": len(disk["pesos"]),
                "separado": compression <= 0.0 and len(active[name]) == 0,
            }
        )
    stab = float(sum(np.linalg.norm(field[node]) for node in stab_nodes))
    balance = force_sum + spring_sum
    load_scale = max(float(np.linalg.norm(applied)), 1.0)
    if np.linalg.norm(balance) > 1e-4 * load_scale:
        raise RuntimeError(
            f"Equilibrio dominado por estabilización: {balance.tolist()} N"
        )
    return solved, {
        "solver": report,
        "reacciones": reactions,
        "suma_fuerzas_aplicadas_N": force_sum.tolist(),
        "suma_fuerzas_muelles_N": spring_sum.tolist(),
        "residuo_fuerzas_sin_estabilizacion_N": (force_sum + spring_sum).tolist(),
        "norma_u_nodos_estabilizacion_mm": stab,
        "iteraciones_contacto": history,
        "contacto_convergido": True,
    }


def evaluate_head(gmsh, spec, perm, tri_perm, elasticity, guide, box, cad):
    fusion = load_json(ROOT / spec["contactos"])
    setup = next(
        item for item in fusion["amarres_culata"] if item["montaje"] == spec["montaje"]
    )
    stiffness = float(spec["revision_apoyos"]["k_apoyo_N_por_mm"])
    documented = spec["caso_documentado"]
    flange = float(documented["bridas_coaxiales_nuevas_N"])
    hypothesis_force = float(spec["hipotesis_brida_1000N"]["bridas_coaxiales_nuevas_N"])
    geometry = load_json(ROOT / "data/fabricacion/rigidez-amarres.json")[
        "geometria_torsion"
    ]
    extra = geometry["apoyos_adicionales_culata"]["culata_entrega_801"]
    primary_flanges = geometry["bridas_primarias_culata"]["culata_entrega_801"]
    if len(extra) != 4 or not all(item["valido"] for item in extra):
        raise RuntimeError("La entrega no tiene cuatro discos adicionales válidos")
    if len(primary_flanges) != 3 or not all(item["valido"] for item in primary_flanges):
        raise RuntimeError("La entrega no tiene tres bridas primarias válidas")
    disks = []
    for index, contact in enumerate(setup["contactos"][:3]):
        disks.append((f"primario-{index}", contact, np.zeros(3), True))
    for index, contact in enumerate(extra):
        disks.append((f"primario-extra-{index}", contact, np.zeros(3), True))
    for index, contact in enumerate(setup["contactos"][3:6]):
        disks.append((f"tope-{index}", contact, np.zeros(3), True))
    for index, contact in enumerate(primary_flanges):
        normal = np.asarray(contact["normal_exterior"], dtype=float)
        disks.append(
            (
                f"brida-primaria-{index}",
                contact,
                -normal * float(documented["bridas_primarias_N"][index]),
                False,
            )
        )
    for index, contact in enumerate(extra):
        flange_face = contact["brida_coaxial"]
        if not contact.get("brida_coaxial_valida"):
            raise RuntimeError(f"Brida coaxial {index} no válida")
        normal = np.asarray(flange_face["normal_exterior"], dtype=float)
        disks.append((f"brida-extra-{index}", flange_face, -normal * flange, False))
    lateral_index = 0
    for clamp in setup["contrapuntos_apriete"]:
        kind = clamp["tipo"]
        if kind == "lateral":
            magnitude = float(documented["laterales_N"][lateral_index])
            lateral_index += 1
        elif kind == "axial":
            magnitude = float(documented["axial_N"])
        elif kind == "opuesto_primario":
            magnitude = float(documented["contrapunto_primario_N"])
        else:
            raise RuntimeError(f"Contrapunto no previsto: {kind}")
        normal = np.asarray(clamp["normal_exterior"], dtype=float)
        disks.append(
            (f"contrapunto-{kind}-{lateral_index}", clamp, -normal * magnitude, False)
        )
    feature_centers = [feature_point(guide)[0], feature_point(box)[0]]
    results = []
    for mesh_spec in spec["mallas"]:
        spec["opciones_mallado_activas"] = {
            "geometria_afin": spec.get("mallado", {}).get("geometria_afin", False),
            "divisiones_galeria": mesh_spec.get("divisiones_galeria", 4),
        }
        balls = [
            (
                np.asarray(contact["punto_mm"], dtype=float),
                12.0,
                mesh_spec["h_contacto_mm"],
            )
            for _, contact, _, _ in disks
        ]
        for center in feature_centers:
            balls.append((center, 18.0, mesh_spec["h_taladro_mm"]))
        path = MESH_DIR / f"culata-guias-{mesh_spec['nombre']}-o2.msh"
        try:
            xyz, elements, triangles, info = bounded_field_mesh(
                spec,
                (mesh_spec["h_mm"], mesh_spec["h_estacion_mm"]),
                balls,
                perm,
                tri_perm,
                path,
            )
        except (RuntimeError, ValueError, IndexError, OSError) as exc:
            results.append(
                {
                    "malla": mesh_spec["nombre"],
                    "error": str(exc),
                    "traza": traceback.format_exc(),
                }
            )
            continue
        if spec.get("solo_mallado"):
            results.append(
                {
                    "malla": mesh_spec["nombre"],
                    "nodos": len(xyz),
                    "tetraedros": len(elements),
                    **info,
                }
            )
            continue
        maximum_tets = spec.get("max_tetraedros", 90000)
        if len(elements) > maximum_tets:
            results.append(
                {
                    "malla": mesh_spec["nombre"],
                    "error": f"Malla por encima de {maximum_tets} tetraedros; no se ensambla.",
                    "tetraedros": len(elements),
                    "nodos": len(xyz),
                }
            )
            continue
        print(
            f"Ensamblando {mesh_spec['nombre']}: {len(xyz)} nodos, {len(elements)} tets",
            flush=True,
        )
        matrix, volumes = assemble(xyz, elements, elasticity)
        prepared = []
        applied = np.zeros(len(xyz) * 3)
        applied_hypothesis = np.zeros(len(xyz) * 3)
        coverage = []
        for name, contact, force, spring in disks:
            weights, area, count = surface_patch(
                xyz,
                triangles,
                np.asarray(contact["punto_mm"], dtype=float),
                np.asarray(contact["normal_exterior"], dtype=float),
                6.0,
            )
            nominal = float(np.pi * 6.0**2)
            raw = float(sum(weights.values()))
            positive = {node: value for node, value in weights.items() if value > 0.0}
            positive_sum = float(sum(positive.values()))
            valid = (
                count >= 3
                and raw > 1e-8
                and area / nominal > 0.4
                and positive_sum > 0.0
            )
            if not valid:
                coverage.append(
                    {
                        "disco": name,
                        "triangulos": count,
                        "area_mm2": area,
                        "valido": False,
                    }
                )
                continue
            for node, weight in weights.items():
                share = (weight / raw) * force
                applied[3 * node : 3 * node + 3] += share
                if name.startswith("brida-extra"):
                    applied_hypothesis[3 * node : 3 * node + 3] += (
                        share * hypothesis_force / flange
                    )
                else:
                    applied_hypothesis[3 * node : 3 * node + 3] += share
            if spring:
                prepared.append(
                    {
                        "nombre": name,
                        "normal": np.asarray(contact["normal_exterior"], dtype=float),
                        "punto": np.asarray(contact["punto_mm"], dtype=float),
                        "pesos": {
                            node: value / positive_sum
                            for node, value in positive.items()
                        },
                    }
                )
            coverage.append(
                {
                    "disco": name,
                    "triangulos": count,
                    "area_mm2": area,
                    "area_nominal_mm2": nominal,
                    "fraccion_area": area / nominal,
                    "valido": count >= 3 and area / nominal > 0.4,
                    "muelle": spring,
                    "fuerza_N": force.tolist(),
                }
            )
        if not coverage or not all(item["valido"] for item in coverage):
            results.append(
                {
                    "malla": mesh_spec["nombre"],
                    "nodos": len(xyz),
                    "tetraedros": len(elements),
                    "archivo": info["malla"],
                    "error": "Algún disco de 12 mm cubre menos del 40 % del área nominal o no tiene tres triángulos.",
                    "discos": coverage,
                }
            )
            continue
        supports = {disk["nombre"]: disk for disk in prepared}
        occupied = {node for disk in prepared for node in disk["pesos"]}
        candidates = [i for i in range(len(xyz)) if i not in occupied]
        order = np.argsort(xyz[candidates, 0])
        stab = [
            int(candidates[order[0]]),
            int(candidates[order[len(order) // 2]]),
            int(candidates[order[-1]]),
        ]
        cases = {}
        preload_u, preload_report = head_case(
            matrix, xyz, elements, supports, applied, stiffness, stab
        )
        cases["precarga"] = preload_report
        hypothesis_u, hypothesis_report = head_case(
            matrix, xyz, elements, supports, applied_hypothesis, stiffness, stab
        )
        cases["hipotesis_brida_1000N"] = hypothesis_report
        cases["u_hipotesis"] = hypothesis_u
        guide_load = None
        guide_load_hypothesis = None
        labels = ("guia", "caja")
        for label, feature in zip(labels, (guide, box), strict=False):
            weights, count, tangent, bitangent, axis = cylinder_sector(
                xyz, triangles, feature, 45.0
            )
            if sum(weights.values()) <= 0.0:
                weights, count, tangent, bitangent, axis = cylinder_sector(
                    xyz, triangles, feature, 80.0
                )
            center, _ = feature_point(feature)
            force = 600.0 * tangent + 1000.0 * bitangent
            moment = 50000.0 * axis
            if not weights:
                cases[label] = {"error": "Sin nodos de sector", "triangulos": count}
                continue
            nodal, wrench = wrench_forces(xyz, weights, force, moment, center)
            extra = applied.copy()
            for node, value in nodal.items():
                extra[3 * node : 3 * node + 3] += value
            hypothesis_extra = applied_hypothesis.copy()
            for node, value in nodal.items():
                hypothesis_extra[3 * node : 3 * node + 3] += value
            if label == "guia":
                guide_load = extra
                guide_load_hypothesis = hypothesis_extra
            combined_u, combined = head_case(
                matrix, xyz, elements, supports, extra, stiffness, stab
            )
            combined["llave"] = wrench
            combined["triangulos_sector"] = count
            combined["fuerza_resultante_N"] = force.tolist()
            combined["momento_Nmm"] = moment.tolist()
            cases[label] = {"informe": combined, "u": combined_u}
            hypothesis_u_cut, hypothesis_cut = head_case(
                matrix, xyz, elements, supports, hypothesis_extra, stiffness, stab
            )
            hypothesis_cut["llave"] = wrench
            hypothesis_cut["triangulos_sector"] = count
            hypothesis_cut["fuerza_resultante_N"] = force.tolist()
            hypothesis_cut["momento_Nmm"] = moment.tolist()
            cases[f"hipotesis_{label}"] = {
                "informe": hypothesis_cut,
                "u": hypothesis_u_cut,
            }
        if guide_load is not None:
            gaps = {
                name: (0.002 if index % 2 == 0 else -0.002)
                for index, name in enumerate(
                    name for name in supports if name.startswith("primario")
                )
            }
            gap_u, gap_report = head_case(
                matrix,
                xyz,
                elements,
                supports,
                guide_load,
                stiffness,
                stab,
                gaps,
            )
            cases["guia_ajuste_2um"] = {
                "informe": gap_report,
                "u": gap_u,
                "holguras_mm": gaps,
            }
            gap_h_u, gap_h_report = head_case(
                matrix,
                xyz,
                elements,
                supports,
                guide_load_hypothesis,
                stiffness,
                stab,
                gaps,
            )
            cases["hipotesis_guia_ajuste_2um"] = {
                "informe": gap_h_report,
                "u": gap_h_u,
                "holguras_mm": gaps,
            }
        summary = {
            "malla": mesh_spec,
            "nodos": len(xyz),
            "tetraedros": len(elements),
            "volumen_fem_mm3": float(volumes.sum()),
            "volumen_occ_mm3": info["volumen_occ_mm3"],
            "error_volumen": float(
                abs(volumes.sum() - info["volumen_occ_mm3"]) / info["volumen_occ_mm3"]
            ),
            "tets_reorientados": info["tets_reorientados"],
            "archivo": info["malla"],
            "calidad_malla": info["calidad"],
            "galerias": info["galerias"],
            "geometria_afin": info["geometria_afin"],
            "discos": coverage,
            "k_apoyo_N_por_mm": stiffness,
            "k_serie_util_N_por_mm": series_stiffness(spec),
            "precarga": {key: value for key, value in cases["precarga"].items()},
        }
        metrics = {}
        for label in ("guia", "caja"):
            if label not in cases or "u" not in cases[label]:
                metrics[label] = cases.get(label)
                continue
            delta = cases[label]["u"] - preload_u
            feature = guide if label == "guia" else box
            metrics[label] = {
                "contacto": cases[label]["informe"],
                **support_relative(
                    delta,
                    feature,
                    supports,
                    xyz,
                    elements,
                    spec["estacion_islas_mm"],
                    cad,
                    triangles,
                ),
            }
        summary["estacion_cad"] = {
            key: value for key, value in cad.items() if key != "bucles"
        }
        summary["estacion_cad"]["centros_yz_mm"] = [
            item["centro_yz_mm"].tolist() for item in cad["bucles"]
        ]
        summary["casos"] = metrics
        datum = []
        primary_names = [name for name in supports if name.startswith("primario")]
        for name in primary_names:
            nodes = np.array(sorted(supports[name]["pesos"]))
            weight = np.array([supports[name]["pesos"][int(node)] for node in nodes])
            move = np.average(preload_u.reshape(-1, 3)[nodes], axis=0, weights=weight)
            datum.append(
                {
                    "disco": name,
                    "u_precarga_mm": move.tolist(),
                    "u_normal_mm": float(move @ supports[name]["normal"]),
                }
            )
        summary["hundimiento_apoyos_precarga"] = datum
        face_points, face_moves = [], []
        for name in primary_names:
            nodes = np.array(sorted(supports[name]["pesos"]))
            weight = np.array([supports[name]["pesos"][int(node)] for node in nodes])
            face_points.append(np.average(xyz[nodes], axis=0, weights=weight))
            face_moves.append(
                np.average(preload_u.reshape(-1, 3)[nodes], axis=0, weights=weight)
            )
        face_coef, _ = rigid_fit(face_points, face_moves)
        centers = np.asarray(face_points)
        on_face = np.where(np.abs(xyz[:, 2] - centers[0, 2]) < 0.5)[0]
        kept = [
            int(node)
            for node in on_face
            if np.linalg.norm(xyz[node] - centers, axis=1).min() > 8.0
        ]
        residuals = []
        preload_field = preload_u.reshape(-1, 3)
        for node in kept:
            prediction = face_coef[:3] + np.cross(face_coef[3:], xyz[node])
            residuals.append(float(preload_field[node, 2] - prediction[2]))
        summary["forma_cara_primaria_precarga"] = {
            "nodos_fuera_de_discos": len(residuals),
            "pv_uz_respecto_discos_mm": None
            if not residuals
            else float(max(residuals) - min(residuals)),
            "nota": "Cara del plano primario, fuera de 8 mm de cada disco, tras quitar el movimiento rígido de los siete apoyos. Caso documentado de 2500 N. No es la planitud de otra cara ni una cota de micras.",
        }
        hypothesis_field = cases["u_hipotesis"].reshape(-1, 3)
        hypothesis_moves = []
        for name in primary_names:
            nodes = np.array(sorted(supports[name]["pesos"]))
            weight = np.array([supports[name]["pesos"][int(node)] for node in nodes])
            hypothesis_moves.append(
                np.average(hypothesis_field[nodes], axis=0, weights=weight)
            )
        hypothesis_coef, _ = rigid_fit(face_points, hypothesis_moves)
        hypothesis_residuals = []
        for node in kept:
            prediction = hypothesis_coef[:3] + np.cross(hypothesis_coef[3:], xyz[node])
            hypothesis_residuals.append(
                float(hypothesis_field[node, 2] - prediction[2])
            )
        summary["hipotesis_brida_1000N"] = {
            "id": spec["hipotesis_brida_1000N"]["id"],
            "nota": spec["hipotesis_brida_1000N"]["nota"],
            "precarga": {
                key: value
                for key, value in cases["hipotesis_brida_1000N"].items()
                if key != "iteraciones_contacto"
            },
            "pv_uz_respecto_discos_mm": None
            if not hypothesis_residuals
            else float(max(hypothesis_residuals) - min(hypothesis_residuals)),
        }
        cortes = {}
        for label in ("guia", "caja"):
            key = f"hipotesis_{label}"
            if key not in cases or "u" not in cases[key]:
                continue
            feature = guide if label == "guia" else box
            informe = {
                item_key: value
                for item_key, value in cases[key]["informe"].items()
                if item_key != "iteraciones_contacto"
            }
            cortes[label] = {
                "contacto": informe,
                **support_relative(
                    cases[key]["u"] - cases["u_hipotesis"],
                    feature,
                    supports,
                    xyz,
                    elements,
                    spec["estacion_islas_mm"],
                    cad,
                    triangles,
                ),
            }
        summary["hipotesis_brida_1000N"]["cortes"] = cortes
        if "guia_ajuste_2um" in cases:
            nominal = {
                row["disco"]: row["compresion_N"]
                for row in cases["guia"]["informe"]["reacciones"]
            }
            shifted = {
                row["disco"]: row["compresion_N"]
                for row in cases["guia_ajuste_2um"]["informe"]["reacciones"]
            }
            summary["sensibilidad_2um"] = {
                "holguras_mm": cases["guia_ajuste_2um"]["holguras_mm"],
                "delta_compresion_N": {
                    name: shifted[name] - nominal[name] for name in nominal
                },
                "reacciones_N": shifted,
            }
        if "hipotesis_guia_ajuste_2um" in cases and "hipotesis_guia" in cases:
            nominal_h = {
                row["disco"]: row["compresion_N"]
                for row in cases["hipotesis_guia"]["informe"]["reacciones"]
            }
            shifted_h = {
                row["disco"]: row["compresion_N"]
                for row in cases["hipotesis_guia_ajuste_2um"]["informe"]["reacciones"]
            }
            summary["hipotesis_brida_1000N"]["sensibilidad_2um"] = {
                "holguras_mm": cases["hipotesis_guia_ajuste_2um"]["holguras_mm"],
                "delta_compresion_N": {
                    name: shifted_h[name] - nominal_h[name] for name in nominal_h
                },
                "reacciones_N": shifted_h,
            }
        fields = {
            f"u_{label}_mm": cases[label]["u"].reshape(-1, 3)
            for label in (
                "guia",
                "caja",
                "guia_ajuste_2um",
                "hipotesis_guia",
                "hipotesis_caja",
                "hipotesis_guia_ajuste_2um",
            )
            if label in cases and "u" in cases[label]
        }
        fields["u_hipotesis_precarga_mm"] = cases["u_hipotesis"].reshape(-1, 3)
        np.savez_compressed(
            path.with_suffix(".npz"),
            coordenadas_mm=xyz,
            tetraedros=elements,
            u_precarga_mm=preload_field,
            **fields,
        )
        results.append(summary)
        del matrix
    return results


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument("--solo-analitica", action="store_true")
    parser.add_argument("--malla-worker")
    parser.add_argument("--solo-mallado", action="store_true")
    args = parser.parse_args()
    if args.malla_worker:
        mesh_worker(args.malla_worker)
        return
    if args.solo_mallado:
        OUT = ROOT / "results/definicion-piezas/mallado-culata.json"
    spec = load_json(DATA)
    spec["solo_mallado"] = args.solo_mallado
    study = load_json(ROOT / spec["estudio"])
    assert_inputs(spec, study)
    if not args.solo_mallado:
        configure_direct_solver(spec)
    elasticity = isotropic(spec["material"]["E_MPa"], spec["material"]["nu"])
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 2)
    gmsh.option.setNumber("General.Terminal", 1)
    try:
        version = gmsh.option.getString("General.Version")
        perm, tri_perm = gmsh_orders(gmsh)
        analytical_report = (
            None if args.solo_mallado else analytical(gmsh, perm, tri_perm, elasticity)
        )
        output = {
            "fecha_utc": datetime.now(UTC).isoformat(),
            "estado": "mallado_en_curso"
            if args.solo_mallado
            else "analitica_comprobada",
            "gmsh": version,
            "scipy": SCIPY_VERSION,
            "solver_directo": DIRECT_RUNTIME,
            "orden_nodos_tet_gmsh": perm,
            "orden_nodos_tri_gmsh": tri_perm,
            "huellas": {
                "script": sha256(Path(__file__)),
                "datos": sha256(DATA),
                "step": sha256(ROOT / spec["solido"]),
                "estudio": sha256(ROOT / spec["estudio"]),
            },
            "huellas_sha256": {
                "scripts/calcular_elasticidad_solida.py": sha256(Path(__file__)),
                "data/fabricacion/elasticidad-solida.json": sha256(DATA),
                spec["solido"].replace("\\", "/"): sha256(ROOT / spec["solido"]),
                spec["estudio"]: sha256(ROOT / spec["estudio"]),
            },
            "k_serie_N_por_mm": series_stiffness(spec),
            "cuotas": quotas(spec, study),
            "analitica": analytical_report,
            "lectura": "El bloque y la deformación lineal comprueban el elemento. La viga cuantifica el error de flexión de esta malla. Esas cifras no se trasladan a la culata.",
        }
        source_file = spec.get("mallado", {}).get("fuente", {}).get("archivo")
        if source_file:
            output["huellas_sha256"][source_file] = sha256(ROOT / source_file)
        ansys_reports = []
        for name in ("gruesa", "fina"):
            mesh_report = MESH_DIR / f"culata-ansys-{name}.json.gz"
            if not mesh_report.exists():
                continue
            with gzip.open(mesh_report, "rt", encoding="utf-8") as handle:
                native = json.load(handle)
            if native["sha256_step"] != output["huellas"]["step"]:
                raise RuntimeError("La prueba de ANSYS usa otro STEP; no se incorpora")
            if native.get("sha256_script") != sha256(
                ROOT / "scripts/mallar_culata_ansys.py"
            ):
                native["vigencia_script"] = "cambiado; ensayo histórico, no regenerado"
            else:
                native["vigencia_script"] = "coincide"
            ansys_reports.append(
                {
                    key: value
                    for key, value in native.items()
                    if key not in {"nodos", "tet10", "tri6"}
                }
            )
            output["huellas_sha256"][mesh_report.relative_to(ROOT).as_posix()] = sha256(
                mesh_report
            )
        if ansys_reports:
            output["mallado_ansys"] = ansys_reports
            script_native = "scripts/mallar_culata_ansys.py"
            output["huellas_sha256"][script_native] = sha256(ROOT / script_native)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(
            json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if not args.solo_analitica:
            geometry = load_json(ROOT / "data/fabricacion/rigidez-amarres.json")[
                "geometria_torsion"
            ]
            output["huellas"]["rigidez_leida"] = sha256(
                ROOT / "data/fabricacion/rigidez-amarres.json"
            )
            output["huellas_sha256"]["data/fabricacion/rigidez-amarres.json"] = output[
                "huellas"
            ]["rigidez_leida"]
            guide, box, short = choose_features(
                geometry["anillos_material_culata"], spec["estacion_islas_mm"]
            )
            output["taladros"] = {
                "guia_cara": guide["cara_indice_0"],
                "guia_origen_mm": guide["origen_eje_mm"],
                "guia_eje": guide["direccion_eje"],
                "guia_intervalo_mm": guide["intervalo_axial_mm"],
                "caja_cara": box["cara_indice_0"],
                "caja_origen_mm": box["origen_eje_mm"],
                "caja_intervalo_mm": box["intervalo_axial_mm"],
                "cara_17_5_no_usada_como_diametro": [
                    item["cara_indice_0"] for item in short
                ],
                "nota": "Las láminas solo identifican la cara. Un ligamento comprobado en una lámina no es el espesor de la pared.",
            }
            output["culata"] = evaluate_head(
                gmsh,
                spec,
                perm,
                tri_perm,
                elasticity,
                guide,
                box,
                exterior_contours(geometry, spec["estacion_islas_mm"]),
            )
            failed = [row for row in output["culata"] if "error" in row]
            output["estado"] = (
                "malla_fallida"
                if failed
                else ("mallas_generadas" if args.solo_mallado else "culata_calculada")
            )
            documented = spec["caso_documentado"]
            if failed:
                output["lectura"] = (
                    "Las mallas no permiten resolver los casos; sus errores se conservan en culata. "
                    "No hay deformación 3D de la culata. El contraste del elemento no se traslada a la pieza. "
                    "El caso que debía cargarse, y no se ha resuelto, es UTIL-CUL-02: "
                    f"{documented['bridas_primarias_N'][0]:.0f} N en cada brida primaria, "
                    f"{documented['contrapunto_primario_N']:.0f} N en el contrapunto primario y "
                    f"{documented['bridas_coaxiales_nuevas_N']:.0f} N en cada brida coaxial nueva. "
                    "La hipótesis de 1000 N no se ha resuelto sobre el sólido."
                )
            else:
                output["lectura"] = (
                    "Caso documentado UTIL-CUL-02: "
                    f"{documented['bridas_primarias_N'][0]:.0f} N en cada brida primaria, "
                    f"{documented['contrapunto_primario_N']:.0f} N en el contrapunto primario, "
                    f"{documented['bridas_coaxiales_nuevas_N']:.0f} N en cada brida coaxial nueva, "
                    f"{documented['laterales_N'][0]:.0f} N laterales y {documented['axial_N']:.0f} N axial. "
                    "La hipótesis brida-coaxial-1000N solo cambia esas cuatro bridas nuevas y se guarda aparte. "
                    "El muelle de 0.6 MN/mm es el útil detrás del disco real. "
                    "Las reacciones son las del contacto unilateral. "
                    "La forma de la cara primaria es el uz residual tras quitar el movimiento rígido de los siete discos. "
                    "Islas y diámetro restan la precarga al corte simultáneo y ese movimiento rígido. "
                    "Una malla de milímetros no justifica micras locales si las dos mallas difieren más que la cuota, "
                    "si el taladro no cubre cuatro sectores o si no aparecen seis islas."
                )
            if args.solo_mallado:
                output["lectura"] = (
                    "Sonda de mallado, sin contraste analítico ni casos de carga. "
                    "No hay deformación ni reacciones 3D. "
                    "Cada malla se acepta solo tras comprobar las galerías y los jacobianos; "
                    "sus errores se conservan en culata."
                )
            if not failed and len(output["culata"]) == 2:
                forms = [
                    row.get("forma_cara_primaria_precarga", {}).get(
                        "pv_uz_respecto_discos_mm"
                    )
                    for row in output["culata"]
                ]
                if all(value is not None for value in forms):
                    output["diferencia_mallas_forma_precarga_mm"] = abs(
                        forms[0] - forms[1]
                    )
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(
            json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            json.dumps(
                {"archivo": str(OUT), "estado": output["estado"]}, ensure_ascii=False
            ),
            flush=True,
        )
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        if "--malla-worker" in sys.argv:
            sys.exit(1)
        partial = {
            "fecha_utc": datetime.now(UTC).isoformat(),
            "estado": "error",
            "traza": traceback.format_exc(),
        }
        if OUT.exists():
            try:
                current = load_json(OUT)
                current["error_posterior"] = partial
                OUT.write_text(
                    json.dumps(current, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            except json.JSONDecodeError:
                OUT.write_text(
                    json.dumps(partial, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
        else:
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(
                json.dumps(partial, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        sys.exit(1)
