"""Construye disposiciones selectivas de la reserva, sin certificar el encaje."""

import argparse
import hashlib
import json
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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


def calcular(config, reserva, inmuebles):
    """Compara disposiciones por escenario y su area con las parcelas conocidas."""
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
        "fase": config["fase"],
        "ambito": config["ambito"],
        "escenario_referencia": config["escenario_referencia"],
        "criterio_referencia": config["criterio_referencia"],
        "fuentes_referencia": config["fuentes_referencia"],
        "hipotesis_disposicion": disposicion,
        "fundamento": config["fundamento"],
        "exclusiones": config["exclusiones"],
        "interpretacion": "Superar la parcela descarta solo esta disposicion. Quedar por debajo no acredita encaje: faltan edificio, retranqueos, resto de zonas y geometria. No se modifican notas ni admisibilidad.",
        "resultados": filas,
    }


def main():
    """Carga las entradas y guarda las disposiciones con su trazabilidad."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.entrada.read_text(encoding="utf-8"))
    reserva_path, inmuebles_path = ROOT / config["reserva"], ROOT / config["inmuebles"]
    reserva = json.loads(reserva_path.read_text(encoding="utf-8"))
    inmuebles = json.loads(inmuebles_path.read_text(encoding="utf-8"))
    resultado = calcular(config, reserva, inmuebles)
    resultado["trazabilidad"] = {
        "sha256_entradas": {
            p.resolve().relative_to(ROOT).as_posix(): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in (args.entrada, reserva_path, inmuebles_path)
        },
        "sha256_codigo": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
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
