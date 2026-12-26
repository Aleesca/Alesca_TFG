"""Equilibrio unilateral de los seis contactos nominales comprobados en Fusion.

Modelo rígido: calcula fuerzas y presión; no simula flexibilidad del CAD.
Los extremos por contacto pueden corresponder a cargas distintas.
"""

import itertools
import math

import numpy as np


def wrench(p, force, origin):
    """Combina una fuerza y su momento respecto del origen en seis componentes."""
    return np.r_[force, np.cross(np.array(p) - origin, force)]


def separating_translations(normals):
    """Traslaciones que abren o deslizan todos los contactos guardados.

    Una normal exterior apunta hacia el apoyo. La velocidad v penetra si
    v·n > 0. Si existe v distinta de cero con v·n <= 0 en todos los apoyos,
    esos apoyos no inmovilizan la traslación.
    """
    normals = np.asarray(normals, dtype=float)
    candidates = []
    for axis in range(3):
        for sign in (1.0, -1.0):
            vector = np.zeros(3)
            vector[axis] = sign
            candidates.append(vector)
    for normal in normals:
        candidates.append(-normal)
    for index, first in enumerate(normals):
        for second in normals[index + 1 :]:
            direction = np.cross(first, second)
            magnitude = np.linalg.norm(direction)
            if magnitude > 1e-12:
                candidates.extend((direction / magnitude, -direction / magnitude))
    found = []
    for vector in candidates:
        magnitude = np.linalg.norm(vector)
        if magnitude < 1e-12:
            continue
        vector = vector / magnitude
        if np.all(normals @ vector <= 1e-8) and not any(
            np.dot(vector, previous) > 0.999 for previous in found
        ):
            found.append(vector)
    return found


def translation_closure(setups, extra_key):
    """Comprueba si los contactos permiten traslaciones que los separen."""
    rows = []
    for setup in setups:
        normals = [contact["normal_exterior"] for contact in setup["contactos"]]
        normals.extend(
            contact["normal_exterior"] for contact in setup.get(extra_key, [])
        )
        motions = separating_translations(normals)
        rows.append(
            {
                "montaje": setup["montaje"],
                "apoyos_considerados": len(normals),
                "cierre_de_traslacion": not motions,
                "traslaciones_que_se_separan": [motion.tolist() for motion in motions],
            }
        )
    return rows


def system(contacts, clamps):
    """Resuelve el sistema de reacciones de contacto bajo la precarga definida."""
    origin = np.mean([c["punto_mm"] for c in contacts], axis=0)
    matrix = np.column_stack(
        [
            wrench(c["punto_mm"], -np.array(c["normal_exterior"]), origin)
            for c in contacts
        ]
    )
    scaled = matrix.copy()
    scaled[3:] /= 500
    assert np.linalg.matrix_rank(scaled) == 6
    inverse = np.linalg.inv(matrix)
    external = sum((wrench(p, f, origin) for p, f in clamps), start=np.zeros(6))
    baseline = -inverse @ external
    assert np.min(baseline) > 0
    return origin, inverse, baseline, float(np.linalg.cond(scaled))


def con_bridas_reales(setup, util):
    """Contactos y aprietes de un montaje, con sus bridas donde caben en la pieza.

    Los montajes sin posiciones definidas conservan las bridas ideales sobre los
    apoyos. En los demás se quita el apriete primario opuesto, que cae en la cara
    que se mecaniza.
    """
    reales = util["bridas_reales"].get(setup["montaje"])
    if reales is None:
        return setup
    normal = -np.array(setup["contactos"][0]["normal_exterior"], dtype=float)
    bridas = [
        {
            "punto_mm": punto,
            "normal_exterior": normal.tolist(),
            "tipo": "brida",
            "fuerza_N": fuerza,
        }
        for punto, fuerza in zip(reales["puntos_mm"], util["bridas_N"], strict=True)
    ]
    resto = [
        c for c in setup["contrapuntos_apriete"] if c["tipo"] != "opuesto_primario"
    ]
    return {**setup, "contrapuntos_apriete": resto + bridas, "bridas_reales": reales}


def tension_raiz(fuerza_n, seccion):
    """Von Mises nominal en la raíz del saliente donde aprieta una brida.

    Voladizo rectangular con el ancho resistente, sin concentración de tensión.
    """
    ancho, espesor = seccion["ancho_mm"], seccion["espesor_mm"]
    flexion = 6 * fuerza_n * seccion["brazo_mm"] / (ancho * espesor**2)
    return math.hypot(flexion, math.sqrt(3) * fuerza_n / (ancho * espesor))


def head_fixture(data, fusion):
    """Evalúa el equilibrio rígido y los límites de los amarres de culata."""
    d = data["culata_util"]
    results = []
    area = math.pi * d["contacto_diametro_mm"] ** 2 / 4
    setups = [con_bridas_reales(setup, d) for setup in fusion["amarres_culata"]]
    for setup in setups:
        contacts = setup["contactos"]
        reales = setup.get("bridas_reales")
        sobre_apoyos = [
            (c["punto_mm"], np.array(c["normal_exterior"]) * n)
            for c, n in zip(contacts[:3], d["bridas_N"], strict=True)
        ]
        clamps = [] if reales else list(sobre_apoyos)
        opposed = setup["contrapuntos_apriete"]
        if opposed and "tipo" in opposed[0]:
            force_by_type = {
                "lateral": d["apriete_lateral_axial_N"][0],
                "axial": d["apriete_lateral_axial_N"][2],
                "opuesto_primario": d["apriete_opuesto_primario_N"],
            }
            for contact in opposed:
                force = contact.get("fuerza_N") or force_by_type[contact["tipo"]]
                clamps.append(
                    (
                        contact["punto_mm"],
                        -np.array(contact["normal_exterior"]) * force,
                    )
                )
        else:
            for contact, force in zip(
                opposed, d["apriete_lateral_axial_N"], strict=True
            ):
                clamps.append(
                    (
                        contact["punto_mm"],
                        -np.array(contact["normal_exterior"]) * force,
                    )
                )
        origin, inv, base, condition = system(contacts, clamps)
        spans = []
        for p in itertools.product(*zip(*d["envolvente_corte_mm"], strict=True)):
            force_map = np.column_stack([wrench(p, v, origin) for v in np.eye(3)])
            gain = inv @ force_map
            # Fxy en disco; Fz en intervalo; momento libre en bola, independientes.
            spans.append(
                d["FS_cargas"]
                * (
                    d["corte_tangencial_N"] * np.linalg.norm(gain[:, :2], axis=1)
                    + d["corte_normal_N"] * abs(gain[:, 2])
                    + d["momento_adicional_Nm"]
                    * 1000
                    * np.linalg.norm(inv[:, 3:], axis=1)
                )
            )
        excursion = np.max(spans, axis=0)
        low, high = base - excursion, base + excursion
        extra = {}
        if reales:
            extra["tension_raiz_bridas_MPa"] = [
                tension_raiz(n, s)
                for n, s in zip(d["bridas_N"], reales["raiz_mm"], strict=True)
            ]
            if reales["relevo_sobre_apoyos"]:
                # Las bridas entrantes cierran antes de soltar las salientes.
                relevo = system(contacts, clamps + sobre_apoyos)[2]
                extra["relevo"] = {
                    "reacciones_N": relevo.tolist(),
                    "presion_max_MPa": float(max(relevo) / area),
                }
        results.append(
            {
                "montaje": setup["montaje"],
                "bridas": "posiciones_reales" if reales else "ideales_sobre_apoyos",
                "rango": 6,
                "condicion_matriz_normalizada": condition,
                "precarga_reacciones_N": base.tolist(),
                "reacciones_min_N": low.tolist(),
                "reacciones_max_N": high.tolist(),
                "sin_perdida_contacto_en_modelo": bool(min(low) > 0),
                "presion_max_MPa": float(max(high) / area),
                **extra,
            }
        )
    pmax = max(r["presion_max_MPa"] for r in results)
    assert all(r["sin_perdida_contacto_en_modelo"] for r in results)
    assert pmax <= d["limite_compresion_elegido_MPa"]
    for r in results:
        assert (
            r.get("relevo", {}).get("presion_max_MPa", 0)
            <= d["limite_compresion_elegido_MPa"]
        )
        assert max(r.get("tension_raiz_bridas_MPa", [0])) <= d["Rp02_objetivo_MPa"]
    return {
        "modelo": "A=[n;r×n], seis reacciones normales unilaterales. A*R+W_apriete+W_corte=0. Extremos analíticos por contacto sobre disco Fxy, intervalo Fz y bola M; máximo en vértices de la caja de aplicación. Sin peso favorable ni fricción resistente.",
        "fases": results,
        "presion_media_max_apoyo_MPa": pmax,
        "compresion_bajo_limite_elegido": True,
        "resolucion_topes": {
            "capacidad_hipotetica_suficiente": True,
            "reaccion_resultante_por_estacion_cota_N": max(
                max(r["reacciones_max_N"][3:]) for r in results
            ),
            "tipo": "Dos topes laterales y uno longitudinal ya comprobados, con aprietes opuestos; no dos estaciones ficticias en el plano de apoyos.",
        },
        "cierre_de_traslacion": translation_closure(setups, "contrapuntos_apriete"),
        "limite": "Equilibrio rígido de seis reacciones con las precargas supuestas aplicadas en los contrapuntos medidos. Esas normales cierran las tres traslaciones en el modelo unilateral. Las bridas y topes son actuadores ideales, sin anclajes ni elasticidad validados.",
    }
