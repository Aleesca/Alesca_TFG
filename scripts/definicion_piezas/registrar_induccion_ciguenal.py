"""Registra la especificación nominal de estudio de inducción del cigüeñal."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
DESTINO = ROOT / "data/fabricacion/resultados/especificacion-induccion-ciguenal.json"
GEOMETRIA = (
    ROOT / "data/definicion-piezas/resultados/censo-exterior-ciguenal-fusion.json"
)


def main():
    """Publica la especificación nominal de inducción con su referencia geométrica."""
    datos.save(
        DESTINO,
        {
            "alcance": "Especificación nominal de estudio; no acredita vida de servicio ni receta térmica.",
            "geometria": GEOMETRIA.relative_to(ROOT).as_posix(),
            "geometria_sha256": datos.digest(GEOMETRIA),
            "material_entrada": "42CrMo4 forjado +QT",
            "zonas": {
                "apoyos": ["F174", "F155", "F139", "F111", "F095"],
                "munequillas": ["F163", "F147", "F125", "F103"],
            },
            "funcion": "Endurecimiento superficial localizado de pistas; no se asigna tratamiento de radios por defecto.",
            "requisitos_tras_acabado": {
                "dureza_superficial_min_HRC": 53,
                "profundidad_HV450_intervalo_mm": [0.7, 1.5],
                "definicion_profundidad": "Distancia desde la superficie acabada hasta el cruce del perfil de microdureza con 450 HV; medida en sección perpendicular.",
            },
            "alivio": {
                "temperatura_C": [150, 180],
                "tiempo_meseta_hipotesis_min": 60,
                "enfriamiento": "aire",
            },
            "fuentes": [
                "https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50",
                "https://patents.google.com/patent/US20190143398A1/en",
            ],
            "fundamento": "Ovako indica para su material aptitud para inducción, mínimo 53 HRC y alivio 150–180 °C en aire; adoptar 53 HRC para el forjado acabado es una hipótesis de estudio, no propiedad garantizada de suministro. La meseta de 60 min y la banda residual 0,7–1,5 mm al umbral elegido de 450 HV son hipótesis propias para planificar el tratamiento. La patente cita 1,5–3 mm antes de rectificado y al menos 0,5 mm terminado como antecedentes generales, sin especificar este acero ni umbral HV. Se necesita presupuestar retirada y distorsión para derivar la capa previa.",
            "control": "Dureza superficial y fisuras por pieza; perfil de microdureza en sección de probeta o pieza representativa tras acabado; registrar distorsión antes del rectificado.",
        },
        ensure_ascii=False,
        indent=2,
    )
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
