"""Vistas del cuerpo seleccionado, con visibilidad y cámara restauradas al final.

Ejecutar mediante el MCP de Fusion, featureType=script. No guarda documentos.
"""
import adsk.core
import adsk.fusion
import json
from pathlib import Path

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    original_document = app.activeDocument
    folder = ROOT/'results/definicion-piezas/vistas'
    folder.mkdir(parents=True, exist_ok=True)
    for doc in app.documents:
        if doc.name not in ('Culata v2', 'Ciguenal v1'):
            continue
        doc.activate()
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        occurrences = list(design.rootComponent.occurrences)
        state = [(o,o.isLightBulbOn) for o in occurrences]
        camera = app.activeViewport.camera
        try:
            if doc.name == 'Culata v2':
                for o in occurrences:
                    o.isLightBulbOn = o.component.name == 'Culata'
            views = [('iso',adsk.core.ViewOrientations.IsoTopRightViewOrientation),
                     ('inferior',adsk.core.ViewOrientations.BottomViewOrientation),
                     ('superior',adsk.core.ViewOrientations.TopViewOrientation)]
            name = 'culata' if doc.name == 'Culata v2' else 'ciguenal'
            if name == 'ciguenal':
                views.append(('frontal',adsk.core.ViewOrientations.FrontViewOrientation))
            for label, orientation in views:
                c=app.activeViewport.camera
                c.viewOrientation=orientation
                c.cameraType=adsk.core.CameraTypes.OrthographicCameraType
                c.isSmoothTransition=False
                c.isFitView=True
                app.activeViewport.camera=c
                app.activeViewport.refresh()
                path=folder/(name+'-'+label+'.png')
                assert app.activeViewport.saveAsImageFile(str(path),1800,950)
                print(str(path))
        finally:
            for o,visible in state:
                o.isLightBulbOn=visible
            app.activeViewport.camera=camera
        print(json.dumps({'document':doc.name,'modified_after_view':doc.isModified}))
    original_document.activate()
