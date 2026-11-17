"""Calcula cotas de carga humana y una entrada incompleta, nunca una dotación.

Los resultados se guardan en SQLite. El ensayo de atención es sintético e
independiente del motor de planta; no calibra ninguna de las tres familias.
"""

from __future__ import annotations

import math
from heapq import heapify, heappop, heappush
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
TAPA = "data/fabricacion/resultados/balance-tapa.json"
CIGUENAL = "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
CULATA = "data/fabricacion/tiempos-ruta-estudio.json"
COMPARACION = "data/emplazamiento/comparacion-criterios.json"
COSTE = "data/emplazamiento/coste-laboral.json"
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
    operaciones_cul = datos.load(ROOT / CULATA, pointer="/operaciones")
    jornada_teruel = datos.load(
        ROOT / COMPARACION,
        pointer="/parcelas/1/evidencia_criterios/13/medida/jornada_anual_h",
    )
    fuente_palencia = datos.load(ROOT / COSTE, pointer="/provincias/0/fuentes/1")
    # Transcripción numérica del texto canónico; no certifica su vigencia legal.
    if "1.748 horas" not in fuente_palencia["localizador"]:
        raise ValueError("revisar transcripcion de jornada Palencia")
    entradas = programa["entradas_anuales"]
    if (
        programa_cig["entradas_anuales_hipotesis"] != entradas
        or programa_cig["horas_nominales_anuales"] != apertura
        or not math.isclose(sum(op["operario_s"] for op in operaciones_cig), manual_cig)
    ):
        raise ValueError("programas o suma manual incompatibles")
    if any("operario_s" in op for op in operaciones_cul):
        raise ValueError("culata incorpora datos nuevos: revisar suficiencia")
    filas_tapa = [
        {"operacion": op["id"], "manual_s_entrada": op["manual_s_pieza"]}
        for op in finales
    ]
    filas_tapa.insert(
        1, {"operacion": "TAP-01", "manual_s_entrada": centros[0]["manual_s"]}
    )
    manual_tapa = sum(op["manual_s_entrada"] for op in filas_tapa)
    filas_alternativa = [
        {**fila, "manual_s_entrada": centros[1]["manual_s"]}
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
        ("tapa_E0", manual_tapa, filas_tapa, "activo_preliminar_no_liberado"),
        (
            "tapa_E1",
            sum(fila["manual_s_entrada"] for fila in filas_alternativa),
            filas_alternativa,
            "alternativa_sin_activar",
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
    recursos = []
    for identificador, familias, falta in (
        (
            "produccion_culata",
            ["culata"],
            "desglose manual completo, preparaciones y cronograma de atencion",
        ),
        (
            "produccion_tapa",
            ["tapa"],
            "cronograma, desplazamientos y preparaciones humanas",
        ),
        (
            "produccion_ciguenal",
            ["ciguenal"],
            "cronograma, OP-80, OP-95 condicional y preparaciones humanas",
        ),
        (
            "metrologia_compartida",
            ["culata", "tapa", "ciguenal"],
            "separar ocupacion de equipo, intervencion humana y duplicados de control final",
        ),
        (
            "mantenedores",
            ["culata", "tapa", "ciguenal"],
            "fallos, reparacion activa, especialidades, cobertura y espera admisible",
        ),
        (
            "manutencion",
            ["culata", "tapa", "ciguenal"],
            "matriz origen-destino, cargas, viajes, conductor y retorno vacio",
        ),
    ):
        recursos.append(
            {
                "id": identificador,
                "familias": familias,
                "estado": "bloqueado_por_datos",
                "personas_simultaneas_por_turno": None,
                "medios_fisicos": None,
                "calendario": None,
                "habilitaciones": None,
                "asignacion_operaciones": None,
                "fases_ordenadas": None,
                "requisito_pendiente": falta,
            }
        )
    dependencias = [
        TAPA,
        CIGUENAL,
        CULATA,
        COMPARACION,
        COSTE,
        "scripts/dimensionar_plantilla.py",
    ]
    return {
        "estado": "cotas_parciales_plantilla_no_liberada",
        "fuentes_sha256": {p: datos.digest(ROOT / p) for p in dependencias},
        "programa": {
            "buenas_por_familia": programa["piezas_buenas_anuales"],
            "entradas_por_familia": entradas,
            "apertura_h_anuales": apertura,
            "regla": "Todas las entradas reciben ruta completa. No volver a dividir por calidad ni disponibilidad de maquina.",
        },
        "cargas": bloques,
        "exclusiones_de_carga": [
            "culata sin carga manual total",
            "preparaciones humanas sin desglose",
            "laboratorio sin fraccion humana",
            "transporte",
            "mantenimiento",
            "OP-95 condicional sin frecuencia",
        ],
        "plantilla_entrada": {
            "lista_para_simular": False,
            "recursos": recursos,
            "recepcion": "TAP-R incluida una vez en tapa; no sumar recepcion comun como otro bloque. OP-10 permanece separada.",
            "nomina": {
                "personas": None,
                "jornada_anual_individual_h": None,
                "ausencia_no_incluida_en_jornada": None,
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
                    COMPARACION + "#/parcelas/1/evidencia_criterios/13/medida",
                ),
                ("Palencia", 1748, COSTE + "#/provincias/0/fuentes/1"),
            )
        ],
        "integracion_motor_productivo": {
            "estado": "implementado_determinista_sin_averias_ni_relevos",
            "escenario_ejecutable": "data/fabricacion/resultados/cobertura-plantilla.json",
            "motor": "scripts/simulacion_estocastica/personal_planta.py",
            "limite_implementacion": "Fases y pools dedicados por recurso en el motor determinista; no integra fallos, habilitaciones cruzadas ni relevos individuales. La plantilla industrial incompleta sigue rechazada.",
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
    print("Plantilla no liberada; equivalencia de nomina ND")


if __name__ == "__main__":
    main()
