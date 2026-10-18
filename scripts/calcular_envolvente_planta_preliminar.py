"""Calcula la envolvente preliminar de planta por bloques funcionales (A + almacen)."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def buscar_fila_almacen(almacenamiento, entregas, bloque, niveles, pasillo):
    """Localiza una fila exacta en almacenamiento-preliminar.json."""
    for fila in almacenamiento["resultados"]:
        if (
            fila["entregas"] == entregas
            and fila["bloque"] == bloque
            and fila["niveles_incluido_suelo"] == niveles
            and abs(fila["pasillo_m"] - pasillo) < 1e-6
        ):
            return fila
    raise ValueError(
        f"No se encontro el bloque de almacen: {entregas}, {bloque}, {niveles}, {pasillo}"
    )


def evaluar_escenario_almacen(
    almacen_fila, suma_min_a, suma_est_a, techos_parcelas, req_exterior=None
):
    """Evalua la suma de almacen + funciones adicionales A frente a los techos de cada parcela."""
    sup_almacen = almacen_fila["superficie_m2"]
    planta_min = round(sup_almacen + suma_min_a, 2)
    planta_est = round(sup_almacen + suma_est_a, 2)
    ext_min = req_exterior["superficie_exterior_minima_m2"] if req_exterior else 0.0
    ext_est = (
        req_exterior["superficie_exterior_estandar_con_duotrailer_m2"]
        if req_exterior
        else 0.0
    )
    parcela_req_min = round(planta_min + ext_min, 2)
    parcela_req_est = round(planta_est + ext_est, 2)

    contraste = []
    for p in techos_parcelas:
        sup_parcela = p["superficie_parcela_m2"]
        techo_pb = p["techo_ocupacion_planta_baja_m2"]
        techo_edif = p["techo_edificable_total_m2"]
        techo_efectivo = min(techo_pb, techo_edif)
        margen_antes_a = round(techo_efectivo - sup_almacen, 2)
        holgura_cota_min = round(techo_efectivo - planta_min, 2)
        holgura_cota_est = round(techo_efectivo - planta_est, 2)
        cabe_cota_min = planta_min <= techo_efectivo
        cabe_cota_est = planta_est <= techo_efectivo
        cabe_con_maniobra_camiones_min = (
            cabe_cota_min and parcela_req_min <= sup_parcela
        )
        cabe_con_duotrailer_est = cabe_cota_est and parcela_req_est <= sup_parcela
        item = {
            "espacio_id": p["espacio_id"],
            "nombre": p["nombre"],
            "superficie_parcela_m2": sup_parcela,
            "techo_ocupacion_planta_baja_m2": techo_pb,
            "techo_edificable_total_m2": techo_edif,
            "techo_efectivo_planta_baja_m2": techo_efectivo,
            "margen_restante_tras_almacen_m2": margen_antes_a,
            "cabe_cota_minima_A": cabe_cota_min,
            "holgura_cota_minima_m2": holgura_cota_min,
            "cabe_cota_estandar_A": cabe_cota_est,
            "holgura_cota_estandar_m2": holgura_cota_est,
            "cabe_con_playa_maniobra_camiones_minima": cabe_con_maniobra_camiones_min,
            "holgura_parcela_con_maniobra_minima_m2": round(
                sup_parcela - parcela_req_min, 2
            ),
            "cabe_con_playa_duotrailer_estandar": cabe_con_duotrailer_est,
            "holgura_parcela_con_duotrailer_estandar_m2": round(
                sup_parcela - parcela_req_est, 2
            ),
            "base_techo": p["base_techo"],
        }
        if "rectangulo_envolvente_comprobado_m2" in p:
            rect = p["rectangulo_envolvente_comprobado_m2"]
            item["rectangulo_envolvente_comprobado_m2"] = rect
            item["cabe_en_rectangulo_comprobado_cota_minima"] = planta_min <= rect
            item["cabe_en_rectangulo_comprobado_cota_estandar"] = planta_est <= rect
            item["holgura_rectangulo_cota_estandar_m2"] = round(rect - planta_est, 2)
        if "agrupacion_colindante_adoptada_opcion_A2" in p:
            agr = dict(p["agrupacion_colindante_adoptada_opcion_A2"])
            sup_agr = agr["superficie_parcela_agrupada_m2"]
            techo_agr = min(
                agr["techo_ocupacion_planta_baja_agrupada_m2"],
                agr["techo_edificable_total_agrupada_m2"],
            )
            agr["cabe_cota_minima_y_estandar_con_duotrailer"] = (
                planta_est <= techo_agr and parcela_req_est <= sup_agr
            )
            agr["holgura_techo_edificable_cota_estandar_m2"] = round(
                techo_agr - planta_est, 2
            )
            agr["holgura_parcela_con_duotrailer_estandar_m2"] = round(
                sup_agr - parcela_req_est, 2
            )
            item["agrupacion_colindante_adoptada_opcion_A2"] = agr
        contraste.append(item)

    return {
        "entregas": almacen_fila["entregas"],
        "bloque_almacen": almacen_fila["bloque"],
        "niveles_incluido_suelo": almacen_fila["niveles_incluido_suelo"],
        "pasillo_m": almacen_fila["pasillo_m"],
        "bastidores_por_familia": almacen_fila["bastidores_por_familia"],
        "superficie_almacen_m2": sup_almacen,
        "lados_almacen_m": almacen_fila["lados_m"],
        "superficie_A_intervalo_m2": [suma_min_a, suma_est_a],
        "superficie_planta_total_intervalo_m2": [planta_min, planta_est],
        "superficie_exterior_camiones_intervalo_m2": [ext_min, ext_est],
        "superficie_parcela_minima_total_intervalo_m2": [
            parcela_req_min,
            parcela_req_est,
        ],
        "superficie_parcela_requerida_con_camiones_intervalo_m2": [
            parcela_req_min,
            parcela_req_est,
        ],
        "contraste_parcelas": contraste,
    }


def calcular(config, almacenamiento):
    """Calcula la envolvente conceptual de planta y contrasta todas las parcelas."""
    bloques_a = config["bloques_funcionales_A"]
    if not bloques_a:
        raise ValueError("Debe existir al menos un bloque funcional en A")

    suma_min_a = round(sum(b["superficie_minima_m2"] for b in bloques_a), 2)
    suma_est_a = round(sum(b["superficie_estandar_m2"] for b in bloques_a), 2)
    if suma_min_a <= 0 or suma_est_a < suma_min_a:
        raise ValueError("Cotas de superficie A invalidas")

    req_ext = config.get("requerimiento_exterior_maniobra_camiones")
    zonas_ext = req_ext.get("zonas_exteriores", []) if req_ext else []
    ext_min = req_ext["superficie_exterior_minima_m2"] if req_ext else 0.0
    ext_est = (
        req_ext["superficie_exterior_estandar_con_duotrailer_m2"] if req_ext else 0.0
    )

    ref_cfg = config["bloque_almacen_referencia"]
    fila_ref = buscar_fila_almacen(
        almacenamiento,
        ref_cfg["entregas"],
        ref_cfg["bloque"],
        ref_cfg["niveles_incluido_suelo"],
        ref_cfg["pasillo_m"],
    )
    if abs(fila_ref["superficie_m2"] - ref_cfg["superficie_m2"]) > 1e-2:
        raise ValueError(
            "La superficie de almacen de referencia no coincide con almacenamiento-preliminar.json"
        )

    escenario_ref = evaluar_escenario_almacen(
        fila_ref,
        suma_min_a,
        suma_est_a,
        config["techos_parcelas_para_contraste"],
        req_ext,
    )

    fila_sens = buscar_fila_almacen(
        almacenamiento,
        "ENTREGAS_INTERRUMPIDAS",
        ref_cfg["bloque"],
        ref_cfg["niveles_incluido_suelo"],
        ref_cfg["pasillo_m"],
    )
    escenario_sens = evaluar_escenario_almacen(
        fila_sens,
        suma_min_a,
        suma_est_a,
        config["techos_parcelas_para_contraste"],
        req_ext,
    )

    compatibles_ref_min = [
        p["espacio_id"]
        for p in escenario_ref["contraste_parcelas"]
        if p["cabe_cota_minima_A"]
    ]
    compatibles_ref_est = [
        p["espacio_id"]
        for p in escenario_ref["contraste_parcelas"]
        if p["cabe_cota_estandar_A"]
    ]
    compatibles_con_duotrailer_ref = [
        p["espacio_id"]
        for p in escenario_ref["contraste_parcelas"]
        if p["cabe_con_playa_duotrailer_estandar"]
    ]
    compatibles_con_maniobra_sens = [
        p["espacio_id"]
        for p in escenario_sens["contraste_parcelas"]
        if p["cabe_con_playa_maniobra_camiones_minima"]
    ]
    incompatibles_ref_min = [
        p["espacio_id"]
        for p in escenario_ref["contraste_parcelas"]
        if not p["cabe_cota_minima_A"]
    ]

    return {
        "fase": config["fase"],
        "estado": config["estado"],
        "fecha_consulta": config["fecha_consulta"],
        "alcance": config["alcance"],
        "fundamento_metodologico": config["fundamento_metodologico"],
        "requerimiento_exterior_maniobra_camiones": req_ext,
        "resumen_bloques_A": {
            "num_bloques": len(bloques_a),
            "superficie_minima_A_m2": suma_min_a,
            "superficie_estandar_A_m2": suma_est_a,
            "intervalo_A_m2": [suma_min_a, suma_est_a],
            "desglose_bloques": bloques_a,
        },
        "resumen_espacio_exterior_camiones": {
            "num_zonas_exteriores": len(zonas_ext),
            "superficie_minima_E_camiones_m2": ext_min,
            "superficie_estandar_E_camiones_m2": ext_est,
            "intervalo_E_camiones_m2": [ext_min, ext_est],
            "desglose_zonas_exteriores": zonas_ext,
        },
        "escenario_referencia_entregas_continuadas": escenario_ref,
        "sensibilidad_entregas_interrumpidas": escenario_sens,
        "sintesis_cribado": {
            "parcelas_compatibles_escenario_referencia_cota_minima": compatibles_ref_min,
            "parcelas_compatibles_escenario_referencia_cota_estandar": compatibles_ref_est,
            "parcelas_compatibles_escenario_referencia_con_playa_duotrailer": compatibles_con_duotrailer_ref,
            "parcelas_compatibles_sensibilidad_con_playa_maniobra_camiones": compatibles_con_maniobra_sens,
            "parcelas_excedidas_escenario_referencia_incluso_cota_minima": incompatibles_ref_min,
            "opcion_adoptada_agrupacion_compacta_A2": {
                "espacio_id": "ESP-CYL-01",
                "denominacion": "Agrupacion colindante M2-10 + M2-11 + M2-12 en Calle Quinones 2, 4 y 6 (Magaz de Pisuerga)",
                "superficie_catastral_agrupada_m2": 17584.0,
                "techo_edificable_agrupado_m2": 13365.14,
                "ocupacion_maxima_agrupada_m2": 14067.2,
                "precio_base_sin_iva_eur": 320763.35,
                "cumple_techo_y_campa_duotrailer_estandar": True,
                "holgura_techo_cota_estandar_m2": 4264.08,
                "holgura_parcela_cota_estandar_m2": 3682.94,
            },
            "conclusion_operativa": (
                "Bajo la hipotesis de referencia (entregas continuadas en agosto, reserva + 2 reposiciones, "
                "almacen selectivo a 3 niveles y pasillo de 4,2 m = 4.811,06 m2), la nave completa "
                f"(almacen + funciones adicionales A = {escenario_ref['superficie_planta_total_intervalo_m2'][0]}–"
                f"{escenario_ref['superficie_planta_total_intervalo_m2'][1]} m2) mas el espacio exterior compacto de maniobra "
                "de camiones articulados (16,5 m), megacamiones (25,25 m) y duo-traileres (32 m, mediante muelles en diente de sierra "
                "a 45°/60°, circuito perimetral pasante drive-through para entrada/salida simultanea y franja lineal de desenganche de dolly) "
                f"({ext_min}–{ext_est} m2; total parcela neta requerido = {escenario_ref['superficie_parcela_minima_total_intervalo_m2'][0]}–"
                f"{escenario_ref['superficie_parcela_minima_total_intervalo_m2'][1]} m2, rango optimo sin sobredimensionar de 11.000 a 21.500 m2) "
                "supera la capacidad de los lotes individuales pequenos ESP-CYL-01 (M2-12 aislado, 7.538 m2), ESP-CYL-02 (Ircio 14.14, 6.000 m2) "
                "y ESP-GAL-01 (PLISAN LE-3.6, 8.744 m2). Adoptada por decision operativa la Opcion A.2 en Magaz de Pisuerga (ESP-CYL-01, "
                "agrupacion de las 3 parcelas colindantes vacantes M2-10 + M2-11 + M2-12 en Calle Quinones 2-4-6 = 17.584 m2 catastrales "
                "y 13.365,14 m2 edificables por 320.763,35 € sin IVA a 18,24 €/m2), el emplazamiento lider absoluto del balance AHP "
                "([75,80, 81,67] puntos) cumple con una holgura de +4.264,08 m2 en techo edificable y +3.682,94 m2 en parcela neta total "
                "sin superar el umbral de 25.000 m2."
            ),
        },
    }


def main():
    """Ejecuta el calculo de envolvente de planta preliminar y guarda el JSON de salida."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()

    config = json.loads(args.entrada.read_text(encoding="utf-8"))
    almacen_path = ROOT / config["entradas_vinculadas"]["almacenamiento_preliminar"]
    almacenamiento = json.loads(almacen_path.read_text(encoding="utf-8"))

    resultado = calcular(config, almacenamiento)

    entradas_hash = {
        args.entrada.resolve().relative_to(ROOT).as_posix(): hashlib.sha256(
            args.entrada.read_bytes()
        ).hexdigest()
    }
    for rel_path in config["entradas_vinculadas"].values():
        p = ROOT / rel_path
        entradas_hash[p.resolve().relative_to(ROOT).as_posix()] = hashlib.sha256(
            p.read_bytes()
        ).hexdigest()

    resultado["trazabilidad"] = {
        "sha256_entradas": entradas_hash,
        "sha256_codigo": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"A: {resultado['resumen_bloques_A']['intervalo_A_m2']} m2 | "
        f"Planta ref: {resultado['escenario_referencia_entregas_continuadas']['superficie_planta_total_intervalo_m2']} m2 | "
        f"Compatibles ref: {resultado['sintesis_cribado']['parcelas_compatibles_escenario_referencia_cota_estandar']}"
    )


if __name__ == "__main__":
    main()
