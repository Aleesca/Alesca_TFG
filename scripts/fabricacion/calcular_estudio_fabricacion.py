"""Cálculos de estudio, sin accionar Fusion ni atribuir ensayos a piezas.

Ejecutar: ./scripts/uv.ps1 run --locked python scripts/fabricacion/calcular_estudio_fabricacion.py
La opción --fusion-sha256 fija la traza CAD del cálculo.
La huella fija la versión de la medición y se contrastan sus dependencias.
El comando publica los resultados derivados en SQLite y conserva los archivos CAD.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_amarres_estudio import head_fixture

ROOT = Path(__file__).resolve().parents[2]
DATA = "data/fabricacion/estudio-fabricacion.json"
SCRIPT = "scripts/fabricacion/calcular_estudio_fabricacion.py"
OUT = "data/definicion-piezas/resultados/estudio-fabricacion-calculos.json"


def digest(path):
    """Calcula el SHA-256 de la representación física o lógica de una fuente."""
    return hashlib.sha256(_datos_sqlite.read_bytes(path)).hexdigest()


def read_source(name):
    """Lee una entrada dentro del proyecto."""
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Fuente fuera del repositorio: {name}")
    return _datos_sqlite.load(path)


def require(condition, message):
    """Rechaza una entrada o un resultado que incumple la condición del estudio."""
    if not condition:
        raise ValueError(message)


def nominal_allowances(data):
    """Deriva las reservas nominales y las contrasta con las partidas declaradas."""
    c = data["preformas"]["culata"]
    guide = c["guias_diametros_mm"]
    boxes = [(hi - lo) / 2 for lo, hi in c["cajas_diametros_mm"]]
    dist = c["distribucion_parcial_diametros_mm"]
    require(math.isclose(boxes[0], boxes[1]), "Cajas con reservas distintas")
    t = data["preformas"]["tapa"]
    tap_d = t["taladros_diametros_mm"]
    values = {
        "culata_inferior": c["inferior_mm"],
        "culata_cierres": c["cierres_mm"],
        "culata_laterales": c["laterales_mm"],
        "culata_guias_radial": (guide[1] - guide[0]) / 2,
        "culata_cajas_radial": boxes[0],
        "culata_distribucion_radial": (dist[1] - dist[0]) / 2,
        "tapa_junta_axial": t["junta_axial_mm"],
        "tapa_taladros_radial": (tap_d[1] - tap_d[0]) / 2,
    }
    for item in data["presupuestos_mm"]:
        require(
            math.isclose(values[item["id"]], item["reserva"]),
            f"Presupuesto no coincide con preforma: {item['id']}",
        )
    return {
        "reservas_mm": values,
        "regla": "Interior: (D_entrega-D_prenucleo)/2; exterior: (D_preforma-D_entrega)/2; caras según reserva axial elegida. No es comprobación de contención CAD.",
        "contornos": data["preformas"]["contornos"],
    }


def budgets(data):
    """Resta variación, saneado y acabado de cada reserva en el peor caso."""
    result = []
    for item in data["presupuestos_mm"]:
        variation = sum(item["variacion_desfavorable"].values())
        finish = item["acabado_asignado"]
        remaining = item["reserva"] - variation
        margin = remaining - item["saneado_minimo"] - finish
        result.append(
            {
                "id": item["id"],
                "reserva_nominal_mm": item["reserva"],
                "variacion_acumulada_mm": variation,
                "reserva_minima_tras_variacion_mm": remaining,
                "saneado_minimo_mm": item["saneado_minimo"],
                "acabado_asignado_mm": finish,
                "margen_presupuesto_mm": margin,
                "presupuesto_no_negativo": margin >= 0,
            }
        )
    return {
        "regla": "Suma aritmética desfavorable, no RSS. Reserva mínima=s-v; margen=s-v-saneado-acabado. El margen no es stock que quede después de alcanzar la cota final. El acabado se asigna una sola vez; no se resta después toda la reserva de nuevo.",
        "partidas": result,
        "alcance": "Variaciones elegidas, pendientes de comprobar en suministro/proceso. Distribución solo en los tramos prenucleados; no se exige reserva en los contornos conservados.",
    }


def acceptance(data):
    """Aplica las cuotas de incertidumbre a los límites de aceptación."""
    result = []
    for criterion in data["aceptacion"]["criterios"]:
        c = dict(criterion)
        u = c["U"]
        require(u > 0, "U debe ser positiva")
        if c["tipo"] == "intervalo":
            lo, hi = c["limites"]
            window = [lo + u, hi - u]
            require(window[0] <= window[1], f"Guardband vacío: {c['id']}")
            c["ventana_aceptacion_medicion"] = window
        elif c["tipo"] == "max":
            require(c["limite"] >= u, f"Guardband vacío: {c['id']}")
            c["maximo_lectura_aceptable"] = c["limite"] - u
        elif c["tipo"] == "min":
            c["minimo_lectura_aceptable"] = c["limite"] + u
        else:
            raise ValueError("Tipo de criterio desconocido")
        c["resultado_pieza"] = "no_medido"
        result.append(c)
    return {
        "regla": data["aceptacion"]["regla"],
        "criterios": result,
        "interfaces": data["aceptacion"]["interfaces"],
    }


def cleanliness(data):
    """Calcula los límites de aceptación de limpieza con sus cuotas de incertidumbre."""
    d = data["limpieza"]
    limits = {}
    for part, mass in d["limites_masa_mg"].items():
        uncertainty = mass * d["U_masa_fraccion_limite"]
        limits[part] = {
            "limite_masa_mg": mass,
            "U_asignada_mg": uncertainty,
            "masa_corregida_max_lectura_mg": mass - uncertainty,
            "masa_neta_max_si_eta_min_mg": (mass - uncertainty)
            * d["recuperacion_fraccion_min"],
            "blanco_max_mg": mass * d["blanco_fraccion_max"],
            "resultado_pieza": "no_medido",
        }
    return {
        "piezas": limits,
        "metalicas_tamano_medido_debe_ser_menor_um": d["metalicas_um_rechazo_desde"]
        - d["U_tamano_um"],
        "otras_tamano_medido_debe_ser_menor_um": d["otras_um_rechazo_desde"]
        - d["U_tamano_um"],
        "regla_masa": d["regla_masa"],
        "regla_particulas": d["regla_particulas"],
        "recuperacion_min": d["recuperacion_fraccion_min"],
        "decaimiento_max": d["decaimiento_fraccion_max"],
        "estatus": d["estatus"],
    }


def fusion_calculations(data, confirmed_hash):
    """Verifica la traza de Fusion y deriva masas de las mediciones registradas."""
    require(confirmed_hash is not None, "Falta huella de geometría")
    path = data["fuentes"]["fusion"]
    require(len(confirmed_hash) == 64, "SHA256 debe tener 64 caracteres")
    require(
        digest(ROOT / path) == confirmed_hash.lower(),
        "Fusion cambió respecto de la huella confirmada",
    )
    fusion = read_source(path)
    scripts_posteriores = []
    codigo_fusion_historico = []
    for name, expected in fusion["huellas_sha256"].items():
        if name == "scripts/fusion_estudio_fabricacion.py" and not _datos_sqlite.exists(
            ROOT / name
        ):
            codigo_fusion_historico.append(
                {
                    "archivo": name,
                    "sha256": expected,
                    "limite": "Código retirado; huella histórica no comprobada.",
                }
            )
            continue
        actual = digest(ROOT / name)
        if actual != expected:
            require(
                name.endswith(".py"),
                f"Dependencia Fusion desactualizada: {name}",
            )
            scripts_posteriores.append(
                {
                    "archivo": name,
                    "huella_en_traza": expected,
                    "huella_actual": actual,
                }
            )
    masses = {}
    for part, material in [("culata", "aluminio")]:
        p = fusion[part]
        require(
            p["entrega_menos_preforma_vacia"] and p["solido"] and p["lumps"] == 1,
            f"Geometría no validada: {part}",
        )
        density = data["materiales_hipotesis"][material]["densidad_kg_m3"]
        volumes = [
            p[k]
            for k in [
                "volumen_preforma_cm3",
                "volumen_entrega_cm3",
                "volumen_retirado_cm3",
            ]
        ]
        require(all(math.isfinite(v) and v > 0 for v in volumes), "Volúmenes inválidos")
        require(
            abs(volumes[0] - volumes[1] - volumes[2]) <= 1e-4 * sum(volumes),
            "Balance de volumen incoherente",
        )
        masses[part] = {
            "preforma_kg": volumes[0] * density * 1e-6,
            "entrega_kg": volumes[1] * density * 1e-6,
            "retirado_por_booleano_kg": volumes[2] * density * 1e-6,
            "residuo_balance_kg": (volumes[0] - volumes[1] - volumes[2])
            * density
            * 1e-6,
            "densidad_hipotetica_kg_m3": density,
            "volumenes_cm3": dict(
                zip(["preforma", "entrega", "retirado"], volumes, strict=True)
            ),
            "limite": "Masa nominal V*rho de esta revisión, no máximo de lote ni masa de pieza medida.",
        }
    return {
        "estado": (
            "calculado_sobre_cad_coincidente_con_script_posterior"
            if scripts_posteriores
            else "calculado_con_traza_cad_y_codigo_historico_no_comprobado"
            if codigo_fusion_historico
            else "calculado_con_version_confirmada"
        ),
        "consumido": True,
        "fusion_sha256_confirmado": confirmed_hash.lower(),
        "scripts_posteriores_a_la_traza": scripts_posteriores,
        "codigo_fusion_historico": codigo_fusion_historico,
        "masas_nominales": masses,
    }


def calculate(confirmed_hash=None):
    """Reúne reservas, aceptación, cargas de amarre y huellas del estudio."""
    data = read_source(DATA)
    fusion = read_source(data["fuentes"]["fusion"])
    tiempos_ruta = read_source("data/fabricacion/tiempos-ruta-estudio.json")
    cnc = read_source("results/costes/costes-maquinaria-cnc-v300000.json")
    rend = read_source("data/fabricacion/fuentes/rendimiento-produccion.json")["modelo_estadistico"]
    param = cnc["parametros_internos_nivel_1"]
    flota_cul_a = {
        "centros_cul_a": param["recuento_puestos"]["cul_01_a"],
        "horas_anuales": param["programa"]["apertura_h_anuales"],
        "entradas_brutas_anuales": float(rend["entradas_planificadas_por_familia"]),
    }
    head = head_fixture(data, fusion, tiempos_ruta, flota_cul_a)
    result = {
        "version": 1,
        "alcance": data["alcance"],
        "exclusiones": data["exclusiones"],
        "reservas_nominales": nominal_allowances(data),
        "presupuestos": budgets(data),
        "util_culata": head,
        "aceptacion_guardband": acceptance(data),
        "limpieza": cleanliness(data),
        "dependencias_fusion": fusion_calculations(data, confirmed_hash),
        "fallos_y_resoluciones": [
            {
                "fallo": "Culata: fricción no cubre la envolvente de fuerza más momento.",
                "resolucion": "Se calculan los seis contactos y aprietes opuestos comprobados en Fusion; equilibrio unilateral sin fricción resistente.",
            },
        ],
        "validacion_industrial_no_realizada": [
            "No hay conformidad de piezas: medir con U verificada y los guardbands indicados.",
            "Cualificación industrial de rigidez, bastidor y accionamientos. Los contactos nominales se comprueban en Fusion.",
            "Validar suministro/variaciones y limpieza mediante ensayos no realizados.",
            "Verificar físicamente los fondos; no medir fondos desde el stock.",
            "Montaje del motor y retención de guías/asientos excluidos.",
        ],
    }
    require(
        all(p["presupuesto_no_negativo"] for p in result["presupuestos"]["partidas"]),
        "Presupuesto agotado",
    )
    require(
        all(p["sin_perdida_contacto_en_modelo"] for p in head["fases"]),
        "Pérdida de apoyo culata",
    )
    require(
        head["resolucion_topes"]["capacidad_hipotetica_suficiente"],
        "Topes culata insuficientes",
    )
    return result


def main():
    """Calcula el estudio, publica su registro SQLite e imprime un resumen."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fusion-sha256",
        help="SHA256 de la traza CAD; por defecto utiliza y verifica la actual",
    )
    args = parser.parse_args()
    result = calculate(
        args.fusion_sha256
        or digest(ROOT / _datos_sqlite.load(ROOT / DATA)["fuentes"]["fusion"])
    )
    target = ROOT / OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        target,
        result,
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
        encoding="utf-8",
        suffix="\n",
    )
    print(
        json.dumps(
            {
                "salida": OUT,
                "fusion": result["dependencias_fusion"]["estado"],
                "presion_culata_max_MPa": result["util_culata"][
                    "presion_media_max_apoyo_MPa"
                ],
                "tope_culata_cota_N": result["util_culata"]["resolucion_topes"][
                    "reaccion_resultante_por_estacion_cota_N"
                ],
                "fallos_y_resoluciones": result["fallos_y_resoluciones"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
