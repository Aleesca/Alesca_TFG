"""Comprobaciones digitales y límites pendientes de la ruta de tapa."""

import math
from pathlib import Path

import almacen_datos as datos
from calcular_almacenamiento_preliminar import disponer

ROOT = Path(__file__).resolve().parents[2]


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
    """Consolida la validación digital parcial de herramientas, stock, mecánica y cobertura de la tapa."""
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
    fusion_script = "scripts/fusion_validar_fresa_tapa.py"
    fusion_sha256_historico = (
        "cef4b653a8897dc68e30f092920d2e824f808928e0cd8436e962d8bdf9493fab"
    )
    fusion_presente = datos.exists(ROOT / fusion_script)
    fuentes_sha256 = {
        p: datos.digest(ROOT / p)
        for p in (
            modelo,
            "data/cad/herramientas/tapa-planeado.stp",
            "scripts/fabricacion/validar_fabricacion_tapa.py",
            "data/fabricacion/resultados/balance-tapa.json",
            "data/fabricacion/resultados/mecanica-tapa.json",
            "data/definicion-piezas/resultados/cobertura-caras-tapa.json",
            "data/fabricacion/fuentes/rendimiento-produccion.json",
            "data/emplazamiento/resultados/almacenamiento-preliminar.json",
        )
    }
    fuentes_sha256[fusion_script] = (
        datos.digest(ROOT / fusion_script)
        if fusion_presente
        else fusion_sha256_historico
    )
    mecanica = datos.load(ROOT / "data/fabricacion/resultados/mecanica-tapa.json")
    cobertura = datos.load(
        ROOT / "data/definicion-piezas/resultados/cobertura-caras-tapa.json"
    )
    return {
        "estado": "validacion_digital_parcial_no_liberacion_del_proceso",
        "fuentes_sha256": fuentes_sha256,
        **(
            {}
            if fusion_presente
            else {
                "codigo_fusion_historico": {
                    "archivo": fusion_script,
                    "sha256": fusion_sha256_historico,
                    "limite": "Código retirado; huella histórica no comprobada en esta ejecución.",
                }
            }
        ),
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
            "revision_datum_axial": "Pose reproducible en Fusion (giro X=180°): el vértice axial más adelantado de corte de plaquitas (cota nativa z = −65,654972 mm) se coloca en el plano de corte z = 82,141 mm. Con esa pose, el frente del cuerpo (cota nativa z = −63,571094 mm) queda en z = 80,057 mm, es decir, 0,584 mm por fuera de la preforma (z = 80,641179 mm, hacia el husillo), sin contacto incidental del cuerpo. El CRP nativo z = −63,005061 mm queda en z = 79,491 mm. La exclusión radial R100 deja 7,556 mm de holgura libre calculada frente a puntas de plaquita (radio 86,444 mm) y zapata JI1 (Ø12 en z80,641 mm), superando el margen de 4 mm adoptado. Rotación continua, husillo y portafresa se reservan a CAM/taller.",
            "limite": "No simula rotación continua, husillo o portafresa ni valida el datum NC de corte; radio máximo de vértices no es certificado de envolvente de giro. El montaje exportado no incluye portafresa.",
        },
        "mecanica_y_cobertura_resumen": {
            "total_caras_cubiertas": cobertura["total_caras"],
            "cobertura_2d_junta_pct": cobertura["cobertura_malla_1mm"][
                "cobertura_total_con_JI2_pct"
            ],
            "flecha_base_max_um": max(
                c["sin_contrapunto_Imin_um"]
                for c in mecanica["flexion_y_rediseno_estabilizado"]["flexion_occt"][
                    "casos"
                ]
            ),
            "flecha_rediseno_estabilizado_max_um": max(
                c["con_contrapunto_flecha_max_vano_var_um"]
                for c in mecanica["flexion_y_rediseno_estabilizado"]["flexion_occt"][
                    "casos"
                ]
            ),
            "SF_friccion_Z": [
                mecanica["equilibrio_base_auditado"]["friccion_coulomb"][
                    "SF_friccion_Z_mu_015"
                ],
                mecanica["equilibrio_base_auditado"]["friccion_coulomb"][
                    "SF_friccion_Z_mu_025"
                ],
            ],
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
            "estado": "requisitos_adoptados_ensayos_fisicos_reservados_a_taller",
            "criterios_adoptados": [
                "siete taladros pasantes Ø10 H11 (+0,090/0,000 mm según UNE-EN ISO 286-2, tramo >6..10 mm), localización diametral Ø0,20 mm respecto a A|B|C (ISO 1101 / 5459)",
                "plano de junta con planitud global <= 0,05 mm y cota de mecanizado N·x = 82,141 mm (+/-0,10 mm)",
                "rugosidad de junta Ra <= 1,6 µm y de taladros Ra <= 3,2 µm (ISO 21920)",
                "matado de aristas [-0,20; 0,0] mm sin rebaba cortante ni penetración destructiva de junta (UNE-EN ISO 13715:2019)",
                "residuo gravimétrico extraíble <= 3,0 mg/tapa, partículas metálicas < 100 µm y no metálicas < 200 µm (ISO 16232)",
            ],
            "controles_e_instrumentos": [
                "100% en línea: calibres pasa/no pasa para taladros Ø10 H11, comparador en mármol para planitud, rugosímetro en junta, inspección visual de aristas y limpieza visible",
                "auditoría de metrología CMM cada 20 piezas para posición y planitud (300 s/muestra = 15 s/pieza equiv; 1.264,4 h/año)",
                "auditoría gravimétrica ISO 16232 cada 300 piezas para residuo particulado (900 s/muestra = 3 s/pieza equiv; 252,9 h/año)",
                "cuarentena y retención segregada de no conformes en TAP-04, sin ruta de reparación aprobada",
            ],
            "pendientes_cualificacion_industrial": [
                "ensayos de corte en taller para verificar desgaste y ausencia de filo de aportación con plaquita 1125 en aluminio AC-46000",
                "comprobación de rigidez, fricción real y contrapuntos F139/F140 bajo fuerzas dinámicas de corte",
                "validación empírica de extracción gravimétrica y penetración de chorros/secado en NOYEN Compact 800",
                "cronometraje en planta de las intervenciones manuales y reglajes",
            ],
            "normas_consultadas": [
                "UNE-EN ISO 286-2 (tolerancias ISO H11 tramo >6..10 mm: +0,090/0,000 mm)",
                "UNE-EN ISO 8062-3:2023 (N0072273: DCTG 9, GCTG 3, RMAG D y §7.2 Nota 4)",
                "UNE-EN ISO 1101:2017 y UNE-EN ISO 5459:2024 (tolerancias geométricas y referencias)",
                "UNE-EN ISO 13715:2019 (aristas y bordes de forma no definida)",
                "UNE-EN ISO 21920-1/-2/-3:2023 (textura superficial y rugosidad)",
                "ISO 16232:2018 (limpieza de componentes automotrices)",
            ],
        },
        "implantacion": {
            "estado": "presupuesto_no_equivalente_a_encaje_validado",
            "pendientes": [
                "modelo de máquina y útil completo (incl. contrapuntos y zapatas B/XB revisadas)",
                "plano de implantación ampliado",
                "tara, estructura y altura de retornable y estantería",
                "capacidad conjunta de servicios y laboratorio (1.517,3 h/año de auditoría de tapa)",
            ],
        },
    }


def main():
    """Ejecuta la consolidación de validación digital parcial de la tapa y guarda el JSON."""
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
