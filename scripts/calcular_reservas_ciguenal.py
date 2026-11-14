"""Presupuesta las reservas nominales de estudio del cigüeñal."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
TARGET = ROOT / "data/definicion-piezas/resultados/caracteristicas.json"
DEST = ROOT / "data/fabricacion/resultados/presupuesto-reservas-ciguenal.json"


def caso(nominal, variacion, localizacion, distorsion, saneado, acabado):
    restante = round(nominal - variacion - localizacion - distorsion - saneado - acabado, 6)
    return {"nominal_mm": nominal, "variacion_entrada_mm": variacion,
            "localizacion_mm": localizacion, "distorsion_postinduccion_mm": distorsion, "saneado_mm": saneado,
            "acabado_mm": acabado,
            "remanente_mm": restante if restante else 0.0}


def main():
    axial = datos.load(SOURCE, pointer="/nominal_axial_addition_mm")
    volumen = datos.load(SOURCE, pointer="/candidate_volume_mm3")
    caja = datos.load(SOURCE, pointer="/candidate_bbox_mm")
    dimensiones = [caja[1][i] - caja[0][i] for i in range(3)]
    volumen_envolvente = dimensiones[0] * dimensiones[1] * dimensiones[2]
    relacion_forma = volumen / volumen_envolvente
    if not 0.16 < relacion_forma <= 0.32:
        raise ValueError("La relación de forma ha salido del intervalo S3 estudiado")
    diametro_objetivo = datos.load(TARGET, pointer="/ciguenal/main_journals/0/diameter_mm")
    diametro_munequilla = datos.load(TARGET, pointer="/ciguenal/crankpins/0/diameter_mm")
    diametro_preforma = 69.0  # Dimensión nominal de la preforma documentada.
    radial = (diametro_preforma - diametro_objetivo) / 2
    if abs((65.0 - diametro_munequilla) / 2 - radial) > 1e-9:
        raise ValueError("La reserva nominal de muñequilla difiere de la de apoyo")
    datos.save(DEST, {
        "alcance": "Presupuesto de estudio en dirección normal; cantidades supuestas, no tolerancias de proveedor.",
        "geometria": SOURCE.relative_to(ROOT).as_posix(),
        "geometria_sha256": datos.digest(SOURCE),
        "objetivo": TARGET.relative_to(ROOT).as_posix(),
        "objetivo_sha256": datos.digest(TARGET),
        "diametro_preforma_apoyo_mm": diametro_preforma,
        "diametro_objetivo_apoyo_mm": diametro_objetivo,
        "diametro_preforma_munequilla_mm": 65.0,
        "diametro_objetivo_munequilla_mm": diametro_munequilla,
        "referencia_metodo": "https://www.forging.org/Common/Uploaded%20files/Design%20Engineering%20Center/Product%20Design%20Guide%20for%20Forging.pdf",
        "marco_normativo": {
            "norma": "UNE-EN 10243-1:2000",
            "ficha": "https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0023246",
            "correccion": "UNE-EN 10243-1:2000/AC:2005",
            "ficha_correccion": "https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0034229",
            "estado": "Ambas fichas figuran vigentes en AENORmás; el visor de la corrección abrió el texto base y no permitió identificar sus cambios.",
            "relacion_volumen_caja_cad": relacion_forma,
            "volumen_caja_cad_mm3": volumen_envolvente,
            "clasificacion_forma_estudio": "S3 para caja alineada con ejes CAD; no se ha demostrado que sea el paralelepípedo mínimo ni se ha definido matriz y partición.",
            "ejemplo_anexo_A3": "Cigüeñal de 28Mn6 y 18 kg, grupo S3, acero M1; para una distancia entre centros de 48 mm el ejemplo usa ±0,25 mm en grado E. No es tolerancia del caso ni sobrematerial.",
        },
        "apoyos_y_munequillas_radial": caso(radial, 0.3, 0.2, 0.1, 0.2, 0.3),
        "hombros_y_brida_axial": caso(axial, 0.10, 0.10, 0.05, 0.10, 0.10),
        "sensibilidad_axial_variacion_0_15": caso(axial, 0.15, 0.10, 0.05, 0.10, 0.10),
        "sensibilidad_axial_variacion_0_80": caso(axial, 0.80, 0.10, 0.05, 0.10, 0.10),
        "interpretacion": "La reserva nominal se reparte en variación de entrada, localización, distorsión, saneado y acabado. El remanente radial es material disponible para desbaste; el remanente axial es margen. Los resultados requieren que las cotas y cotas de variación se cumplan en cada zona; el muestreo CAD no demuestra mínimo global.",
    }, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
