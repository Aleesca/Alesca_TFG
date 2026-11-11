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
                {
                    "url": "https://www.renishaw.com/resourcecentre/download/case-brief-motorcycle-cylinder-head-machining-reduce-scrap-and-increase-machine-productivity--81070?userLanguage=en",
                    "publicacion": "Renishaw H-2000-3804-01-B, septiembre 2015, pp. 2 y 4",
                    "proceso": "Mecanizado de culatas de motocicleta de aluminio",
                    "metrica": "1.26% y 0.42% de scrap asociado a rotura de herramienta en el ejemplo antes/después",
                    "limite": "El original basa los resultados típicos en una rotura/semana/máquina, 42 semanas y tres piezas perdidas sin detección. Es un cálculo ilustrativo de una causa, no una muestra del rendimiento total ni una media industrial observada.",
                },
                {
                    "url": "https://www.wcse.org/WCSE%202022%20Spring/115.pdf",
                    "doi": "10.18178/wcse.2022.04.115",
                    "publicacion": "Sirisopha y Srithorn, WCSE 2022, pp. 988–996",
                    "proceso": "Línea tailandesa de mecanizado; contexto de componentes de compresor de aire acondicionado, no acredita cigüeñal de motor 42CrMo4",
                    "metrica": "Media mensual de defectos 3500 ppm enero–junio 2021; 930 ppm julio–diciembre después de mejoras",
                    "denominador_definido": "PPM = cantidad de defectos / cantidad producida × 1000000, p. 989",
                    "limite": "La fórmula y los periodos sí están definidos, aunque el informe delegado los omitió. No acredita buenas finales/preformas admitidas ni separa retrabajo; no se transfiere como rendimiento de la ruta del TFG ni se promedian los dos periodos de intervención.",
                },
            ],
            "consecuencia": "No hay una media industrial comparable demostrada para las tres rutas. Mantener dotación con rechazo e inventario de entradas pendientes; un cálculo nominal es solo límite inferior y no adopta rendimiento1.",
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    main()
