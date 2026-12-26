"""Registra en SQLite las fuentes normativas y empíricas sobre disponibilidad, OEE y DES."""

from __future__ import annotations

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/fuentes/metricas-disponibilidad-proceso.json"


def main() -> None:
    """Guarda el catálogo verificado de fuentes de métricas, disponibilidad y reloj DES."""
    registro = {
        "estado": "marco_metricas_y_disponibilidad_aprobado_por_el_alumno",
        "decision_alumno": {
            "retirar_085_como_disponibilidad_maquina": True,
            "redefinicion_085": (
                "En el dimensionado preliminar previo, 0,85 se interpreta como factor "
                "combinado de capacidad efectiva preliminar (F_cap = 0,85, reserva frente a "
                "variabilidad, colas y mantenimiento), no como disponibilidad técnica de CNC. "
                "La fracción manual utilizable de operarios (f = 0,85) se mantiene."
            ),
            "disponibilidad_tecnica_base_vdi3423": 0.996,
            "escenarios_sensibilidad_vdi3423": [0.996, 0.990, 0.980],
            "calidad_eta_vigente": 1.0 - 164.0 / 17441.0,
            "entradas_anuales_por_familia": 303461,
            "estrategia_parque": (
                "Parque comercial validado por VDI 3423 (escala homogénea A_T = 99,6 %, "
                "99,0 % y 98,0 % más sensibilidad de averías largas de 4 h) y DES en reloj nominal "
                "(66,908104 s/entrada): 116 puestos base (45 CUL-01, 4 CUL-03, 5 TAP-01 E1 ATC, "
                "1 OP-20, 3 OP-60/110, 4 OP-90, 2 OP-130) más reserva condicional OP-95 y "
                "reserva interior OP-20-RES, conservando las cajas de nave 193,0x125,2 m (U) y "
                "204,6x116,2 m (I) con zonas planificadas de flexibilidad."
            ),
            "reloj_fallo_cnc": "operativo",
            "politica_interrupcion_defecto": "preempt-resume",
        },
        "fuentes_verificadas": [
            {
                "id": "ZF-TDS-2022",
                "tipo": "especificacion_oem",
                "referencia": "ZF Friedrichshafen AG (2022), Technical Delivery Specifications, v3.3, §1.5.3",
                "url": "https://www.zf.com/apps/supplierboard/rest/filesv/download?id=203",
                "dato_clave": "Exige disponibilidad técnica contractual >= 98 % verificada según VDI 3423 (promedio móvil de 3 meses).",
                "limite": "Especificación general de máquinas y sistemas; no identifica una célula concreta de culata o cigüeñal ni acredita >99 %.",
            },
            {
                "id": "VDI-3423-2011",
                "tipo": "norma_europea",
                "referencia": "Verein Deutscher Ingenieure (2011), VDI 3423: Verfügbarkeit von Maschinen und Anlagen — Begriffe, Definitionen, Zeiterfassung und Berechnung",
                "url": "https://www.vdi.de/en/home/vdi-standards/details/vdi-3423-verfuegbarkeit-von-maschinen-und-anlagen-begriffe-definitionen-zeiterfassung-und-berechnung",
                "dato_clave": "Define categorías temporales explícitas de uso, ocupación, fallos técnicos/organizativos y disponibilidad técnica para máquinas y sistemas.",
                "limite": "La ficha pública y el extracto PDF no incluyen el texto completo de pago; la versión alemana es la vinculante.",
            },
            {
                "id": "ISO-22400-2-2014",
                "tipo": "norma_internacional",
                "referencia": "ISO 22400-2:2014, Automation systems and integration — Key performance indicators (KPIs) for manufacturing operations management — Part 2: Definitions and descriptions",
                "url": "https://www.iso.org/standard/54497.html",
                "dato_clave": "Separa APT (producción real), AUST (preparación) y ADET (demoras/fallos/microparadas); define Availability, Effectiveness, Technical Efficiency, Throughput Rate y OEE, advirtiendo que OEE solo compara procesos comparables.",
                "limite": "No impone una taxonomía fija de eventos CNC; exige definir el ciclo estándar una sola vez sin doble cómputo.",
            },
            {
                "id": "SEMI-E10",
                "tipo": "norma_industrial",
                "referencia": "SEMI E10, Specification for Definition and Measurement of Equipment Reliability, Availability, and Maintainability (RAM)",
                "url": "https://www.semi.org/en/Standards/CTR_031244",
                "dato_clave": "Estructura de estados básicos de equipo con subestados configurables para trazabilidad de utilización y paradas.",
                "limite": "Originada en semiconductores; sirve como referencia de máquina de estados, no fija umbrales de mecanizado automotriz.",
            },
            {
                "id": "JACOBS-2003-EPT",
                "tipo": "articulo_academico",
                "referencia": "Jacobs, J. H., Etman, L. F. P., Van Campen, E. J. J., y Rooda, J. E. (2003), Characterization of operational time variability using effective process times, IEEE Trans. Semicond. Manuf.",
                "url": "https://doi.org/10.1109/TSM.2003.815215",
                "dato_clave": "Demuestra que el OEE se basa en medias e ignora la varianza temporal que gobierna colas y tiempo de ciclo; introduce EPT.",
                "limite": "Aplicado inicialmente a manufactura de semiconductores; el principio de varianza y colas es general en sistemas discretos.",
            },
            {
                "id": "KOCK-2008-EPT",
                "tipo": "articulo_academico",
                "referencia": "Kock, A. A. A., Etman, L. F. P., y Rooda, J. E. (2008), Effective process times for multi-server flowlines with finite buffers, IIE Transactions",
                "url": "https://www.tandfonline.com/doi/full/10.1080/07408170701488029",
                "dato_clave": "Analiza el modelado de tiempos efectivos y variabilidad en líneas multiservidor con buffers finitos y bloqueo.",
                "limite": "Un EPT excesivamente agregado pierde causalidad si se quieren evaluar averías y mantenedores explícitos.",
            },
            {
                "id": "CHWIF-2014-DES",
                "tipo": "articulo_academico",
                "referencia": "Chwif, L., Banks, J., y Vieira, J. G. V. (2014), Simulating breakdowns: a taxonomy for modelling, Journal of Simulation",
                "url": "https://link.springer.com/article/10.1057/jos.2014.18",
                "dato_clave": "Taxonomía de averías en DES: el reloj de exposición (tiempo operativo, calendario o ciclos) debe coincidir con la base del dato de fiabilidad y la política de pieza interrumpida (preempt-resume/repeat/scrap) es decisión explícita del modelo.",
                "limite": "Marco metodológico de simulación, no aporta parámetros MTBF/MTTR de máquinas concretas.",
            },
            {
                "id": "MICHALOSKI-2010-NIST",
                "tipo": "informe_tecnico",
                "referencia": "Michaloski, J. et al. (2010), Push-Button Discrete Event Simulation for Analysis of Factory Floor Operations, NIST",
                "url": "https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=906219",
                "dato_clave": "Modela máquinas CNC mediante estados discretos explícitos (MACHINING, IDLE, DOWN, OFF) derivando fallos y reparaciones desde transiciones de estado.",
                "limite": "No fija una política universal sobre la pieza interrumpida ni valores de disponibilidad para tren motriz.",
            },
            {
                "id": "ROZAK-2020-BLOQUES",
                "tipo": "estudio_caso",
                "referencia": "Rozak, A., Jaqin, C., y Hasbullah, H. (2020), Increasing Overall Equipment Effectiveness in Automotive Company Using DMAIC and FMEA Method, JESA 53(1)",
                "url": "https://doi.org/10.18280/jesa.530107",
                "dato_clave": "Línea automotriz de mecanizado de bloques de cilindros (85 equipos): A pasa de 90,1 % a 95,8 %, OEE = 92,3 %, objetivos Q = 98 % y P = 99 %.",
                "limite": "Caso de una línea concreta con su propia frontera de registro; no es media industrial general.",
            },
            {
                "id": "GHOLIZADEH-CIGUENAL",
                "tipo": "estudio_caso",
                "referencia": "Gholizadeh, S. (Dakhinaray / IRAJ), Evaluation of Overall Equipment Effectiveness in Developing Country in Crankshaft Manufacturing",
                "url": "http://www.iraj.in/journal/journal_file/journal_pdf/2-592-157474550264-70.pdf",
                "dato_clave": "Línea en serie de 35 máquinas de cigüeñales (datos de un año): A = 96,54 %, P = 63,41 %, Q = 99,12 %, OEE = 61,43 %.",
                "limite": "El bajo P refleja desequilibrio, microparadas y acoplamiento en serie; no separa defectos de forja y mecanizado.",
            },
            {
                "id": "SINAGA-2025-K58",
                "tipo": "estudio_caso",
                "referencia": "Sinaga, N., y Sinaga, D. (2025), Enhancing production effectiveness of the K-58 crankcase machining line through integrated TPM-FMEA approach, JPL 23(6)",
                "url": "https://doi.org/10.30811/jpl.v23i6.8231",
                "dato_clave": "Línea de mecanizado de cárteres K-58 (promedio 2024): A = 93,7 %, P = 83,7 %, Q = 97,1 %, OEE = 76,2 %.",
                "limite": "Estudio de caso específico con cambios manuales de insertos y manipulación.",
            },
            {
                "id": "RESS-2019-CNC",
                "tipo": "articulo_academico",
                "referencia": "Análisis de disponibilidad de máquina herramienta CNC con datos de campo (2019), Reliability Engineering & System Safety",
                "url": "https://doi.org/10.1016/j.ress.2019.106701",
                "dato_clave": "Disponibilidad estacionaria estimada de 90,63 % sobre muestra de campo de CNC.",
                "limite": "Muestra general de CNC, no línea automotriz cualificada de tren motriz.",
            },
            {
                "id": "VDI-5200-1-2011",
                "tipo": "norma_europea",
                "referencia": "Verein Deutscher Ingenieure (2011), VDI 5200 Blatt 1: Factory planning — Planning procedures",
                "url": "https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-5200-blatt-1-factory-planning-planning-procedures",
                "dato_clave": "Estructura iterativa de planificación industrial (definición de objetivos, determinación de requisitos, planificación conceptual, detallada y ejecución) que separa la fase conceptual de capacidad/implantación de la fase arquitectónica detallada.",
                "limite": "Metodología marco alemana; no prescribe ratios particulares por puesto ni sustituye normativa edificatoria española.",
            },
            {
                "id": "SCHOENSLEBEN-ETH-CAP",
                "tipo": "referencia_academica",
                "referencia": "Schönsleben, P. (ETH Zürich), Capacity, Work Center Efficiency, and Rated Capacity (Integral Logistics Management)",
                "url": "https://ethz.ch",
                "dato_clave": "Distingue capacidad teórica, utilización planificada y eficiencia del centro de trabajo (capacidad nominal ajustada = capacidad teórica × utilización planificada × eficiencia), evitando confundir pérdidas de disponibilidad con holgura planificada anti-colas.",
                "limite": "Marco conceptual de ingeniería de operaciones; exige parametrizar aparte las pérdidas aleatorias por avería en DES.",
            },
            {
                "id": "HOPP-SPEARMAN-2004",
                "tipo": "articulo_academico",
                "referencia": "Hopp, W. J., y Spearman, M. L. (2004), To Pull or Not to Pull: What Is the Question?, Manufacturing & Service Operations Management, 6(2), 133–148",
                "url": "https://doi.org/10.1287/msom.1030.0028",
                "dato_clave": "Establece que toda variabilidad en sistemas productivos se amortigua exclusivamente mediante una combinación de inventario (WIP), capacidad o tiempo de respuesta.",
                "limite": "Principio estructural de física de fábricas; requiere simulación numérica para cuantificar cada caso.",
            },
            {
                "id": "FRAUNHOFER-IWU-FP",
                "tipo": "instituto_tecnologico",
                "referencia": "Fraunhofer Institute for Machine Tools and Forming Technology (IWU), Factory Planning and Scalable Machining Layouts",
                "url": "https://www.fraunhofer.de",
                "dato_clave": "Integra planificación de layout, análisis de cuellos de botella por DES bajo disponibilidad estocástica y reserva de espacio estructural para escalabilidad en mecanizado.",
                "limite": "Marco metodológico e I+D aplicado; las cifras de cada nave dependen de la geometría y máquina concretas.",
            },
            {
                "id": "FREIHEIT-2004-IJPR",
                "tipo": "articulo_academico",
                "referencia": "Freiheit, T., Shpitalni, M., Hu, S. J., y Koren, Y. (2004), Productivity of Synchronized Serial Production Lines with Flexible Reserve Capacity, International Journal of Production Research, 42(10), 2009–2027",
                "url": "https://www.tandfonline.com",
                "dato_clave": "Modela líneas seriadas sincronizadas con capacidad de reserva flexible paralela para preservar estados productivos y absorber fallos puntuales de estaciones individuales.",
                "limite": "Modelo analítico de líneas sincronizadas; el retorno de vacíos y las distancias reales de manutención requieren DES acoplado.",
            },
            {
                "id": "IJPE-2001-BUF-AVAIL",
                "tipo": "articulo_academico",
                "referencia": "Buffer allocation and required availability in a transfer line with unreliable machines (2001), International Journal of Production Economics (PII S0925527301001232)",
                "url": "https://doi.org/10.1016/S0925-5273(01)00123-2",
                "dato_clave": "Cuantifica el compromiso entre capacidad de buffer inter-estación y disponibilidad requerida en líneas de transferencia con máquinas sujetas a fallo (fundamento para WIP-CIG-1 y OP-20-RES).",
                "limite": "Formulación de línea de transferencia seriada sin trazado multipasillo en planta.",
            },
            {
                "id": "IPH-HANNOVER-REICHERT",
                "tipo": "referencia_tecnica",
                "referencia": "IPH – Institut für Integrierte Produktion Hannover / Praxisseminar Fabrikplanung (comunicación ed. S. Reichert), Synergetische Planung wandlungsfähiger Fabriken",
                "url": "https://www.iph-hannover.de",
                "dato_clave": "Conecta planificación de producción y edificación industrial sobre retícula estructural modular y reservas planificadas de adaptabilidad sin recortar vanos parciales.",
                "limite": "Criterio de ingeniería industrial para naves adaptables; no fija dimensiones de nave de forma aislada.",
            },
            {
                "id": "MAHAJAN-RAM-CNC-DES",
                "tipo": "referencia_academica",
                "referencia": "Mahajan et al. (2026) / literatura RAM-DES en sistemas CNC de mecanizado",
                "url": "https://www.researchgate.net",
                "dato_clave": "Combina registros RAM de máquinas CNC con simulación de eventos discretos y control operativo en planta.",
                "limite": "Referencia temática de verificación metodológica; el modelo numérico del repositorio se parametriza explícitamente desde VDI 3423 y el motor propio.",
            },
        ],
    }
    datos.save(
        ROOT / DESTINO,
        registro,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print(f"Guardado {DESTINO} con {len(registro['fuentes_verificadas'])} fuentes.")


if __name__ == "__main__":
    main()
