"""Publica el alcance cuantificable de energía de planta para V300000."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
COSTES = ROOT / "data/costes/resultados"
CENSO_CNC = COSTES / "censo-electrico-v300000.json"
CENSO_ESPECIAL = COSTES / "censo-electrico-maquinaria-especial-v300000.json"
CENSO_MANUTENCION = COSTES / "censo-electrico-manutencion-v300000.json"
DESTINO = COSTES / "costes-energia-v300000.json"
REFERENCIA_NO_APLICADA = {
    "nivel": 2,
    "aplicada": False,
    "emisor": "Eurostat",
    "conjunto": "nrg_pc_205",
    "localizador": "España, banda IC, 2026-S1, I_TAX",
    "url": "https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_205__custom_20969627/default/table",
    "url_metadatos": "https://ec.europa.eu/eurostat/databrowser/bookmark/39df2ba1-2f5c-48e0-b329-aea76b1506f9?lang=en",
    "vigencia": "2026-S1",
    "fecha_consulta": "2026-12-12",
    "valor": 0.1604,
    "unidad": "EUR/kWh",
    "banda_mwh_ano_min_incluida": 500,
    "banda_mwh_ano_max_excluida": 2000,
    "motivo": "Precio con impuestos y gravámenes. No se aplica: el consumo cuantificado es nulo y la banda IC no se comprueba. El resto del estudio está sin IVA.",
}


def calcular_modelo(cnc, especial, manutencion):
    vmc = [e for e in cnc["equipos"] if e["incluir_en_suma_base"] and e["potencia_acometida_base_sin_opciones_kw"] is not None]
    resumen = cnc["resumen_parcial_bloque_4_2a"]
    grupos = {
        "cnc": {
            "cargas_excluidas": [e["id_puesto"] for e in cnc["equipos"] if e["incluir_en_suma_base"]] + [
                "extractores y transportadores de viruta VMC", "husillos opcionales de 12.000 rpm", "cuartos ejes VMC", "aire comprimido VMC y OP-20-1"
            ],
            "motivo": "Acometidas y potencias de husillo no son base de energía; periféricos y aire sin potencia eléctrica utilizable. OP-20-RES queda fuera de la base.",
        },
        "maquinaria_especial_y_auxiliares": {
            "cargas_excluidas": [e["id"] for e in especial["equipos"]],
            "motivo": "Potencias de componentes, rangos, opciones y referencias no son demanda ni base de energía; acometidas sin dato. OP-95 y SUP-05-06 no tienen unidades base.",
        },
        "recarga_manutencion": {
            "cargas_excluidas": ["recarga de los vehículos físicos, incluida la célula sin tarifa"],
            "motivo": "La hipótesis por punto no es potencia de placa ni demanda.",
        },
        "servicios_nave_u45_sup08": {
            "cargas_excluidas": ["alumbrado", "climatización", "fuerza general", "compresor"],
            "motivo": "Sin potencias eléctricas utilizables; el límite del office es un tope de incendio, no una carga.",
        },
    }
    for grupo in grupos.values():
        grupo.update({"efecto": "No entra en el consumo cuantificado.", "cargas_cuantificadas": [], "consumo_kwh_ano": None})
    return {
        "escenario": "V300000",
        "entradas": [datos.logical_name(p) for p in (CENSO_CNC, CENSO_ESPECIAL, CENSO_MANUTENCION)],
        "potencia_acometida": {
            "unidades_vmc": sum(e["unidades_base"] for e in vmc),
            "potencia_kw": sum(e["unidades_base"] * e["potencia_acometida_base_sin_opciones_kw"] for e in vmc),
            "alcance": "Acometida base sin opciones de las VMC; no es demanda ni potencia total de conexión de planta.",
        },
        "potencias_componentes": {
            "husillos_vmc_s1_kw": resumen["suma_potencia_husillo_s1_vmc_kw"],
            "husillos_vmc_s6_kw": resumen["suma_potencia_husillo_s6_vmc_kw"],
            "husillo_max_op20_1_kw": resumen["suma_potencia_husillo_max_torno_kw"],
            "maquinaria_especial_resumen_kw": especial["resumen"],
            "maquinaria_especial_desglose": especial["equipos"],
            "alcance": "Componentes y referencias desglosados, no sumados como acometida ni como demanda.",
        },
        "demanda": {"potencia_kw": None, "nota": "No determinada; la hipótesis de puntos de recarga no es demanda."},
        "hipotesis_recarga": manutencion,
        "grupos": grupos,
        "referencia_publica_no_aplicada": REFERENCIA_NO_APLICADA,
        "total_alcance_cuantificado": {"consumo_kwh_ano": None, "tarifa_eur_kwh": None, "coste_eur_ano": None, "incertidumbre": "Sin cuantificar: no existe base de energía o demanda para las cargas censadas."},
    }


def main():
    resultado = calcular_modelo(*(datos.load(p) for p in (CENSO_CNC, CENSO_ESPECIAL, CENSO_MANUTENCION)))
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(f"Resultado guardado: {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
