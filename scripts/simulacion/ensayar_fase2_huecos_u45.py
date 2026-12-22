"""Fase 2 de los huecos de la simulación de U-45: lista cerrada de 27 años simulados.

Parte del diseño vigente (54,5 pz/h, cov4, reparto mecánico 100 % y bajas) y usa el
margen de la campaña de fiabilidad. Incluye ``referencia`` como base emparejada de
las 3 semillas con la configuración actual (para contrastar el resto de ensayos y
guardar series horarias y colas por familia). Sin opciones solo lista los casos.

    ... ensayar_fase2_huecos_u45.py            # lista los casos, no simula
    ... ensayar_fase2_huecos_u45.py --lanzar   # años completos; reanuda los que falten

Con ``--preagosto`` lista (o lanza) aparte los dos años de avería de 24 h junto al cierre de agosto.
Con ``--cierre``, los ocho que confirman ``OP-20-RES``, la cola real en ALM-ENT y la asignación fija.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed

import almacen_datos as datos
import comprobar_entregas_cliente_u45 as entregas
import comprobar_reposicion_u45 as reposicion
import dimensionar_ajuste_minimo_u45 as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua_u45 as fiab
import piloto_integrado_u45 as piloto
import reparto_u45 as diseno
import simular_cobertura_turno_u45 as cobertura_turno
import validar_plazo_reparto_u45 as plazo
from simulacion_estocastica.motor import ESPERANDO_PERSONAL

DESTINO = "data/fabricacion/resultados/fase2-huecos-u45.json"
DESTINO_PREAGOSTO = "data/fabricacion/resultados/averias-preagosto-u45.json"
DESTINO_CIERRE = "data/fabricacion/resultados/cierre-limitaciones-u45.json"
SEMILLAS = (20263041, 20263019, 20263021)
CRITICA = SEMILLAS[0]

OP20 = "torno_pistas_OP20"
OP60_110 = "centro_taladrado_OP60_110"
SUBZONAS_CUL01 = ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES")
MAQUINAS_AVERIA = {"OP20": OP20, "TAP03": "lavadora_tapa"}
DURACIONES_H = (8, 24, 48)
# Instantes en horas productivas (reloj previo a la pausa de agosto).
# Con 54,5 pz/h, las entradas terminan en 5.568,28 h (CUL/TAP, 303.471 pz) y 5.573,93 h
# (CIG, 303.779 pz). «Cierre» se fija un turno (8 h, menor avería ensayada) antes del
# primer cierre de entradas (≈ 5.560,28 h) para que 8 h, 24 h y 48 h impacten de lleno
# sobre máquinas aún alimentadas (8,28 h restantes en TAP y 13,93 h en CIG).
FIN_LLEGADAS_MIN_H = (
    min(ajuste.criterio_riesgo()["cupos_liberadas"].values()) / fiab.diseno.CADENCIA
)
INSTANTES_H = {
    "mitad": ajuste.HORAS / 2,
    "cierre": round(FIN_LLEGADAS_MIN_H - DURACIONES_H[0], 2),
}
# Inicio (h productivas) de la avería de 24 h que menos margen deja según la respuesta medida en
# «mitad» desplazada a cada hora previa al cierre de agosto (3.480 h).
INICIO_PREAGOSTO_H = {"OP20": 3440.0, "TAP03": 3479.0}
DURACION_PREAGOSTO_H = 24
# Con OP-20-RES: avería de 48 h que acaba al cerrar en agosto con los dos tornos en marcha, y parada
# de un turno mientras la producción pasa a una reserva parada, con el mismo final que la de 24 h.
CASOS_OP20_RES = (
    {"nombre": "48h_con_reserva", "inicio_h": 3432.0, "duracion_h": 48, "tornos": 2},
    {"nombre": "cambio_8h", "inicio_h": 3456.0, "duracion_h": 8},
)
ZONA_FIJA = "CIG_OP30_50_100"
# Una persona por puesto, en el orden de la zona.
TITULAR = {r: i for i, r in enumerate(diseno.ZONAS_CIG[ZONA_FIJA][1])}
RETRABAJOS = (0.005, 0.01, 0.02)
# Una puerta por familia, como (detección, destino) en índices de su ruta, coherente con
# ``ensayar_riesgos_p2`` del piloto y ``docs/rutas-fabricacion.md``:
# - TAP (3 -> 2): PC-TAP-3 devuelve rebaba/defecto leve a TAP-02 (PC-TAP-2 sobre TAP-01 es
#   solo primera pieza tras reajuste, no una tasa continua de 0,5-2 %, por lo que TAP-01 no
#   se carga en este ensayo).
# - CIG (7 -> 6): PC-CIG-6 devuelve tras OP-90 a una segunda pasada en OP-90.
# - CUL (5 -> 4): sin lazo formal en ruta, sigue por analogía a TAP (tras CUL-02 vuelve a él).
PUERTAS = {"CUL": (5, 4), "TAP": (3, 2), "CIG": (7, 6)}
CUARENTENA_S = 1800.0
# En ``MotorPiloto._entrar``, ``tiempo_extra_s`` solo prolonga la cuarentena antes del reingreso
# (40 s = ciclo orientativo 35-45 s de OP-95 condicional fuera del parque base, igual que en
# ``ensayar_riesgos_p2``); la carga de máquina y operario proviene de la segunda pasada completa
# por ``paso_destino``.
EXTRA_S = {"CIG": 40.0}
# Familias del plan preventivo (en su orden) y recursos a los que corresponden sus 79 máquinas.
RECURSOS_PREVENTIVO = (
    ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "centro_tapa"),
    (OP20, "turn_mill_OP30_40_50", OP60_110, "rectificadora_cbn_OP90", "torno_extremos_OP100"),
    ("lavadora_culata", "lavadora_tapa", "desbarbado_lavado_OP120"),
    ("celda_induccion_OP70",),
    ("horno_revenido_OP80",),
    ("equilibradora_OP130",),
)
BLOQUES_TURNO = 4


class MotorAsignacionFija(reposicion.MotorConCola):
    """Una persona en ``OP-30/40/50`` y otra en ``OP-100``.

    Solo ayuda a la otra si su puesto no tiene peticiones o si la titular falta ese turno.
    """

    def _vigente(self, peticion):
        _, nombre, indice, token = peticion
        unidad = self.recursos[nombre].parque[indice]
        return (
            unidad.token == token
            and unidad.estado == piloto.det.OCUPADA
            and unidad.fase_estado == ESPERANDO_PERSONAL
        )

    def _seleccionar_persona(self, grupo, nombre, indice):
        if grupo != ZONA_FIJA:
            return super()._seleccionar_persona(grupo, nombre, indice)
        libres, titular = self.libres[grupo], TITULAR[nombre]
        elegida = titular
        if titular not in libres or titular >= self.presentes[grupo]:
            elegida = 1 - titular
            if titular < self.presentes[grupo] and any(
                TITULAR[p[1]] == elegida and self._vigente(p) for p in self.peticiones[grupo]
            ):
                return None
        self.libres[grupo] = type(libres)(p for p in libres if p == elegida)
        try:
            return super()._seleccionar_persona(grupo, nombre, indice)
        finally:
            self.libres[grupo] = libres

    def _despachar_personal(self, grupo):
        if grupo != ZONA_FIJA:
            super()._despachar_personal(grupo)
            return
        cola = self.peticiones[grupo]
        for peticion in list(cola):
            solicitud, nombre, indice, _ = peticion
            if not self._vigente(peticion):
                cola.remove(peticion)
                continue
            # Una petición sin persona no retiene a las del otro puesto.
            asignacion = self._seleccionar_persona(grupo, nombre, indice)
            if asignacion is not None:
                cola.remove(peticion)
                self._asignar_persona(grupo, nombre, indice, solicitud, asignacion)


def casos() -> list[dict]:
    """Los 27 casos, en orden de ejecución.

    ``referencia`` ejecuta la base emparejada de las 3 semillas con la configuración actual
    para comparar el resto de ensayos y registrar series horarias y colas por familia.
    """
    lista = [{"ensayo": "referencia", "clave": f"referencia_s{s}", "semilla": s} for s in SEMILLAS]
    lista += [
        {"ensayo": "recorridos", "clave": f"recorridos_{a}_s{s}", "semilla": s, "alcance": a}
        for a in ("op20_op60", "planta")
        for s in SEMILLAS
    ]
    lista += [
        {
            "ensayo": "averia",
            "clave": f"averia_{m}_{d}h_{i}_s{CRITICA}",
            "semilla": CRITICA,
            "maquina": m,
            "duracion_h": d,
            "instante": i,
        }
        for m in MAQUINAS_AVERIA
        for d in DURACIONES_H
        for i in INSTANTES_H
    ]
    lista += [{"ensayo": "preventivo", "clave": f"preventivo_s{s}", "semilla": s} for s in SEMILLAS]
    lista += [
        {"ensayo": "retrabajo", "clave": f"retrabajo_{t:g}_s{CRITICA}", "semilla": CRITICA, "tasa": t}
        for t in RETRABAJOS
    ]
    return lista


def casos_preagosto() -> list[dict]:
    """Los dos años de avería de 24 h junto al cierre de agosto, fuera de los 27 de la Fase 2."""
    return [
        {
            "ensayo": "averia",
            "clave": f"averia_{m}_{DURACION_PREAGOSTO_H}h_preagosto_s{CRITICA}",
            "semilla": CRITICA,
            "maquina": m,
            "duracion_h": DURACION_PREAGOSTO_H,
            "inicio_h": inicio,
        }
        for m, inicio in INICIO_PREAGOSTO_H.items()
    ]


def casos_cierre() -> list[dict]:
    """Ocho años: tres con la cola horaria de ALM-ENT, dos con ``OP-20-RES`` y tres con asignación fija."""
    return [
        *({"ensayo": "referencia", "clave": f"cola_alm_ent_s{s}", "semilla": s} for s in SEMILLAS),
        *(
            {
                "ensayo": "averia",
                "clave": f"averia_OP20_{c['nombre']}_preagosto_s{CRITICA}",
                "semilla": CRITICA,
                "maquina": "OP20",
                **{k: v for k, v in c.items() if k != "nombre"},
            }
            for c in CASOS_OP20_RES
        ),
        *(
            {
                "ensayo": "recorridos",
                "clave": f"asignacion_fija_s{s}",
                "semilla": s,
                "alcance": "planta",
                "asignacion_fija": True,
            }
            for s in SEMILLAS
        ),
    ]


def _centroides_recorridos_planta() -> dict[str, tuple[float, float]]:
    """Centroides reales en U-45 desagregando ``centro_culata`` en sus tres subzonas.

    Para cada subzona ``CUL-01-*`` pondera los bloques por área (equivalente al centroide
    exacto de las 8, 19 y 18 máquinas de 8x8 m en ``geometria_local_cul01.slots_meta``).
    """
    encaje = datos.load(piloto.ENCAJE_COMERCIAL)
    centroides = cobertura_turno._extraer_centroides_u45(encaje)
    elementos = encaje["layouts"]["U-45"]["layout"]["elementos"]
    for subzona in SUBZONAS_CUL01:
        bloques = [
            e
            for e in elementos
            if e.get("canonical_id") == subzona and not e["id"].endswith("-RES")
        ]
        if not bloques:
            raise ValueError(f"No se encontraron bloques en U-45 para {subzona}")
        area = sum(e["ancho_m"] * e["alto_m"] for e in bloques)
        centroides[subzona] = (
            sum((e["x_m"] + e["ancho_m"] / 2.0) * e["ancho_m"] * e["alto_m"] for e in bloques)
            / area,
            sum((e["y_m"] + e["alto_m"] / 2.0) * e["ancho_m"] * e["alto_m"] for e in bloques)
            / area,
        )
    return centroides


def recorridos_enteros(desplazamientos: dict, alcance: str) -> dict:
    """El modelo anda la mitad entre recursos: dobla un par de puestos o toda la planta.

    Con ``alcance == "planta"`` desagrega además ``centro_culata`` en ``CUL-01-BRUTO``,
    ``CUL-01-A`` y ``CUL-01-CIERRES`` usando distancias Manhattan enteras (sin factor 0,5)
    desde el encaje en SQLite, manteniendo la diagonal de 8 m dentro de cada subzona.
    """
    base_dists = desplazamientos["distancias_entre_recursos_m"]
    if alcance != "planta":
        par = {OP20, OP60_110}
        return {
            **desplazamientos,
            "distancias_entre_recursos_m": {
                a: {
                    b: 2 * m if a != b and {a, b} == par else m
                    for b, m in fila.items()
                }
                for a, fila in base_dists.items()
            },
        }
    centroides = _centroides_recorridos_planta()
    otros = [r for r in base_dists if r != "centro_culata"]
    recursos = [*otros, *SUBZONAS_CUL01] if "centro_culata" in base_dists else list(base_dists)
    diag_cul = base_dists.get("centro_culata", {}).get("centro_culata", 8.0)
    dists: dict[str, dict[str, float]] = {}
    for a in recursos:
        fila_a: dict[str, float] = {}
        for b in recursos:
            if a in SUBZONAS_CUL01 or b in SUBZONAS_CUL01:
                if a == b:
                    fila_a[b] = diag_cul
                else:
                    xa, ya = centroides[a]
                    xb, yb = centroides[b]
                    fila_a[b] = round(abs(xa - xb) + abs(ya - yb), 2)
            else:
                m = base_dists[a][b]
                fila_a[b] = m if a == b else 2 * m
        dists[a] = fila_a
    intra = dict(desplazamientos.get("tiempos_intra_celda_s", {}))
    if "centro_culata" in intra:
        for subzona in SUBZONAS_CUL01:
            intra[subzona] = intra["centro_culata"]
    return {
        **desplazamientos,
        "tiempos_intra_celda_s": intra,
        "distancias_entre_recursos_m": dists,
    }


def paradas_preventivo(parque: dict, plan: dict):
    """Todas las horas de turno de cada máquina en paradas repartidas por el año.

    Cada bloque dura como los del modelo (horas de turno anuales / 4 por turno). Las
    unidades de un recurso se desfasan entre sí por igual y ningún bloque pasa del fin
    de año ni cruza la pausa de agosto. Devuelve
    ``(recurso, unidad, hora_productiva, duracion_h)``.
    """
    bloque_h = plan["horas_lv_anuales"] / (ajuste.HORAS / 8 * BLOQUES_TURNO)
    familias = [f for f in plan["familias"] if f["bloque"] == "proceso"]
    pausa_h = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0] / 3600
    recursos_plan = [r for grupo in RECURSOS_PREVENTIVO for r in grupo]
    maquinas = []
    for familia, recursos in zip(familias, RECURSOS_PREVENTIVO, strict=True):
        unidades = [(r, i) for r in recursos for i in range(parque[r])]
        if len(unidades) != familia["unidades"]:
            raise ValueError(f"El parque no coincide con el plan preventivo: {familia['familia']}")
        maquinas += [(r, i, familia["horas_lv_por_unidad_anuales"]) for r, i in unidades]
    paradas = []
    for recurso, unidad, horas in maquinas:
        n = round(horas / bloque_h)
        intervalo, duracion = ajuste.HORAS / n, horas / n
        # Cada recurso empieza en un punto distinto para no apilar el parque.
        desfase = (recursos_plan.index(recurso) + 0.5) / len(recursos_plan)
        fase = (unidad + desfase) / parque[recurso]
        for k in range(n):
            inicio = k * intervalo + fase * (intervalo - duracion)
            if inicio < pausa_h < inicio + duracion:
                inicio = pausa_h - duracion
            paradas.append((recurso, unidad, inicio, duracion))
    return paradas


def opciones_caso(caso: dict, parque: dict) -> dict:
    """Cambios sobre las opciones del motor; ``referencia`` es la base emparejada sin cambios."""
    ensayo = caso["ensayo"]
    pausa = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"]

    def fijadas(paradas, *, preventivo: bool = False):
        return tuple(
            (r, u, piloto._aplicar_pausa(h * 3600.0, pausa), d * 3600.0, True)
            if preventivo
            else (r, u, piloto._aplicar_pausa(h * 3600.0, pausa), d * 3600.0)
            for r, u, h, d in paradas
        )

    if ensayo == "recorridos":
        base = datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
        return {"desplazamientos": recorridos_enteros(base, caso["alcance"])}
    if ensayo == "averia":
        horas = caso["inicio_h"] if "inicio_h" in caso else INSTANTES_H[caso["instante"]]
        recurso = MAQUINAS_AVERIA[caso["maquina"]]
        return {"paradas_fijadas": fijadas([(recurso, 0, horas, caso["duracion_h"])])}
    if ensayo == "preventivo":
        plan = datos.load(piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado")
        cobertura = ajuste._cobertura(fiab.MANTENIMIENTO, fiab.REPARTO_NOMINAL, caso["semilla"])
        # Las horas de máquina pasan a ser paradas con prioridad inferior a averías correctivas;
        # las de vehículos solo ocupan técnico.
        cobertura["preventivo_lv_h"] = plan["horas_lv_anuales"] - plan["horas_proceso_lv_anuales"]
        return {
            "cobertura_mantenimiento": cobertura,
            "paradas_fijadas": fijadas(paradas_preventivo(parque, plan), preventivo=True),
        }
    if ensayo == "retrabajo":
        cada = round(1 / caso["tasa"])
        return {
            "retornos_calidad": tuple(
                piloto.RetornoCalidad(f, d, r, cada, CUARENTENA_S, EXTRA_S.get(f, 0.0))
                for f, (d, r) in PUERTAS.items()
            )
        }
    return {}


def tiempo_parado_s(hechas) -> float:
    """De cada petición al fin de la parada, sin contar dos veces las que se encadenan."""
    tramos, fin_unidad = [], {}
    for recurso, unidad, pedida, fin, _ in sorted(hechas, key=lambda p: p[2]):
        tramos.append(fin - max(pedida, fin_unidad.get((recurso, unidad), pedida)))
        fin_unidad[recurso, unidad] = fin
    return math.fsum(tramos)


def huella_fase2() -> str:
    """SHA-256 de la campaña y de los parámetros propios de la Fase 2."""
    desplazamientos_base = datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
    configuracion = {
        "campana": fiab.huella_configuracion(),
        "desplazamientos": desplazamientos_base,
        "recorridos_planta": recorridos_enteros(desplazamientos_base, "planta")[
            "distancias_entre_recursos_m"
        ],
        "plan_preventivo": datos.load(
            piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado"
        ),
        "recursos_preventivo": RECURSOS_PREVENTIVO,
        "preventivo_prioridad_baja": True,
        "bloques_turno": BLOQUES_TURNO,
        "maquinas_averia": MAQUINAS_AVERIA,
        "duraciones_h": DURACIONES_H,
        "instantes_h": INSTANTES_H,
        "puertas": PUERTAS,
        "cuarentena_s": CUARENTENA_S,
        "extra_s": EXTRA_S,
        "semillas": SEMILLAS,
    }
    texto = json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def simular_caso(caso: dict, opciones: dict | None = None, motor_caso=None, **tarea) -> dict:
    """Un año con la simulación y el margen de la campaña.

    ``opciones`` y ``motor_caso`` sustituyen a los del ensayo y ``tarea`` añade parámetros de la campaña.
    """
    if opciones is None:
        parque = piloto._entradas()[1] if caso["ensayo"] == "preventivo" else None
        opciones = opciones_caso(caso, parque)
    if motor_caso is None:
        motor_caso = MotorAsignacionFija if caso.get("asignacion_fija") else reposicion.MotorConCola
    captura = {}
    correr, motor = piloto._correr, piloto.MotorPiloto

    def espiar(*args, **kwargs):
        resultado = correr(*args, **kwargs)
        captura.update(resumen=resultado[0], fines=resultado[1], pausa=kwargs["pausa_calendario"])
        return resultado

    piloto._correr = espiar
    piloto.MotorPiloto = motor_caso
    try:
        fila = fiab._simular_tarea_worker(
            {
                "bloque": "F2",
                "clave": caso["clave"],
                "reparto": fiab.REPARTO_NOMINAL,
                "semilla": caso["semilla"],
                "opciones": opciones,
                "parque_extra": {OP20: caso["tornos"] - 1} if "tornos" in caso else None,
                **tarea,
            }
        )["fila"]
    except ajuste.ColapsoCierreAgostoError as exc:
        # Es un resultado del caso, no un fallo del programa: se guarda y no se reintenta.
        return {
            "colapso_agosto": True,
            "cumple": False,
            "margen_h": None,
            "deficit_liberadas": None,
            "error": str(exc),
        }
    finally:
        piloto._correr, piloto.MotorPiloto = correr, motor
    fila["cola_horaria_piezas"] = reposicion.cola_horaria(reposicion.MotorConCola.ultimo)
    # Texto único por serie: como lista ocuparía una fila del almacén por hora.
    fila["liberadas_por_hora_pz"] = {
        f: " ".join(map(str, entregas.serie_desde_fines(fines, captura["pausa"], fila["vaciado_agosto_h"])))
        for f, fines in captura["fines"].items()
    }
    pedidas = len(opciones.get("paradas_fijadas", ()))
    if pedidas:
        hechas = captura["resumen"]["paradas_fijadas_hechas"]
        if len(hechas) != pedidas:
            raise RuntimeError(f"{caso['clave']}: {len(hechas)} paradas de {pedidas}")
        fila["paradas_fijadas"] = {
            "numero": pedidas,
            "reparacion_h": math.fsum(p[4] for p in hechas) / 3600,
            # Incluye la espera de técnico o de una avería en curso.
            "parada_h": tiempo_parado_s(hechas) / 3600,
        }
    if "retornos_calidad" in opciones:
        fila["retrabajos_por_puerta"] = captura["resumen"]["calidad"]["retrabajos_por_puerta"]
    return fila


def ejecutar(
    lista: list[dict],
    destino: str,
    simular=simular_caso,
    huella: str | None = None,
    bloque: str | None = None,
) -> None:
    """Simula los casos de ``lista`` que falten en ``destino`` y guarda cada uno al terminar.

    Con ``bloque`` los guarda en ``/<bloque>/casos``, sin tocar los demás del documento.
    """
    huella = huella or huella_fase2()
    documento = datos.load(destino) if datos.exists(destino) else {}
    registro = documento.setdefault(bloque, {}) if bloque else documento
    registro.setdefault("casos", {})
    for clave, fila in registro["casos"].items():
        if fila["huella_config"] != huella:
            raise ValueError(f"{clave} se simuló con otra configuración; no se mezcla ni se sobrescribe")
    pendientes = [c for c in lista if c["clave"] not in registro["casos"]]
    print(f"Pendientes: {len(pendientes)}", flush=True)
    if not pendientes:
        return
    guardados = datos.load(fiab.DESTINO, pointer="/bloque_a_nominal_59/casos")
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    contexto = multiprocessing.get_context("spawn")
    afinidad = (
        (nucleos, contexto.Array("b", [1] * len(nucleos)), contexto.Lock())
        if nucleos
        else (None, None, None)
    )
    errores = []
    with ProcessPoolExecutor(
        max_workers=len(nucleos) or ajuste.PROCESOS_MAX,
        mp_context=contexto,
        initializer=fiab._init_worker,
        initargs=afinidad,
    ) as pool:
        futuros = {pool.submit(simular, c): c for c in pendientes}
        for futuro in as_completed(futuros):
            caso = futuros[futuro]
            try:
                fila = futuro.result()
            except Exception as error:  # noqa: BLE001 - no perder los demás casos
                errores.append(f"{caso['clave']}: {error}")
                print("ERROR", errores[-1], flush=True)
                continue
            fila.update(caso=caso, huella_config=huella)
            if caso["ensayo"] == "referencia":
                guardado = guardados[plazo.clave_caso(fiab.REPARTO_NOMINAL, caso["semilla"], True)]
                fila["margen_guardado_h"] = guardado["margen_h"]
                fila["delta_margen_guardado_h"] = (
                    None
                    if fila["margen_h"] is None
                    else fila["margen_h"] - guardado["margen_h"]
                )
            registro["casos"][caso["clave"]] = fila
            datos.save(destino, documento, ensure_ascii=False, indent=2)
            if fila.get("colapso_agosto"):
                print(f"{caso['clave']}: colapso en agosto", flush=True)
            else:
                h_lib = fila.get("h_liberacion_cupo")
                lib_max_h = max(h_lib.values()) if isinstance(h_lib, dict) and h_lib else h_lib
                partes = [f"margen={fila['margen_h']:.2f} h"]
                if lib_max_h is not None:
                    partes.append(f"lib_max={lib_max_h:.2f} h")
                partes.append(f"sin_liberar={sum(fila['deficit_liberadas'].values())}")
                if caso["ensayo"] == "referencia":
                    partes.append(
                        f"(base emparejada; delta_guardado={fila['delta_margen_guardado_h']:+.2f} h)"
                    )
                print(f"{caso['clave']}: {' '.join(partes)}", flush=True)
    if errores:
        raise SystemExit(f"{len(errores)} casos sin simular")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--lanzar", action="store_true", help="simula los años completos")
    parser.add_argument(
        "--preagosto", action="store_true", help="solo las averías de 24 h junto al cierre de agosto"
    )
    parser.add_argument(
        "--cierre", action="store_true", help="solo OP-20-RES, la cola en ALM-ENT y la asignación fija"
    )
    args = parser.parse_args()
    if args.cierre:
        lista, destino = casos_cierre(), DESTINO_CIERRE
    elif args.preagosto:
        lista, destino = casos_preagosto(), DESTINO_PREAGOSTO
    else:
        lista, destino = casos(), DESTINO
    if args.lanzar:
        ejecutar(lista, destino)
        return
    for i, caso in enumerate(lista, 1):
        print(f"{i:2d} {caso['clave']}")
    print(f"{len(lista)} casos; no se ha simulado nada (--lanzar)")


if __name__ == "__main__":
    main()
