"""Resume los intentos reales de CalculiX; no convierte una entrada en resultado."""

import json
import re
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_deformacion_util_cul_02 import OUT, ROOT, load, save, sha
from calcular_rigidez_amarres import cuota


def main():
    """Consolida el estado de mallas, contactos y resultados del estudio de deformación."""
    audit_path = (
        ROOT
        / "data/definicion-piezas/resultados/mallas/export-calculix/auditoria-mallas-calculix.json"
    )
    contacts_path = (
        ROOT / "data/definicion-piezas/resultados/contactos-util-cul-02-step.json"
    )
    definition_path = ROOT / "data/fabricacion/rigidez-amarres.json"
    study_path = ROOT / "data/fabricacion/estudio-fabricacion.json"
    hypothesis_path = ROOT / "data/fabricacion/deformacion-util-cul-02.json"
    audit, contacts, definition, study = map(
        load, (audit_path, contacts_path, definition_path, study_path)
    )
    criteria = {entry["id"]: entry for entry in study["aceptacion"]["criterios"]}
    keys = (
        "CUL_guias_diametro",
        "CUL_cajas31_diametro",
        "CUL_cajas35_diametro",
        "CUL_caja_guia_coaxialidad_diametral",
        "CUL_cierres_planitud",
    )
    allowances = {
        key: cuota(criteria[key], definition["fraccion_presupuesto"]) for key in keys
    }
    meshes, dependencies = (
        {},
        [
            audit_path,
            contacts_path,
            definition_path,
            study_path,
            hypothesis_path,
            Path(__file__),
            ROOT / "scripts/fabricacion/amarres/calcular_rigidez_amarres.py",
        ],
    )
    for name in ("malla4-10mm", "malla6-4mm"):
        folder = OUT / name
        attempts = []
        for path in _datos_sqlite.glob_paths(folder, "*.resultado.json"):
            result = load(path)
            log = path.with_name(path.name.replace(".resultado.json", ".stdout.txt"))
            text = (
                _datos_sqlite.read_text(log, encoding="utf-8", errors="replace")
                if _datos_sqlite.exists(log)
                else ""
            )
            rejected = sorted(
                {
                    int(number)
                    for number in re.findall(
                        r"determinant in element\s+(\d+)", text, re.IGNORECASE
                    )
                }
            )
            attempts.append(
                {
                    **result,
                    "elementos_jacobiano_no_positivo": rejected,
                    "archivo_resultado": str(path.relative_to(ROOT)),
                }
            )
            dependencies.append(path)
            if _datos_sqlite.exists(log):
                dependencies.append(log)
        original = audit["mallas"][name]
        validation_path = folder / "precarga-validacion.json"
        validation = (
            load(validation_path) if _datos_sqlite.exists(validation_path) else None
        )
        validation_current = (
            validation is not None
            and bool(validation.get("huellas_sha256"))
            and all(
                _datos_sqlite.exists(ROOT / key) and sha(ROOT / key) == expected
                for key, expected in validation.get("huellas_sha256", {}).items()
            )
        )
        accredited = bool(
            validation_current
            and validation.get("precarga_acreditada_en_modelo_lineal")
        )
        if _datos_sqlite.exists(validation_path):
            dependencies.append(validation_path)
        cut = folder / "corte/cargas.json"
        prepared = load(cut) if _datos_sqlite.exists(cut) else None
        if prepared is not None:
            dependencies.append(cut)
        meshes[name] = {
            "nodos": original["nodos"],
            "tet10": original["elementos"],
            "integracion_previa_4_gauss": original["integracion"],
            "intentos": attempts,
            "hay_solucion_precarga": accredited,
            "validacion_precarga_vigente": validation_current,
            "validacion_precarga": validation,
            "corte_preparado": None
            if prepared is None
            else {
                "casos_superficie_reparto": len(prepared["casos"]),
                "segundos_miembros": 6 * len(prepared["casos"]),
                "residuo_resultantes_relativo_max": max(
                    c["residuo_resultantes_relativo_max"] for c in prepared["casos"]
                ),
                "archivo": str(cut.relative_to(ROOT)),
                "estado": prepared["estado"],
            },
            "cambio_diametro_mm": None,
            "coaxialidad_diametral_mm": None,
            "planitud_cierres_mm": None,
        }
    complete_preload = all(m["hay_solucion_precarga"] for m in meshes.values())
    state = (
        "precargas_disponibles_corte_pendiente"
        if complete_preload
        else "calculo_incompleto"
    )
    result = {
        "util": "UTIL-CUL-02",
        "estado": state,
        "adoptado": False,
        "alcance": "Culata de entrega entera y dos mallas originales, sin remallado ni cambio del orden de los nodos.",
        "material": load(hypothesis_path)["material"],
        "cuotas_calculadas_entradas_actuales": allowances,
        "contactos": {
            "discos_documentados": len(contacts["contactos"]),
            "todos_validos_en_step_fusion": contacts["todos_discos_validos"],
            "archivo": str(contacts_path.relative_to(ROOT)),
        },
        "mallas": meshes,
        "comparacion_volumen": audit["comparacion_volumen"],
        "comparacion_deformacion_entre_mallas": None,
        "cuotas_cerradas_por_este_calculo": False,
        "conclusion": "No hay deformacion de corte acreditada ni comparacion de convergencia de deformaciones. No se adopta el util por este calculo.",
        "solver_alternativo": "PaStiX solo ante falta de memoria o no convergencia; no corrige un jacobiano no positivo y no se invoca por ese motivo.",
        "limite": "Un FRD puede existir por un error del solver sin contener desplazamientos. Se exige terminacion correcta y datos de desplazamiento antes de presentar una malla como resuelta.",
        "huellas_sha256": {
            str(path.relative_to(ROOT)): sha(path) for path in dependencies
        },
    }
    path = ROOT / "data/definicion-piezas/resultados/deformacion-util-cul-02.json"
    save(path, result)
    print(
        json.dumps(
            {
                "archivo": str(path.relative_to(ROOT)),
                "estado": state,
                "precargas_resueltas": sum(
                    m["hay_solucion_precarga"] for m in meshes.values()
                ),
                "intentos": {
                    key: len(value["intentos"]) for key, value in meshes.items()
                },
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
