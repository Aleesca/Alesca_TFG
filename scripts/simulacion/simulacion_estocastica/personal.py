"""Ensayo determinista de atención humana con fases y lotes físicos explícitos.

Es un motor acotado de personal: colas de máquina ilimitadas, sin averías,
transporte ni bloqueo de salida. No sustituye al motor productivo estocástico.
Cada Trabajo representa un ciclo físico; ``piezas`` no divide sus duraciones.
La máquina se retiene durante toda la operación, incluida la espera de persona.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import combinations


@dataclass(frozen=True)
class Fase:
    """Define una fase con duración, habilitación, dotación simultánea y fundamento."""

    id: str
    duracion_s: float
    habilitacion: str | None
    fuente_o_hipotesis: str
    personas: int = 1


@dataclass(frozen=True)
class Operacion:
    """Define el recurso, las fases y las reglas de lote y preparación."""

    id: str
    recurso: str
    ciclo_s: float
    fases: tuple[Fase, ...]
    preparacion_s: float = 0
    preparacion_fases: tuple[Fase, ...] = ()
    lote_preparacion: int = 1
    grupo_preparacion: str | None = None
    piezas_ciclo: int = 1


@dataclass(frozen=True)
class Trabajo:
    """Identifica una orden con su ruta, tamaño y momento de llegada."""

    id: str
    ruta: tuple[str, ...]
    llegada_s: float = 0
    piezas: int = 1


@dataclass(frozen=True)
class Persona:
    """Describe las habilitaciones y el calendario de disponibilidad de un operario."""

    id: str
    habilitaciones: frozenset[str]
    # Intervalos absolutos y no repetidos; None significa apertura continua.
    calendario: tuple[tuple[float, float], ...] | None = None


def _numero(valor, nombre, *, cero=False):
    """Exige una magnitud finita y aplica la condición indicada para el cero."""
    if (
        isinstance(valor, bool)
        or not isinstance(valor, int | float)
        or not math.isfinite(valor)
        or (valor < 0 if cero else valor <= 0)
    ):
        raise ValueError(nombre)


def _entero(valor, nombre):
    """Exige un recuento entero positivo y rechaza valores booleanos."""
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
        raise ValueError(nombre)


def _validar(trabajos, operaciones, parque, personas):
    """Comprueba rutas, recursos, fases y disponibilidad de habilitaciones."""
    if not trabajos or not operaciones or not parque:
        raise ValueError("trabajos, operaciones y parque completos obligatorios")
    for nombre, cantidad in parque.items():
        if not nombre:
            raise ValueError("recurso sin identificador")
        _entero(cantidad, "parque")
    for clave, op in operaciones.items():
        if clave != op.id or op.recurso not in parque or not op.fases:
            raise ValueError("operacion incompleta")
        _numero(op.ciclo_s, "ciclo")
        _numero(op.preparacion_s, "preparacion", cero=True)
        _entero(op.lote_preparacion, "lote de preparacion")
        _entero(op.piezas_ciclo, "piezas por ciclo fisico")
        for fases, total in (
            (op.fases, op.ciclo_s),
            (op.preparacion_fases, op.preparacion_s),
        ):
            for fase in fases:
                _numero(fase.duracion_s, "duracion de fase")
                _entero(fase.personas, "personas por fase")
                if (
                    not fase.id
                    or not isinstance(fase.fuente_o_hipotesis, str)
                    or not fase.fuente_o_hipotesis.strip()
                ):
                    raise ValueError("fase sin identificador o procedencia")
                if fase.habilitacion is not None and not fase.habilitacion:
                    raise ValueError("habilitacion vacia")
                if fase.habilitacion is None and fase.personas != 1:
                    raise ValueError("una fase automatica no solicita personas")
            if not math.isclose(sum(f.duracion_s for f in fases), total):
                raise ValueError("fases no concilian con ciclo o preparacion")
    if len({t.id for t in trabajos}) != len(trabajos):
        raise ValueError("identificador de trabajo repetido")
    for trabajo in trabajos:
        _numero(trabajo.llegada_s, "llegada", cero=True)
        _entero(trabajo.piezas, "piezas del lote fisico")
        if not trabajo.id or not trabajo.ruta:
            raise ValueError("trabajo incompleto")
        for clave in trabajo.ruta:
            if clave not in operaciones:
                raise ValueError("operacion de ruta ausente")
            if trabajo.piezas != operaciones[clave].piezas_ciclo:
                raise ValueError("ruta requiere transformar lote fisico explicitamente")
    if len({p.id for p in personas}) != len(personas):
        raise ValueError("persona repetida")
    for persona in personas:
        if not persona.id or not persona.habilitaciones:
            raise ValueError("persona sin identidad o habilitaciones")
        anterior = 0
        for inicio, fin in persona.calendario or ():
            _numero(inicio, "inicio calendario", cero=True)
            _numero(fin, "fin calendario")
            if inicio < anterior or fin <= inicio:
                raise ValueError("calendario desordenado o solapado")
            anterior = fin
    for op in operaciones.values():
        for fase in (*op.fases, *op.preparacion_fases):
            if (
                fase.habilitacion is not None
                and sum(fase.habilitacion in p.habilitaciones for p in personas)
                < fase.personas
            ):
                raise ValueError("dotacion insuficiente para habilitacion requerida")


def _hueco(persona, desde, duracion):
    """Busca el primer inicio que permite completar la fase dentro del calendario."""
    if persona.calendario is None:
        return desde
    for inicio, fin in persona.calendario:
        candidato = max(desde, inicio)
        if candidato + duracion <= fin:
            return candidato
    return math.inf


def _comun(personas, desde, duracion):
    """Primer intervalo común capaz de alojar la fase sin interrumpirla."""
    cursor = desde
    while math.isfinite(cursor):
        siguiente = max(_hueco(p, cursor, duracion) for p in personas)
        if siguiente == cursor:
            return cursor
        cursor = siguiente
    return math.inf


def simular_personal(trabajos, operaciones, parque, personas, *, horizonte_s=None):
    """Vacía llegadas con FCFS entre solicitudes factibles y empate por ID.

    El horizonte solo corta métricas de producción, no descarta llegadas ni
    termina el vaciado. Las fases son no interrumpibles y deben caber completas
    en el calendario de quienes las ejecutan. Operaciones consecutivas sobre
    el mismo recurso conservan la unidad y, por tanto, su amarre.
    """
    trabajos = tuple(trabajos)
    personas = tuple(sorted(personas, key=lambda p: p.id))
    _validar(trabajos, operaciones, parque, personas)
    if horizonte_s is not None:
        _numero(horizonte_s, "horizonte")
    libres = {r: set(range(n)) for r, n in parque.items()}
    ocupadas = set()
    estado = {t.id: {"trabajo": t, "paso": 0, "maquina": None} for t in trabajos}
    pendientes_maquina = []
    pendientes_fase = []
    eventos = []
    secuencia = 0
    traza = []
    terminados = {}
    preparaciones = {}
    vistos = set()
    cola_maquina_s = 0.0
    ahora = 0.0

    def programar(instante, tipo, identificador):
        nonlocal secuencia
        secuencia += 1
        heappush(eventos, (instante, secuencia, tipo, identificador))

    def pedir_operacion(identificador):
        fila = estado[identificador]
        trabajo = fila["trabajo"]
        if fila["paso"] == len(trabajo.ruta):
            terminados[identificador] = ahora
            return
        op = operaciones[trabajo.ruta[fila["paso"]]]
        fila["op"] = op
        if fila["maquina"] is None:
            pendientes_maquina.append((ahora, identificador))
        else:
            preparar(identificador)

    def preparar(identificador):
        fila = estado[identificador]
        op = fila["op"]
        grupo = op.grupo_preparacion or op.id
        # Regla del motor de referencia: campaña por grupo de recurso, no
        # por unidad física. Una ruta contigua no repite el grupo por pieza.
        clave = (op.recurso, grupo)
        visita = (*clave, identificador)
        repeticiones = 0
        if op.preparacion_fases and visita not in vistos:
            contador = preparaciones.get(clave, 0)
            piezas = fila["trabajo"].piezas
            repeticiones = (contador + piezas - 1) // op.lote_preparacion - (
                (contador - 1) // op.lote_preparacion
            )
            preparaciones[clave] = contador + piezas
            vistos.add(visita)
        fila["fases"] = op.preparacion_fases * repeticiones + op.fases
        fila["fase"] = 0
        pendientes_fase.append((ahora, identificador))

    def acabar_fase(identificador):
        fila = estado[identificador]
        ocupadas.difference_update(fila.pop("personas_activas"))
        fila["fase"] += 1
        if fila["fase"] < len(fila["fases"]):
            pendientes_fase.append((ahora, identificador))
            return
        op = fila["op"]
        fila["paso"] += 1
        ruta = fila["trabajo"].ruta
        mismo = (
            fila["paso"] < len(ruta)
            and operaciones[ruta[fila["paso"]]].recurso == op.recurso
        )
        if not mismo:
            libres[op.recurso].add(fila["maquina"])
            fila["maquina"] = None
        pedir_operacion(identificador)

    for trabajo in sorted(trabajos, key=lambda t: (t.llegada_s, t.id)):
        programar(trabajo.llegada_s, "llegada", trabajo.id)
    while eventos or pendientes_fase or pendientes_maquina:
        while eventos and eventos[0][0] <= ahora:
            _instante, _seq, tipo, identificador = heappop(eventos)
            if tipo == "llegada":
                pedir_operacion(identificador)
            else:
                acabar_fase(identificador)
        for llegada, identificador in sorted(pendientes_maquina):
            fila = estado[identificador]
            recurso = fila["op"].recurso
            if libres[recurso]:
                maquina = min(libres[recurso])
                libres[recurso].remove(maquina)
                fila["maquina"] = maquina
                cola_maquina_s += ahora - llegada
                pendientes_maquina.remove((llegada, identificador))
                preparar(identificador)
        siguiente_calendario = math.inf
        for solicitud, identificador in sorted(pendientes_fase):
            fila = estado[identificador]
            fase = fila["fases"][fila["fase"]]
            elegidas = ()
            if fase.habilitacion is not None:
                candidatas = [
                    p
                    for p in personas
                    if p.id not in ocupadas and fase.habilitacion in p.habilitaciones
                ]
                opciones = [
                    (_comun(combo, ahora, fase.duracion_s), tuple(p.id for p in combo))
                    for combo in combinations(candidatas, fase.personas)
                ]
                inicio, elegidas = min(opciones, default=(math.inf, ()))
                if inicio > ahora:
                    siguiente_calendario = min(siguiente_calendario, inicio)
                    continue
            ocupadas.update(elegidas)
            fila["personas_activas"] = elegidas
            fin = ahora + fase.duracion_s
            traza.append(
                {
                    "trabajo": identificador,
                    "operacion": fila["op"].id,
                    "fase": fase.id,
                    "recurso": fila["op"].recurso,
                    "maquina": fila["maquina"],
                    "personas": elegidas,
                    "solicitud_s": solicitud,
                    "inicio_s": ahora,
                    "fin_s": fin,
                    "fuente_o_hipotesis": fase.fuente_o_hipotesis,
                }
            )
            pendientes_fase.remove((solicitud, identificador))
            programar(fin, "fin", identificador)
        siguiente_evento = eventos[0][0] if eventos else math.inf
        siguiente = min(siguiente_evento, siguiente_calendario)
        if not math.isfinite(siguiente):
            if pendientes_fase or pendientes_maquina:
                raise ValueError("calendarios impiden completar las fases pendientes")
            break
        ahora = siguiente
    fin = max(terminados.values())
    corte = fin if horizonte_s is None else horizonte_s
    productos = sum(
        estado[clave]["trabajo"].piezas
        for clave, tiempo in terminados.items()
        if tiempo <= corte
    )
    entradas = sum(t.piezas for t in trabajos if t.llegada_s <= corte)
    manual = sum(
        (fila["fin_s"] - fila["inicio_s"]) * len(fila["personas"]) for fila in traza
    )
    manual_corte = sum(
        max(0, min(fila["fin_s"], corte) - fila["inicio_s"]) * len(fila["personas"])
        for fila in traza
    )
    return {
        "fin_s": fin,
        "piezas_terminadas": sum(t.piezas for t in trabajos),
        "terminados_s": terminados,
        "horizonte_s": corte,
        "productos_horizonte": productos,
        "entradas_horizonte": entradas,
        "wip_horizonte": entradas - productos,
        "caudal_piezas_h": productos * 3600 / corte if corte else 0,
        "trabajo_manual_s": manual,
        "trabajo_manual_horizonte_s": manual_corte,
        "espera_manual_maquina_s": sum(
            fila["inicio_s"] - fila["solicitud_s"] for fila in traza if fila["personas"]
        ),
        "cola_maquina_s": cola_maquina_s,
        "traza": traza,
    }


def buscar_dotacion(
    trabajos, operaciones, parque, habilitaciones, *, minimo=1, maximo, plazo_s
):
    """Enumera un pool homogéneo y devuelve el primero que cumple el plazo.

    No supone monotonía de la política FCFS ni minimiza varios grupos a la vez.
    Todas las pruebas conservan trabajos, fases, parque y llegadas.
    """
    _entero(minimo, "minimo")
    _entero(maximo, "maximo")
    _numero(plazo_s, "plazo")
    if maximo < minimo:
        raise ValueError("rango de dotacion")
    trabajos = tuple(trabajos)
    habilitaciones = frozenset(habilitaciones)
    requeridas = [
        f
        for op in operaciones.values()
        for f in (*op.fases, *op.preparacion_fases)
        if f.habilitacion is not None
    ]
    if any(f.habilitacion not in habilitaciones for f in requeridas):
        raise ValueError("pool sin todas las habilitaciones requeridas")
    simultaneas = max((f.personas for f in requeridas), default=1)
    casos = []
    for cantidad in range(minimo, maximo + 1):
        if cantidad < simultaneas:
            casos.append(
                {
                    "personas": cantidad,
                    "resultado": None,
                    "motivo": "fase exige mas personas simultaneas",
                }
            )
            continue
        personas = [Persona(f"P{i:05d}", habilitaciones) for i in range(cantidad)]
        resultado = simular_personal(
            trabajos, operaciones, parque, personas, horizonte_s=plazo_s
        )
        casos.append({"personas": cantidad, "resultado": resultado})
        if resultado["fin_s"] <= plazo_s:
            return {"dotacion": cantidad, "casos": casos}
    return {"dotacion": None, "casos": casos}
