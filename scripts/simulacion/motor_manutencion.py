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
        permitir_ultima_carga_parcial=False,
        **kwargs,
    ):
        """Inicializa el motor de manutención, valida cadenas y prepara contadores."""
        super().__init__(rutas, parque, None, politica, **kwargs)
        self.cola_max_recurso = dict(cola_max) if cola_max is not None else {}
        self.permitir_ultima_carga_parcial = bool(permitir_ultima_carga_parcial)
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
        self._colas_activas = set()
        self._vuelo_tramo = dict.fromkeys(self.tramos, 0)
        self.puestos_destino = {
            clave: rutas[clave[0]][clave[1]].recurso for clave in self.tramos
        }
        self._es_ultimo_mapa = {
            clave: self._es_ultimo_tramo(clave) for clave in self.tramos
        }
        self._tramo_tiene_cola_max = {
            clave: (self._es_ultimo_mapa[clave] and dest in self.cola_max_recurso)
            for clave, dest in self.puestos_destino.items()
        }
        self._manut_dirty = True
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
        if dt <= 0.0:
            self._ultimo = self.ahora
            return
        for g, n in self.medios.items():
            if n:
                self._uso[g] += n * dt
        for nombre, _ in self._bloqueos_salida:
            self._bloqueo[nombre] += dt
        esperando_medio = set()
        if self._colas_activas:
            allow_parcial = self.permitir_ultima_carga_parcial
            colas = self.colas
            tramos = self.tramos
            flota = self.flota
            medios = self.medios
            cabe = self._cabe
            stats = self._stats
            dests = self.puestos_destino
            cmax_map = self._tramo_tiene_cola_max
            admite_rec = self._admite_recurso
            es_ultima = self._es_ultima_carga_tramo
            completas = self._familias_admitidas() if allow_parcial else ()
            for clave in self._colas_activas:
                n_cola = len(colas[clave])
                tramo = tramos[clave]
                carga_req = tramo.carga
                if n_cola < carga_req and clave[0] in completas and es_ultima(clave):
                    carga_req = n_cola
                if n_cola < carga_req:
                    stats[clave]["espera_agrupacion_s"] += dt
                else:
                    limite = flota[tramo.grupo]
                    sin_medio = limite is not None and medios[tramo.grupo] >= limite
                    sin_destino = not cabe(tramo.destino, carga_req) or (
                        cmax_map[clave] and not admite_rec(dests[clave], carga_req)
                    )
                    if sin_medio and sin_destino:
                        stats[clave]["sin_medio_ni_destino_s"] += dt
                    elif sin_medio:
                        stats[clave]["sin_medio_s"] += dt
                        esperando_medio.add(dests[clave])
                    elif sin_destino:
                        stats[clave]["sin_destino_s"] += dt
        for nombre, recurso in self.recursos.items():
            if not recurso.cola:
                libres = recurso.libres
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

    def _encolar_tramo(self, clave, identificador, instante):
        """Agrega una pieza a la cola del tramo manteniendo el conjunto activo."""
        self.colas[clave].append((identificador, instante))
        self._colas_activas.add(clave)
        self._manut_dirty = True

    def _objetivo_llegadas_actual(self, familia):
        """Devuelve el total de entradas comprometidas en la etapa actual de calendario."""
        return self._total_llegadas.get(familia, 0)

    def _hay_piezas_antes(self, familia, paso, indice=None):
        """Indica si aún quedan piezas de la familia aguas arriba del punto indicado."""
        if not self._admision_completa(familia):
            return True
        if any(f == familia for f, _ in getattr(self, "en_cuarentena", ())):
            return True
        for (f, _), cola_ret in getattr(self, "cola_retrabajo", {}).items():
            if f == familia and cola_ret:
                return True
        for clave_t in self._colas_activas:
            f, p, idx = clave_t
            if f != familia:
                continue
            if p < paso or (indice is None and p == paso) or (indice is not None and p == paso and idx < indice):
                return True
        for clave_t, n_vuelo in self._vuelo_tramo.items():
            if not n_vuelo:
                continue
            f, p, idx = clave_t
            if f != familia:
                continue
            if p < paso or (indice is None and p == paso) or (indice is not None and p == paso and idx < indice):
                return True
        ruta = self.rutas[familia]
        recursos_prev = {ruta[p].recurso for p in range(paso)}
        for nom in recursos_prev:
            rec = self.recursos[nom]
            for (f_form, p_form), pcs in rec.formando.items():
                if not pcs:
                    continue
                if f_form == familia and isinstance(p_form, int) and p_form < paso:
                    return True
            for f_c, p_c, _ in rec.cola:
                if f_c == familia and p_c < paso:
                    return True
            for u in rec.parque:
                tr = u.trabajo if u.trabajo is not None else u.retenida
                if tr is not None and tr[0] == familia and tr[1] < paso:
                    return True
        return False

    def _es_ultima_carga_tramo(self, clave):
        """Indica si una cola parcial de tramo agota la última fracción de su familia."""
        if not self.permitir_ultima_carga_parcial:
            return False
        cola = self.colas[clave]
        tramo = self.tramos[clave]
        if not cola or len(cola) >= tramo.carga:
            return False
        familia, paso, indice = clave
        return not self._hay_piezas_antes(familia, paso, indice)

    def _admision_completa(self, familia):
        """Indica si la familia ya admitió todas las piezas de la etapa de calendario.

        Mientras no lo esté quedan piezas aguas arriba y ninguna carga parcial es la
        última; comprobarlo antes evita recorrer el estado en cada evento.
        """
        total = self._objetivo_llegadas_actual(familia)
        return total > 0 and self.creadas_por_familia.get(familia, 0) >= total

    def _familias_admitidas(self):
        """Familias con la admisión completa en el instante actual."""
        return {f for f in self.rutas if self._admision_completa(f)}

    def _debe_cerrar_lote_parcial(self, familia, paso):
        """Cierra un lote de proceso incompleto únicamente en la cola final de la familia."""
        if not self.permitir_ultima_carga_parcial:
            return False
        return not self._hay_piezas_antes(familia, paso, None)

    def _salida_bloqueada_por_cola_destino(self, clave):
        """Indica si un tramo directo retiene la máquina origen por cola llena en destino."""
        cadena = self.cadenas[clave]
        if len(cadena) != 1:
            return False
        clave_tramo = (*clave, 0)
        tramo = cadena[0]
        if self.puestos_destino[clave_tramo] not in self.cola_max_recurso:
            return False
        cola = self.colas[clave_tramo]
        if len(cola) >= tramo.carga:
            cant = tramo.carga
        elif self._es_ultima_carga_tramo(clave_tramo):
            cant = len(cola)
        else:
            return False
        return not self._admite_recurso(self.puestos_destino[clave_tramo], cant)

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
            self._manut_dirty = True

    def _terminar(self, nombre, indice):
        """Finaliza el paso en máquina y bloquea la descarga si el origen o destino está lleno."""
        self._manut_dirty = True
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
            self._encolar_tramo((*clave, 0), identificador, self.ahora)
            return
        super()._entrar(familia, identificador, paso, lista_desde)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Libera la plaza de entrada retenida por las piezas al comenzar su proceso."""
        self._manut_dirty = True
        for identificador, _ in piezas:
            nodo = self.en_entrada.pop((familia, identificador), None)
            if nodo is not None:
                self._liberar(nodo, 1)
        super()._ocupar(nombre, indice, familia, paso, piezas)

    def _activar(self):
        """Desbloquea máquinas en salida y despacha cargas completas elegibles por antigüedad."""
        if self._despachando or not self._manut_dirty:
            return
        self._despachando = True
        self._manut_dirty = False
        try:
            allow_parcial = self.permitir_ultima_carga_parcial
            colas = self.colas
            tramos = self.tramos
            flota = self.flota
            medios = self.medios
            cabe = self._cabe
            cmax_map = self._tramo_tiene_cola_max
            dests = self.puestos_destino
            admite_rec = self._admite_recurso
            while True:
                progreso = False
                for nombre, indice in list(self._bloqueos_salida):
                    unidad = self.recursos[nombre].parque[indice]
                    familia, paso, piezas, _ = unidad.trabajo
                    clave_sal = (familia, paso + 1)
                    nodo = self.cadenas[clave_sal][0].origen
                    if cabe(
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
                completas = self._familias_admitidas() if allow_parcial else ()
                for clave in self._colas_activas:
                    cola = colas[clave]
                    tramo = tramos[clave]
                    if len(cola) >= tramo.carga:
                        cant = tramo.carga
                    elif clave[0] in completas and self._es_ultima_carga_tramo(clave):
                        cant = len(cola)
                    else:
                        continue
                    if not cabe(tramo.destino, cant) or (
                        cmax_map[clave] and not admite_rec(dests[clave], cant)
                    ):
                        continue
                    g = tramo.grupo
                    if flota[g] is not None and medios[g] >= flota[g]:
                        continue
                    candidatos.append((cola[cant - 1][1], clave, cola[:cant]))
                if candidatos:
                    _, clave, carga = min(candidatos)
                    self._despachar(clave, carga)
                    progreso = True
                if not progreso:
                    break
        finally:
            self._despachando = False

    def _soltar_unidad(self, nombre, indice):
        """Marca estado sucio de manutención al liberar la máquina."""
        self._manut_dirty = True
        super()._soltar_unidad(nombre, indice)

    def _abrir(self, nombre, indice):
        """Marca estado sucio de manutención al reabrir la máquina tras parada."""
        self._manut_dirty = True
        super()._abrir(nombre, indice)

    def _despachar(self, clave, carga):
        """Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje."""
        self._manut_dirty = True
        familia, paso, indice = clave
        tramo = self.tramos[clave]
        del self.colas[clave][: len(carga)]
        if not self.colas[clave]:
            self._colas_activas.discard(clave)
        self._vuelo_tramo[clave] += len(carga)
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
            self._manut_dirty = True
            self._liberar(tramo.origen, len(ids))
            for ident in ids:
                self.en_transito[(familia, ident)] = None

        def entregar():
            self._entregar(tramo.destino, len(ids))
            for ident in ids:
                self.en_transito[(familia, ident)] = tramo.destino

            def listo():
                self._manut_dirty = True
                if indice + 1 < len(self.cadenas[(familia, paso)]):
                    self._vuelo_tramo[clave] -= len(ids)
                    sig_clave = (familia, paso, indice + 1)
                    for ident in ids:
                        self._encolar_tramo(sig_clave, ident, self.ahora)
                else:
                    self.en_vuelo_hacia[recurso_destino] -= len(ids)
                    for ident in ids:
                        del self.en_transito[(familia, ident)]
                        self._vuelo_tramo[clave] -= 1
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
            self._manut_dirty = True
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
