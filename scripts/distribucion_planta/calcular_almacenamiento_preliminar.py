"""Construye disposiciones selectivas de la reserva, sin certificar el encaje."""

import argparse
import hashlib
from math import ceil
from pathlib import Path

import almacen_datos as _datos_sqlite
from fuentes_externas import ruta_fuente

ROOT = Path(__file__).resolve().parents[2]


def disponer(bastidores_por_familia, familias, niveles, pasillo, config):
    """Separa familias en pares de filas y cuenta una vez cada pasillo compartido."""
    if bastidores_por_familia < 0 or familias < 1 or niveles < 1 or pasillo <= 0:
        raise ValueError("Cantidades o geometria invalidas")
    if not bastidores_por_familia:
        return {"superficie_m2": 0, "lados_m": [0, 0], "capacidad_bastidores": 0}
    frente = config["frente_bastidor_m"] + config["holgura_por_posicion_m"]
    fondo = config["fondo_bastidor_m"] + config["holgura_por_posicion_m"]
    candidatos = []
    for columnas in range(1, config["columnas_maximas_exploradas"] + 1):
        pares_por_familia = ceil(bastidores_por_familia / (2 * columnas * niveles))
        pares = familias * pares_por_familia
        largo = columnas * frente + 2 * pasillo
        ancho = 2 * pares * fondo + (pares + 1) * pasillo
        if max(largo, ancho) / min(largo, ancho) > config["relacion_maxima_lados"]:
            continue
        candidatos.append(
            {
                "superficie_m2": round(largo * ancho, 3),
                "lados_m": [round(largo, 3), round(ancho, 3)],
                "posiciones_por_fila": columnas,
                "pares_filas_por_familia": pares_por_familia,
                "pasillos_longitudinales": pares + 1,
                "pasillos_transversales": 2,
                "capacidad_bastidores": 2 * pares * columnas * niveles,
            }
        )
    if not candidatos:
        raise ValueError("No hay disposicion dentro del intervalo explorado")
    return min(candidatos, key=lambda fila: fila["superficie_m2"])


def calcular_politica_entrada(config, reserva, cadencia):
    """Distribuye la unidad de carga autorizada, sin inferir rendimiento material."""
    dias = [
        r["dias_apertura_nominal"]
        for r in cadencia["cadencias"]
        if r["escenario_calendario"] == "BASE"
    ]
    if not dias or min(dias) <= 0:
        raise ValueError("Se requiere calendario productivo positivo para la cobertura")
    filas = []
    base = (
        config["disposicion"]["frente_bastidor_m"]
        * config["disposicion"]["fondo_bastidor_m"]
    )
    for escenario in reserva["escenarios"]:
        volumen = escenario["demanda_anual_por_familia"]
        for cobertura in config["politica_entrada_y_retornables"][
            "coberturas_jornadas"
        ]:
            if (
                isinstance(cobertura, bool)
                or not isinstance(cobertura, int)
                or cobertura <= 0
            ):
                raise ValueError("La cobertura debe ser un número entero positivo")
            bastidores = ceil(
                volumen
                / escenario["jornadas_entrega"]
                * cobertura
                / config["politica_entrada_y_retornables"]["piezas_por_bastidor_final"]
            )
            preformas = ceil(volumen / min(dias) * cobertura)
            cargas_preformas = ceil(
                preformas
                / config["politica_entrada_y_retornables"][
                    "piezas_por_bastidor_preformas"
                ]
            )
            corrientes = [
                {"id": "preformas_culata", "bastidores": cargas_preformas},
                {"id": "preformas_ciguenal", "bastidores": cargas_preformas},
                {"id": "vacios_culata", "bastidores": bastidores},
                {"id": "vacios_ciguenal", "bastidores": bastidores},
            ]
            total = sum(r["bastidores"] for r in corrientes)
            disposiciones = []
            for niveles in config["politica_entrada_y_retornables"][
                "niveles_sensibilidad"
            ]:
                entrada = disponer(
                    cargas_preformas, 2, niveles, 4.2, config["disposicion"]
                )
                vacios = disponer(bastidores, 2, niveles, 4.2, config["disposicion"])
                compartida = disponer(total, 1, niveles, 4.2, config["disposicion"])
                disposiciones.append(
                    {
                        "niveles_incluido_suelo": niveles,
                        "pasillo_m": 4.2,
                        "preformas_bloque_separado": entrada,
                        "vacios_bloque_separado": vacios,
                        "suma_bloques_separados_m2": round(
                            entrada["superficie_m2"] + vacios["superficie_m2"], 2
                        ),
                        "bloque_con_pasillos_compartidos": compartida,
                        "corrientes_segregadas_por_posicion": corrientes,
                        "limite_segregacion": "Cada corriente tiene posiciones exclusivas identificadas; se comparten pasillos y estructura. No se mezcla con producto terminado ni se ocupa una misma posición dos veces. Requiere definir recepción, inspección y limpieza fuera de estas posiciones.",
                        "supera_reserva_conceptual_SUP_01_07_950_m2": compartida[
                            "superficie_m2"
                        ]
                        > 950,
                    }
                )
            filas.append(
                {
                    "entregas": escenario["escenario"],
                    "cobertura_jornadas": cobertura,
                    "jornadas_productivas_referencia": min(dias),
                    "preformas_equivalentes_a_salida_buena_por_familia": preformas,
                    "preformas_bastidores_por_familia": cargas_preformas,
                    "preformas_huella_sin_niveles_ni_pasillos_m2": round(
                        2 * cargas_preformas * base, 2
                    ),
                    "preformas_superficie_m2": next(
                        r["preformas_bloque_separado"]["superficie_m2"]
                        for r in disposiciones
                        if r["niveles_incluido_suelo"]
                        == config["politica_entrada_y_retornables"][
                            "niveles_referencia_preformas_y_vacios"
                        ]
                    ),
                    "vacios_bastidores_por_familia": bastidores,
                    "vacios_bastidores_ambas_familias": 2 * bastidores,
                    "vacios_huella_sin_apilar_ni_pasillos_m2": round(
                        2 * bastidores * base, 2
                    ),
                    "disposiciones_entrada_y_vacios": disposiciones,
                    "suficiencia_reserva_SUP_01_07": "revisar_con_disposicion_y_operacion; no conserva automaticamente los 950 m²",
                }
            )
    return {**config["politica_entrada_y_retornables"], "sensibilidades": filas}


def calcular_evidencia_operacion(evidencia, pasillos):
    """Deriva el Ast desde la ficha y conserva como ND lo no acreditado."""
    carga = evidencia["carga_y_geometria"]
    ast = carga["ast"]
    if ast["ancho_carga_transversal_mm"] > 2 * ast["distancia_pivote_b13_mm"]:
        raise ValueError("La fórmula Ast registrada no cubre esta geometría de carga")
    ast_mm = sum(
        ast[campo]
        for campo in (
            "radio_giro_Wa_mm",
            "distancia_eje_motriz_hasta_horquilla_x_mm",
            "longitud_carga_l6_mm",
            "holgura_a_mm",
        )
    )
    centro_nominal = carga["centro_carga_nominal_fabricante_mm"]
    centro_carga = carga["centro_carga_hipotesis_mm"]
    return {
        "fuente": evidencia["fuente"],
        "carga_y_geometria": {
            **carga,
            "diferencia_centro_carga_hipotesis_vs_nominal_mm": centro_carga
            - centro_nominal,
            "centro_carga_difiere_del_nominal": centro_carga != centro_nominal,
            "ast": {
                **ast,
                "valor_derivado_mm": ast_mm,
                "holgura_geometrica_por_pasillo_mm": {
                    str(round(pasillo * 1000)): round(pasillo * 1000 - ast_mm)
                    for pasillo in pasillos
                },
            },
        },
        "condiciones_de_suministro_y_estanteria": evidencia[
            "condiciones_de_suministro_y_estanteria"
        ],
    }


def calcular(config, reserva, inmuebles, cadencia=None):
    """Compara disposiciones por escenario y su area con las parcelas conocidas."""
    if cadencia is None:
        cadencia = _datos_sqlite.load(ROOT / config["cadencia"])
    disposicion = config["disposicion"]
    filas = []
    for escenario in reserva["escenarios"]:
        bloques = [("reserva_sola", escenario["reserva_cierre"])]
        bloques.extend(
            (
                f"reserva_mas_{p['reposiciones_diarias_perdidas']}_reposiciones",
                p["reserva_mas_proteccion_si_coinciden"],
            )
            for p in escenario["proteccion_reposicion"]
        )
        for nombre, bloque in bloques:
            for niveles in disposicion["niveles_incluido_suelo"]:
                for pasillo in disposicion["pasillos_m"]:
                    plano = disponer(
                        bloque["bastidores_por_familia"],
                        2,
                        niveles,
                        pasillo,
                        disposicion,
                    )
                    cribado = []
                    for inmueble in inmuebles["inmuebles"]:
                        parcela = inmueble.get("superficie_catastral_m2")
                        if parcela is not None:
                            cribado.append(
                                {
                                    "id": inmueble["id"],
                                    "parcela_catastral_m2": parcela,
                                    "almacen_mayor_que_parcela": plano["superficie_m2"]
                                    > parcela,
                                    "diferencia_parcela_menos_almacen_m2": round(
                                        parcela - plano["superficie_m2"], 3
                                    ),
                                }
                            )
                    filas.append(
                        {
                            "entregas": escenario["escenario"],
                            "bloque": nombre,
                            "bastidores_por_familia": bloque["bastidores_por_familia"],
                            "familias": 2,
                            "niveles_incluido_suelo": niveles,
                            "pasillo_m": pasillo,
                            **plano,
                            "cribado_area_bruta": cribado,
                        }
                    )
    return {
        "escenario_produccion": reserva["escenario_produccion"],
        "fase": config["fase"],
        "ambito": config["ambito"],
        "escenario_referencia": config["escenario_referencia"],
        "criterio_referencia": config["criterio_referencia"],
        "fuentes_referencia": config["fuentes_referencia"],
        "hipotesis_disposicion": disposicion,
        "fundamento": config["fundamento"],
        "evidencia_operacion": calcular_evidencia_operacion(
            config["evidencia_operacion"], disposicion["pasillos_m"]
        ),
        "contabilidad_stocks": config["contabilidad_stocks"],
        "politica_entrada_y_retornables": calcular_politica_entrada(
            config, reserva, cadencia
        ),
        "exclusiones": config["exclusiones"],
        "interpretacion": "Superar la parcela descarta solo esta disposicion. Quedar por debajo no acredita encaje: faltan edificio, retranqueos, resto de zonas y geometria. No se modifican notas ni admisibilidad.",
        "resultados": filas,
    }


def main():
    """Carga las entradas y guarda las disposiciones de almacenamiento."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    config = _datos_sqlite.load(args.entrada)
    reserva_path, inmuebles_path = ROOT / config["reserva"], ROOT / config["inmuebles"]
    cadencia_path = ROOT / config["cadencia"]
    reserva = _datos_sqlite.load(reserva_path)
    inmuebles = _datos_sqlite.load(inmuebles_path)
    resultado = calcular(
        config,
        reserva,
        inmuebles,
        _datos_sqlite.load(cadencia_path),
    )
    resultado["trazabilidad"] = {
        "sha256_entradas": {
            p.as_posix().removeprefix(f"{ROOT.as_posix()}/"): hashlib.sha256(
                _datos_sqlite.read_bytes(ruta_fuente(p))
            ).hexdigest()
            for p in (
                args.entrada,
                reserva_path,
                inmuebles_path,
                cadencia_path,
                Path(config["evidencia_operacion"]["fuente"]["archivo_local"]),
            )
        },
        "sha256_codigo": hashlib.sha256(
            _datos_sqlite.read_bytes(Path(__file__))
        ).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        args.salida,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    for fila in resultado["resultados"]:
        if (
            fila["entregas"] == "ENTREGAS_CONTINUADAS"
            and fila["bloque"] == "reserva_sola"
        ):
            print(
                f"{fila['niveles_incluido_suelo']} niveles; pasillo {fila['pasillo_m']} m: {fila['superficie_m2']} m2, lados {fila['lados_m']} m"
            )


if __name__ == "__main__":
    main()
