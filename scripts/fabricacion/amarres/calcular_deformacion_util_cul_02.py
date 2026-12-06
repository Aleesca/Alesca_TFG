"""Prepara y resuelve la precarga de UTIL-CUL-02 con las mallas exportadas.

El sólido y los discos son los documentados. Los resortes externos excluyen
la indentación del aluminio, ya representado en el sólido. No rigidiza los
discos: acopla exclusivamente su desplazamiento normal medio por área.
"""

import argparse
import ctypes
import gzip
import json
import math
import os
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite
from mecanica_conjunto_amarres import fixture_compliance

ROOT = Path(__file__).resolve().parents[3]
EXPORT = ROOT / "data/definicion-piezas/resultados/mallas/export-calculix"
OUT = ROOT / "data/definicion-piezas/resultados/deformacion-util-cul-02"
# C3D10: cuatro caras con tres esquinas y los tres medios correspondientes.
FACES = ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7), (1, 2, 3, 5, 9, 8), (0, 2, 3, 6, 9, 7))
SUBTRI = ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))


def load(path):
    """Abre un registro de entrada del caso de deformación."""
    return _datos_sqlite.load(path)


def save(path, value):
    """Publica un resultado del caso y prepara su directorio si procede."""
    path.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        path, value, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )


def sha(path):
    """Recupera la huella SHA-256 de una dependencia del cálculo."""
    return _datos_sqlite.digest(path)


def read_mesh(name):
    """Lee nodos y tetraedros cuadráticos y valida sus referencias."""
    with gzip.open(EXPORT / f"{name}-nodos.csv.gz", "rt") as stream:
        nodes = np.loadtxt(stream, delimiter=",", skiprows=1)
    ids = nodes[:, 0].astype(np.int64)
    assert len(np.unique(ids)) == len(ids)
    xyz = np.full((int(ids.max()) + 1, 3), np.nan)
    xyz[ids] = nodes[:, 1:]
    with gzip.open(EXPORT / f"{name}-tet10.csv.gz", "rt") as stream:
        elements = np.loadtxt(stream, dtype=np.int64, delimiter=",", skiprows=1)
    assert elements.shape[1] == 11 and np.isfinite(xyz[elements[:, 1:]]).all()
    return ids, xyz, elements


def clip_polygon(polygon, normal, limit):
    """Intersección convexa n·x <= límite; conserva coordenadas del polígono."""
    if len(polygon) == 0:
        return polygon
    result = []
    previous = polygon[-1]
    old = float(normal @ previous - limit)
    for point in polygon:
        new = float(normal @ point - limit)
        if (new <= 0) != (old <= 0):
            result.append(previous + old / (old - new) * (point - previous))
        if new <= 0:
            result.append(point)
        previous, old = point, new
    return np.asarray(result)


def disk_triangle_weights(triangle, radius, sides=180):
    """Integral P1 sobre triángulo recortado por un disco poligonal inscrito."""
    polygon = triangle.copy()
    angles = (np.arange(sides) + 0.5) * 2 * np.pi / sides
    for angle in angles:
        polygon = clip_polygon(
            polygon,
            np.array([np.cos(angle), np.sin(angle)]),
            radius * np.cos(np.pi / sides),
        )
        if len(polygon) < 3:
            return np.zeros(3)
    a = polygon[0]
    matrix = np.vstack((triangle.T, np.ones(3)))
    result = np.zeros(3)
    for index in range(1, len(polygon) - 1):
        b, c = polygon[index : index + 2]
        area = abs(float(np.linalg.det(np.stack((b - a, c - a))))) / 2
        center = (a + b + c) / 3
        result += area * np.linalg.solve(matrix, np.r_[center, 1.0])
    return result


def disk_tri6_weights(triangle, radius, sides=180):
    """Integral de funciones T6 afines sobre el disco poligonal recortado."""
    polygon = triangle.copy()
    for angle in (np.arange(sides) + 0.5) * 2 * np.pi / sides:
        polygon = clip_polygon(
            polygon,
            np.array([np.cos(angle), np.sin(angle)]),
            radius * np.cos(np.pi / sides),
        )
        if len(polygon) < 3:
            return np.zeros(6)
    inverse = np.linalg.inv(np.vstack((triangle.T, np.ones(3))))
    quadrature = np.array(
        [[2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]]
    )
    result = np.zeros(6)
    for index in range(1, len(polygon) - 1):
        vertices = polygon[[0, index, index + 1]]
        a, b, c = vertices
        area = abs(float(np.linalg.det(np.stack((b - a, c - a))))) / 2
        points = quadrature @ vertices
        bary = np.column_stack((points, np.ones(3))) @ inverse.T
        shape = np.column_stack(
            (
                bary * (2 * bary - 1),
                4 * bary[:, 0] * bary[:, 1],
                4 * bary[:, 1] * bary[:, 2],
                4 * bary[:, 0] * bary[:, 2],
            )
        )
        result += area * shape.mean(axis=0)
    return result


def pad_weights(xyz, elements, point, normal, radius=6.0):
    """Caras planas afines Tet10; integral de las funciones cuadráticas T6."""
    point, normal = np.asarray(point), np.asarray(normal)
    axis = int(np.argmax(np.abs(normal)))
    plane = [i for i in range(3) if i != axis]
    weights = defaultdict(float)
    corners = elements[:, 1:5]
    eligible = np.sum(np.abs(xyz[corners, axis] - point[axis]) < 1e-5, axis=1) >= 3
    local = elements[eligible, 1:]
    for slots in FACES:
        face_ids = local[:, slots]
        coords = xyz[face_ids]
        mask = np.all(np.abs(coords[:, :, axis] - point[axis]) < 1e-5, axis=1)
        # No descarta triángulos que cruzan el disco con sus vértices fuera.
        mask &= np.all(
            np.min(coords[:, :, plane], axis=1) <= point[plane] + radius, axis=1
        )
        mask &= np.all(
            np.max(coords[:, :, plane], axis=1) >= point[plane] - radius, axis=1
        )
        for face in face_ids[mask]:
            xy = xyz[face][:, plane] - point[plane]
            middle = (xy[[0, 1, 0]] + xy[[1, 2, 2]]) / 2
            assert np.max(np.linalg.norm(xy[3:] - middle, axis=1)) < 1e-6, (
                "Cara plana no afin",
                face,
            )
            values = disk_tri6_weights(xy[:3], radius)
            for node, value in zip(face, values, strict=True):
                weights[int(node)] += float(value)
    area = sum(weights.values())
    assert abs(area / (math.pi * radius**2) - 1) < 0.002, (point, area)
    ids = np.asarray(
        sorted(node for node, value in weights.items() if abs(value) > 1e-12)
    )
    values = np.array([weights[int(node)] for node in ids])
    values /= values.sum()
    centroid = values @ xyz[ids]
    assert np.linalg.norm(centroid - point) < 0.001, (point, centroid)
    mean_r2 = float(values @ np.sum((xyz[ids][:, plane] - point[plane]) ** 2, axis=1))
    exact_r2 = radius**2 * (2 + np.cos(2 * np.pi / 180)) / 6
    assert abs(mean_r2 - exact_r2) < 1e-6, (
        "Integral cuadratica del disco",
        point,
        mean_r2,
    )
    return {
        "node_ids": ids.tolist(),
        "pesos": values.tolist(),
        "area_integrada_mm2": area,
        "centro_integrado_mm": centroid.tolist(),
        "media_r2_mm2": mean_r2,
    }


def documented_pads(definition, sampling):
    """Reconstruye la lista de apoyos y aprietes desde el muestreo registrado."""
    setup = next(
        s for s in sampling["contactos"] if s["montaje"] == "CUL guias y cajas"
    )
    pads = [
        {"grupo": e["grupo"], **e["definicion_original"]} for e in setup["contactos"]
    ]
    geometry = definition["geometria_torsion"]
    pads += [
        {"grupo": "brida_primaria", **s}
        for s in geometry["bridas_primarias_culata"]["culata_entrega_801"]
    ]
    for pad in geometry["apoyos_adicionales_culata"]["culata_entrega_801"]:
        pads += [
            {"grupo": "apoyo_adicional", **pad},
            {"grupo": "brida_coaxial_adicional", **pad["brida_coaxial"]},
        ]
    for index, pad in enumerate(pads):
        pad["id"] = f"P{index:02d}"
    return pads


def write_geometry(path, node_ids, xyz, elements):
    """Escribe los nodos y elementos C3D10 de la malla en formato CalculiX."""
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write("*NODE,NSET=SOLIDO\n")
        for ids in np.array_split(node_ids, max(1, len(node_ids) // 10000)):
            np.savetxt(
                stream,
                np.column_stack((ids, xyz[ids])),
                fmt=("%d", "%.12e", "%.12e", "%.12e"),
                delimiter=",",
            )
        stream.write("*ELEMENT,TYPE=C3D10,ELSET=CULATA\n")
        np.savetxt(stream, elements, fmt="%d", delimiter=",")


def write_preload(path, geometry, xyz, elements, pads, study, definition):
    """Prepara el modelo de precarga y devuelve su inventario de cargas."""
    steel, part = [study["materiales_hipotesis"][k] for k in ("acero", "aluminio")]
    maximum_node, maximum_element = len(xyz) - 1, int(elements[:, 0].max())
    coupling = []
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write(
            f"*HEADING\nUTIL-CUL-02 precarga, N mm MPa, sin corte\n*INCLUDE,INPUT={geometry.name}\n"
        )
        stream.write(
            "*MATERIAL,NAME=AL_HIPOTESIS\n*ELASTIC\n"
            f"{part['E_MPa']:.12e},{part['nu']:.12e}\n"
            "*SOLID SECTION,ELSET=CULATA,MATERIAL=AL_HIPOTESIS\n"
        )
        for index, pad in enumerate(pads):
            if pad["grupo"] not in ("contactos", "apoyo_adicional"):
                continue
            dof = int(np.argmax(np.abs(pad["normal_exterior"]))) + 1
            spring = fixture_compliance(
                "culata",
                True,
                steel,
                part,
                6,
                np.asarray(pad["normal_exterior"]),
                definition,
            )
            c_al = (1 - part["nu"] ** 2) / (12 * part["E_MPa"])
            compliance = 1 / spring["k_N_mm"] - c_al
            assert compliance > 0
            k_external = 1 / compliance
            ref, element = maximum_node + index + 1, maximum_element + index + 1
            stream.write(
                f"*NODE\n{ref}," + ",".join(f"{v:.12e}" for v in pad["punto_mm"]) + "\n"
            )
            stream.write(
                f"*ELEMENT,TYPE=SPRING1,ELSET={pad['id']}\n{element},{ref}\n*SPRING,ELSET={pad['id']}\n{dof}\n{k_external:.12e}\n"
            )
            # Solo se fijan los dos DOF auxiliares sin rigidez del nodo SPRING1.
            stream.write("*BOUNDARY\n")
            for auxiliary in (1, 2, 3):
                if auxiliary != dof:
                    stream.write(f"{ref},{auxiliary},{auxiliary},0.\n")
            terms = [(ref, dof, 1.0)] + [
                (node, dof, -w)
                for node, w in zip(pad["node_ids"], pad["pesos"], strict=True)
            ]
            stream.write(f"*EQUATION\n{len(terms)}\n")
            for start in range(0, len(terms), 4):
                stream.write(
                    ",".join(
                        f"{n},{d},{w:.12e}" for n, d, w in terms[start : start + 4]
                    )
                    + "\n"
                )
            coupling.append(
                {
                    "id": pad["id"],
                    "k_externo_N_mm": k_external,
                    "compliance_al_retirada_mm_N": c_al,
                    "referencia": ref,
                }
            )
        stream.write("*STEP\n*STATIC,SOLVER=ITERATIVE SCALING\n*CLOAD\n")
        forces = np.zeros(3)
        moment = np.zeros(3)
        primary_index = 0
        for pad in pads:
            group = pad["grupo"]
            if group in ("contactos", "apoyo_adicional"):
                continue
            force = definition["construccion"]["revision_culata"]["apoyos_adicionales"][
                "precarga_brida_coaxial_N"
            ]
            if group == "brida_primaria":
                force = study["culata_util"]["bridas_N"][primary_index]
                primary_index += 1
            if group == "contrapuntos_apriete":
                force = {
                    "lateral": study["culata_util"]["apriete_lateral_axial_N"][0],
                    "axial": study["culata_util"]["apriete_lateral_axial_N"][2],
                    "opuesto_primario": definition["construccion"]["revision_culata"][
                        "precarga_contrapunto_primario_N"
                    ],
                }[pad["tipo"]]
            vector = -force * np.asarray(pad["normal_exterior"])
            forces += vector
            moment += np.cross(pad["punto_mm"], vector)
            for node, weight in zip(pad["node_ids"], pad["pesos"], strict=True):
                for axis, value in enumerate(vector * weight, 1):
                    if abs(value) > 1e-12:
                        stream.write(f"{node},{axis},{value:.12e}\n")
        stream.write(
            "*NODE PRINT,NSET=SOLIDO,GLOBAL=YES\nU\n*NODE FILE\nU\n*END STEP\n"
        )
    return {
        "resortes": coupling,
        "fuerza_aplicada_N": forces.tolist(),
        "momento_aplicado_origen_Nmm": moment.tolist(),
        "fase": "precarga_antes_del_bloqueo",
        "corte": False,
    }


class MemoryCounters(ctypes.Structure):
    """Representa los contadores de memoria de proceso de la API de Windows."""

    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + [
        (name, ctypes.c_size_t)
        for name in (
            "PeakWorkingSetSize",
            "WorkingSetSize",
            "QuotaPeakPagedPoolUsage",
            "QuotaPagedPoolUsage",
            "QuotaPeakNonPagedPoolUsage",
            "QuotaNonPagedPoolUsage",
            "PagefileUsage",
            "PeakPagefileUsage",
            "PrivateUsage",
        )
    ]


class MemoryStatus(ctypes.Structure):
    """Representa la memoria física y comprometida disponible en Windows."""

    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (name, ctypes.c_ulonglong)
        for name in (
            "total_physical",
            "available_physical",
            "commit_limit",
            "available_commit",
            "total_virtual",
            "available_virtual",
            "extended_virtual",
        )
    ]


def solve(
    executable,
    job,
    solver,
    threads=4,
    iteration_limit=1000,
    memory_limit_gib=32,
    system_reserve_gib=2,
):
    """Ejecuta una variante de CalculiX, vigila recursos y registra su estado final."""
    inp = _datos_sqlite.read_text(job, encoding="ascii")
    assert solver in ("ITERATIVE SCALING", "ITERATIVE CHOLESKY", "PASTIX")
    if solver != "ITERATIVE SCALING":
        suffix = "pastix" if solver == "PASTIX" else "ichol"
        job = job.with_name(job.stem + f"-{suffix}.inp")
        _datos_sqlite.write_text(
            job,
            inp.replace("SOLVER=ITERATIVE SCALING", f"SOLVER={solver}"),
            encoding="ascii",
        )
    # Una repetición no puede conservar el estado terminado del ensayo anterior.
    _datos_sqlite.unlink(job.with_suffix(".resultado.json"), missing_ok=True)
    started = time.monotonic()
    peak_working, peak_private = 0, 0
    env = {
        **os.environ,
        "OMP_NUM_THREADS": str(threads),
        "CCX_NPROC_STIFFNESS": str(threads),
        "CCX_NPROC_RESULTS": str(threads),
    }
    with job.with_suffix(".stdout.txt").open("w", encoding="utf-8") as output:
        process = subprocess.Popen(
            [str(executable), "-i", job.stem],
            cwd=job.parent,
            stdout=output,
            stderr=subprocess.STDOUT,
            env=env,
        )
        memory = MemoryCounters()
        memory.cb = ctypes.sizeof(memory)
        psapi = ctypes.WinDLL("psapi")
        psapi.GetProcessMemoryInfo.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_ulong,
        ]
        exceeded = False
        system_reserve = False
        memory_status = MemoryStatus()
        memory_status.length = ctypes.sizeof(memory_status)
        kernel = ctypes.WinDLL("kernel32")
        kernel.GlobalMemoryStatusEx.argtypes = [ctypes.c_void_p]
        minimum_commit = None
        maximum_commit_limit = 0
        interrupted_iterations = False
        observed_iterations = 0
        checked = 0.0
        while process.poll() is None:
            if psapi.GetProcessMemoryInfo(
                int(process._handle), ctypes.byref(memory), memory.cb
            ):
                peak_working = max(peak_working, memory.PeakWorkingSetSize)
                peak_private = max(peak_private, memory.PrivateUsage)
                if (
                    memory_limit_gib is not None
                    and memory.PrivateUsage > memory_limit_gib * 1024**3
                ):
                    process.terminate()
                    exceeded = True
            if kernel.GlobalMemoryStatusEx(ctypes.byref(memory_status)):
                minimum_commit = (
                    memory_status.available_commit
                    if minimum_commit is None
                    else min(minimum_commit, memory_status.available_commit)
                )
                maximum_commit_limit = max(
                    maximum_commit_limit, memory_status.commit_limit
                )
                if (
                    memory_limit_gib is None
                    and system_reserve_gib is not None
                    and memory_status.available_commit < system_reserve_gib * 1024**3
                ):
                    process.terminate()
                    system_reserve = True
            if solver.startswith("ITERATIVE") and time.monotonic() - checked > 5:
                checked = time.monotonic()
                current = _datos_sqlite.read_text(
                    job.with_suffix(".stdout.txt"), encoding="utf-8", errors="replace"
                )
                iterations = re.findall(
                    r"iteration=\s*(\d+), error=\s*([\deE+.-]+), limit=([\deE+.-]+)",
                    current,
                )
                if iterations:
                    observed_iterations = max(int(entry[0]) for entry in iterations)
                    _, error, limit = iterations[-1]
                    if (
                        iteration_limit is not None
                        and observed_iterations >= iteration_limit
                        and float(error) > float(limit)
                    ):
                        interrupted_iterations = True
                        process.terminate()
            time.sleep(1)
    text = _datos_sqlite.read_text(
        job.with_suffix(".stdout.txt"), encoding="utf-8", errors="replace"
    )
    dat = job.with_suffix(".dat")
    frd = job.with_suffix(".frd")
    displacement = (
        _datos_sqlite.exists(dat)
        and "displacements"
        in _datos_sqlite.read_text(dat, encoding="ascii", errors="replace").lower()
    )
    result = {
        "solver": solver,
        "hilos_solicitados": threads,
        "limite_iteraciones_ensayo": iteration_limit
        if solver.startswith("ITERATIVE")
        else None,
        "iteraciones_observadas": observed_iterations,
        "interrumpido_sin_convergencia_acreditada": interrupted_iterations,
        "codigo_salida": process.returncode,
        "tiempo_s": time.monotonic() - started,
        "memoria_residente_pico_bytes": peak_working,
        "memoria_privada_pico_bytes": peak_private,
        "limite_32GiB_superado": exceeded,
        "limite_privado_configurado_GiB": memory_limit_gib,
        "interrumpido_por_reserva_compromiso_sistema": system_reserve,
        "reserva_compromiso_configurada_GiB": system_reserve_gib,
        "compromiso_disponible_min_bytes": minimum_commit,
        "limite_compromiso_sistema_max_bytes": maximum_commit_limit,
        "dat_con_desplazamientos": displacement,
        "frd_existe": _datos_sqlite.exists(frd) and frd.stat().st_size > 0,
        "resuelto": bool(
            process.returncode == 0
            and displacement
            and _datos_sqlite.exists(frd)
            and "*ERROR" not in text.upper()
        ),
        "mensajes_finales": text.splitlines()[-35:],
        "entrada": str(job.relative_to(ROOT)),
        "solver_sha256": sha(executable),
        "entrada_sha256": sha(job),
    }
    save(job.with_suffix(".resultado.json"), result)
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def main():
    """Prepara el caso de precarga y ejecuta el solver solo cuando se solicita."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--malla", choices=("malla4-10mm", "malla6-4mm"), required=True)
    parser.add_argument("--resolver", action="store_true")
    parser.add_argument(
        "--validar",
        action="store_true",
        help="Valida equilibrio, finitud y compresion despues del solve.",
    )
    parser.add_argument(
        "--prefijo",
        default="precarga-t6-campo20",
        help="Nombre funcional del ensayo, sin extension.",
    )
    parser.add_argument("--hilos", type=int, choices=(1, 2, 4), default=4)
    parser.add_argument(
        "--metodo",
        choices=("ITERATIVE SCALING", "ITERATIVE CHOLESKY", "PASTIX"),
        default="ITERATIVE SCALING",
    )
    parser.add_argument("--limite-iteraciones", type=int, default=1000)
    parser.add_argument(
        "--limite-privado-gib",
        type=float,
        default=32,
        help="0 deja el limite al sistema operativo.",
    )
    parser.add_argument(
        "--reserva-sistema-gib",
        type=float,
        default=0,
        help="0 permite la gestion automatica de Windows.",
    )
    parser.add_argument(
        "--solver",
        type=Path,
        default=Path.home() / ".local/share/calculix/2.22/ccx_static.exe",
    )
    args = parser.parse_args()
    folder = OUT / args.malla
    folder.mkdir(parents=True, exist_ok=True)
    print(f"Leyendo {args.malla}", flush=True)
    node_ids, xyz, elements = read_mesh(args.malla)
    definition = load(ROOT / "data/fabricacion/rigidez-amarres.json")
    study = load(ROOT / "data/fabricacion/estudio-fabricacion.json")
    sampling = load(
        ROOT / "data/definicion-piezas/resultados/muestreo-rigidez-cad.json"
    )
    audit = load(
        ROOT / "data/definicion-piezas/resultados/contactos-util-cul-02-step.json"
    )
    assert audit["todos_discos_validos"]
    pads = documented_pads(definition, sampling)
    for pad in pads:
        pad.update(pad_weights(xyz, elements, pad["punto_mm"], pad["normal_exterior"]))
        print(
            f"{pad['id']}: {len(pad['node_ids'])} nodos, area {pad['area_integrada_mm2']:.6f} mm2",
            flush=True,
        )
    geometry = folder / "geometria-campo20.inp"
    write_geometry(geometry, node_ids, xyz, elements)
    assert Path(args.prefijo).name == args.prefijo and not Path(args.prefijo).suffix
    job = folder / f"{args.prefijo}.inp"
    model = write_preload(job, geometry, xyz, elements, pads, study, definition)
    paths = [
        "data/fabricacion/rigidez-amarres.json",
        "data/fabricacion/estudio-fabricacion.json",
        "data/definicion-piezas/resultados/contactos-util-cul-02-step.json",
        "scripts/fabricacion/amarres/calcular_deformacion_util_cul_02.py",
        "data/fabricacion/deformacion-util-cul-02.json",
        "data/definicion-piezas/resultados/muestreo-rigidez-cad.json",
    ]
    paths.extend(
        str((EXPORT / f"{args.malla}-{kind}.csv.gz").relative_to(ROOT))
        for kind in ("nodos", "tet10")
    )
    model.update(
        {
            "malla": args.malla,
            "nodos": len(node_ids),
            "elementos": len(elements),
            "discos": pads,
            "huellas_sha256": {p: sha(ROOT / p) for p in paths},
            "limite": "Solo precarga. El corte y las cuotas requieren sus respuestas incrementales; no se adopta el util.",
        }
    )
    save(folder / "precarga-t6-campo20-modelo.json", model)
    if args.resolver:
        settings = {
            "threads": args.hilos,
            "iteration_limit": args.limite_iteraciones or None,
            "memory_limit_gib": args.limite_privado_gib or None,
            "system_reserve_gib": args.reserva_sistema_gib or None,
        }
        first = solve(args.solver, job, args.metodo, **settings)
        diagnostic = " ".join(first["mensajes_finales"]).lower()
        if (
            args.metodo == "ITERATIVE SCALING"
            and not first["resuelto"]
            and (
                first["limite_32GiB_superado"]
                or first["interrumpido_sin_convergencia_acreditada"]
                or any(
                    word in diagnostic
                    for word in ("convergence", "memory", "allocation", "malloc")
                )
            )
        ):
            first = solve(args.solver, job, "PASTIX", **settings)
        if not first["resuelto"]:
            sys.exit(2)
        if args.validar:
            from validar_precarga_util_cul_02 import validate

            validate(args.malla, Path(first["entrada"]).stem)


if __name__ == "__main__":
    main()
