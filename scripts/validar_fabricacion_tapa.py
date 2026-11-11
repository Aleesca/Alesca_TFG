"""Comprobaciones digitales y límites pendientes de la ruta de tapa."""

import math
from pathlib import Path

import almacen_datos as datos
from calcular_almacenamiento_preliminar import disponer

ROOT = Path(__file__).resolve().parents[1]


def calcular():
    balance = datos.load(ROOT / "data/fabricacion/resultados/balance-tapa.json")
    config = datos.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    almacen = datos.load(
        ROOT / "data/emplazamiento/resultados/almacenamiento-preliminar.json"
    )
    entrada = next(
        f
        for f in almacen["politica_entrada_y_retornables"]["sensibilidades"]
        if f["entregas"] == "ENTREGAS_CONTINUADAS" and f["cobertura_jornadas"] == 2
    )
    ampliacion = balance["ampliacion_almacenamiento_V300000"]
    calidad = balance["sensibilidad_salida_buena"]
    dias = entrada["jornadas_productivas_referencia"]
    preformas = math.ceil(300000 / dias * 2 / calidad)
    bastidores_preformas = math.ceil(preformas / 12)
    # Sensibilidad conservadora; el ciclo real de retorno de vacíos no está medido.
    vacios = math.ceil(ampliacion["vacios_bastidores_tapa"] / calidad)
    corrientes_anteriores = 2 * (
        entrada["preformas_bastidores_por_familia"]
        + entrada["vacios_bastidores_por_familia"]
    )
    demanda = corrientes_anteriores + bastidores_preformas + vacios
    nuevo = disponer(demanda, 1, 2, 4.2, config["disposicion"])
    capacidad_anterior = ampliacion["entrada_y_vacios_tres_familias"][
        "capacidad_bastidores"
    ]
    modelo = "data/cad/herramientas/tapa-mandrinado.stp"
    return {
        "estado": "validacion_digital_parcial_no_liberacion_del_proceso",
        "fuentes_sha256": {
            p: datos.digest(ROOT / p)
            for p in (
                modelo,
                "data/cad/herramientas/tapa-planeado.stp",
                "scripts/fusion_validar_fresa_tapa.py",
                "scripts/validar_fabricacion_tapa.py",
                "data/fabricacion/resultados/balance-tapa.json",
                "data/emplazamiento/resultados/almacenamiento-preliminar.json",
            )
        },
        "cabezal_C3": {
            "modelo": modelo,
            "procedencia": "CoroPlus Tool Library, ensamblaje Tapa culata mandrinado 2026-11-08; exportación GTC detallada, entrada product_3d_models_detailed/Tapa culata mandrinado 2026-11-08.stp",
            "url": "https://toollibrary.sandvik.coromant.com/#/assemblies-builder/building?assemblyId=fa8324fd-8fa2-4ec0-89ff-5074a84ca717",
            "medicion_fusion": {
                "caja_cabezal_mm": [[-16, -16, -36], [16, 16, 19]],
                "punta_plaquita_z_mm": -66.99989993811306,
                "radio_maximo_vertices_cabezal_mm": 16,
                "poses_muestreadas": 63,
                "volumen_interseccion_maximo_cm3": 0,
                "metodo": "TemporaryBRepManager, copias transitorias del cabezal en contexto del ensamblaje. Giro X=180°, punta en z80.141/86.391/92.641 de cada uno de los siete ejes. Desplazamiento conservador del cabezal 1 mm hacia cada zapata JA; intersección con cilindros Ø12x20, JA2 revisado. No se modifica el documento.",
            },
            "resultado": "Sin intersección en las posiciones examinadas del primer montaje CXS-06-06 ajustado a Ø8.",
            "no_cubre": [
                "barrido continuo y rotación completa del conjunto",
                "barra CXS-06-08 y sus dos reglajes",
                "cuerpos completos de apriete, husillo y apoyos laterales",
                "portafresa y barrido continuo del planeado",
                "fuerzas de corte y elasticidad",
            ],
        },
        "fresa_R245": {
            "modelo": "data/cad/herramientas/tapa-planeado.stp",
            "procedencia": "CoroPlus Tool Library, ensamblaje Tapa culata estudio 2026-11-08, paquete GTC detallado",
            "url": "https://toollibrary.sandvik.coromant.com/#/assemblies-builder/building?assemblyId=436d6a16-3877-4797-803f-f397b254e29b",
            "cuerpo": "R245-160Q40-12H",
            "plaquitas": "16 R245-12 T3 E-AL H10",
            "radio_maximo_vertices_cuerpo_mm": 85.50000000000058,
            "radio_maximo_vertices_plaquitas_mm": 86.44430691294575,
            "R90": {
                "poses": 12,
                "poses_con_interseccion": 12,
                "volumen_maximo_cm3": 0.07231268694174468,
            },
            "R100": {"poses": 12, "poses_con_interseccion": 0, "volumen_maximo_cm3": 0},
            "metodo": "Fusion TemporaryBRepManager. Los 17 cuerpos en contexto de ensamblaje, giro X=180°, vértice axial más adelantado z=-65.6549715523898 colocado en z82.141. Centro de fresa alrededor de JI1 cada30°; zapata cilíndrica Ø12x20 en contacto con preforma z80.6411791497615. Intersecciones temporales, sin alterar modelo.",
            "resultado": "R90 invalidado para la colocación examinada; trayectoria de estudio revisada a R100 y ciclo recalculado.",
            "limite": "No simula rotación continua, husillo o portafresa ni valida el datum NC de corte; radio máximo de vértices no es certificado de envolvente de giro. El montaje exportado no incluye portafresa.",
        },
        "entrada_y_vacios_con_rechazo_hipotetico": {
            "volumen_bueno": 300000,
            "dias_apertura": dias,
            "cobertura_jornadas": 2,
            "salida_buena": calidad,
            "preformas_tapa": preformas,
            "bastidores_preformas_tapa": bastidores_preformas,
            "bastidores_vacios_tapa_sensibilidad": vacios,
            "demanda_total_bastidores": demanda,
            "capacidad_disposicion_anterior": capacidad_anterior,
            "deficit_posiciones": max(0, demanda - capacidad_anterior),
            "disposicion_recalculada": nuevo,
            "incremento_sobre_disposicion_tres_familias_sin_rechazo_m2": nuevo[
                "superficie_m2"
            ]
            - ampliacion["entrada_y_vacios_tres_familias"]["superficie_m2"],
            "limite": "Sensibilidad de tapa sobre las cuatro corrientes anteriores conservadas. No valida rechazo real de fundición, rendimientos de otras familias, retorno o tara del bastidor. No cambia silenciosamente el caso de piezas buenas equivalentes.",
        },
        "aceptacion": {
            "estado": "no_validable_sin_requisitos_de_producto_y_ensayos",
            "pendientes": [
                "tolerancias de diámetros, posición, junta y rugosidad",
                "límites de arista y de contaminación",
                "extracción eficaz, química compatible, drenaje y secado",
                "cronometraje de trabajo manual y controles",
            ],
            "norma_consultada": "Ficha AENORmas UNE-EN ISO 13715:2019, vigente, indicación y dimensionamiento de bordes de forma indefinida; no se ha leído el texto completo ni derivado un límite de arista para esta tapa.",
            "url_ficha": "https://plataforma-aenormas-aenor-com.unileon.idm.oclc.org/standard/UNE/N0062751",
        },
        "implantacion": {
            "estado": "presupuesto_no_equivalente_a_encaje_validado",
            "pendientes": [
                "modelo de máquina y útil completo",
                "plano de implantación ampliado",
                "tara, estructura y altura de retornable y estantería",
                "capacidad conjunta de servicios y laboratorio",
            ],
        },
    }


def main():
    resultado = calcular()
    datos.save(
        ROOT / "data/fabricacion/resultados/validacion-tapa.json",
        resultado,
        ensure_ascii=False,
        indent=2,
    )
    print(resultado["cabezal_C3"]["resultado"])
    print(resultado["entrada_y_vacios_con_rechazo_hipotetico"])


if __name__ == "__main__":
    main()
