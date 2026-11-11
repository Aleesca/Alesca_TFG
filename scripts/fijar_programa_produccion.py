"""Programa vigente: 300000 piezas buenas por familia; rendimiento sin adoptar."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]


def main():
    calendario = ROOT / "data/emplazamiento/calendario-2025.json"
    valor = datos.load(calendario)
    valor["volumenes_por_familia"] = [300000]
    valor["volumen_referencia_por_familia"] = 300000
    valor["decision_demanda"] = (
        "Usuario: única demanda vigente de 300000 piezas buenas/año de culata, tapa de culata y cigüeñal. Se retiran los escenarios 240000 y 360000; eran demandas de salida, no entradas por rechazo."
    )
    datos.save(calendario, valor, ensure_ascii=False, indent=2)
    escenarios = ROOT / "data/emplazamiento/escenarios-produccion.json"
    valor = datos.load(escenarios)
    valor["escenarios"] = [
        e for e in valor["escenarios"] if e["piezas_anuales_por_familia"] == 300000
    ]
    assert len(valor["escenarios"]) == 1
    valor["escenarios"][0]["estado"] = "demanda_unica_requerida"
    valor["estado"] = "programa_300000_por_familia_rendimiento_pendiente"
    datos.save(escenarios, valor, ensure_ascii=False, indent=2)
    operaciones = ROOT / "data/fabricacion/operaciones-estudio.json"
    valor = datos.load(operaciones)
    valor["dimensionamiento_culata"]["sensibilidad_salida_buena"] = None
    valor["dimensionamiento_culata"]["estado_rendimiento"] = (
        "Pendiente de evidencia; 0.98 anterior retirado como valor adoptable."
    )
    datos.save(operaciones, valor, ensure_ascii=False, indent=2)
    datos.save(
        ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json",
        {
            "estado": "evidencia_insuficiente_para_media_transferible",
            "definicion_requerida": "Piezas buenas liberadas / preformas admitidas a la ruta interna; separar rechazo de proveedor, retrabajo, FPY, disponibilidad y OEE.",
            "demanda_buena_anual_por_familia": 300000,
            "rendimiento_adoptado": {"culata": None, "tapa": None, "ciguenal": None},
            "media_adoptada": None,
            "observaciones_contrastadas": [
                {
                    "url": "https://jurnal.um-palembang.ac.id/integrasi/article/view/7816",
                    "publicacion": "Integrasi, vol9 n1, 2024",
                    "proceso": "LPDC culata tipo X",
                    "metrica": "Rechazo por un defecto misrun: 0.98% antes y0.64% después de intervención",
                    "limite": "No es rechazo total ni rendimiento interno de mecanizado; no se usa para dimensionar.",
                },
                {
                    "url": "https://link.springer.com/article/10.1007/s40962-025-01702-8",
                    "publicacion": "22 julio2025, International Journal of Metalcasting",
                    "proceso": "HPDC AlSi9Cu3(Fe), colada y procesos posteriores",
                    "metrica": "Scrap medio11.2% de la cadena; dataset124128 filas con116664 OK y7464 scrap",
                    "limite": "Frontera incluye fundición y datos seleccionados por controles de colada. No se transfiere a preforma admitida a la ruta del TFG ni se promedia con un defecto LPDC.",
                },
            ],
            "consecuencia": "No hay una media industrial comparable demostrada para las tres rutas. Mantener dotación con rechazo e inventario de entradas pendientes; un cálculo nominal es solo límite inferior y no adopta rendimiento1.",
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    main()
