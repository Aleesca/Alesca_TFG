"""Programa el ciclo de corte de TAP-01 en Fusion Manufacture y lo contrasta con la receta.

Ejecutar en Fusion MCP como script (definir TFG_ROOT si el repositorio no está en
~/Projects/00_TFG). Abre un documento nuevo sin guardar. El montaje gira 180° en X para que
la herramienta entre por Z+; el NC tiene Y y Z con signo contrario a los de la receta.
Fusion calcula entradas, enlaces y tiempos, y el NC se compara punto a punto con la receta. Su
API no expone el simulador, así que las interferencias con el útil se comprueban en evaluar_util_tap01_fusion.py.
"""

import json
import math
import os
import re
import sys
import tempfile
import time
from itertools import pairwise
from pathlib import Path

import adsk.cam
import adsk.core
import adsk.fusion

# Envolventes de comprobar_compatibilidad_fabricacion.py, que aquí no se puede importar sin OCP.
BARRA_VUELO, CABEZAL_RADIO, CABEZAL_LARGO = 31.0, 16.0, 55.0
FRESA_LARGO, ARBOL_RADIO, ARBOL_LARGO = 63.0, 42.5, 60.0

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")


def run(_context):
    """Emite las operaciones con su tiempo y el desvío del NC."""
    anterior = list(sys.path)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ROOT / "scripts" / p) for p in ("infra", "fabricacion")]
    try:
        print(json.dumps(_programar(), ensure_ascii=False))
    finally:
        sys.path[:] = anterior


def _programar():
    """Monta preforma, pieza y herramientas, y genera las trayectorias del ciclo."""
    import calcular_ciclo_tapa as ciclo
    from _comun import ENTREGA_TAPA, PREFORMA_TAPA

    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    raiz = design.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    origen = adsk.core.Point3D.create(0, 0, 0)

    def pieza(ruta, nombre):
        app.importManager.importToTarget(app.importManager.createSTEPImportOptions(str(ruta)), raiz)
        o = raiz.occurrences.item(raiz.occurrences.count - 1) if raiz.occurrences.count else None
        solido = tbm.copy(
            o.bRepBodies.item(0) if o else raiz.bRepBodies.item(raiz.bRepBodies.count - 1)
        )
        giro = adsk.core.Matrix3D.create()
        giro.setToRotation(math.radians(8 + 180), adsk.core.Vector3D.create(1, 0, 0), origen)
        tbm.transform(solido, giro)
        if o:
            o.deleteMe()
        cuerpo = raiz.bRepBodies.add(solido)
        cuerpo.name = nombre
        return cuerpo

    stock, acabada = pieza(PREFORMA_TAPA, "preforma"), pieza(ENTREGA_TAPA, "tapa")

    def punto(x, y, z):
        return adsk.core.Point3D.create(x / 10, -y / 10, -z / 10)

    base, arco = ciclo.calcular(), ciclo.calcular_arco_abierto()
    j1, radio = base["centro_arco_xy_mm"], arco["radio_arco_mm"]
    boceto = raiz.sketches.add(raiz.xYConstructionPlane)
    curvas = boceto.sketchCurves
    z = ciclo.PLANO_CORTE
    rectas = [
        curvas.sketchLines.addByTwoPoints(punto(*a, z), punto(*b, z))
        for a, b in arco["lineas_planeado_xy_mm"]
    ]
    semi = curvas.sketchArcs.addByThreePoints(
        punto(j1[0] + radio, j1[1], z),
        punto(j1[0], j1[1] + radio, z),
        punto(j1[0] - radio, j1[1], z),
    )
    a, b = arco["segmento_tras_traslado_xy_mm"]
    residual = curvas.sketchLines.addByTwoPoints(punto(*a, z), punto(*b, z))

    app.userInterface.workspaces.itemById("CAMEnvironment").activate()
    cam = adsk.cam.CAM.cast(app.activeDocument.products.itemByProductType("CAMProductType"))
    entrada = cam.setups.createInput(adsk.cam.OperationTypes.MillingOperation)
    entrada.models = [acabada]
    entrada.name = "TAP-01"
    entrada.stockMode = adsk.cam.SetupStockModes.SolidStock
    entrada.stockSolids = [stock]
    montaje = cam.setups.add(entrada)

    def fijar(op, **valores):
        for nombre, expresion in valores.items():
            parametro = op.parameters.itemByName(nombre)
            if parametro is None:
                raise RuntimeError(f"Falta el parámetro {nombre}")
            parametro.expression = str(expresion)

    fijar(montaje, wcs_origin_mode="'modelOrigin'")

    def herramienta(numero, tipo, geometria, porta, rpm, avance):
        """Porta como cilindro de la envolvente (diámetro, largo) a partir del vuelo LB."""
        diametro, largo = porta
        vuelo = geometria["LB"]
        geometria |= {"OAL": vuelo, "shoulder-length": geometria["LCF"], "HAND": True, "CSP": False}
        geometria["assemblyGaugeLength"] = vuelo + largo
        return adsk.cam.Tool.createFromJson(
            json.dumps(
                {
                    "type": tipo,
                    "unit": "millimeters",
                    "description": f"TAP-01 T{numero}",
                    "geometry": geometria,
                    "post-process": {"number": numero, "live": True},
                    "holder": {
                        "type": "holder",
                        "unit": "millimeters",
                        "description": "envolvente",
                        "gaugeLength": largo,
                        "segments": [
                            {
                                "height": largo,
                                "lower-diameter": diametro,
                                "upper-diameter": diametro,
                            }
                        ],
                    },
                    "start-values": {
                        "presets": [
                            {"name": "estudio", "n": rpm, "n_ramp": rpm, "tool-coolant": "flood"}
                            | dict.fromkeys(
                                ("v_f", "v_f_leadIn", "v_f_leadOut", "v_f_plunge", "v_f_ramp"),
                                avance,
                            )
                            | {"v_f_transition": avance, "v_f_retract": avance}
                        ]
                    },
                }
            )
        )

    def alturas(superior, inferior=None):
        planos = {"clearance": ciclo.PLANO_RAPIDO, "retract": ciclo.PLANO_RAPIDO, "feed": superior}
        if inferior is not None:
            planos |= {"top": superior, "bottom": inferior}
        return {f"{k}Height_mode": "'from wcs'" for k in planos} | {
            f"{k}Height_offset": f"{-v}mm" for k, v in planos.items()
        }

    def operacion(estrategia, nombre, util, **parametros):
        datos_op = montaje.operations.createInput(estrategia)
        datos_op.tool = util
        op = montaje.operations.add(datos_op)
        op.name = nombre
        fijar(op, **parametros)
        return op

    ejes = base["ejes_xy_mm"]
    z0, z1 = ciclo.MANDRINADO_Z
    for i, d in enumerate(ciclo.DIAMETROS_MANDRINADO_MM):
        orden = ejes[::-1] if i % 2 else ejes
        avance = ciclo.avance_mandrinado(d)
        util = herramienta(
            i + 1,
            "boring bar",
            {
                "DC": d,
                "LCF": 12.5,
                "LB": BARRA_VUELO,
                "SFDM": 6.0,
                "NOF": 1,
                "shoulder-diameter": d,
            },
            (2 * CABEZAL_RADIO, CABEZAL_LARGO),
            avance / 0.05,
            avance,
        )
        op = operacion(
            "drill",
            f"mandrinado_{d:g}",
            util,
            holeMode="'selection-points'",
            cycleType="'drilling'",
            holeToolpathOrder="'order-selected'",
            **alturas(z0, z1),
        )
        op.parameters.itemByName("holePoints").value.value = [
            boceto.sketchPoints.add(punto(x, y, z)) for x, y in orden
        ]

    corte = base["corte_planeado"]
    fresa = herramienta(
        4,
        "bull nose end mill",
        {
            "DC": corte["dcx_mm"],
            "RE": corte["ic_mm"] / 2,
            "LCF": corte["ic_mm"] / 2,
            "LB": FRESA_LARGO,
            "SFDM": corte["dc_mm"],
            "NOF": corte["plaquitas"],
            "shoulder-diameter": corte["dcx_mm"],
        },
        (2 * ARBOL_RADIO, ARBOL_LARGO),
        corte["n_rpm"],
        corte["vf_mm_min"],
    )
    for i, curva in enumerate([*rectas, semi, residual], 1):
        op = operacion(
            "trace",
            "planeado_residual" if curva == residual else f"planeado_{i}",
            fresa,
            stockToLeave="0mm",
            doLeadIn="false",
            doLeadOut="false",
            **alturas(z - ciclo.ENTRADA_AVANCE_MM),
        )
        trazado = op.parameters.itemByName("curves").value
        seleccion = trazado.getCurveSelections()
        cadena = seleccion.createNewChainSelection()
        cadena.isOpen = True
        cadena.inputGeometry = [curva]
        # Fusion guarda los arcos en sentido antihorario; la receta entra por +X.
        cadena.isReverted = curva == semi
        trazado.applyCurveSelections(seleccion)

    generacion = cam.generateAllToolpaths(False)
    limite = time.monotonic() + 50
    while not generacion.isGenerationCompleted or any(
        op.isGenerating or not op.hasToolpath for op in montaje.operations
    ):
        if time.monotonic() > limite:
            raise RuntimeError("Fusion no terminó de generar las trayectorias")
        adsk.doEvents()

    # La API devuelve el rápido en centímetros por segundo.
    rapido = ciclo.RAPIDO_MM_MIN / 600
    resumen = {}
    for op in montaje.operations:
        tiempo = cam.getMachiningTime(op, 100, rapido, 0)
        resumen[op.name] = {
            "valida": op.hasToolpath and op.isToolpathValid,
            "aviso": op.warning or op.error or None,
            "avance_mm": round(tiempo.feedDistance * 10, 3),
            "rapido_mm": round(tiempo.rapidDistance * 10, 3),
            "tiempo_s": round(tiempo.machiningTime, 3),
        }
    app.activeViewport.fit()
    with tempfile.TemporaryDirectory() as carpeta:
        posproceso = adsk.cam.PostProcessInput.create(
            "1001",
            cam.genericPostFolder + "/haas.cps",
            carpeta,
            adsk.cam.PostOutputUnitOptions.MillimetersOutput,
        )
        posproceso.isOpenInEditor = False
        cam.postProcess(montaje, posproceso)
        nc = (Path(carpeta) / "1001.nc").read_text(encoding="utf-8", errors="replace")
    return {"operaciones": resumen, "desvio_maximo_mm": _desvio(nc, ciclo)}


def _desvio(nc, ciclo):
    """Mayor distancia entre los puntos de corte del NC y los de la receta, en su mismo orden."""
    pos = dict.fromkeys("XYZ", 0.0)
    pasadas = {}
    en_ciclo = False
    for linea in nc.splitlines():
        if nombre := re.match(r"\(((?:mandrinado|planeado)\S*)\)", linea):
            puntos = pasadas[nombre[1]] = []
        elif pasadas and not linea.startswith("(") and "G53" not in linea:
            en_ciclo = ("G81" in linea or en_ciclo) and "G80" not in linea
            palabras = dict(re.findall(r"([XYZ])(-?[\d.]+)", linea))
            pos |= {k: float(v) for k, v in palabras.items()}
            if palabras and (en_ciclo or pos["Z"] == -ciclo.PLANO_CORTE):
                puntos.append((pos["X"], -pos["Y"], -pos["Z"]))
    salida = []
    planeados = iter([v for k, v in pasadas.items() if k.startswith("planeado")])
    for fase, movimientos in ciclo.recorrido_tap01().items():
        if fase.startswith("mandrinado"):
            receta = [m[:3] for m in movimientos if m[3]]
            salida += [math.dist(a, b) for a, b in zip(receta, pasadas[fase], strict=True)]
            continue
        for previo, m in pairwise(movimientos):
            if previo[2] != ciclo.PLANO_CORTE or not m[3]:
                continue
            puntos = next(planeados)
            salida += [math.dist(previo[:3], puntos[0]), math.dist(m[:3], puntos[-1])]
            if centro := m[4:]:
                radio = math.dist(previo[:2], centro)
                salida += [abs(math.dist(q[:2], centro) - radio) for q in puntos]
    return round(max(salida), 4)
