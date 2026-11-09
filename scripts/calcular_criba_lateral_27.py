"""Sensibilidad cinemática de una envolvente lateral; no calcula un ciclo."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
geometry = json.loads((ROOT / "data/fabricacion/criba-planeado-lateral-27-fusion.json").read_text(encoding="utf-8"))
upper = json.loads((ROOT / "data/fabricacion/criba-tramos-z60-lateral-27-fusion.json").read_text(encoding="utf-8"))
sequence = json.loads((ROOT / "data/fabricacion/planeado-27-edm-laterales-fusion.json").read_text(encoding="utf-8"))
sequence_upper = json.loads((ROOT / "data/fabricacion/planeado-27-z60-edm-laterales-fusion.json").read_text(encoding="utf-8"))
capacity = json.loads((ROOT / "data/fabricacion/carga-edm-culata-sensibilidad.json").read_text(encoding="utf-8"))
diameter = 27.0
teeth = 2
feed_per_tooth = 0.35
reference_vc = 1357.0
rpm_comparator = 12000.0
distance = geometry["tiempo_geometrico"]["longitud_recta_por_pieza_mm"]
feed = rpm_comparator * teeth * feed_per_tooth
out = {
    "fuente_geometria": "data/fabricacion/criba-planeado-lateral-27-fusion.json#/tiempo_geometrico",
    "fuente_herramienta": "data/fuentes/catalogo.json#93a20691e5a55d58e156aa94524258d140d527db536f3abe8b75682a02b8e800",
    "fuente_condiciones": "Pagina impresa 23: herramienta especial de dos insertos PCD 10 ajustables y reemplazables, diametro 27 mm ajustable, puerto de admision en AlSi10 y profundidad de 3 mm en avance y retroceso.",
    "diametro_mm": diameter,
    "filos": teeth,
    "fz_comparador_mm_diente": feed_per_tooth,
    "vc_comparador_m_min": reference_vc,
    "rpm_calculadas_condiciones_publicadas": 1000 * reference_vc / (math.pi * diameter),
    "rpm_hipotesis": rpm_comparator,
    "fuente_rpm": "data/fabricacion/recorrido-alb225-estandar-fusion.json#/propuesta_parcial/husillo_propuesto: opcion HELLER PC63i a 12000 rpm; no valida la herramienta de conducto.",
    "vc_hipotesis_m_min": math.pi * diameter * rpm_comparator / 1000,
    "vf_hipotesis_mm_min": feed,
    "longitud_cuatro_tramos_mm": distance,
    "tiempo_recto_una_capa_s": distance / feed * 60,
    "limites": "Transferencia cinematica exploratoria de una herramienta de conducto AlSi10 a una envolvente funcional distinta; la fuente no aporta recomendacion para el planeado lateral estudiado. No modela filos reales, carga radial, entrada, aceleracion, enlaces, otras capas, cambios o el material restante. No acredita tiempo de operacion ni compatibilidad de herramienta/amarre ni acabado. No sustituye CNC+EDM.",
}
upper_distance = upper["longitudes"]["total_una_capa_mm"]
out["con_tramos_z60"] = {
    "fuente": "data/fabricacion/criba-tramos-z60-lateral-27-fusion.json#/longitudes",
    "longitud_tramos_mm": upper_distance,
    "tiempo_recto_una_capa_s": upper_distance / feed * 60,
    "limites": "Misma hipotesis de avance; tramos rectos sin enlaces, aceleraciones, aproximacion, capas ni resto. Envolvente ideal, no herramienta ni ciclo validados.",
}
rate = capacity["predimensionamiento_comparador_6061"]["tasa_unica_supuesta_mm3_min"]
previous_volume = json.loads((ROOT / "data/fabricacion/comprobacion-edm-laterales.json").read_text(encoding="utf-8"))["volumen_total_retirada_nominal_mm3"]
edm_occupation = capacity["alternativa_liberacion_entre_poses"]["ocupacion_EDM_s_pieza"] + 60 * (sequence["volumen_retirada_edm_mm3"] - previous_volume) / rate
out["EDM_ideal_posterior"] = {
    "fuente_geometria": "data/fabricacion/planeado-27-edm-laterales-fusion.json",
    "volumen_ideal_mm3": sequence["volumen_retirada_edm_mm3"],
    "tasa_unica_supuesta_mm3_min": rate,
    "ocupacion_s_pieza": edm_occupation,
    "unidades_EDM": math.ceil(capacity["piezas_buenas_ano"] * edm_occupation / (capacity["predimensionamiento_comparador_6061"]["salida_buena_supuesta"] * capacity["horas_nominales_ano_equipo"] * 3600 * capacity["predimensionamiento_comparador_6061"]["disponibilidad_supuesta"])),
    "hipotesis": "Misma tasa 6061, cuatro poses, auxiliares, intercambios y preparacion del escenario liberacion; disponibilidad 85% y salida buena 98%. Volumen cilindrico Ø27 se considera retirado idealmente.",
    "limites": "Las franjas no representan filos reales y los prismas EDM no prueban cobertura por electrodos. No se cuantifican otras pasadas, desgaste ni recursos externos. No usar como dimensionamiento final ni sumar con escenario EDM anterior.",
}
edm_upper = capacity["alternativa_liberacion_entre_poses"]["ocupacion_EDM_s_pieza"] + 60 * (sequence_upper["volumen_retirada_edm_mm3"] - previous_volume) / rate
out["EDM_ideal_con_z60"] = {
    "fuente_geometria": "data/fabricacion/planeado-27-z60-edm-laterales-fusion.json",
    "volumen_ideal_mm3": sequence_upper["volumen_retirada_edm_mm3"],
    "tasa_unica_supuesta_mm3_min": rate,
    "ocupacion_s_pieza": edm_upper,
    "unidades_EDM": math.ceil(capacity["piezas_buenas_ano"] * edm_upper / (capacity["predimensionamiento_comparador_6061"]["salida_buena_supuesta"] * capacity["horas_nominales_ano_equipo"] * 3600 * capacity["predimensionamiento_comparador_6061"]["disponibilidad_supuesta"])),
    "hipotesis": "Misma tasa, cuatro poses, auxiliares, intercambios, disponibilidad y salida buena del escenario previo; los tramos Ø27 se consideran retirados idealmente.",
    "limites": "Comparacion exploratoria, sin capacidad de corte real de herramienta, cobertura de electrodos, vida ni mecanizados faltantes. No sumar con otras alternativas ni dimensionar compra.",
}
out["EDM_ideal_con_z60"]["suma_rectangulos_comparador_m2"] = (
    out["EDM_ideal_con_z60"]["unidades_EDM"] * capacity["huella_comparadora_EDM"]["superficie_rectangular_m2_por_equipo"]
)
out["EDM_ideal_con_z60"]["limite_superficie"] = "Suma de rectangulos publicados FORM P600, no superficie de nave; accesos, mantenimiento y zonas compartidas requieren verificarse sin duplicar."
(ROOT / "data/fabricacion/tiempo-criba-lateral-27.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
