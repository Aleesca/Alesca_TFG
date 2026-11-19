"""Registra hipótesis de estudio para el acabado de apoyos y muñequillas."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/definicion-piezas/resultados/requisitos-apoyos-ciguenal.json"


def main():
    """Registra los criterios de estudio de las superficies funcionales y su control."""
    resultado = {
        "alcance": "Hipótesis de estudio, no especificación del motor ni ajuste de cojinete",
        "fuente_geometria": "data/definicion-piezas/resultados/ciguenal-fusion.json",
        "fuente_geometria_sha256": datos.digest(
            ROOT / "data/definicion-piezas/resultados/ciguenal-fusion.json"
        ),
        "referencia_tecnica": "https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-%26-thumbnails/catalogs-and-literature/engine-parts-hd/ep-30jd-06web.pdf",
        "condiciones": "20 °C; U es cuota máxima de incertidumbre expandida del método. Intervalo: L+U <= medida <= H-U; máximo: medida+U <= límite.",
        "criterios": [
            {
                "id": "apoyos_diametro",
                "caras": ["F174", "F155", "F139", "F111", "F095"],
                "unidad": "mm",
                "intervalo": [63.9875, 64.0125],
                "U": 0.002,
            },
            {
                "id": "munequillas_diametro",
                "caras": ["F163", "F147", "F125", "F103"],
                "unidad": "mm",
                "intervalo": [59.9875, 60.0125],
                "U": 0.002,
            },
            {
                "id": "redondez",
                "aplicacion": "anchura radial de zona de redondez en cada sección controlada de apoyos y muñequillas",
                "unidad": "mm",
                "maximo": 0.005,
                "U": 0.001,
            },
            {
                "id": "conicidad",
                "aplicacion": "diferencia absoluta de diámetros entre secciones extremas de cada cilindro",
                "unidad": "mm",
                "maximo": 0.01,
                "U": 0.002,
            },
            {
                "id": "excentricidad",
                "aplicacion": "distancia entre cada eje de muñequilla y eje A de apoyos extremos",
                "unidad": "mm",
                "intervalo": [43.98, 44.02],
                "U": 0.004,
            },
            {
                "id": "fase",
                "aplicacion": "error angular de cada eje de muñequilla respecto al plano C",
                "unidad": "grados",
                "intervalo": [-0.05, 0.05],
                "U": 0.01,
            },
            {
                "id": "rugosidad_Ra",
                "aplicacion": "apoyos y muñequillas",
                "unidad": "µm",
                "maximo": 0.25,
                "U": 0.03,
            },
        ],
        "fundamento": "El intervalo de 0,025 mm toma la amplitud de la recomendación general de MAHLE para muñones de 38 a 250 mm; centrarlo en el nominal es hipótesis. La redondez de zona radial es una hipótesis distinta de la diferencia de diámetros del catálogo. Conicidad 0,010 mm es una elección de estudio y coincide numéricamente con la recomendación para longitudes de 25 a 50 mm; se aplica aquí a toda la cara cilíndrica. Ra 0,25 µm aproxima 10 micropulgadas, recomendadas para carga elevada: se adopta conservadoramente sin atribuir esa categoría al motor. Las cuotas U son hipótesis para planificar metrología, no incertidumbres demostradas.",
        "posicion_fundamento": "Excentricidad y fase son hipótesis de planificación, no requisitos del motor. A se materializa con los ejes de F174 y F095; C contiene A y el eje de F163. La banda de e implica carrera cinemática 88,00 ± 0,04 mm; ±0,05 grados equivale a unos ±0,038 mm de arco a e=44 mm.",
    }
    datos.save(DEST, resultado, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
