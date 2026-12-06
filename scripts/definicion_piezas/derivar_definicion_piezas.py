"""Deriva las magnitudes de las fichas a partir de la inspección MCP de Fusion.

Uso: scripts/uv.ps1 run --locked python scripts/definicion_piezas/derivar_definicion_piezas.py
"""

import hashlib
import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    """Lee un registro de definición por su identificador relativo al proyecto."""
    return _datos_sqlite.load(ROOT / path)


def main():
    """Consolida mediciones de las piezas y sus referencias de masa con trazabilidad."""
    folder = "data/definicion-piezas/resultados/"
    paths = [
        folder + "culata-fusion.json",
        folder + "ciguenal-fusion.json",
        "data/emplazamiento/resultados/componentes/masa-culata-nominal.json",
        "data/emplazamiento/resultados/componentes/masa-ciguenal-nominal-revisada.json",
    ]
    cul, cig, cm, gm = [read(p) for p in paths]
    for data in (cul, cig):
        source = data["step_reference"]
        assert (
            hashlib.sha256(_datos_sqlite.read_bytes(ROOT / source["path"])).hexdigest()
            == source["sha256"]
        )
    assert cul["script_sha256"] == cig["script_sha256"]
    cf = {f["id"]: f for f in cul["faces"]}
    gf = {f["id"]: f for f in cig["faces"]}
    chamber_faces = ["F343", "F342", "F354", "F353"]
    chambers = [cf[k]["origin_mm"][0] for k in chamber_faces]
    mains = ["F174", "F155", "F139", "F111", "F095"]
    pins = ["F163", "F147", "F125", "F103"]

    def cylindrical(ids):
        return [
            {
                "face": k,
                "diameter_mm": gf[k]["diameter_mm"],
                "x_interval_mm": [gf[k]["bbox_mm"][0][0], gf[k]["bbox_mm"][1][0]],
                "cylindrical_extent_x_mm": gf[k]["bbox_mm"][1][0]
                - gf[k]["bbox_mm"][0][0],
                "axis_yz_mm": gf[k]["origin_mm"][1:],
            }
            for k in ids
        ]

    rho_c = cm["densidad_referencia_kg_m3"]
    rho_g = gm["densidad_tipica_kg_m3"]
    for data, rho in [(cul, rho_c), (cig, rho_g)]:
        data["new_mass"] = {
            "volume_mm3": data["volumes"][-1]["volume_mm3"],
            "density_reference_kg_m3": rho,
            "mass_kg": data["volumes"][-1]["volume_mm3"] * rho / 1e9,
            "status": "Estimación nominal, no masa medida ni de preforma. Densidades de referencia ya aceptadas, no atributos de Fusion.",
        }
    eccentricity = math.hypot(*gf[pins[0]]["origin_mm"][1:])
    flange_holes = [
        f
        for f in gf.values()
        if f["type"] == "Cylinder"
        and abs(f["diameter_mm"] - 10) < 1e-6
        and abs(f["bbox_mm"][0][0] + 656.7) < 1e-6
    ]
    result = {
        "fecha": "2026-10-26",
        "estado": "Caracterización geométrica y propuestas de requisitos; no plano de fabricación liberado.",
        "culata": {
            "document": cul["document"],
            "version": cul["version"],
            "envelope_mm": cul["envelope_mm"],
            "mass": cul["new_mass"],
            "base_plane_face": "F784",
            "base_plane_z_mm": 0,
            "chamber_faces": chamber_faces,
            "chamber_axes_x_mm": chambers,
            "chamber_pitch_mm": [chambers[i + 1] - chambers[i] for i in range(3)],
            "lateral_ports_30mm": ["F279", "F280", "F281", "F282"],
            "lateral_ports_34mm": ["F494", "F495", "F496", "F497"],
            "inclined_3_5mm_faces": [
                "F693",
                "F694",
                "F695",
                "F696",
                "F697",
                "F698",
                "F699",
                "F700",
            ],
            "inclination_to_z_deg": math.degrees(math.acos(abs(cf["F693"]["axis"][2]))),
            "longitudinal_partial_11mm_example": ["F257", "F329", "F638"],
            "functional_limit": "Funciones interpretadas por forma y fuentes generales. No se acredita diseño de refrigeración, ajustes de guías/asientos ni compatibilidad del ensamblaje.",
        },
        "ciguenal": {
            "document": cig["document"],
            "version": cig["version"],
            "envelope_mm": cig["envelope_mm"],
            "mass": cig["new_mass"],
            "main_journals": cylindrical(mains),
            "crankpins": cylindrical(pins),
            "eccentricity_mm": eccentricity,
            "kinematic_stroke_mm": 2 * eccentricity,
            "stroke_formula": "s = 2*sqrt(y_axis^2+z_axis^2)",
            "pin_pitch_mm": [
                gf[pins[i + 1]]["bbox_mm"][0][0] - gf[pins[i]]["bbox_mm"][0][0]
                for i in range(3)
            ],
            "flange_face": "F002",
            "flange_cylinder_face": "F003",
            "flange_diameter_mm": gf["F003"]["diameter_mm"],
            "flange_thickness_mm": gf["F003"]["bbox_mm"][1][0]
            - gf["F003"]["bbox_mm"][0][0],
            "flange_holes_diameter_mm": 10,
            "flange_holes_faces": [f["id"] for f in flange_holes],
            "flange_holes_count": len(flange_holes),
            "flange_pitch_circle_diameter_mm": 2
            * math.hypot(*flange_holes[0]["origin_mm"][1:]),
            "nose_face": "F069",
            "nose_diameter_mm": gf["F069"]["diameter_mm"],
            "nose_cylindrical_extent_mm": gf["F069"]["bbox_mm"][1][0]
            - gf["F069"]["bbox_mm"][0][0],
            "oil_cylindrical_faces_5mm": [
                "F071",
                "F072",
                "F074",
                "F077",
                "F078",
                "F081",
                "F084",
                "F087",
                "F088",
                "F090",
                "F091",
                "F093",
            ],
            "functional_limit": "Extensiones de caras cilíndricas, no anchuras útiles de cojinete; 12 caras de pasos Ø5 no demuestran 12 taladros independientes ni continuidad hidráulica.",
        },
        "preformas": {
            "culata": "PF-CUL-02 en data/cad/estudio/preforma-culata-estudio.step: sólido nominal de estudio, fundición por gravedad AlSi7MgCu0.5 T5 como hipótesis de suministro. Masa de entrada y volumen retirado en docs/diseno-fabricacion-estudio.md. No hay lote recibido.",
            "pending": [
                "Acuerdo de suministro",
                "Cotas y tolerancias de recepción",
                "Certificados, piezas y END",
            ],
        },
        "huellas_sha256": {
            p: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / p)).hexdigest()
            for p in paths
            + [
                "scripts/definicion_piezas/derivar_definicion_piezas.py",
                "data/cad/Culata.step",
                "data/cad/Ciguenal.step",
            ]
        },
    }
    result["codigo_fusion_historico"] = {
        "archivo": "scripts/fusion_definicion_piezas.py",
        "sha256": cul["script_sha256"],
        "limite": "Huella registrada en la medición; el código ya no está en el conjunto de trabajo y no se comprueba.",
    }
    # Comprobaciones de consistencia de la medición; no añaden tolerancias de pieza.
    assert all(abs(p - 114) < 1e-6 for p in result["culata"]["chamber_pitch_mm"])
    assert all(abs(gf[k]["diameter_mm"] - 64) < 1e-6 for k in mains)
    assert all(abs(gf[k]["diameter_mm"] - 60) < 1e-6 for k in pins)
    assert all(abs(math.hypot(*gf[k]["origin_mm"][1:]) - 44) < 1e-6 for k in pins)
    out = ROOT / folder / "caracteristicas.json"
    _datos_sqlite.save(
        out, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(
        json.dumps(
            {
                "resultado": str(out.relative_to(ROOT)),
                "masa_culata_kg": cul["new_mass"]["mass_kg"],
                "masa_ciguenal_kg": cig["new_mass"]["mass_kg"],
                "apoyos": len(mains),
                "munones": len(pins),
                "carrera_cinematica_mm": 88,
                "inclinacion_pasos_culata_deg": result["culata"][
                    "inclination_to_z_deg"
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
