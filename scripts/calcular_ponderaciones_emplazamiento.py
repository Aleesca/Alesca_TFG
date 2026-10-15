"""Trasladar las prioridades del autor a los indicadores, sin juicios AHP."""

import argparse
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path


# Correspondencia analítica del caso; los repartos iguales son hipótesis de método.
DESTINOS = {
    "Demanda local": ("L-01",),
    "Precio Suelo": ("E-01",),
    "Acceso a distribuidores": ("M-01",),
    "Restricciones medioambientales": (),  # A-01/A-07, sin compensación.
    "Integración Logística": ("L-01", "L-02"),
    "Carga impositiva": ("E-01",),
    "Competencia": ("M-01", "P-01"),
    "Meteorología": ("I-02",),
    "Coste de acceso de agua": ("E-01",),
    "Gestión de residuos": ("E-01",),
    "Coste de mano de obra": ("E-01",),
    "Acceso a mano de obra cualificada": ("P-01", "P-02"),
    "Acceso a subvenciones": ("E-01",),
    "Seguridad": ("O-01",),
    "Acceso a instalaciones": ("E-02", "I-01"),
}


def calcular(texto):
    """Conservar cada valoración; repartirla una vez entre sus destinos."""
    recibidas = {}
    for linea in texto.splitlines()[1:]:
        if not linea.strip():
            continue
        nombre, valor = linea.split("\t")
        if nombre == "TOTAL":
            continue
        if nombre in recibidas:
            raise ValueError(f"Prioridad duplicada: {nombre}")
        cantidad = Decimal(valor)
        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError(f"Valoración no positiva o no finita: {nombre}")
        recibidas[nombre] = cantidad
    if recibidas.keys() != DESTINOS.keys():
        raise ValueError("La lista de prioridades no coincide con los quince factores")
    total = sum(recibidas.values())
    acumuladas = {}
    correspondencia = []
    for nombre, destinos in DESTINOS.items():
        valor = recibidas[nombre]
        for destino in destinos:
            acumuladas[destino] = acumuladas.get(destino, Decimal(0)) + (
                valor / len(destinos)
            )
        correspondencia.append(
            {"factor": nombre, "valoracion": float(valor),
             "peso_original": float(valor / total), "destinos": list(destinos),
             "reparto": "igual" if destinos else "admisibilidad A-01/A-07"}
        )
    masa = sum(acumuladas.values())
    return {
        "metodo": "ponderacion_directa",
        "correspondencia": correspondencia,
        "suma_valoraciones": float(total),
        "masa_compensable": float(masa / total),
        "masa_admisibilidad": float(1 - masa / total),
        "pesos_indicadores": {
            indicador: float(valor / masa)
            for indicador, valor in sorted(acumuladas.items())
        },
        "hipotesis": [
            "Correspondencia analítica del agente, no nuevos juicios del autor.",
            "Reparto igual cuando un factor alimenta dos indicadores.",
            "Restricciones ambientales se comprueban en admisibilidad; no son ventaja.",
            "Normalización estructural antes de observar notas; no elimina indicadores ND.",
            "Fiscalidad, salarios, agua, residuos y ayudas solo afectan E-01 una vez.",
            "Ayudas no concedidas excluidas de BASE; no reciben una segunda nota.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--libro", type=Path)
    parser.add_argument("--comparacion", type=Path)
    args = parser.parse_args()
    if bool(args.libro) != bool(args.comparacion):
        parser.error("--libro y --comparacion deben indicarse juntos")
    result = calcular(args.entrada.read_text(encoding="utf-8-sig"))
    result["fuente"] = args.entrada.as_posix()
    result["sha256_fuente"] = hashlib.sha256(args.entrada.read_bytes()).hexdigest()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    if args.libro:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
        from emplazamiento_ahp import evaluate, json_default, read_book

        model = read_book(args.libro)
        model["ponderacion_directa"] = result
        evaluation = evaluate(model)
        evaluation["entrada_libro"] = {
            "ruta": args.libro.as_posix(),
            "sha256": hashlib.sha256(args.libro.read_bytes()).hexdigest(),
        }
        args.comparacion.parent.mkdir(parents=True, exist_ok=True)
        args.comparacion.write_text(
            json.dumps(evaluation, ensure_ascii=False, indent=2,
                       default=json_default, allow_nan=False) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
