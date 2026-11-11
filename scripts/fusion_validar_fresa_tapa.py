"""Ejecutar en Fusion con tapa-planeado.stp activo; solo cuerpos transitorios."""

import json
import math

import adsk.core
import adsk.fusion


def run(_context: str):
    design = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    manager = adsk.fusion.TemporaryBRepManager.get()
    source = [
        body
        for occurrence in design.rootComponent.allOccurrences
        for body in occurrence.bRepBodies
    ]
    assert any(
        o.component.name == "R245-160Q40-12H"
        for o in design.rootComponent.allOccurrences
    )
    results = []
    for radius in (90, 100):
        volumes = []
        for angle in range(0, 360, 30):
            radians = math.radians(angle)
            x = -114.1 + radius * math.cos(radians)
            y = -50.969634 + radius * math.sin(radians)
            total = 0
            for original in source:
                matrix = adsk.core.Matrix3D.create()
                matrix.setToRotation(
                    math.pi,
                    adsk.core.Vector3D.create(1, 0, 0),
                    adsk.core.Point3D.create(0, 0, 0),
                )
                matrix.translation = adsk.core.Vector3D.create(
                    x / 10, y / 10, (82.141 - 65.6549715523898) / 10
                )
                body = manager.copy(original)
                assert manager.transform(body, matrix)
                jaw = manager.createCylinderOrCone(
                    adsk.core.Point3D.create(-11.41, -5.0969634, 8.06411791497615),
                    0.6,
                    adsk.core.Point3D.create(-11.41, -5.0969634, 6.06411791497615),
                    0.6,
                )
                assert manager.booleanOperation(
                    body, jaw, adsk.fusion.BooleanTypes.IntersectionBooleanType
                )
                total += body.volume
            volumes.append(total)
        results.append(
            {
                "radius_mm": radius,
                "poses": len(volumes),
                "colliding_poses": sum(v > 1e-8 for v in volumes),
                "max_intersection_cm3": max(volumes),
            }
        )
    print(json.dumps(results))
