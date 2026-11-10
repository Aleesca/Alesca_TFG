"""Cálculos de estudio, sin accionar Fusion ni atribuir ensayos a piezas.

Ejecutar: ./scripts/uv.ps1 run --locked python scripts/calcular_estudio_fabricacion.py
La opción --fusion-sha256 fija la traza CAD del cálculo.
La huella fija la versión calculada y se contrastan todas sus dependencias.
No modifica datos, CAD ni documentación.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite
from calcular_amarres_estudio import crank_fixture, head_fixture

ROOT = Path(__file__).resolve().parents[1]
DATA = "data/fabricacion/estudio-fabricacion.json"
SCRIPT = "scripts/calcular_estudio_fabricacion.py"
OUT = "data/definicion-piezas/resultados/estudio-fabricacion-calculos.json"


def digest(path):
    return hashlib.sha256(_datos_sqlite.read_bytes(path)).hexdigest()


def read_source(name, hashes):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Fuente fuera del repositorio: {name}")
    hashes[name] = _datos_sqlite.digest(path)
    return _datos_sqlite.load(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nominal_allowances(data):
    c, s = (data["preformas"][k] for k in ["culata", "ciguenal"])
    guide = c["guias_diametros_mm"]
    boxes = [(hi - lo) / 2 for lo, hi in c["cajas_diametros_mm"]]
    dist = c["distribucion_parcial_diametros_mm"]
    journals = [
        (s[k][0] - s[k][1]) / 2
        for k in ["apoyos_diametros_mm", "munequillas_diametros_mm"]
    ]
    require(math.isclose(boxes[0], boxes[1]), "Cajas con reservas distintas")
    require(math.isclose(journals[0], journals[1]), "Muñones con reservas distintas")
    values = {
        "culata_inferior": c["inferior_mm"],
        "culata_cierres": c["cierres_mm"],
        "culata_laterales": c["laterales_mm"],
        "culata_guias_radial": (guide[1] - guide[0]) / 2,
        "culata_cajas_radial": boxes[0],
        "culata_distribucion_radial": (dist[1] - dist[0]) / 2,
        "ciguenal_apoyos_munequillas_radial": journals[0],
        "ciguenal_brida_nariz_radial": s["reserva_radial_brida_nariz_mm"],
        "ciguenal_caras_extremas": s["reserva_caras_extremas_mm"],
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


def grinding(data):
    d = data["rectificado_induccion"]
    s, v, e = (
        d[k]
        for k in (
            "reserva_radial_nominal_mm",
            "variacion_reserva_mm",
            "recentrado_max_mm",
        )
    )
    lo, hi = s - v - e, s + v + e
    layer_lo, layer_hi = d["capa_previa_d450_mm"]
    require(0 < lo <= hi, "La reserva local de rectificado no es positiva")
    residual = [layer_lo - hi, layer_hi - lo]
    u = next(
        c["U"]
        for c in data["aceptacion"]["criterios"]
        if c["id"] == "CIG_capa_d450_residual"
    )
    return {
        "formula_retiro": "s_nominal +/- variacion +/- recentrado (una sola vez)",
        "retiro_local_mm": [lo, hi],
        "capa_residual_d450_mm": residual,
        "margen_sobre_d450_min_mm": residual[0] - d["d450_residual_min_mm"],
        "margen_sobre_umbral_medicion_con_U_mm": residual[0]
        - d["d450_residual_min_mm"]
        - u,
        "hipotesis_geometrica_satisface_minimo": residual[0]
        >= d["d450_residual_min_mm"],
        "limite": "Resta geométrica hipotética, no predicción ni medida de dureza/capa. Medir tras rectificado, incluyendo perfiles en posiciones desfavorables.",
    }


def budgets(data, grind):
    result = []
    for item in data["presupuestos_mm"]:
        variation = sum(item["variacion_desfavorable"].values())
        finish = item["acabado_asignado"]
        if finish == "retiro_local_maximo_rectificado":
            finish = grind["retiro_local_mm"][1]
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


def beam(data):
    d = data["barra_comparacion"]
    modulus = data["materiales_hipotesis"]["acero"]["E_MPa"]
    inertia = math.pi * d["diametro_mm"] ** 4 / 64
    displacement = d["fuerza_N"] * d["luz_max_mm"] ** 3 / (48 * modulus * inertia)
    stress = (d["fuerza_N"] * d["luz_max_mm"] / 4) * (d["diametro_mm"] / 2) / inertia
    return {
        "I_mm4": inertia,
        "flecha_mm": displacement,
        "tension_flexion_MPa": stress,
        "menor_que_cuota_comparacion": displacement
        <= d["limite_comparacion_flecha_mm"],
        "formula": "I=pi*d^4/64; delta=F*L^3/(48*E*I); sigma=(F*L/4)*(d/2)/I",
        "alcance": d["modelo"],
        "advertencia": "Ø60 es supuesto conservativo dentro de esta comparación de barra; no se demuestra que sea cota inferior de rigidez del cigüeñal real.",
    }


def holes(data, hashes, confirmed_hash=None):
    d = data["taladros"]
    angle = math.radians(d["orientacion_semiangulo_grados"])
    tip = d["diametro_mm"][1] / (
        2 * math.tan(math.radians(d["punta_angulo_incluido_grados"] / 2))
    )
    require(confirmed_hash is not None, "Falta huella de geometría")
    path = data["fuentes"]["fusion"]
    source = read_source(path, hashes)
    require(
        hashes[path] == confirmed_hash.lower(),
        "Fusion cambió respecto de la huella confirmada",
    )
    geometry = source["aproximaciones_ciguenal"]
    networks = geometry["redes"]
    require(geometry["solido"], "Entrega de redes no sólida en Fusion")
    entry = d["entrada_norma_max_mm"]
    result = []
    require(len(networks) == 4, "Se esperan cuatro redes")
    for network in networks:
        require(len(network["taladros"]) == 2, "Cada red debe conservar dos taladros")
        require(
            network["envolvente_con_punta_y_error_conexa"]
            and network["separada_de_redes_anteriores"],
            "Red no conexa o no separada según la traza Fusion",
        )
        node = np.array(network["nudo_mm"], dtype=float)
        bores = []
        for record in network["taladros"]:
            mouth, direction = record["boca_mm"], record["direccion_entrada"]
            mouth, axis = np.array(mouth), np.array(direction)
            require(abs(np.linalg.norm(axis) - 1) < 1e-8, "Eje no unitario")
            length = float((node - mouth) @ axis)
            require(
                length > 0 and np.linalg.norm(mouth + length * axis - node) < 1e-6,
                "El eje no pasa por su nudo nominal",
            )
            end = node + d["sobrepaso_cilindrico_desde_nudo_mm"] * axis
            full = length + d["sobrepaso_cilindrico_desde_nudo_mm"]
            require(
                np.allclose(end, record["fin_cilindrico_mm"], rtol=0, atol=1e-6),
                "Fusion no conserva el nudo +5 mm como final cilíndrico",
            )
            require(
                math.isclose(
                    full, record["longitud_desde_boca_entrega_mm"], abs_tol=1e-6
                ),
                "Longitud Fusion no coincide con nudo +5",
            )
            lateral = entry + length * math.sin(angle)
            lateral_envelope = entry + (full + d["profundidad_mm"]) * math.tan(angle)
            overrun = (
                d["sobrepaso_cilindrico_desde_nudo_mm"]
                - d["profundidad_mm"]
                - entry
                - full * (1 - math.cos(angle))
            )
            bores.append(
                {
                    "boca_nominal_mm": mouth.tolist(),
                    "direccion_nominal": axis.tolist(),
                    "distancia_boca_nominal_nudo_mm": length,
                    "final_diametro_completo_absoluto_mm": end.tolist(),
                    "punta_nominal_con_diametro_max_absoluto_mm": (
                        end + tip * axis
                    ).tolist(),
                    "longitud_cilindrica_desde_boca_nominal_mm": full,
                    "longitud_hasta_punta_desde_boca_nominal_mm": full + tip,
                    "desvio_eje_max_en_nudo_mm": lateral,
                    "desvio_max_hasta_fondo_mm": lateral_envelope,
                    "envolvente_Fusion_cubre_error_elegido": record[
                        "error_lateral_max_mm"
                    ]
                    >= lateral_envelope,
                    "sobrepaso_min_con_errores_mm": overrun,
                    "nudo_dentro_cilindro_ideal_con_errores": lateral
                    < d["diametro_mm"][0] / 2
                    and overrun > 0,
                }
            )
        stored_error = max(
            record["error_lateral_max_mm"] for record in network["taladros"]
        )
        recentering = max(
            record["margen_adicional_recentrado_mm"] for record in network["taladros"]
        )
        envelope_core = d["diametro_mm"][0] / 2 - stored_error - recentering
        require(envelope_core > 0, "Núcleo de la envolvente ensayada no positivo")
        result.append(
            {
                "red": network["red"],
                "nudo_absoluto_mm": node.tolist(),
                "taladros": bores,
                "radio_esfera_comun_garantizada_mm": min(
                    d["diametro_mm"][0] / 2 - t["desvio_eje_max_en_nudo_mm"]
                    for t in bores
                ),
                "radio_nucleo_en_envolvente_ensayada_mm": envelope_core,
                "area_nucleo_en_envolvente_ensayada_mm2": math.pi * envelope_core**2,
                "formula_nucleo": "Ømin/2 - error_lateral_Fusion - recentrado de la envolvente",
                "envolvente_Fusion_con_punta_conexa": network[
                    "envolvente_con_punta_y_error_conexa"
                ],
                "separada_de_redes_previas_segun_Fusion": network[
                    "separada_de_redes_anteriores"
                ],
            }
        )
    return {
        "estado": "calculado_desde_Fusion_confirmado",
        "revision": geometry["revision"],
        "redes": result,
        "longitud_punta_max_mm": tip,
        "regla": d["referencia"],
        "formula_error": "Entrada acotada por norma<=0.05; desvío en nudo <=entrada+L*sin(theta); sobrepaso mínimo >=5-error_profundidad-entrada-(L+5)*(1-cos(theta)). Sin RSS. Se contrasta la envolvente externa con entrada+(L+5+error_profundidad)*tan(theta).",
        "limite": d["limite"],
        "pendiente": "Verificación física de posición, fondo y desbarbado. Los booleanos externos se citan como geometría nominal de estudio, no inspección de piezas.",
    }


def acceptance(data):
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


def fusion_calculations(data, confirmed_hash, hashes):
    require(confirmed_hash is not None, "Falta huella de geometría")
    path = data["fuentes"]["fusion"]
    require(len(confirmed_hash) == 64, "SHA256 debe tener 64 caracteres")
    require(
        digest(ROOT / path) == confirmed_hash.lower(),
        "Fusion cambió respecto de la huella confirmada",
    )
    fusion = read_source(path, hashes)
    # El CAD exportado tiene que coincidir con la traza. Los cambios posteriores
    # en los scripts se notifican sin impedir el cálculo con ese CAD.
    scripts_posteriores = []
    codigo_fusion_historico = []
    for name, expected in fusion["huellas_sha256"].items():
        if name == "scripts/fusion_estudio_fabricacion.py" and not _datos_sqlite.exists(ROOT / name):
            codigo_fusion_historico.append({"archivo": name, "sha256": expected, "limite": "Código retirado; huella histórica no comprobada."})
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
        hashes[name] = actual
    masses = {}
    for part, material in [("culata", "aluminio"), ("ciguenal", "acero")]:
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
    d = data["equilibrado"]
    x = fusion["ciguenal"]["centro_masa_entrega_mm"][0]
    x1, x2 = d["planos_x_mm"]
    require(
        x1 <= x <= x2,
        "COM fuera de los planos; no admitir asignaciones con signo negativo",
    )
    omega = 2 * math.pi * d["rpm"] / 60
    e_mm = d["G_mm_s"] / omega
    total = masses["ciguenal"]["entrega_kg"] * 1000 * e_mm
    fractions = [(x2 - x) / (x2 - x1), (x - x1) / (x2 - x1)]
    plane_limits = [total * f for f in fractions]
    require(math.isclose(sum(plane_limits), total), "Reparto de U no conserva total")
    require(
        math.isclose(sum(f * xp for f, xp in zip(fractions, [x1, x2], strict=True)), x),
        "Reparto no conserva centro axial",
    )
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
        "equilibrado": {
            "rotor": d["rotor"],
            "rpm_hipotesis": d["rpm"],
            "G_mm_s_hipotesis": d["G_mm_s"],
            "omega_rad_s": omega,
            "e_admisible_mm": e_mm,
            "Utotal_g_mm": total,
            "COM_x_mm": x,
            "COM_entre_planos": True,
            "planos_x_mm": [x1, x2],
            "fracciones_por_distancias": fractions,
            "limites_por_plano_g_mm": plane_limits,
            "maximo_medicion_con_guardband_g_mm": [
                v * (1 - d["U_medicion_por_plano_fraccion_limite"])
                for v in plane_limits
            ],
            "U_medicion_asignada_g_mm": [
                v * d["U_medicion_por_plano_fraccion_limite"] for v in plane_limits
            ],
            "formula": "omega=2*pi*n/60; e=G/omega; Utotal[g mm]=m[kg]*1000*e[mm]",
            "asignacion": d["asignacion"],
            "resultado_pieza": "no_medido",
            "limite": "Hipótesis de rotor rígido no comprobada modalmente. La distribución escalar por distancias no simula desequilibrio real ni autoriza corrección.",
        },
    }


def calculate(confirmed_hash=None):
    hashes = {
        name: digest(ROOT / name)
        for name in [
            SCRIPT,
            "scripts/calcular_amarres_estudio.py",
            "pyproject.toml",
            "uv.lock",
            "scripts/uv.ps1",
        ]
    }
    data = read_source(DATA, hashes)
    grind = grinding(data)
    fusion = read_source(data["fuentes"]["fusion"], hashes)
    head, crank = head_fixture(data, fusion), crank_fixture(data, fusion)
    result = {
        "version": 1,
        "alcance": data["alcance"],
        "exclusiones": data["exclusiones"],
        "reservas_nominales": nominal_allowances(data),
        "presupuestos": budgets(data, grind),
        "rectificado_y_capa": grind,
        "util_culata": head,
        "util_ciguenal": crank,
        "barra_comparacion": beam(data),
        "taladros": holes(data, hashes, confirmed_hash),
        "aceptacion_guardband": acceptance(data),
        "limpieza": cleanliness(data),
        "dependencias_fusion": fusion_calculations(data, confirmed_hash, hashes),
        "fallos_y_resoluciones": [
            {
                "fallo": "Culata: fricción no cubre la envolvente de fuerza más momento.",
                "resolucion": "Se calculan los seis contactos y aprietes opuestos comprobados en Fusion; equilibrio unilateral sin fricción resistente.",
            },
            {
                "fallo": "Cigüeñal: fricción de los V con dos bridas de 2000 N no cubre 88 Nm.",
                "resolucion": (
                    "Fase F163, precarga opuesta "
                    f"{data['ciguenal_util']['precarga_fase_N']:.0f} N y "
                    f"{data['ciguenal_util']['brida_por_apoyo_N']:.0f} N por V; "
                    "ancho de contacto "
                    f"{data['ciguenal_util']['ancho_contacto_mm']:.0f} mm y de fase "
                    f"{data['ciguenal_util']['ancho_contacto_fase_mm']:.0f} mm."
                ),
            },
        ],
        "validacion_industrial_no_realizada": [
            "No hay conformidad de piezas: medir con U verificada y los guardbands indicados.",
            "Cualificación industrial de rigidez, bastidor y accionamientos. Los contactos nominales se comprueban en Fusion.",
            "Validar suministro/variaciones, tratamiento/capa, limpieza y equilibrado mediante ensayos no realizados.",
            "Verificar físicamente los fondos y redes; no medir fondos desde el stock.",
            "Montaje del motor y retención de guías/asientos excluidos.",
        ],
        "huellas_sha256": hashes,
    }
    # Invariantes de unidades y balance, sin simular datos de ensayos.
    require(
        all(p["presupuesto_no_negativo"] for p in result["presupuestos"]["partidas"]),
        "Presupuesto agotado",
    )
    require(
        math.isclose(grind["retiro_local_mm"][0], 0.15)
        and math.isclose(grind["retiro_local_mm"][1], 0.45),
        "Intervalo de rectificado distinto del acordado",
    )
    require(
        all(p["sin_perdida_contacto_en_modelo"] for p in head["fases"]),
        "Pérdida de apoyo culata",
    )
    require(
        head["resolucion_topes"]["capacidad_hipotetica_suficiente"],
        "Topes culata insuficientes",
    )
    require(
        crank["Hertz"]["bajo_limite_elegido"] and crank["tope_hipotetico_suficiente"],
        "Útil cigüeñal insuficiente",
    )
    require(
        all(
            t["nudo_dentro_cilindro_ideal_con_errores"]
            for r in result["taladros"]["redes"]
            for t in r["taladros"]
        ),
        "Nudo fuera de cilindro ideal",
    )
    if confirmed_hash is not None:
        require(
            all(
                t["envolvente_Fusion_cubre_error_elegido"]
                for r in result["taladros"]["redes"]
                for t in r["taladros"]
            ),
            "Envolvente Fusion menor que la variación elegida",
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fusion-sha256",
        help="SHA256 de la traza CAD; por defecto utiliza y verifica la actual",
    )
    args = parser.parse_args()
    result = calculate(
        args.fusion_sha256
        or digest(
            ROOT
            / _datos_sqlite.load(ROOT / DATA)["fuentes"]["fusion"]
        )
    )
    target = ROOT / OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(target, result, ensure_ascii=False, indent=2, allow_nan=False, encoding="utf-8", suffix='\n')
    print(
        json.dumps(
            {
                "salida": OUT,
                "fusion": result["dependencias_fusion"]["estado"],
                "retiro_local_mm": result["rectificado_y_capa"]["retiro_local_mm"],
                "capa_residual_mm": result["rectificado_y_capa"][
                    "capa_residual_d450_mm"
                ],
                "presion_culata_max_MPa": result["util_culata"][
                    "presion_media_max_apoyo_MPa"
                ],
                "tope_culata_cota_N": result["util_culata"]["resolucion_topes"][
                    "reaccion_resultante_por_estacion_cota_N"
                ],
                "Hertz_ciguenal_MPa": result["util_ciguenal"]["Hertz"][
                    "presion_max_MPa"
                ],
                "flecha_barra_mm": result["barra_comparacion"]["flecha_mm"],
                "fallos_y_resoluciones": result["fallos_y_resoluciones"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
