"""Implantaciones activas; comprueba polígonos, no operación industrial."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib

import almacen_datos as _datos_sqlite
from _comun import ROOT, save_json

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as PlotPolygon
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

from calcular_envolvente_planta_preliminar import plantilla_distribucion
from fuentes_externas import ruta_fuente

CONFIG = "data/emplazamiento/encajes-finalistas.json"
OUTPUT = ROOT / "data/emplazamiento/resultados"
TOL = 1e-6
SHEET_MM = (297, 210)
DRAWING_RECT = (0.03, 0.105, 0.94, 0.82)
SCALE = 2000
DRAWING_NAMES = {
    "ESP-AND-01": "encaje-escuzar-citai",
    "ESP-CLM-01": "encaje-tarancon-i12",
    "ESP-EXT-01": "encaje-badajoz-li8-li8a",
    "ESP-CLM-02": "encaje-albacete-romica-18-19",
    "ESP-GAL-03": "encaje-reigosa-p08-finalista",
}


def read_json(path):
    """Lee una fuente local de la revisión."""
    return _datos_sqlite.load(ROOT / path)


def contraste_aparcamiento(case, config, building_area, future_area):
    """Contrasta el conteo de estudio sin dar por trazadas plazas nominales."""
    rule = case.get("aparcamiento_norma")
    count = case.get("plazas_personal", config["plazas_estudio"])
    result = {
        "plazas_declaradas_de_estudio": count,
        "disposicion_acotada": "aparcamiento_hipotesis" in case,
        "cumplimiento_integral_acreditado": False,
    }
    if rule is None:
        return result | {"estado": "regla_aplicable_pendiente_de_contraste"}
    divisor = rule["m2_construidos_por_plaza"]
    if not math.isfinite(divisor) or divisor <= 0:
        raise ValueError("Regla de aparcamiento inválida")
    initial = math.ceil(building_area / divisor)
    future = math.ceil(future_area / divisor)
    return result | {
        "norma": rule,
        "base_construida_supuesta_m2": building_area,
        "base_futura_supuesta_m2": future_area,
        "plazas_exigidas_iniciales": initial,
        "plazas_exigidas_con_ampliacion": future,
        "deficit_conteo_inicial": max(0, initial - count),
        "deficit_conteo_con_ampliacion": max(0, future - count),
        "estado": "conteo_insuficiente_requiere_reorganizar_exteriores"
        if count < initial
        else "conteo_suficiente_distribucion_y_accesibilidad_condicionadas",
        "limite": "Se usa la huella de nave como superficie construida de estudio. Plantas adicionales, instalaciones computables y cambios del programa obligan a recalcular; no se presume reducción discrecional de la dotación.",
    }


def _leer_gml_poligono(fuente, referencia_catastral, epsg):
    """Lee un contorno GML INSPIRE y comprueba referencia catastral y CRS."""
    tree = ET.parse(_datos_sqlite.physical_path(ROOT / fuente))
    ns = {
        "g": "http://www.opengis.net/gml/3.2",
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    }
    if (
        tree.findtext(".//cp:nationalCadastralReference", namespaces=ns)
        != referencia_catastral
    ):
        raise ValueError("Identidad catastral distinta")
    if not tree.find(".//g:MultiSurface", ns).get("srsName").endswith(f"/{epsg}"):
        raise ValueError("CRS distinto")
    rings = tree.findall(".//g:posList", ns)
    if len(rings) != 1:
        raise ValueError("Se requiere un anillo único")
    coordinates = list(map(float, rings[0].text.split()))
    return Polygon(list(zip(coordinates[::2], coordinates[1::2], strict=True)))


def _transformar_a_locales(polygon, case):
    """Transforma un polígono UTM a coordenadas locales del encaje."""
    if "centro_utm" in case and "giro_desde_este_grados" in case:
        cx, cy = case["centro_utm"]
        rad = math.radians(case["giro_desde_este_grados"])
        cos_a, sin_a = math.cos(rad), math.sin(rad)

        def to_local(pt):
            dx, dy = pt[0] - cx, pt[1] - cy
            return (dx * cos_a + dy * sin_a, -dx * sin_a + dy * cos_a)

        exterior = [to_local(p) for p in polygon.exterior.coords]
        interiors = [[to_local(p) for p in r.coords] for r in polygon.interiors]
        return Polygon(exterior, interiors)

    origin, end = case["eje_x_utm"]
    dx, dy = end[0] - origin[0], end[1] - origin[1]
    length = math.hypot(dx, dy)
    u = (dx / length, dy / length)
    v = (-u[1], u[0]) if case["interior_izquierda"] else (u[1], -u[0])

    def to_axis(pt):
        return (
            (pt[0] - origin[0]) * u[0] + (pt[1] - origin[1]) * u[1],
            (pt[0] - origin[0]) * v[0] + (pt[1] - origin[1]) * v[1],
        )

    exterior = [to_axis(p) for p in polygon.exterior.coords]
    interiors = [[to_axis(p) for p in r.coords] for r in polygon.interiors]
    return Polygon(exterior, interiors)


def parcel_with_shared(case):
    """Reconstruye el contorno acotado o transforma uno o varios GML a ejes locales."""
    if case["base"] == "plano_acotado":
        return Polygon(case["vertices_locales_m"]), []
    if case["base"] == "gml_agrupacion":
        lotes = [
            _leer_gml_poligono(
                item["fuente"], item["referencia_catastral"], case["epsg"]
            )
            for item in case["fuentes"]
        ]
        shared = []
        for i in range(len(lotes)):
            for j in range(i + 1, len(lotes)):
                inter = lotes[i].boundary.intersection(lotes[j].boundary)
                if inter.length > TOL:
                    shared.append(
                        {
                            "lotes": [
                                case["fuentes"][i]["referencia_catastral"],
                                case["fuentes"][j]["referencia_catastral"],
                            ],
                            "longitud_lindero_comun_m": round(inter.length, 2),
                        }
                    )
        union_poly = unary_union(lotes)
        if union_poly.geom_type != "Polygon":
            raise ValueError("La agrupación GML debe formar un único polígono contiguo")
        return _transformar_a_locales(union_poly, case), shared
    poly = _leer_gml_poligono(
        case["fuente"], case["referencia_catastral"], case["epsg"]
    )
    return _transformar_a_locales(poly, case), []


def parcel(case):
    """Reconstruye el contorno acotado o transforma el GML a ejes locales."""
    poly, _ = parcel_with_shared(case)
    return poly


def reference_storage(config):
    """Evita cambiar el almacén para que quepa en una candidatura."""
    rows = read_json(config["almacen"])["resultados"]
    (row,) = [
        r
        for r in rows
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
        and r["bloque"] == "reserva_mas_2_reposiciones"
        and r["niveles_incluido_suelo"] == 3
        and math.isclose(r["pasillo_m"], 4.2)
    ]
    if sorted(row["lados_m"]) != sorted(config["almacen_dimensiones_m"]):
        raise ValueError("Almacén desfasado")
    return row["superficie_m2"]


def _construir_rectangulos_interiores(case, config, programme):
    """Obtiene los rectángulos de la distribución interior o None si está pendiente."""
    layout = case.get("distribucion_interior", {})
    tipo = layout.get("tipo")
    if tipo == "plantilla_comun":
        template = plantilla_distribucion(
            {"lados_m": config["almacen_dimensiones_m"], "niveles_incluido_suelo": 3},
            programme["plantilla_distribucion"],
        )
        ox, oy = layout["origen_m"]
        return [
            {
                "id": r["id"],
                "tipo": r["tipo"],
                "caja_m": [
                    round(ox + r["origen_m"][0], 6),
                    round(oy + r["origen_m"][1], 6),
                    round(ox + r["origen_m"][0] + r["dimensiones_m"][0], 6),
                    round(oy + r["origen_m"][1] + r["dimensiones_m"][1], 6),
                ],
            }
            for r in template["rectangulos"]
        ]
    if tipo == "bloques_propios":
        return layout["rectangulos"]
    if tipo == "u45_comercial":
        ox, oy = layout["origen_m"]
        return [
            {
                "id": el["id"],
                "tipo": el["categoria"],
                "corriente": el["corriente"],
                "caja_m": [
                    round(ox + el["x_m"], 6),
                    round(oy + el["y_m"], 6),
                    round(ox + el["x_m"] + el["ancho_m"], 6),
                    round(oy + el["y_m"] + el["alto_m"], 6),
                ],
            }
            for el in programme["elementos"]
        ]
    return None


def _validar_geometria_interior(case, rectangles, programme):
    """Valida contención, no solape, circulación troncal y áreas del programa."""
    polygons = {r["id"]: box(*r["caja_m"]) for r in rectangles}
    building = (
        Polygon(case["nave_poligono_m"])
        if "nave_poligono_m" in case
        else box(*case["nave_caja_m"])
    )
    if len(polygons) != len(rectangles) or not building.is_valid:
        raise ValueError("Identidad repetida o nave inválida en distribución interior")
    if any(not building.buffer(TOL).covers(p) for p in polygons.values()):
        raise ValueError("Bloque funcional fuera de la nave")
    items = list(polygons.items())
    if any(
        a.intersection(b).area > TOL
        for i, (_, a) in enumerate(items)
        for _, b in items[i + 1 :]
    ):
        raise ValueError("Solape de bloques funcionales interiores")
    circulation = unary_union(
        [polygons[r["id"]] for r in rectangles if r["tipo"] == "circulacion"]
    )
    if circulation.geom_type != "Polygon":
        raise ValueError("Circulación troncal interior desconectada")
    connections = {
        r["id"]: polygons[r["id"]].boundary.intersection(circulation.boundary).length
        for r in rectangles
        if r["tipo"] != "circulacion"
    }
    if not all(value > TOL for value in connections.values()):
        raise ValueError("Bloque funcional sin conexión a circulación troncal")
    functions = {r["id"] for r in programme["bloques_funcionales_A"]} - {"SUP-02"}
    if not functions <= polygons.keys() or "SUP-02-WIP" not in polygons:
        raise ValueError("La distribución omite una función del programa común")
    for r in programme["bloques_funcionales_A"]:
        if r["id"] != "SUP-02" and not math.isclose(
            polygons[r["id"]].area, r["superficie_estandar_m2"], abs_tol=TOL
        ):
            raise ValueError("Reserva funcional distinta del programa holgado")
    return polygons, circulation, connections


def interior_layout(case, config, programme):
    """Desplaza bloques funcionales sin confundir su reserva con equipos instalados."""
    layout = case.get("distribucion_interior", {})
    if layout.get("tipo") == "u45_comercial":
        rectangles = _construir_rectangulos_interiores(case, config, programme)
        polygons = {r["id"]: box(*r["caja_m"]) for r in rectangles}
        building = (
            Polygon(case["nave_poligono_m"])
            if "nave_poligono_m" in case
            else box(*case["nave_caja_m"])
        )
        if any(not building.buffer(TOL).covers(p) for p in polygons.values()):
            raise ValueError("Bloque U-45-COM fuera de la nave")
        items = list(polygons.items())
        if any(
            a.intersection(b).area > TOL
            for i, (_, a) in enumerate(items)
            for _, b in items[i + 1 :]
        ):
            raise ValueError("Solape de bloques funcionales U-45-COM")
        alm_union = unary_union([polygons["ALM-PT"], polygons["ALM-ENT"]])
        shapes = {f"interior:{name}": p for name, p in polygons.items()}
        shapes["interior:ALMACEN"] = alm_union
        return shapes, {
            "estado": "encaje_comercial_u45_compactado_5n_5n",
            "rectangulos": rectangles,
            "superficie_neta_pb_m2": round(sum(p.area for p in polygons.values()), 2),
            "superficie_almacenes_m2": round(alm_union.area, 2),
            "superficie_alm_pt_m2": round(polygons["ALM-PT"].area, 2),
            "superficie_alm_ent_m2": round(polygons["ALM-ENT"].area, 2),
            "contenido_sin_solape": True,
            "recursos_y_capacidad_productiva_validados": False,
        }
    rectangles = _construir_rectangulos_interiores(case, config, programme)
    if rectangles is None:
        return {}, {
            "estado": "pendiente_de_distribucion_funcional",
            "limite": layout.get(
                "limite",
                "La suma de áreas no comprueba recursos ni conexiones interiores.",
            ),
        }
    polygons, circulation, connections = _validar_geometria_interior(
        case, rectangles, programme
    )
    return {f"interior:{name}": p for name, p in polygons.items()}, {
        "estado": "reservas_acotadas_con_conexiones_geometricas_sin_dotacion_validada",
        "rectangulos": rectangles,
        "circulacion_troncal_m2": circulation.area,
        "WIP_reserva_m2": polygons["SUP-02-WIP"].area,
        "SUP_02_reserva_total_m2": circulation.area + polygons["SUP-02-WIP"].area,
        "frentes_adyacentes_a_circulacion_m": connections,
        "contenido_sin_solape": True,
        "recursos_y_capacidad_productiva_validados": False,
    }


def apron_depth(building, rect):
    """Fondo del rectángulo perpendicular a su contacto con la nave."""
    frontage = building.boundary.intersection(rect.boundary)
    if frontage.is_empty or frontage.length <= 1:
        return None, False, frontage
    fx0, _fy0, fx1, _fy1 = frontage.bounds
    vertical_front = abs(fx1 - fx0) < TOL
    depth = (
        rect.bounds[2] - rect.bounds[0]
        if vertical_front
        else rect.bounds[3] - rect.bounds[1]
    )
    return depth, vertical_front, frontage


def warehouse_frontage(building, yard, almacen, blocked, allow_ops=False):
    """El contacto patio-nave tiene que ser perímetro de almacén/muelle, no producción."""
    frontage = building.boundary.intersection(yard.boundary)
    if frontage.is_empty or frontage.length <= 1:
        return False
    if not allow_ops:
        on_warehouse = almacen.boundary.buffer(0.05).intersection(frontage).length
        if on_warehouse < frontage.length - 0.05:
            return False
    return all(
        poly.boundary.buffer(0.05).intersection(frontage).length <= 0.3
        for poly in blocked
    )


def _construir_geometrias_caso(case, config, plot, envelope):
    """Construye el diccionario de polígonos principales y auxiliares de un caso."""
    road = poligono_acceso(case, plot)
    staff = (
        LineString(case["personal_trazado_m"])
        .buffer(
            case.get("personal_ancho_m", 6) / 2,
            cap_style="flat",
            join_style="mitre",
        )
        .intersection(plot)
        if case.get("personal_trazado_m")
        else Polygon()
    )
    future = [box(*b) for b in case["ampliaciones_cajas_m"]]
    primary = box(*case["patio_caja_m"])
    extras = [box(*coords) for coords in case.get("patios_adicionales_m", [])]
    yard = unary_union([primary, *extras])
    waits = poligonos_espera(case)
    if "vial_pci_anillos_m" in case:
        exterior, interior = case["vial_pci_anillos_m"]
        pci = Polygon(exterior, [interior])
    else:
        pci = unary_union([box(*coords) for coords in case.get("vial_pci_cajas_m", [])])
    parking_boxes = [
        box(*coords)
        for coords in case.get("aparcamiento_cajas_m", [case["personal_caja_m"]])
    ]
    if "almacen_poligonos_m" in case:
        almacen_geom = unary_union([box(*b) for b in case["almacen_poligonos_m"]])
    else:
        x, y = case["almacen_origen_m"]
        width, depth = case.get(
            "almacen_dimensiones_m", config["almacen_dimensiones_m"]
        )
        almacen_geom = box(x, y, x + width, y + depth)
    shapes = {
        "parcela": plot,
        "envolvente": envelope,
        "nave": Polygon(case["nave_poligono_m"])
        if "nave_poligono_m" in case
        else box(*case["nave_caja_m"]),
        "almacen": almacen_geom,
        "patio": yard,
        "patio_primario": primary,
        "esperas": unary_union(waits) if waits else Polygon(),
        "vial_pci": pci,
        "mercancias": unary_union(
            [
                yard,
                road,
                *waits,
                *[Polygon(points) for points in case.get("enlaces_esperas_poligonos_m", [])],
                *[box(*b) for b in case.get("reservas_mercancias_cajas_m", [])],
                *[
                    LineString(points).buffer(
                        case["acceso_ancho_m"] / 2,
                        cap_style="flat",
                        join_style="mitre",
                    )
                    for points in case.get("conexiones_mercancias_trazados_m", [])
                ],
            ]
        ),
        "personal": unary_union([*parking_boxes, staff]),
        "aparcamiento": unary_union(parking_boxes),
        "giro": Point(case["giro_centro_m"]).buffer(
            config["radio_reserva_giro_m"], quad_segs=64
        ),
        "ampliacion": unary_union(future),
    }
    return shapes, future, primary, extras, yard


def _siluetas_desde_origen(vx, vy, ancho, longitudes, along_y):
    """Construye las siluetas rectangulares desde el origen y sentido indicados."""
    if along_y:
        return [
            box(vx + index * 5, vy, vx + index * 5 + ancho, vy + length)
            for index, length in enumerate(longitudes)
        ]
    return [
        box(vx, vy + index * 5, vx + length, vy + index * 5 + ancho)
        for index, length in enumerate(longitudes)
    ]


def poligono_acceso(case, plot):
    """Usa el corredor medido cuando el encaje lo incorpora."""
    if "acceso_poligonos_m" in case:
        return unary_union([Polygon(points) for points in case["acceso_poligonos_m"]])
    if case.get("acceso_trazado_m"):
        return (
            LineString(case["acceso_trazado_m"])
            .buffer(case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre")
            .intersection(plot)
        )
    return Polygon()


def poligonos_espera(case):
    """Devuelve las esperas dibujadas, incluidas las oblicuas de I-12."""
    if "esperas_poligonos_m" in case:
        return [Polygon(coords) for coords in case["esperas_poligonos_m"]]
    return [box(*coords) for coords in case.get("esperas_cajas_m", [])]


def _construir_vehiculos_caso(case, config, mercancias=None):
    """Genera siluetas de vehículos pesados; gira al eje ortogonal si exceden mercancías."""
    vx, vy = case["vehiculos_origen_m"]
    along_y = case.get("vehiculos_sentido") == "y"
    ancho = config["vehiculos_ancho_m"]
    longitudes = config["vehiculos_longitud_m"]
    vehicles = _siluetas_desde_origen(vx, vy, ancho, longitudes, along_y)
    if mercancias is not None and not all(
        mercancias.buffer(TOL).covers(vehicle) for vehicle in vehicles
    ):
        rotated = _siluetas_desde_origen(vx, vy, ancho, longitudes, not along_y)
        if all(mercancias.buffer(TOL).covers(vehicle) for vehicle in rotated):
            return rotated
    return vehicles


def _evaluar_comprobaciones_caso(
    case,
    config,
    plot,
    envelope,
    shapes,
    interior_shapes,
    yard,
    future,
    vehicles,
    front_depths,
    limit,
    programme_covered,
):
    """Evalúa comprobaciones duras y blandas de encaje y exige superar las duras."""
    building, expansion = shapes["nave"], shapes["ampliacion"]
    is_u45 = case.get("distribucion_interior", {}).get("tipo") == "u45_comercial"
    ignored = {"ALMACEN", "ALM-PT", "ALM-ENT"}
    if is_u45:
        ignored |= {"SUP-01-07-OP-OUT", "SUP-01-07-OP-IN"}
    blocked = [
        geometry
        for key, geometry in interior_shapes.items()
        if (name := key.removeprefix("interior:")) not in ignored
        and not name.startswith(("CIRC", "TRUNK", "BR-", "PED-"))
    ]
    reference_depth = config["referencia_maniobra_semirremolque"]["fondo_m"]
    vial_pci = shapes["vial_pci"]
    hard = {
        "patio_rectangular_dentro_parcela": plot.buffer(TOL).covers(yard),
        "patio_junto_a_nave": building.boundary.intersection(yard.boundary).length > 1,
        "patio_en_perimetro_de_almacen": warehouse_frontage(
            building, yard, shapes["almacen"], blocked, allow_ops=is_u45
        ),
        "nave_en_envolvente_supuesta": envelope.buffer(TOL).covers(building),
        "almacen_en_nave": building.buffer(TOL).covers(shapes["almacen"]),
        "escenario_holgado_inicial_cubierto": building.area + TOL
        >= programme_covered[1],
        "exteriores_dentro_parcela": all(
            shapes[k].is_empty or plot.buffer(TOL).covers(shapes[k])
            for k in ("mercancias", "personal", "vial_pci")
        ),
        "sin_solapes_nave_exteriores": all(
            building.intersection(shapes[k]).area < TOL
            for k in ("mercancias", "personal", "vial_pci")
        ),
        "personal_separado_de_mercancias": shapes["personal"]
        .intersection(shapes["mercancias"])
        .area
        < TOL,
        "vial_pci_separado_de_personal": vial_pci.intersection(shapes["personal"]).area
        < TOL,
        "mercancias_conectadas": shapes["mercancias"].geom_type == "Polygon",
        "ocupacion_y_techo_actuales": building.area <= limit,
        "mercancias_junto_a_nave": building.boundary.intersection(
            shapes["mercancias"].boundary
        ).length
        > 1,
        "ampliacion_identificada": (
            envelope.buffer(TOL).covers(expansion)
            and building.intersection(expansion).area < TOL
            and all(
                expansion.intersection(shapes[k]).area < TOL
                for k in ("mercancias", "personal", "vial_pci")
            )
            and unary_union([building, expansion]).geom_type == "Polygon"
            and math.isclose(sum(p.area for p in future), expansion.area, abs_tol=TOL)
            and building.area + expansion.area <= limit
        ),
    }
    soft = {
        "fondo_patio_referencia_semirremolque": bool(front_depths)
        and min(front_depths) >= reference_depth,
        "reserva_giro_en_patio": yard.buffer(TOL).covers(shapes["giro"]),
        "reserva_giro_en_mercancias": shapes["mercancias"]
        .buffer(TOL)
        .covers(shapes["giro"]),
        "siluetas_en_mercancias": all(
            shapes["mercancias"].buffer(TOL).covers(vehicle) for vehicle in vehicles
        ),
    }
    if any(not value for value in hard.values()):
        raise ValueError(f"{case['nombre']}: {hard}")
    return {**hard, **soft}


def _evaluar_caso(case, config, storage_area, programme, is_current, covered):
    """Calcula geometrías, comprobaciones y métricas para una parcela finalista."""
    extra_paths = set()
    if "fuente" in case:
        extra_paths.add(case["fuente"])
    for item in case.get("fuentes", []):
        extra_paths.add(item["fuente"])
    if "aparcamiento_norma" in case:
        extra_paths.add(case["aparcamiento_norma"]["fuente"])
    plot, shared_boundaries = parcel_with_shared(case)
    declared, ceiling = case["superficie_documental_m2"], case["techo_maximo_m2"]
    if not plot.is_valid or plot.area <= 0:
        raise ValueError("Contorno inválido")
    if case.get("envolvente_tipo") == "uniforme":
        envelope = plot.buffer(-case["retranqueo_m"], join_style="mitre")
    else:
        envelope = plot.buffer(-case["retranqueo_m"], join_style="mitre").intersection(
            box(-1000, case["frente_retranqueo_m"], 1000, 1000)
        )
    shapes, future, primary, extras, yard = _construir_geometrias_caso(
        case, config, plot, envelope
    )
    interior_shapes, interior = interior_layout(case, config, programme)
    shapes.update(interior_shapes)
    if (
        interior_shapes
        and shapes["almacen"]
        .symmetric_difference(interior_shapes["interior:ALMACEN"])
        .area
        > TOL
    ):
        raise ValueError("La distribución interior cambia el almacén común")
    programme_covered = list(covered)
    if "SUP_02_reserva_total_m2" in interior:
        previous = next(
            r["superficie_estandar_m2"]
            for r in programme["bloques_funcionales_A"]
            if r["id"] == "SUP-02"
        )
        programme_covered[1] = round(
            covered[1] - previous + interior["SUP_02_reserva_total_m2"], 2
        )
    building, expansion = shapes["nave"], shapes["ampliacion"]
    yard_depth, horizontal_depth, _ = apron_depth(building, primary)
    if yard_depth is None:
        yard_depth, horizontal_depth = 0.0, False
    front_depths = [
        round(depth, 3)
        for rect in (primary, *extras)
        if (depth := apron_depth(building, rect)[0]) is not None
    ]
    vehicles = _construir_vehiculos_caso(case, config, shapes["mercancias"])
    ocupacion = case.get("ocupacion")
    limit = ceiling if ocupacion is None else min(declared * ocupacion, ceiling)
    checks = _evaluar_comprobaciones_caso(
        case,
        config,
        plot,
        envelope,
        shapes,
        interior_shapes,
        yard,
        future,
        vehicles,
        front_depths,
        limit,
        programme_covered,
    )
    if not math.isclose(shapes["almacen"].area, storage_area, abs_tol=TOL):
        raise ValueError("Área de almacén distinta")
    shapes["funciones"] = building.difference(shapes["almacen"])
    exteriores = unary_union(
        [shapes["mercancias"], shapes["personal"], shapes["vial_pci"]]
    )
    residual = plot.difference(unary_union([building, exteriores]))
    silhouette_outside = round(
        sum(vehicle.difference(shapes["mercancias"]).area for vehicle in vehicles), 3
    )
    row = {
        "espacio_id": case["espacio_id"],
        "configuracion_id": case.get("configuracion_id", case["espacio_id"]),
        "nombre": case["nombre"],
        "tipo": case["tipo"],
        "plantilla_cribado": case.get("plantilla_cribado"),
        "superficie_documental_m2": declared,
        "superficie_geometrica_m2": round(plot.area, 2),
        "nave_m2": round(building.area, 2),
        "programa_vigente_distribuido": is_current,
        "base_comprobaciones_geometricas": "programa_vigente"
        if is_current
        else "programa_antecedente_distribuido",
        "ampliacion_remanente_programa_vigente_m2": round(expansion.area, 2)
        if is_current
        else None,
        "almacen_m2": storage_area,
        "reserva_cubierta_adicional_m2": round(shapes["funciones"].area, 2),
        "escenario_cubierto_inicial_m2": programme_covered,
        "incertidumbre_inicial_compacto_a_holgado_m2": round(
            programme_covered[1] - programme_covered[0], 2
        ),
        "holgura_dibujo_sobre_escenario_holgado_m2": round(
            building.area - programme_covered[1], 2
        ),
        "distribucion_interior": interior,
        "mercancias_union_m2": round(shapes["mercancias"].area, 2),
        "vial_pci_union_m2": round(shapes["vial_pci"].area, 2),
        "exteriores_union_sin_duplicar_m2": round(exteriores.area, 2),
        "patio_rectangular_m2": round(yard.area, 2),
        "fondo_libre_patio_m": round(yard_depth, 3),
        "fondos_frentes_almacen_m": front_depths,
        "fondo_patio_horizontal": horizontal_depth,
        "frente_patio_nave_m": round(
            building.boundary.intersection(yard.boundary).length, 3
        ),
        "area_siluetas_fuera_de_mercancias_m2": silhouette_outside,
        "area_giro_fuera_de_patio_m2": round(shapes["giro"].difference(yard).area, 3),
        "muelles": case.get("muelles", []),
        "patio_primario_bounds_m": [round(v, 3) for v in primary.bounds],
        "personal_union_m2": round(shapes["personal"].area, 2),
        "contraste_aparcamiento": contraste_aparcamiento(
            case, config, building.area, building.area + expansion.area
        ),
        "libre_sin_asignar_actual_m2": round(residual.area, 2),
        "ampliacion_ilustrada_m2": round(expansion.area, 2),
        "ampliacion_sobre_parcela_documental_pct": 100 * expansion.area / declared,
        "ampliacion_sobre_nave_inicial_pct": 100 * expansion.area / building.area,
        "nave_futura_ilustrada_m2": round(building.area + expansion.area, 2),
        "ocupacion_inicial_pct": round(100 * building.area / declared, 2),
        "ocupacion_futura_pct": round(
            100 * (building.area + expansion.area) / declared, 2
        ),
        "ocupacion_maxima_documentada": ocupacion is not None,
        "ocupacion_maxima_pct": round(100 * ocupacion, 2) if ocupacion else None,
        "techo_edificable_m2": ceiling,
        "edificabilidad_futura_ilustrada_m2_m2": round(
            (building.area + expansion.area + case.get("superficie_elevada_m2", 0.0))
            / declared,
            4,
        ),
        "piezas_crecimiento_m2": [round(p.area, 2) for p in future],
        "ensayos_crecimiento": [
            {
                "umbral_superficial_m2": a,
                "piezas_ilustradas_alcanzan_umbral": expansion.area + TOL >= a,
            }
            for a in config["umbrales_crecimiento_de_estudio_m2"]
        ],
        "linderos_compartidos": shared_boundaries,
        "retranqueos_condicion": case["retranqueo_condicion"],
        "nota": case["nota"],
        "acceso_referencia_m": case["acceso_trazado_m"][0]
        if case.get("acceso_trazado_m")
        else None,
        "acceso_personal_referencia_m": case["personal_trazado_m"][0]
        if case.get("personal_trazado_m")
        else None,
        "acceso_viario_estado": case.get("acceso_viario_estado"),
        "comprobaciones_geometricas": checks,
        "admisibilidad": "inconclusa; esquema exploratorio",
        "barrido_y_operacion_simultanea_validados": False,
        "geometrias_locales_m": {k: mapping(g) for k, g in shapes.items()},
    }
    return row, (shapes, vehicles), extra_paths


def calculate(config):
    """Separa incertidumbre inicial y crecimiento sin convertirlos en admisión."""
    shortlist = read_json(config["preseleccion"])["finalistas"]
    if shortlist and [c["espacio_id"] for c in config["casos"]] != shortlist:
        raise ValueError("Los encajes deben coincidir con las finalistas activas")
    paths = {
        CONFIG,
        config["preseleccion"],
        config["programa"],
        config["almacen"],
        Path(__file__).relative_to(ROOT).as_posix(),
    }
    if config.get("programa_modelo") == "u45_comercial":
        u45 = read_json(config["programa"])["layouts"]["U-45"]
        programme = u45["layout"]
        storage_area = round(
            sum(
                el["superficie_m2"]
                for el in programme["elementos"]
                if el["categoria"] == "warehouse"
            ),
            2,
        )
        covered = [
            round(u45["validacion_geometrica"]["bloques_funcionales_m2"], 2),
            round(programme["superficie_bruta_m2"], 2),
        ]
        is_current = True
    else:
        storage_area = reference_storage(config)
        current_programme = read_json(config["programa"])
        programme = current_programme.get(
            "programa_antecedente_distribuido", current_programme
        )
        is_current = programme is current_programme
        a_min = sum(
            r["superficie_minima_m2"] for r in programme["bloques_funcionales_A"]
        )
        a_max = sum(
            r["superficie_estandar_m2"] for r in programme["bloques_funcionales_A"]
        )
        covered = [storage_area + a_min, storage_area + a_max]
        paths.add("scripts/distribucion_planta/calcular_envolvente_planta_preliminar.py")
    results, geometries = [], []
    for case in config["casos"]:
        row, geom_pair, extra_paths = _evaluar_caso(
            case, config, storage_area, programme, is_current, covered
        )
        paths.update(extra_paths)
        results.append(row)
        geometries.append(geom_pair)
    return {
        "alcance": config["alcance"],
        "programa_vigente_distribuido": is_current,
        "estado": (
            "esquemas_del_programa_antecedente; "
            "no acreditan encaje ni ampliacion del programa vigente"
        )
        if not is_current
        else "esquemas_conceptuales_del_programa_vigente",
        "escenario_produccion": config["escenario_produccion"],
        "escenario_cubierto_inicial_m2": covered,
        "incertidumbre_inicial_compacto_a_holgado_m2": round(
            covered[1] - covered[0], 2
        ),
        "vehiculos_longitud_m": config["vehiculos_longitud_m"],
        "radio_reserva_giro_m": config["radio_reserva_giro_m"],
        "plazas_estudio": config["plazas_estudio"],
        "referencia_maniobra_semirremolque": config[
            "referencia_maniobra_semirremolque"
        ],
        "casos": results,
        "huellas_sha256": {
            p: hashlib.sha256(_datos_sqlite.read_bytes(ruta_fuente(p))).hexdigest()
            for p in sorted(paths)
        },
    }, geometries


def draw_geometry(ax, geometry, **kwargs):
    """Dibuja contornos poligonales, respetando sus huecos."""
    if geometry.is_empty:
        return
    if hasattr(geometry, "geoms"):
        for item in geometry.geoms:
            draw_geometry(ax, item, **kwargs)
        return
    ax.add_patch(PlotPolygon(list(geometry.exterior.coords), **kwargs))
    for ring in geometry.interiors:
        ax.add_patch(
            PlotPolygon(list(ring.coords), facecolor="white", edgecolor="none")
        )


COLORS = {
    "funciones": "#ebc890",
    "almacen": "#8cb8d9",
    "mercancias": "#c8dce3",
    "personal": "#d8c9e6",
    "ampliacion": "#b3d4ad",
}


_INTERIOR_LABELS = {
    "PROD-CUL": "Culata",
    "PROD-CIG": "Cigüeñal",
    "SUP-01-07": "Recepción",
    "SUP-03": "Metrología",
    "SUP-04": "Mantenim.",
    "SUP-05-06": "Fluidos",
    "SUP-08": "Personal",
    "SUP-02-WIP": "WIP",
    "CUL-A-A": "Culata",
    "TAP-01-1": "Tapas",
    "OP-90": "Cigüeñal",
    "SUP-08-PB": "SUP-08",
    "SUP-01-07-OP-OUT": "OP-OUT",
    "SUP-01-07-OP-IN": "OP-IN",
}


def _dibujar_capas_base(ax, shapes, vehicles):
    """Dibuja parcela, envolvente, zonas funcionales, giro y vehículos."""
    draw_geometry(
        ax, shapes["parcela"], facecolor="#f5f4ed", edgecolor="black", linewidth=1.1
    )
    draw_geometry(
        ax,
        shapes["envolvente"],
        fill=False,
        edgecolor="#777777",
        linestyle="--",
        linewidth=0.7,
    )
    if not shapes.get("vial_pci", Polygon()).is_empty:
        draw_geometry(
            ax,
            shapes["vial_pci"],
            facecolor="#e5e7eb",
            edgecolor="#6b7280",
            linestyle=":",
            linewidth=0.5,
        )
    for k in ("mercancias", "personal", "funciones", "almacen", "ampliacion"):
        draw_geometry(
            ax,
            shapes[k],
            facecolor=COLORS[k],
            edgecolor="#555555",
            linewidth=0.5,
            hatch="///" if k == "ampliacion" else None,
        )
    if not shapes.get("esperas", Polygon()).is_empty:
        draw_geometry(
            ax,
            shapes["esperas"],
            facecolor="#e8f1f5",
            edgecolor="#21536a",
            linestyle="--",
            linewidth=0.6,
        )
    draw_geometry(
        ax, shapes["giro"], fill=False, edgecolor="#465b69", linestyle=":", linewidth=1
    )
    for vehicle in vehicles:
        draw_geometry(
            ax, vehicle, facecolor="white", edgecolor="#263d4a", linewidth=0.7
        )


def _dibujar_distribucion_interior(ax, row, shapes, compact):
    """Dibuja y rotula los bloques funcionales de la distribución interior."""
    interior = row.get("distribucion_interior", {})
    for rectangle in interior.get("rectangulos", []):
        key = rectangle["id"]
        if key in {"ALMACEN", "ALM-PT", "ALM-ENT"}:
            continue
        geometry = shapes[f"interior:{key}"]
        is_aisle = rectangle["tipo"] in {"circulacion", "aisle"}
        is_social = key.startswith("SUP-08")
        facecolor = "#f9edc9" if is_aisle else ("#d8c9e6" if is_social else "none")
        draw_geometry(
            ax,
            geometry,
            facecolor=facecolor,
            edgecolor="#8e795d",
            linewidth=0.35 if len(interior.get("rectangulos", [])) > 20 else 0.45,
        )
        if key not in _INTERIOR_LABELS:
            continue
        p = geometry.representative_point()
        vertical = (
            key in {"SUP-03", "SUP-04"}
            and geometry.bounds[2] - geometry.bounds[0]
            < geometry.bounds[3] - geometry.bounds[1]
        )
        ax.text(
            p.x,
            p.y,
            _INTERIOR_LABELS[key],
            ha="center",
            va="center",
            fontsize=6.0 if compact else 5.5,
            rotation=90 if vertical else 0,
            bbox={"facecolor": "white", "alpha": 0.65, "edgecolor": "none", "pad": 0.4},
        )


def _etiquetar_zonas_principales(ax, row, shapes, label_size):
    """Añade rótulos de zonas, ampliaciones, muelles, accesos y cota de patio."""
    interior = row.get("distribucion_interior", {})
    almacen_geom = shapes["almacen"]
    if not almacen_geom.is_empty:
        parts = (
            list(almacen_geom.geoms)
            if hasattr(almacen_geom, "geoms")
            else [almacen_geom]
        )
        alm_names = ("ALM-PT", "ALM-ENT") if len(parts) == 2 else ("Almacén",)
        for part, label in zip(
            sorted(parts, key=lambda g: g.bounds[1]), alm_names, strict=False
        ):
            p = part.representative_point()
            ax.text(
                p.x,
                p.y,
                label,
                ha="center",
                va="center",
                fontsize=label_size - 1 if len(parts) > 1 else label_size,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.8,
                    "edgecolor": "none",
                    "pad": 0.8,
                },
            )
    for k, label in (
        ("funciones", "Reserva para producción\ny servicios de planta"),
        ("aparcamiento", "Aparcamiento\nde personal"),
    ):
        if shapes[k].is_empty or (k == "funciones" and interior.get("rectangulos")):
            continue
        p = shapes[k].representative_point()
        if k == "funciones":
            b = shapes["nave"].bounds
            p = Point((b[0] + b[2]) / 2, (shapes["almacen"].bounds[3] + b[3]) / 2)
        ax.text(
            p.x,
            p.y,
            label,
            ha="center",
            va="center",
            fontsize=label_size,
            bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none", "pad": 1},
        )
    expansions = shapes["ampliacion"]
    for expansion in expansions.geoms if hasattr(expansions, "geoms") else [expansions]:
        p = expansion.representative_point()
        bounds = expansion.bounds
        w, h = bounds[2] - bounds[0], bounds[3] - bounds[1]
        if w >= 35 or h >= 20:
            vertical_exp = w < 25 and h >= 50
            ax.text(
                p.x,
                p.y,
                "Reserva para\nampliación",
                ha="center",
                va="center",
                fontsize=label_size - 1 if vertical_exp else label_size,
                rotation=90 if vertical_exp else 0,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.85,
                    "edgecolor": "none",
                    "pad": 0.8,
                },
            )
        else:
            ax.annotate(
                "Reserva para\nampliación",
                xy=(p.x, p.y),
                xytext=(bounds[2] + 35, p.y + 15),
                ha="center",
                va="center",
                fontsize=label_size,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.9,
                    "edgecolor": "none",
                    "pad": 1,
                },
                arrowprops={"arrowstyle": "-", "color": "#555555", "lw": 0.7},
            )
    px0, py0, px1, py1 = row.get("patio_primario_bounds_m", shapes["patio"].bounds)
    is_u45_labels = (
        bool(interior.get("rectangulos")) and len(interior.get("rectangulos", [])) > 20
    )
    if is_u45_labels and row["fondo_patio_horizontal"]:
        label_point = Point((px0 + px1) / 2, py0 + 0.30 * (py1 - py0))
    else:
        label_point = shapes["patio"].representative_point()
    ax.annotate(
        "Patio común\nOeste" if is_u45_labels else "Patio del\nalmacén",
        xy=(label_point.x, label_point.y),
        ha="center",
        va="center",
        fontsize=label_size - 1 if is_u45_labels else label_size,
        bbox={"facecolor": "white", "alpha": 0.9, "edgecolor": "none", "pad": 0.8},
    )
    for dock in row.get("muelles", []):
        (ax0, ay0), (ax1, ay1) = dock["segmento_m"]
        ax.plot([ax0, ax1], [ay0, ay1], color="#8c3a2f", lw=2.2, solid_capstyle="butt")
        ax.text(
            (ax0 + ax1) / 2,
            (ay0 + ay1) / 2,
            "Muelle\n" + dock["id"],
            ha="center",
            va="center",
            fontsize=5.5,
            color="#8c3a2f",
            bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none", "pad": 0.4},
        )
    pb = shapes["parcela"].bounds
    for key, label, color in (
        ("acceso_referencia_m", "Acceso de\nvehículos pesados", "#21536a"),
        ("acceso_personal_referencia_m", "Acceso de\npersonal", "#654879"),
    ):
        gate = row.get(key)
        if not gate:
            continue
        gx, gy = gate
        if abs(gx - pb[0]) < 5:
            xy_to, xy_from, ha, va = (gx + 5, gy), (gx - 14, gy), "right", "center"
        elif abs(gx - pb[2]) < 5:
            xy_to, xy_from, ha, va = (gx - 5, gy), (gx + 14, gy), "left", "center"
        elif abs(gy - pb[1]) < 20:
            xy_to, xy_from, ha, va = (gx, gy + 7), (gx, gy - 8), "center", "bottom"
        else:
            xy_to, xy_from, ha, va = (gx, gy - 7), (gx, gy + 8), "center", "top"
        ax.annotate(
            label,
            xy=xy_to,
            xytext=xy_from,
            ha=ha,
            va=va,
            fontsize=label_size - 1,
            color=color,
            arrowprops={"arrowstyle": "->", "color": color, "lw": 1.1},
        )
    x0, y0, x1, y1 = px0, py0, px1, py1
    if row["fondo_patio_horizontal"]:
        dim_y = y0 + 0.46 * (y1 - y0) if is_u45_labels else (y0 + y1) / 2
        a, b = (x0, dim_y), (x1, dim_y)
        text_xy = ((x0 + x1) / 2, dim_y - 4.5)
    else:
        a, b = ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)
        text_xy = ((x0 + x1) / 2 + 4, (y0 + y1) / 2)
    ax.annotate(
        "",
        xy=a,
        xytext=b,
        arrowprops={"arrowstyle": "|-|", "color": "#21536a", "lw": 0.9},
    )
    ax.text(
        *text_xy,
        f"{row['fondo_libre_patio_m']:g} m",
        ha="center",
        va="center",
        fontsize=label_size,
        rotation=0 if row["fondo_patio_horizontal"] else 90,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9, "pad": 1},
    )


def _ajustar_campo_y_escala(ax, shapes, compact, label_size):
    """Fija los límites del plano a escala común y dibuja la barra métrica."""
    # Campo en metros fijado por tamaño físico de hoja y escala, igual en todo el lote.
    x0, y0, x1, y1 = shapes["parcela"].bounds
    if compact:
        # Los rótulos de acceso quedan fuera del perímetro de la finca.
        field_x, field_y = x1 - x0 + 146, y1 - y0 + 64
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    else:
        field_x = SHEET_MM[0] * DRAWING_RECT[2] * SCALE / 1000
        field_y = SHEET_MM[1] * DRAWING_RECT[3] * SCALE / 1000
        if x1 - x0 + 24 > field_x or y1 - y0 + 24 > field_y:
            raise ValueError("La parcela no cabe en la hoja a la escala común")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax.set(
        xlim=(cx - field_x / 2, cx + field_x / 2),
        ylim=(cy + field_y / 2, cy - field_y / 2),
        aspect="equal",
    )
    ax.set_axis_off()
    # Barra métrica en las mismas coordenadas del dibujo; sobrevive al escalado LaTeX.
    sx, sy = (
        (x0, y1 + 14) if compact else (cx - field_x / 2 + 12, cy + field_y / 2 - 10)
    )
    ax.plot([sx, sx + 50], [sy, sy], color="black", lw=1.4)
    for offset in (0, 25, 50):
        ax.plot([sx + offset] * 2, [sy - 2, sy + 2], color="black", lw=1)
        ax.text(sx + offset, sy - 4, f"{offset}", ha="center", fontsize=label_size)
    ax.text(sx + 57, sy, "m", va="center", fontsize=label_size)


def panel(ax, row, shapes, vehicles, compact=False):
    """Representa las zonas, los accesos propuestos y el fondo libre del patio."""
    label_size = 11 if compact else 9
    _dibujar_capas_base(ax, shapes, vehicles)
    _dibujar_distribucion_interior(ax, row, shapes, compact)
    _etiquetar_zonas_principales(ax, row, shapes, label_size)
    _ajustar_campo_y_escala(ax, shapes, compact, label_size)


def figure(row, shapes, vehicles, compact=False):
    """Una lámina A4 apaisada a escala común, con escala gráfica y sin ejes cartesianos."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Nimbus Roman", "STIXGeneral"],
            "font.size": 10,
        }
    )
    size = (11.7, 7.3) if compact else tuple(mm / 25.4 for mm in SHEET_MM)
    fig = plt.figure(figsize=size)
    ax = fig.add_axes((0.025, 0.02, 0.95, 0.96) if compact else DRAWING_RECT)
    panel(ax, row, shapes, vehicles, compact=compact)
    if not compact:
        fig.text(0.5, 0.97, row["nombre"], ha="center", va="top", fontsize=14)
        fig.text(
            0.5,
            0.925,
            f"Parcela: {row['superficie_documental_m2']:,.0f} m² · Nave inicial: {row['nave_m2']:,.0f} m²"
            f" · Pieza adicional dibujada: {row['ampliacion_ilustrada_m2']:,.0f} m²".replace(
                ",", " "
            ),
            ha="center",
            fontsize=10,
        )
        if not row.get("programa_vigente_distribuido", True):
            fig.text(
                0.5,
                0.025,
                "Antecedente geométrico del programa previo",
                ha="center",
                fontsize=9,
            )
    return fig


def plot(result, geometries):
    """Una alternativa activa por hoja."""
    rows = result["casos"]
    if not rows:
        _datos_sqlite.unlink(OUTPUT / "encajes-finalistas.png", missing_ok=True)
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (
        PdfPages(OUTPUT / "encajes-finalistas.pdf") as finalists,
        PdfPages(OUTPUT / "encajes-finalistas-ajustado.pdf") as cropped,
    ):
        for row, (shapes, vehicles) in zip(rows, geometries, strict=True):
            name = DRAWING_NAMES.get(
                row["configuracion_id"], f"encaje-{row['configuracion_id'].lower()}"
            )
            fig = figure(row, shapes, vehicles)
            fig.savefig(OUTPUT / f"{name}.pdf")
            fig.savefig(OUTPUT / f"{name}.png", dpi=170)
            finalists.savefig(fig)
            plt.close(fig)
            fig = figure(row, shapes, vehicles, compact=True)
            cropped.savefig(fig)
            plt.close(fig)
    # Las antiguas imágenes de mosaico ya no representan las colecciones por hojas.
    _datos_sqlite.unlink(OUTPUT / "encajes-finalistas.png", missing_ok=True)


def published_summary(result):
    """Keep site areas and leave polygon coordinates in the full result.

    Args:
        result: Calculated fit for the active cases.

    Returns:
        State, scope, and the area fields printed for each active case.
    """
    keys = (
        "espacio_id",
        "configuracion_id",
        "nombre",
        "nave_m2",
        "mercancias_union_m2",
        "ampliacion_ilustrada_m2",
    )
    return {
        "archivo_completo": "results/emplazamiento/encajes-finalistas.json",
        "estado": result["estado"],
        "alcance": result["alcance"],
        "casos": [{key: row[key] for key in keys} for row in result["casos"]],
    }


def main():
    """Actualiza el resultado común y su figura."""
    result, geometries = calculate(read_json(CONFIG))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    save_json(OUTPUT / "encajes-finalistas.json", result, suffix="\n")
    summary = published_summary(result)
    save_json(OUTPUT / "encajes-finalistas-resumen.json", summary, suffix="\n")
    plot(result, geometries)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
