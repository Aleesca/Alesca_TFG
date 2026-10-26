"""Equilibrio unilateral de los seis contactos nominales comprobados en Fusion.

Modelo rígido: calcula fuerzas y presión; no simula flexibilidad del CAD.
Los extremos por contacto pueden corresponder a cargas distintas.
"""

import itertools
import math

import numpy as np


def wrench(p, force, origin):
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


def head_fixture(data, fusion):
    d = data["culata_util"]
    results = []
    area = math.pi * d["contacto_diametro_mm"] ** 2 / 4
    for setup in fusion["amarres_culata"]:
        contacts = setup["contactos"]
        clamps = [
            (c["punto_mm"], np.array(c["normal_exterior"]) * n)
            for c, n in zip(contacts[:3], d["bridas_N"], strict=True)
        ]
        opposed = setup["contrapuntos_apriete"]
        if opposed and "tipo" in opposed[0]:
            force_by_type = {
                "lateral": d["apriete_lateral_axial_N"][0],
                "axial": d["apriete_lateral_axial_N"][2],
                "opuesto_primario": d["apriete_opuesto_primario_N"],
            }
            for contact in opposed:
                force = force_by_type[contact["tipo"]]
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
        results.append(
            {
                "montaje": setup["montaje"],
                "rango": 6,
                "condicion_matriz_normalizada": condition,
                "precarga_reacciones_N": base.tolist(),
                "reacciones_min_N": low.tolist(),
                "reacciones_max_N": high.tolist(),
                "sin_perdida_contacto_en_modelo": bool(min(low) > 0),
                "presion_max_MPa": float(max(high) / area),
            }
        )
    pmax = max(r["presion_max_MPa"] for r in results)
    assert all(r["sin_perdida_contacto_en_modelo"] for r in results)
    assert pmax <= d["limite_compresion_elegido_MPa"]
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
        "cierre_de_traslacion": translation_closure(
            fusion["amarres_culata"], "contrapuntos_apriete"
        ),
        "limite": "Equilibrio rígido de seis reacciones con las precargas supuestas aplicadas en los contrapuntos medidos. Esas normales cierran las tres traslaciones en el modelo unilateral. Las bridas y topes son actuadores ideales, sin anclajes ni elasticidad validados.",
    }


def crank_fixture(data, fusion):
    d = data["ciguenal_util"]
    steel = data["materiales_hipotesis"]["acero"]
    ee = steel["E_MPa"] / (2 * (1 - steel["nu"] ** 2))
    outputs = []
    for setup in fusion["amarres_ciguenal"]:
        contacts = setup["contactos"]
        closures = setup.get("cierres_opuestos")
        if closures:
            force_by_type = {
                "superior_v": d["brida_por_apoyo_N"],
                "axial_opuesto": d["precarga_axial_N"],
                "fase_opuesta": d["precarga_fase_N"],
            }
            clamps = [
                (
                    contact["punto_mm"],
                    -np.array(contact["normal_exterior"])
                    * force_by_type[contact["tipo"]],
                )
                for contact in closures
            ]
        else:
            clamps = [
                ([x, 0, 0], [0, 0, -d["brida_por_apoyo_N"]]) for x in d["apoyos_x_mm"]
            ]
            clamps += [
                ([-526, -30, 44], [0, d["precarga_fase_N"], 0]),
                ([70, 0, 0], [-d["precarga_axial_N"], 0, 0]),
            ]
        origin, inv, base, condition = system(contacts, clamps)
        spans = []
        for x in d["intervalo_corte_x_mm"]:
            fmap = np.column_stack([wrench([x, 0, 0], v, origin) for v in np.eye(3)])
            gain = inv @ fmap
            spans.append(
                d["FS_cargas"]
                * (
                    d["fuerza_transversal_servicio_N"]
                    * np.linalg.norm(gain[:, 1:], axis=1)
                    + d["fuerza_axial_servicio_N"] * abs(gain[:, 0])
                    + d["torque_Nm"] * 1000 * abs(inv[:, 3])
                )
            )
        excursion = np.max(spans, axis=0)
        low, high = base - excursion, base + excursion
        radius = math.hypot(*contacts[0]["punto_mm"][1:])
        contact_width = min(
            d["ancho_contacto_mm"],
            setup.get("generatriz_min_v_mm", d["ancho_contacto_mm"]),
        )
        pressures = [
            math.sqrt(n * ee / (math.pi * radius * contact_width)) for n in high[:4]
        ]
        phase_radius = abs(contacts[5]["punto_mm"][1])
        phase_pressure = math.sqrt(
            high[5] * ee / (math.pi * phase_radius * d["ancho_contacto_fase_mm"])
        )
        pmax = max(*pressures, phase_pressure)
        assert min(low) > 0, (setup["montaje"], low)
        assert pmax <= d["limite_Hertz_elegido_MPa"], pmax
        outputs.append(
            {
                "montaje": setup["montaje"],
                "rango": 6,
                "condicion_matriz_normalizada": condition,
                "precarga_reacciones_N": base.tolist(),
                "reacciones_min_N": low.tolist(),
                "reacciones_max_N": high.tolist(),
                "sin_perdida_contacto": True,
                "Hertz_V_MPa": pressures,
                "Hertz_fase_MPa": phase_pressure,
                "Hertz_max_MPa": pmax,
                "ancho_v_usado_mm": contact_width,
            }
        )
    maxp = max(o["Hertz_max_MPa"] for o in outputs)
    return {
        "modelo": "Seis contactos de Fusion: cuatro flancos V, cara axial y fase F163. Apriete opuesto de fase permite ambos sentidos de par. Fuerza transversal equivalente aplicada al eje; su momento torsor ya está incluido en la cota de par, sin duplicarlo.",
        "montajes": outputs,
        "torque_diseno_Nm": d["torque_Nm"] * d["FS_cargas"],
        "tope_fase_fuerza_N": d["torque_Nm"] * d["FS_cargas"] * 1000 / 44,
        "tope_hipotetico_suficiente": True,
        "Hertz": {
            "presion_max_MPa": maxp,
            "limite_elegido_MPa": d["limite_Hertz_elegido_MPa"],
            "bajo_limite_elegido": True,
        },
        "cierre_de_traslacion": translation_closure(
            fusion["amarres_ciguenal"], "cierres_opuestos"
        ),
        "aplicacion_de_precargas": (
            f"{d['brida_por_apoyo_N']:.0f} N en cada zapata superior, "
            f"{d['precarga_fase_N']:.0f} N en la fase opuesta y "
            f"{d['precarga_axial_N']:.0f} N en el extremo +X, "
            "en los puntos guardados por Fusion cuando la traza los contiene."
        ),
        "limite": "Reacciones y contacto elástico ideal con precargas supuestas en las zapatas medidas. Esas normales cierran las tres traslaciones en el modelo unilateral. El cálculo no prueba la rigidez del cigüeñal ni el bastidor. Los extremos se mecanizan en amarres por sus referencias propias.",
    }
