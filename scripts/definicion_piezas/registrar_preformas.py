"""Registra la captura de construir_preformas_fusion y dibuja sus secciones de control."""

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt

import almacen_datos as datos
from _comun import ROOT, sha256_path

DEST = ROOT / "data/definicion-piezas/resultados/definicion-preformas-fusion.json"
SCRIPT = ROOT / "scripts/definicion_piezas/fusion/construir_preformas_fusion.py"
ESTUDIO = ROOT / "data/fabricacion/estudio-fabricacion.json"
FIGURAS = ROOT / "data/cad/anejo_figuras/preformas"

RESIDUO_MM3 = 0.5
# Borde de los cierres exteriores, donde la pared colada sube a 45° y la reserva muere en la arista.
FRANJA_CHAFLAN_Y_MM = (61.5, 64.6)

# Tapa: diámetro de entrega y primera pasada de la ruta, y profundidad máxima de su plaquita.
DIAMETRO_ENTREGA, DIAMETRO_PASADA_1, AP_MAXIMA_MM = 10.0, 8.0, 0.80
DENSIDADES_KG_M3 = {"culata": 2660.0, "tapa": 2750.0, "ciguenal": 7800.0}

ESTILO = {
    "anterior": ("#8a8a8a", 1.8, "Preforma anterior"),
    "adoptada": ("#d1495b", 1.1, "Preforma adoptada"),
    "entrega": ("#1f4e79", 0.7, "Entrega"),
}


def comprobar(result):
    """Falla si la entrega sale de una preforma o si la adoptada deja planos sin reserva."""
    for nombre, familia in result["familias"].items():
        for estado in ("anterior", "adoptada"):
            if familia[estado]["entrega_fuera_de_preforma_mm3"] > RESIDUO_MM3:
                raise ValueError(f"Falta material en {nombre}, preforma {estado}")
    ausente = result["familias"]["culata"]["adoptada"]["reserva_ausente"]
    if ausente["plano_inferior"]["restos"]:
        raise ValueError("El plano inferior no conserva toda la reserva")
    y0, y1 = FRANJA_CHAFLAN_Y_MM
    for resto in ausente["cierres"]["restos"]:
        if not all(y0 <= abs(y) <= y1 for y in resto["y_mm"]):
            raise ValueError("Falta reserva de cierres fuera del borde a 45°")


def reservas_tapa(pasador):
    """Reserva radial y primera pasada en ambas bocas, en el peor caso del presupuesto."""
    partidas = next(
        p for p in datos.load(ESTUDIO)["presupuestos_mm"] if p["id"] == "tapa_taladros_radial"
    )
    variacion = sum(partidas["variacion_desfavorable"].values())
    consumo = variacion + partidas["saneado_minimo"] + partidas["acabado_asignado"]
    brida = pasador["diametro_brida_mm"]
    junta = brida + 2 * pasador["espesor_mm"] * math.tan(math.radians(pasador["salida_grados"]))
    bocas = {}
    for nombre, diametro in (("junta", junta), ("brida", brida)):
        pasada = (DIAMETRO_PASADA_1 - diametro) / 2
        reserva = (DIAMETRO_ENTREGA - diametro) / 2
        bocas[nombre] = {
            "diametro_mm": round(diametro, 3),
            "reserva_radial_mm": round(reserva, 3),
            "margen_peor_caso_mm": round(reserva - consumo, 3),
            "primera_pasada_mm": round(pasada, 3),
            "primera_pasada_peor_caso_mm": round(pasada + variacion, 3),
        }
        if reserva < consumo:
            raise ValueError(f"La boca {nombre} no cubre el presupuesto radial")
        if round(pasada + variacion, 6) > AP_MAXIMA_MM:
            raise ValueError(f"La primera pasada supera el catálogo en la boca {nombre}")
    return bocas


def dibujar(secciones):
    """Guarda una lámina por familia con sus secciones de control."""
    FIGURAS.mkdir(parents=True, exist_ok=True)
    for familia in dict.fromkeys(s["familia"] for s in secciones):
        grupo = [s for s in secciones if s["familia"] == familia]
        fig, ejes = plt.subplots(len(grupo), 1, figsize=(11, 4.2 * len(grupo)), squeeze=False)
        for ax, s in zip(ejes[:, 0], grupo, strict=True):
            for estado, (color, grosor, etiqueta) in ESTILO.items():
                for i, linea in enumerate(s["contornos"].get(estado, [])):
                    ax.plot(
                        *zip(*linea, strict=True),
                        color=color,
                        lw=grosor,
                        label=None if i else etiqueta,
                    )
            titulo = f"Sección {s['eje'].upper()} = {s['cota_mm']:g} mm".replace(".", ",")
            if familia == "ciguenal" and s["eje"] == "y":
                titulo += " (galerías del STEP original, no las rectas CIG-5)"
            libres = [e for e in "XYZ" if e != s["eje"].upper()]
            ax.set(
                aspect="equal",
                xlabel=f"{libres[0]} (mm)",
                ylabel=f"{libres[1]} (mm)",
                title=titulo,
            )
            ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
        fig.tight_layout()
        fig.savefig(FIGURAS / f"secciones-{familia}.png", dpi=150)
        plt.close(fig)


def main():
    """Comprueba la captura y sus entradas, la registra y dibuja las secciones."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captura", type=Path, help="JSON temporal emitido por Fusion")
    result = json.loads(parser.parse_args().captura.read_text(encoding="utf-8-sig"))
    for nombre, familia in result["familias"].items():
        for estado in ("anterior", "entrega", "adoptada"):
            solido = familia[estado]
            if sha256_path(ROOT / solido["step"]) != solido["sha256"]:
                raise ValueError(f"Ha cambiado {solido['step']}")
            solido["masa_nominal_kg"] = round(
                solido["volumen_mm3"] * 1e-9 * DENSIDADES_KG_M3[nombre], 4
            )
    comprobar(result)
    result["familias"]["tapa"]["prenucleo_conico"] = reservas_tapa(
        result["familias"]["tapa"]["pasador"]
    )
    dibujar(result.pop("secciones"))
    result["script"] = SCRIPT.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha256_path(SCRIPT)
    datos.save(DEST, result)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")
    print(datos.digest(DEST))


if __name__ == "__main__":
    main()
