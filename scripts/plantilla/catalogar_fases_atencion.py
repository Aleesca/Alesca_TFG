"""Publica las fases de atención del estudio en el almacén canónico."""

import math

import almacen_datos as datos
from vista_entradas_fabricacion import CIG, CUL, RECUENTO, TAP, filas

DESTINO = "data/fabricacion/resultados/fases-atencion.json"
LAVADO = "data/fabricacion/soluciones-procesos-posteriores.json"
BRIDA = "data/fabricacion/resultados/taladrado-brida-ciguenal.json"
MECANICA_TAPA = "data/fabricacion/resultados/mecanica-tapa.json"
ABS_TOL_S = 1e-6
AUDITORIA_TAPA = f"{TAP}#/auditoria_compartida_hipotesis"
OPERACIONES_CULATA = "data/fabricacion/operaciones-estudio.json"
FUENTE_CUL04 = f"{OPERACIONES_CULATA}#/operaciones/9"
FICHAS_CIG = (
    "docs/rutas-fabricacion.md#fichas-de-operaciones-y-transferencias-op-10-a-op-140"
)

REGISTRO = "dato_registrado"
DERIVACION = "derivacion"
HIPOTESIS = "hipotesis_diseno"


def fase(nombre, segundos, manual, clase, fuente, criterio=""):
    """Registra duración, reserva de personas y procedencia de una fase."""
    if not math.isfinite(segundos) or segundos < 0:
        raise ValueError(f"Duración de fase inválida: {nombre} ({segundos})")
    return {
        "nombre": nombre,
        "duracion_s": segundos,
        "manual": manual,
        "personas_requeridas": int(manual) if manual is not None else None,
        "solapable": False,
        "procedencia_o_hipotesis": {
            "clase": clase,
            "fuente": fuente,
            "criterio": criterio,
        },
    }


def reserva(nombre, segundos, fuente):
    """Reserva una persona durante todo el tramo sin estimar su atención efectiva."""
    tramo = fase(
        nombre,
        segundos,
        True,
        HIPOTESIS,
        fuente,
        "Reserva íntegra para simular. La atención humana efectiva queda por determinar.",
    )
    tramo["fraccion_humana_efectiva"] = None
    return tramo


def cronograma_culata(op, origen, lavado):
    """Desglosa los tiempos de culata en fases ordenadas por operación."""
    identificador = op["id"]
    auxiliares = op["auxiliares_s"]
    manipulacion = auxiliares["manipulacion"]
    if identificador == "CUL-03":
        fuente = f"{LAVADO}#/lavado/culata/tiempos_s"
        fases = [fase("carga", lavado["carga"], True, REGISTRO, f"{fuente}/carga")]
        for tarea in (
            "asperjado",
            "guias_en_colector",
            "aclarado",
            "drenaje",
            "secado",
        ):
            fases.append(
                fase(tarea, lavado[tarea], False, REGISTRO, f"{fuente}/{tarea}")
            )
        fases.append(
            fase(
                "descarga",
                op["manipulacion_lavado"]["descarga_s"],
                True,
                HIPOTESIS,
                f"{origen}/manipulacion_lavado",
                "Simetría con la carga, conciliada en la revisión de ruta.",
            )
        )
        return fases

    centro = op["recurso"] == "centro_culata"
    fuente_manipulacion = f"{origen}/auxiliares_s/manipulacion"
    fases = []
    if manipulacion:
        if centro:
            fases.append(
                fase(
                    "carga_y_amarre",
                    manipulacion / 2,
                    True,
                    HIPOTESIS,
                    fuente_manipulacion,
                    "Reparto simétrico por amarre.",
                )
            )
        else:
            fases.append(
                fase("manipulacion", manipulacion, True, REGISTRO, fuente_manipulacion)
            )
    for tarea in ("aproximacion", "indexado_A", "cambios"):
        if auxiliares.get(tarea):
            fases.append(
                fase(
                    tarea,
                    auxiliares[tarea],
                    not centro,
                    HIPOTESIS,
                    f"{origen}/auxiliares_s/{tarea}",
                    "Imputación según ejecución en centro CNC o en puesto manual.",
                )
            )
    if op["proceso_s"]:
        fases.append(
            fase(
                "mecanizado" if centro else "proceso_manual",
                op["proceso_s"],
                not centro,
                REGISTRO,
                f"{origen}/proceso_s",
            )
        )
    if auxiliares["control"]:
        control = reserva(
            "control", auxiliares["control"], f"{origen}/auxiliares_s/control"
        )
        if identificador == "CUL-04":
            control["imputacion_laboratorio"] = "CUL-04"
        fases.append(control)
    if manipulacion and centro:
        descarga = fase(
            "desamarre_y_descarga",
            manipulacion / 2,
            True,
            HIPOTESIS,
            fuente_manipulacion,
            "Reparto simétrico. Ocurre al cerrar el amarre.",
        )
        descarga["fin_de_amarre"] = True
        fases.append(descarga)
    return fases


def cronograma_tapa(op, origen):
    """Ordena las fases de tapa en la base de pieza o cesta que corresponda."""
    bloques = op["desglose_s"]
    fuente = f"{origen}/desglose_s"
    if op["id"] == "TAP-03":
        maniobra = bloques["carga_descarga_4_piezas"] / 2
        origen_maniobra = f"{fuente}/carga_descarga_4_piezas"
        fases = [
            fase(
                "carga_cesta",
                maniobra,
                True,
                HIPOTESIS,
                origen_maniobra,
                "Reparto simétrico de la maniobra de cesta.",
            )
        ]
        fases.extend(
            fase(tarea, bloques[tarea], False, REGISTRO, f"{fuente}/{tarea}")
            for tarea in ("lavado", "aclarado", "drenaje", "secado")
        )
        fases.append(
            fase(
                "descarga_cesta",
                maniobra,
                True,
                HIPOTESIS,
                origen_maniobra,
                "Reparto simétrico de la maniobra de cesta.",
            )
        )
        return fases

    orden = {
        "TAP-R": ("manipulacion", "visual_trazabilidad", "medicion"),
        "TAP-02": (
            "manipulacion",
            "bocas_14_a_2_5_s",
            "cambios",
            "contorno",
            "aspiracion",
            "visual",
        ),
        "TAP-04": (
            "visual",
            "referencias_plano",
            "diametros_7_a_4_s",
            "rugosidad",
            "manipulacion_identificacion_proteccion",
        ),
    }[op["id"]]
    return [
        fase(
            tarea,
            bloques[tarea],
            True,
            REGISTRO,
            f"{fuente}/{tarea}",
            "Posición estimada de los bloques agregados.",
        )
        for tarea in orden
    ]


def cronograma_tap01(tapa, escenario):
    """Intercala intervenciones con las cinco trayectorias del ciclo preliminar."""
    mecanizado = tapa["mecanizado_preliminar"]
    bloques = mecanizado["bloques_s"]
    fuente = f"{TAP}#/mecanizado_preliminar/bloques_s"
    fuente_e = f"{TAP}#/comparativa_escenarios_TAP_01/{escenario}"
    maniobra = bloques["manual_seis_intervenciones_originales"] / 6
    retorno = bloques["retorno_barra_y_reglaje_a_8"]
    ajuste = bloques["ajuste_a_9_6"]
    cambio = bloques["cambio_a_fresa"]

    def manual(nombre, segundos, bloque):
        return fase(
            nombre,
            segundos,
            True,
            HIPOTESIS,
            f"{fuente}/{bloque}",
            "Secuencia de maniobras del ciclo de estudio.",
        )

    def atc(nombre):
        return fase(
            nombre,
            12.0,
            False,
            HIPOTESIS,
            fuente_e,
            "Uno de cuatro cambios de conjunto preajustado del escenario 1.",
        )

    def trayectoria(nombre, segundos, fuente_corte):
        return fase(
            nombre,
            segundos,
            False,
            HIPOTESIS,
            fuente_corte,
            "Avance de la trayectoria más su parte de rápidos y reserva. "
            "Los presupuestos comunes se reparten a prorrata del avance.",
        )

    mandrinado = bloques["mandrinado"]
    planeado = bloques["avance_planeado"]
    residual = (
        planeado
        * math.dist(*mecanizado["segmento_tras_traslado_xy_mm"])
        / (mecanizado["longitud_avance_planeado_mm"])
    )
    factor = 1 + (
        bloques["rapidos_incluido_punto_acceso"]
        + bloques["reserva_aceleracion_y_husillo"]
    ) / (mandrinado + planeado)
    diametros = (8, 9.6, 10)
    pasadas = [
        trayectoria(
            f"mandrinado_{diametro:g}",
            mandrinado * diametro / sum(diametros) * factor,
            f"{fuente}/mandrinado",
        )
        for diametro in diametros
    ]
    maniobras = "manual_seis_intervenciones_originales"
    fases = [
        manual("carga_y_amarre_JA", maniobra, maniobras),
        manual(
            "verificacion_referencias",
            bloques["verificacion_referencias_manual"],
            "verificacion_referencias_manual",
        ),
        pasadas[0],
    ]
    if escenario == 0:
        fases.extend(
            [
                manual("cambio_de_barra", maniobra, maniobras),
                manual("ajuste_a_9_6", ajuste, "ajuste_a_9_6"),
                pasadas[1],
                manual("ajuste_a_10", maniobra, maniobras),
                pasadas[2],
                manual("cambio_a_fresa", cambio, "cambio_a_fresa"),
            ]
        )
    else:
        fases.extend(
            [
                atc("ATC_a_9_6"),
                pasadas[1],
                atc("ATC_a_10"),
                pasadas[2],
                atc("ATC_a_fresa"),
            ]
        )
    fases.extend(
        [
            manual("cambio_de_apriete_JA_a_JI1", maniobra, maniobras),
            trayectoria(
                "planeado_con_JI1",
                (planeado - residual) * factor,
                f"{fuente}/avance_planeado",
            ),
            manual("traslado_de_apriete_JI1_a_JI2", maniobra, maniobras),
            trayectoria(
                "planeado_residual_con_JI2",
                residual * factor,
                f"{fuente}/avance_planeado",
            ),
            manual("desamarre_y_descarga", maniobra, maniobras),
        ]
    )
    if escenario == 0:
        fases.append(
            manual(
                "retorno_barra_y_reglaje_a_8", retorno, "retorno_barra_y_reglaje_a_8"
            )
        )
        ciclo = mecanizado["ciclo_s"]
    else:
        fases.append(atc("ATC_a_8"))
        ciclo = (
            mecanizado["ciclo_s"]
            - (2 * maniobra + ajuste + cambio + retorno)
            + 4 * 12.0
        )
    return fases, ciclo


def cronograma_ciguenal(op, origen, brida):
    """Distribuye la atención de cigüeñal dentro del ciclo de la operación."""
    identificador = op["op"]
    proceso = op["proceso_s"]
    auxiliares = op["auxiliares_s"]
    atencion = op["operario_s"] * op["piezas_simultaneas"]
    origen_atencion = f"{origen}/operario_s"

    def resto_sin_reserva(segundos, fuente, criterio):
        tramo = fase(
            "tramo_sin_reserva_de_persona",
            segundos,
            False,
            DERIVACION,
            fuente,
            criterio,
        )
        tramo["naturaleza_fisica_indeterminada"] = True
        return tramo

    if identificador in ("OP-10", "OP-120"):
        nombres = {
            "OP-10": "recepcion_end_y_manipulacion_atendida",
            "OP-120": "desbarbado_y_atencion_de_lavado",
        }
        return [
            fase(
                nombres[identificador],
                atencion,
                True,
                REGISTRO,
                origen_atencion,
                "Presupuesto de atención agrupado. Se desconoce su distribución dentro del ciclo.",
            ),
            resto_sin_reserva(
                op["ciclo_estacion_s"] - atencion,
                origen,
                "Diferencia entre ciclo y atención publicada. Su posición es una hipótesis.",
            ),
        ]
    if identificador == "OP-80":
        maniobra = atencion / 2
        return [
            fase(
                "carga_cesta",
                maniobra,
                True,
                HIPOTESIS,
                origen_atencion,
                "Reparto simétrico de la reserva íntegra durante las maniobras de cesta.",
            ),
            fase(
                "subida_y_meseta_de_revenido",
                proceso,
                False,
                REGISTRO,
                f"{origen}/proceso_s",
            ),
            fase(
                "descarga_cesta",
                maniobra,
                True,
                HIPOTESIS,
                origen_atencion,
                "Reparto simétrico. El enfriamiento exterior queda fuera del horno.",
            ),
        ]
    if identificador == "OP-140":
        desglose = op["desglose_proceso_s"]
        control = fase(
            "control_final_y_proteccion",
            desglose["resto_control_final_y_proteccion"],
            True,
            REGISTRO,
            f"{origen}/desglose_proceso_s/resto_control_final_y_proteccion",
            "Atención imputada en el total de la ruta, pendiente de deslindar del laboratorio.",
        )
        control["imputacion_laboratorio"] = "OP-140"
        return [
            fase(
                "control_paso_y_aspecto_de_brida",
                desglose["control_paso_brida"],
                True,
                REGISTRO,
                f"{BRIDA}#/auxiliares_hipotesis/control_pasante_visual_diez_agujeros_s",
            ),
            control,
            fase(
                "manipulacion_y_cierre",
                auxiliares,
                True,
                HIPOTESIS,
                f"{origen}/auxiliares_s",
                "Imputación al cierre de ciclo para ordenar el bloque de auxiliares.",
            ),
        ]

    fases = []
    carga = atencion / 2
    if identificador == "OP-30":
        carga = atencion
    if identificador == "OP-50":
        carga = 0
    if carga:
        fases.append(
            fase(
                "carga_y_atencion_inicial",
                carga,
                True,
                HIPOTESIS,
                origen_atencion,
                "Reparto inicial y final por simetría, ajustado en el amarre continuo.",
            )
        )
    if identificador == "OP-110":
        origen_brida = f"{BRIDA}#/auxiliares_hipotesis"
        posicionado = brida["posicion_aproximacion_retirada_s_por_agujero"] * 10
        cambio = brida["cambio_herramienta_s"]
        fases.extend(
            [
                fase(
                    "cambio_herramienta",
                    cambio,
                    False,
                    HIPOTESIS,
                    f"{origen_brida}/cambio_herramienta_s",
                    "Se modela como cambio ejecutado por el centro de mecanizado.",
                ),
                fase(
                    "posicionado_aproximacion_retirada",
                    posicionado,
                    False,
                    DERIVACION,
                    f"{origen_brida}/posicion_aproximacion_retirada_s_por_agujero",
                    "Diez posiciones con tiempo agregado de indexado y aproximación.",
                ),
            ]
        )
        auxiliares -= posicionado + cambio
    if auxiliares > atencion:
        fases.append(
            resto_sin_reserva(
                auxiliares - atencion,
                f"{origen}/auxiliares_s",
                "Auxiliares que exceden la atención imputada. Orden de estudio.",
            )
        )
    fases.append(
        fase(
            "proceso_de_estacion",
            proceso,
            False,
            HIPOTESIS,
            f"{origen}/proceso_s",
            "Se reserva personal en las maniobras imputadas y se libera durante este proceso.",
        )
    )
    if atencion > carga:
        fases.append(
            fase(
                "atencion_final_y_descarga",
                atencion - carga,
                True,
                HIPOTESIS,
                origen_atencion,
                "Reparto inicial y final por simetría, ajustado en el amarre continuo.",
            )
        )
    return fases


def operacion(
    familia,
    identificador,
    recurso,
    piezas,
    fases,
    ciclo,
    origen,
    grupo,
    *,
    manual_s_pieza=None,
    escenario=None,
    ciclo_publicado=None,
):
    """Reúne las fases de una operación y conserva el residuo de redondeo."""
    base = "pieza" if piezas == 1 else "cesta"
    resultado = {
        "familia": familia,
        "operacion": identificador,
        "recurso": recurso,
        "escenario": escenario,
        "grupo_preparacion": grupo,
        "suboperacion_motor": identificador,
        "base_pieza_o_lote": base,
        "piezas_base": piezas,
        "fuente": origen,
        "ciclo_objetivo_s": ciclo,
        "atencion_publicada_s_pieza": manual_s_pieza,
        "fases": [
            dict(tramo, orden=i, base_pieza_o_lote=base, piezas_base=piezas)
            for i, tramo in enumerate(fases, start=1)
        ],
    }
    if ciclo_publicado is not None:
        resultado["ciclo_publicado_s"] = ciclo_publicado
        resultado["residuo_redondeo_s"] = ciclo_publicado - ciclo
    return resultado


def auditoria_tapa(
    datos_auditoria, entradas_anuales, equipo, campo_duracion, campo_frecuencia
):
    """Convierte duración y frecuencia de muestreo en carga equivalente de equipo."""
    duracion = datos_auditoria[campo_duracion]
    frecuencia = datos_auditoria[campo_frecuencia]
    equivalente = duracion / frecuencia
    return {
        "familia": "TAP",
        "equipo": equipo,
        "ocupacion_equipo_s_muestra": duracion,
        "frecuencia_piezas_por_muestra": frecuencia,
        "ocupacion_equivalente_s_pieza": equivalente,
        "carga_equipo_h_anuales": equivalente * entradas_anuales / 3600,
        "atencion_efectiva_s_persona_muestra": None,
        "reserva_sensibilidad_s_persona_muestra": duracion,
        "disparador": "Al completar cada intervalo de piezas elegibles desde contador cero.",
        "estado_imputacion": "fuera_del_ciclo_de_estacion",
        "fuente": AUDITORIA_TAPA,
    }


def deslindar_laboratorio(tapa):
    """Separa la auditoría de laboratorio de la carga en las estaciones."""
    presupuesto = tapa["auditoria_compartida_hipotesis"]
    entradas = tapa["escenarios"][0]["entradas_anuales"]
    auditorias = [
        auditoria_tapa(
            presupuesto, entradas, "CMM", "cmm_s_por_muestra", "frecuencia_cmm_piezas"
        ),
        auditoria_tapa(
            presupuesto,
            entradas,
            "extraccion_ISO_16232",
            "extraccion_s_por_muestra",
            "frecuencia_extraccion_piezas",
        ),
    ]
    for (
        familia,
        equipo,
        operacion_origen,
        disparador,
        intervalo_documental,
        fuente,
        imputacion,
    ) in (
        (
            "CUL",
            "CMM",
            "CUL-04",
            "Frecuencia por determinar.",
            None,
            FUENTE_CUL04,
            "CUL-04",
        ),
        (
            "CUL",
            "extraccion_ISO_16232",
            "CUL-04",
            "Por muestreo tras el lavado.",
            None,
            FUENTE_CUL04,
            "CUL-04",
        ),
        (
            "CIG",
            "CMM",
            "OP-110",
            "Brida: primera pieza de cada lote y cada 20 piezas.",
            20,
            FICHAS_CIG,
            "OP-140",
        ),
        (
            "CIG",
            "extraccion_ISO_16232",
            "OP-120",
            "PC-CIG-7: por lote tras el lavado.",
            None,
            FICHAS_CIG,
            "OP-140",
        ),
    ):
        auditorias.append(
            {
                "familia": familia,
                "equipo": equipo,
                "operacion_origen": operacion_origen,
                "disparador": disparador,
                "frecuencia_piezas_por_muestra": None,
                "intervalo_muestreo_documental_piezas": intervalo_documental,
                "ocupacion_equipo_s_muestra": None,
                "ocupacion_equivalente_s_pieza": None,
                "carga_equipo_h_anuales": None,
                "atencion_efectiva_s_persona_muestra": None,
                "estado_imputacion": "pendiente_de_reparto",
                "imputacion_laboratorio": imputacion,
                "fuente": fuente,
            }
        )
    auditorias[0]["operacion_origen"] = "TAP-04"
    auditorias[1]["operacion_origen"] = "TAP-03"
    subtotal = math.fsum(fila["carga_equipo_h_anuales"] for fila in auditorias[:2])
    if round(subtotal, 1) != presupuesto["total_laboratorio_horas_anuales"]:
        raise ValueError(
            "El subtotal de carga de equipo de tapa no concilia con su balance"
        )
    return {
        "bloque": "SUP-03",
        "entradas_anuales_por_familia": entradas,
        "auditorias": auditorias,
        "imputaciones_en_estacion": {
            "CUL-04": {"fase": "control", "estado": "desglose_indeterminado"},
            "OP-140": {
                "fase": "control_final_y_proteccion",
                "estado": "desglose_indeterminado",
            },
        },
        "subtotal_cuantificado_equipo_h_anuales": subtotal,
        "carga_conjunta_equipo_h_anuales": None,
        "capacidad_libre_acreditada": presupuesto["capacidad_libre_acreditada"],
        "liberacion": {
            "CUL": "Conformidad aplicable en la puerta final de CUL-04.",
            "TAP": "Conformidad aplicable en PC-TAP-5.",
            "CIG": "PC-CIG-8 comprueba la conformidad de las puertas previas y de las auditorías aplicables de brida, limpieza y metalografía.",
            "criterio": "Retener la pieza o lote hasta disponer del resultado. La retención no reserva la estación, el equipo de ensayo ni la persona.",
        },
        "limite_comparticion_extraccion": "Compatibilidad aluminio-acero por verificar mediante segregación o limpieza y blanco entre usos. Sin equipo asignado.",
        "limite_temporal_extraccion": "La estimación agregada no permite separar extracción, filtración, secado ni análisis por equipo o técnico.",
        "criterio_sensibilidad_tapa": "Reserva íntegra de una persona durante la ocupación de cada auditoría como sensibilidad ajena a la carga humana vigente.",
    }


def validar(catalogo):
    """Comprueba unicidad, unidades, conciliación temporal y carga de laboratorio."""
    claves = set()
    imputaciones = {}
    for op in catalogo["operaciones"]:
        clave = op["familia"], op["operacion"], op["escenario"]
        if clave in claves:
            raise ValueError(f"Operación duplicada: {clave}")
        claves.add(clave)
        fases = op["fases"]
        for tramo in fases:
            if "imputacion_laboratorio" in tramo:
                imputacion = tramo["imputacion_laboratorio"]
                if imputacion in imputaciones or imputacion != op["operacion"]:
                    raise ValueError(
                        f"Imputación de laboratorio duplicada o incoherente: {imputacion}"
                    )
                imputaciones[imputacion] = tramo["nombre"]
        ciclo = math.fsum(tramo["duracion_s"] for tramo in fases)
        if not fases or not math.isclose(
            ciclo, op["ciclo_objetivo_s"], rel_tol=0, abs_tol=ABS_TOL_S
        ):
            raise ValueError(f"Las fases no concilian el ciclo de {clave}: {ciclo}")
        if "ciclo_publicado_s" in op and round(ciclo, 3) != op["ciclo_publicado_s"]:
            raise ValueError(f"El ciclo redondeado no concilia para {clave}")
        manual = op["atencion_publicada_s_pieza"]
        if manual is not None:
            atencion = math.fsum(
                tramo["duracion_s"] for tramo in fases if tramo["manual"]
            )
            if not math.isclose(
                atencion / op["piezas_base"], manual, rel_tol=0, abs_tol=ABS_TOL_S
            ):
                raise ValueError(f"La atención no concilia para {clave}: {atencion}")
    for preparacion in catalogo["preparaciones"]:
        ocupacion = math.fsum(tramo["duracion_s"] for tramo in preparacion["fases"])
        if not math.isclose(
            ocupacion, preparacion["preparacion_s_lote"], rel_tol=0, abs_tol=ABS_TOL_S
        ):
            raise ValueError(f"Preparación incoherente: {preparacion['grupo']}")
    laboratorio = catalogo["laboratorio_compartido"]
    esperadas = {
        op: info["fase"] for op, info in laboratorio["imputaciones_en_estacion"].items()
    }
    if imputaciones != esperadas:
        raise ValueError("Las imputaciones de laboratorio no concilian con sus fases")
    horas = []
    for fila in laboratorio["auditorias"]:
        carga = fila["carga_equipo_h_anuales"]
        if carga is None:
            continue
        if fila["estado_imputacion"] != "fuera_del_ciclo_de_estacion":
            raise ValueError(
                "La carga adicional de laboratorio duplicaría un ciclo de estación"
            )
        equivalente = (
            fila["ocupacion_equipo_s_muestra"] / fila["frecuencia_piezas_por_muestra"]
        )
        anual = equivalente * laboratorio["entradas_anuales_por_familia"] / 3600
        if not (
            math.isclose(
                equivalente,
                fila["ocupacion_equivalente_s_pieza"],
                rel_tol=0,
                abs_tol=ABS_TOL_S,
            )
            and math.isclose(anual, carga, rel_tol=0, abs_tol=ABS_TOL_S)
        ):
            raise ValueError(f"Carga de laboratorio incoherente: {fila['equipo']}")
        horas.append(carga)
    if not math.isclose(
        math.fsum(horas),
        laboratorio["subtotal_cuantificado_equipo_h_anuales"],
        rel_tol=0,
        abs_tol=ABS_TOL_S,
    ):
        raise ValueError("Subtotal de laboratorio incoherente")


def calcular():
    """Construye y valida el catálogo con las duraciones y las huellas de entrada."""
    culata, tapa, ciguenal, recuento = (
        datos.load(ruta) for ruta in (CUL, TAP, CIG, RECUENTO)
    )
    lavado = datos.load(LAVADO, pointer="/lavado/culata/tiempos_s")
    brida = datos.load(BRIDA, pointer="/auxiliares_hipotesis")

    _, grupos = filas(culata, tapa, ciguenal, recuento)
    preparaciones = []
    por_operacion = {}
    for familia, grupo, recurso, ids, duracion, lote, _, _, fuente in grupos:
        identificadores = ids.split(", ")
        tramo = reserva("preparacion_del_grupo", duracion, fuente)
        tramo.update(orden=1, base_pieza_o_lote="lote_preparacion", piezas_base=lote)
        preparaciones.append(
            {
                "familia": familia,
                "grupo": grupo,
                "recurso": recurso,
                "operaciones": identificadores,
                "preparacion_s_lote": duracion,
                "piezas_base": lote,
                "atencion_efectiva_s_lote": None,
                "fases": [tramo],
            }
        )
        for identificador in identificadores:
            por_operacion[familia, identificador] = grupo, identificadores

    operaciones = []
    por_amarre = {}
    for i, op in enumerate(culata["operaciones"]):
        origen = f"{CUL}#/operaciones/{i}"
        grupo, ids = por_operacion["CUL", op["id"]]
        fila = operacion(
            "CUL",
            op["id"],
            op["recurso"],
            op["piezas_simultaneas"],
            cronograma_culata(op, origen, lavado),
            op["ocupacion_s_ciclo"],
            origen,
            grupo,
        )
        fila["suboperacion_motor"] = "+".join(ids)
        por_amarre.setdefault(grupo, []).extend(fila["fases"])
        operaciones.append(fila)
    for tramos in por_amarre.values():
        ordenados = sorted(tramos, key=lambda tramo: tramo.get("fin_de_amarre", False))
        for i, tramo in enumerate(ordenados, start=1):
            tramo["orden_en_suboperacion"] = i

    for i, op in enumerate(tapa["operaciones_finales_hipotesis"]):
        identificador = op["id"]
        if identificador == "TAP-02":
            for numero in (0, 1):
                escenario = tapa["comparativa_escenarios_TAP_01"][numero]
                origen = f"{TAP}#/comparativa_escenarios_TAP_01/{numero}"
                fases, ciclo = cronograma_tap01(tapa, numero)
                operaciones.append(
                    operacion(
                        "TAP",
                        "TAP-01",
                        "centro_tapa",
                        1,
                        fases,
                        ciclo,
                        origen,
                        "TAP-01",
                        escenario=f"E{numero}",
                        manual_s_pieza=escenario["manual_s"],
                        ciclo_publicado=escenario["ciclo_s"],
                    )
                )
        origen = f"{TAP}#/operaciones_finales_hipotesis/{i}"
        operaciones.append(
            operacion(
                "TAP",
                identificador,
                op["recurso"],
                op["piezas_ciclo"],
                cronograma_tapa(op, origen),
                op["ciclo_s"],
                origen,
                identificador,
                manual_s_pieza=op["manual_s_pieza"],
            )
        )

    for i, op in enumerate(ciguenal["operaciones"]):
        origen = f"{CIG}#/operaciones/{i}"
        grupo, _ = por_operacion["CIG", op["op"]]
        operaciones.append(
            operacion(
                "CIG",
                op["op"],
                op["recurso"],
                op["piezas_simultaneas"],
                cronograma_ciguenal(op, origen, brida),
                op["ciclo_estacion_s"],
                origen,
                grupo,
                manual_s_pieza=op["operario_s"],
            )
        )

    catalogo = {
        "estado": "hipotesis_academicas_de_fases",
        "escenario_activo_tap01": "E1",
        "escenario_antecedente_tap01": {
            "id": "E0",
            "estado": "antecedente_historico_sin_atc",
            "nota": "Escenario preliminar sin ATC sustituido por E1 (ATC 4 conjuntos) validado bajo VDI 3423 / DES.",
        },
        "criterio": "Las fases en serie ocupan el recurso. El campo manual indica reserva de una persona en el escenario. Las preparaciones y las esperas de formación de cesta quedan fuera de los ciclos.",
        "operaciones": operaciones,
        "preparaciones": preparaciones,
        "laboratorio_compartido": deslindar_laboratorio(tapa),
        "fuentes_sha256": {
            ruta: datos.digest(ruta)
            for ruta in (
                CUL,
                TAP,
                CIG,
                RECUENTO,
                LAVADO,
                BRIDA,
                MECANICA_TAPA,
                OPERACIONES_CULATA,
            )
        },
    }
    validar(catalogo)
    return catalogo


def leer_catalogo():
    """Verifica el contenido de las fases si han cambiado sus fuentes registradas."""
    catalogo = datos.load(DESTINO)
    huellas_distintas = any(
        datos.digest(ruta) != huella for ruta, huella in catalogo["fuentes_sha256"].items()
    )
    if huellas_distintas and not datos.mismo_resultado(catalogo, calcular()):
        raise ValueError("Regenerar el catálogo de fases: cambió su contenido")
    validar(catalogo)
    return catalogo


def main():
    """Genera el catálogo y publica en SQLite sus fases y preparaciones."""
    catalogo = calcular()
    datos.save(DESTINO, catalogo, ensure_ascii=False, indent=2)
    print(
        f"{len(catalogo['operaciones'])} cronogramas y {len(catalogo['preparaciones'])} preparaciones en {DESTINO}"
    )


if __name__ == "__main__":
    main()
