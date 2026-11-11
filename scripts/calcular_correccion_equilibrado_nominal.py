"""Cribado histórico de capacidad de las zonas Ø8 frente al CAD nominal.

La solución vigente Ø7,4 está en equilibrado-estudio.json. No autoriza
retirada ni cambia piezas. Compara dos bolsillos con una opción
de tres; sus volúmenes máximos vienen de booleanos Fusion ya archivados.
"""

import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
MEASURED = ROOT / "data/fabricacion/conductos-y-equilibrado-nominal.json"
ZONES = ROOT / "data/definicion-piezas/resultados/estudio-fabricacion-fusion.json"
LIMITS = ROOT / "data/fabricacion/soluciones-procesos-posteriores.json"
OUT = ROOT / "data/fabricacion/correccion-equilibrado-nominal.json"


def bounded_minimum(A, target):
    """Min ||target-A*f||, 0<=f<=1, hasta tres columnas.

    En R² hay un óptimo con como máximo dos variables libres. Se recorren
    todas las caras, aristas y vértices relevantes de la caja de factores.
    """
    count = A.shape[1]
    best = None
    for free_count in range(min(2, count) + 1):
        for free in itertools.combinations(range(count), free_count):
            fixed = [i for i in range(count) if i not in free]
            for bounds in itertools.product((0.0, 1.0), repeat=len(fixed)):
                f = np.zeros(count)
                f[fixed] = bounds
                residual = target - A @ f
                if free:
                    values, _, _, _ = np.linalg.lstsq(A[:, free], residual, rcond=None)
                    if np.any(values < -1e-9) or np.any(values > 1 + 1e-9):
                        continue
                    f[list(free)] = np.clip(values, 0, 1)
                value = float(np.linalg.norm(target - A @ f))
                if best is None or value < best[0]:
                    best = (value, f)
    return best


def segment_distance(first, second):
    p, q = np.array(first["boca_nominal_mm"]), np.array(second["boca_nominal_mm"])
    d = np.array(first["fin_max_mm"]) - p
    e = np.array(second["fin_max_mm"]) - q
    return bounded_minimum(np.column_stack((d, -e)), q - p)[0]


def main():
    measured = _datos_sqlite.load(MEASURED)
    zones = _datos_sqlite.load(ZONES)["aproximaciones_ciguenal"]["zonas_correccion_equilibrado"]
    limits = _datos_sqlite.load(LIMITS)["equilibrado"]["planos"]
    reports = []
    for zone, plane, limit in zip(zones, measured["equilibrado_nominal"]["planos"], limits, strict=True):
        target = np.array(plane["U_YZ_g_mm"])
        pockets = zone["bolsillos_candidatos"]
        vectors = [item["masa_max_hipotetica_g"] * np.array(item["centro_volumen_mm"][1:]) for item in pockets]
        best_two = None
        full_solutions = []
        for count in (1, 2, 3):
            for ids in itertools.combinations(range(len(pockets)), count):
                if any(segment_distance(pockets[i], pockets[j]) <= 8.005 for i, j in itertools.combinations(ids, 2)):
                    continue
                A = np.column_stack([vectors[i] for i in ids])
                if count <= 2:
                    residual, fractions = bounded_minimum(A, target)
                    if best_two is None or residual < best_two["residual_g_mm"]:
                        best_two = {"residual_g_mm": residual, "indices": list(ids), "fracciones_de_vector_maximo": fractions.tolist(),
                                    "angulos_grados": [pockets[i]["angulo_desde_Z_hacia_Y_grados"] for i in ids]}
                residual = float(np.linalg.norm(target - A.sum(axis=1)))
                if residual <= limit["maximo_medido_g_mm"]:
                    full_solutions.append((count, residual, ids))
        chosen = min(full_solutions) if full_solutions else None
        proposal = None
        if chosen:
            count, residual, ids = chosen
            proposal = {"numero_bolsillos": count, "profundidad_mm": 4.0, "diametro_mm": 8.0,
                        "residual_nominal_g_mm": residual,
                        "residual_YZ_g_mm": (target - sum((vectors[i] for i in ids), start=np.zeros(2))).tolist(),
                        "bolsillos": [pockets[i] for i in ids],
                        "distancia_minima_entre_segmentos_mm": min((segment_distance(pockets[i], pockets[j]) for i, j in itertools.combinations(ids, 2)), default=None),
                        "limite": "Suma de volúmenes máximos archivados con separación geométrica. Requiere booleano conjunto y propiedades de masa del CAD corregido; no es residual medido."}
        reports.append({"x_plano_mm": plane["x_mm"], "vector_inicial_YZ_g_mm": target.tolist(),
                        "modulo_inicial_g_mm": plane["modulo_g_mm"], "maximo_guardado_g_mm": limit["maximo_medido_g_mm"],
                        "mejor_dos_bolsillos_relajacion_lineal": best_two,
                        "dos_bolsillos_suficientes_en_esta_relajacion": best_two["residual_g_mm"] <= limit["maximo_medido_g_mm"],
                        "opcion_discreta_bolsillos_completos": proposal})
    result = {
        "estado": "antecedente_cribado_D8_no_autorizado_para_pieza",
        "solucion_vigente": "data/fabricacion/equilibrado-estudio.json: cuatro bolsillos Ø7,4 × 4 mm; no reinterpretar los volúmenes Ø8 de este antecedente.",
        "planos": reports,
        "limitacion_prueba_de_dos": "Los factores continuos escalan vectores de bolsillos completos. No son profundidades de taladro exactas ni una prueba exhaustiva de todas las profundidades parciales sobre una superficie curva. El fallo de esta relajación identifica insuficiencia del modelo de dos bolsillos; la opción de tres se contrasta directamente con los volúmenes máximos conocidos.",
        "decision": "Si la opción exige tres bolsillos donde el estudio limita dos, presentar la revisión concreta antes de adoptarla. No cambiar límites históricos ni atribuir autorización por ejecutar este cálculo.",
        "huellas_sha256": {p.relative_to(ROOT).as_posix(): hashlib.sha256(_datos_sqlite.read_bytes(p)).hexdigest() for p in [MEASURED, ZONES, LIMITS, Path(__file__)]},
    }
    _datos_sqlite.save(OUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    for report in reports:
        choice = report["opcion_discreta_bolsillos_completos"]
        print(json.dumps({"plano": report["x_plano_mm"], "inicial": report["modulo_inicial_g_mm"],
                          "mejor_dos": report["mejor_dos_bolsillos_relajacion_lineal"],
                          "opcion": None if choice is None else {"n": choice["numero_bolsillos"], "residual": choice["residual_nominal_g_mm"], "angulos": [p["angulo_desde_Z_hacia_Y_grados"] for p in choice["bolsillos"]]}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
