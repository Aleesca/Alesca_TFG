"""Registra en SQLite las fuentes normativas y empíricas sobre disponibilidad, OEE y DES."""

from __future__ import annotations

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
DESTINO = "data/fabricacion/fuentes/metricas-disponibilidad-proceso.json"


def main() -> None:
    """Guarda el catálogo verificado de fuentes de métricas, disponibilidad y reloj DES."""
    registro = {
        "estado": "marco_metricas_y_disponibilidad_aprobado_por_el_alumno",
        "decision_alumno": {
            "retirar_085_como_disponibilidad_maquina": True,
            "redefinicion_085": (
                "En el dimensionado preliminar vigente, 0,85 se interpreta como factor "
                "combinado de capacidad efectiva preliminar (F_cap = 0,85, reserva frente a "
                "variabilidad, colas y mantenimiento), no como disponibilidad técnica de CNC. "
                "La fracción manual utilizable de operarios (f = 0,85) se mantiene."
            ),
            "disponibilidad_tecnica_base_vdi3423": 0.996,
            "escenarios_sensibilidad_vdi3423": [0.996, 0.980, 0.950],
            "calidad_eta_vigente": 1.0 - 164.0 / 17441.0,
            "entradas_anuales_por_familia": 303461,
            "estrategia_parque_u50": (
                "Opción A: conservar U-50 congelado como referencia comercial mientras la "
                "campaña Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo "
                "en reloj operativo contrasta el parque vigente frente a parques reducidos."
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
