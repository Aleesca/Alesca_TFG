"""Suma solo componentes secuenciales con cifras de estudio disponibles.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_subtotales_tiempos_fabricacion.py.
Los subtotales no son ciclos completos ni entradas de simulación.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def toolguide_seconds(consultas, prefix):
    matches = [c for c in consultas if c["operacion"].startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(f"Consulta no única: {prefix}")
    minutes, seconds = (
        matches[0]["resultado_primero"]["tiempo_toolguide"].split()[0].split(":")
    )
    return 60 * int(minutes) + float(seconds)


def main():
    box_path = "data/fabricacion/tiempos-cajas-preliminares.json"
    hole_path = "data/fabricacion/tiempos-taladros-ciguenal-preliminares.json"
    journals_path = "data/fabricacion/tiempos-munones-previos-ideales.json"
    process_path = "data/fabricacion/soluciones-procesos-posteriores.json"
    wash_path = "data/fabricacion/ocupacion-lavado-preliminar.json"
    guide_path = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json"
    boxes, holes, journals, process, wash, guide = (
        read(p)
        for p in (
            box_path,
            hole_path,
            journals_path,
            process_path,
            wash_path,
            guide_path,
        )
    )
    consultas = guide["consultas"]
    head = [
        {
            "concepto": "plano inferior en caja rectangular de consulta",
            "tiempo_s": toolguide_seconds(
                consultas, "Planeado del plano inferior de culata"
            ),
            "fuente": guide_path,
        },
        {
            "concepto": "cierre superior con dos huellas, caja de consulta",
            "tiempo_s": toolguide_seconds(
                consultas, "Planeado del cierre superior que contiene las huellas"
            ),
            "fuente": guide_path,
        },
        {
            "concepto": "cierre superior con una huella, caja de consulta",
            "tiempo_s": toolguide_seconds(
                consultas, "Planeado del cierre superior que contiene la huella"
            ),
            "fuente": guide_path,
        },
        {
            "concepto": "corte de apertura y perfilado de ocho cajas",
            "tiempo_s": boxes["tiempo_corte_ocho_cajas_s"],
            "fuente": box_path,
        },
        {
            "concepto": "residencia de lavado individual",
            "tiempo_s": wash["culata"]["residencia_s_pieza"],
            "fuente": wash_path,
        },
    ]
    crank = [
        {
            "concepto": "avance axial ideal en nueve muñones premecanizados",
            "tiempo_s": journals["avance_axial_nueve_zonas_s"],
            "fuente": journals_path,
        },
        {
            "concepto": "avance ideal de las ocho bocas",
            "tiempo_s": holes["avance_corte_ocho_bocas_s"],
            "fuente": hole_path,
        },
        {
            "concepto": "calentamiento e indexado de nueve muñones",
            "tiempo_s": process["induccion"]["tiempo_preliminar_s"][
                "total_sin_revenido_ni_manipulacion"
            ],
            "fuente": process_path,
        },
        {
            "concepto": "rectificado de nueve muñones",
            "tiempo_s": process["rectificado"]["tiempo_de_los_nueve_munones_s"],
            "fuente": process_path,
        },
        {
            "concepto": "residencia de lavado por lote",
            "tiempo_s": wash["ciguenal"]["residencia_s_pieza"],
            "fuente": wash_path,
        },
    ]
    result = {
        "estado": "subtotal_parcial_candidato_no_entrada_simulacion",
        "recalculo": "scripts/uv.ps1 run --locked python scripts/calcular_subtotales_tiempos_fabricacion.py",
        "culata": {
            "componentes_secuenciales": head,
            "subtotal_residencia_s": sum(x["tiempo_s"] for x in head),
        },
        "ciguenal": {
            "componentes_secuenciales": crank,
            "subtotal_residencia_s": sum(x["tiempo_s"] for x in crank),
            "ocupacion_lavadora_s_lote": wash["ciguenal"]["ocupacion_recurso_s_lote"],
            "ocupacion_lavadora_s_pieza_lote_completo": wash["ciguenal"][
                "ocupacion_recurso_equivalente_s_pieza"
            ],
        },
        "criterio": "Suma de componentes de una misma pieza en el orden de la ruta, con seis cigüeñales lavados simultáneamente. No se multiplica por seis la residencia de lavado; no se suman tiempos de recursos distintos como capacidad de una sola máquina.",
        "limites": "No son ciclos completos ni cotas inferiores verificadas: combinan hipótesis y consultas que pueden cambiar. El tiempo rectangular completo queda sustituido por la ruta nominal de juntas funcionales completas con plato D63 y preforma PF-CUL-J. Este subtotal no incluye el resto de operaciones, tiempos no cortantes, controles, maniobras, temple y revenido cuando corresponda, equilibrado, espera por lote ni preparaciones. Cada cifra conserva las dependencias e incertidumbres de su fuente. No es la entrada de la simulación; esa entrada es data/fabricacion/tiempos-ruta-estudio.json.",
    }
    path = ROOT / "data/fabricacion/subtotales-tiempos-preliminares.json"
    path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("Subtotales parciales, no ciclos completos")


if __name__ == "__main__":
    main()
