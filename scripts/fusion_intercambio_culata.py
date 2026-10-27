"""Exporta SAT de la entrega y lo contrasta mediante MCP Fusion, sin editarla."""

import hashlib
import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "data/cad/entrega/culata-entrega.step"
OUTPUT = "data/cad/estudio/culata-mallado.sat"
TRACE = "results/definicion-piezas/culata-sat-fusion.json"
EXPECTED = "cd6e6f248249a9cfacb9287cdf86386c09533cfbaabe9b075b5a4d1eb9356aa4"


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def run(_context):
    import adsk.core
    import adsk.fusion

    spec = importlib.util.spec_from_file_location(
        "firma_culata", ROOT / "scripts/fusion_preparar_malla_culata.py"
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    assert digest(SOURCE) == EXPECTED
    app = adsk.core.Application.get()
    previous = app.activeDocument
    docs = []

    def imported(options):
        doc = app.importManager.importToNewDocument(options)
        docs.append(doc)
        design = adsk.fusion.Design.cast(
            doc.products.itemByProductType("DesignProductType")
        )
        bodies = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies) == 1
        return design, bodies[0]

    try:
        design, original = imported(
            app.importManager.createSTEPImportOptions(str(ROOT / SOURCE))
        )
        assert design.exportManager.execute(
            design.exportManager.createSATExportOptions(
                str(ROOT / OUTPUT), design.rootComponent
            )
        )
        _, back = imported(app.importManager.createSATImportOptions(str(ROOT / OUTPUT)))
        before, after = helper.signature(original), helper.signature(back)
        pairs = helper.compare_faces(
            [helper.face_signature(f, i + 1) for i, f in enumerate(original.faces)],
            [helper.face_signature(f, i + 1) for i, f in enumerate(back.faces)],
        )
        temp = adsk.fusion.TemporaryBRepManager.get()
        differences = []
        for name, target, tool in [
            ("original_menos_sat", original, back),
            ("sat_menos_original", back, original),
        ]:
            result = temp.copy(target)
            ok = temp.booleanOperation(
                result, tool, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            differences.append(
                {
                    "sentido": name,
                    "correcta": ok,
                    "caras_residuo": result.faces.count,
                    "volumen_residuo_mm3": result.volume * 1000,
                }
            )
        contacts = {
            "original": helper.check_contacts(original),
            "sat": helper.check_contacts(back),
        }
        dv = abs(before["volumen_mm3"] - after["volumen_mm3"])
        db = max(
            abs(x - y)
            for a, b in zip(
                before["envolvente_mm"], after["envolvente_mm"], strict=True
            )
            for x, y in zip(a, b, strict=True)
        )
        equivalent = (
            all(d["correcta"] and d["caras_residuo"] == 0 for d in differences)
            and before["caras"] == after["caras"] == 801
            and before["solido"]
            and after["solido"]
            and len(contacts["original"]) == len(contacts["sat"]) == 18
            and all(c["apoyo_exterior_sin_interferencia"] for c in contacts["sat"])
            and dv < 1e-3
            and db < 1e-6
        )
        data = {
            "fecha_utc": datetime.now(UTC).isoformat(),
            "fusion_version": app.version,
            "estado": "equivalente_en_fusion_mallabilidad_no_demostrada"
            if equivalent
            else "equivalencia_no_acreditada",
            "original": before,
            "sat": after,
            "correspondencia_caras": pairs,
            "contactos": contacts,
            "diferencias": differences,
            "delta_volumen_mm3": dv,
            "delta_envolvente_mm": db,
            "metodo": "Exportar SAT desde STEP de entrega y reimportar en Fusion; sin edicion geometrica ni OCC.",
            "huellas_sha256": {
                p: digest(p)
                for p in [
                    SOURCE,
                    OUTPUT,
                    "scripts/fusion_intercambio_culata.py",
                    "scripts/fusion_preparar_malla_culata.py",
                    "scripts/fusion_estudio_fabricacion.py",
                    "results/definicion-piezas/estudio-fabricacion-fusion.json",
                    "data/fabricacion/rigidez-amarres.json",
                ]
            },
        }
        assert digest(SOURCE) == EXPECTED
        (ROOT / TRACE).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            json.dumps(
                {
                    k: data[k]
                    for k in [
                        "estado",
                        "delta_volumen_mm3",
                        "delta_envolvente_mm",
                        "diferencias",
                    ]
                }
            )
        )
        assert equivalent
    finally:
        for doc in reversed(docs):
            doc.close(False)
        if previous and previous.isValid:
            previous.activate()
