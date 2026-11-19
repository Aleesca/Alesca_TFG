"""Propaga cotas geométricas justificadas; no mide CAD ni estima U.

Las cotas de Hausdorff deben cubrir las superficies completas del dominio.
Una diferencia entre dos muestreos no acredita esas cotas.
"""

import argparse
import json
import math


def acotar_distancia(distancia_mm, cota_dominio_mm=None, cota_exterior_mm=None):
    """Acota una distancia con las desviaciones de ambos dominios, si se conocen."""
    valores = (distancia_mm, cota_dominio_mm, cota_exterior_mm)
    if any(x is not None and (not math.isfinite(x) or x < 0) for x in valores):
        raise ValueError("Distancia y cotas deben ser finitas y no negativas")
    if distancia_mm is None:
        raise ValueError("Falta la distancia medida en el dominio declarado")
    intervalo = None
    if cota_dominio_mm is not None and cota_exterior_mm is not None:
        error = cota_dominio_mm + cota_exterior_mm
        intervalo = [max(0.0, distancia_mm - error), distancia_mm + error]
    return {
        "distancia_en_dominio_declarado_mm": distancia_mm,
        "cota_Hausdorff_dominio_mm": cota_dominio_mm,
        "cota_Hausdorff_exterior_mm": cota_exterior_mm,
        "intervalo_condicional_mm": intervalo,
        "incertidumbre_expandida_mm": None,
        "limite": "Intervalo determinista condicionado a cotas acreditadas "
        "para ambos conjuntos completos. No valida el dominio, no cubre "
        "tolerancias de fabricación ni sustituye un presupuesto de incertidumbre.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distancia-mm", type=float, required=True)
    parser.add_argument("--cota-dominio-mm", type=float)
    parser.add_argument("--cota-exterior-mm", type=float)
    args = parser.parse_args()
    print(
        json.dumps(
            acotar_distancia(
                args.distancia_mm, args.cota_dominio_mm, args.cota_exterior_mm
            ),
            ensure_ascii=False,
            indent=2,
        )
    )
