"""Diferencias de ingeniería sobre la planta instalada y la ley A996_base."""

import math
from dataclasses import replace

import contrastar_disponibilidad_estocastica as disponibilidad
import piloto_integrado as piloto
from simulador import motor, planta

FIABILIDAD = {"cv_proceso", "cv_preparacion", "mttf_op_s", "mttr_s", "sigma_reparacion"}
CAPACIDADES = {"plazas", "cola_max", "retencion_max", "cargadores_flota", "campanas"}
MAPAS = CAPACIDADES | {"dotacion", "tecnicos", "recarga_flota_pct", "intervalos_s"}


def numero(k, x, *, entero=False, minimo=0, maximo=math.inf):
    if (
        type(x) not in (int, float)
        or (entero and type(x) is not int)
        or not math.isfinite(x)
        or not minimo <= x <= maximo
    ):
        raise ValueError(f"{k} fuera de rango")
    return x


def preparar(cambios):
    if not isinstance(cambios, dict) or cambios.keys() - FIABILIDAD - MAPAS - {
        "retrabajo_cada",
        "lote_reglaje",
        "herramientas",
        "mantenimiento",
        "bajas_turnos",
    }:
        raise ValueError("Parámetro de ingeniería desconocido")
    nominal = planta.entradas()[3]
    for k in MAPAS & cambios.keys():
        if not isinstance(cambios[k], dict):
            raise TypeError(f"Se necesita un mapa en {k}")
    dotacion = nominal["dotacion"].copy()
    for g, n in cambios.get("dotacion", {}).items():
        if g not in dotacion:
            raise ValueError("Grupo desconocido")
        dotacion[g] = numero(g, n, entero=True, minimo=1)
    argumentos = {"dotacion": dotacion}
    if "mantenimiento" in cambios:
        if cambios["mantenimiento"] not in planta.MANTENIMIENTOS:
            raise ValueError("Cobertura desconocida")
        argumentos["mantenimiento"] = cambios["mantenimiento"]
    if "retrabajo_cada" in cambios:
        n = numero("retrabajo_cada", cambios["retrabajo_cada"], entero=True)
        argumentos["retrabajo"] = 1 / n if n else 0
    if "lote_reglaje" in cambios:
        argumentos["lote_reglaje"] = numero("lote_reglaje", cambios["lote_reglaje"], entero=True)
    rutas, parque, takt, o = planta.entradas(**argumentos)
    if "herramientas" in cambios:
        modo = cambios["herramientas"]
        if modo not in ("manual", "larga", "solo_brocas", "nominal"):
            raise ValueError("Alternativa de herramientas desconocida")
        o.update(planta.herramientas(rutas, **({modo: True} if modo != "nominal" else {})))
    cobertura = o["cobertura_mantenimiento"]
    for k in (CAPACIDADES | {"tecnicos", "recarga_flota_pct"}) & cambios.keys():
        base = cobertura["especialidades"] if k == "tecnicos" else o[k]
        if not cambios[k].keys() <= base.keys():
            raise ValueError(f"Clave desconocida en {k}")
        valores = dict(base)
        for g, n in cambios[k].items():
            if k == "recarga_flota_pct":
                valores[g] = numero(k, n, maximo=1)
            else:
                limite = base[g] if k in {"plazas", "cola_max", "retencion_max"} else math.inf
                valores[g] = numero(k, n, entero=True, minimo=1, maximo=limite)
        if k == "tecnicos":
            cobertura["especialidades"] = valores
        else:
            o[k] = valores
    bajas = cambios.get("bajas_turnos", [])
    if not isinstance(bajas, list):
        raise TypeError("Se necesita una lista de bajas por turno")
    for turno in bajas:
        if not isinstance(turno, dict) or not turno.keys() <= dotacion.keys():
            raise ValueError("Grupo de bajas desconocido")
        for g, n in turno.items():
            numero(g, n, entero=True, maximo=dotacion[g] - 1)
    o["bajas_turnos"] = [{"bajas_con_polivalencia": t} for t in bajas]
    for f, t in cambios.get("intervalos_s", {}).items():
        if f not in rutas or not numero(f, t):
            raise ValueError("Cadencia inválida")
    return rutas, parque, takt, o


def politica_a996(parque, cambios):
    esc = disponibilidad.escenario_disponibilidad("A996_base").copy()
    for k in FIABILIDAD & cambios.keys():
        cv = k.startswith("cv_")
        esc[k] = numero(k, cambios[k], maximo=motor.MAX_CV if cv else math.inf)
        if not cv and not esc[k]:
            raise ValueError(f"{k} debe ser positivo")
    return replace(
        disponibilidad._politica_disponibilidad(parque, esc),
        cv_preparacion=esc.get("cv_preparacion", 0),
    )


def flujos(rutas, parque, indice):
    from simulacion_estocastica.muestreo import flujos_rango

    rng = next(flujos_rango(piloto.SEMILLA, indice, indice + 1))
    ciclos, fallos = piloto._flujos_crn(rutas, parque, rng)
    return {
        "rng_ciclos": rng[0],
        "rng_fallos": rng[1],
        "rng_ciclos_por_clave": ciclos,
        "rng_fallos_por_unidad": fallos,
    }
