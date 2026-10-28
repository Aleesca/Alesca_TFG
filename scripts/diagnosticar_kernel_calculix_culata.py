"""Contraste numérico de cinco tetraedros; no es una solución de la culata."""

from pathlib import Path

import numpy as np

import calcular_deformacion_util_cul_02 as model


def main():
    folder = model.OUT / "diagnostico-kernel"
    folder.mkdir(exist_ok=True)
    data = np.load(model.EXPORT / "malla4-10mm-calculix.npz")
    eids, ids, xyz, tet = [
        data[key] for key in ("element_ids", "node_ids", "xyz", "tet10")
    ]
    rejected = [982388, 366307, 727664, 903314, 911295]
    indices = [int(np.flatnonzero(eids == eid)[0]) for eid in rejected]
    used = np.unique(tet[indices].ravel())
    lines = [
        "*HEADING",
        "DIAGNOSTICO NUMERICO; NO ES SOLUCION DE LA CULATA",
        "*NODE,NSET=NALL",
    ]
    for nid in used:
        point = xyz[np.searchsorted(ids, nid)]
        lines.append(str(nid) + "," + ",".join(format(x, ".12e") for x in point))
    lines += ["*ELEMENT,TYPE=C3D10,ELSET=TEST"]
    for index in indices:
        lines.append(str(int(eids[index])) + "," + ",".join(map(str, tet[index])))
    lines += [
        "*MATERIAL,NAME=AL",
        "*ELASTIC",
        "70000.,0.33",
        "*SOLID SECTION,ELSET=TEST,MATERIAL=AL",
        "*BOUNDARY",
    ]
    # Fijaciones exclusivamente del contraste del kernel, nunca del útil.
    for nid in np.unique(tet[indices, :3].ravel()):
        lines.append(f"{nid},1,3,0.")
    lines += ["*STEP", "*STATIC,SOLVER=ITERATIVE SCALING", "*CLOAD"]
    for index in indices:
        lines.append(f"{tet[index, 3]},3,1.")
    lines += ["*NODE PRINT,NSET=NALL", "U", "*NODE FILE", "U", "*END STEP"]
    for threads in (1, 4):
        job = folder / f"cinco-elementos-campo20-{threads}h.inp"
        job.write_text("\n".join(lines) + "\n", encoding="ascii")
        model.solve(
            Path.home() / ".local/share/calculix/2.22/ccx_static.exe",
            job,
            "ITERATIVE SCALING",
            threads=threads,
        )


if __name__ == "__main__":
    main()
