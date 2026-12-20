"""Calcula cotas de carga humana y una entrada incompleta, nunca una dotación.

Los resultados se guardan en SQLite. El ensayo de atención es sintético e
independiente del motor de planta; no calibra ninguna de las tres familias.
"""

from __future__ import annotations

import math
from heapq import heapify, heappop, heappush
from pathlib import Path

import almacen_datos as datos
from catalogar_fases_atencion import DESTINO as CATALOGO
from catalogar_fases_atencion import leer_catalogo

ROOT = Path(__file__).resolve().parents[2]
TAPA = "data/fabricacion/resultados/balance-tapa.json"
CIGUENAL = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
CULATA = "data/fabricacion/tiempos-ruta-estudio.json"
COSTE = "data/emplazamiento/coste-laboral.json"
METODO_SUP03 = "data/fabricacion/resultados/metodo-humano-sup03.json"
COBERTURA_TURNO = "data/fabricacion/resultados/cobertura-turno-u45.json"
DESTINO = "data/fabricacion/resultados/dimensionado-plantilla.json"


def positivo(valor, nombre):
    """Rechaza valores no numéricos, no finitos y no positivos."""
    if (
        isinstance(valor, bool)
        or not isinstance(valor, int | float)
        or not math.isfinite(valor)
        or valor <= 0
    ):
        raise ValueError(nombre)
    return valor


def cota_carga(entradas, manual_s, apertura_h, fraccion):
    """Devuelve carga y techo necesarios por volumen; no prueba simultaneidad.

    manual_s ya es trabajo humano por entrada, incluso cuando hay cestas.
    La fracción manual no se multiplica por disponibilidad de máquina ni calidad.
    """
    for valor, nombre in ((entradas, "entradas"), (apertura_h, "apertura")):
        positivo(valor, nombre)
    positivo(fraccion, "fraccion manual")
    if (
        fraccion > 1
        or isinstance(manual_s, bool)
        or not isinstance(manual_s, int | float)
        or not math.isfinite(manual_s)
        or manual_s < 0
    ):
        raise ValueError("carga manual o fraccion")
    carga_h = entradas * manual_s / 3600
    equivalentes = carga_h / (apertura_h * fraccion)
    return {
        "manual_s_entrada": manual_s,
        "carga_h_anuales": carga_h,
        "fraccion_manual": fraccion,
        "equivalentes_por_carga": equivalentes,
        "techo_inferior_por_carga": math.ceil(equivalentes),
        "dotacion_validada": None,
    }


def equivalencia_nomina(dotacion, apertura_h, jornada_h, ausencia=0.0):
    """Convierte una cobertura uniforme en equivalentes anuales y techo.

    La jornada individual debe llegar de una fuente aplicable. ausencia solo
    descuenta pérdidas no incluidas ya en jornada_h. No usa la fracción de tarea.
    """
    positivo(dotacion, "dotacion")
    positivo(apertura_h, "apertura")
    positivo(jornada_h, "jornada")
    if not math.isfinite(ausencia) or not 0 <= ausencia < 1:
        raise ValueError("ausencia")
    equivalentes = dotacion * apertura_h / (jornada_h * (1 - ausencia))
    return {
        "equivalentes_anuales": equivalentes,
        "personas_techo": math.ceil(equivalentes),
    }


def ensayo_atencion(operarios, maquinas=2, piezas_por_maquina=12):
    """Ensaya dos fases (20 s manuales + 10 s automáticos) sin averías.

    Cada máquina recibe su siguiente pieza al acabar el ciclo anterior. Las
    solicitudes comparten cola FCFS; el empate favorece el índice de máquina.
    La máquina queda retenida en espera manual, y el operario se libera antes
    del tramo automático. Todas las piezas se vacían, sin corte de horizonte.
    """
    for valor in (operarios, maquinas, piezas_por_maquina):
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
            raise ValueError("capacidades enteras positivas")
    disponibles = [(0.0, persona) for persona in range(operarios)]
    solicitudes = [(0.0, maquina, 0) for maquina in range(maquinas)]
    heapify(solicitudes)
    traza = []
    while solicitudes:
        llegada, maquina, pieza = heappop(solicitudes)
        libre, persona = heappop(disponibles)
        inicio = max(llegada, libre)
        fin_manual = inicio + 20.0
        fin = fin_manual + 10.0
        heappush(disponibles, (fin_manual, persona))
        traza.append(
            {
                "maquina": maquina,
                "pieza": pieza,
                "operario": persona,
                "solicitud_s": llegada,
                "inicio_s": inicio,
                "fin_manual_s": fin_manual,
                "fin_s": fin,
            }
        )
        if pieza + 1 < piezas_por_maquina:
            heappush(solicitudes, (fin, maquina, pieza + 1))
    return {
        "operarios": operarios,
        "maquinas": maquinas,
        "piezas_terminadas": len(traza),
        "fin_s": max(t["fin_s"] for t in traza),
        "trabajo_manual_s": len(traza) * 20.0,
        "espera_manual_maquina_s": sum(t["inicio_s"] - t["solicitud_s"] for t in traza),
        "traza": traza,
    }


def calcular():
    """Recupera las entradas acotadas y conserva sus huellas y condiciones."""
    finales = datos.load(ROOT / TAPA, pointer="/operaciones_finales_hipotesis")
    comparativa = datos.load(ROOT / TAPA, pointer="/comparativa_escenarios_TAP_01")
    centros = {escenario["escenario"]: escenario for escenario in comparativa}
    programa = datos.load(ROOT / TAPA, pointer="/escenarios/0")
    apertura = datos.load(ROOT / TAPA, pointer="/horas_nominales_base")
    fraccion = datos.load(
        ROOT / TAPA, pointer="/fraccion_tiempo_manual_utilizable_hipotesis"
    )
    programa_cig = datos.load(ROOT / CIGUENAL, pointer="/programa")
    operaciones_cig = datos.load(ROOT / CIGUENAL, pointer="/operaciones")
    manual_cig = datos.load(
        ROOT / CIGUENAL, pointer="/resumen_pieza/trabajo_operario_directo_s_pieza"
    )
    catalogo = leer_catalogo()
    operaciones_cul = datos.load(ROOT / CULATA, pointer="/operaciones")
    if any("operario_s" in op for op in operaciones_cul):
        raise ValueError(
            "La ruta de culata incorpora atención propia: conciliar con el catálogo"
        )
    jornada_teruel = next(
        p["jornada_anual_h"]
        for p in datos.load(ROOT / COSTE, pointer="/provincias")
        if p["provincia"] == "Teruel"
    )
    entradas = programa["entradas_anuales"]
    if (
        programa_cig["entradas_anuales_hipotesis"] != entradas
        or programa_cig["horas_nominales_anuales"] != apertura
        or not math.isclose(sum(op["operario_s"] for op in operaciones_cig), manual_cig)
    ):
        raise ValueError("programas o suma manual incompatibles")
    filas_cul = []
    for i, op in enumerate(catalogo["operaciones"]):
        if op["familia"] != "CUL":
            continue
        por_procedencia = {}
        for fase in op["fases"]:
            if fase["manual"]:
                clase = fase["procedencia_o_hipotesis"]["clase"]
                if (
                    "fraccion_humana_efectiva" in fase
                    and fase["fraccion_humana_efectiva"] is None
                ):
                    clase = "reserva_con_fraccion_humana_indeterminada"
                reserva = (
                    fase["duracion_s"] * fase["personas_requeridas"] / op["piezas_base"]
                )
                por_procedencia[clase] = por_procedencia.get(clase, 0) + reserva
        filas_cul.append(
            {
                "operacion": op["operacion"],
                "manual_s_entrada": math.fsum(por_procedencia.values()),
                "reserva_s_persona_entrada_por_procedencia": por_procedencia,
                "fuente": f"{CATALOGO}#/operaciones/{i}",
            }
        )
    manual_cul = math.fsum(fila["manual_s_entrada"] for fila in filas_cul)
    prep_cul = math.fsum(
        fase["duracion_s"] * fase["personas_requeridas"] / grupo["piezas_base"]
        for grupo in catalogo["preparaciones"]
        if grupo["familia"] == "CUL"
        for fase in grupo["fases"]
        if fase["manual"]
    )
    filas_tapa = [
        {"operacion": op["id"], "manual_s_entrada": op["manual_s_pieza"]}
        for op in finales
    ]
    filas_tapa.insert(
        1, {"operacion": "TAP-01", "manual_s_entrada": centros[1]["manual_s"]}
    )
    manual_tapa = sum(op["manual_s_entrada"] for op in filas_tapa)
    filas_alternativa = [
        {**fila, "manual_s_entrada": centros[0]["manual_s"]}
        if fila["operacion"] == "TAP-01"
        else dict(fila)
        for fila in filas_tapa
    ]
    filas_cig = [
        {"operacion": op["op"], "manual_s_entrada": op["operario_s"]}
        for op in operaciones_cig
    ]
    bloques = []
    for nombre, trabajo, filas, condicion in (
        ("tapa_E1", manual_tapa, filas_tapa, "activo_validado_atc"),
        (
            "tapa_E0",
            sum(fila["manual_s_entrada"] for fila in filas_alternativa),
            filas_alternativa,
            "antecedente_sin_activar",
        ),
        ("ciguenal", manual_cig, filas_cig, "ruta_de_estudio"),
    ):
        bloques.append(
            {
                "bloque": nombre,
                "estado": condicion,
                "operaciones": filas,
                "sin_suplemento": cota_carga(entradas, trabajo, apertura, 1.0),
                "con_fraccion_manual": cota_carga(
                    entradas, trabajo, apertura, fraccion
                ),
                "alcance_fraccion": "hipotesis_preexistente_tapa"
                if nombre.startswith("tapa")
                else "sensibilidad_no_adoptada_para_ciguenal",
            }
        )
    bloques.append(
        {
            "bloque": "culata",
            "estado": "reserva_segun_hipotesis_academicas",
            "operaciones": filas_cul,
            "sin_suplemento": cota_carga(entradas, manual_cul, apertura, 1.0),
            "con_fraccion_manual": cota_carga(entradas, manual_cul, apertura, fraccion),
            "alcance_fraccion": "sensibilidad_no_adoptada_para_culata",
            "preparacion_reserva_s_persona_entrada": prep_cul,
            "ciclo_y_preparacion_sin_suplemento": cota_carga(
                entradas, manual_cul + prep_cul, apertura, 1.0
            ),
            "ciclo_y_preparacion_con_fraccion_manual": cota_carga(
                entradas, manual_cul + prep_cul, apertura, fraccion
            ),
            "limite": "Reserva de estudio. La reserva con fracción humana indeterminada es una subpartida de las hipótesis de diseño. Las preparaciones se reservan por completo como hipótesis.",
        }
    )
    cobertura_turno = datos.load(ROOT / COBERTURA_TURNO)
    dot_pol = cobertura_turno["simulaciones_directos"][
        cobertura_turno["resumen_plantilla_turno"]["perfil_operativo_recomendado"]["id"]
    ]["dotacion_por_grupo"]
    reglas_turno = cobertura_turno["reglas_turno"]
    pausas_txt = "+".join(str(p) for p in reglas_turno["pausas_turno_min"])
    calendario_operativo = (
        f"3 turnos x {reglas_turno['duracion_turno_h']:g} h/día (5.640 h/año nominales); "
        f"pausa {reglas_turno['pausa_reglamentaria_min']} min ({pausas_txt}) con cobertura continua "
        f"(antecedente: {reglas_turno['oleadas_pausa_antecedente']} oleadas de {reglas_turno['pausa_oleada_antecedente_min']} min); "
        f"relevo de {reglas_turno['solape_relevo_min']} min solo en los puestos con entrega presencial de "
        "validacion-sup08.json; parte escrito en el resto."
    )

    recursos = [
        {
            "id": "produccion_culata",
            "familias": ["culata"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(dot_pol["CUL"])
            + 4,  # 40 CUL + 4 de recepcion_comun imputados a culata
            "medios_fisicos": "45 centros CUL-01, 6 bancos CUL-02, 4 lavadoras CUL-03, 12 puestos CUL-04 y parte proporcional de REC-AL",
            "calendario": calendario_operativo,
            "habilitaciones": "Polivalencia intrafamilia CUL + recepción común REC-AL (desplazamientos U-45 a 1,2 m/s).",
            "asignacion_operaciones": ["CUL-R", "CUL-01", "CUL-02", "CUL-03", "CUL-04"],
            "fases_ordenadas": f"{CATALOGO}#/operaciones + {METODO_SUP03}#/controles_culata",
            "requisito_pendiente": None,
        },
        {
            "id": "produccion_tapa",
            "familias": ["tapa"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(dot_pol["TAP"])
            + 4,  # 13 TAP + 4 de recepcion_comun imputados a tapa
            "medios_fisicos": "5 centros TAP-01 E1 (ATC), 4 bancos TAP-02, 1 lavadora TAP-03, 3 puestos TAP-04 y parte proporcional de REC-AL",
            "calendario": calendario_operativo,
            "habilitaciones": "Polivalencia intrafamilia TAP + recepción común REC-AL (desplazamientos U-45 a 1,2 m/s).",
            "asignacion_operaciones": ["TAP-R", "TAP-01", "TAP-02", "TAP-03", "TAP-04"],
            "fases_ordenadas": f"{CATALOGO}#/operaciones + {METODO_SUP03}#/reglajes_familias",
            "requisito_pendiente": None,
        },
        {
            "id": "produccion_ciguenal",
            "familias": ["ciguenal"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(dot_pol["CIG"]),
            "medios_fisicos": "29 puestos Fe (1 torno OP-20 con pórtico, 4 OP-30/40/50, 3 OP-60/110, 2 OP-70, 2 OP-80, 6 OP-90, 2 OP-100, 2 OP-120, 2 OP-130, 3 OP-10, 2 OP-140); OP-95 y OP-20-RES condicionales",
            "calendario": calendario_operativo,
            "habilitaciones": "Polivalencia intrafamilia CIG en célula Fe (desplazamientos U-45 a 1,2 m/s).",
            "asignacion_operaciones": [
                "OP-10", "OP-20", "OP-30", "OP-40", "OP-50", "OP-60",
                "OP-70", "OP-80", "OP-90", "OP-100", "OP-110", "OP-120", "OP-130", "OP-140",
            ],
            "fases_ordenadas": f"{CATALOGO}#/operaciones + {METODO_SUP03}#/torno_op20",
            "requisito_pendiente": None,
        },
        {
            "id": "metrologia_compartida",
            "familias": ["culata", "tapa", "ciguenal"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(
                cobertura_turno["calidad_y_utillaje"]["calidad_por_turno"]["total"]
            ),
            "medios_fisicos": "SUP-03: 1 CMM compartida, 1 rugosímetro, 1 cabina extracción EXT-AL, 1 cabina segregada EXT-FE, 1 equipo metalografía/dureza",
            "calendario": calendario_operativo,
            "habilitaciones": "1 técnico laboratorio SUP-03 (CMM/VDA 19.1/metalografía) + 1 verificador calidad planta (puertas PC).",
            "asignacion_operaciones": ["SUP-03-CMM", "SUP-03-RUG", "SUP-03-EXT-AL", "SUP-03-EXT-FE", "SUP-03-MET", "PC-PLANTA"],
            "fases_ordenadas": f"{METODO_SUP03}#/laboratorio_sup03/auditorias",
            "requisito_pendiente": None,
        },
        {
            "id": "mantenedores",
            "familias": ["culata", "tapa", "ciguenal"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(
                cobertura_turno["mantenimiento"]["especialidades_por_turno"]["total"]
            ),
            "medios_fisicos": "Taller SUP-01/SUP-04 y 79 máquinas electromecánicas CNC/térmico/lavado en U-45",
            "calendario": calendario_operativo,
            "habilitaciones": "1 mecánico/hidráulico + 1 eléctrico/CNC-PLC + 1 polivalente preventivo/correctivo.",
            "asignacion_operaciones": ["MANT-CORRECTIVO-VDI3423", "MANT-PREVENTIVO-SISTEMATICO"],
            "fases_ordenadas": f"{COBERTURA_TURNO}#/mantenimiento/escenarios",
            "requisito_pendiente": None,
        },
        {
            "id": "manutencion",
            "familias": ["culata", "tapa", "ciguenal"],
            "estado": "operativo_cerrado",
            "personas_simultaneas_por_turno": int(
                cobertura_turno["intralogistica_conciliada"]["total_conductores_turno_base"]
            ),
            "medios_fisicos": (
                f"{int(cobertura_turno['intralogistica_conciliada']['parque_unico_agv_amr_3_turnos']['fisicos_totales'])} "
                "AGV/AMR en parque único 3 turnos "
                f"({int(cobertura_turno['intralogistica_conciliada']['parque_unico_agv_amr_3_turnos']['activos_base'])} activos + "
                f"{int(cobertura_turno['intralogistica_conciliada']['parque_unico_agv_amr_3_turnos']['standby_fisico'])} standby N+1 "
                "en 5 subflotas: ALM 5N, taller Al, taller Fe, térmico OP-80 y célula CUL-01) + "
                f"{int(cobertura_turno['intralogistica_conciliada']['total_conductores_turno_base'])} equipos tripulados residuales"
            ),
            "calendario": calendario_operativo,
            "habilitaciones": (
                "2 conductores tripulados residuales/turno (1 Muelle IN / retornables S-02 + 1 Muelle OUT / "
                "residuos segregados Al-Fe / consumibles / incidencias); 0 conductores para flujos AGV/AMR "
                "(contraste tripulado previo: 16 conductores/turno)."
            ),
            "asignacion_operaciones": [
                "MUELLES-IN-OUT-S01-S02",
                "RESIDUOS-SEGREGADOS-AL-FE",
                "CONSUMIBLES-E-INCIDENCIAS-AGV",
            ],
            "fases_ordenadas": f"{COBERTURA_TURNO}#/intralogistica_conciliada + data/fabricacion/resultados/intralogistica-automatizada-u45.json",
            "requisito_pendiente": None,
        },
    ]
    return {
        "estado": "plantilla_operativa_por_turno_nomina_no_calculada",
        "programa": {
            "buenas_por_familia": programa["piezas_buenas_anuales"],
            "entradas_por_familia": entradas,
            "apertura_h_anuales": apertura,
            "regla": "Todas las entradas reciben ruta completa. No volver a dividir por calidad ni disponibilidad de maquina.",
        },
        "cargas": bloques,
        "exclusiones_de_carga": [
            "OP-95 condicional sin frecuencia (rama de contingencia fuera del ciclo nominal)",
            "Nómina anual: se calcula en cuadrante-anual-u45.json a partir del coste laboral y el relevo.",
        ],
        "plantilla_entrada": {
            "lista_para_simular": True,
            "alcance_contrato": "operativo_por_turno",
            "perfil_operativo_turno": cobertura_turno["resumen_plantilla_turno"]["perfil_operativo_recomendado"],
            "utillaje_y_coordinacion_por_turno": cobertura_turno["calidad_y_utillaje"]["utillaje_y_coordinacion_por_turno"],
            "recursos": recursos,
            "recepcion": "CUL-R y TAP-R incluidos una vez en su familia (8 operarios de recepción común repartidos 4/4). OP-10 permanece separada.",
            "nomina": {
                "personas": None,
                "jornada_anual_individual_h": None,
                "ausencia_no_incluida_en_jornada": None,
                "estado": "calculada_en_data/fabricacion/resultados/cuadrante-anual-u45.json",
                "regla": "ceil(sum(n_turno * horas_turno) / (jornada_h * (1-ausencia))). Para cobertura uniforme: ceil(n * 5640 / (jornada_h * (1-ausencia))). No multiplicar otra vez por tres turnos ni usar f_manual.",
            },
        },
        "equivalencias_cobertura_condicionadas": [
            {
                "provincia": provincia,
                "jornada_h_registrada": jornada,
                "equivalentes_por_puesto_5640_h": equivalencia_nomina(
                    1, apertura, jornada
                )["equivalentes_anuales"],
                "fuente": fuente,
                "limite": "Aritmetica sobre evidencia registrada; no selecciona provincia, acredita aplicabilidad o actualiza convenio. Sin ausencias adicionales; no es nomina cerrada.",
            }
            for provincia, jornada, fuente in (
                (
                    "Teruel",
                    jornada_teruel,
                    COSTE + "#/provincias/1",
                ),
            )
        ],
        "integracion_motor_productivo": {
            "estado": "implementado_determinista_y_estocastico_sin_relevos_ni_desplazamientos",
            "escenario_ejecutable": "data/fabricacion/resultados/cobertura-plantilla.json",
            "contraste_estocastico": "data/fabricacion/resultados/contraste-personal-estocastico.json",
            "motor": "scripts/simulacion/simulacion_estocastica/motor.py",
            "motor_determinista": "scripts/simulacion/simulacion_estocastica/personal_planta.py",
            "limite_implementacion": "Fases ordenadas, grupos dedicados o polivalentes por recurso e interrupcion preempt-resume ante averias integrados en modo determinista y estocastico; no integra relevos individuales, desplazamientos fisicos ni laboratorio compartido. La plantilla industrial incompleta sigue rechazada.",
            "contrato_fase": [
                "operacion",
                "orden",
                "duracion_s",
                "base_pieza_o_lote",
                "piezas_lote",
                "retiene_maquina",
                "grupo_operario_o_ninguno",
                "personas_requeridas",
                "fuente_o_hipotesis",
            ],
            "reglas": [
                "Exigir fases ordenadas y fuente o hipotesis identificada por fase; no deducir manual inicial y resto automatico de un total agregado.",
                "Descomponer el ciclo existente; no sumar el manual sobre proceso_s cuando ya esta incluido. La suma de fases debe conciliar con el ciclo y la preparacion por grupo.",
                "La fase manual adquiere persona habilitada y maquina si la necesita. Si espera persona reteniendo maquina, registrar espera separada de trabajo.",
                "La fase automatica retiene maquina y libera persona; una tarea externa solo puede solaparse si sus precedencias y recursos lo permiten.",
                "Calendarios y dotacion por turno, habilitaciones y asignacion de operaciones son obligatorios. Medios y conductor son recursos distintos cuando proceda.",
                "Definir prioridad, desempate, bloqueo, relevo e interrupcion por averia; invalidar eventos previos al interrumpir y liberar recursos sin duplicaciones.",
                "Publicar tiempo activo humano, espera de atencion, cola, retencion de maquina, WIP y caudal; comprobar conservacion de piezas y ausencia de solapes de persona.",
                "Sin activacion de personal conservar la referencia actual; con datos incompletos rechazar el modo limitado en vez de tratar null como cero o infinito.",
                "Comprobar primero casos deterministas extremos y despues una ventana comparable; no aplicar de nuevo disponibilidad ni calidad ya incorporadas.",
            ],
        },
        "ensayo_sintetico": {
            "manual_s": 20,
            "automatico_s": 10,
            "piezas_por_maquina": 12,
            "limite": "Prototipo separado del motor de planta; no estima plantilla industrial.",
            "casos": [ensayo_atencion(n) for n in (1, 2, 3)],
            "contraste_maquina_adicional_mismas_24_piezas": ensayo_atencion(1, 3, 8),
        },
    }


def main():
    """Publica cotas y plantilla incompleta en el almacén canónico."""
    resultado = calcular()
    datos.save(ROOT / DESTINO, resultado, ensure_ascii=False, indent=2)
    for bloque in resultado["cargas"]:
        cota = bloque["con_fraccion_manual"]
        print(
            f"{bloque['bloque']}: {cota['manual_s_entrada']:.6f} s/entrada; techo por carga {cota['techo_inferior_por_carga']}; dotacion ND"
        )
    print("Dotación operativa por turno disponible. Nómina anual sin calcular.")


if __name__ == "__main__":
    main()
