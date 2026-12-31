"""Registra la captura de proponer_preformas_fusion y dibuja sus secciones de control."""

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt

import almacen_datos as datos
from _comun import ROOT, sha256_path

DEST = ROOT / "data/definicion-piezas/resultados/definicion-preformas-fusion.json"
SCRIPT = ROOT / "scripts/definicion_piezas/fusion/proponer_preformas_fusion.py"
ESTUDIO = ROOT / "data/fabricacion/estudio-fabricacion.json"
FIGURAS = ROOT / "data/cad/anejo_figuras/preformas"

RESIDUO_MM3 = 0.5
# Borde de los cierres exteriores, donde la pared colada sube a 45° y la reserva muere en la arista.
FRANJA_CHAFLAN_Y_MM = (61.5, 64.6)

# Tapa: diámetro de entrega y primera pasada de la ruta, y profundidad máxima de su plaquita.
DIAMETRO_ENTREGA, DIAMETRO_PASADA_1, AP_MAXIMA_MM = 10.0, 8.0, 0.80
SALIDAS_FORJA = (1, 3, 5, 7)

ESTILO = {
    "vigente": ("#8a8a8a", 1.8, "Preforma vigente"),
    "propuesta": ("#d1495b", 1.1, "Preforma propuesta"),
    "entrega": ("#1f4e79", 0.7, "Entrega"),
}


def comprobar(result):
    """Falla si la entrega sale de una preforma o si la propuesta deja planos sin reserva."""
    for nombre, familia in result["familias"].items():
        for estado in ("vigente", "propuesta"):
            if estado in familia and familia[estado]["entrega_fuera_de_preforma_mm3"] > RESIDUO_MM3:
                raise ValueError(f"Falta material en {nombre}, preforma {estado}")
    ausente = result["familias"]["culata"]["propuesta"]["reserva_ausente"]
    if ausente["plano_inferior"]["restos"]:
        raise ValueError("El plano inferior propuesto no conserva toda la reserva")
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
            "primera_pasada_dentro_de_catalogo": pasada + variacion <= AP_MAXIMA_MM,
        }
        if reserva < consumo:
            raise ValueError(f"La boca {nombre} no cubre el presupuesto radial")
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
    for familia in result["familias"].values():
        for estado in ("vigente", "entrega", "propuesta"):
            if (
                estado in familia
                and sha256_path(ROOT / familia[estado]["step"]) != (familia[estado]["sha256"])
            ):
                raise ValueError(f"Ha cambiado {familia[estado]['step']}")
    comprobar(result)
    result["familias"]["tapa"]["prenucleo_conico"] = reservas_tapa(
        result["familias"]["tapa"]["pasador"]
    )
    ciguenal = result["familias"]["ciguenal"]
    fondo = ciguenal["paredes_sin_salida"]["distancia_maxima_mm"]
    ciguenal["sobreespesor_brazo_mm"] = {
        str(a): round(fondo * math.tan(math.radians(a)), 2) for a in SALIDAS_FORJA
    }
    dibujar(result.pop("secciones"))
    result["script"] = SCRIPT.relative_to(ROOT).as_posix()
    result["script_sha256"] = sha256_path(SCRIPT)
    datos.save(DEST, result)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")
    print(datos.digest(DEST))


if __name__ == "__main__":
    main()
