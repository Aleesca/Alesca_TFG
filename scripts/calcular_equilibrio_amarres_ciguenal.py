"""Equilibrio rígido de las hipótesis ya escritas en los amarres del cigüeñal.

Lee los casos, el agarre medido de los extremos preparados y las bocas de
taladrado. No acredita un útil, no ejecuta FEM y no traslada fuerzas de un
caso a otro. La presión del primer agarre en bruto no se calcula: no hay
diámetro medido. Los 40 N del talón no entran como contacto.
"""

import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/fabricacion"
MU = (0.10, 0.15, 0.20, 0.30)
# Tres mordazas de 90°, la misma cobertura del montaje excéntrico.
COBERTURA_MORDAZAS = 0.75


def read(path):
    return _datos_sqlite.load(ROOT / path)


def pressure_mpa(normal_n, diameter_mm, length_mm):
    area = COBERTURA_MORDAZAS * math.pi * diameter_mm * length_mm
    return normal_n / area


def friction_nm(mu, normal_n, radius_m):
    return mu * normal_n * radius_m


def axial_n(mu, normal_n):
    return mu * normal_n


def senses(value):
    return {"positivo": value, "negativo": -value}


def _step_entities(path):
    import re

    text = _datos_sqlite.read_text(path, encoding="utf-8", errors="replace")
    return {
        int(match.group(1)): (match.group(2), match.group(3))
        for match in re.finditer(r"#(\d+)=([A-Z0-9_]+)\((.*)\)\s*;", text)
    }


def _face_xs(entities, face_id):
    import re

    seen = set()
    points = []

    def walk(entity_id):
        if entity_id in seen or entity_id not in entities:
            return
        seen.add(entity_id)
        kind, body = entities[entity_id]
        if kind == "CARTESIAN_POINT":
            numbers = re.findall(r"[-+]?\d+(?:\.\d+)?(?:E[-+]?\d+)?", body)
            points.append(float(numbers[-3]))
            return
        for ref in (int(item) for item in re.findall(r"#(\d+)", body)):
            walk(ref)

    walk(face_id)
    return min(points), max(points)


def asiento_preforma():
    """Cilindros de extremo de PF-CIG-02, no el forjado del proveedor.

    La cara Ø156 está entre x = −659,7 y −640 mm. La cara Ø36 llega de
    x = −76 a 73 mm; el asiento de nariz usa solo los 40 mm ya definidos
    para el agarre preparado, contados desde la cara x = 73 mm.
    """

    entities = _step_entities(
        DATA.parent / "cad/estudio/preforma-ciguenal-estudio.step"
    )
    flange_x = _face_xs(entities, 2100)
    nose_x = _face_xs(entities, 2157)
    assert flange_x == (-659.7, -640.0)
    assert nose_x == (-76.0, 73.0)
    nose_length = 40.0
    assert nose_x[1] - nose_length >= nose_x[0]
    return {
        "brida": {
            "diametro_mm": 156.0,
            "longitud_mm": round(flange_x[1] - flange_x[0], 3),
            "intervalo_x_mm": [flange_x[0], flange_x[1]],
        },
        "nariz": {
            "diametro_mm": 36.0,
            "longitud_mm": nose_length,
            "intervalo_x_mm": [round(nose_x[1] - nose_length, 3), nose_x[1]],
            "cilindro_medido_mm": [nose_x[0], nose_x[1]],
        },
    }


def presion_de_mordaza(normal_total, mordazas, diameter_mm, length_mm):
    """Cada mordaza ocupa 90°: tres arcos cubren el factor 0,75 ya usado."""

    normal_one = normal_total / mordazas
    arc = COBERTURA_MORDAZAS * math.pi * diameter_mm / mordazas
    area = arc * length_mm
    return normal_one / area, area


def lado_patin_mm():
    text = _datos_sqlite.read_text(ROOT / "scripts/calcular_montaje_excentrico.py", encoding="utf-8")
    assert "64.6 * 20.0" in text
    return 20.0


def patin(precarga_n):
    side = lado_patin_mm()
    area = side * side
    return {
        "lado_mm": side,
        "area_mm2": area,
        "presion_media_MPa": round(precarga_n / area, 3),
        "que_es": (
            "Cuadrado de estudio. El lado es el ancho axial de 20 mm ya "
            "usado en el anillo del montaje excéntrico. No es el rodillo "
            "Atling ni un patín medido. La precarga no se sube."
        ),
    }


def holds(capacity, demand):
    """Sin deslizamiento solo si la capacidad supera la demanda.

    El cierre excéntrico usa la misma desigualdad estricta. Igualar la
    demanda deja el contacto en el límite y no cuenta como reserva.
    """

    return capacity > demand


def calcular():
    cases = read("data/fabricacion/casos-comprobacion-amarres.json")
    grips = read("data/fabricacion/comprobacion-montaje-excentrico.json")[
        "cierre_areas_B_D_E_F"
    ]["area_B_amarre_transmision_y_apoyos"]["agarre_extremos_preparados"]
    zones = read("data/fabricacion/soluciones-procesos-posteriores.json")["induccion"][
        "zonas"
    ]
    mouths = read("data/fabricacion/cargas-taladrado-candidatas.json")
    protocol = cases["protocolo_comprobacion"]["criterio_general"]
    assert "0,10/0,20/0,30" in protocol

    flange = grips["brida"]
    nose = grips["nariz"]
    published_flange = flange["presion_media_mordazas_MPa"]
    published_nose = nose["presion_media_mordazas_MPa"]
    assert (
        abs(
            pressure_mpa(
                flange["fuerza_normal_total_N"],
                flange["diametro_mm"],
                flange["longitud_agarre_mm"],
            )
            - published_flange
        )
        < 5e-4
    )
    assert (
        abs(
            pressure_mpa(
                nose["fuerza_normal_total_N"],
                nose["diametro_mm"],
                nose["longitud_agarre_mm"],
            )
            - published_nose
        )
        < 5e-4
    )

    operative = cases["definicion_operativa"]
    ext = operative["CIG-EXT"]["hipotesis_numericas"]
    tor = operative["CIG-TOR"]["hipotesis_numericas"]
    rect = operative["CIG-RECT"]["hipotesis_numericas"]
    deb = operative["CIG-DEB"]["hipotesis_numericas"]
    tal = operative["CIG-TAL"]["hipotesis_numericas"]
    term = operative["CIG-TERM"]["hipotesis_numericas"]

    radius_flange = flange["diametro_mm"] / 2000
    radius_nose = nose["diametro_mm"] / 2000
    mains = [zone for zone in zones if zone["familia"] == "apoyo"]
    pins = [zone for zone in zones if zone["familia"] == "munequilla"]
    assert len(zones) == 9 and len(mains) == 5 and len(pins) == 4
    pregrind = mains[0]["diametro_pre_rectificado_mm"]
    nominal_main = mains[0]["diametro_nominal_mm"]
    nominal_pin = pins[0]["diametro_nominal_mm"]
    assert all(zone["diametro_pre_rectificado_mm"] == pregrind for zone in mains)
    assert all(zone["diametro_nominal_mm"] == nominal_main for zone in mains)
    assert all(zone["diametro_nominal_mm"] == nominal_pin for zone in pins)
    radius_main = pregrind / 2000

    def chuck_pair(normal_each, torque_nm, grip_radii=None):
        rf, rn = grip_radii or (radius_flange, radius_nose)
        rows = []
        for mu in MU:
            torque_flange = friction_nm(mu, normal_each, rf)
            torque_nose = friction_nm(mu, normal_each, rn)
            axial_one = axial_n(mu, normal_each)
            rows.append(
                {
                    "mu": mu,
                    "par_brida_Nm": round(torque_flange, 3),
                    "par_nariz_Nm": round(torque_nose, 3),
                    "par_dos_extremos_Nm": round(torque_flange + torque_nose, 3),
                    "nariz_sola_cubre_el_par": holds(torque_nose, torque_nm),
                    "dos_extremos_cubren_el_par": holds(
                        torque_flange + torque_nose, torque_nm
                    ),
                    "axial_un_extremo_N": round(axial_one, 3),
                    "axial_dos_extremos_N": round(2 * axial_one, 3),
                }
            )
        return rows

    fa_ext = ext["Fa_N"] * ext["mayoracion"]
    fr_ext = ext["Fr_N"] * ext["mayoracion"]
    normal_jaw = ext["normal_total_N"] / ext["mordazas"]
    seat = asiento_preforma()
    seat_rows = {}
    for name, item in seat.items():
        pressure, area = presion_de_mordaza(
            ext["normal_total_N"],
            ext["mordazas"],
            item["diametro_mm"],
            item["longitud_mm"],
        )
        seat_rows[name] = {
            **item,
            "area_de_una_mordaza_mm2": round(area, 3),
            "presion_media_MPa": round(pressure, 3),
        }
    ext_result = {
        "agarre_bruto": {
            "longitud_mm": ext["longitud_agarre_bruto_mm"],
            "estado_longitud": ext["longitud_agarre_bruto_estado"],
            "presion_MPa": None,
            "par": None,
            "motivo": (
                "No hay diámetro medido del apoyo de forja. "
                "Con 30 mm supuestos la presión seguiría inventando el área. "
                "No se usa el Ø80 equivalente del tiempo."
            ),
        },
        "extremos_preparados": {
            "geometria": (
                "La de CIG-01 ya usada por el montaje excéntrico: "
                "Ø154×16,7 mm y Ø34×40 mm."
            ),
            "presion_con_15000_N_MPa": {
                "brida": published_flange,
                "nariz": published_nose,
            },
            "comparacion_80_MPa": (
                "Esas presiones quedan por debajo de 80 MPa. Ese límite solo "
                "está justificado donde el diseño ya lo aplica; no es el "
                "admisible medido de la mordaza."
            ),
        },
        "axial": {
            "fuerza_mayorada_N": senses(fa_ext),
            "hacia_el_tope": fa_ext <= ext["tope_axial_N"],
            "tope_N": ext["tope_axial_N"],
            "sentido_opuesto_por_friccion": [
                {
                    "mu": mu,
                    "capacidad_N": round(axial_n(mu, ext["normal_total_N"]), 3),
                    "cubre": holds(axial_n(mu, ext["normal_total_N"]), fa_ext),
                }
                for mu in MU
            ],
        },
        "radial_contra_una_mordaza": {
            "fuerza_mayorada_N": senses(fr_ext),
            "normal_de_una_mordaza_N": normal_jaw,
            "sigue_compresiva_si_toda_la_fuerza_cae_en_una": holds(normal_jaw, fr_ext),
            "alcance": "Cota, no el reparto real entre las tres mordazas.",
        },
        "asiento_PF_CIG_02": {
            "que_es": (
                "Asiento de estudio en la preforma PF-CIG-02. No es el "
                "forjado del proveedor PF-CIG-01 y no demuestra que esa "
                "forja tenga material. Cada mordaza cubre 90° del "
                "cilindro. El par sigue "
                "abierto: el rozamiento no está medido."
            ),
            "extremos": seat_rows,
        },
    }

    ft_tor = tor["Ft_N"] * tor["mayoracion"]
    fa_tor = tor["Fa_N"] * tor["mayoracion"]
    fr_tor = tor["Fr_N"] * tor["mayoracion"]
    torque_tor = ft_tor * radius_main
    tor_rows = chuck_pair(tor["normal_por_plato_N"], torque_tor)
    for row in tor_rows:
        row["un_extremo_cubre_el_axial"] = holds(row["axial_un_extremo_N"], fa_tor)
        row["dos_extremos_cubren_el_axial"] = holds(row["axial_dos_extremos_N"], fa_tor)
    lunette_sum = tor["lunetas"] * tor["luneta_N"]
    tor_result = {
        "radio_de_filo_m": round(radius_main, 6),
        "diametro_premecanizado_mm": pregrind,
        "par_mayorado_Nm": round(torque_tor, 3),
        "sentidos": (
            "El par cambia de signo con Ft. La fricción se compara con su "
            "módulo; no se suma otra vez r×F."
        ),
        "transmision": tor_rows,
        "presion_mordazas_MPa": {
            "brida": published_flange,
            "nariz": published_nose,
            "normal_N": tor["normal_por_plato_N"],
        },
        "lunetas": {
            "numero": tor["lunetas"],
            "precarga_de_una_N": tor["luneta_N"],
            "precarga_par_N": lunette_sum,
            "fuerza_radial_mayorada_N": senses(fr_tor),
            "reserva_N": round(lunette_sum - fr_tor, 3),
            "el_par_supera_la_radial_mayorada": holds(lunette_sum, fr_tor),
            "patin_de_estudio": patin(tor["luneta_N"]),
        },
    }

    ft_rect = rect["Ft_N"] * rect["mayoracion"]
    fn_rect = rect["Fn_N"] * rect["mayoracion"]
    fa_rect = rect["Fa_N"] * rect["mayoracion"]
    rect_rows = []
    for family, diameter in (
        ("apoyo", nominal_main),
        ("munequilla", nominal_pin),
    ):
        radius = diameter / 2000
        torque = ft_rect * radius
        rows = chuck_pair(rect["normal_por_extremo_N"], torque, (0.076, 0.016))
        for row in rows:
            row["un_extremo_cubre_el_axial"] = holds(row["axial_un_extremo_N"], fa_rect)
            row["dos_extremos_cubren_el_axial"] = holds(
                row["axial_dos_extremos_N"], fa_rect
            )
        rect_rows.append(
            {
                "familia": family,
                "diametro_nominal_mm": diameter,
                "radio_de_filo_m": round(radius, 6),
                "par_mayorado_Nm": round(torque, 3),
                "transmision": rows,
            }
        )
    rect_result = {
        "geometria_referencia": {
            "estado": "Extremos terminados por CIG-02E, antes de CIG-03/CIG-04",
            "brida_diametro_mm": 152.0,
            "nariz_diametro_mm": 32.0,
            "longitudes_agarre_hipoteticas_mm": [16.7, 40.0],
            "limite": "Se conservan longitudes de contacto hipotéticas de 16,7 y 40 mm; verificar huellas y extremos tras tratamiento. No reutilizar Ø154/34 de CIG-02M.",
            "fuente": "docs/definicion-tecnica-piezas.md, CIG-3 y CIG-4; docs/rutas-fabricacion.md, CIG-02E",
        },
        "familias": rect_rows,
        "lunetas": {
            "numero": None,
            "motivo_numero": (
                "El caso dice lunetas en plural y 1000 N, sin fijar cuántas. "
                "No se inventa un par ni se suma su precarga."
            ),
            "precarga_de_una_N": rect["luneta_N"],
            "fuerza_normal_de_muela_sin_mayoracion_N": rect["Fn_N"],
            "fuerza_normal_de_muela_mayorada_N": senses(fn_rect),
            "una_luneta_cubre_la_fuerza_sin_mayoracion": holds(
                rect["luneta_N"], rect["Fn_N"]
            ),
            "una_luneta_cubre_la_fuerza_mayorada": holds(rect["luneta_N"], fn_rect),
            "patin_de_estudio": patin(rect["luneta_N"]),
        },
        "presion_mordazas_MPa": {
            "brida": round(
                pressure_mpa(
                    rect["normal_por_extremo_N"],
                    152.0,
                    flange["longitud_agarre_mm"],
                ),
                3,
            ),
            "nariz": round(
                pressure_mpa(
                    rect["normal_por_extremo_N"],
                    32.0,
                    nose["longitud_agarre_mm"],
                ),
                3,
            ),
            "normal_N": rect["normal_por_extremo_N"],
        },
        "axial_mayorado_N": senses(fa_rect),
    }

    cut = deb["corte_N"] * deb["mayoracion_corte"]
    deb_rows = []
    for mu in MU:
        capacity = axial_n(mu, deb["precarga_V_N"])
        deb_rows.append(
            {
                "mu": mu,
                "capacidad_de_una_V_N": round(capacity, 3),
                "cubre_el_corte_mayorado": holds(capacity, cut),
                "cubre_el_chorro": holds(capacity, deb["chorro_por_boca_N"]),
            }
        )
    deb_result = {
        "corte_mayorado_N": senses(cut),
        "chorro_N": senses(deb["chorro_por_boca_N"]),
        "comprobaciones_separadas": deb_rows,
        "talon_40_N": (
            "La guía de estudio pone la línea del muelle en la dirección "
            "del contacto. 40 N es la consigna del muelle. El rozamiento "
            "no está medido, así que no es un contacto medido ni libera "
            "la inducción."
        ),
        "modelo": (
            "Comparación escalar contra la precarga de una V. No es el "
            "equilibrio de seis reacciones ni libera la inducción."
        ),
    }

    factor = tal["factor_ya_escrito"]
    thrust = mouths["consulta"]["fuerza_avance_N"] * factor
    assert mouths["consulta"]["par_corte_Nm"] == tal["par_de_consulta_Nm"]
    assert len(mouths["bocas"]) == 8
    fx = []
    for mouth in mouths["bocas"]:
        magnitude = math.sqrt(
            sum(component**2 for component in mouth["fuerza_axial_positiva_N"])
        )
        assert abs(magnitude - mouths["consulta"]["fuerza_avance_N"]) < 0.05
        fx.append(abs(mouth["fuerza_axial_positiva_N"][0]) * factor)
    tal_rows = []
    for mu in MU:
        one = axial_n(mu, tal["precarga_V_N"])
        both = axial_n(mu, tal["numero_V"] * tal["precarga_V_N"])
        tal_rows.append(
            {
                "mu": mu,
                "capacidad_una_V_N": round(one, 3),
                "capacidad_dos_V_N": round(both, 3),
                "dos_V_cubren_el_modulo_de_avance": holds(both, thrust),
            }
        )
    tal_result = {
        "avance_escrito_N": thrust,
        "componente_X_maxima_N": round(max(fx), 3),
        "tope_axial_N": tal["tope_axial_N"],
        "el_tope_cubre_la_componente_X_maxima": max(fx) <= tal["tope_axial_N"],
        "friccion": tal_rows,
        "lateral_hipotesis_N": senses(tal["lateral_N"]),
        "modelo": (
            "Condición necesaria sobre el módulo. No reparte las seis "
            "reacciones ni proyecta de nuevo r×F: ese momento ya está en "
            "las bocas y no se suma otra vez. El par de consulta no se "
            "vuelve a multiplicar."
        ),
        "bocas": len(mouths["bocas"]),
    }

    sequences = []
    for index, zone in enumerate(zones):
        others = [item for item_index, item in enumerate(zones) if item_index != index]
        assert all(
            not (
                item["x_min_mm"] == zone["x_min_mm"]
                and item["x_max_mm"] == zone["x_max_mm"]
            )
            for item in others
        )
        sequences.append(
            {
                "zona": index + 1,
                "familia": zone["familia"],
                "llano_excluido_mm": [zone["x_min_mm"], zone["x_max_mm"]],
                "apoyos_radiales_restantes": len(others),
                "reaccion_axial_del_extremo_libre_N": 0,
            }
        )
    term_result = {
        "secuencias": sequences,
        "rpm": term["rpm"],
        "tope_axial": (
            "Cara de brida del útil funcional. El otro extremo queda con "
            "reacción axial nula para no bloquear la dilatación. Ese cero "
            "es la condición de contorno, no una reacción calculada."
        ),
        "precarga_no_usada_N": term["normal_por_extremo_hipotesis_no_ratificada_N"],
        "chorro_no_usado_N": term["chorro_hipotesis_N"],
        "uso_de_esas_hipotesis": (
            "Los 5000 N por extremo no son reacción del útil funcional. "
            "El chorro de 200 N no tiene dirección y no se obtiene de "
            "0,45 MPa. Ninguno entra en el equilibrio."
        ),
        "reacciones_de_peso": None,
        "motivo_peso": (
            "Ocho apoyos para un peso dan un problema hiperestático. "
            "No se reparte el peso a partes iguales y no se usa el centro "
            "de masas del cuerpo ya mecanizado."
        ),
        "hereda_platos_de_torneado": False,
    }

    return {
        "estado": "equilibrio_rigido_de_hipotesis_ejecutado",
        "capacidad_acreditada": False,
        "deformacion_tras_descarga": (
            "No calculada. Este encargo no ejecuta FEM ni genera mallas."
        ),
        "friccion": (
            "Sensibilidad 0,10, 0,15, 0,20 y 0,30. El protocolo escribe "
            "0,10/0,20/0,30 y el cierre excéntrico añade 0,15. No es un "
            "coeficiente medido."
        ),
        "criterio_sin_deslizamiento": (
            "La capacidad tiene que superar la demanda. Igualarla no deja reserva."
        ),
        "generador": "scripts/calcular_equilibrio_amarres_ciguenal.py",
        "CIG-EXT": ext_result,
        "CIG-TOR": tor_result,
        "CIG-RECT": rect_result,
        "CIG-DEB": deb_result,
        "CIG-TAL": tal_result,
        "CIG-TERM": term_result,
        "CIG-EXC": {
            "equilibrio_rigido": (
                "Ya calculado en "
                "data/fabricacion/comprobacion-montaje-excentrico.json. "
                "No se repite."
            ),
            "deformacion_tras_descarga": "Caso definido y no ejecutado.",
            "tiempo_adoptable_s": None,
        },
    }


def main():
    result = calcular()
    _datos_sqlite.save(DATA / "equilibrio-amarres-ciguenal.json", result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    tor = result["CIG-TOR"]["transmision"]
    assert tor[0]["mu"] == 0.10
    assert tor[0]["dos_extremos_cubren_el_par"] is False
    assert tor[1]["mu"] == 0.15
    assert tor[1]["dos_extremos_cubren_el_par"] is True
    assert result["CIG-TOR"]["lunetas"]["el_par_supera_la_radial_mayorada"] is False
    assert result["CIG-TOR"]["lunetas"]["reserva_N"] == 0
    rect = result["CIG-RECT"]["lunetas"]
    assert rect["una_luneta_cubre_la_fuerza_sin_mayoracion"] is False
    assert rect["numero"] is None
    assert result["CIG-TAL"]["friccion"][0]["dos_V_cubren_el_modulo_de_avance"] is False
    assert result["CIG-DEB"]["comprobaciones_separadas"][0]["cubre_el_corte_mayorado"]
    assert result["CIG-EXT"]["agarre_bruto"]["presion_MPa"] is None
    seat = result["CIG-EXT"]["asiento_PF_CIG_02"]["extremos"]
    assert seat["brida"]["presion_media_MPa"] == 2.072
    assert seat["nariz"]["presion_media_MPa"] == 4.421
    assert result["CIG-TOR"]["lunetas"]["patin_de_estudio"]["presion_media_MPa"] == 3.75
    assert result["CIG-RECT"]["lunetas"]["patin_de_estudio"]["presion_media_MPa"] == 2.5
    assert result["CIG-TERM"]["reacciones_de_peso"] is None
    assert all(
        row["reaccion_axial_del_extremo_libre_N"] == 0
        for row in result["CIG-TERM"]["secuencias"]
    )
    print(
        json.dumps(
            {
                "estado": result["estado"],
                "capacidad_acreditada": False,
                "CIG-TOR_par_Nm": result["CIG-TOR"]["par_mayorado_Nm"],
                "CIG-TAL_avance_N": result["CIG-TAL"]["avance_escrito_N"],
                "CIG-TAL_Fx_max_N": result["CIG-TAL"]["componente_X_maxima_N"],
                "CIG-TAL_tope": result["CIG-TAL"][
                    "el_tope_cubre_la_componente_X_maxima"
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
