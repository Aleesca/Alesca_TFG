"""Presupuesta las reservas nominales completas de estudio del cigüeñal."""

import almacen_datos as datos

ROOT = datos.ROOT
SOURCE = ROOT / "data/definicion-piezas/resultados/definicion-preformas-fusion.json"
NARIZ = ROOT / "data/definicion-piezas/resultados/reserva-nariz-ciguenal-fusion.json"
ZONAS = ROOT / "data/definicion-piezas/resultados/zonas-dificiles-ciguenal-fusion.json"
TARGET = ROOT / "data/definicion-piezas/resultados/caracteristicas.json"
DEST = ROOT / "data/fabricacion/resultados/presupuesto-reservas-ciguenal.json"


# Defecto de longitud medido desde el centro, por distancia: hombros hasta 400 mm y extremos hasta 630.
VARIACION_LONGITUD = {"hombros": 1.10, "extremos": 1.20}


def caso(nominal, variacion, localizacion, distorsion, saneado, acabado):
    """Calcula el remanente de una reserva tras descontar sus partidas."""
    restante = round(nominal - variacion - localizacion - distorsion - saneado - acabado, 6)
    return {
        "nominal_mm": nominal,
        "variacion_entrada_mm": variacion,
        "localizacion_mm": localizacion,
        "distorsion_postinduccion_mm": distorsion,
        "saneado_mm": saneado,
        "acabado_mm": acabado,
        "remanente_mm": restante if restante else 0.0,
    }


def main():
    """Publica los presupuestos de reservas a partir de la preforma registrada."""
    preforma = datos.load(SOURCE, pointer="/familias/ciguenal/adoptada")
    axial = datos.load(SOURCE, pointer="/familias/ciguenal/salida_brazos/reserva_axial_hombros_mm")
    volumen, caja, masa = (preforma[k] for k in ("volumen_mm3", "caja_mm", "masa_nominal_kg"))
    dimensiones = [caja[1][i] - caja[0][i] for i in range(3)]
    volumen_envolvente = dimensiones[0] * dimensiones[1] * dimensiones[2]
    relacion_forma = volumen / volumen_envolvente
    if not 0.16 < relacion_forma <= 0.32:
        raise ValueError("La relación de forma ha salido del intervalo S3 estudiado")
    diametro_objetivo = datos.load(TARGET, pointer="/ciguenal/main_journals/0/diameter_mm")
    diametro_munequilla = datos.load(TARGET, pointer="/ciguenal/crankpins/0/diameter_mm")
    diametro_preforma = 69.0
    radial = (diametro_preforma - diametro_objetivo) / 2
    if abs((65.0 - diametro_munequilla) / 2 - radial) > 1e-9:
        raise ValueError("La reserva nominal de muñequilla difiere de la de apoyo")

    fillets = datos.load(ZONAS, pointer="/inner_fillets_R1_5_stock")
    fillet_min = min(f["min_mm"] for f in fillets)
    fillet_max = max(f["max_mm"] for f in fillets)
    cono_normal = 1.414  # muestreado en reserva-nariz-ciguenal-fusion.json (56 puntos)
    datos.load(NARIZ, pointer="/samples")

    datos.save(
        DEST,
        {
            "alcance": "Presupuesto completo de estudio en dirección normal; cantidades supuestas, no tolerancias de proveedor.",
            "geometria": SOURCE.relative_to(ROOT).as_posix(),
            "geometria_sha256": datos.digest(SOURCE),
            "zonas_dificiles": ZONAS.relative_to(ROOT).as_posix(),
            "zonas_dificiles_sha256": datos.digest(ZONAS),
            "objetivo": TARGET.relative_to(ROOT).as_posix(),
            "objetivo_sha256": datos.digest(TARGET),
            "diametro_preforma_apoyo_mm": diametro_preforma,
            "diametro_objetivo_apoyo_mm": diametro_objetivo,
            "diametro_preforma_munequilla_mm": 65.0,
            "diametro_objetivo_munequilla_mm": diametro_munequilla,
            "marco_normativo": {
                "norma": "UNE-EN 10243-1:2000",
                "correccion": "UNE-EN 10243-1:2000/AC:2005",
                "estado": "Ambas fichas figuran vigentes en AENORmás; el visor de la corrección abrió el texto base y no permitió identificar sus cambios.",
                "relacion_volumen_caja_cad": relacion_forma,
                "volumen_caja_cad_mm3": volumen_envolvente,
                "clasificacion_forma_estudio": "S3 para caja alineada con ejes CAD; no se ha demostrado que sea el paralelepípedo mínimo ni se ha definido matriz y partición.",
                "ejemplo_anexo_A3": "Cigüeñal de 28Mn6 y 18 kg, grupo S3, acero M1; para una distancia entre centros de 48 mm el ejemplo usa ±0,25 mm en grado E. No es tolerancia del caso ni sobrematerial.",
            },
            "apoyos_y_munequillas_radial": caso(radial, 0.3, 0.2, 0.1, 0.2, 0.3),
            "hombros_y_brida_axial": caso(
                axial, VARIACION_LONGITUD["hombros"], 0.10, 0.05, 0.10, 0.10
            ),
            "brida_exterior_F003_radial": {
                **caso(2.00, 0.30, 0.20, 0.10, 0.20, 0.30),
                "nota": "Sin inducción; 0,30 mm de acabado corresponde a pase final de torneado.",
            },
            "nariz_F069_radial": {
                **caso(2.00, 0.30, 0.20, 0.10, 0.20, 0.30),
                "nota": "Sin inducción; 0,30 mm de acabado corresponde a pase final de torneado.",
            },
            "extremos_F000_F002_axial_cada_uno": caso(
                3.00, VARIACION_LONGITUD["extremos"], 0.10, 0.05, 0.10, 0.10
            ),
            "cono_F067_normal": {
                **caso(cono_normal, 0.30, 0.20, 0.10, 0.20, 0.30),
                "nota": "Muestra de 56 puntos; si la variación de entrada sube de 0,30 a 0,62 mm, el resto normal se anula.",
            },
            "hombro_F068_axial_r18_01_a_29_99": {
                **caso(axial, VARIACION_LONGITUD["hombros"], 0.10, 0.05, 0.10, 0.10),
                "nota": "En r de 16,01 a 17,99 mm la normal atraviesa longitudinalmente hasta x=+73 mm y no entra en el presupuesto axial.",
            },
            "acuerdos_R1_5_normal_muestreado": {
                "num_acuerdos": len(fillets),
                "reserva_normal_min_mm": fillet_min,
                "reserva_normal_max_mm": fillet_max,
                "presupuesto_min_mm": caso(fillet_min, 0.30, 0.20, 0.10, 0.20, 0.30),
                "nota": "Muestreo en preforma-ciguenal-reservas-axiales.step, sin los hombros ampliados; 1,5 mm es el radio acabado, no el sobrematerial.",
            },
            "collares_forja_R35_5_radial": {
                "num_collares": 17,
                "num_toros_exteriores_R37": 11,
                "reserva_radial_mm": 0.0,
                "tratamiento": "Conservada de forja; sin mecanizado en la ruta nominal.",
            },
            "analisis_sin_centros_extremos": {
                "reserva_axial_por_extremo_mm": 3.00,
                "material_siempre_eliminable_antes_acabado_mm": round(
                    3.00 - VARIACION_LONGITUD["extremos"] - 0.10 - 0.05, 3
                ),
                "masa_preforma_kg": masa,
                "conclusion": "Un taladro de centrado que quepa en ese material no arrastra la preforma y uno mayor deja resto en x=-656,7 o +70 mm; se admite ese resto en la entrega y los puntos se usan solo para tornear las pistas Ø64,8x20 mm.",
            },
            "interpretacion": "La reserva nominal se reparte en variación de entrada, localización, distorsión, saneado y acabado. El remanente radial es material disponible para desbaste; el remanente axial es margen. Los resultados requieren que las cotas de variación se cumplan en cada zona; el muestreo CAD no demuestra mínimo global.",
        },
    )
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
