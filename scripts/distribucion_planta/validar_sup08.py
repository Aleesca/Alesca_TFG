"""Valida SUP-08 (2.400 m², 108 plazas/turno) y los aseos del edificio U-45 frente al
relevo escalonado, la nómina y las rutas peatonales del encaje comercial.

Contrasta además la dotación adoptada cov4 (la base de taller por turno más el
refuerzo de mantenimiento) y su nómina, dentro de la envolvente de diseño.
Requiere `encaje-comercial.json` (rutas a los aseos) y `encaje-espacial-iu.json`
(puestos de oficina por planta) y publica
`data/distribucion-planta/resultados/validacion-sup08.json` en SQLite.
"""

from __future__ import annotations

import math

import almacen_datos as datos
import cuadrante_anual_u45 as cuadrante

DESTINO = "data/distribucion-planta/resultados/validacion-sup08.json"
COBERTURA_TURNO = "data/fabricacion/resultados/cobertura-turno-u45.json"
ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
ENCAJE_ESPACIAL = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
COSTES_LABORAL = "results/costes/costes-laboral-v300000.json"

SUP08_ENVOLVENTE_TURNO = 108
SUP08_DIURNOS = 42
SUP08_EXTERNOS_MIN = 15
SUP08_EXTERNOS_MAX = 20
SUP08_PB_M2 = 960.0
SUP08_P2_M2 = 720.0
SUP08_P3_M2 = 720.0
SUP08_TOTAL_M2 = 2400.0
COMEDOR_PLAZAS_SENTADA = 84
COMEDOR_SENTADAS = 2
COMEDOR_SERVICIOS_MAX = COMEDOR_PLAZAS_SENTADA * COMEDOR_SENTADAS

# Recintos de SUP-08 PB y superficies de estudio por aparato (m²)
AREA_VESTUARIOS_M2 = 230.0
AREA_DUCHAS_M2 = 80.0
AREA_ASEOS_M2 = 80.0
M2_VESTUARIO_PERSONA = 2.0
M2_DUCHA = 4.5
M2_INODORO = 2.5
M2_ACCESIBLE = 4.5
M2_URINARIO = 1.2
M2_LAVABO = 1.5
M2_CIRCULACION_ASEOS = 16.0
FRACCIONES_HOMBRES = {"70H_30M_industrial": 0.70, "50H_50M_paritario": 0.50}
ACCESIBLES_POR_APARATO = 2  # uno por sexo en inodoros y en duchas
# Oficinas y visitas: una cabina accesible en PB para visitas y otra por planta de
# oficinas; las visitas externas se computan en la planta de salas de reunión (P2)
VISITAS_CABINAS_ACCESIBLES_PB = 1
ACCESIBLES_POR_PLANTA_OFICINAS = 1
# Puestos cuya salida exige cobertura: lavado continuo, tratamiento térmico,
# laboratorio y los situados en el extremo noreste
PUESTOS_CON_COBERTURA = ("CUL-03", "OP-70", "OP-80", "SUP-03", "OP-60-110", "SUP-04")
TAQUILLAS_ROTACION = 1.15
# Dotación adoptada cov4: un mantenimiento polivalente más, sin entrega presencial
REFUERZO_COV4_PUESTOS = 1
TORNOS_POR_SENTIDO = 2
PERSONAS_POR_TORNO_MIN = 30

# Relevo: hipótesis de organización del estudio
PAUSA_LEGAL_MIN = 15  # jornada continuada de más de 6 h
ENTREGA_PRESENCIAL = {
    "lavado_continuo_cul03": 2,
    "tratamiento_termico_op70_op80": 1,
    "calidad_lab_sup03": 1,
    "calidad_verificador": 1,
    "coordinador_turno": 1,
    "mant_electrico_cnc": 1,
}
ENTREGA_PRESENCIAL_DIRECTOS = ("lavado_continuo_cul03", "tratamiento_termico_op70_op80")
DESFASES_RELEVO_MIN = (-30, -10, 10, 30)
FASES_MIN = {
    "aparcamiento_a_vestuario": 5,
    "vestuario_entrada": 10,
    "marcha_vestuario_puesto": 4,
    "vestuario_antes_ducha": 5,
    "ducha": 8,
    "vestuario_despues_ducha": 7,
    "vestuario_a_aparcamiento": 5,
}
RECINTOS = ("aparcamiento", "vestuario", "ducha", "marcha", "puesto")

# Criterio de proyecto, sin valor de umbral legal
OBJETIVO_IDA_ASEO_S = 90.0


def aparatos_por_reparto(n_turno: int, fraccion_h: float) -> dict:
    """Aparatos mínimos por sexo (INSST; lavabos y duchas por grupos de diez)."""
    hombres = math.ceil(n_turno * fraccion_h)
    mujeres = n_turno - hombres
    return {
        "hombres": hombres,
        "mujeres": mujeres,
        "inodoros_h": math.ceil(hombres / 25),
        "urinarios_h": math.ceil(hombres / 25),
        "inodoros_m": math.ceil(mujeres / 15),
        "lavabos_h": math.ceil(hombres / 10),
        "lavabos_m": math.ceil(mujeres / 10),
        "duchas_h": math.ceil(hombres / 10),
        "duchas_m": math.ceil(mujeres / 10),
        "espejos_minimos": math.ceil(n_turno / 25),
    }


def dotacion_fija(n_turno: int) -> dict:
    """Dotación separada por sexos válida a la vez para todos los repartos."""
    repartos = {
        nombre: aparatos_por_reparto(n_turno, fraccion)
        for nombre, fraccion in FRACCIONES_HOMBRES.items()
    }
    maximos = {
        clave: max(r[clave] for r in repartos.values())
        for clave in (
            "inodoros_h",
            "urinarios_h",
            "inodoros_m",
            "lavabos_h",
            "lavabos_m",
            "duchas_h",
            "duchas_m",
        )
    }
    inodoros = maximos["inodoros_h"] + maximos["inodoros_m"] + ACCESIBLES_POR_APARATO
    lavabos = maximos["lavabos_h"] + maximos["lavabos_m"]
    duchas = maximos["duchas_h"] + maximos["duchas_m"] + ACCESIBLES_POR_APARATO
    area_aseos = round(
        (maximos["inodoros_h"] + maximos["inodoros_m"]) * M2_INODORO
        + ACCESIBLES_POR_APARATO * M2_ACCESIBLE
        + maximos["urinarios_h"] * M2_URINARIO
        + lavabos * M2_LAVABO
        + M2_CIRCULACION_ASEOS,
        1,
    )
    area_duchas = round(duchas * M2_DUCHA, 1)
    # DB-SUA 9: un accesible por cada diez instalados o fracción; en duchas, por vestuario
    accesibles_inodoro_req = math.ceil(inodoros / 10)
    accesibles_ducha_req = math.ceil(
        (max(maximos["duchas_h"], maximos["duchas_m"]) + 1) / 10
    )
    return {
        "base_turno": n_turno,
        "repartos": repartos,
        **maximos,
        "inodoros_accesibles": ACCESIBLES_POR_APARATO,
        "inodoros_accesibles_requeridos": accesibles_inodoro_req,
        "inodoros_total": inodoros,
        "urinarios_total": maximos["urinarios_h"],
        "lavabos_total": lavabos,
        "duchas_total": duchas,
        "duchas_accesibles": ACCESIBLES_POR_APARATO,
        "duchas_accesibles_requeridas_por_vestuario": accesibles_ducha_req,
        "superficie_aseos_requerida_m2": area_aseos,
        "superficie_aseos_disponible_m2": AREA_ASEOS_M2,
        "superficie_duchas_requerida_m2": area_duchas,
        "superficie_duchas_disponible_m2": AREA_DUCHAS_M2,
        "cumple_aseos": area_aseos <= AREA_ASEOS_M2,
        "cumple_duchas": area_duchas <= AREA_DUCHAS_M2,
        "cumple_accesibles": ACCESIBLES_POR_APARATO >= accesibles_inodoro_req
        and ACCESIBLES_POR_APARATO / 2 >= accesibles_ducha_req,
    }


def cabinas_individuales(n_turno: int) -> dict:
    """Alternativa de cabinas completas de uso separado, con un urinario por cabina."""
    repartos = [aparatos_por_reparto(n_turno, f) for f in FRACCIONES_HOMBRES.values()]
    cabinas = max(
        r["inodoros_h"] + r["urinarios_h"] + r["inodoros_m"] for r in repartos
    )
    lavabos = max(r["lavabos_h"] + r["lavabos_m"] for r in repartos)
    accesibles = math.ceil(cabinas / 10)
    lavabos_comunes = max(0, lavabos - cabinas)
    area = round(
        (cabinas - accesibles) * (M2_INODORO + M2_LAVABO)
        + accesibles * (M2_ACCESIBLE + M2_LAVABO)
        + lavabos_comunes * M2_LAVABO
        + M2_CIRCULACION_ASEOS,
        1,
    )
    return {
        "cabinas_total": cabinas,
        "cabinas_accesibles": accesibles,
        "lavabos_comunes": lavabos_comunes,
        "superficie_requerida_m2": area,
        "cumple_superficie": area <= AREA_ASEOS_M2,
        "condicion": "Pendiente confirmar la aplicación de los ratios INSST a cabinas compartidas por uso separado.",
    }


def simular_relevo(
    n_turno: int,
    n_presencial: int,
    solape_min: int,
    desfases: tuple[int, ...] = DESFASES_RELEVO_MIN,
) -> dict:
    """Ocupación por recinto, minuto a minuto, de un cambio de turno (minuto 0)."""
    desde, hasta = -90, 90
    ocupacion = {r: dict.fromkeys(range(desde, hasta), 0) for r in RECINTOS}
    entradas = dict.fromkeys(range(desde, hasta), 0)
    salidas = dict.fromkeys(range(desde, hasta), 0)
    f = FASES_MIN

    def tramo(recinto: str, inicio: int, fin: int) -> None:
        for minuto in range(max(inicio, desde), min(fin, hasta)):
            ocupacion[recinto][minuto] += 1

    for persona in range(n_turno):
        desfase = desfases[persona % len(desfases)]

        # Entrante: solo la entrega presencial llega al puesto antes del saliente.
        puesto = desfase - (solape_min if persona < n_presencial else 0)
        marcha = puesto - f["marcha_vestuario_puesto"]
        vestuario = marcha - f["vestuario_entrada"]
        llegada = vestuario - f["aparcamiento_a_vestuario"]
        tramo("aparcamiento", llegada, vestuario)
        tramo("vestuario", vestuario, marcha)
        tramo("marcha", marcha, puesto)
        tramo("puesto", puesto, hasta)
        entradas[vestuario] += 1

        # Saliente: deja el puesto a la hora de su grupo.
        t = desfase
        tramo("puesto", desde, t)
        for recinto, fase in (
            ("marcha", "marcha_vestuario_puesto"),
            ("vestuario", "vestuario_antes_ducha"),
            ("ducha", "ducha"),
            ("vestuario", "vestuario_despues_ducha"),
        ):
            tramo(recinto, t, t + f[fase])
            t += f[fase]
        salidas[t] += 1
        tramo("aparcamiento", t, t + f["vestuario_a_aparcamiento"])

    minutos = range(desde, hasta)
    punta = {r: max(ocupacion[r].values()) for r in RECINTOS}
    punta["en_taller"] = max(
        ocupacion["puesto"][t] + ocupacion["marcha"][t] for t in minutos
    )
    punta["en_edificio"] = max(
        sum(ocupacion[r][t] for r in RECINTOS if r != "aparcamiento") for t in minutos
    )
    punta["en_recinto_con_aparcamiento"] = max(
        sum(ocupacion[r][t] for r in RECINTOS) for t in minutos
    )
    punta["entradas_por_minuto"] = max(entradas.values())
    punta["salidas_por_minuto"] = max(salidas.values())
    return {
        "personas_por_turno": n_turno,
        "personas_entrega_presencial": n_presencial,
        "desfases_min": list(desfases),
        "punta_simultanea": punta,
        "franjas_5_min": [
            {"minuto": t, **{r: ocupacion[r][t] for r in RECINTOS}}
            for t in range(-60, 61, 5)
        ],
    }


def aseos_oficinas(puestos_por_planta: dict[str, int]) -> dict:
    """Aseos de cada planta de oficinas, con separación por sexos y uno accesible."""
    plantas = {}
    for planta, puestos in puestos_por_planta.items():
        personas = puestos + (SUP08_EXTERNOS_MAX if planta == "P2" else 0)
        repartos = [aparatos_por_reparto(personas, f) for f in FRACCIONES_HOMBRES.values()]
        h, m, urinarios, lavabos_h, lavabos_m = (
            max(r[k] for r in repartos)
            for k in ("inodoros_h", "inodoros_m", "urinarios_h", "lavabos_h", "lavabos_m")
        )
        plantas[planta] = {
            "personas": personas,
            "inodoros": h + m + ACCESIBLES_POR_PLANTA_OFICINAS,
            "inodoros_accesibles": ACCESIBLES_POR_PLANTA_OFICINAS,
            "urinarios": urinarios,
            "lavabos": lavabos_h + lavabos_m,
            "superficie_requerida_m2": round(
                (h + m) * M2_INODORO
                + ACCESIBLES_POR_PLANTA_OFICINAS * M2_ACCESIBLE
                + urinarios * M2_URINARIO
                + (lavabos_h + lavabos_m) * M2_LAVABO
                + M2_CIRCULACION_ASEOS,
                1,
            ),
        }
    return plantas


def inventario_inodoros(dotacion: dict, nucleos: list[dict], oficinas: dict) -> dict:
    """Recuento de inodoros del edificio y aseos accesibles (DB-SUA 9, 1.2.6)."""
    recintos = [
        {"recinto": "SUP-08 PB taller", "uso": "taller", "inodoros": dotacion["inodoros_total"], "accesibles": dotacion["inodoros_accesibles"]},
        *(
            {"recinto": n["id"], "uso": "taller", "inodoros": sum(n["cabinas"].values()), "accesibles": n["cabinas"]["accesibles"]}
            for n in nucleos
        ),
        {"recinto": "SUP-08 PB visitas", "uso": "oficinas_visitas", "inodoros": VISITAS_CABINAS_ACCESIBLES_PB, "accesibles": VISITAS_CABINAS_ACCESIBLES_PB},
        *(
            {"recinto": f"SUP-08 {planta}", "uso": "oficinas_visitas", "inodoros": a["inodoros"], "accesibles": a["inodoros_accesibles"]}
            for planta, a in oficinas.items()
        ),
    ]
    total = sum(r["inodoros"] for r in recintos)
    accesibles = sum(r["accesibles"] for r in recintos)
    requeridos = math.ceil(total / 10)
    return {
        "recintos": recintos,
        "inodoros_por_uso": {
            uso: sum(r["inodoros"] for r in recintos if r["uso"] == uso)
            for uso in ("taller", "oficinas_visitas")
        },
        "inodoros_total": total,
        "accesibles_total": accesibles,
        "accesibles_requeridos": requeridos,
        "cumple": accesibles >= requeridos and all(r["accesibles"] >= 1 for r in recintos),
    }


def requisitos_vestuario(punta: int) -> dict:
    """Superficie de dos vestuarios fijos que admite a la vez ambos repartos."""
    plazas = [math.ceil(punta * f) for f in FRACCIONES_HOMBRES.values()]
    hombres = max(plazas)
    mujeres = max(punta - math.floor(punta * f) for f in FRACCIONES_HOMBRES.values())
    area = round((hombres + mujeres) * M2_VESTUARIO_PERSONA, 1)
    return {
        "punta_simultanea": punta,
        "plazas_vestuario_h": hombres,
        "plazas_vestuario_m": mujeres,
        "superficie_requerida_m2": area,
        "superficie_disponible_m2": AREA_VESTUARIOS_M2,
        "cumple": area <= AREA_VESTUARIOS_M2,
    }


def duchas_por_punta(punta: int) -> int:
    """Duchas que pide la punta del relevo con cada reparto por sexos (grupos de diez)."""
    return max(
        sum(math.ceil(math.ceil(punta * f) / 10) for f in (fraccion, 1.0 - fraccion))
        for fraccion in FRACCIONES_HOMBRES.values()
    )


def superficie_aseos_pb(dotacion: dict) -> float:
    """Superficie de aseos de SUP-08 PB con la cabina accesible de visitas."""
    return round(
        dotacion["superficie_aseos_requerida_m2"]
        + VISITAS_CABINAS_ACCESIBLES_PB * (M2_ACCESIBLE + M2_LAVABO),
        1,
    )


def nomina_con_refuerzo(
    nomina: int, ausencia: float, jornada_h: float, apertura_h: float, puestos_rol: int
) -> int:
    """Nómina con el refuerzo cov4 en su rol de mantenimiento.

    Ese rol no tiene relevo presencial, así que su nómina solo depende de puestos,
    horas abiertas, jornada y ausencias: basta la función de rol del cuadrante.
    """
    antes = cuadrante.nomina_rol(puestos_rol, 0.0, apertura_h, jornada_h, ausencia)
    despues = cuadrante.nomina_rol(
        puestos_rol + REFUERZO_COV4_PUESTOS, 0.0, apertura_h, jornada_h, ausencia
    )
    return nomina + despues["personas_nomina"] - antes["personas_nomina"]


def cumple_tornos(punta: dict) -> bool:
    """Tornos de acceso: la punta de entradas o de salidas por minuto cabe en su capacidad."""
    capacidad = TORNOS_POR_SENTIDO * PERSONAS_POR_TORNO_MIN
    return max(punta["entradas_por_minuto"], punta["salidas_por_minuto"]) <= capacidad


def conciliar_horas(
    cobertura: dict, puestos: dict, p_nom: dict, jornada_h: float, apertura_h: float
) -> dict:
    """Contrasta la pausa y compara solape íntegro y selectivo sin descontar dos veces."""
    reglas = cobertura["reglas_turno"]
    turnos_anuales = apertura_h / reglas["duracion_turno_h"]
    solape_h = reglas["solape_relevo_min"] / 60.0
    directos = puestos["directos"]
    indirectos = puestos["total"] - directos
    n_dir_presencial = sum(ENTREGA_PRESENCIAL[r] for r in ENTREGA_PRESENCIAL_DIRECTOS)
    n_ind_presencial = sum(ENTREGA_PRESENCIAL.values()) - n_dir_presencial
    exceso_dir = p_nom["directos"] * jornada_h - directos * apertura_h
    exceso_ind = (p_nom["total"] - p_nom["directos"]) * jornada_h - (
        indirectos * apertura_h
    )
    return {
        "turnos_anuales": turnos_anuales,
        "pausa": {
            "minimo_legal_min": PAUSA_LEGAL_MIN,
            "operativa_piloto_min": reglas["pausa_reglamentaria_min"],
            "diferencia_min": reglas["pausa_reglamentaria_min"] - PAUSA_LEGAL_MIN,
            "diferencia_anual_h_por_puesto_abierto": round(
                (reglas["pausa_reglamentaria_min"] - PAUSA_LEGAL_MIN)
                / 60.0
                * turnos_anuales,
                1,
            ),
            "criterio": (
                "La pausa queda dentro de la presencia de 8 h y la cubre la dotación "
                "ensayada con oleadas. No se descuenta otra vez de la jornada anual ni "
                "se añade como horas. Su cómputo como tiempo efectivo depende de "
                "convenio o contrato."
            ),
        },
        "relevo": {
            "solape_en_puesto_min": reglas["solape_relevo_min"],
            "solape_integro_directos_h_anuales": round(
                directos * solape_h * turnos_anuales, 1
            ),
            "solape_selectivo_directos_h_anuales": round(
                n_dir_presencial * solape_h * turnos_anuales, 1
            ),
            "solape_selectivo_indirectos_h_anuales": round(
                n_ind_presencial * solape_h * turnos_anuales, 1
            ),
            "exceso_contrato_directos_h_anuales": round(exceso_dir, 1),
            "exceso_contrato_indirectos_h_anuales": round(exceso_ind, 1),
            "cabe_en_exceso_agregado": n_dir_presencial * solape_h * turnos_anuales
            <= exceso_dir
            and n_ind_presencial * solape_h * turnos_anuales <= exceso_ind,
            "alcance": (
                "Comparación anual agregada; no sustituye el cuadrante por función."
            ),
        },
    }


def _proximidad(aseos: dict) -> dict:
    """Resume las rutas del encaje solo con SUP-08 y con los núcleos de taller."""
    rutas = aseos["rutas"]
    criticos = [r for r in rutas if r["grupo_critico"]]
    fuera = [r["origen"] for r in rutas if r["despues"]["ida_s"] > OBJETIVO_IDA_ASEO_S]
    return {
        "criterio_proyecto_ida_max_s": OBJETIVO_IDA_ASEO_S,
        "criterio_legal": "El RD 486/1997 exige proximidad sin fijar distancia.",
        "nucleos": aseos["nucleos"],
        "grupos_criticos_ida_max_antes_s": max(r["antes"]["ida_s"] for r in criticos),
        "grupos_criticos_ida_max_despues_s": max(
            r["despues"]["ida_s"] for r in criticos
        ),
        "todos_ida_max_antes_s": max(r["antes"]["ida_s"] for r in rutas),
        "todos_ida_max_despues_s": max(r["despues"]["ida_s"] for r in rutas),
        "puestos_fuera_de_criterio": fuera,
        "cumple_grupos_criticos": not any(r["origen"] in fuera for r in criticos),
        "cumple_todos_los_puestos": not fuera,
    }


def cobertura_salidas(rutas: list[dict], turnos_anuales: float) -> dict:
    """Relevo de puesto que añade un desplazamiento al aseo por turno, sin el uso."""
    puestos = {}
    for r in rutas:
        if r["origen"] not in PUESTOS_CON_COBERTURA:
            continue
        ida_vuelta = r["despues"]["ida_vuelta_s"]
        puestos[r["origen"]] = {
            "destino": r["destino"],
            "ida_vuelta_solo_sup08_s": r["antes"]["ida_vuelta_s"],
            "ida_vuelta_s": ida_vuelta,
            "relevo_h_anuales": round(ida_vuelta * turnos_anuales / 3600.0, 1),
        }
    return {
        "hipotesis": "Un desplazamiento de ida y vuelta por turno y puesto; no incluye el tiempo de uso.",
        "puestos": puestos,
    }


def calcular() -> dict:
    """Contrasta turnos, aseos, vestuarios, taquillas y accesos de U-45."""
    cobertura = datos.load(COBERTURA_TURNO)
    aseos = datos.load(ENCAJE_COMERCIAL, pointer="/aseos_taller")
    laboral = datos.load(COSTES_LABORAL)
    perfil = cobertura["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    n_operativo = int(perfil["total_taller_por_turno"])
    n_directos = int(perfil["directos_por_turno"])
    n_indirectos = int(perfil["indirectos_por_turno"])
    n_cov4 = n_operativo + REFUERZO_COV4_PUESTOS
    solape = int(cobertura["reglas_turno"]["solape_relevo_min"])
    n_presencial = sum(ENTREGA_PRESENCIAL.values())

    # Relevo: escalonado y selectivo frente a entrega presencial de todos a la vez
    relevo_cov4 = simular_relevo(n_cov4, n_presencial, solape)
    relevo_env = simular_relevo(SUP08_ENVOLVENTE_TURNO, n_presencial, solape)
    completo_env = simular_relevo(
        SUP08_ENVOLVENTE_TURNO, SUP08_ENVOLVENTE_TURNO, solape, (0,)
    )
    punta_env = relevo_env["punta_simultanea"]
    punta_cov4 = relevo_cov4["punta_simultanea"]

    base = laboral["totales_base_a0"]["central"]
    parametros = laboral["parametros_internos_nivel_1"]
    jornada_h = laboral["sensibilidades"]["4_atep_cnae_div25_34_50pct"]["parametros"][
        "jornada_h"
    ]
    apertura_h = parametros["apertura_h_anuales"]
    puestos_mantenimiento = parametros["puestos_turno"]["indirectos"]["mant_polivalente"]

    # Nómina de cada escenario de la base y de las sensibilidades (sin FTE continuo),
    # con su ausencia y su jornada, y con el refuerzo cov4
    casos = {"base_sin_ausencias": (base["total_planta"]["p_nomina"], 0.0, jornada_h)} | {
        nombre: (
            caso["resultados"]["central"]["p_nomina"],
            caso["parametros"]["ausencia_a"],
            caso["parametros"]["jornada_h"],
        )
        for nombre, caso in laboral["sensibilidades"].items()
        if nombre != "5_fte_continuo_sin_redondeo"
    }
    nominas_cov4 = {
        nombre: nomina_con_refuerzo(nomina, ausencia, jornada, apertura_h, puestos_mantenimiento)
        for nombre, (nomina, ausencia, jornada) in casos.items()
    }
    horas = conciliar_horas(
        cobertura,
        {"total": n_cov4, "directos": n_directos},
        {
            "total": nominas_cov4["base_sin_ausencias"],
            "directos": base["subtotal_directo_planta"]["p_nomina"],
        },
        jornada_h,
        apertura_h,
    )

    dotacion = dotacion_fija(SUP08_ENVOLVENTE_TURNO)
    dotacion_cov4 = dotacion_fija(n_cov4)
    bloque_social = next(
        a
        for a in datos.load(ENCAJE_ESPACIAL, pointer="/programa_espacial/apoyos")
        if a["id"] == "SUP-08"
    )
    niveles = {k.split("_")[0]: v for k, v in bloque_social["desglose_plantas"].items()}
    oficinas = aseos_oficinas(
        {p: niveles[p]["puestos_diseno"] for p in ("P2", "P3")}
    )
    for planta, clave in (("P2", "banos_hombres_mujeres_separados_y_pmr_p2"), ("P3", "banos_p3_incluso_pmr")):
        oficinas[planta]["superficie_disponible_m2"] = niveles[planta]["usos_y_m2"][clave]
    inventario = inventario_inodoros(dotacion, aseos["nucleos"], oficinas)
    vestuarios = requisitos_vestuario(punta_env["vestuario"])
    vestuarios_completo = requisitos_vestuario(
        completo_env["punta_simultanea"]["vestuario"]
    )
    vestuarios_cov4 = requisitos_vestuario(punta_cov4["vestuario"])

    taquillas_cov4 = math.ceil(3 * n_cov4 * TAQUILLAS_ROTACION)
    taquillas_diseno = math.ceil(3 * SUP08_ENVOLVENTE_TURNO * TAQUILLAS_ROTACION)
    nomina_max = max(nominas_cov4.values())
    taquillas = {
        "cov4": taquillas_cov4,
        "diseno": taquillas_diseno,
        "nomina_cov4_por_escenario": nominas_cov4,
        "nomina_maxima_cov4": nomina_max,
        "sin_cubrir_con_cov4": max(0, nomina_max - taquillas_cov4),
        "sin_cubrir_con_diseno": max(0, nomina_max - taquillas_diseno),
        "cumple_cov4": nomina_max <= taquillas_cov4,
        "cumple_diseno": nomina_max <= taquillas_diseno,
    }

    comensales_cov4 = n_cov4 + SUP08_DIURNOS
    comensales_diseno = SUP08_ENVOLVENTE_TURNO + SUP08_DIURNOS

    accesos = {
        "tornos_bidireccionales_por_sentido": TORNOS_POR_SENTIDO,
        "capacidad_personas_min_por_sentido": TORNOS_POR_SENTIDO * PERSONAS_POR_TORNO_MIN,
        "punta_entradas_por_minuto": punta_env["entradas_por_minuto"],
        "punta_salidas_por_minuto": punta_env["salidas_por_minuto"],
        "cumple": cumple_tornos(punta_env),
        "cov4": {
            "punta_entradas_por_minuto": punta_cov4["entradas_por_minuto"],
            "punta_salidas_por_minuto": punta_cov4["salidas_por_minuto"],
            "cumple": cumple_tornos(punta_cov4),
        },
    }

    proximidad = _proximidad(aseos)
    marcha_max_s = max(r["antes"]["ida_s"] for r in aseos["rutas"])
    comprobaciones = {
        "plantilla_dentro_de_envolvente": n_cov4 <= SUP08_ENVOLVENTE_TURNO,
        "vestuarios": vestuarios["cumple"],
        "duchas": dotacion["cumple_duchas"]
        and dotacion["duchas_total"] >= duchas_por_punta(punta_env["ducha"]),
        "aseos_sup08": superficie_aseos_pb(dotacion) <= AREA_ASEOS_M2,
        "aseos_oficinas": all(
            a["superficie_requerida_m2"] <= a["superficie_disponible_m2"]
            for a in oficinas.values()
        ),
        "aseos_accesibles": dotacion["cumple_accesibles"] and inventario["cumple"],
        "comedor": comensales_diseno <= COMEDOR_SERVICIOS_MAX,
        "accesos": accesos["cumple"],
        "taquillas_diseno": taquillas["cumple_diseno"],
        "cov4_vestuarios": vestuarios_cov4["cumple"],
        "cov4_duchas": dotacion_cov4["cumple_duchas"]
        and dotacion_cov4["duchas_total"] >= duchas_por_punta(punta_cov4["ducha"]),
        "cov4_aseos": superficie_aseos_pb(dotacion_cov4) <= AREA_ASEOS_M2
        and dotacion_cov4["cumple_accesibles"],
        "cov4_comedor": comensales_cov4 <= COMEDOR_SERVICIOS_MAX,
        "cov4_accesos": accesos["cov4"]["cumple"],
        "nucleo_sin_bloqueo": all(
            sum(n["cabinas"].values()) >= 2
            and n["cabinas"]["accesibles"] >= 1
            and n["superficie_requerida_m2"] <= n["superficie_m2"]
            for n in aseos["nucleos"]
        ),
        "marcha_vestuario_puesto": marcha_max_s
        <= FASES_MIN["marcha_vestuario_puesto"] * 60,
        "proximidad_grupos_criticos": proximidad["cumple_grupos_criticos"],
        "proximidad_todos_los_puestos": proximidad["cumple_todos_los_puestos"],
    }
    incumplimientos = [k for k, v in comprobaciones.items() if not v]
    recintos_sup08 = (
        "plantilla_dentro_de_envolvente",
        "vestuarios",
        "duchas",
        "aseos_sup08",
        "aseos_oficinas",
        "aseos_accesibles",
        "comedor",
        "cov4_vestuarios",
        "cov4_duchas",
        "cov4_aseos",
        "cov4_comedor",
        "cov4_accesos",
    )

    return {
        "estado": "validado" if not incumplimientos else "con_incumplimientos",
        "comprobaciones": comprobaciones,
        "incumplimientos": incumplimientos,
        "requiere_redibujo_sup08": any(k in incumplimientos for k in recintos_sup08),
        "superficie_sup08_m2": {
            "PB": SUP08_PB_M2,
            "P2": SUP08_P2_M2,
            "P3": SUP08_P3_M2,
            "total_construido": SUP08_TOTAL_M2,
        },
        "contraste_plantilla_turno": {
            "envolvente_sup08_por_turno": SUP08_ENVOLVENTE_TURNO,
            "operativo_u45_por_turno": n_operativo,
            "operativo_directos": n_directos,
            "operativo_indirectos": n_indirectos,
            "refuerzo_cov4_puestos": REFUERZO_COV4_PUESTOS,
            "adoptada_cov4_por_turno": n_cov4,
            "holgura_plazas_por_turno": SUP08_ENVOLVENTE_TURNO - n_cov4,
            "diurnos_oficina": SUP08_DIURNOS,
            "externos_visitas": [SUP08_EXTERNOS_MIN, SUP08_EXTERNOS_MAX],
        },
        "conciliacion_relevo": {
            "organizacion": {
                "entrega_presencial": ENTREGA_PRESENCIAL,
                "resto": "Parte de turno escrito en el puesto y traspaso de incidencias por el coordinador.",
                "grupos_desfase_min": list(DESFASES_RELEVO_MIN),
                "fases_min": FASES_MIN,
                "condicion": "El cambio de ropa se considera fuera de la jornada efectiva.",
            },
            "horas": horas,
            "cov4": relevo_cov4,
            "diseno": relevo_env,
            "diseno_presencial_total_sin_escalonar": completo_env,
        },
        "aforos_y_recintos_pb": {
            "vestuarios": {
                **vestuarios,
                "sin_escalonar": vestuarios_completo,
                "cov4": vestuarios_cov4,
                "normativa": "RD 486/1997 Anexo V (taquilla doble, asientos, separación por sexos); DB-SUA 9 (cabina, aseo y ducha accesibles por vestuario).",
                "cabina_accesible_por_vestuario": 1,
            },
            "taquillas": taquillas,
            "duchas_por_punta_del_relevo": duchas_por_punta(punta_env["ducha"]),
            "duchas_cov4_por_punta_del_relevo": duchas_por_punta(punta_cov4["ducha"]),
            "dotacion_fija_diseno": dotacion,
            "dotacion_fija_cov4": dotacion_cov4,
            "superficie_aseos_pb_con_visitas_m2": superficie_aseos_pb(dotacion),
            "superficie_aseos_pb_cov4_con_visitas_m2": superficie_aseos_pb(dotacion_cov4),
            "aseos_oficinas": oficinas,
            "inventario_inodoros": inventario,
            "alternativa_cabinas_individuales": cabinas_individuales(
                SUP08_ENVOLVENTE_TURNO
            ),
            "alternativa_cabinas_individuales_cov4": cabinas_individuales(n_cov4),
            "comedor_y_office": {
                "superficie_comedor_m2": 180.0,
                "superficie_office_m2": 60.0,
                "plazas_por_sentada": COMEDOR_PLAZAS_SENTADA,
                "sentadas": COMEDOR_SENTADAS,
                "servicios_maximos": COMEDOR_SERVICIOS_MAX,
                "ratio_m2_por_plaza": round(180.0 / COMEDOR_PLAZAS_SENTADA, 2),
                "demanda_punta_mediodia_80pct_cov4": math.ceil(comensales_cov4 * 0.80),
                "demanda_punta_mediodia_100pct_cov4": comensales_cov4,
                "demanda_punta_mediodia_100pct_envolvente": comensales_diseno,
                "cumple": comensales_diseno <= COMEDOR_SERVICIOS_MAX,
                "cumple_cov4": comensales_cov4 <= COMEDOR_SERVICIOS_MAX,
                "potencia_office_max_kw": 20.0,
            },
            "accesos_y_nucleo": {
                "recepcion_m2": 60.0,
                "distribuidor_m2": 200.0,
                "nucleo_vertical_m2": 50.0,
                "botiquin_m2": 20.0,
                **accesos,
            },
        },
        "proximidad_aseos_taller": proximidad,
        "cobertura_salidas_aseo": cobertura_salidas(
            aseos["rutas"], horas["turnos_anuales"]
        ),
    }


def main() -> None:
    """Valida SUP-08 y los aseos de taller y guarda el dictamen en SQLite."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    contraste = res["contraste_plantilla_turno"]
    print(
        f"Guardado {DESTINO} | Adoptada cov4: {contraste['adoptada_cov4_por_turno']}/{contraste['envolvente_sup08_por_turno']} | "
        f"Nómina cov4 máxima: {res['aforos_y_recintos_pb']['taquillas']['nomina_maxima_cov4']} | "
        f"Estado: {res['estado']} | Incumplimientos: {', '.join(res['incumplimientos']) or 'ninguno'}"
    )


if __name__ == "__main__":
    main()
