"""Resume los ensayos SAT en ANSYS; no abre geometria ni utiliza OCC."""

import argparse
import ctypes
import gzip
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = "results/definicion-piezas/culata-mallado-ansys.json"
FUSION = "results/definicion-piezas/culata-sat-fusion.json"
MESH = "results/definicion-piezas/mallas/culata-ansys-sat-"


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def alive(pid):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    kernel.GetExitCodeProcess.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_ulong),
    ]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel.OpenProcess(0x1000, False, pid)
    if not handle:
        error = ctypes.get_last_error()
        if error == 87:
            return False
        raise ctypes.WinError(error)
    try:
        code = ctypes.c_ulong()
        if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
            raise ctypes.WinError(ctypes.get_last_error())
        return code.value == 259
    finally:
        kernel.CloseHandle(handle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout-independiente", type=float)
    parser.add_argument("--pid", type=int, action="append", default=[])
    args = parser.parse_args()
    states = {str(pid): alive(pid) for pid in args.pid}
    assert not any(states.values()), "Una sesion propia sigue activa"
    fusion = load(FUSION)
    for path, expected in fusion["huellas_sha256"].items():
        assert digest(path) == expected, path
    assert fusion["estado"] == "equivalente_en_fusion_mallabilidad_no_demostrada"
    paths = [
        FUSION,
        "scripts/mallar_culata_ansys.py",
        "scripts/resumir_mallado_culata_ansys.py",
        "data/cad/entrega/culata-entrega.step",
        "data/cad/estudio/culata-mallado.sat",
    ]
    tests = {}
    for method in ["conforme", "independiente"]:
        path = MESH + method + ".json.gz"
        summary = MESH + method + ".resumen.json"
        if (ROOT / summary).exists():
            report = load(summary)
            paths.append(summary)
        else:
            report = json.loads(gzip.decompress((ROOT / path).read_bytes()))
            report = {
                k: v for k, v in report.items() if k not in ["nodos", "tet10", "tri6"]
            }
        if (ROOT / path).exists():
            paths.append(path)
        if method == "independiente" and args.timeout_independiente:
            assert report["estado"] == "mallado_en_curso_sin_resultado"
            report.update(
                {
                    "estado": "malla_fallida_timeout",
                    "limite_s": args.timeout_independiente,
                    "timeout_herramienta_mcp_s": 180,
                    "resultado_volumetrico": "no_disponible",
                    "limite": "Interrumpido al limite; no acredita ausencia ni existencia de tetraedros en memoria. No hay malla exportada utilizable.",
                }
            )
            (ROOT / summary).write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        tests[method] = report
    exported = any(t.get("num_tetraedros", 0) > 0 for t in tests.values())
    conforming = tests.get("conforme", {})
    independent = tests.get("independiente", {})
    if exported:
        estado = "malla_exportada_calidad_pendiente"
    elif (
        conforming.get("num_tetraedros") == 0
        and independent.get("resultado_volumetrico") == "no_disponible"
    ):
        estado = "conforme_sin_tetraedros_e_independiente_interrumpido"
    else:
        estado = "malla_fallida"
    data = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "estado": estado,
        "lectura": (
            "PatchConforming termino con cero tetraedros. "
            "PatchIndependent se interrumpio y no acredita que el solido "
            "no se pueda mallar."
            if estado == "conforme_sin_tetraedros_e_independiente_interrumpido"
            else None
        ),
        "mallabilidad_demostrada": False,
        "geometria_sat_equivalente_en_fusion": True,
        "fusion_caras": fusion["sat"]["caras"],
        "fusion_contactos": len(fusion["contactos"]["sat"]),
        "ensayos": tests,
        "procesos_propios_activos": states,
        "objeciones": [
            "ANSYS importa 799 caras frente a las 801 en Fusion; no se acredita la equivalencia de esa traduccion por el mero recuento.",
            "La equivalencia del SAT comprobada en Fusion no acredita calidad de malla ni convergencia.",
            "Sin cargas, solucion estructural ni resultado de deformacion.",
        ],
        "huellas_sha256": {p: digest(p) for p in paths},
    }
    if data["lectura"] is None:
        del data["lectura"]
    (ROOT / TRACE).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "estado": data["estado"],
                "traza": TRACE,
                "procesos_propios_activos": states,
            }
        )
    )


if __name__ == "__main__":
    main()
