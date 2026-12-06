"""Trasladar las prioridades del autor a los indicadores, sin juicios AHP."""

import argparse
import copy
import hashlib
import sys
from decimal import Decimal
from pathlib import Path

import almacen_datos as _datos_sqlite

# Correspondencia analítica del caso; los repartos iguales son hipótesis de método.
DESTINOS = {
    "Demanda local": ("L-01",),
    "Precio Suelo": ("E-01",),
    "Acceso a distribuidores": ("M-01",),
    "Restricciones medioambientales": (),  # A-01/A-07, sin compensación.
    "Integración Logística": ("L-01", "L-02"),
    "Carga impositiva": ("E-01",),
    "Competencia": ("M-01", "P-01"),
    "Meteorología": ("I-02",),
    "Coste de acceso de agua": ("E-01",),
    "Gestión de residuos": ("E-01",),
    "Coste de mano de obra": ("E-01",),
    "Acceso a mano de obra cualificada": ("P-01", "P-02"),
    "Acceso a subvenciones": ("E-01",),
    "Seguridad": ("O-01",),
    "Acceso a instalaciones": ("E-02", "I-01"),
}


def calcular(texto):
    """Conservar cada valoración; repartirla una vez entre sus destinos."""
    recibidas = {}
    for linea in texto.splitlines()[1:]:
        if not linea.strip():
            continue
        nombre, valor = linea.split("\t")
        if nombre == "TOTAL":
            continue
        if nombre in recibidas:
            raise ValueError(f"Prioridad duplicada: {nombre}")
        cantidad = Decimal(valor)
        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError(f"Valoración no positiva o no finita: {nombre}")
        recibidas[nombre] = cantidad
    if recibidas.keys() != DESTINOS.keys():
        raise ValueError("La lista de prioridades no coincide con los quince factores")
    total = sum(recibidas.values())
    acumuladas = {}
    correspondencia = []
    for nombre, destinos in DESTINOS.items():
        valor = recibidas[nombre]
        for destino in destinos:
            acumuladas[destino] = acumuladas.get(destino, Decimal(0)) + (
                valor / len(destinos)
            )
        correspondencia.append(
            {
                "factor": nombre,
                "valoracion": float(valor),
                "peso_original": float(valor / total),
                "destinos": list(destinos),
                "reparto": "igual" if destinos else "admisibilidad A-01/A-07",
            }
        )
    masa = sum(acumuladas.values())
    return {
        "metodo": "ponderacion_directa",
        "correspondencia": correspondencia,
        "suma_valoraciones": float(total),
        "masa_compensable": float(masa / total),
        "masa_admisibilidad": float(1 - masa / total),
        "pesos_indicadores": {
            indicador: float(valor / masa)
            for indicador, valor in sorted(acumuladas.items())
        },
        "hipotesis": [
            "Correspondencia analítica del agente, no nuevos juicios del autor.",
            "Reparto igual cuando un factor alimenta dos indicadores.",
            "Restricciones ambientales se comprueban en admisibilidad; no son ventaja.",
            "Normalización estructural antes de observar notas; no elimina indicadores ND.",
            "Fiscalidad, salarios, agua, residuos y ayudas solo afectan E-01 una vez.",
            "Ayudas no concedidas excluidas de BASE; no reciben una segunda nota.",
        ],
    }


def actualizar_inmuebles(modelo, identificacion):
    """Aplicar identidades contrastadas sin heredar prestaciones de otro activo."""
    model = copy.deepcopy(modelo)
    consulta = identificacion["consulta"]
    for ficha in identificacion["inmuebles"]:
        original = ficha.get("sustituye", ficha["id"])
        filas = [r for r in model["parques"] if r["id"] == original]
        if len(filas) != 1:
            raise ValueError(f"Identidad ausente o duplicada: {original}")
        parque = filas[0]
        if "sustituye" in ficha:
            if any(r["id"] == ficha["id"] for r in model["parques"]):
                raise ValueError("El inmueble de sustitución ya existe")
            parque.update(
                id=ficha["id"],
                espacio_id=ficha["id"],
                nombre=ficha["inmueble"],
                tipo_activo=ficha["tipo_activo"],
                modalidad=ficha["modalidad"],
                region=ficha["region"],
                municipio=ficha["municipio"],
                referencia_fisica=f"{ficha['direccion']}; RC {ficha['referencia_catastral']}",
                fuente=ficha["fuente_lote"],
                consulta=consulta,
                fecha_dato="Catastro consultado " + consulta,
                laguna=ficha["limite"],
            )
            for tabla in ("datos", "costes", "capacidades", "admisibilidad"):
                for fila in model.get(tabla, []):
                    if fila["alternativa"] != original:
                        continue
                    fila.update(
                        alternativa=ficha["id"],
                        condicion="inconcluso",
                        fuente=ficha["fuente_lote"],
                        consulta=consulta,
                        nota="Nuevo inmueble: no se heredan prestaciones del anuncio retirado.",
                    )
                    for campo in (
                        "valor",
                        "inicial",
                        "anual",
                        "encaje_geometrico",
                        "fuente_geometria",
                    ):
                        if campo in fila:
                            fila[campo] = None
                    if "estado" in fila:
                        fila["estado"] = "inconcluso"
        elif ficha.get("referencias_catastrales"):
            parque.update(
                nombre=ficha["inmueble"],
                referencia_fisica="Agrupación de estudio; RC "
                + ", ".join(ficha["referencias_catastrales"]),
                consulta=consulta,
            )
        elif ficha.get("referencia_catastral"):
            parque.update(
                referencia_fisica=f"{ficha['direccion']}; RC {ficha['referencia_catastral']}",
                consulta=consulta,
            )
            if ficha.get("municipio"):
                parque["municipio"] = ficha["municipio"]
        if ficha.get("superficie_catastral_m2") is not None:
            for fila in model.get("capacidades", []):
                if (
                    fila["alternativa"] == ficha["id"]
                    and fila["magnitud"] == "superficie_parcela"
                ):
                    fila.update(
                        valor=ficha["superficie_catastral_m2"],
                        unidad="m2",
                        fuente=ficha["fuente_catastro"],
                        consulta=consulta,
                        condicion="observado",
                        nota="Superficie catastral; no acredita encaje ni disponibilidad.",
                    )
    return model


def main():
    """Guarda los pesos directos y la comparacion solicitada con sus entradas."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--libro", type=Path)
    parser.add_argument("--comparacion", type=Path)
    parser.add_argument("--inmuebles", type=Path)
    args = parser.parse_args()
    if bool(args.libro) != bool(args.comparacion):
        parser.error("--libro y --comparacion deben indicarse juntos")
    if args.inmuebles and not args.libro:
        parser.error("--inmuebles requiere --libro y --comparacion")
    result = calcular(_datos_sqlite.read_text(args.entrada, encoding="utf-8-sig"))
    result["fuente"] = args.entrada.as_posix()
    result["sha256_fuente"] = hashlib.sha256(
        _datos_sqlite.read_bytes(args.entrada)
    ).hexdigest()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        args.salida,
        result,
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
        encoding="utf-8",
        suffix="\n",
    )
    if args.libro:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
        from emplazamiento_ahp import evaluate, json_default, read_book

        model = read_book(args.libro)
        if args.inmuebles:
            model = actualizar_inmuebles(model, _datos_sqlite.load(args.inmuebles))
        model["ponderacion_directa"] = result
        evaluation = evaluate(model)
        evaluation["entrada_libro"] = {
            "ruta": args.libro.as_posix(),
            "sha256": hashlib.sha256(_datos_sqlite.read_bytes(args.libro)).hexdigest(),
        }
        if args.inmuebles:
            evaluation["identificacion_inmuebles"] = {
                "ruta": args.inmuebles.as_posix(),
                "sha256": hashlib.sha256(
                    _datos_sqlite.read_bytes(args.inmuebles)
                ).hexdigest(),
            }
        args.comparacion.parent.mkdir(parents=True, exist_ok=True)
        _datos_sqlite.save(
            args.comparacion,
            evaluation,
            ensure_ascii=False,
            indent=2,
            default=json_default,
            allow_nan=False,
            encoding="utf-8",
            suffix="\n",
        )


if __name__ == "__main__":
    main()
