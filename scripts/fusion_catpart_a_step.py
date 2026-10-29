"""Convierte por lotes los CATPart de «CAD - Piezas» a STEP, desde Fusion.

Fusion no lee CATPart desde el disco: `ImportManager` no ofrece importador
CATIA y `Documents.open` solo abre archivos de la nube. El script sube cada
CATPart a la carpeta `_catpart-a-step` del proyecto activo, espera la
traducción, abre el documento resultante y exporta el STEP junto al CATPart.
El CATPart se retira solo cuando el STEP se ha escrito; no se guarda ningún
documento de Fusion.

Ejecutar dentro de Fusion (Tools > Add-Ins > Scripts) o con el MCP de Fusion,
featureType=script. Volver a ejecutarlo reutiliza lo ya subido y omite los STEP
que ya existan. Los CATProduct quedan fuera: su traducción exige subir también
las piezas referenciadas como ensamblaje (`DataFolder.uploadAssembly`).
"""
import adsk.core
import adsk.fusion
import time
from pathlib import Path

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')
ORIGEN = ROOT / 'data/cad/CAD - Piezas'
CARPETA_NUBE = '_catpart-a-step'
ESPERA_MAXIMA_S = 900
SOLO = ()
RETIRAR_ORIGEN = 'borrar'


def archivos_locales():
    filtro = {nombre.lower() for nombre in SOLO}
    return [ruta for ruta in sorted(ORIGEN.iterdir())
            if ruta.is_file() and ruta.suffix.lower() == '.catpart'
            and (not filtro or ruta.stem.lower() in filtro)]


def carpeta_nube(raiz):
    existente = raiz.dataFolders.itemByName(CARPETA_NUBE)
    if existente:
        return existente
    creada = raiz.dataFolders.add(CARPETA_NUBE)
    if not creada:
        raise RuntimeError('no se pudo crear la carpeta de nube ' + CARPETA_NUBE)
    return creada


def subir(carpeta, ruta):
    """Sube el archivo o reutiliza el de la nube si ya tiene el mismo nombre.

    El archivo traducido pierde la extensión original, así que se compara el
    nombre sin extensión.
    """
    for i in range(carpeta.dataFiles.count):
        archivo = carpeta.dataFiles.item(i)
        if Path(archivo.name).stem.lower() == ruta.stem.lower():
            return archivo
    futuro = carpeta.uploadFile(str(ruta))
    if not futuro:
        raise RuntimeError('no se pudo iniciar la subida')
    while futuro.uploadState == adsk.core.UploadStates.UploadProcessing:
        adsk.doEvents()
        time.sleep(0.5)
    if futuro.uploadState != adsk.core.UploadStates.UploadFinished or not futuro.dataFile:
        raise RuntimeError('la subida falló')
    return futuro.dataFile


def esperar_traduccion(archivo):
    inicio = time.time()
    while not archivo.isComplete:
        if time.time() - inicio > ESPERA_MAXIMA_S:
            raise RuntimeError('traducción sin terminar tras %d s; revisa la carpeta %s'
                               % (ESPERA_MAXIMA_S, CARPETA_NUBE))
        adsk.doEvents()
        time.sleep(1)


def exportar(app, archivo, salida):
    documento = app.documents.open(archivo, False)
    if not documento:
        raise RuntimeError('no se pudo abrir el documento traducido')
    try:
        diseno = adsk.fusion.Design.cast(documento.products.itemByProductType('DesignProductType'))
        if not diseno:
            raise RuntimeError('no contiene un diseño 3D')
        if diseno.rootComponent.bRepBodies.count == 0 and diseno.rootComponent.occurrences.count == 0:
            raise RuntimeError('el diseño no tiene geometría')
        exportador = diseno.exportManager
        opciones = exportador.createSTEPExportOptions(str(salida), diseno.rootComponent)
        if not exportador.execute(opciones):
            raise RuntimeError('falló la exportación STEP')
        if not salida.exists() or salida.stat().st_size == 0:
            raise RuntimeError('el STEP no se escribió')
    finally:
        documento.close(False)


def retirar(ruta):
    if RETIRAR_ORIGEN == 'borrar':
        ruta.unlink()
    elif RETIRAR_ORIGEN == 'mover':
        respaldo = ORIGEN / '_catpart'
        respaldo.mkdir(exist_ok=True)
        ruta.replace(respaldo / ruta.name)


def run(_context: str = ''):
    app = adsk.core.Application.get()
    ui = app.userInterface
    proyecto = app.data.activeProject
    if not proyecto:
        ui.messageBox('Activa un proyecto en el panel de datos de Fusion y vuelve a ejecutar.')
        return
    archivos = archivos_locales()
    if not archivos:
        ui.messageBox('No hay archivos que convertir en ' + str(ORIGEN))
        return
    carpeta = carpeta_nube(proyecto.rootFolder)
    convertidos, omitidos, errores = 0, 0, []
    for ruta in archivos:
        salida = ruta.with_suffix('.step')
        if salida.exists():
            omitidos += 1
            print('omitido', ruta.name)
            continue
        try:
            archivo = subir(carpeta, ruta)
            esperar_traduccion(archivo)
            exportar(app, archivo, salida)
            retirar(ruta)
            convertidos += 1
            print('convertido', ruta.name, '->', salida.name)
        except Exception as error:
            errores.append(ruta.name + ': ' + str(error))
            print('error', ruta.name, error)
        adsk.doEvents()
    resumen = ('Conversión CATPart a STEP finalizada.\n\n'
               'Convertidos: %d\nOmitidos: %d\nErrores: %d\n\nDestino: %s'
               % (convertidos, omitidos, len(errores), ORIGEN))
    if errores:
        resumen += '\n\n' + '\n'.join(errores[:10])
    print(resumen)
    ui.messageBox(resumen)
