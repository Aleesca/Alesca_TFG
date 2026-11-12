"""Contrasta cuatro pares en una importación temporal fresca del STEP.

Ejecutar por MCP Fusion; no modifica geometría. Los índices solo son válidos
en esta importación. La salida es evidencia nominal, sin U ni mínimo global.
"""
import hashlib
import json
import adsk.core
import adsk.fusion

STEP = r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\ciguenal-estudio.step"
SHA = "ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44"
PARES = [(18, 96, 103), (12, 112, 125), (6, 140, 147), (0, 156, 163)]


def run(_context: str):
    with open(STEP, 'rb') as stream:
        assert hashlib.sha256(stream.read()).hexdigest() == SHA
    app = adsk.core.Application.get()
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    assert body.faces.count == 176 and abs(body.volume-3552.02949865006) < 1e-6
    report = {'sha256_step': SHA, 'fusion_version': app.version,
              'tolerancia_punto_mm': app.pointTolerance*10, 'pares': []}
    manager = adsk.fusion.TemporaryBRepManager.get()
    for i, j, mouth in PARES:
        a, b = body.faces.item(i), body.faces.item(j)
        assert a.geometry.objectType == adsk.core.Cylinder.classType()
        assert b.geometry.objectType == adsk.core.Torus.classType()
        assert any(f.tempId == body.faces.item(mouth).tempId for e in a.edges for f in e.faces)
        r = app.measureManager.measureMinimumDistance(a, b)
        assert r is not None
        p, q = r.positionOne, r.positionTwo
        copied = app.measureManager.measureMinimumDistance(manager.copy(a), manager.copy(b))
        assert copied is not None
        direction = p.vectorTo(q)
        length2 = direction.dotProduct(direction)
        line = adsk.core.InfiniteLine3D.create(p, direction)
        hits = []
        count = 0
        for k, face in enumerate(body.faces):
            points = line.intersectWithSurface(face.geometry)
            if points is None:
                raise RuntimeError('Intersección indeterminada en cara '+str(k))
            count += 1
            for h in points:
                t = p.vectorTo(h).dotProduct(direction)/length2
                if 0 < t < 1 and face.isPointOnFace(h, app.pointTolerance):
                    hits.append({'cara': k, 't': t, 'xyz_mm': [v*10 for v in h.asArray()],
                                 'distancia_extremo_mm': min(t, 1-t)*r.value*10})
        okp, uvp = a.evaluator.getParameterAtPoint(p)
        okq, uvq = b.evaluator.getParameterAtPoint(q)
        if not okp or not okq:
            raise RuntimeError('No se pudieron recuperar los parámetros UV')
        okrp, rp = a.evaluator.getPointAtParameter(uvp)
        okrq, rq = b.evaluator.getPointAtParameter(uvq)
        if not okrp or not okrq:
            raise RuntimeError('No se pudieron reconstruir los puntos UV')
        mid = adsk.core.Point3D.create(*[(x+y)/2 for x,y in zip(p.asArray(), q.asArray())])
        report['pares'].append({'caras': [i,j], 'boca_adyacente': mouth,
            'distancia_mm': r.value*10, 'distancia_copias_mm': copied.value*10,
            'distancia_xyz_mm': p.distanceTo(q)*10,
            'p_mm': [v*10 for v in p.asArray()], 'q_mm': [v*10 for v in q.asArray()],
            'pertenencia': [a.isPointOnFace(p, app.pointTolerance), b.isPointOnFace(q, app.pointTolerance)],
            'parametros_en_cara': [okp and a.evaluator.isParameterOnFace(uvp), okq and b.evaluator.isParameterOnFace(uvq)],
            'residuos_reconstruccion_uv_mm': [p.distanceTo(rp)*10, q.distanceTo(rq)*10],
            'cilindro': {'radio_mm': a.geometry.radius*10, 'origen_mm': [v*10 for v in a.geometry.origin.asArray()], 'eje': a.geometry.axis.asArray()},
            'toro': {'radio_mayor_mm': b.geometry.majorRadius*10, 'radio_menor_mm': b.geometry.minorRadius*10, 'origen_mm': [v*10 for v in b.geometry.origin.asArray()], 'eje': b.geometry.axis.asArray()},
            'superficies_intersectadas': count, 'intersecciones_segmento_abierto': hits,
            'contencion_punto_medio': str(body.pointContainment(mid))})
    report['limite'] = 'Cuatro pares nominales; no mínimo de la red. Intersecciones del mismo kernel, sin cota de error, pueden incluir ruido en extremos. No certifica continuidad ni U.'
    print(json.dumps(report, ensure_ascii=False))
