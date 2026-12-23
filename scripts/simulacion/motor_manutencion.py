"""Manutención por cargas completas, con reservas de capacidad y retorno vacío.

El retorno representa un circuito hasta el origen; no se modela el traslado de
un medio entre orígenes distintos. Los nodos no incluidos en plazas son infinitos.
"""

import math
from dataclasses import dataclass, field

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.motor import MotorEstocastico


@dataclass(frozen=True)
class Tramo:
    """Definición de un tramo de manutención entre dos nodos físicos."""

    origen: str
    destino: str
    grupo: str
    carga: int
    ida_s: float
    retorno_s: float
    recogida_s: float = 15
    deposito_s: float = 15
    espera_destino_s: float = 0


@dataclass(eq=False, slots=True)
class _Nodo:
    """Plazas de un nodo físico: se reservan al despachar y se ocupan al entregar."""

    capacidad: int
    reservado: int = 0
    entregado: int = 0
    pico_reservado: int = 0
    pico_entregado: int = 0


@dataclass(eq=False, slots=True)
class _Flota:
    """Medios de un grupo, sin límite si es None, y su uso dentro de la ventana."""

    medios: int | None
    ocupados: int = 0
    uso_s: float = 0.0
    desde: float = 0.0


@dataclass(eq=False, slots=True)
class _Cola:
    """Piezas que esperan un tramo o viajan por él, y lo que han esperado."""

    clave: tuple[str, int, int]  # ``(familia, paso, posición en la cadena)``.
    tramo: Tramo
    flota: _Flota
    recurso: str  # El que alimenta la cadena.
    final: bool  # El tramo entrega en el recurso.
    piezas: list = field(default_factory=list)  # ``(identificador, instante)``.
    en_viaje: int = 0
    agrupando_desde: float | None = None
    estadistica: dict = field(
        default_factory=lambda: {
            "espera_agrupacion_s": 0.0,
            "sin_medio_s": 0.0,
            "sin_destino_s": 0.0,
            "sin_medio_ni_destino_s": 0.0,
            "viajes": 0,
        }
    )

    def __len__(self):
        return len(self.piezas)


# Espera que acumula una carga lista según ``(sin medio libre, cabe en destino)``.
FALTA = {
    (False, True): None,
    (True, True): "sin_medio_s",
    (False, False): "sin_destino_s",
    (True, False): "sin_medio_ni_destino_s",
}


def subir_pico(picos, clave, valor):
    """Guarda en ``picos`` el mayor valor visto de la clave."""
    picos[clave] = max(picos[clave], valor)


def _entero_positivo(n) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 1


class MotorManutencion(MotorEstocastico):
    """Transporte compartido FCFS con reservas atómicas de carga completa.

    Las esperas de las colas se devengan de forma perezosa. Cualquier cambio que
    altere lo que esperan activa ``_por_clasificar`` y, al acabar el evento, se
    revisan los despachos y se cierra el intervalo anterior.
    """

    def __init__(
        self,
        rutas,
        parque,
        politica,
        *,
        cadenas,
        flota,
        plazas,
        ventana,
        traslados=None,
        cola_max=None,
        permitir_ultima_carga_parcial=False,
        **kwargs,
    ):
        """Valida las cadenas y prepara colas y contadores."""
        super().__init__(
            rutas, parque, None, politica, traslados=dict(traslados or {}), **kwargs
        )
        self.cola_max_recurso = dict(cola_max or {})
        self.permitir_ultima_carga_parcial = permitir_ultima_carga_parcial
        self.cadenas = {k: tuple(v) for k, v in cadenas.items()}
        self.ventana = ventana
        self._validar(flota, plazas)
        self.flota = {grupo: _Flota(medios) for grupo, medios in flota.items()}
        self.nodos = {nodo: _Nodo(capacidad) for nodo, capacidad in plazas.items()}
        self.colas = {
            (familia, paso, indice): _Cola(
                (familia, paso, indice),
                tramo,
                self.flota[tramo.grupo],
                rutas[familia][paso].recurso,
                indice + 1 == len(cadena),
            )
            for (familia, paso), cadena in self.cadenas.items()
            for indice, tramo in enumerate(cadena)
        }
        self._colas_listas = set()  # Colas con al menos una carga completa.
        self.en_transito = {}  # pieza -> nodo físico o None; cuenta piezas fuera del motor
        self.en_entrada = {}  # pieza -> plaza retenida hasta empezar el proceso
        self.en_vuelo_hacia = dict.fromkeys(self.recursos, 0)
        self._bloqueos_salida = []
        self._transfiriendo = None
        self._familias_completas: set[str] = set()
        self._por_clasificar = True
        self._ultimo = 0.0
        self._colas_contar: list[tuple[dict, str]] = []
        self._bloqueo = dict.fromkeys(self.recursos, 0.0)
        self._inactividad = dict.fromkeys(self.recursos, 0.0)
        self._hambre_con_carga_sin_medio = dict.fromkeys(self.recursos, 0.0)
        self._esperando_medio: set[str] = set()
        for rec in self.recursos.values():
            rec._inact_libres = rec.libres
            rec._on_inact = self._actualizar_inactividad

    def _validar(self, flota, plazas):
        """Rechaza ventanas, capacidades y cadenas incoherentes con las rutas."""
        if len(self.ventana) != 2 or not 0 <= self.ventana[0] < self.ventana[1]:
            raise ValueError("ventana inválida")
        if not all(map(_entero_positivo, plazas.values())):
            raise ValueError("plazas debe contener capacidades enteras positivas")
        if not all(n is None or _entero_positivo(n) for n in flota.values()):
            raise ValueError("flota debe contener enteros positivos o None")
        for (familia, paso), cadena in self.cadenas.items():
            ruta = self.rutas.get(familia, ())
            if not 0 < paso < len(ruta) or not cadena:
                raise ValueError("cadena sin transición válida")
            anterior = cadena[0].origen
            for tramo in cadena:
                if tramo.grupo not in flota or not _entero_positivo(tramo.carga):
                    raise ValueError("grupo o carga inválidos")
                duraciones = (
                    tramo.ida_s,
                    tramo.retorno_s,
                    tramo.recogida_s,
                    tramo.deposito_s,
                    tramo.espera_destino_s,
                )
                if any(not math.isfinite(t) or t < 0 for t in duraciones):
                    raise ValueError("duración inválida")
                if anterior != tramo.origen:
                    raise ValueError("cadena discontinua")
                anterior = tramo.destino
                if any(
                    plazas.get(nodo, tramo.carga) < tramo.carga
                    for nodo in (tramo.origen, tramo.destino)
                ):
                    raise ValueError("capacidad inferior a carga")
            for nodo, lote, nombre in (
                (cadena[0].origen, ruta[paso - 1].piezas_ciclo, "salida"),
                (cadena[-1].destino, ruta[paso].piezas_ciclo, "proceso"),
            ):
                if plazas.get(nodo, lote) < lote:
                    raise ValueError(f"capacidad inferior al lote de {nombre}")

    def _dt_ventana(self, desde, hasta):
        """Duración del intervalo ``[desde, hasta]`` dentro de la ventana de medida."""
        inicio, fin = self.ventana
        if hasta <= desde or hasta <= inicio or desde >= fin:
            return 0.0
        return min(hasta, fin) - max(desde, inicio)

    def _actualizar_inactividad(self, recurso, nuevo):
        """Devenga la inactividad (y hambre por falta de medio) solo cuando cambia el recurso."""
        if recurso._inact_libres:
            t_lib = (
                self._dt_ventana(recurso._inact_desde, self.ahora)
                * recurso._inact_libres
            )
            self._inactividad[recurso.nombre] += t_lib
            if recurso.nombre in self._esperando_medio:
                self._hambre_con_carga_sin_medio[recurso.nombre] += t_lib
        recurso._inact_libres = nuevo
        recurso._inact_desde = self.ahora

    def _cambiar_ocupados(self, flota, cantidad):
        """Devenga el uso del grupo y suma o resta medios ocupados."""
        flota.uso_s += flota.ocupados * self._dt_ventana(flota.desde, self.ahora)
        flota.desde = self.ahora
        flota.ocupados += cantidad

    def _cerrar_agrupacion(self, cola):
        """Devenga la espera de una cola que aún no reunía su carga."""
        if cola.agrupando_desde is not None:
            cola.estadistica["espera_agrupacion_s"] += self._dt_ventana(
                cola.agrupando_desde, self.ahora
            )
            cola.agrupando_desde = None

    def _cerrar_agrupaciones(self):
        """Cierra todas las esperas de agrupación antes de entrar en vaciado."""
        for cola in self.colas.values():
            self._cerrar_agrupacion(cola)

    def _contar(self):
        """Acumula hasta ahora las esperas de las colas según lo que les falta."""
        if self.ahora > self._ultimo:
            dt = self._dt_ventana(self._ultimo, self.ahora)
            for estadistica, falta in self._colas_contar:
                estadistica[falta] += dt
            self._ultimo = self.ahora

    def _clasificar(self):
        """Lista las colas en juego con su carga y lo que les falta para salir."""
        estados = []
        for cola in self._colas_en_juego():
            carga = self._carga_lista(cola)
            if carga:
                medios = cola.flota.medios
                sin_medio = medios is not None and cola.flota.ocupados >= medios
                falta = FALTA[sin_medio, self._destino_admite(cola, carga)]
            else:
                falta = "espera_agrupacion_s"
            estados.append((cola, carga, falta))
        return estados

    def _fijar_esperas(self, estados):
        """Cierra las esperas anteriores y deja cada cola acumulando lo que le falta."""
        self._contar()
        self._colas_contar = [
            (c.estadistica, falta) for c, _, falta in estados if falta
        ]
        esperando_medio = {
            cola.recurso for cola, _, falta in estados if falta == "sin_medio_s"
        }
        for nombre in self._esperando_medio ^ esperando_medio:
            recurso = self.recursos[nombre]
            self._actualizar_inactividad(recurso, recurso._inact_libres)
        self._esperando_medio = esperando_medio

    def _objetivo_llegadas_actual(self, familia):
        """Devuelve el total de entradas comprometidas en la etapa actual de calendario."""
        return self._total_llegadas.get(familia, 0)

    def _admision_completa(self, familia):
        """Indica si la familia ya admitió todas las piezas de la etapa de calendario.

        Mientras no lo esté quedan piezas aguas arriba y ninguna carga parcial es la
        última; comprobarlo antes evita recorrer el estado en cada evento.
        """
        return (
            0
            < self._objetivo_llegadas_actual(familia)
            <= (self.creadas_por_familia[familia])
        )

    def _hay_piezas_antes(self, familia, paso, indice=None):
        """Indica si aún quedan piezas de la familia aguas arriba del punto indicado."""
        if familia not in self._familias_completas:
            return True
        limite = (paso, math.inf if indice is None else indice)
        if any(
            (cola.piezas or cola.en_viaje)
            and cola.clave[0] == familia
            and cola.clave[1:] < limite
            for cola in self.colas.values()
        ):
            return True
        for definicion in self.rutas[familia][:paso]:
            rec = self.recursos[definicion.recurso]
            lotes = [*rec.formando, *rec.cola]
            lotes += [u.trabajo for u in rec.parque if u.trabajo is not None]
            if any(f == familia and p < paso for f, p, *_ in lotes):
                return True
        return any(
            ids and f == familia and p < paso for (f, p), ids in self.en_vuelo.items()
        )

    def _cerrar_lotes_parciales(self):
        """Espera al final del evento para no dividir una transferencia de varias piezas."""
        for familia, ruta in self.rutas.items():
            for paso, definicion in enumerate(ruta):
                clave = (familia, paso)
                recurso = self.recursos[definicion.recurso]
                if (
                    clave in recurso.formando
                    and not self.en_vuelo.get(clave)
                    and not self._hay_piezas_antes(*clave)
                ):
                    self._encolar_lote(
                        recurso, *clave, tuple(recurso.formando.pop(clave))
                    )

    def _carga_lista(self, cola):
        """Piezas del próximo viaje: carga completa o última fracción de la familia."""
        n, carga = len(cola.piezas), cola.tramo.carga
        if n >= carga:
            return carga
        ultima = (
            n
            and self.permitir_ultima_carga_parcial
            and not self._hay_piezas_antes(*cola.clave)
        )
        return n if ultima else 0

    def _cabe(self, nombre, cantidad):
        """Indica si el nodo físico admite reservar la cantidad indicada."""
        nodo = self.nodos.get(nombre)
        return nodo is None or nodo.reservado + cantidad <= nodo.capacidad

    def _admite_recurso(self, recurso, cantidad):
        """Indica si la cola acotada del recurso destino admite la carga más los en vuelo."""
        limite = self.cola_max_recurso.get(recurso)
        return limite is None or (
            self.recursos[recurso].esperando() + self.en_vuelo_hacia[recurso] + cantidad
            <= limite
        )

    def _destino_admite(self, cola, cantidad):
        """Exige plaza en el nodo y, al final de la cadena, en la cola del recurso."""
        return self._cabe(cola.tramo.destino, cantidad) and (
            not cola.final or self._admite_recurso(cola.recurso, cantidad)
        )

    def _salida_admite(self, cola, cantidad):
        """Comprueba el nodo de salida y, en un tramo directo, la cola de destino."""
        if not self._cabe(cola.tramo.origen, cantidad):
            return False
        if not cola.final or cola.recurso not in self.cola_max_recurso:
            return True
        carga = self._carga_lista(cola)
        return not carga or self._admite_recurso(cola.recurso, carga)

    def _reservar(self, nombre, cantidad):
        """Reserva plazas en un nodo físico y actualiza su pico."""
        nodo = self.nodos.get(nombre)
        if nodo is not None:
            self._por_clasificar = True
            nodo.reservado += cantidad
            nodo.pico_reservado = max(nodo.pico_reservado, nodo.reservado)

    def _entregar(self, nombre, cantidad):
        """Registra la entrega física en un nodo y actualiza su pico."""
        nodo = self.nodos.get(nombre)
        if nodo is not None:
            nodo.entregado += cantidad
            nodo.pico_entregado = max(nodo.pico_entregado, nodo.entregado)

    def _liberar(self, nombre, cantidad):
        """Libera reserva y ocupación física al retirar piezas de un nodo."""
        nodo = self.nodos.get(nombre)
        if nodo is not None:
            self._por_clasificar = True
            nodo.reservado -= cantidad
            nodo.entregado -= cantidad

    def _crear(self, familia, identificador, instante):
        """Propaga la creación y pasa a vaciado si completa la admisión de la familia."""
        super()._crear(familia, identificador, instante)
        if (
            self.permitir_ultima_carga_parcial
            and familia not in self._familias_completas
            and self._admision_completa(familia)
        ):
            self._por_clasificar = True
            self._cerrar_agrupaciones()
            self._familias_completas.add(familia)

    def _terminar(self, unidad):
        """Finaliza el paso en máquina y bloquea la descarga si el origen o destino está lleno."""
        self._revisar_vaciado()
        familia, paso, piezas, _ = unidad.trabajo
        cola = self.colas.get((familia, paso + 1, 0))
        if cola is None:
            super()._terminar(unidad)
            return
        if not self._salida_admite(cola, len(piezas)):
            unidad.estado = det.BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            self._bloqueos_salida.append(unidad)
            return
        self._reservar(cola.tramo.origen, len(piezas))
        self._entregar(cola.tramo.origen, len(piezas))
        self._transfiriendo = (familia, paso + 1)
        super()._terminar(unidad)
        self._transfiriendo = None

    def _revisar_vaciado(self):
        """Durante el vaciado, cada pieza que avanza puede dejar lista la última carga."""
        if self._familias_completas:
            self._por_clasificar = True

    def _soltar_unidad(self, unidad):
        """Revisa las últimas cargas al liberar la máquina."""
        self._revisar_vaciado()
        super()._soltar_unidad(unidad)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Encola la pieza saliente en el primer tramo de manutención o en el motor base."""
        clave = (familia, paso)
        if self._transfiriendo == clave:
            self.en_transito[familia, identificador] = self.cadenas[clave][0].origen
            self._encolar_tramo((*clave, 0), identificador, self.ahora)
            return
        if paso < len(self.rutas[familia]):
            self._reclasificar_destino(familia, paso)
        super()._entrar(familia, identificador, paso, lista_desde)

    def _aterrizar(self, familia, identificador, paso):
        """Revisa la clasificación de colas al aterrizar un traslado auxiliar."""
        self._revisar_vaciado()
        self._reclasificar_destino(familia, paso)
        super()._aterrizar(familia, identificador, paso)

    def _reclasificar_destino(self, familia, paso):
        """Reclasifica las colas si el recurso del paso tiene la cola acotada."""
        if self.rutas[familia][paso].recurso in self.cola_max_recurso:
            self._por_clasificar = True

    def _entrar_reservado(self, familia, identificador, paso):
        """Ingresa en la cola del recurso una pieza que ya tenía plaza."""
        definicion = self.rutas[familia][paso]
        self._encolar(
            self.recursos[definicion.recurso],
            definicion.piezas_ciclo,
            familia,
            identificador,
            paso,
            self.ahora,
        )

    def _ocupar(self, unidad, familia, paso, piezas):
        """Libera la plaza de entrada retenida por las piezas al comenzar su proceso."""
        if unidad.recurso.nombre in self.cola_max_recurso:
            self._por_clasificar = True
        for identificador, _ in piezas:
            nodo = self.en_entrada.pop((familia, identificador), None)
            if nodo is not None:
                self._liberar(nodo, 1)
        super()._ocupar(unidad, familia, paso, piezas)

    def _colas_en_juego(self):
        """Colas que pueden despachar: las completas y, en vaciado, cualquiera con piezas."""
        if self._familias_completas:
            return [cola for cola in self.colas.values() if cola.piezas]
        return self._colas_listas

    def _activar(self):
        """Descarga máquinas bloqueadas y despacha cargas hasta que ninguna pueda salir."""
        while self._por_clasificar:
            self._por_clasificar = False
            if self._familias_completas:
                self._cerrar_lotes_parciales()
            self._descargar_bloqueadas()
            estados = self._clasificar()
            salidas = [
                (cola.piezas[carga - 1][1], cola.clave, carga)
                for cola, carga, falta in estados
                if falta is None
            ]
            if salidas:
                # Sale antes la carga cuya última pieza lleva más tiempo en cola.
                _, clave, carga = min(salidas)
                self._despachar(clave, self.colas[clave].piezas[:carga])
            elif not self._por_clasificar:
                self._fijar_esperas(estados)

    def _descargar_bloqueadas(self):
        """Descarga las máquinas cuya salida vuelve a tener sitio."""
        for unidad in list(self._bloqueos_salida):
            familia, paso, piezas, _ = unidad.trabajo
            if self._salida_admite(self.colas[familia, paso + 1, 0], len(piezas)):
                self._bloqueo[unidad.recurso.nombre] += self._dt_ventana(
                    unidad.bloqueo_desde, self.ahora
                )
                self._bloqueos_salida.remove(unidad)
                self._desbloquear(unidad)

    def _desbloquear(self, unidad):
        """Imputa el bloqueo de una máquina que retenía su trabajo y termina el paso."""
        espera = self.ahora - unidad.bloqueo_desde
        unidad.recurso.bloqueo_s += espera
        self._imputar_piezas(unidad, espera)
        unidad.estado = det.OCUPADA
        self._terminar(unidad)
        return espera

    def _encolar_tramo(self, clave, identificador, instante):
        """Agrega una pieza a la cola del tramo y detecta si completa una carga."""
        cola = self.colas[clave]
        completa = len(cola.piezas) + 1 == cola.tramo.carga
        if completa or self._familias_completas:
            self._por_clasificar = True
        elif not cola.piezas:
            cola.agrupando_desde = self.ahora
        cola.piezas.append((identificador, instante))
        if completa:
            self._cerrar_agrupacion(cola)
            self._colas_listas.add(cola)

    def _reanudar_agrupacion(self, cola):
        """Vuelve a contar la espera de una cola con piezas pero sin carga completa."""
        if cola.agrupando_desde is None and 0 < len(cola.piezas) < cola.tramo.carga:
            cola.agrupando_desde = self.ahora

    def _despachar(self, clave, carga):
        """Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje."""
        self._por_clasificar = True
        cola = self.colas[clave]
        tramo = cola.tramo
        del cola.piezas[: len(carga)]
        if not cola.piezas:
            self._cerrar_agrupacion(cola)
        elif not self._familias_completas:
            self._reanudar_agrupacion(cola)
        if len(cola.piezas) < tramo.carga:
            self._colas_listas.discard(cola)
        cola.en_viaje += len(carga)
        self._reservar(tramo.destino, len(carga))
        if cola.final:
            self.en_vuelo_hacia[cola.recurso] += len(carga)
        self._cambiar_ocupados(cola.flota, 1)
        if self.ventana[0] <= self.ahora < self.ventana[1]:
            cola.estadistica["viajes"] += 1
        ids = [identificador for identificador, _ in carga]
        recogida = self.ahora + tramo.recogida_s
        llegada = recogida + tramo.ida_s + tramo.deposito_s
        vuelta = llegada + tramo.retorno_s + self._tiempo_retornar_extra(tramo)
        self._programar_viaje(recogida, self._recoger_tramo, cola, ids)
        self._programar_viaje(llegada, self._entregar_tramo, cola, ids)
        self._programar_viaje(vuelta, self._retornar_tramo, cola, ids)

    def _programar_viaje(self, instante, accion, cola, ids, clase=det.FIN):
        """Encola un hito del viaje con la prioridad de su primera pieza."""
        familia, paso, _ = cola.clave
        prioridad = (det.RANGO_FAMILIA[familia], ids[0], paso)
        self.programar(instante, clase, prioridad, accion, cola, ids)

    def _tiempo_retornar_extra(self, tramo):
        """Gancho para demoras adicionales en el retorno del medio (p. ej. recarga)."""
        return 0.0

    def _recoger_tramo(self, cola, ids):
        """Libera el nodo origen y pasa las piezas a tránsito activo."""
        self._liberar(cola.tramo.origen, len(ids))
        for ident in ids:
            self.en_transito[cola.clave[0], ident] = None

    def _entregar_tramo(self, cola, ids):
        """Registra entrega física en destino y aplica espera de destino si procede."""
        tramo = cola.tramo
        self._entregar(tramo.destino, len(ids))
        for ident in ids:
            self.en_transito[cola.clave[0], ident] = tramo.destino
        if tramo.espera_destino_s:
            fin = self.ahora + tramo.espera_destino_s
            self._programar_viaje(fin, self._listo_tramo, cola, ids, det.LLEGADA)
        else:
            self._listo_tramo(cola, ids)

    def _listo_tramo(self, cola, ids):
        """Completa la llegada de un lote al siguiente tramo o al recurso destino."""
        self._por_clasificar = True
        cola.en_viaje -= len(ids)
        familia, paso, indice = cola.clave
        if not cola.final:
            for ident in ids:
                self._encolar_tramo((familia, paso, indice + 1), ident, self.ahora)
            return
        self.en_vuelo_hacia[cola.recurso] -= len(ids)
        for ident in ids:
            del self.en_transito[familia, ident]
            # La capacidad reservada se libera al comenzar el proceso.
            self.en_entrada[familia, ident] = cola.tramo.destino
            self._entrar_reservado(familia, ident, paso)

    def _retornar_tramo(self, cola, _ids):
        """Libera el medio de transporte al completar el circuito de retorno."""
        self._por_clasificar = True
        self._cambiar_ocupados(cola.flota, -1)

    def _conservacion(self):
        """Comprueba la conservación total de piezas y la coherencia de ocupación en nodos."""
        total = sum(self.terminadas.values()) + len(self.en_transito)
        for recurso in self.recursos.values():
            total += recurso.esperando()
            total += sum(len(u.trabajo[2]) for u in recurso.parque if u.trabajo)
        if total != self.creadas:
            raise RuntimeError(
                f"No se conservan las piezas: {self.creadas} creadas y {total} contadas"
            )
        self._comprobar_nodos()

    def _comprobar_nodos(self):
        """Comprueba que lo entregado cabe en lo reservado y esto en la capacidad."""
        for nombre, nodo in self.nodos.items():
            if not 0 <= nodo.entregado <= nodo.reservado <= nodo.capacidad:
                raise RuntimeError(f"Ocupación incoherente en {nombre}")

    def resumen_manutencion(self):
        """Devuelve el resumen agregado de viajes, esperas, bloqueos y ocupación de nodos."""
        self._contar()
        self._cerrar_agrupaciones()
        for flota in self.flota.values():
            self._cambiar_ocupados(flota, 0)
        for rec in self.recursos.values():
            self._actualizar_inactividad(rec, rec._inact_libres)
        bloqueo = dict(self._bloqueo)
        for unidad in self._bloqueos_salida:
            bloqueo[unidad.recurso.nombre] += self._dt_ventana(
                unidad.bloqueo_desde, self.ahora
            )
        duracion = self.ventana[1] - self.ventana[0]
        return {
            "tramos": {k: dict(c.estadistica) for k, c in self.colas.items()},
            "bloqueo_s": bloqueo,
            "inactividad_sin_lote_s": dict(self._inactividad),
            "inactividad_con_carga_sin_medio_s": dict(self._hambre_con_carga_sin_medio),
            "flota_ocupacion_s": {g: f.uso_s for g, f in self.flota.items()},
            "flota_utilizacion": {
                g: None if f.medios is None else f.uso_s / (f.medios * duracion)
                for g, f in self.flota.items()
            },
            "pico_reservado": {
                n: nodo.pico_reservado for n, nodo in self.nodos.items()
            },
            "pico_entregado": {
                n: nodo.pico_entregado for n, nodo in self.nodos.items()
            },
            "ocupacion_final": {n: nodo.reservado for n, nodo in self.nodos.items()},
            "piezas_transporte_final": len(self.en_transito),
        }
