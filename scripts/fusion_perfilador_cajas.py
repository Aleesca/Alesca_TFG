"""Perfiladores especiales CUL: diseño y comprobación de envolventes en Fusion.

Ejecutar mediante el MCP de Fusion. No guarda documentos de nube ni modifica
los originales. Exporta STEP propios y escribe resultados solo tras completar
los ocho casos. Los perfiles de labio son cotas superiores conservadoras de
los filos con alivio; no representan una herramienta comercial o cualificada.
"""

import hashlib
import importlib.util
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
FINAL = "data/cad/estudio/culata-radios-estudio.f3d"
BLANK = "data/cad/estudio/preforma-culata-estudio.f3d"
AXES = "results/definicion-piezas/revision-culata-diseno.json"
SETUP = "results/definicion-piezas/estudio-fabricacion-fusion.json"
PARAMS = "data/fabricacion/seleccion-herramientas-cajas.json"
LENGTHS = "results/definicion-piezas/longitudes-cule02.json"
OUT = ROOT / "data/fabricacion/perfilador-cajas.json"

# Cotas elegidas del estudio. s=0 es el fondo; +s entra en el cuerpo.
APPROACH = 20.0
R_OUT = 0.080
R_IN = 0.020
D_OFFSET = 0.010
NOSE_LENGTH = 0.100
LIP_RADIAL_ROOT = 0.400
LIP_TANGENTIAL_WIDTH = 2.000
BODY_CLEARANCE_RADIAL = 0.230
NECK_R = 7.000
HOLDER_R = 10.500
BODY_END = -0.600
ROUGH_STOP = -0.270


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def design(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))


def only_body(doc):
    bodies = [b for c in design(doc).allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].isSolid
    return bodies[0]


def boolean(tm, first, second, operation):
    result = tm.copy(first)
    assert tm.booleanOperation(result, second, operation)
    return result


def union(tm, parts):
    result = tm.copy(parts[0])
    for other in parts[1:]:
        assert tm.booleanOperation(result, other, adsk.fusion.BooleanTypes.UnionBooleanType)
    return result


def volume_mm3(scratch, body):
    if body.faces.count == 0:
        return 0.0
    visible = scratch.rootComponent.bRepBodies.add(adsk.fusion.TemporaryBRepManager.get().copy(body))
    value = visible.getPhysicalProperties(adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy).volume * 1000
    visible.deleteMe()
    return value


def circle_at(edge, point, radius):
    g = edge.geometry
    return (
        g.objectType == adsk.core.Circle3D.classType()
        and abs(g.radius * 10 - radius) < 1e-5
        and math.dist([x * 10 for x in g.center.asArray()], point) < 1e-5
    )


def profile(scratch, m, p, u, outer, inner, re, ri, length=1.0, axial_shift=0.0):
    """Envolvente de giro: esquina exterior convexa e interior cóncava.

    Dos cilindros unidos y sus dos acuerdos generan el perfil inverso del
    fondo. El hueco central se retira después: solo cortan labios anulares.
    """
    tm = adsk.fusion.TemporaryBRepManager.get()
    pos = lambda s: m.add(p, u, s + axial_shift)
    raw = union(tm, [m.tool(pos(-length), pos(0), outer),
                     m.tool(pos(-0.100), pos(NOSE_LENGTH), inner)])
    body = scratch.rootComponent.bRepBodies.add(raw)
    for radius, fillet in [(outer, re), (inner, ri)]:
        selected = [edge for edge in body.edges if circle_at(edge, pos(0), radius)]
        assert len(selected) == 1, ("Arista del perfil", radius, len(selected))
        edges = adsk.core.ObjectCollection.create()
        edges.add(selected[0])
        features = scratch.rootComponent.features.filletFeatures
        inp = features.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, adsk.core.ValueInput.createByReal(fillet / 10), False)
        features.add(inp)
    result = tm.copy(body)
    body.deleteMe()
    core = m.tool(pos(-length - 1), pos(NOSE_LENGTH + 1), inner - LIP_RADIAL_ROOT)
    return boolean(tm, result, core, adsk.fusion.BooleanTypes.DifferenceBooleanType)


def radial_lips(tm, m, full_profile, p, u, inner, outer):
    # Todos los ejes de esta revisión tienen componente X nula.
    assert abs(u[0]) < 1e-8
    v = [1.0, 0.0, 0.0]
    w = [0.0, u[2], -u[1]]
    a = inner - LIP_RADIAL_ROOT
    b = outer + 0.050
    parts = []
    for sign in (-1, 1):
        center = m.add(m.add(p, v, sign * (a + b) / 2), u, -0.400)
        box = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            m.point(center), adsk.core.Vector3D.create(*v), adsk.core.Vector3D.create(*w),
            (b - a) / 10, LIP_TANGENTIAL_WIDTH / 10, 2.0 / 10))
        lip = m.intersect(full_profile, box)
        assert lip.faces.count > 0
        parts.append(lip)
    return union(tm, parts)


def opening_envelope(scratch, m, p, u, radius, length):
    """Giro completo de una fresa Ø20 R0,2 interpolada circularmente.

    El radio de interpolación es radius-10. Como es menor que el radio
    de fresa, la unión de discos cubre también el centro. La esquina de la
    envolvente conserva el R0,2 de la fresa, desplazado al radio exterior.
    """
    tm = adsk.fusion.TemporaryBRepManager.get()
    end = m.add(p, u, ROUGH_STOP)
    tool = scratch.rootComponent.bRepBodies.add(m.tool(m.add(p, u, -length - 2), end, radius))
    selected = [edge for edge in tool.edges if circle_at(edge, end, radius)]
    assert len(selected) == 1
    edges = adsk.core.ObjectCollection.create()
    edges.add(selected[0])
    features = scratch.rootComponent.features.filletFeatures
    inp = features.createInput()
    inp.edgeSetInputs.addConstantRadiusEdgeSet(edges, adsk.core.ValueInput.createByReal(0.200 / 10), False)
    features.add(inp)
    result = tm.copy(tool)
    tool.deleteMe()
    return result


def parts_for(m, p, u, outer, lips):
    tm = adsk.fusion.TemporaryBRepManager.get()
    pos = lambda s: m.add(p, u, s)
    body_r = outer - BODY_CLEARANCE_RADIAL
    cutter = union(tm, [
        lips,
        m.tool(pos(-6.010), pos(BODY_END), body_r),
        m.tool(pos(-12.000), pos(-6.000), NECK_R, body_r),
        m.tool(pos(-75.000), pos(-11.990), NECK_R),
    ])
    holder = boolean(tm,
        m.tool(pos(-100), pos(-40), HOLDER_R),
        m.tool(pos(-101), pos(-39), NECK_R + 0.002),
        adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return cutter, holder


def check_clear(m, scratch, shape, part, contacts):
    hit = m.intersect(shape, part)
    vol = volume_mm3(scratch, hit)
    assert hit.faces.count == 0, ("Colisión con pieza", vol)
    contact_volumes = []
    for shoe in contacts:
        contact_hit = m.intersect(shape, shoe)
        contact_volumes.append(volume_mm3(scratch, contact_hit))
        assert contact_hit.faces.count == 0, ("Colisión con contacto", contact_volumes[-1])
    return {"interseccion_pieza_mm3": vol, "intersecciones_contactos_mm3": contact_volumes}


def run(_context: str):
    m = module("perfilador_geometry", "scripts/fusion_estudio_fabricacion.py")
    app = adsk.core.Application.get()
    tm = adsk.fusion.TemporaryBRepManager.get()
    im = app.importManager
    final_doc = im.importToNewDocument(im.createFusionArchiveImportOptions(str(ROOT / FINAL)))
    final_doc.name = "CUL perfiladores - copia final para comprobación"
    final = only_body(final_doc)
    assert final.faces.count == 817
    blank_doc = im.importToNewDocument(im.createFusionArchiveImportOptions(str(ROOT / BLANK)))
    blank_doc.name = "CUL perfiladores - copia preforma para comprobación"
    blank = only_body(blank_doc)
    scratch_doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    scratch_doc.name = "CUL perfiladores especiales - estudio sin guardar"
    scratch = design(scratch_doc)
    scratch.designType = adsk.fusion.DesignTypes.DirectDesignType
    rows = json.loads((ROOT / AXES).read_text(encoding="utf-8-sig"))["interfaces"]
    measured_lengths = {item["eje"]: item for item in json.loads((ROOT / LENGTHS).read_text(encoding="utf-8-sig"))["ejes"]}
    setup = json.loads((ROOT / SETUP).read_text(encoding="utf-8-sig"))["amarres_culata"][-1]
    contacts = setup["contactos"] + setup["contrapuntos_apriete"]
    assert len(rows) == 8 and len(contacts) == 10
    shoes = []
    for item in contacts:
        m.planar_contact(final, item["punto_mm"], item["normal_exterior"], 6)
        shoes.append(m.tool(item["punto_mm"], m.add(item["punto_mm"], item["normal_exterior"], 20), 6))
    results = []
    exports = []
    for row in rows:
        p, u = row["plano_fondo_punto_mm"], row["direccion_hacia_cuerpo"]
        nominal = row["diametro_caja_estudio_mm"]
        outer, inner = (nominal + D_OFFSET) / 2, (nominal - 1.0) / 2
        pos = lambda s, p=p, u=u: m.add(p, u, s)
        head = profile(scratch, m, p, u, outer, inner, R_OUT, R_IN)
        lips = radial_lips(tm, m, head, p, u, inner, outer)
        cutter, holder = parts_for(m, p, u, outer, lips)
        rotation_sweep = profile(scratch, m, p, u, outer, inner, R_OUT, R_IN, length=APPROACH + 1)

        # Cota superior del intermedio: final U envolvente local. Contiene
        # final U (preforma INTERSECCION envolvente local) por inclusión de
        # conjuntos. Evita el booleano tangente preforma/perfil que produce
        # ASM_INCONS_FACE en una de las cajas. Añade 1micra de solape radial
        # dentro de la ventana para que la unión no sea solo de contacto.
        box_length = abs(min(measured_lengths[row["eje"]]["cota_axial_caja_desde_fondo_mm"]))
        nominal_sweep = profile(scratch, m, p, u, nominal / 2 + 0.001, inner, R_OUT, R_IN, length=box_length + 0.001)
        restored = tm.copy(nominal_sweep)
        rough_radius = nominal / 2 - 0.100
        rough_void = opening_envelope(scratch, m, p, u, rough_radius, APPROACH + 12)
        # La resta del hueco de apertura mantiene la inclusión conservadora.
        stock_envelope = boolean(tm, nominal_sweep, rough_void, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        stock = tm.copy(stock_envelope)
        before_opening = union(tm, [final, restored])
        assert m.intersect(rough_void, final).faces.count == 0, ("Apertura corta la entrega", row["eje"])
        # La fresa tiene 12mm de longitud cortante. El mango no entra en la
        # pared de la caja; se acota todo su giro orbital y aproximación.
        orbit = rough_radius - 10.000
        assert 0 < orbit < 10
        opening_noncut = {
            "mango_fresa": m.tool(pos(ROUGH_STOP - 75 - APPROACH), pos(ROUGH_STOP - 12), 9.980 + orbit + 0.005),
            "portaherramientas_fresa": m.tool(pos(ROUGH_STOP - 110 - APPROACH), pos(ROUGH_STOP - 65), 20.000 + orbit + 0.005),
        }
        opening_checks = {name: check_clear(m, scratch, shape, before_opening, shoes) for name, shape in opening_noncut.items()}
        opening_against_contacts = []
        for shoe in shoes:
            hit = m.intersect(rough_void, shoe)
            opening_against_contacts.append(volume_mm3(scratch, hit))
            assert hit.faces.count == 0
        intermediate = union(tm, [final, stock])
        finished = boolean(tm, intermediate, rotation_sweep, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        remaining_stock = boolean(tm, finished, final, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert remaining_stock.faces.count == 0, ("Sobremetal sin retirar", row["eje"], volume_mm3(scratch, remaining_stock))

        # La pieza nominal puede ser cortada dentro de la ventana dimensional
        # adoptada. No se considera automáticamente una interferencia.
        allowance = profile(scratch, m, p, u, (nominal + 0.014) / 2, inner + 0.003,
                            0.076, 0.022, length=APPROACH + 2, axial_shift=0.010)
        nominal_removed = m.intersect(final, rotation_sweep)
        forbidden = boolean(tm, nominal_removed, allowance, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert forbidden.faces.count == 0, ("Corte fuera de tolerancia", row["eje"], volume_mm3(scratch, forbidden))
        # Envolventes CONTINUAS del giro y avance/retirada, conservadoras.
        # El cuerpo y holder no cortan; el cabezal corta por delante de ellos.
        sweeps = {
            "cuerpo_y_transicion": m.tool(pos(-12 - APPROACH - 0.010), pos(BODY_END + 0.010), outer - BODY_CLEARANCE_RADIAL + 0.005),
            "cuello": m.tool(pos(-75 - APPROACH - 0.010), pos(-11.980), NECK_R + 0.005),
            "portaherramientas": m.tool(pos(-100 - APPROACH - 0.010), pos(-39.990), HOLDER_R + 0.005),
        }
        noncutting = {name: check_clear(m, scratch, shape, intermediate, shoes) for name, shape in sweeps.items()}
        final_cutter_check = check_clear(m, scratch, cutter, finished, shoes)
        cut_contact_volumes = []
        for shoe in shoes:
            hit = m.intersect(rotation_sweep, shoe)
            cut_contact_volumes.append(volume_mm3(scratch, hit))
            assert hit.faces.count == 0
        results.append({
            "eje": row["eje"], "punto_fondo_mm": p, "direccion_avance": u,
            "diametro_nominal_caja_mm": nominal, "diametro_filo_objetivo_mm": nominal + D_OFFSET,
            "apertura": {"radio_interpolacion_mm": orbit, "fondo_s_mm": ROUGH_STOP,
                         "profundidad_desde_boca_mm": box_length + ROUGH_STOP,
                         "mango_y_portaherramientas": opening_checks,
                         "corte_fuera_del_final_mm3": 0.0,
                         "barrido_contra_10_contactos_mm3": opening_against_contacts},
            "barrido_axial_mm": [-APPROACH, 0], "barrido_giro_grados": [0, 360],
            "cota_superior_stock_anadido_mm3": volume_mm3(scratch, stock),
            "sobremetal_remanente_mm3": 0.0, "corte_fuera_de_ventana_mm3": 0.0,
            "corte_nominal_dentro_de_tolerancia_mm3": volume_mm3(scratch, nominal_removed),
            "no_cortantes": noncutting, "conjunto_en_fin_de_corte": final_cutter_check,
            "barrido_cortante_contra_10_contactos_mm3": cut_contact_volumes,
        })
        if nominal not in [item["diametro_nominal_caja_mm"] for item in exports]:
            model_doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            model_doc.name = f"Perfilador CUL especial {nominal:g} - conjunto de estudio"
            model_design = design(model_doc)
            model_design.designType = adsk.fusion.DesignTypes.DirectDesignType
            tool_body = model_design.rootComponent.bRepBodies.add(tm.copy(cutter))
            tool_body.name = "Monobloque y envolventes conservadoras de dos filos de forma"
            holder_body = model_design.rootComponent.bRepBodies.add(tm.copy(holder))
            holder_body.name = "Portapinzas especial de estudio Ø21 y alojamiento Ø14"
            path = ROOT / f"data/cad/herramientas/perfilador-cajas-{nominal:g}.step"
            path.parent.mkdir(parents=True, exist_ok=True)
            assert model_design.exportManager.execute(model_design.exportManager.createSTEPExportOptions(str(path), model_design.rootComponent))
            exports.append({"diametro_nominal_caja_mm": nominal, "archivo": path.relative_to(ROOT).as_posix(),
                            "coordenadas": "Posición de trabajo del primer eje de la familia; sistema global de la culata.",
                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        print("Perfilador comprobado, eje", row["eje"], "sin corte prohibido ni colisión con los diez contactos")

    # Presupuesto conservador: toda la fuerza radial en el extremo del cuello.
    E = 600000.0  # MPa, valor elegido de estudio, no certificado de metal duro.
    force = 12.0  # N = 1200 N/mm² × 2 labios × 0,5 mm × 0,01 mm.
    I = math.pi * (2 * NECK_R) ** 4 / 64
    deflection = force * 40 ** 3 / (3 * E * I)
    inputs = [FINAL, BLANK, AXES, SETUP, PARAMS, LENGTHS, "scripts/fusion_perfilador_cajas.py", "scripts/fusion_estudio_fabricacion.py"]
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(), "estado": "diseno_geometrico_de_estudio_comprobado",
        "liberacion_produccion": False,
        "fuente": "MCP Fusion; copias temporales de los archivos F3D locales identificados por huella.",
        "diseno": {
            "tipo": "Perfilador monobloque de metal duro micrograno, dos labios opuestos; filo de forma rectificado o por láser, pulido para aluminio.",
            "codigo": "UT-CUL-P31 y UT-CUL-P35, diseños propios; no referencias comerciales",
            "filo": {"radios_mm": [R_OUT, R_IN], "anchura_tangencial_mm": LIP_TANGENTIAL_WIDTH,
                     "raiz_radial_respecto_Dinterior_mm": -LIP_RADIAL_ROOT, "longitud_axial_mm": [-1, NOSE_LENGTH],
                     "alivio_frontal_y_periferico_grados": 7, "desprendimiento_grados": 10,
                     "limite_modelo": "Los sólidos de labio contienen conservadoramente el material tras los alivios y flautas. El perfil de corte sí contiene ambos acuerdos. El giro completo usa el perfil anular, no un cilindro sin radios."},
            "cuerpo": {"diametro_mm": "D de filo menos 0,460", "s_axial_mm": [-6.010, BODY_END]},
            "transicion": {"s_axial_mm": [-12, -6], "radio_inicial_mm": NECK_R, "radio_final_mm": "D de filo/2 menos0,230"},
            "mango": {"diametro_mm": 2 * NECK_R, "s_axial_mm": [-75, -11.990], "salida_desde_mordaza_mm": 40},
            "portaherramientas": {"diametro_exterior_mm": 2 * HOLDER_R, "longitud_mm": 60, "boca_en_s_mm": -40,
                                  "alojamiento_mm": 14.004, "longitud_agarrada_mm": 35,
                                  "requisitos": "Portapinzas de precisión diseñado; fuerza normal de apriete≥3000N, par resistente≥2Nm, salto radial verificado≤0,001mm. Su unión a máquina se sitúa por detrás de s=-100 y debe respetar el espacio libre del montaje. No es el adaptador EH del desbaste."},
        },
        "preparacion": {"diametro_rough_mm": "D nominal menos0,200", "fondo_s_mm": ROUGH_STOP,
                        "herramienta": "Fresa de metal duro Ø20, tres labios, longitud cortante12mm, esquinaR0,200, mangoØ20, longitud75mm; definición funcional de estudio, sin código comercial atribuido.",
                        "mango_y_portaherramientas": "Mango no cortante máximoØ19,960 detrás de12mm cortantes. Portaherramientas exteriorØ40 entre65y110mm detrás de punta; todo el giro orbital se verifica mediante envolventes conservadoras.",
                        "estrategia": "Interpolación helicoidal coaxial desde el prenúcleo, paso axial1,7mm/vuelta; radio5,4mm en escape y7,4mm en admisión. Última vuelta al fondo s=-0,270. La fresa debe admitir rampa≥3grados y corte al centro.",
                        "condiciones_elegidas": {"vc_m_min": 200, "fz_mm_diente": 0.030, "labios": 3, "paso_axial_mm_vuelta": 1.7},
                        "tolerancia_diametro_rough_mm": 0.020, "tolerancia_fondo_rough_mm": 0.020,
                        "holgura_constructiva_minima_cuerpo_radial_mm": 0.110,
                        "holgura_constructiva_minima_cuerpo_axial_mm": 0.100,
                        "criterio": "El intermedio es una cota superior: cuerpo final unido a la envolvente local completa, con1micra de solape radial, menos el hueco de aperturaR0,2. Contiene el stock que se obtendría intersectando esa envolvente con la preforma. Puede añadir material ficticio conservador en huecos existentes; sus volúmenes no son un arranque real ni sirven para tiempos. El resto conserva el estado acabado anterior. CoroBore queda como comparador; la apertura elegida usa fresado circular.",
                        "secuencia": "Abrir dejando0,10mmradial y al menos0,270mmaxial. Perfilador en el mismo eje de la guía: aproximación, rotación y avance axial hasta s=0, pasada sin avance de dos vueltas y retirada coaxial con giro. Los dos labios terminan pared, plano y las dos transiciones en esa misma referencia."},
        "condiciones_elegidas": {"vc_m_min": 120, "fn_mm_rev": 0.020, "labios": 2,
                                 "refrigeracion": "Emulsión filtrada apta para aluminio; concentración por compatibilidad del fluido seleccionado.",
                                 "estado": "Punto inicial de puesta a punto, elegido por ingeniería; no recomendación de fabricante ni Ra demostrado."},
        "cadena_de_tolerancias": {"Dext_mm": "nominal+0,010±0,004", "Dint_mm": "nominal−1±0,006",
                                  "Rext_mm": "0,080±0,004", "Rint_mm": "0,020±0,002", "U_llano_mm": 0.010,
                                  "llano_min_menos_U_mm": 0.384, "llano_requerido_mm": 0.350,
                                  "cota": "(Dext_min−Dint_max)/2−Rext_max−Rint_max−U =0,384 mm. Medir además la forma continua: no sustituye su recepción."},
        "presupuesto_flexion": {"E_hipotesis_MPa": E, "carga_radial_hipotesis_N": force,
                                "L_mm": 40, "delta_mm": deflection,
                                "limite": "Viga uniforme de Ø14; no incluye flexibilidad de máquina, pinza ni transición. Revisar con medida de perfil/diámetro en puesta a punto; no acredita capacidad."},
        "modelo_y_limites": "Envolventes conservadoras continuas de rotación y traslación, sobre los ocho ejes y diez contactos cilíndricos del útil ya definido. No verifica el volumen de bridas y anclajes que ese útil ideal no contiene, ni un husillo de una máquina aún no seleccionada. Son requisitos de materialización del diseño de estudio, no resultados de pieza.",
        "aceptacion": "Ø, coaxialidad, fondo y Ra del documento dueño. Perfil completo a20°C y ancho medido−U≥0,350 en toda la circunferencia; Rmedido+U≤máximos. Probeta de puesta a punto con mismo material/reserva/amarre; ajustar diámetro, runout y avance hasta cumplir, antes de fabricación.",
        "cajas": results, "modelos_step": exports,
        "huellas_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in inputs},
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("COMPLETADO: ocho cajas y diez contactos por eje; dos conjuntos STEP exportados; documentos originales intactos")
