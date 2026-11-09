"""Sensibilidad cinemática de una envolvente lateral; no calcula un ciclo."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
geometry = json.loads((ROOT / "data/fabricacion/criba-planeado-lateral-27-fusion.json").read_text(encoding="utf-8"))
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
(ROOT / "data/fabricacion/tiempo-criba-lateral-27.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
