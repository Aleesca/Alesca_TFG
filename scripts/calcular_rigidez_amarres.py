"""Stiffness of the study fixtures and the measured part sections.

The sampling clips stay on disk. Section inertia uses the mass tensor, not the
polar moment as torsion. Roundness is the radial residual after a circle fit.
"""

import argparse
import hashlib
import math
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
THICKNESS_FACTOR = 1e5


def file_hash(path):
    """Return the SHA-256 hex digest of a file."""
    return hashlib.sha256(_datos_sqlite.read_bytes(path)).hexdigest()


def load_json(path):
    """Read a JSON object."""
    return _datos_sqlite.load(path)


def cuota(criterio, fraccion):
    """Return the deformation allowance of one acceptance characteristic."""
    if criterio["tipo"] == "max":
        presupuesto = criterio["limite"] - criterio["U"]
    else:
        bajo, alto = criterio["limites"]
        nominal = 0.5 * (bajo + alto)
        presupuesto = min(
            alto - criterio["U"] - nominal, nominal - (bajo + criterio["U"])
        )
    if presupuesto <= 0:
        raise ValueError(criterio["id"])
    return {
        "id": criterio["id"],
        "unidad": criterio["unidad"],
        "presupuesto": presupuesto,
        "cuota": fraccion * presupuesto,
    }


def slice_properties(cut):
    """Convert one clip into area and in-plane second moments.

    The stored tensor includes the clip thickness. Beam bending uses the
    in-plane moments after removing A t^2/12.
    """
    if cut.get("vacio") or not cut.get("volumen_cm3"):
        return None
    thickness = cut["espesor_mm"]
    density = cut["densidad_kg_cm3"]
    area = cut["volumen_cm3"] * 1000.0 / thickness
    scale = THICKNESS_FACTOR / (density * thickness)
    inertia = cut["inercia_COM_ejes_globales_kg_cm2"]
    thin = area * thickness * thickness / 12.0
    axis = cut["eje"]
    raw = {key: inertia[key] * scale for key in ("xx", "yy", "zz", "yz")}
    if axis == "X":
        int_y2 = raw["zz"] - thin
        int_z2 = raw["yy"] - thin
    elif axis == "Y":
        int_y2 = thin
        int_z2 = raw["xx"] - thin
        int_x2 = raw["zz"] - thin
        return {
            "eje": axis,
            "x": cut["coordenada_mm"],
            "area": area,
            "centro": cut["centro_masa_mm"],
            "int_x2": int_x2,
            "int_y2": int_y2,
            "int_z2": int_z2,
            "int_yz": -raw["yz"],
            "tapas": cut["tapas"]["diferencia_relativa"],
            "no_prismatica": cut["tapas"]["no_prismatica"],
        }
    else:
        int_y2 = raw["xx"] - thin
        int_z2 = thin
    return {
        "eje": axis,
        "x": cut["coordenada_mm"],
        "area": area,
        "centro": cut["centro_masa_mm"],
        "int_y2": int_y2,
        "int_z2": int_z2,
        "int_yz": -raw["yz"],
        "tapas": cut["tapas"]["diferencia_relativa"],
        "no_prismatica": cut["tapas"]["no_prismatica"],
    }


def reduced_modulus(modulus, poisson):
    """Return E* for two identical isotropic bodies."""
    return modulus / (2.0 * (1.0 - poisson**2))


def hertz_line(force, radius, length, modulus, poisson):
    """Return Hertz half-width, peak pressure and center approach."""
    if force <= 0 or length <= 0 or radius <= 0:
        return {"b_mm": 0.0, "p0_MPa": 0.0, "delta_mm": 0.0, "k_N_mm": 0.0}
    equivalent = reduced_modulus(modulus, poisson)
    half_width = math.sqrt(4.0 * force * radius / (math.pi * length * equivalent))
    pressure = math.sqrt(force * equivalent / (math.pi * radius * length))
    reference = force / (math.pi * equivalent * length)
    approach = reference * (math.log(4.0 * radius / half_width) - 0.5)
    return {
        "b_mm": half_width,
        "p0_MPa": pressure,
        "delta_mm": approach,
        "k_N_mm": force / approach,
        "incertidumbre_referencia_mm": reference,
    }


def wrench(point, force, origin):
    """Build a 6-component force and moment about origin."""
    arm = np.asarray(point, dtype=float) - origin
    return np.r_[np.asarray(force, dtype=float), np.cross(arm, force)]


def rigid_reactions(contacts, clamps):
    """Solve six unilateral reactions. Compression is positive."""
    origin = np.mean([contact["punto_mm"] for contact in contacts], axis=0)
    matrix = np.column_stack(
        [
            wrench(
                contact["punto_mm"],
                -np.asarray(contact["normal_exterior"], dtype=float),
                origin,
            )
            for contact in contacts
        ]
    )
    external = sum(
        (wrench(point, force, origin) for point, force in clamps),
        start=np.zeros(6),
    )
    reactions = -np.linalg.solve(matrix, external)
    return reactions


def sampling_contacts(setup):
    """Return locator and clamp records from one sampling setup."""
    locators = []
    clamps = []
    for contact in setup["contactos"]:
        original = contact["definicion_original"]
        record = {
            "punto_mm": original["punto_mm"],
            "normal_exterior": original["normal_exterior"],
            "tipo": original.get("tipo"),
            "grupo": contact["grupo"],
            "generatriz_mm": (contact.get("zona_contacto") or {}).get(
                "generatriz_guardada_mm"
            ),
            "alcanza_limite": (contact.get("aguja_r05") or {}).get(
                "alcanza_limite_sonda"
            ),
            "distancia_mm": contact.get("distancia_superficie_mm"),
            "producto_normal": contact.get("producto_normal_guardada_medida"),
            "pared_mm": (contact.get("cilindro_D12_primera_pared") or {}).get(
                "longitud_pared_mm"
            ),
        }
        if contact["grupo"] == "contactos":
            locators.append(record)
        else:
            clamps.append(record)
    return locators, clamps


def crank_clamps(clamps, util):
    """Known clamp forces of the crank fixture, following the rigid study."""
    forces = {
        "superior_v": util["brida_por_apoyo_N"],
        "axial_opuesto": util["precarga_axial_N"],
        "fase_opuesta": util["precarga_fase_N"],
    }
    return [
        (
            clamp["punto_mm"],
            -np.asarray(clamp["normal_exterior"], dtype=float) * forces[clamp["tipo"]],
        )
        for clamp in clamps
    ]


def head_clamps(locators, clamps, util):
    """Known clamp forces of one head setup, following the rigid study."""
    loads = [
        (
            locator["punto_mm"],
            np.asarray(locator["normal_exterior"], dtype=float) * force,
        )
        for locator, force in zip(locators[:3], util["bridas_N"], strict=True)
    ]
    opposed = {
        "lateral": util["apriete_lateral_axial_N"][0],
        "axial": util["apriete_lateral_axial_N"][2],
        "opuesto_primario": util["apriete_opuesto_primario_N"],
    }
    for clamp in clamps:
        loads.append(
            (
                clamp["punto_mm"],
                -np.asarray(clamp["normal_exterior"], dtype=float)
                * opposed[clamp["tipo"]],
            )
        )
    return loads


def x_stations(section, limits):
    """Return ordered X-clip properties inside an optional interval."""
    stations = []
    for cut in section["cortes"]:
        if cut["eje"] != "X":
            continue
        props = slice_properties(cut)
        if props is None:
            continue
        if limits and (props["x"] < limits[0] - 1e-6 or props["x"] > limits[1] + 1e-6):
            continue
        stations.append(props)
    stations.sort(key=lambda item: item["x"])
    return stations


def main():
    """Regenerate the coupled model, contacts, end fixtures and real-path hashes."""
    from mecanica_conjunto_amarres import calculate

    parser = argparse.ArgumentParser(description=__doc__)
    defaults = {
        "definicion": "Data/fabricacion/rigidez-amarres.json",
        "estudio": "Data/fabricacion/estudio-fabricacion.json",
        "muestreo": "Data/definicion-piezas/resultados/muestreo-rigidez-cad.json",
        "fuentes": "Data/fabricacion/fuentes/cierre-diseno/fuentes.json",
        "salida": "Data/definicion-piezas/resultados/rigidez-amarres.json",
    }
    for key, path in defaults.items():
        parser.add_argument("--" + key, type=Path, default=ROOT / path)
    args = parser.parse_args()
    definition, study, sampling, sources = [
        load_json(getattr(args, key))
        for key in ["definicion", "estudio", "muestreo", "fuentes"]
    ]
    if sampling["estado"] != "completed":
        raise ValueError("Incomplete CAD sampling")
    expected = definition["geometria_torsion"]["muestreo_sha256"]
    if expected != file_hash(args.muestreo):
        raise ValueError("Contours and sampled CAD no longer have the same provenance")
    audits = []
    for setup in sampling["contactos"]:
        for contact in setup["contactos"]:
            if contact.get("distancia_superficie_mm", 1) > 0.05:
                raise ValueError("Contact outside CAD surface")
            if contact.get("producto_normal_guardada_medida", 0) < 0.999:
                raise ValueError("Contact normal mismatch")
            if (contact.get("aguja_r05") or {}).get("alcanza_limite_sonda"):
                raise ValueError("Truncated contact probe")
        audits.append(
            {
                "montaje": setup["montaje"],
                "caras": setup["cuerpo"]["caras"],
                "contactos": len(setup["contactos"]),
            }
        )
    criteria = {item["id"]: item for item in study["aceptacion"]["criterios"]}
    allowances = {
        key: cuota(criteria[key], definition["fraccion_presupuesto"])
        for key in definition["criterios_cuota"]
    }
    result = calculate(definition, study, sampling, allowances)
    result["codigo_fusion_historico"] = {
        "archivo": "scripts/fusion_contornos_rigidez.py",
        "sha256": definition["geometria_torsion"]["codigo_sha256"],
        "limite": "Huella conservada en la definición; código retirado y no verificado en esta ejecución.",
    }
    result["auditoria_contactos"] = audits
    result["fuentes_mecanicas"] = [
        item["id"]
        for item in sources["fuentes"]
        if any(
            word in item["id"].upper()
            for word in [
                "NIST",
                "HIRANO",
                "SNEDDON",
                "TORSION",
                "FRANC",
                "SOBOTKA",
                "Q4",
                "KIT",
                "IIT",
                "TRAN",
            ]
        )
    ]
    dependencies = [
        getattr(args, key) for key in ["definicion", "estudio", "muestreo", "fuentes"]
    ]
    dependencies += [
        Path(__file__),
        ROOT / "scripts/mecanica_secciones_amarres.py",
        ROOT / "scripts/mecanica_conjunto_amarres.py",
    ]
    result["huellas_sha256"] = {
        path.resolve().relative_to(ROOT.resolve()).as_posix(): file_hash(path)
        for path in dependencies
    }
    _datos_sqlite.save(args.salida, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(args.salida)


if __name__ == "__main__":
    main()
