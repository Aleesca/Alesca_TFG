import adsk.core, adsk.fusion, hashlib, json

def run(_context: str):
    app = adsk.core.Application.get()
    source = r'G:\Mi unidad\00_Mecanica\00_TFG\data\cad\Culata.step'
    before = hashlib.sha256(open(source, 'rb').read()).hexdigest()
    manager = app.importManager
    options = manager.createSTEPImportOptions(source)
    if options is None:
        raise RuntimeError('No se pudieron crear opciones STEP')
    document = manager.importToNewDocument(options)
    if document is None:
        raise RuntimeError('No se pudo importar a documento nuevo')
    design = adsk.fusion.Design.cast(app.activeProduct)
    if design is None:
        raise RuntimeError('El documento importado no contiene diseño Fusion')
    inventory = []
    for index in range(design.allComponents.count):
        component = design.allComponents.item(index)
        inventory.append({'componente': component.name, 'cuerpos': component.bRepBodies.count})
    after = hashlib.sha256(open(source, 'rb').read()).hexdigest()
    if before != after:
        raise RuntimeError('La entrada STEP cambió durante la lectura')
    print(json.dumps({'documento': document.name, 'guardado': document.isSaved,
                      'fuente': source, 'sha256_fuente': before, 'fuente_conservada': before == after,
                      'componentes': inventory}, ensure_ascii=False))

