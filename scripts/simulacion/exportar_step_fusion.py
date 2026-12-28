"""Se ejecuta dentro de Fusion. Exporta a STEP los modelos que usa el visor.

Fusion no lee el entorno del repositorio: la raíz se deduce de la ubicación del archivo.
"""

import json
from pathlib import Path

import adsk.core
import adsk.fusion

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "build/maquinas/step"


def run(_contexto):
    app = adsk.core.Application.get()
    importador = app.importManager
    DESTINO.mkdir(parents=True, exist_ok=True)
    fichas = json.loads((RAIZ / "visor/maquinas.json").read_text(encoding="utf-8"))
    for origen in sorted((RAIZ / "data/maquinaria-3d").glob("*/fusion/*.f3d")):
        if origen.stem not in fichas:
            continue
        documento = importador.importToNewDocument(
            importador.createFusionArchiveImportOptions(str(origen))
        )
        diseno = adsk.fusion.Design.cast(documento.products.itemByProductType("DesignProductType"))
        exportador = diseno.exportManager
        opciones = exportador.createSTEPExportOptions(
            str(DESTINO / f"{origen.stem}.step"), diseno.rootComponent
        )
        if not exportador.execute(opciones):
            raise RuntimeError(f"No se pudo exportar {origen.stem}")
        documento.close(False)
        print(origen.stem)
