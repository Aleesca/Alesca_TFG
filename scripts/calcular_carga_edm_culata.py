"""Sensibilidad de carga EDM de culata; no selecciona tecnología ni máquina."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


edm = read("data/fabricacion/comprobacion-edm-laterales.json")["planificacion_temporal"]
proxy = read("data/fabricacion/reserva-laterales-fusion.json")["alternativas_comerciales_exa"]["comparador_experimental_edm"]
cnc = read("data/fabricacion/tiempos-laterales-desarrollados.json")["CNC_conocido"]
lateral_timing = read("data/fabricacion/tiempos-laterales-desarrollados.json")
geometry_alternative = read("data/fabricacion/alternativa-sin-acabado-lateral-fusion.json")
calendar = read("results/emplazamiento/cadencia-objetivo.json")["cadencias"]
annual = {row["piezas_buenas_objetivo_anuales_por_familia"] for row in calendar}
assert len(annual) == 1
good = annual.pop()
hours = min(row["horas_nominales"] for row in calendar)
fixed_seconds = edm["auxiliares_min"] * 60 + edm["preparacion"]["amortizada_s_pieza"]
rows = []
for scenario in edm["sensibilidad"]:
    occupation = scenario["ocupacion_con_preparacion_s"]
    rows.append({
        "Qg_mm3_min": scenario["Qg_mm3_min"],
        "Qf_mm3_min": scenario["Qf_mm3_min"],
        "ocupacion_EDM_s_pieza": occupation,
        "carga_EDM_h_ano": good * occupation / 3600,
        "unidades_nominales": math.ceil(good * occupation / (hours * 3600)),
    })
out = {
    "fuente_tiempos": "data/fabricacion/comprobacion-edm-laterales.json#/planificacion_temporal",
    "fuente_calendario": "results/emplazamiento/cadencia-objetivo.json",
    "piezas_buenas_ano": good,
    "horas_nominales_ano_equipo": hours,
    "disponibilidad_hipotesis": 1.0,
    "salida_buena_hipotesis": 1.0,
    "ocupacion_fija_hipotetica_s_pieza": fixed_seconds,
    "unidades_nominales_por_ocupacion_fija": math.ceil(good * fixed_seconds / (hours * 3600)),
    "alcance_cota_fija": "Cota aritmetica del modelo de reserva exclusiva y auxiliares hipoteticos, incluso si la erosion tendiera a cero. No es minimo fisico ni aplica si cambia la secuencia o se libera la maquina en tareas externas.",
    "formula": "ceil(piezas_buenas * ocupacion_EDM_s / (salida_buena * horas_nominales * 3600 * disponibilidad))",
    "escenarios": rows,
    "predimensionamiento_comparador_6061": {},
    "alcance": "La malla de tasas arbitrarias heredada conserva reserva exclusiva, auxiliares y preparacion de la ficha EDM, con disponibilidad y salida buena ideales; los otros escenarios declaran sus propias hipotesis. Ninguno incluye reposiciones, espera o fabricacion de electrodos ni acredita capacidad. Las unidades son EDM paralelas, no lineas completas. No determina superficie ni compatibilidad de equipo.",
}
test = proxy["ensayos_publicados"][0]
q = test["MRR_mm3_min"]
availability = 0.85
yield_fraction = 0.98
volume = edm["particion"]["V_grueso_mm3"] + edm["particion"]["V_fino_mm3"]
occupation = fixed_seconds + 60 * volume / q
out["predimensionamiento_comparador_6061"] = {
    "referencia": "data/fabricacion/reserva-laterales-fusion.json#/alternativas_comerciales_exa/comparador_experimental_edm/ensayos_publicados/0",
    "maquina_estudio": "GF FORM P600 con interfaz propia no rotativa de estudio; montaje y acceso pendientes de validacion",
    "tasa_unica_supuesta_mm3_min": q,
    "cobertura_tasa": "Se usa la misma tasa experimental en ambos tramos como aproximacion de calculo; no describe fases de generador ni garantiza Ra en la pieza.",
    "disponibilidad_supuesta": availability,
    "salida_buena_supuesta": yield_fraction,
    "base_factores": "85% y 98% son hipotesis de proyecto para sensibilidad, no datos de planta ni tasas de rechazo medidas.",
    "piezas_procesadas_ano": good / yield_fraction,
    "ocupacion_EDM_s_pieza": occupation,
    "carga_EDM_h_ano": good / yield_fraction * occupation / 3600,
    "unidades_paralelas_estudio": math.ceil(good * occupation / (yield_fraction * hours * 3600 * availability)),
    "limites": "Extrapolacion exploratoria de ensayo en 6061 y cavidad pequena a AlSi7MgCu0.5 T5 y cuatro frentes. No incorpora fabricacion ni reposicion de electrodos ni demuestra acceso, integridad o rugosidad. La disponibilidad incluye perdidas de tiempo, no volver a incluirlas en la ocupacion. Preparacion y auxiliares reservan EDM segun hipotesis previa. No es capacidad contratada ni dotacion definitiva.",
}
events = {event["evento"]: event["cantidad"] * event["min_por_evento"]
          for event in edm["eventos_auxiliares"]}
inside_minutes = sum(events[name] for name in (
    "instalar/retirar electrodo y aproximaciones externas",
    "palpar referencias", "llenar/vaciar cuba"))
outside_minutes = edm["auxiliares_min"] - inside_minutes
assert inside_minutes == 188 and outside_minutes == 95
extra_transfer_minutes = 4 * 5
occupation_split = 60 * (volume / q + inside_minutes + extra_transfer_minutes) + edm["preparacion"]["amortizada_s_pieza"]
out["alternativa_liberacion_entre_poses"] = {
    "estado": "sensibilidad de organizacion, no secuencia validada",
    "auxiliares_en_maquina_min": inside_minutes,
    "auxiliares_fuera_maquina_min": outside_minutes,
    "intercambios": 4,
    "minutos_adicionales_por_intercambio": 5,
    "criterio_intercambio": "Hipotesis nueva por pose: cinco minutos para entrada y salida del cassette, incluidas fijacion y liberacion, adicionales a instalacion del electrodo y aproximaciones ya contadas. Requiere medios y maniobra compatibles.",
    "ocupacion_EDM_s_pieza": occupation_split,
    "unidades_paralelas_estudio": math.ceil(good * occupation_split / (yield_fraction * hours * 3600 * availability)),
    "residencia_secuencial_s_sin_esperas": 60 * (volume / q + edm["auxiliares_min"] + extra_transfer_minutes),
    "preparacion_EDM_s_pieza": edm["preparacion"]["amortizada_s_pieza"],
    "condiciones": "Exige cassettes y electrodos preparados, espacio externo, medios de elevacion y reorientacion, y suficientes piezas disponibles para reutilizar la maquina durante los 95 min externos. El palpado permanece en cada pose. La residencia secuencial no incluye preparacion previa ni esperas; la ocupacion si incluye preparacion. No se contabilizan como cero ni se suponen gratis los recursos externos o sus colas.",
    "limite": "Usa la misma tasa 6061, disponibilidad y salida buena del escenario comparador. No valida transferencia, choque, repetibilidad ni capacidad de recursos auxiliares; cambio de tiempos, cassettes o electrodos puede alterar el resultado.",
}
operator_minutes = sum(events[name] for name in (
    "transferencia inicial", "instalar/retirar electrodo y aproximaciones externas",
    "reorientar cassette fuera del tanque", "palpar referencias", "limpieza externa")) + extra_transfer_minutes
inspection_minutes = events["control final"]
out["alternativa_liberacion_entre_poses"]["recursos_auxiliares"] = {
    "disponibilidad_hipotesis": availability,
    "criterio": "Disponibilidad del 85% aplicada tambien a puestos auxiliares solo como hipotesis de dimensionamiento. Una persona atiende cada maniobra y palpado por su duracion completa; llenado/vaciado sin vigilancia continua. El control EDM es intermedio y no incluye CUL-04. No suma puestos a maquinas ni acredita el numero de personas por turno.",
    "manipulacion_y_palpado_min_pieza": operator_minutes,
    "puestos_manipulacion_y_palpado_equivalentes": math.ceil(good / yield_fraction * operator_minutes / 60 / (hours * availability)),
    "control_EDM_min_pieza": inspection_minutes,
    "puestos_control_EDM_equivalentes": math.ceil(good / yield_fraction * inspection_minutes / 60 / (hours * availability)),
    "excluye": "Fabricacion y reposicion de electrodos, preparacion por lote de 90 min, retorno al CNC, transporte adicional, esperas, descansos y cualquier solape que requiera mas de una persona. Los puestos pueden compartir recursos con otras operaciones solo tras comprobar capacidad y horarios.",
}
cnc_occupation = cnc["ocupacion_incluyendo_preparacion_s"]
out["carga_CNC_laterales"] = {
    "fuente": "data/fabricacion/tiempos-laterales-desarrollados.json#/CNC_conocido",
    "ocupacion_s_pieza": cnc_occupation,
    "disponibilidad_hipotesis": availability,
    "salida_buena_desde_CNC_hasta_entrega_hipotesis": yield_fraction,
    "unidades_paralelas_CNC_laterales": math.ceil(good * cnc_occupation / (yield_fraction * hours * 3600 * availability)),
    "alcance": "Solo CNC de laterales y su preparacion, sin otras operaciones CNC, retorno, espera ni carga de EDM. El 98% acumulado desde CNC es hipotesis de comparacion, no tasa medida y puede ser distinto del rendimiento desde EDM. Centros secuenciales con EDM, no restarlos ni contarlos como la misma maquina.",
}
finish_passes = [layer for layer in lateral_timing["segmentacion"]["capas"]
                 if layer["fase"] == "estandar" and layer["punta_abs_y_mm"] == 90.001]
assert len(finish_passes) == 2 and {layer["lado"] for layer in finish_passes} == {-1, 1}
saved_cnc = sum(layer["barrido_segmentado_s"] for layer in finish_passes)
additional_volume = geometry_alternative["diferencia_retirada_edm_mm3"]
assert abs(geometry_alternative["original"]["retirada_edm_ideal_mm3"] - volume) < 0.001
assert abs(geometry_alternative["sin_acabado"]["retirada_edm_ideal_mm3"] - volume - additional_volume) < 0.001
new_cnc = cnc_occupation - saved_cnc
new_edm = occupation_split + 60 * additional_volume / q
out["alternativa_sin_acabado_cnc"] = {
    "geometria": "data/fabricacion/alternativa-sin-acabado-lateral-fusion.json",
    "tiempos_CNC": "data/fabricacion/tiempos-laterales-desarrollados.json#/segmentacion/capas",
    "volumen_edm_adicional_mm3": additional_volume,
    "barrido_CNC_retirado_s": saved_cnc,
    "ocupacion_CNC_lateral_s_pieza": new_cnc,
    "unidades_CNC_lateral": math.ceil(good * new_cnc / (yield_fraction * hours * 3600 * availability)),
    "ocupacion_EDM_s_pieza": new_edm,
    "unidades_EDM": math.ceil(good * new_edm / (yield_fraction * hours * 3600 * availability)),
    "hipotesis": "Mismos auxiliares, preparacion, intercambio, disponibilidad 85%, salida buena 98% y tasa unica 6061. Solo se elimina barrido segmentado de dos acabados y se suma el volumen EDM adicional; no se descuentan otros movimientos. No se atribuye distinta calidad a la ruta.",
    "limites": "Comparacion exploratoria con solidos ideales equivalentes y contactos conservados; la cobertura con barridos de conductores deja 728,333 mm3 del objetivo sin solapamiento (ver acceso-sin-acabado-lateral-fusion.json), sin representar gap. La secuencia no esta cerrada y puede necesitar otras pasadas. Descarga, rugosidad, desgaste, vida de electrodos y rigidez siguen pendientes. Las tasas experimentales no proceden del material ni geometria de esta pieza. No suma operaciones CNC adicionales, esperas o recursos de electrodos.",
}
cut_baseline = cnc["barrido_desbaste_s"] + cnc["barrido_estandar_s"] - saved_cnc
noncut_baseline = new_cnc - cut_baseline
assert noncut_baseline >= 0
regions = read("data/fabricacion/reserva-objetivo-laterales-fusion.json")["regiones_aire_acreditadas"]


def duration(length, feed):
    if length < 1e-10:
        return 0.0
    speed = feed / 60
    return length / speed + speed / 100 if length >= speed * speed / 100 else 2 * math.sqrt(length / 100)


def segment_duration(a, b, feed, side):
    axis = 0 if a[0] != b[0] else 1
    lo, hi = sorted((a[axis], b[axis]))
    intervals = []
    for region in regions:
        lower, upper = region["centros_xz_mm"]
        if region["lado"] == side and lower[1-axis] <= a[1-axis] <= upper[1-axis]:
            start, end = max(lo, lower[axis]), min(hi, upper[axis])
            if end > start:
                intervals.append((start, end))
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    cursor, split = lo, 0.0
    for start, end in merged:
        split += duration(start - cursor, feed) + duration(end - start, 3000)
        cursor = end
    split += duration(hi - cursor, feed)
    return min(split, duration(hi - lo, feed))


fast_cut = 0.0
for name, path in (("desbaste", "data/fabricacion/recorrido-alb225-paso-18-fusion.json"),
                   ("estandar", "data/fabricacion/recorrido-alb225-estandar-fusion.json")):
    geometry = read(path)
    for side_data in geometry["resultados"]:
        side = side_data["lado"]
        states = side_data["estados"] if name == "desbaste" else side_data["estados"][3:]
        for state in states:
            tip = state["punta_abs_y_mm"]
            if name == "estandar" and abs(tip - 90.001) < 1e-8:
                continue
            if name == "desbaste":
                rows = geometry["parametros_barrido"]["filas_z_mm"]
                x0, x1 = geometry["parametros_barrido"]["centros_x_mm"]
                feed = geometry["escenario_corte"]["eleccion"]["vf_mm_min"]
            else:
                rows, (x0, x1) = state["filas_z_mm"], state["centros_x_mm"]
                feed = next(layer["vf_mm_min"] for layer in geometry["propuesta_parcial"]["capas"]
                            if layer["lado"] == side and abs(layer["punta_abs_y_mm"] - tip) < 1e-8)
            nodes = [(x, z) for index, z in enumerate(rows)
                     for x in ((x0, x1) if index % 2 == 0 else (x1, x0))]
            fast_cut += sum(segment_duration(a, b, 2 * feed, side) for a, b in zip(nodes, nodes[1:]))
fast_occupation = noncut_baseline + fast_cut
out["sensibilidad_CNC_doble_velocidad"] = {
    "comparador": "Makino a500iR, husillo HSK-A63 opcional 24000 rpm",
    "fuente": "https://www.makino.eu/es-es/machine-technology/machines/horizontal-5-axis/a500ir",
    "base": "alternativa_sin_acabado_cnc",
    "rpm_desbaste_antes_y_despues": [5000, 10000],
    "rpm_semiacabado_antes_y_despues": [12000, 24000],
    "hipotesis": "Avances de corte al doble con igual avance por diente; mismas trayectorias, enlaces de aire a 3000 mm/min, aceleracion 100 mm/s2 y preparacion sin reducir. Escenario matematico, no recomendacion de corte.",
    "barridos_actuales_s": cut_baseline,
    "resto_ocupacion_s": noncut_baseline,
    "barridos_doble_avance_s": fast_cut,
    "ocupacion_CNC_s_pieza": fast_occupation,
    "unidades_CNC_lateral": math.ceil(good * fast_occupation / (yield_fraction * hours * 3600 * availability)),
    "limites": "Ficha Makino publica 24000 rpm opcionales, no garantiza compatibilidad del util. La tabla NS de desbaste de largo alcance usa 5000 rpm; la tabla de semiacabado de la herramienta estandar usa 12000 rpm con salida 40 mm. Antes de seleccionar, comprobar herramienta, agarre, estabilidad y fuerzas, cabezal, accesos, pallet y giro. No actualiza residencia EDM ni corrige su cobertura pendiente.",
}
route = read("data/fabricacion/tiempos-ruta-estudio.json")
other_cul = [row for row in route["operaciones"]
             if row["id"].startswith("CUL") and row["id"] != "CUL-01.3"]
resources = {}
for row in other_cul:
    entry = resources.setdefault(row["recurso"], {"operaciones": [], "ocupacion_s_pieza": 0.0})
    entry["operaciones"].append(row["id"])
    entry["ocupacion_s_pieza"] += row["ocupacion_equivalente_s_pieza"] + row["preparacion_amortizada_s_pieza"]
resources["centro_culata"]["operaciones"].insert(1, "CUL-01.3 CNC sin acabado")
resources["centro_culata"]["ocupacion_s_pieza"] += new_cnc
for entry in resources.values():
    entry["unidades_equivalentes"] = math.ceil(good * entry["ocupacion_s_pieza"] / (yield_fraction * hours * 3600 * availability))
out["balance_funciones_culata"] = {
    "fuente_ruta": "data/fabricacion/tiempos-ruta-estudio.json#/operaciones",
    "recursos": resources,
    "edm": {"ocupacion_s_pieza": new_edm, "unidades_equivalentes": out["alternativa_sin_acabado_cnc"]["unidades_EDM"]},
    "apoyos_EDM": "alternativa_liberacion_entre_poses.recursos_auxiliares",
    "disponibilidad_hipotesis": availability,
    "salida_buena_acumulada_desde_cada_funcion_hipotesis": yield_fraction,
    "alcance": "Se sustituye una sola vez CUL-01.3 base por CNC lateral alternativo y EDM separada. Cada funcion procesa el mismo volumen: rendimiento acumulado 98% con perdida hipotetica tras la ultima funcion contabilizada, sin rechazos adicionales entre etapas. Los identificadores por recurso son agrupacion, no secuencia completa. Recepcion y metrologia pueden compartirse con otras familias, cuyas cargas no se incluyen. Retorno EDM-CNC es manipulacion externa, no tiempo de maquina. Faltan electrodos y esperas; las cifras son escenarios, no dimensionamiento final.",
}
return_seconds = lateral_timing["continuacion"]["retorno_EDM_a_cierres"]["duracion_s"]
operator_combined_s = operator_minutes * 60 + return_seconds
out["balance_funciones_culata"]["manipulacion_EDM_y_retorno"] = {
    "duracion_s_pieza": operator_combined_s,
    "unidades_equivalentes": math.ceil(good * operator_combined_s / (yield_fraction * hours * 3600 * availability)),
    "preparacion_EDM_humana_s_pieza": edm["preparacion"]["amortizada_s_pieza"],
    "unidades_si_preparacion_requiere_una_persona": math.ceil(good * (operator_combined_s + edm["preparacion"]["amortizada_s_pieza"]) / (yield_fraction * hours * 3600 * availability)),
    "criterio": "Retorno 900s se asigna al mismo recurso de las maniobras EDM, no a CNC ni a EDM. La preparacion es sensibilidad adicional suponiendo una persona durante 270s/pieza; no esta acreditado. No sumar esta carga a los 206 puestos base ni sumar redondeos parciales. No incorpora electrodos ni esperas.",
}
floor_width_m, floor_depth_m = 3.040, 2.830
unit_floor_m2 = floor_width_m * floor_depth_m
out["huella_comparadora_EDM"] = {
    "maquina": "GF AgieCharmilles FORM P 600",
    "fuente_catalogo_id": "2ec4e4273a6f5dc41db539898dfc304d78a0f84f4cf07646d6c02a5a2da64918",
    "pagina_impresa": 20,
    "tipo_cota": "Floor space, ancho por fondo; dimensiones de maquina distintas: 2265 x 2110 mm",
    "ancho_m": floor_width_m,
    "fondo_m": floor_depth_m,
    "superficie_rectangular_m2_por_equipo": unit_floor_m2,
    "unidades_escenario_intercambio": out["alternativa_liberacion_entre_poses"]["unidades_paralelas_estudio"],
    "suma_rectangulos_m2": unit_floor_m2 * out["alternativa_liberacion_entre_poses"]["unidades_paralelas_estudio"],
    "unidades_sin_acabado_CNC": out["alternativa_sin_acabado_cnc"]["unidades_EDM"],
    "suma_rectangulos_sin_acabado_CNC_m2": unit_floor_m2 * out["alternativa_sin_acabado_cnc"]["unidades_EDM"],
    "alcance": "Suma aritmetica de rectangulos de catalogo sin solapamiento para el escenario de intercambio hipotetico. No es superficie de nave: el catalogo no aclara que accesos o mantenimiento incluye. Manipulacion, esperas, metrologia, servicios y fabricacion de electrodos requieren estudio; sumar solo superficies adicionales tras comprobar solapes. La configuracion de estudio no esta validada.",
}
cnc_length_m, cnc_width_m = 7.080, 3.180
cnc_rectangle = cnc_length_m * cnc_width_m
out["huella_comparadora_CNC"] = {
    "maquina": "HELLER HF 5500 FLEX, carga a mesa",
    "fuente_catalogo_id": "fe9a13139172bf9c965baf13fc3c978dbc250b9fd0950237caa8e74e23467e6c",
    "pagina_impresa": 25,
    "configuracion": "Maquina base, almacen de herramientas de cadena estandar, refrigerante con filtro de banda de papel y plataformas si se requieren; dimensiones exteriores aproximadas de catalogo.",
    "largo_m": cnc_length_m,
    "ancho_m": cnc_width_m,
    "rectangulo_m2_por_equipo": cnc_rectangle,
    "unidades_sin_acabado_CNC": out["alternativa_sin_acabado_cnc"]["unidades_CNC_lateral"],
    "suma_rectangulos_m2": cnc_rectangle * out["alternativa_sin_acabado_cnc"]["unidades_CNC_lateral"],
    "alcance": "Suma de rectangulos sin solape para CNC lateral solamente; no es huella de linea ni nave. Accesos, mantenimiento, manipulacion y zonas compartidas requieren comprobarse sin duplicacion. Otras operaciones, configuracion exacta y viabilidad del cabezal no estan incorporadas.",
}
target = ROOT / "data/fabricacion/carga-edm-culata-sensibilidad.json"
target.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
