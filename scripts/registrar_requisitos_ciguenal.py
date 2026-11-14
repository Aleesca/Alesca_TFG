"""Registra hipótesis de estudio para el acabado de apoyos y muñequillas."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/requisitos-apoyos-ciguenal.json"


def main():
    resultado = {
        "alcance": "Hipótesis de estudio, no especificación del motor ni ajuste de cojinete",
        "fuente_geometria": "data/definicion-piezas/resultados/ciguenal-fusion.json",
        "fuente_geometria_sha256": datos.digest(ROOT / "data/definicion-piezas/resultados/ciguenal-fusion.json"),
        "referencia_tecnica": "https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-%26-thumbnails/catalogs-and-literature/engine-parts-hd/ep-30jd-06web.pdf",
        "condiciones": "20 °C; U es cuota máxima de incertidumbre expandida del método. Intervalo: L+U <= medida <= H-U; máximo: medida+U <= límite.",
        "criterios": [
            {"id": "apoyos_diametro", "caras": ["F174", "F155", "F139", "F111", "F095"], "unidad": "mm", "intervalo": [63.975, 64.0], "U": 0.002},
            {"id": "munequillas_diametro", "caras": ["F163", "F147", "F125", "F103"], "unidad": "mm", "intervalo": [59.975, 60.0], "U": 0.002},
            {"id": "redondez", "aplicacion": "cada sección controlada de apoyos y muñequillas", "unidad": "mm", "maximo": 0.005, "U": 0.001},
            {"id": "rugosidad_Ra", "aplicacion": "apoyos y muñequillas", "unidad": "µm", "maximo": 0.25, "U": 0.03},
        ],
        "fundamento": "El intervalo de 0,025 mm toma la amplitud de la recomendación general de MAHLE para muñones de 38 a 250 mm; su posición bajo el nominal es hipótesis. La redondez adopta su valor orientativo para cargas elevadas y Ra 0,25 µm aproxima 10 micropulgadas. No se acredita que el motor pertenezca a esa categoría ni que el acabado se alcance sin pulido.",
    }
    datos.save(DEST, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
