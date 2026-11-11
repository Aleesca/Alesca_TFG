"""Comprobaciones digitales y límites pendientes de la ruta de tapa."""

import math
from pathlib import Path

import almacen_datos as datos
from calcular_almacenamiento_preliminar import disponer

ROOT = Path(__file__).resolve().parents[1]


def dimensionar_corrientes(rendimientos, dias_productivos, dias_entrega, disposicion):
    """Vacíos del flujo de terminado; no aplicarles rechazo interno de preformas."""
    corrientes = []
    for familia, rendimiento in rendimientos.items():
        if not 0 < rendimiento <= 1:
            raise ValueError("El rendimiento debe estar entre cero y uno")
        preformas = math.ceil(300000 / dias_productivos * 2 / rendimiento)
        corrientes.extend(
            [
                {"id": f"preformas_{familia}", "bastidores": math.ceil(preformas / 12)},
                {
                    "id": f"vacios_terminado_{familia}",
                    "bastidores": math.ceil(300000 / dias_entrega * 2 / 12),
                },
            ]
        )
    demanda = sum(c["bastidores"] for c in corrientes)
    columnas = sum(math.ceil(c["bastidores"] / 2) for c in corrientes)
    return {
        "rendimientos_hipotesis": rendimientos,
        "corrientes": corrientes,
        "demanda_posiciones": demanda,
        "por_posicion_exclusiva": disponer(demanda, 1, 2, 4.2, disposicion),
        "posiciones_requeridas_si_columna_exclusiva": 2 * columnas,
        "por_columna_exclusiva_sensibilidad": disponer(
            2 * columnas, 1, 2, 4.2, disposicion
        ),
    }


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
    dias = entrada["jornadas_productivas_referencia"]
    reserva = datos.load(ROOT / config["reserva"])
    dias_entrega = next(
        e["jornadas_entrega"]
        for e in reserva["escenarios"]
        if e["escenario"] == "ENTREGAS_CONTINUADAS"
    )
    investigacion = datos.load(
        ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
    )
    eta_plan = (
        300000
        / investigacion["modelo_estadistico"]["entradas_planificadas_por_familia"]
    )
    rendimientos = dict.fromkeys(investigacion["rendimiento_adoptado"], eta_plan)
    escenarios_stock = {
        "hipotesis_adoptada": dimensionar_corrientes(
            rendimientos, dias, dias_entrega, config["disposicion"]
        )
    }
    stock = escenarios_stock["hipotesis_adoptada"]
    stock["rendimientos_equivalentes_de_planificacion"] = stock.pop(
        "rendimientos_hipotesis"
    )
    stock["calidad_estimada_por_familia"] = investigacion["rendimiento_adoptado"]
    stock["entradas_anuales_por_familia_con_reserva"] = investigacion[
        "modelo_estadistico"
    ]["entradas_planificadas_por_familia"]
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
                "data/fabricacion/fuentes/rendimiento-produccion.json",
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
            "resultado": "Sin intersección en las muestras registradas del cabezal desplazado 1 mm hacia cada zapata. El STEP contiene CXS-06-06 aproximadamente a Ø6; este desplazamiento conservador no constituye un reglaje real a Ø8.",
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
            "revision_datum_axial": "Referencia aproximada anterior incorrecta: el frente preciso del STEP está en z=-63.57109373048873 y el CRP en z=-63.00506062604 mm. Las intersecciones anteriores no prueban una pose de mecanizado de la junta. Repetir en Fusion con datum corregido antes de validar la pasada axial.",
            "limite": "No simula rotación continua, husillo o portafresa ni valida el datum NC de corte; radio máximo de vértices no es certificado de envolvente de giro. El montaje exportado no incluye portafresa.",
        },
        "entrada_y_vacios_con_rechazo_hipotetico": {
            "volumen_bueno": 300000,
            "dias_apertura": dias,
            "dias_entrega": dias_entrega,
            "cobertura_jornadas": 2,
            "rol_vacios": "Retornables del flujo de producto terminado, conforme a calcular_politica_entrada: piezas_por_bastidor_final y jornadas_entrega. No escalan por rechazo interno. El retorno real permanece por validar.",
            "capacidad_disposicion_anterior": capacidad_anterior,
            "escenarios": escenarios_stock,
            "estado": "hipotesis_diseno_aplicada_a_tres_familias",
            "limite": "Entradas del modelo binomial extrapolado, con reserva estadística. La calidad estimada y el cociente equivalente de planificación son magnitudes distintas. No valida tara, retorno ni implantación.",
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
    print(resultado["entrada_y_vacios_con_rechazo_hipotetico"]["estado"])


if __name__ == "__main__":
    main()
