"""Comprueba en 3D el útil de estudio de TAP-01 contra el barrido continuo de herramienta.

Ejecutar en Fusion MCP como script (definir TFG_ROOT si el repositorio no está en
~/Projects/00_TFG). Abre un documento nuevo sin guardar con la preforma girada 8°,
el útil y el barrido, y emite un JSON que se registra con registrar_util_tap01.py.
El barrido es una envolvente: prisma del DCX para la fresa y su árbol, y cilindros
para cabezal y barra de mandrinar. No es una simulación CAM.
"""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
PREFORMA = "data/cad/estudio/preforma-tapa-culata-estudio.step"
# Cabezal Ø32 medido (Ø40 como envolvente), barra Ø10 y vuelos de tapa-mandrinado.stp.
CABEZAL_R, CABEZAL_L, BARRA_R, BARRA_VUELO = 20.0, 55.0, 5.0, 31.0
PUNTA_MANDRINO_Z = (55.641, 92.641)
PLANO_RAPIDO_Z = 55.641
# Longitud funcional de la fresa más árbol: la nariz del husillo queda detrás.
LARGO_FRESA_Y_ARBOL = 63.0 + 60.0
# Contrapuntos: émbolo Ø12 y cuerpo supuesto Ø40 tras la salida de la barra.
EMBOLO_CP, CUERPO_CP_R, CUERPO_CP_L = 20.0, 20.0, 40.0
# Guías de los brazos, envolvente supuesta (ancho X, fondo Y, cotas Z).
GUIA_ANCHO, GUIA_FONDO, GUIA_Z = 60.0, 100.0, (58.0, 100.0)
# Elevación hacia el husillo al soltar, antes de deslizar el brazo.
DESPEGUE = 2.0


def run(_context):
    """Construye el modelo, mide holguras por estado y emite el resultado."""
    anterior = list(sys.path)
    sys.dont_write_bytecode = True
    sys.path[:0] = [
        str(ROOT / "scripts" / p)
        for p in ("infra", "fabricacion", "fabricacion/amarres")
    ]
    try:
        resultado = _evaluar()
    finally:
        sys.path[:] = anterior
    print(json.dumps(resultado, ensure_ascii=False))


def _evaluar():
    """Monta preforma, útil y barridos y devuelve las holguras por estado."""
    import almacen_datos as datos
    from calcular_ciclo_tapa import calcular as calcular_ciclo
    from calcular_ciclo_tapa import calcular_arco_abierto
    from util_tap01 import AMARRE, CARRERA_RETIRADA_MM, a_maquina, brazos

    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = design.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()

    def punto(x, y, z):
        return adsk.core.Point3D.create(x / 10, y / 10, z / 10)

    def cilindro(base, fin, radio):
        return tbm.createCylinderOrCone(punto(*base), radio / 10, punto(*fin), radio / 10)

    def caja(x0, x1, y0, y1, z0, z1, direccion=(1.0, 0.0)):
        """Caja por cotas; `direccion` orienta su eje largo en planta."""
        ux, uy = direccion
        caja_o = adsk.core.OrientedBoundingBox3D.create(
            punto((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
            adsk.core.Vector3D.create(ux, uy, 0),
            adsk.core.Vector3D.create(-uy, ux, 0),
            (x1 - x0) / 10,
            (y1 - y0) / 10,
            (z1 - z0) / 10,
        )
        return tbm.createBox(caja_o)

    def unir(solidos):
        total = solidos[0]
        for s in solidos[1:]:
            if not tbm.booleanOperation(total, s, adsk.fusion.BooleanTypes.UnionBooleanType):
                raise RuntimeError("Unión fallida")
        return total

    def barrido_segmento(a, b, radio, z0, z1):
        """Barrido continuo de un cilindro vertical a lo largo de un segmento."""
        largo = math.dist(a, b)
        u = ((b[0] - a[0]) / largo, (b[1] - a[1]) / largo)
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        return unir(
            [
                caja(cx - largo / 2, cx + largo / 2, cy - radio, cy + radio, z0, z1, u),
                cilindro((*a, z0), (*a, z1), radio),
                cilindro((*b, z0), (*b, z1), radio),
            ]
        )

    def barrido_semiarco(centro, radio_arco, radio, z0, z1):
        """Barrido del cilindro por el semiarco superior de 0° a 180°."""
        cx, cy = centro
        exterior = cilindro((cx, cy, z0), (cx, cy, z1), radio_arco + radio)
        interior = cilindro((cx, cy, z0), (cx, cy, z1), radio_arco - radio)
        tbm.booleanOperation(exterior, interior, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        alcance = radio_arco + radio + 1
        semiplano = caja(cx - alcance, cx + alcance, cy, cy + alcance, z0 - 1, z1 + 1)
        tbm.booleanOperation(exterior, semiplano, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return unir(
            [exterior]
            + [cilindro((x, cy, z0), (x, cy, z1), radio) for x in (cx - radio_arco, cx + radio_arco)]
        )

    def anadir(solido, nombre, visible=True):
        cuerpo = root.bRepBodies.add(solido)
        cuerpo.name = nombre
        cuerpo.isLightBulbOn = visible
        return cuerpo

    # Preforma girada al marco máquina.
    app.importManager.importToTarget(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA)), root
    )
    importados = [b for o in root.occurrences for b in o.bRepBodies] + list(root.bRepBodies)
    if len(importados) != 1 or importados[0].faces.count != 143:
        raise RuntimeError("La preforma importada no es la de 143 caras")
    solido = tbm.copy(importados[0])
    giro = adsk.core.Matrix3D.create()
    giro.setToRotation(math.radians(8), adsk.core.Vector3D.create(1, 0, 0), punto(0, 0, 0))
    tbm.transform(solido, giro)
    for occ in list(root.occurrences):
        occ.deleteMe()
    preforma = anadir(solido, "preforma_8deg")
    z_min_preforma = preforma.boundingBox.minPoint.z * 10

    # Útil: brazos engranados y retirados, guías, contrapuntos y apoyos.
    datos_brazos = brazos()
    engranados, retirados, guias, recorridos = {}, {}, {}, {}
    for n, b in datos_brazos.items():
        x, y = b["contacto_xy_mm"]
        z0, z1 = b["brazo_z_mm"]
        r, w, s = b["radio_zapata_mm"], b["ancho_mm"], b["sentido_retirada"]
        cara = b["y_cara_guia_mm"]

        def brazo(dy, dz=0.0, y=y, x=x, z0=z0, z1=z1, r=r, w=w, cara=cara, zc=b["contacto_z_mm"]):
            y_ini, y_fin = sorted((y + dy, cara + dy))
            return unir(
                [
                    cilindro((x, y + dy, z0 + dz), (x, y + dy, zc + dz), r),
                    caja(x - w / 2, x + w / 2, y_ini, y_fin, z0 + dz, z1 + dz),
                ]
            )

        engranados[n] = anadir(brazo(0.0), n)
        retirados[n] = anadir(brazo(s * CARRERA_RETIRADA_MM), f"{n}_retirado", False)
        guias[n] = anadir(
            caja(x - GUIA_ANCHO / 2, x + GUIA_ANCHO / 2, *sorted((cara, cara + s * GUIA_FONDO)), *GUIA_Z),
            f"guia_{n}",
        )
        fin = y + s * CARRERA_RETIRADA_MM
        recorridos[n] = unir(
            [
                brazo(0.0, -DESPEGUE),
                brazo(s * CARRERA_RETIRADA_MM, -DESPEGUE),
                caja(x - w / 2, x + w / 2, *sorted((y, cara)), z0 - DESPEGUE, z1 - DESPEGUE),
                barrido_segmento((x, y), (x, fin), r, z0 - DESPEGUE, z1 - DESPEGUE),
            ]
        )

    mecanica = datos.load(ROOT / "data/fabricacion/resultados/mecanica-tapa.json")
    amarre = datos.load(AMARRE)
    fijos = {}
    for z in mecanica["flexion_y_rediseno_estabilizado"]["revision_estabilizada"][
        "zapatas_revisadas_occt"
    ]:
        n = z["nombre"].split("_")[0]
        p, v, r = z["punto_maquina_mm"], z["normal_maquina"], z["radio_zapata_mm"]
        largo = EMBOLO_CP if n.startswith("CP") else 30.0
        fijos[n] = anadir(cilindro(p, [a + largo * b for a, b in zip(p, v, strict=True)], r), n)
        if n.startswith("CP"):
            base = (p[0], p[1], p[2] + EMBOLO_CP)
            fijos[f"cuerpo_{n}"] = anadir(
                cilindro(base, (p[0], p[1], base[2] + CUERPO_CP_L), CUERPO_CP_R), f"cuerpo_{n}"
            )
    otros = [a for a in amarre["apoyos"] if a["nombre"].startswith(("A", "C"))]
    otros += [a for a in amarre["aprietes_taladros"] if a["nombre"] == "OC"]
    for a in otros:
        p, v = a_maquina(a["punto_mm"]), a_maquina(a["normal_exterior"])
        fijos[a["nombre"]] = anadir(
            cilindro(p, [x + 20 * y for x, y in zip(p, v, strict=True)], a["radio_huella_mm"]),
            a["nombre"],
        )

    # Barridos de herramienta por estado.
    ciclo, arco = calcular_ciclo(), calcular_arco_abierto()
    r_fresa = ciclo["corte_planeado"]["dcx_mm"] / 2
    z_corte = PUNTA_MANDRINO_Z[0] + 26.5  # 82,141: plano de junta acabada.
    z_husillo = z_corte - LARGO_FRESA_Y_ARBOL
    fase1 = [
        barrido_segmento(a, b, r_fresa, z_husillo, z_corte)
        for a, b in arco["lineas_planeado_xy_mm"]
    ]
    fase1.append(
        barrido_semiarco(ciclo["centro_arco_xy_mm"], arco["radio_arco_mm"], r_fresa, z_husillo, z_corte)
    )
    residual = barrido_segmento(*arco["segmento_tras_traslado_xy_mm"], r_fresa, z_husillo, z_corte)
    mandrino = []
    z_frente = PUNTA_MANDRINO_Z[1] - BARRA_VUELO
    for x, y in ciclo["ejes_xy_mm"]:
        mandrino.append(
            unir(
                [
                    cilindro(
                        (x, y, PUNTA_MANDRINO_Z[0] - BARRA_VUELO - CABEZAL_L),
                        (x, y, z_frente),
                        CABEZAL_R,
                    ),
                    cilindro((x, y, PUNTA_MANDRINO_Z[0] - BARRA_VUELO), (x, y, PUNTA_MANDRINO_Z[1]), BARRA_R),
                ]
            )
        )
    barridos = {
        "mandrinado": [anadir(s, f"barrido_mandrino_{i}", False) for i, s in enumerate(mandrino, 1)],
        "planeado_fase1": [anadir(s, f"barrido_fase1_{i}", True) for i, s in enumerate(fase1, 1)],
        "planeado_residual": [anadir(residual, "barrido_residual", False)],
    }

    medidor = app.measureManager

    def holgura(a, b):
        return medidor.measureMinimumDistance(a, b).value * 10

    def volumen_comun(a, b):
        comun = tbm.copy(a)
        tbm.booleanOperation(comun, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return comun.volume * 1000 if comun.faces.count else 0.0

    estados = {
        "mandrinado": ({"JA1", "JA2", "JA3"}, "mandrinado"),
        "planeado_fase1": ({"JI1"}, "planeado_fase1"),
        "planeado_residual": ({"JI2"}, "planeado_residual"),
    }
    salida_estados = {}
    for nombre, (cerrados, barrido) in estados.items():
        elementos = {
            n: (engranados[n] if n in cerrados else retirados[n]) for n in datos_brazos
        } | {f"guia_{n}": g for n, g in guias.items()} | fijos
        holguras = {
            n: min(holgura(cuerpo, s) for s in barridos[barrido]) for n, cuerpo in elementos.items()
        }
        solapes = {
            n: sum(volumen_comun(cuerpo, s) for s in barridos[barrido])
            for n, cuerpo in elementos.items()
        }
        minimo = min(holguras, key=holguras.get)
        salida_estados[nombre] = {
            "brazos_cerrados": sorted(cerrados),
            "holguras_mm": {n: round(v, 3) for n, v in holguras.items()},
            "holgura_minima_mm": round(holguras[minimo], 3),
            "elemento_critico": minimo,
            "solape_total_mm3": round(sum(solapes.values()), 6),
        }

    # Retiradas: el brazo que se suelta, con los demás aprietes aún cerrados.
    relevos = {"JA1": "JI1", "JA2": "JI1", "JA3": "JI1", "JI1": "JI2", "JI2": None}
    retiradas = {}
    for n, cerrado in relevos.items():
        obstaculos = {"preforma": preforma} | fijos | {f"guia_{m}": g for m, g in guias.items() if m != n}
        if cerrado:
            obstaculos[cerrado] = engranados[cerrado]
        holguras = {m: holgura(recorridos[n], o) for m, o in obstaculos.items()}
        minimo = min(holguras, key=holguras.get)
        retiradas[n] = {
            "holgura_minima_mm": round(holguras[minimo], 3),
            "elemento_critico": minimo,
            "solape_total_mm3": round(sum(volumen_comun(recorridos[n], o) for o in obstaculos.values()), 6),
        }

    cuerpos_fijos = {"preforma": preforma} | fijos
    montaje = {
        n: round(sum(volumen_comun(c, o) for o in cuerpos_fijos.values()), 6)
        for n, c in engranados.items()
    }
    montaje |= {
        n: round(volumen_comun(c, preforma), 6) for n, c in fijos.items()
    }
    z_min_util = min(
        c.boundingBox.minPoint.z * 10
        for c in [*engranados.values(), *guias.values(), *fijos.values()]
    )
    app.activeViewport.fit()
    return {
        "alcance": "Envolventes 3D de estudio en Fusion; no es CAM ni diseño constructivo del útil.",
        "preforma": PREFORMA,
        "preforma_sha256": hashlib.sha256((ROOT / PREFORMA).read_bytes()).hexdigest(),
        "preforma_z_min_mm": round(z_min_preforma, 3),
        "carrera_retirada_mm": CARRERA_RETIRADA_MM,
        "brazos": {
            n: {
                k: ([round(c, 3) for c in v] if isinstance(v, tuple) else round(v, 3))
                for k, v in b.items()
            }
            for n, b in datos_brazos.items()
        },
        "estados": salida_estados,
        "retiradas": retiradas,
        "solape_montaje_mm3": montaje,
        "plano_rapido": {
            "z_punta_max_mm": PLANO_RAPIDO_Z,
            "z_min_util_mm": round(z_min_util, 3),
            "holgura_util_mm": round(z_min_util - PLANO_RAPIDO_Z, 3),
            "holgura_preforma_mm": round(z_min_preforma - PLANO_RAPIDO_Z, 3),
        },
        "nariz_husillo_z_max_mm": round(z_husillo, 3),
    }
