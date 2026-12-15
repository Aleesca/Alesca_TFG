"""Registra la captura de evaluar_util_tap01_fusion en el almacén."""

import argparse
import json
import math
from pathlib import Path

import almacen_datos as datos
from _comun import ROOT, save_json, sha256_path

DEST = ROOT / "data/definicion-piezas/resultados/util-tap01-fusion.json"
SCRIPT = ROOT / "scripts/definicion_piezas/fusion/evaluar_util_tap01_fusion.py"
COTAS = ROOT / "scripts/fabricacion/amarres/util_tap01.py"
# Residuo de coordenadas redondeadas a 0,001 mm en los contactos guardados.
SOLAPE_REDONDEO_MM3 = 0.2


def comprobar(result):
    """Falla si algún barrido o retirada toca el útil, salvo el recorrido de JI2."""
    for nombre, estado in result["estados"].items():
        if estado["solape_total_mm3"] or estado["holgura_minima_mm"] <= 0:
            raise ValueError(f"Colisión de herramienta en {nombre}")
    for nombre, retirada in result["retiradas"].items():
        if retirada["solape_total_mm3"] or retirada["holgura_minima_mm"] <= 0:
            raise ValueError(f"Colisión en la retirada de {nombre}")
    # JI2 se modela hasta la junta acabada: solapa la sobremedida aún sin planear.
    ji2 = result["brazos"]["JI2"]
    sobremedida = (
        math.pi
        * ji2["radio_zapata_mm"] ** 2
        * (ji2["contacto_z_mm"] - result["preforma_z_min_mm"])
    )
    for nombre, volumen in result["solape_montaje_mm3"].items():
        esperado = sobremedida if nombre == "JI2" else 0.0
        if abs(volumen - esperado) > SOLAPE_REDONDEO_MM3:
            raise ValueError(f"Interferencia de montaje en {nombre}: {volumen} mm3")
    if result["plano_rapido"]["holgura_util_mm"] <= 0:
        raise ValueError("El útil invade el plano rápido")


def main():
    """Comprueba la captura y las entradas antes de registrarla."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    args = parser.parse_args()
    result = json.loads(args.captura.read_text(encoding="utf-8-sig"))
    if sha256_path(ROOT / result["preforma"]) != result["preforma_sha256"]:
        raise ValueError("Ha cambiado la preforma de la tapa")
    comprobar(result)
    for clave, ruta in (("script", SCRIPT), ("cotas", COTAS)):
        result[clave] = ruta.relative_to(ROOT).as_posix()
        result[f"{clave}_sha256"] = sha256_path(ruta)
    save_json(DEST, result)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")
    print(datos.digest(DEST))


if __name__ == "__main__":
    main()
