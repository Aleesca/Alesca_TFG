"""Propuesta local condicional: arco de nariz, separación axial y arrastre.

Lee evidencia nominal de Fusion desde el almacén. No resta toros ni calcula
viruta; el contacto continuo del perfil no acredita avance por revolución.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path

import almacen_datos as datos
from calcular_verificaciones_cig02e import friccion_cilindrica, reacciones_transversales

EVIDENCIA = "data/fabricacion/resultados/transicion-cig02e.json"
ROOT = Path(__file__).resolve().parents[1]


def esquina_redondeada(radio, cuello):
    """Residuo de la envolvente meridional ideal tangente a cara y cuello.

    u=x+76, v=r-16. En [0,rho]^2 queda el exterior del cuarto de
    círculo de centro (rho,rho). Integramos 2*pi*(R+v) du dv.
    No es una simulación del filo real ni una cota del error del kernel.
    """
    if not all(math.isfinite(x) for x in (radio, cuello)) or min(radio, cuello) <= 0:
        raise ValueError("Radios finitos positivos")
    area = radio**2 * (1 - math.pi / 4)
    momento = radio**3 * (5 / 6 - math.pi / 4)
    delta = radio * (1 - 1 / math.sqrt(2))
    return {
        "area_meridional_mm2": area,
        "volumen_revolucion_ideal_mm3": 2 * math.pi * (cuello * area + momento),
        "desviacion_por_coordenada_mm": delta,
        "distancia_en_bisectriz_mm": delta * math.sqrt(2),
    }


def angulo_interior_desde_arco(barrido_grados):
    """Enlace circular convexo tangente a dos rectas: beta=180-barrido."""
    if not math.isfinite(barrido_grados) or not 0 < barrido_grados < 180:
        raise ValueError("Barrido convexo entre 0 y 180 grados")
    return 180 - barrido_grados


def extraer_objetivo(cad):
    """Lee el perfil axial de la importación, no de índices de caras."""
    faces = cad["archivos"]["objetivo"]["cuerpos"][0]["caras_locales_y_referencias"]
    cone = next(f for f in faces if f["tipo"].endswith("Cone"))
    if (
        abs(cone["eje"][0] + 1) > 1e-8
        or abs(cone["semiangulo_rad"] - math.pi / 4) > 1e-8
    ):
        raise ValueError("Este modelo local requiere el cono axial de45 grados")
    x0, x1 = cone["caja_mm"][0][0], cone["caja_mm"][1][0]
    r0 = max(abs(p[i]) for p in cone["caja_mm"] for i in (1, 2))
    r1 = r0 - (x1 - x0) * math.tan(cone["semiangulo_rad"])
    neck = next(f for f in faces if f["tipo"].endswith("Cylinder"))
    face = next(
        f
        for f in faces
        if f["tipo"].endswith("Plane") and abs(f["caja_mm"][0][0] - x1) < 1e-6
    )
    if abs(neck["caja_mm"][0][0] - x1) > 1e-6 or abs(face["caja_mm"][1][2] - r1) > 1e-6:
        raise ValueError("No coincide la unión nominal cono-cara-cuello")
    return {
        "cono_x_mm": [x0, x1],
        "cono_r_mm": [r0, r1],
        "cuello_radio_mm": neck["radio_mm"],
        "Bprima_x_mm": neck["caja_mm"][1][0],
    }


def calcular():
    cad = datos.load(EVIDENCIA, pointer="/cad")
    for entry in cad["archivos"].values():
        sha = hashlib.sha256((ROOT / entry["archivo"]).read_bytes()).hexdigest()
        if sha != entry["sha256"]:
            raise ValueError("Entrada CAD revisada: " + entry["archivo"])
    target = extraer_objetivo(cad)
    x0, x1 = target["cono_x_mm"]
    r0, r1 = target["cono_r_mm"]
    neck_r = target["cuello_radio_mm"]
    parts = cad["archivos"]["conjunto"]["cuerpos"]
    insert = next(b for b in parts if b.get("arcos_R079375"))
    # Nariz de menor Z en la pose comercial transformada. Índices no transferidos.
    arc = min(insert["arcos_R079375"], key=lambda a: a["centro_mm"][2])
    rho = arc["radio_mm"]
    angles = arc["angulos_xz_grados"]
    # Desenvolver por el punto medio: recorrido decreciente -58 -> -183.
    start, middle, end = angles
    while end > middle:
        end -= 360
    if (
        not start > middle > end
        or abs((start - end) * math.pi / 180 * rho - arc["longitud_mm"]) > 1e-7
    ):
        raise ValueError("Arco distinto al esperado")
    interior = angulo_interior_desde_arco(start - end)
    if abs(interior - 55) > 1e-6:
        raise ValueError(
            "La nariz candidata no corresponde al vértice nominal de 55 grados"
        )
    normals = {"cara": -180.0, "cono_45": -135.0, "cuello": -90.0}
    coverage = {
        name: {
            "angulo_contacto_grados": angle,
            "en_arco": end <= angle <= start,
            "margen_a_extremo_arco_grados": min(angle - end, start - angle),
        }
        for name, angle in normals.items()
    }
    # Cono de45 grados; coordenadas procedentes de la evidencia nominal.
    cx_min = x0 + rho / math.sqrt(2)
    min_x = min(b["caja_mm"][0][0] for b in parts)
    native_cx = arc["centro_mm"][0]
    swept_min_x = cx_min + min_x - native_cx
    h4_faces = cad["archivos"]["h4"]["cuerpos"][0]["caras_locales_y_referencias"]
    h4_cone = next(f for f in h4_faces if f["tipo"].endswith("Cone"))
    point_x, point_r = cx_min - rho, r0 + rho / math.sqrt(2)
    stock_r = h4_cone["radio_mm"] + (h4_cone["origen_mm"][0] - point_x) * math.tan(
        h4_cone["semiangulo_rad"]
    )
    nose_front = max(
        (f for f in h4_faces if f["tipo"].endswith("Plane")),
        key=lambda f: f["caja_mm"][0][0],
    )
    nose_x = nose_front["caja_mm"][0][0]
    nose_r = max(abs(p[i]) for p in nose_front["caja_mm"] for i in (1, 2))
    collar = next(
        f
        for f in h4_faces
        if f["tipo"].endswith("Cylinder") and abs(f["radio_mm"] - 34.5) < 1e-6
    )
    collar_end = collar["caja_mm"][1][0]
    support_end = max(
        f["caja_mm"][1][0]
        for f in h4_faces
        if f["tipo"].endswith("Cylinder") and abs(f["radio_mm"] - 32.3) < 1e-6
    )
    cases = datos.load(
        "data/fabricacion/casos-comprobacion-amarres.json",
        pointer="/definicion_operativa/CIG-EXT/hipotesis_numericas",
    )
    ft, fa = cases["Ft_N"] * cases["mayoracion"], cases["Fa_N"] * cases["mayoracion"]
    load_cases = []
    for name, x, r in (
        ("cono_preparado", -78.5, 34.5),
        ("cara_preparada", -75, 31),
        ("cuello_preparado", -75, 17),
        ("Bprima_preparada", nose_x, nose_r),
        ("Bprima_final", target["Bprima_x_mm"], neck_r),
    ):
        load_cases.append(
            {
                "tramo": name,
                "punto_hipotetico_x_r_mm": [x, r],
                "par_corte_hipotetico_Nm": ft * r / 1000,
                "reacciones_tangenciales_N": reacciones_transversales(
                    -617.5, -127.5, x, ft
                ),
                "reacciones_radiales_N": reacciones_transversales(
                    -617.5, -127.5, x, cases["Fr_N"] * cases["mayoracion"]
                ),
                "hipotesis_arrastre": "La criba conjunta con15kN presupone ambas bandas motrices, con reparto ideal. Una banda pasiva no aporta par motor.",
                "friccion": [
                    {
                        "mu_hipotetico": mu,
                        **friccion_cilindrica(
                            cases["normal_total_N"], mu, 32.3, ft * r / 1000, fa
                        ),
                    }
                    for mu in (0.1, 0.2, 0.3)
                ],
                "criba_solo_par_una_motriz_50porciento": [
                    {
                        "mu_hipotetico": mu,
                        "normal_motriz_hipotetica_N": cases["normal_total_N"] * 0.5,
                        "capacidad_solo_par_Nm": mu
                        * cases["normal_total_N"]
                        * 0.5
                        * 32.3
                        / 1000,
                        "reserva_solo_par_ideal": mu
                        * cases["normal_total_N"]
                        * 0.5
                        * 32.3
                        > ft * r,
                    }
                    for mu in (0.1, 0.2, 0.3)
                ],
            }
        )
    return {
        "estado": "propuesta_parcial_no_adoptada",
        "objetivo_medido": target,
        "fuentes": {
            EVIDENCIA + "#/cad": "huellas individuales contrastadas",
            "data/fabricacion/casos-comprobacion-amarres.json": datos.digest(
                "data/fabricacion/casos-comprobacion-amarres.json"
            ),
        },
        "arco_candidato": {
            "centro_nativo_mm": arc["centro_mm"],
            "radio_mm": rho,
            "angulo_interior_tangentes_grados": interior,
            "intervalo_angular_desenvuelto_grados": [end, start],
            "contactos": coverage,
            "limite": "Margen angular al extremo geométrico, no ángulo de incidencia ni garantía de filo efectivo o corte.",
        },
        "perfil_continuo_ideal": {
            "vertice_enlace_cono_cara_x_r_mm": [x1, r1],
            "cono_centro_extremos_x_r_mm": [
                [x + rho / math.sqrt(2), r0 - (x - x0) + rho / math.sqrt(2)]
                for x in (x0, x1)
            ],
            "enlace_convexo_cono_cara": "C=(-76,30)+rho*(cos(a),sin(a)), a de 45 a 0 grados; contacto de -135 a -180 grados",
            "cara_centro_x_mm": x1 + rho,
            "parada_radio_centro_conservando_R17_mm": 17 + rho,
            "parada_radio_centro_tras_acabar_R16_mm": neck_r + rho,
            "limite": "Contacto continuo en sección nominal y giro ideal; sin discretizar. No acredita stock previo, mango/flanco, entradas, enlaces en material ni avance helicoidal.",
        },
        "separacion_axial_condicional": {
            "x_min_conjunto_mm": swept_min_x,
            "extremo_collar_R345_x_mm": collar_end,
            "hasta_collar_R345_mm": swept_min_x - collar_end,
            "hasta_apoyo_R323_terminado_en_menos805_mm": swept_min_x - support_end,
            "hasta_anillo_cercano_terminado_en_menos120_mm": swept_min_x + 120,
            "dominio": "Solo traslaciones del conjunto comercial con centro X>=-78+rho/sqrt(2), Y de nariz=0 y giros alrededor de X. Incluye corredor propuesto R36 y retiradas hacia +X; no giros de orientación ni llegada inicial desde máquina.",
            "limite": "Separación de cajas X en continuo respecto a bandas y anillos contenidos en ellas, sin holgura radial, tornillos, carcasa o amarre real acreditados. No prueba conservación del resto de reservas.",
            "aceptacion_con_tolerancias": None,
            "reserva_local": "La separación al collar no acredita corte del cono preparado o collar ni margen con tolerancias,U,deflexión o estado previo desconocidos.",
        },
        "diagnostico_nariz_contra_cono_H4": {
            "punto_nariz_x_r_mm": [point_x, point_r],
            "radio_cono_H4_en_x_mm": stock_r,
            "penetracion_radial_en_sobremetal_mm": stock_r - point_r,
            "limite": "Diagnóstico analítico de la sección del cono nominal H4. Posición de acabado contra stock inicial, no acceso libre. No distingue material cortable de colisión no cortante ni demuestra retirada previa.",
        },
        "entradas_enlaces_candidatos": {
            "capas_cara_x_mm": [-75.25, -75.5, -75.75, -76],
            "radio_corredor_centro_mm": 36,
            "retirada_axial_mm": 1,
            "cota_inferior_radio_conjunto_en_corredor_mm": 36
            + min(b["caja_mm"][0][2] for b in parts)
            - arc["centro_mm"][2],
            "estado": "Parámetros propuestos, sin barrido contra estados de material generados. La cota radial de caja en R36 no valida entrada, retirada ni retorno completo.",
        },
        "rincón_modelo_ideal": esquina_redondeada(rho, neck_r),
        "cargas_locales_hipoteticas": load_cases,
        "limites": "No cambia objetivo, H4, reservas, fuerzas, precarga ni tiempos. No valida arrastre: faltan cargas reales, fricción, normal efectiva en giro, equilibrio local, presión, rigidez y maniobra. La esquina viva sigue pendiente de herramienta/operación diferente o criterio autorizado. Sin U ni aceptación axial.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--guardar",
        action="store_true",
        help="Incorpora cálculo y huellas al registro de evidencia, sin cambiar CAD o tiempos",
    )
    args = parser.parse_args()
    result = calcular()
    if args.guardar:
        record = datos.load(EVIDENCIA)
        record["calculo"] = result
        previous_hashes = record.get("sha256_scripts", {})
        fusion_script = "scripts/fusion_inspeccionar_transicion_cig02e.py"
        fusion_path = ROOT / fusion_script
        record["sha256_scripts"] = {
            fusion_script: (
                hashlib.sha256(fusion_path.read_bytes()).hexdigest()
                if fusion_path.exists()
                else previous_hashes.get(
                    fusion_script,
                    "f53a7fe7eeac2ef97991cdb2b5add6a7ef6a0ed0b77b63de2890ba47435e2dcf",
                )
            ),
            "scripts/calcular_transicion_cig02e.py": hashlib.sha256(
                (ROOT / "scripts/calcular_transicion_cig02e.py").read_bytes()
            ).hexdigest(),
        }
        datos.save(EVIDENCIA, record, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
