"""Secuencia de relevos de pausa y cuadrante adicional por competencia U-45."""

import math
from collections import Counter

import almacen_datos as datos
import calcular_costes_laboral as costes
import cuadrante_anual_u45 as cuad
import programacion_turnos_u45 as prog
import reparto_u45 as diseno

DESTINO = "data/fabricacion/resultados/relevistas-pausa-u45.json"
PAUSA = 20
VIAJE = 2
VIAJE_TITULAR = 4
ENTREGA = 2
CAPACIDAD = 7
VENTANA_INICIO = 90
FASES = (
    ("viaje_ida", VIAJE),
    ("entrega_entrada", ENTREGA),
    ("ida_titular", VIAJE_TITULAR),
    ("pausa_titular", PAUSA),
    ("vuelta_titular", VIAJE_TITULAR),
    ("entrega_salida", ENTREGA),
    ("viaje_retorno", VIAJE),
)
SLOT = sum(duracion for _, duracion in FASES)


def grupos_base(roles):
    """Puestos vigentes; las competencias cruzadas son hipótesis por acreditar."""
    d = diseno.DOTACION
    n = lambda r: roles[r]["puestos_turno"]
    return {
        "recepcion_al": (d["recepcion_comun"], "culata"),
        "culata_lavado": (d["CUL"] + d["lavado_culata"], "culata"),
        "tapa": (d["TAP"], "tapa"),
        **{
            g.lower(): (cantidad, "ciguenal")
            for g, (cantidad, _) in diseno.ZONAS_CIG.items()
        },
        "conductores": (n("manutencion"), "manutencion"),
        "mantenimiento_multiespecialidad": (
            sum(n(r) for r in prog.ROLES_MANTENIMIENTO),
            "mant_polivalente",
        ),
        "calidad_laboratorio_verificador": (
            n("calidad_lab_sup03") + n("calidad_verificador"),
            "calidad_lab_sup03",
        ),
        "utillaje_coordinacion": (
            n("utillaje_sup04") + n("coordinador_turno"),
            "coordinador_turno",
        ),
    }


def secuencia(n):
    """Cada bloque incluye viaje, entrega previa, descanso, entrega y retorno."""
    filas = []
    for i in range(n):
        fila = {"titular": i + 1, "relevista": i // CAPACIDAD + 1}
        instante = VENTANA_INICIO + i % CAPACIDAD * SLOT
        for fase, duracion in FASES:
            fila[fase] = [instante, instante + duracion]
            instante += duracion
        filas.append(fila)
    return filas


def calcular(definiciones=None, *, compartir=False):
    laboral = datos.load(cuad.COSTES_LABORAL)
    sup08 = datos.load(cuad.VALIDACION_SUP08)
    escenarios, _ = cuad._calcular_escenarios(laboral, sup08)
    base = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]
    definiciones = grupos_base(base["roles"]) if definiciones is None else definiciones
    if compartir:
        definiciones = {
            k: v
            for k, v in definiciones.items()
            if not k.startswith("cig_") and k not in ("recepcion_al", "culata_lavado")
        }
        definiciones["cig_todas_zonas"] = (
            sum(x[0] for x in diseno.ZONAS_CIG.values()),
            "ciguenal",
        )
        definiciones["culata_lavado_recepcion"] = (
            diseno.DOTACION["CUL"]
            + diseno.DOTACION["lavado_culata"]
            + diseno.DOTACION["recepcion_comun"],
            "culata",
        )
    cal = prog.construir_calendario_anual_2025()
    apertura = laboral["parametros_internos_nivel_1"]["apertura_h_anuales"]
    jornada = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[0]]["parametros"][
        "jornada_h"
    ]
    ausencia = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]["ausencia"]
    unitarios = laboral["coste_unitario_por_grupo_2026"]
    # Encuadre central empleado en el cálculo laboral existente.
    categoria = {rol: grupos[1] for rol, grupos in costes.ENCUADRE.items()}
    grupos = {}
    for grupo, (n, rol) in definiciones.items():
        puestos = math.ceil(n / CAPACIDAD)
        sec = secuencia(n)
        for fila in sec:
            i = fila["titular"]
            if grupo.startswith("culata_lavado"):
                cul, lav = diseno.DOTACION["CUL"], diseno.DOTACION["lavado_culata"]
                prefijo, indice = (
                    ("CUL", i)
                    if i <= cul
                    else (
                        ("LAV", i - cul) if i <= cul + lav else ("REC", i - cul - lav)
                    )
                )
                fila["puesto"] = f"{prefijo}-{indice:02d}"
            elif grupo == "mantenimiento_multiespecialidad":
                fila["puesto"] = (
                    "mecanico",
                    "electrico_cnc",
                    "polivalente_1",
                    "polivalente_2",
                )[i - 1]
            elif grupo == "calidad_laboratorio_verificador":
                fila["puesto"] = ("laboratorio", "verificador")[i - 1]
            elif grupo == "utillaje_coordinacion":
                fila["puesto"] = ("utillaje", "coordinador")[i - 1]
            else:
                fila["puesto"] = f"{grupo}-{i:02d}"
            if grupo == "cig_op70_80_90" and i == 1:
                fila["puesto"] = "termico_OP70_80"
            if grupo == "cig_todas_zonas":
                acumulado = 0
                for zona, (cantidad, _) in diseno.ZONAS_CIG.items():
                    if i <= acumulado + cantidad:
                        fila["puesto"] = (
                            "termico_OP70_80"
                            if zona == "CIG_OP70_80_90" and i == acumulado + 1
                            else f"{zona}-{i - acumulado:02d}"
                        )
                        break
                    acumulado += cantidad
        nominal = cuad.nomina_rol(puestos, 0, apertura, jornada)
        reserva = cuad.nomina_rol(puestos, 0, apertura, jornada, ausencia)
        verificaciones = {}
        # Se reutiliza el programador anual con sus puestos adicionales explícitos.
        etiqueta = "rel_" + grupo
        for nombre, caso in (
            ("sin_ausencias", nominal),
            ("reserva_ausencias", reserva),
        ):
            filas, personas = prog._programar_rol(
                etiqueta,
                puestos,
                caso["personas_nomina"],
                cal,
                subpuestos=[
                    (f"{etiqueta}_{i}", False, etiqueta) for i in range(puestos)
                ],
                competencias=[frozenset({etiqueta})] * caso["personas_nomina"],
            )
            conteos = Counter((x["fecha"], x["turno"]) for x in filas)
            verificaciones[nombre] = {
                "turnos_incompletos": sum(v != puestos for v in conteos.values())
                + 3 * len(cal["fechas_abiertas"])
                - len(conteos),
                "max_horas": max(p["horas_efectivas_h"] for p in personas.values()),
                "min_descanso_diario_h": min(
                    p["descanso_min_entre_jornadas_h"] for p in personas.values()
                ),
                "min_descanso_semanal_h": min(
                    p["descanso_semanal_min_h"] for p in personas.values()
                ),
                "min_vacaciones_dias": min(
                    p["dias_vacaciones_totales"] for p in personas.values()
                ),
                "personas_fuera_limites": sum(
                    p["horas_efectivas_h"] > prog.JORNADA_MAX_H
                    or p["descanso_min_entre_jornadas_h"] < prog.DESCANSO_DIARIO_MIN_H
                    or p["descanso_semanal_min_h"] < prog.DESCANSO_SEMANAL_MIN_H
                    or p["dias_vacaciones_totales"] < prog.VACACIONES_MIN_DIAS
                    for p in personas.values()
                ),
            }
        cat = categoria[rol]
        unit = unitarios[cat]["coste_empresa_anual"]
        grupos[grupo] = {
            "titulares_por_turno": n,
            "relevistas_por_turno": puestos,
            "secuencia_min_desde_inicio": sec,
            "ida_relevista_descanso": [
                VENTANA_INICIO + CAPACIDAD * SLOT,
                VENTANA_INICIO + CAPACIDAD * SLOT + VIAJE_TITULAR,
            ],
            "pausa_relevista": [
                VENTANA_INICIO + CAPACIDAD * SLOT + VIAJE_TITULAR,
                VENTANA_INICIO + CAPACIDAD * SLOT + VIAJE_TITULAR + PAUSA,
            ],
            "vuelta_relevista_descanso": [
                VENTANA_INICIO + CAPACIDAD * SLOT + VIAJE_TITULAR + PAUSA,
                VENTANA_INICIO + CAPACIDAD * SLOT + 2 * VIAJE_TITULAR + PAUSA,
            ],
            "nomina_sin_ausencias": nominal,
            "nomina_reserva_ausencias": reserva,
            "cuadrante_adicional": verificaciones,
            "grupo_coste_central": cat,
            "coste_unitario_eur": unit,
            "incremento_nomina_reserva_eur": round(
                unit * reserva["personas_nomina"], 2
            ),
        }
    coste_base = round(
        sum(
            v["personas_nomina"] * unitarios[categoria[k]]["coste_empresa_anual"]
            for k, v in base["roles"].items()
        ),
        2,
    )
    coste_extra = round(
        sum(g["incremento_nomina_reserva_eur"] for g in grupos.values()), 2
    )
    return {
        "hipotesis": {
            "puestos_directos": sum(diseno.DOTACION.values()),
            "puestos_indirectos_cov4": sum(
                v["puestos_turno"]
                for k, v in base["roles"].items()
                if k not in diseno.PUESTOS_DIRECTOS
            ),
            "conductores_provisionales": base["roles"]["manutencion"]["puestos_turno"],
            "pausa_min": PAUSA,
            "ventana_relevos_min": [VENTANA_INICIO, VENTANA_INICIO + CAPACIDAD * SLOT],
            "viaje_por_sentido_min": VIAJE,
            "viaje_titular_por_sentido_min": VIAJE_TITULAR,
            "entrega_por_sentido_min": ENTREGA,
            "slot_min": SLOT,
            "ausencia_tasa_reserva": ausencia,
            "jornada_anual_h": jornada,
            "horas_turno_incluida_pausa": 8,
            "limite": "Competencias cruzadas, clasificación profesional y tiempos de viaje supuestos; P05 pendiente. Reserva estadística no garantiza cobertura de bajas simultáneas. El cuadrante previo conserva sus reservas y relevos de cambio de turno; no se usan como sustitutos de pausa. El programador computa días no trabajados como disponibles para vacaciones: no prueba la concesión nominativa real.",
        },
        "grupos": grupos,
        "base_nomina": {
            "clave": f"{cuad.DESTINO}#/escenarios/{cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])}",
            "personas": base["total"]["personas_nomina"],
            "coste_anual_central_eur": coste_base,
        },
        "totales": {
            "relevistas_por_turno": sum(
                g["relevistas_por_turno"] for g in grupos.values()
            ),
            "personas_nomina_sin_ausencias": sum(
                g["nomina_sin_ausencias"]["personas_nomina"] for g in grupos.values()
            ),
            "personas_nomina_reserva_ausencias": sum(
                g["nomina_reserva_ausencias"]["personas_nomina"]
                for g in grupos.values()
            ),
            "personas_nomina_total_reserva": base["total"]["personas_nomina"]
            + sum(
                g["nomina_reserva_ausencias"]["personas_nomina"]
                for g in grupos.values()
            ),
            "incremento_coste_anual_reserva_eur": coste_extra,
            "coste_total_anual_central_eur": round(coste_base + coste_extra, 2),
        },
    }


if __name__ == "__main__":
    import json

    resultado = {
        "zonas_separadas": calcular(),
        "polivalencia_ampliada": calcular(compartir=True),
    }
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(json.dumps(resultado, ensure_ascii=False))
