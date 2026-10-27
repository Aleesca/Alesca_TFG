"""CUL-E-02: radios y llano de las ocho cajas. Ejecutar mediante MCP Fusion.

Reconstruye una copia local desde CUL-E-01; no guarda diseños de nube.
Las comparaciones son del nominal, no medidas de piezas o insertos.
"""

import hashlib
import importlib.util
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
SOURCE = "data/cad/entrega/culata-entrega.f3d"
TRACE = "results/definicion-piezas/revision-culata-diseno.json"
OUT = "results/definicion-piezas/radios-culata-fusion.json"
SLUG = "data/cad/estudio/culata-radios-estudio"
INPUT = "data/fabricacion/radios-culata.json"
BLANK = "data/cad/estudio/preforma-culata-estudio.f3d"


def design(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))


def floor_of(body, row):
    p, u = row["plano_fondo_punto_mm"], row["direccion_hacia_cuerpo"]
    candidates = [
        f
        for f in body.faces
        if f.geometry.objectType == adsk.core.Plane.classType()
        and f.boundingBox.minPoint.x * 10 < p[0] < f.boundingBox.maxPoint.x * 10
        and abs(
            abs(sum(a * b for a, b in zip(f.geometry.normal.asArray(), u, strict=True)))
            - 1
        )
        < 1e-6
        and abs(
            sum((f.geometry.origin.asArray()[j] * 10 - p[j]) * u[j] for j in range(3))
        )
        < 1e-5
    ]
    assert len(candidates) == 1
    return candidates[0]


def axis_errors(origin_cm, axis, point_mm, direction):
    """Error de dirección y distancia de una recta al eje nominal, en mm."""
    delta = [a * 10 - b for a, b in zip(origin_cm, point_mm, strict=True)]
    along = sum(a * b for a, b in zip(delta, direction, strict=True))
    radial = math.sqrt(
        sum((a - along * b) ** 2 for a, b in zip(delta, direction, strict=True))
    )
    alignment = abs(abs(sum(a * b for a, b in zip(axis, direction, strict=True))) - 1)
    assert radial < 1e-6 and alignment < 1e-10
    return {"descentrado_mm": radial, "error_paralelismo_1_menos_cos": alignment}


def tangent_circle(edge, first, second):
    """Dos superficies tangentes sobre un círculo completo: 16 normales de control."""
    g = edge.geometry
    assert g.objectType == adsk.core.Circle3D.classType()
    assert abs(edge.length * 10 - 2 * math.pi * g.radius * 10) < 1e-6
    n = g.normal
    basis = adsk.core.Vector3D.create(1, 0, 0)
    if abs(n.dotProduct(basis)) > 0.9:
        basis = adsk.core.Vector3D.create(0, 1, 0)
    v = n.crossProduct(basis)
    v.normalize()
    w = n.crossProduct(v)
    w.normalize()
    error = 0.0
    for i in range(16):
        angle = 2 * math.pi * i / 16
        p = adsk.core.Point3D.create(
            *(
                g.center.asArray()[j]
                + g.radius
                * (math.cos(angle) * v.asArray()[j] + math.sin(angle) * w.asArray()[j])
                for j in range(3)
            )
        )
        ok1, a = first.evaluator.getNormalAtPoint(p)
        ok2, b = second.evaluator.getNormalAtPoint(p)
        assert ok1 and ok2
        a.normalize()
        b.normalize()
        error = max(error, a.crossProduct(b).length)
    assert error < 1e-6
    return {
        "circulo_completo": True,
        "normales_comparadas": 16,
        "max_seno_angulo_normales": error,
    }


def check_originals(app):
    records = []
    for name, comp, path in [
        ("Culata v3", "Culata", "results/definicion-piezas/culata-fusion.json"),
        (
            "Ciguenal v1",
            "Ciguenal v1",
            "results/definicion-piezas/ciguenal-fusion.json",
        ),
    ]:
        doc = next(d for d in app.documents if d.name == name)
        old = json.loads((ROOT / path).read_text(encoding="utf-8"))
        body = next(
            c for c in design(doc).allComponents if c.name == comp
        ).bRepBodies.item(0)
        assert doc.dataFile.id == old["datafile_id"]
        assert doc.dataFile.versionNumber == doc.dataFile.latestVersion.versionNumber
        assert not doc.isModified
        assert body.faces.count == old["faces_count"]
        errors = [0.0, 0.0, 0.0]
        for f, previous in zip(body.faces, old["faces"], strict=True):
            assert f.geometry.objectType.split("::")[-1] == previous["type"]
            errors[0] = max(
                errors[0],
                *(
                    abs(v * 10 - q)
                    for p, before in zip(
                        [f.boundingBox.minPoint, f.boundingBox.maxPoint],
                        previous["bbox_mm"],
                        strict=True,
                    )
                    for v, q in zip(p.asArray(), before, strict=True)
                ),
            )
            errors[1] = max(errors[1], abs(f.area * 100 - previous["area_mm2"]))
            if previous["type"] == "Cylinder":
                errors[2] = max(
                    errors[2], abs(f.geometry.radius * 20 - previous["diameter_mm"])
                )
        assert errors[0] < 1e-6 and errors[1] < 1e-5 and errors[2] < 1e-6
        records.append(
            {
                "documento": doc.name,
                "id": doc.dataFile.id,
                "version": doc.dataFile.versionNumber,
                "ultima": doc.dataFile.latestVersion.versionNumber,
                "revision_cuerpo": body.revisionId,
                "caras": body.faces.count,
                "comparacion": path,
                "version_anterior": old["version"],
                "max_error_bbox_mm_area_mm2_diametro_mm": errors,
                "modificado": doc.isModified,
                "alcance": "Correspondencia numérica de todas las caras; no identidad BRep ni comprobación del ensamblaje.",
            }
        )
    return records


def check_access(d, body, rows, radius):
    """Repite acceso y apoyos sobre la revisión; herramienta ideal con punta redondeada."""
    path = ROOT / "scripts/fusion_estudio_fabricacion.py"
    spec = importlib.util.spec_from_file_location("estudio_acceso_radios", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    old = json.loads(
        (ROOT / "results/definicion-piezas/estudio-fabricacion-fusion.json").read_text(
            encoding="utf-8"
        )
    )
    setup = old["amarres_culata"][-1]
    contacts = setup["contactos"] + setup["contrapuntos_apriete"]
    for contact in contacts:
        m.planar_contact(body, contact["punto_mm"], contact["normal_exterior"], 6)
    shoes = [
        m.tool(c["punto_mm"], m.add(c["punto_mm"], c["normal_exterior"], 20), 6)
        for c in contacts
    ]
    result = []
    for row in rows:
        origin = row["eje_origen_mm"]
        u = row["direccion_hacia_cuerpo"]
        at_z = lambda z, o=origin, v=u: m.add(o, v, (z - o[2]) / v[2])
        shaft = m.tool(at_z(-20), at_z(55), 2.9)
        holder = m.tool(at_z(-75), at_z(-20), 10)
        for tool in [shaft, holder]:
            assert m.intersect(tool, body).faces.count == 0
            assert all(m.intersect(tool, shoe).faces.count == 0 for shoe in shoes)
        floor = row["plano_fondo_punto_mm"]
        end = m.add(floor, u, -0.001)
        cutter = d.rootComponent.bRepBodies.add(
            m.tool(
                m.add(floor, u, -35), end, row["diametro_caja_estudio_mm"] / 2 - 0.001
            )
        )
        circles = [
            e
            for e in cutter.edges
            if e.geometry.objectType == adsk.core.Circle3D.classType()
            and max(
                abs(a * 10 - b)
                for a, b in zip(e.geometry.center.asArray(), end, strict=True)
            )
            < 1e-5
        ]
        assert len(circles) == 1
        coll = adsk.core.ObjectCollection.create()
        coll.add(circles[0])
        fs = d.rootComponent.features.filletFeatures
        inp = fs.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(
            coll, adsk.core.ValueInput.createByReal(radius / 10), False
        )
        fs.add(inp)
        shape = adsk.fusion.TemporaryBRepManager.get().copy(cutter)
        cutter.deleteMe()
        assert m.intersect(shape, body).faces.count == 0, (
            "Cortador redondeado",
            row["eje"],
        )
        assert all(m.intersect(shape, shoe).faces.count == 0 for shoe in shoes)
        result.append(
            {
                "eje": row["eje"],
                "vastago_58_y_portaherramientas20_libres": True,
                "cortador_caja_con_radio_mm": radius,
                "holgura_numerica_mm": 0.001,
                "cortador_caja_libre": True,
                "sin_choque_con_apoyos_y_cierres": True,
            }
        )
    assert d.rootComponent.bRepBodies.count == 1
    return {
        "montaje": setup["montaje"],
        "contactos_recomprobados": len(contacts),
        "cajas": result,
        "limite": "Envolventes ideales de acceso; no herramienta comercial ni CAM completo. Holgura de 0.001 mm es solo numérica.",
    }


def run(_context: str):
    app = adsk.core.Application.get()
    params = json.loads((ROOT / INPUT).read_text(encoding="utf-8"))
    outer_radius = params["radio_exterior_nominal_mm"]
    inner_radius = params["radio_interior_nominal_mm"]
    nominal_width = params["anillo_antes_de_radios_mm"] - outer_radius - inner_radius
    revisions = check_originals(app)
    im = app.importManager
    doc = im.importToNewDocument(
        im.createFusionArchiveImportOptions(str(ROOT / SOURCE))
    )
    doc.name = "CUL-E-02 radios de estudio"
    d = design(doc)
    body = d.rootComponent.bRepBodies.item(0)
    rows = json.loads((ROOT / TRACE).read_text(encoding="utf-8"))["interfaces"]
    assert len(rows) == 8 and body.faces.count == 801
    initial = []
    for row in rows:
        f = floor_of(body, row)
        radii = sorted(e.geometry.radius * 10 for e in f.edges)
        assert math.isclose(
            radii[1] - radii[0], params["anillo_antes_de_radios_mm"], abs_tol=1e-6
        )
        initial.append({"eje": row["eje"], "radios_bordes_mm": radii})
    for outer, radius in [(True, outer_radius), (False, inner_radius)]:
        edges = adsk.core.ObjectCollection.create()
        for row in rows:
            f = floor_of(body, row)
            edges.add((max if outer else min)(f.edges, key=lambda e: e.geometry.radius))
        assert edges.count == 8
        features = d.rootComponent.features.filletFeatures
        inp = features.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(
            edges, adsk.core.ValueInput.createByReal(radius / 10), False
        )
        features.add(inp)
        assert body.isSolid and body.lumps.count == 1
    ids = {f.tempId: i for i, f in enumerate(body.faces)}
    measured = []
    for row in rows:
        f = floor_of(body, row)
        assert f.loops.count == 2 and f.edges.count == 2
        circles = sorted(f.edges, key=lambda e: e.geometry.radius)
        radii = [e.geometry.radius * 10 for e in circles]
        centers = [e.geometry.center.asArray() for e in circles]
        assert max(abs(a - b) * 10 for a, b in zip(*centers, strict=True)) < 1e-6
        assert (
            max(
                abs(a * 10 - b)
                for a, b in zip(centers[0], row["plano_fondo_punto_mm"], strict=True)
            )
            < 1e-6
        )
        adjacent = []
        for edge, expected in zip(circles, [inner_radius, outer_radius], strict=True):
            assert edge.geometry.objectType == adsk.core.Circle3D.classType()
            assert (
                abs(edge.length * 10 - 2 * math.pi * edge.geometry.radius * 10) < 1e-6
            )
            neighbors = [n for n in edge.faces if n.tempId != f.tempId]
            assert (
                len(neighbors) == 1
                and neighbors[0].geometry.objectType == adsk.core.Torus.classType()
            )
            torus = neighbors[0]
            assert abs(torus.geometry.minorRadius * 10 - expected) < 1e-6
            p, u = row["plano_fondo_punto_mm"], row["direccion_hacia_cuerpo"]
            circle_axis = axis_errors(
                edge.geometry.center.asArray(), edge.geometry.normal.asArray(), p, u
            )
            torus_axis = axis_errors(
                torus.geometry.origin.asArray(), torus.geometry.axis.asArray(), p, u
            )
            assert (
                abs(torus.geometry.majorRadius * 10 - edge.geometry.radius * 10) < 1e-6
            )
            offset = sum(
                (a * 10 - b) * c
                for a, b, c in zip(torus.geometry.origin.asArray(), p, u, strict=True)
            )
            assert abs(abs(offset) - expected) < 1e-6
            walls = [
                (e, n)
                for e in torus.edges
                for n in e.faces
                if n.tempId != torus.tempId
                and n.geometry.objectType == adsk.core.Cylinder.classType()
            ]
            assert len(walls) == 1
            wall_edge, wall = walls[0]
            wall_axis = axis_errors(
                wall.geometry.origin.asArray(), wall.geometry.axis.asArray(), p, u
            )
            wall_radius = row["diametro_caja_estudio_mm"] / 2
            if expected == inner_radius:
                wall_radius -= params["anillo_antes_de_radios_mm"]
            assert abs(wall.geometry.radius * 10 - wall_radius) < 1e-6
            adjacent.append(
                {
                    "cara": ids[torus.tempId],
                    "token": torus.entityToken,
                    "radio_menor_mm": torus.geometry.minorRadius * 10,
                    "radio_mayor_mm": torus.geometry.majorRadius * 10,
                    "eje_circulo": circle_axis,
                    "eje_toro": torus_axis,
                    "tangencia_fondo_toro": tangent_circle(edge, f, torus),
                    "cara_pared": ids[wall.tempId],
                    "token_pared": wall.entityToken,
                    "diametro_pared_mm": wall.geometry.radius * 20,
                    "eje_pared": wall_axis,
                    "tangencia_toro_pared": tangent_circle(wall_edge, torus, wall),
                }
            )
        width = radii[1] - radii[0]
        assert abs(width - nominal_width) < 1e-6
        assert abs(f.area * 100 - math.pi * (radii[1] ** 2 - radii[0] ** 2)) < 1e-5
        measured.append(
            {
                "eje": row["eje"],
                "familia": "escape" if row["eje"] <= 4 else "admision",
                "diametro_caja_mm": row["diametro_caja_estudio_mm"],
                "punto_fondo_mm": row["plano_fondo_punto_mm"],
                "direccion": row["direccion_hacia_cuerpo"],
                "cara_fondo": ids[f.tempId],
                "token_fondo": f.entityToken,
                "radios_limites_llano_mm": radii,
                "llano_continuo_mm": width,
                "circunferencia_completa": True,
                "lazos": f.loops.count,
                "area_llano_mm2": f.area * 100,
                "transiciones": adjacent,
                "criterio_nominal_035_satisfecho": width
                >= params["aceptacion"]["llano_continuo_min_mm"],
            }
        )
    blank_doc = im.importToNewDocument(
        im.createFusionArchiveImportOptions(str(ROOT / BLANK))
    )
    blank = design(blank_doc).rootComponent.bRepBodies.item(0)
    tm = adsk.fusion.TemporaryBRepManager.get()
    diff = tm.copy(body)
    assert tm.booleanOperation(
        diff, blank, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )
    assert diff.faces.count == 0
    blank_doc.close(False)
    doc.activate()
    body.name = f"CUL-E-02 R exterior {outer_radius} interior {inner_radius} llano {nominal_width} nominal"
    access = check_access(d, body, rows, outer_radius)
    exports = []
    for suffix in [".f3d", ".step"]:
        path = ROOT / (SLUG + suffix)
        em = d.exportManager
        opts = (
            em.createFusionArchiveExportOptions(str(path), d.rootComponent)
            if suffix == ".f3d"
            else em.createSTEPExportOptions(str(path), d.rootComponent)
        )
        assert em.execute(opts)
        imported = im.importToNewDocument(
            im.createFusionArchiveImportOptions(str(path))
            if suffix == ".f3d"
            else im.createSTEPImportOptions(str(path))
        )
        bodies = [b for c in design(imported).allComponents for b in c.bRepBodies]
        assert len(bodies) == 1 and bodies[0].isSolid
        for a, b in [(body, bodies[0]), (bodies[0], body)]:
            diff = tm.copy(a)
            assert tm.booleanOperation(
                diff, b, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            assert diff.faces.count == 0
        exports.append(
            {"archivo": SLUG + suffix, "diferencia_bidireccional_vacia": True}
        )
        imported.close(False)
    doc.activate()
    images = []
    for row in [measured[0], measured[4]]:
        p = row["punto_fondo_mm"]
        u = row["direccion"]
        cam = app.activeViewport.camera
        target = [p[0] + row["radios_limites_llano_mm"][1] - 0.2, p[1], p[2]]
        cam.target = adsk.core.Point3D.create(*(v / 10 for v in target))
        cam.eye = adsk.core.Point3D.create(
            *((target[j] - 20 * u[j]) / 10 for j in range(3))
        )
        cam.upVector = adsk.core.Vector3D.create(0, u[2], -u[1])
        cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        cam.viewExtents = 0.4
        cam.isSmoothTransition = False
        app.activeViewport.camera = cam
        app.activeViewport.refresh()
        adsk.doEvents()
        path = f"results/definicion-piezas/vistas/radios-{row['familia']}.png"
        assert app.activeViewport.saveAsImageFile(str(ROOT / path), 1400, 900)
        images.append(path)
    paths = [
        INPUT,
        SOURCE,
        TRACE,
        "scripts/fusion_radios_culata.py",
        BLANK,
        "results/definicion-piezas/culata-fusion.json",
        "results/definicion-piezas/ciguenal-fusion.json",
        "results/definicion-piezas/estudio-fabricacion-fusion.json",
        "scripts/fusion_estudio_fabricacion.py",
    ]
    paths += [e["archivo"] for e in exports] + images
    result = {
        "revision": "CUL-E-02 revisión 1 de estudio",
        "fecha_utc": datetime.now(UTC).isoformat(),
        "fusion_version": app.version,
        "originales_vigentes": revisions,
        "documento": doc.name,
        "revision_cuerpo": body.revisionId,
        "solido": body.isSolid,
        "lumps": body.lumps.count,
        "caras": body.faces.count,
        "antes": initial,
        "interfaces": measured,
        "parametros": params,
        "acceso_y_apoyos": access,
        "exportaciones": exports,
        "vistas": images,
        "preforma_contiene_revision": True,
        "limites": [
            "Medición de nominal CAD, no pieza física.",
            "No define ajuste, retención ni conjugado.",
            "Continuidad por dos círculos completos coaxiales, área anular y dos lazos; todas las ocho cajas se comprueban.",
            "Coaxialidad de fondo, toros y paredes cilíndricas comprobada por eje; tangencia en ambas uniones por geometría analítica y 16 normales sobre cada círculo completo.",
            "Acceso ideal y contactos de guías/cajas se repiten sobre esta revisión; no constituye un programa CAM ni rigidez demostrada.",
            "Radio exterior máximo de estudio 0.10 mm e interior máximo 0.05 mm dejan llano mínimo 0.35 mm con anillo previo 0.50 mm; medir el llano directamente.",
        ],
        "huellas_sha256": {
            p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths
        },
    }
    (ROOT / OUT).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "resultado": OUT,
                "solido": body.isSolid,
                "caras": body.faces.count,
                "llanos_mm": [r["llano_continuo_mm"] for r in measured],
                "originales": revisions,
            },
            ensure_ascii=False,
        )
    )
