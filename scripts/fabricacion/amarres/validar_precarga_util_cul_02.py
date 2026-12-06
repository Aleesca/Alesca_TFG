"""Valida desplazamientos, equilibrio y compresión de una precarga CalculiX."""

import argparse
from pathlib import Path

import numpy as np

from calcular_deformacion_util_cul_02 import EXPORT, OUT, ROOT, load, save, sha


def read_displacements(path, expected_ids):
    """Lee el bloque de desplazamientos y exige un valor para cada nodo esperado."""
    displacement = np.full((int(expected_ids.max()) + 1, 3), np.nan)
    seen = np.zeros(len(displacement), dtype=bool)
    blocks, count = 0, 0
    with path.open(encoding="ascii", errors="strict") as stream:
        for line in stream:
            if "displacements" in line.lower():
                blocks += 1
                assert blocks == 1, "Se esperaba una unica precarga, no varios estados."
                continue
            if blocks == 0:
                continue
            fields = line.split()
            if not fields:
                continue
            assert len(fields) == 4, ("Fila de desplazamientos no reconocida", line)
            node = int(fields[0])
            assert 0 < node < len(seen) and not seen[node]
            values = np.array([float(value.replace("D", "E")) for value in fields[1:]])
            assert np.isfinite(values).all(), (node, values)
            displacement[node] = values
            seen[node] = True
            count += 1
    assert blocks == 1 and count == len(expected_ids)
    assert seen[expected_ids].all()
    return displacement


def validate(name, attempt="precarga-t6-campo20"):
    """Comprueba el resultado de precarga del intento de CalculiX indicado."""
    folder = OUT / name
    model_path = folder / "precarga-t6-campo20-modelo.json"
    assert Path(attempt).name == attempt and not Path(attempt).suffix
    result_path = folder / f"{attempt}.resultado.json"
    dat_path = folder / f"{attempt}.dat"
    model, solver = load(model_path), load(result_path)
    assert solver["resuelto"], "El solver no ha terminado con desplazamientos."
    assert solver["entrada_sha256"] == sha(folder / f"{attempt}.inp")
    ids = np.load(EXPORT / f"{name}-calculix.npz")["node_ids"]
    displacement = read_displacements(dat_path, ids)
    pads = {pad["id"]: pad for pad in model["discos"]}
    reactions = []
    force = np.array(model["fuerza_aplicada_N"], dtype=float)
    moment = np.array(model["momento_aplicado_origen_Nmm"], dtype=float)
    sum_reaction = 0.0
    for spring in model["resortes"]:
        pad = pads[spring["id"]]
        normal = np.array(pad["normal_exterior"])
        weights = np.array(pad["pesos"])
        mean = weights @ displacement[pad["node_ids"]]
        compression = spring["k_externo_N_mm"] * (mean @ normal)
        reaction = -compression * normal
        force += reaction
        moment += np.cross(pad["punto_mm"], reaction)
        sum_reaction += np.linalg.norm(reaction)
        reactions.append(
            {
                "id": pad["id"],
                "compresion_N": float(compression),
                "desplazamiento_medio_normal_mm": float(mean @ normal),
                "fuerza_sobre_pieza_N": reaction.tolist(),
            }
        )
    force_scale = max(sum_reaction, np.linalg.norm(model["fuerza_aplicada_N"]), 1)
    length_scale = 566.9000053405762
    relative_force = float(np.linalg.norm(force) / force_scale)
    relative_moment = float(np.linalg.norm(moment) / (force_scale * length_scale))
    equilibrium = max(relative_force, relative_moment) < 1e-5
    compression = min(r["compresion_N"] for r in reactions) > 0
    path = folder / "precarga-validacion.json"
    output = {
        "malla": name,
        "intento": attempt,
        "nodos_leidos": len(ids),
        "desplazamientos_completos_finitos": True,
        "residuo_fuerza_N": force.tolist(),
        "residuo_momento_Nmm": moment.tolist(),
        "residuo_fuerza_relativo": relative_force,
        "residuo_momento_relativo": relative_moment,
        "equilibrio_verificado": equilibrium,
        "todos_apoyos_comprimidos": compression,
        "reacciones": reactions,
        "precarga_acreditada_en_modelo_lineal": equilibrium and compression,
        "corte_resuelto": False,
        "huellas_sha256": {
            str(p.relative_to(ROOT)): sha(p)
            for p in (model_path, result_path, dat_path, Path(__file__))
        },
    }
    save(path, output)
    np.savez_compressed(
        folder / "desplazamientos-precarga.npz",
        node_ids=ids,
        displacement_mm=displacement[ids],
    )
    print(
        {
            key: output[key]
            for key in (
                "malla",
                "nodos_leidos",
                "equilibrio_verificado",
                "todos_apoyos_comprimidos",
                "precarga_acreditada_en_modelo_lineal",
            )
        }
    )
    assert output["precarga_acreditada_en_modelo_lineal"], output
    return output


def main():
    """Selecciona la malla y el intento que deben validarse."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--malla", choices=("malla4-10mm", "malla6-4mm"), required=True)
    parser.add_argument("--intento", default="precarga-t6-campo20")
    args = parser.parse_args()
    validate(args.malla, args.intento)


if __name__ == "__main__":
    main()
