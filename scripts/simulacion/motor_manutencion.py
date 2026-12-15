"""Manutención por cargas completas, con reservas de capacidad y retorno vacío.

El retorno representa un circuito hasta el origen; no se modela el traslado de
un medio entre orígenes distintos. Los nodos no incluidos en plazas son infinitos.
"""

import math
from dataclasses import dataclass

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


class MotorManutencion(MotorEstocastico):
    """Transporte compartido FCFS con reservas atómicas de carga completa."""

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
        **kwargs,
    ):
        """Inicializa el motor de manutención, valida cadenas y prepara contadores."""
        super().__init__(rutas, parque, None, politica, **kwargs)
        self.cola_max_recurso = dict(cola_max) if cola_max is not None else {}
        self.cadenas = {k: tuple(v) for k, v in cadenas.items()}
        self.flota, self.plazas = dict(flota), dict(plazas)
        self.ventana, self.traslados = ventana, dict(traslados or {})
        if len(ventana) != 2 or not 0 <= ventana[0] < ventana[1]:
            raise ValueError("ventana inválida")
        if any(
            not isinstance(n, int) or isinstance(n, bool) or n < 1
            for n in plazas.values()
        ):
            raise ValueError("plazas debe contener capacidades enteras positivas")
        if any(
            n is not None and (not isinstance(n, int) or isinstance(n, bool) or n < 1)
            for n in flota.values()
        ):
            raise ValueError("flota debe contener enteros positivos o None")
        for (familia, paso), cadena in self.cadenas.items():
            if (
                familia not in self.rutas
                or not 0 < paso < len(self.rutas[familia])
                or not cadena
            ):
                raise ValueError("cadena sin transición válida")
            for i, tramo in enumerate(cadena):
                if (
                    tramo.grupo not in flota
                    or not isinstance(tramo.carga, int)
                    or isinstance(tramo.carga, bool)
                    or tramo.carga < 1
                ):
                    raise ValueError("grupo o carga inválidos")
                if any(
                    not math.isfinite(t) or t < 0
                    for t in (
                        tramo.ida_s,
                        tramo.retorno_s,
                        tramo.recogida_s,
                        tramo.deposito_s,
                        tramo.espera_destino_s,
                    )
                ):
                    raise ValueError("duración inválida")
                if i and cadena[i - 1].destino != tramo.origen:
                    raise ValueError("cadena discontinua")
                if any(
                    plazas.get(nodo, tramo.carga) < tramo.carga
                    for nodo in (tramo.origen, tramo.destino)
                ):
                    raise ValueError("capacidad inferior a carga")
            salida = cadena[0].origen
            if (
                salida in plazas
                and plazas[salida] < self.rutas[familia][paso - 1].piezas_ciclo
            ):
                raise ValueError("capacidad inferior al lote de salida")
            entrada = cadena[-1].destino
            if (
                entrada in plazas
                and plazas[entrada] < self.rutas[familia][paso].piezas_ciclo
            ):
                raise ValueError("capacidad inferior al lote de proceso")
        self.tramos = {
            (familia, paso, indice): tramo
            for (familia, paso), cadena in self.cadenas.items()
            for indice, tramo in enumerate(cadena)
        }
        self.colas = {clave: [] for clave in self.tramos}
        self.puestos_destino = {
            clave: rutas[clave[0]][clave[1]].recurso for clave in self.tramos
        }
        self.ocupacion = dict.fromkeys(plazas, 0)
        self.pico_reservado = dict.fromkeys(plazas, 0)
        self.entregado = dict.fromkeys(plazas, 0)
        self.pico_entregado = dict.fromkeys(plazas, 0)
        self.en_transito = {}  # pieza -> nodo físico o None; cuenta piezas fuera del motor
        self.en_entrada = {}  # pieza -> plaza retenida hasta empezar el proceso
        self.en_vuelo_hacia = dict.fromkeys(self.recursos, 0)
        self.medios = dict.fromkeys(flota, 0)
        self._bloqueos_salida = []
        self._transfiriendo = None
        self._despachando = False
        self._ultimo = 0.0
        self._stats = {
            k: {
                "espera_agrupacion_s": 0.0,
                "sin_medio_s": 0.0,
                "sin_destino_s": 0.0,
                "sin_medio_ni_destino_s": 0.0,
                "viajes": 0,
            }
            for k in self.colas
        }
        self._uso = dict.fromkeys(flota, 0.0)
        self._bloqueo = dict.fromkeys(self.recursos, 0.0)
        self._inactividad = dict.fromkeys(self.recursos, 0.0)
        self._hambre_con_carga_sin_medio = dict.fromkeys(self.recursos, 0.0)

    def _duracion_traslado(self, familia, paso):
        """Devuelve la duración fija de traslado auxiliar para un paso si existe."""
        return self.traslados.get((familia, paso), 0.0)

    def _contar(self):
        """Acumula tiempos de flota, bloqueos y esperas dentro de la ventana de medida."""
        if self.ahora <= self.ventana[0] or self._ultimo >= self.ventana[1]:
            self._ultimo = self.ahora
            return
        dt = min(self.ahora, self.ventana[1]) - max(self._ultimo, self.ventana[0])
        if dt > 0.0:
            for g, n in self.medios.items():
                if n:
                    self._uso[g] += n * dt
            for nombre, _ in self._bloqueos_salida:
                self._bloqueo[nombre] += dt
            esperando_medio = set()
            for clave, cola in self.colas.items():
                if not cola:
                    continue
                tramo = self.tramos[clave]
                if len(cola) < tramo.carga:
                    self._stats[clave]["espera_agrupacion_s"] += dt
                else:
                    limite = self.flota[tramo.grupo]
                    sin_medio = (
                        limite is not None and self.medios[tramo.grupo] >= limite
                    )
                    sin_destino = not self._cabe(
                        tramo.destino, tramo.carga
                    ) or not self._admite_ultimo_tramo(clave, tramo.carga)
                    if sin_medio and sin_destino:
                        self._stats[clave]["sin_medio_ni_destino_s"] += dt
                    elif sin_medio:
                        self._stats[clave]["sin_medio_s"] += dt
                        esperando_medio.add(self.puestos_destino[clave])
                    elif sin_destino:
                        self._stats[clave]["sin_destino_s"] += dt
            for nombre, recurso in self.recursos.items():
                if not recurso.cola:
                    libres = sum(u.estado == det.LIBRE for u in recurso.parque)
                    if libres:
                        t_lib = dt * libres
                        self._inactividad[nombre] += t_lib
                        if nombre in esperando_medio:
                            self._hambre_con_carga_sin_medio[nombre] += t_lib
        self._ultimo = self.ahora

    def programar(self, instante, clase, familia, identificador, paso, accion):
        """Programa un evento contabilizando el intervalo previo y reintentando despachos."""
        def evento():
            self._contar()
            accion()
            self._activar()

        super().programar(instante, clase, familia, identificador, paso, evento)

    def _cabe(self, nodo, cantidad):
        """Indica si el nodo físico admite reservar la cantidad indicada."""
        return (
            nodo not in self.plazas
            or self.ocupacion[nodo] + cantidad <= self.plazas[nodo]
        )

    def _admite_recurso(self, recurso, cantidad):
        """Indica si la cola acotada del recurso destino admite la carga más los en vuelo."""
        limite = self.cola_max_recurso.get(recurso)
        if limite is None:
            return True
        comprometidas = (
            self.recursos[recurso].esperando() + self.en_vuelo_hacia[recurso]
        )
        return comprometidas + cantidad <= limite

    def _es_ultimo_tramo(self, clave):
        """Indica si el tramo identificado por clave entrega directamente al recurso destino."""
        familia, paso, indice = clave
        return indice + 1 == len(self.cadenas[(familia, paso)])

    def _admite_ultimo_tramo(self, clave, cantidad):
        """Verifica la capacidad de cola del recurso destino cuando el tramo es el final."""
        if not self._es_ultimo_tramo(clave):
            return True
        return self._admite_recurso(self.puestos_destino[clave], cantidad)

    def _salida_bloqueada_por_cola_destino(self, clave):
        """Indica si un tramo directo retiene la máquina origen por cola llena en destino."""
        cadena = self.cadenas[clave]
        if len(cadena) != 1:
            return False
        clave_tramo = (*clave, 0)
        tramo = cadena[0]
        if self.puestos_destino[clave_tramo] not in self.cola_max_recurso:
            return False
        return len(self.colas[clave_tramo]) >= tramo.carga and not self._admite_recurso(
            self.puestos_destino[clave_tramo], tramo.carga
        )

    def _reservar(self, nodo, cantidad):
        """Reserva plazas en un nodo físico y actualiza el pico de ocupación."""
        if nodo in self.plazas:
            self.ocupacion[nodo] += cantidad
            self.pico_reservado[nodo] = max(
                self.pico_reservado[nodo], self.ocupacion[nodo]
            )

    def _entregar(self, nodo, cantidad):
        """Registra la entrega física en nodo y actualiza el pico entregado."""
        if nodo in self.plazas:
            self.entregado[nodo] += cantidad
            self.pico_entregado[nodo] = max(
                self.pico_entregado[nodo], self.entregado[nodo]
            )

    def _liberar(self, nodo, cantidad):
        """Libera reserva y ocupación física al retirar piezas de un nodo."""
        if nodo in self.plazas:
            self.ocupacion[nodo] -= cantidad
            self.entregado[nodo] -= cantidad

    def _terminar(self, nombre, indice):
        """Finaliza el paso en máquina y bloquea la descarga si el origen o destino está lleno."""
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _ = unidad.trabajo
        clave = (familia, paso + 1)
        if clave not in self.cadenas:
            return super()._terminar(nombre, indice)
        origen = self.cadenas[clave][0].origen
        if not self._cabe(origen, len(piezas)) or self._salida_bloqueada_por_cola_destino(
            clave
        ):
            unidad.estado = det.BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            self._bloqueos_salida.append((nombre, indice))
            return
        self._reservar(origen, len(piezas))
        self._entregar(origen, len(piezas))
        self._transfiriendo = clave
        try:
            super()._terminar(nombre, indice)
        finally:
            self._transfiriendo = None

    def _suboperacion(self, nombre, indice):
        """Avanza a la siguiente suboperación o cierra la operación delegando el bloqueo."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.subops_pendientes:
            return super()._suboperacion(nombre, indice)
        familia, paso, piezas, _ = unidad.trabajo
        unidad.fin_trabajo = self.ahora
        unidad.preparacion = unidad.proceso = 0.0
        unidad.trabajo = (familia, paso, piezas, [])
        unidad.fase_estado = unidad.sub_actual_id = unidad.segmento_actual = None
        self._terminar(nombre, indice)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Encola la pieza saliente en el primer tramo de manutención o en el motor base."""
        clave = (familia, paso)
        if self._transfiriendo == clave:
            tramo = self.cadenas[clave][0]
            self.en_transito[(familia, identificador)] = tramo.origen
            self.colas[(*clave, 0)].append((identificador, self.ahora))
            return
        super()._entrar(familia, identificador, paso, lista_desde)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Libera la plaza de entrada retenida por las piezas al comenzar su proceso."""
        for identificador, _ in piezas:
            nodo = self.en_entrada.pop((familia, identificador), None)
            if nodo is not None:
                self._liberar(nodo, 1)
        super()._ocupar(nombre, indice, familia, paso, piezas)

    def _activar(self):
        """Desbloquea máquinas en salida y despacha cargas completas elegibles por antigüedad."""
        if self._despachando:
            return
        self._despachando = True
        try:
            while True:
                progreso = False
                for nombre, indice in list(self._bloqueos_salida):
                    unidad = self.recursos[nombre].parque[indice]
                    familia, paso, piezas, _ = unidad.trabajo
                    clave_sal = (familia, paso + 1)
                    nodo = self.cadenas[clave_sal][0].origen
                    if self._cabe(
                        nodo, len(piezas)
                    ) and not self._salida_bloqueada_por_cola_destino(clave_sal):
                        self._bloqueos_salida.remove((nombre, indice))
                        espera = self.ahora - unidad.bloqueo_desde
                        self.recursos[nombre].bloqueo_s += espera
                        for identificador, _ in piezas:
                            self.piezas[(familia, identificador)][
                                "sobre_recurso"
                            ] += espera
                        unidad.estado = det.OCUPADA
                        self._terminar(nombre, indice)
                        progreso = True
                candidatos = []
                for clave, cola in self.colas.items():
                    if not cola:
                        continue
                    tramo = self.tramos[clave]
                    if (
                        len(cola) < tramo.carga
                        or not self._cabe(tramo.destino, tramo.carga)
                        or not self._admite_ultimo_tramo(clave, tramo.carga)
                    ):
                        continue
                    if (
                        self.flota[tramo.grupo] is not None
                        and self.medios[tramo.grupo] >= self.flota[tramo.grupo]
                    ):
                        continue
                    candidatos.append(
                        (cola[tramo.carga - 1][1], clave, cola[: tramo.carga])
                    )
                if candidatos:
                    _, clave, carga = min(candidatos)
                    self._despachar(clave, carga)
                    progreso = True
                if not progreso:
                    break
        finally:
            self._despachando = False

    def _despachar(self, clave, carga):
        """Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje."""
        familia, paso, indice = clave
        tramo = self.tramos[clave]
        del self.colas[clave][: len(carga)]
        self._reservar(tramo.destino, len(carga))
        es_ultimo = self._es_ultimo_tramo(clave)
        recurso_destino = self.puestos_destino[clave]
        if es_ultimo:
            self.en_vuelo_hacia[recurso_destino] += len(carga)
        self.medios[tramo.grupo] += 1
        if self.ventana[0] <= self.ahora < self.ventana[1]:
            self._stats[clave]["viajes"] += 1
        ids = [x[0] for x in carga]

        def recoger():
            self._liberar(tramo.origen, len(ids))
            for ident in ids:
                self.en_transito[(familia, ident)] = None

        def entregar():
            self._entregar(tramo.destino, len(ids))
            for ident in ids:
                self.en_transito[(familia, ident)] = tramo.destino

            def listo():
                if indice + 1 < len(self.cadenas[(familia, paso)]):
                    self.colas[(familia, paso, indice + 1)].extend(
                        (ident, self.ahora) for ident in ids
                    )
                else:
                    self.en_vuelo_hacia[recurso_destino] -= len(ids)
                    for ident in ids:
                        del self.en_transito[(familia, ident)]
                        if tramo.destino in self.plazas:
                            self.en_entrada[(familia, ident)] = tramo.destino
                        # La capacidad reservada se libera al comenzar el proceso.
                        self._entrar_reservado(familia, ident, paso)

            if tramo.espera_destino_s:
                self.programar(
                    self.ahora + tramo.espera_destino_s,
                    det.LLEGADA,
                    familia,
                    ids[0],
                    paso,
                    listo,
                )
            else:
                listo()

        def retornar():
            self.medios[tramo.grupo] -= 1

        extra_ret = self._tiempo_retornar_extra(tramo)
        self.programar(
            self.ahora + tramo.recogida_s, det.FIN, familia, ids[0], paso, recoger
        )
        llegada = self.ahora + tramo.recogida_s + tramo.ida_s + tramo.deposito_s
        self.programar(llegada, det.FIN, familia, ids[0], paso, entregar)
        self.programar(
            llegada + tramo.retorno_s + extra_ret,
            det.FIN,
            familia,
            ids[0],
            paso,
            retornar,
        )

    def _tiempo_retornar_extra(self, tramo):
        """Gancho para demoras adicionales en el retorno del medio (p. ej. recarga)."""
        return 0.0

    def _conservacion(self):
        """Comprueba la conservación total de piezas y la coherencia de ocupación en nodos."""
        total = sum(self.terminadas.values()) + len(self.en_transito)
        for recurso in self.recursos.values():
            total += recurso.esperando()
            for unidad in recurso.parque:
                trabajo = (
                    unidad.trabajo if unidad.trabajo is not None else unidad.retenida
                )
                if trabajo is not None:
                    total += len(trabajo[2])
        if total != self.creadas:
            raise RuntimeError(
                f"No se conservan las piezas: {self.creadas} creadas y {total} contadas"
            )
        if any(
            not 0 <= self.ocupacion[n] <= c
            or not 0 <= self.entregado[n] <= self.ocupacion[n]
            for n, c in self.plazas.items()
        ):
            raise RuntimeError("Capacidad de nodo incoherente")

    def resumen_manutencion(self):
        """Devuelve el resumen agregado de viajes, esperas, bloqueos y ocupación de nodos."""
        self._contar()
        duracion = self.ventana[1] - self.ventana[0]
        return {
            "tramos": {k: dict(v) for k, v in self._stats.items()},
            "bloqueo_s": dict(self._bloqueo),
            "inactividad_sin_lote_s": dict(self._inactividad),
            "inactividad_con_carga_sin_medio_s": dict(self._hambre_con_carga_sin_medio),
            "flota_ocupacion_s": dict(self._uso),
            "flota_utilizacion": {
                g: (self._uso[g] / (n * duracion) if n is not None else None)
                for g, n in self.flota.items()
            },
            "pico_reservado": dict(self.pico_reservado),
            "pico_entregado": dict(self.pico_entregado),
            "ocupacion_final": dict(self.ocupacion),
            "piezas_transporte_final": len(self.en_transito),
        }
