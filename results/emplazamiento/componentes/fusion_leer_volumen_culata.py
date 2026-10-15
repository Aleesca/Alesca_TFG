import adsk.core, adsk.fusion, json

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    if design is None:
        raise RuntimeError('No hay diseño activo')
    matches = [design.allComponents.item(i) for i in range(design.allComponents.count)
               if design.allComponents.item(i).name == 'Culata']
    if len(matches) != 1 or matches[0].bRepBodies.count != 1:
        raise RuntimeError('La selección Culata no identifica un cuerpo único')
    body = matches[0].bRepBodies.item(0)
    values = []
    for label, accuracy in [('High', adsk.fusion.CalculationAccuracy.HighCalculationAccuracy),
                            ('VeryHigh', adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)]:
        props = body.getPhysicalProperties(accuracy)
        values.append({'precision_solicitada': label, 'precision_devuelta': str(props.accuracy),
                       'volumen_cm3': props.volume, 'volumen_mm3': props.volume * 1000.0})
    print(json.dumps({'fusion_version': app.version, 'componente': matches[0].name,
                      'numero_cuerpos': matches[0].bRepBodies.count, 'es_solido': body.isSolid,
                      'caras': body.faces.count, 'volumen_propiedad_cm3': body.volume,
                      'mediciones': values, 'masa_material_original_no_usada': True}, ensure_ascii=False))

