"""Genera dos trayectorias CAM locales de M1 con un perfil R1 aproximado.

Ejecutar en Fusion. Usa una ventana recortada y un portaherramientas CAM
paramétrico; el STEP comercial y la máquina completa no se simulan aquí.
El resultado sirve para medir recorridos, no para liberar código NC.
"""
import json
import time
from pathlib import Path

import adsk.cam
import adsk.core
import adsk.fusion

BASE = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\estados-ciguenal-propuesta-A")


def run(_context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create

    def load(path):
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        try:
            return manager.copy(adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0))
        finally:
            doc.close(False)

    model = load(BASE / "reserva-local/H1-tras-M1.step")
    raw = load(BASE / "desbaste-candidato/M1-capa9.step")
    window = manager.createCylinderOrCone(point(-54.7, 0, 4.4), 3.6, point(-50.5, 0, 4.4), 3.6)
    for body in (model, raw):
        if not manager.booleanOperation(body, window, adsk.fusion.BooleanTypes.IntersectionBooleanType):
            raise RuntimeError("Falló el recorte local")

    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent
        body, stock = root.bRepBodies.add(model), root.bRepBodies.add(raw)
        face = next(f for f in body.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType
                    and abs(f.geometry.radius * 10 - 30.3) < 0.01 and abs(f.geometry.origin.z * 10 - 44) < 0.01)
        pi = root.constructionPoints.createInput()
        pi.setByPoint(point(-52.6, 0, 4.4))
        origin = root.constructionPoints.add(pi)
        app.userInterface.workspaces.itemById("CAMEnvironment").activate()
        cam = adsk.cam.CAM.cast(doc.products.itemByProductType("CAMProductType"))
        si = cam.setups.createInput(adsk.cam.OperationTypes.TurningOperation)
        si.models = [body]
        si.stockMode = adsk.cam.SetupStockModes.SolidStock
        si.stockSolids = [stock]
        si.parameters.itemByName("wcs_orientation_mode").expression = "'axesZX'"
        si.parameters.itemByName("wcs_orientation_axisZ").value.value = [face]
        si.parameters.itemByName("wcs_orientation_axisX").value.value = [root.yConstructionAxis]
        si.parameters.itemByName("wcs_origin_turning").expression = "'point'"
        si.parameters.itemByName("wcs_origin_point").value.value = [origin]
        setup = cam.setups.add(si)

        libs = adsk.cam.CAMManager.get().libraryManager.toolLibraries
        url = libs.urlByLocation(adsk.cam.LibraryLocations.Fusion360LibraryLocation)
        metric = next(x for x in libs.childAssetURLs(url) if "Turning Tools (Metric)" in x.toString())
        spec = json.loads(libs.toolLibraryAtURL(metric).item(0).toJson())
        spec["description"] = "CoroCut 2 R1 W2 approximate CAM"
        spec["geometry"]["tool_grooveWidth"] = 2.0
        spec["geometry"]["RE"] = 1.0
        spec["holder"].update({"H": 12.0, "W": 12.0, "CW": 12.0, "LH": 42.9})
        spec["vendor"] = "Sandvik Coromant"
        spec["product-id"] = "C2R-RS12-LE12DB / C2I-E2N-0200-RO 1225"
        tool = adsk.cam.Tool.createFromJson(json.dumps(spec))

        results = []
        for name, front, back in (("A", "21 mm", "16.5 mm"), ("B", "-16.5 mm", "-21 mm")):
            oi = setup.operations.createInput("turning_profile_groove")
            oi.tool = tool
            oi.displayName = f"hombro {name}"
            for key, value in (
                ("tool_useConstantSurfaceSpeed", "false"), ("tool_spindleSpeed", "240 rpm"),
                ("tool_feedCuttingRel", "0.05 mm"), ("tool_feedEntryRel", "0.05 mm"),
                ("tool_feedExitRel", "0.05 mm"), ("maximumGrooveStepdown", "0.625 mm"),
                ("maximumGrooveStepover", "0.8 mm"), ("shaftAndHolderMode", "'fail on collision'"),
                ("frontHeight_mode", "'from wcs'"), ("frontHeight_offset", front),
                ("backHeight_mode", "'from wcs'"), ("backHeight_offset", back),
            ):
                oi.parameters.itemByName(key).expression = value
            op = setup.operations.add(oi)
            future = cam.generateToolpath(op)
            start = time.monotonic()
            while not future.isGenerationCompleted and time.monotonic() - start < 25:
                adsk.doEvents()
                time.sleep(0.1)
            row = {"hombro": name, "terminada": future.isGenerationCompleted,
                   "trayectoria": op.hasToolpath, "vigente": op.isToolpathValid,
                   "error": op.error, "aviso": op.warning}
            if op.isToolpathValid:
                measured = cam.getMachiningTime(op, 100, 50, 0)
                row.update({"avance_mm": measured.feedDistance * 10,
                            "rapido_mm": measured.rapidDistance * 10,
                            "avance_s": measured.totalFeedTime})
            results.append(row)
        print(json.dumps({"modelo": "H1-tras-M1", "entrada": "M1-capa9",
                          "rpm": 240, "avance_mm_vuelta": 0.05, "resultados": results}, ensure_ascii=False))
    finally:
        doc.close(False)
