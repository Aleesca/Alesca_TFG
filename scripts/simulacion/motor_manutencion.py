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


def _entero_positivo(n) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 1


class MotorManutencion(MotorEstocastico):
    """Transporte compartido FCFS con reservas atómicas de carga completa.

    Las esperas de las colas se devengan de forma perezosa. Antes de cambiar algo
    que altere su clasificación hay que cerrar el intervalo con ``_reclasificar``;
    ``_manut_dirty`` pide además revisar los despachos al acabar el evento.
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
        """Inicializa el motor de manutención, valida cadenas y prepara contadores."""
        super().__init__(
            rutas, parque, None, politica, traslados=dict(traslados or {}), **kwargs
        )
        self.cola_max_recurso = dict(cola_max or {})
        self.permitir_ultima_carga_parcial = permitir_ultima_carga_parcial
        self.cadenas = {k: tuple(v) for k, v in cadenas.items()}
        self.flota, self.plazas, self.ventana = dict(flota), dict(plazas), ventana
        self._validar()
        self.tramos = {
            (familia, paso, indice): tramo
            for (familia, paso), cadena in self.cadenas.items()
            for indice, tramo in enumerate(cadena)
        }
        self.colas = {clave: [] for clave in self.tramos}
        self._colas_listas = set()  # Colas con al menos una carga completa.
        self._vuelo_tramo = dict.fromkeys(self.tramos, 0)
        # Recurso en el que entrega cada tramo final de cadena.
        self._recurso_final = {
            (f, p, i): rutas[f][p].recurso
            for f, p, i in self.tramos
            if i + 1 == len(self.cadenas[f, p])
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
        self._familias_completas: set[str] = set()
        self._manut_dirty = True
        self._contar_dirty = False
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
        self._colas_contar: list[tuple[dict, str]] = []
        self._agr_desde: dict[tuple, float] = {}
        self._uso = dict.fromkeys(flota, 0.0)
        self._uso_desde = dict.fromkeys(flota, 0.0)
        self._bloqueo = dict.fromkeys(self.recursos, 0.0)
        self._inactividad = dict.fromkeys(self.recursos, 0.0)
        self._hambre_con_carga_sin_medio = dict.fromkeys(self.recursos, 0.0)
        self._esperando_medio: set[str] = set()
        self._pausa_ventana: tuple[float, float] | None = None
        self._en_pausa = False
        for rec in self.recursos.values():
            rec._inact_libres = rec.libres
            rec._on_inact = self._actualizar_inactividad

    def _validar(self):
        """Rechaza ventanas, capacidades y cadenas incoherentes con las rutas."""
        plazas = self.plazas
        if len(self.ventana) != 2 or not 0 <= self.ventana[0] < self.ventana[1]:
            raise ValueError("ventana inválida")
        if not all(map(_entero_positivo, plazas.values())):
            raise ValueError("plazas debe contener capacidades enteras positivas")
        if not all(n is None or _entero_positivo(n) for n in self.flota.values()):
            raise ValueError("flota debe contener enteros positivos o None")
        for (familia, paso), cadena in self.cadenas.items():
            ruta = self.rutas.get(familia, ())
            if not 0 < paso < len(ruta) or not cadena:
                raise ValueError("cadena sin transición válida")
            anterior = cadena[0].origen
            for tramo in cadena:
                if tramo.grupo not in self.flota or not _entero_positivo(tramo.carga):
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

    def _actualizar_inactividad(self, recurso, nuevo, hasta=None):
        """Devenga la inactividad (y hambre por falta de medio) solo cuando cambia el recurso."""
        ahora = self.ahora if hasta is None else hasta
        if recurso._inact_libres:
            t_lib = (
                self._dt_ventana(recurso._inact_desde, ahora) * recurso._inact_libres
            )
            self._inactividad[recurso.nombre] += t_lib
            if recurso.nombre in self._esperando_medio:
                self._hambre_con_carga_sin_medio[recurso.nombre] += t_lib
        recurso._inact_libres = nuevo
        recurso._inact_desde = ahora

    def _acumular_uso(self, grupo):
        """Devenga el tiempo de ocupación del grupo de flota antes de cambiar ``medios``."""
        dt = self._dt_ventana(self._uso_desde[grupo], self.ahora)
        self._uso[grupo] += self.medios[grupo] * dt
        self._uso_desde[grupo] = self.ahora

    def _cerrar_agrupacion(self, clave, hasta):
        """Devenga la espera de una cola que aún no reunía su carga."""
        desde = self._agr_desde.pop(clave, None)
        if desde is not None:
            self._stats[clave]["espera_agrupacion_s"] += self._dt_ventana(desde, hasta)

    def _vaciar_agr(self, hasta):
        """Cierra todas las esperas de agrupación antes de entrar en vaciado."""
        for clave in list(self._agr_desde):
            self._cerrar_agrupacion(clave, hasta)

    def _reclasificar(self):
        """Devenga las colas con su clasificación vigente y pide rehacerla."""
        if self._colas_listas or self._familias_completas:
            self._contar()
            self._contar_dirty = True

    def _contar(self, hasta=None):
        """Acumula de forma perezosa las esperas de colas listas o en vaciado hasta ``hasta``."""
        if hasta is None:
            self._sincronizar_pausa()
            hasta = self.ahora
        if hasta <= self._ultimo:
            return
        dt = self._dt_ventana(self._ultimo, hasta)
        if dt and self._contar_dirty:
            self._reconstruir_contar(self._ultimo)
        for st, campo in self._colas_contar:
            st[campo] += dt
        self._ultimo = hasta

    def _reconstruir_contar(self, instante):
        """Clasifica las colas listas, o todas durante el vaciado, por lo que esperan."""
        self._colas_contar = []
        esperando_medio = set()
        for clave in self._colas_en_juego():
            carga = self._carga_lista(clave)
            sin_medio = self._sin_medio(clave)
            if not carga:
                campo = "espera_agrupacion_s"
            elif not self._destino_admite(clave, carga):
                campo = "sin_medio_ni_destino_s" if sin_medio else "sin_destino_s"
            elif sin_medio:
                campo = "sin_medio_s"
                familia, paso, _ = clave
                esperando_medio.add(self.rutas[familia][paso].recurso)
            else:
                continue
            self._colas_contar.append((self._stats[clave], campo))
        for nombre in self._esperando_medio ^ esperando_medio:
            rec = self.recursos[nombre]
            self._actualizar_inactividad(rec, rec._inact_libres, instante)
        self._esperando_medio = esperando_medio
        self._contar_dirty = False

    def _sincronizar_pausa(self):
        """Divide los acumulados perezosos al cruzar el inicio o fin de pausa de calendario."""
        if self._pausa_ventana is None:
            return
        p0, p1 = self._pausa_ventana
        en_pausa = p0 <= self.ahora < p1
        if en_pausa == self._en_pausa:
            return
        hito = p0 if en_pausa else p1
        self._contar(hito)
        if en_pausa:
            self._vaciar_agr(hito)
        self._en_pausa = en_pausa
        if self.permitir_ultima_carga_parcial:
            self._familias_completas = set(filter(self._admision_completa, self.rutas))
        if not self._familias_completas:
            for clave, cola in self.colas.items():
                if 0 < len(cola) < self.tramos[clave].carga:
                    self._agr_desde.setdefault(clave, hito)
        self._reconstruir_contar(hito)
        self._manut_dirty = True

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
            f == familia
            and (p, i) < limite
            and (self.colas[f, p, i] or self._vuelo_tramo[f, p, i])
            for f, p, i in self.tramos
        ):
            return True
        for definicion in self.rutas[familia][:paso]:
            rec = self.recursos[definicion.recurso]
            lotes = [*rec.formando, *rec.cola]
            lotes += [t for u in rec.parque if (t := u.trabajo or u.retenida)]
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

    def _carga_lista(self, clave):
        """Piezas del próximo viaje: carga completa o última fracción de la familia."""
        n, carga = len(self.colas[clave]), self.tramos[clave].carga
        if n >= carga:
            return carga
        ultima = (
            n
            and self.permitir_ultima_carga_parcial
            and not self._hay_piezas_antes(*clave)
        )
        return n if ultima else 0

    def _cabe(self, nodo, cantidad):
        """Indica si el nodo físico admite reservar la cantidad indicada."""
        return (
            nodo not in self.plazas
            or self.ocupacion[nodo] + cantidad <= self.plazas[nodo]
        )

    def _admite_recurso(self, recurso, cantidad):
        """Indica si la cola acotada del recurso destino admite la carga más los en vuelo."""
        limite = self.cola_max_recurso.get(recurso)
        return limite is None or (
            self.recursos[recurso].esperando() + self.en_vuelo_hacia[recurso] + cantidad
            <= limite
        )

    def _destino_admite(self, clave, cantidad):
        """Exige plaza en el nodo y, al final de la cadena, en la cola del recurso."""
        return self._cabe(self.tramos[clave].destino, cantidad) and (
            self._admite_recurso(self._recurso_final.get(clave), cantidad)
        )

    def _sin_medio(self, clave):
        """Indica si el grupo de flota del tramo tiene todos sus medios ocupados."""
        grupo = self.tramos[clave].grupo
        return self.flota[grupo] is not None and self.medios[grupo] >= self.flota[grupo]

    def _salida_admite(self, clave, cantidad):
        """Comprueba el nodo de salida y, en un tramo directo, la cola de destino."""
        cadena = self.cadenas[clave]
        if not self._cabe(cadena[0].origen, cantidad):
            return False
        tramo = (*clave, 0)
        if self._recurso_final.get(tramo) not in self.cola_max_recurso:
            return True
        carga = self._carga_lista(tramo)
        return not carga or self._admite_recurso(self._recurso_final[tramo], carga)

    def _reservar(self, nodo, cantidad):
        """Reserva plazas en un nodo físico y actualiza el pico de ocupación."""
        if nodo in self.plazas:
            self._reclasificar()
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
            self._reclasificar()
            self.ocupacion[nodo] -= cantidad
            self.entregado[nodo] -= cantidad
            self._manut_dirty = True

    def _crear(self, familia, identificador, instante):
        """Propaga la creación y pasa a vaciado si completa la admisión de la familia."""
        super()._crear(familia, identificador, instante)
        if (
            self.permitir_ultima_carga_parcial
            and familia not in self._familias_completas
            and self._admision_completa(familia)
        ):
            self._contar()
            self._vaciar_agr(self.ahora)
            self._familias_completas.add(familia)
            self._contar_dirty = self._manut_dirty = True

    def _terminar(self, nombre, indice):
        """Finaliza el paso en máquina y bloquea la descarga si el origen o destino está lleno."""
        self._revisar_vaciado()
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _ = unidad.trabajo
        clave = (familia, paso + 1)
        if clave not in self.cadenas:
            super()._terminar(nombre, indice)
            return
        if not self._salida_admite(clave, len(piezas)):
            unidad.estado = det.BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            self._bloqueos_salida.append((nombre, indice))
            return
        origen = self.cadenas[clave][0].origen
        self._reservar(origen, len(piezas))
        self._entregar(origen, len(piezas))
        self._transfiriendo = clave
        super()._terminar(nombre, indice)
        self._transfiriendo = None

    def _revisar_vaciado(self):
        """Durante el vaciado, cada pieza que avanza puede dejar lista la última carga."""
        if self._familias_completas:
            self._reclasificar()
            self._manut_dirty = True

    def _soltar_unidad(self, nombre, indice):
        """Revisa las últimas cargas al liberar la máquina."""
        self._revisar_vaciado()
        super()._soltar_unidad(nombre, indice)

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
        if familia in self._familias_completas:
            self._manut_dirty = True
        self._reclasificar_destino(familia, paso)
        super()._aterrizar(familia, identificador, paso)

    def _reclasificar_destino(self, familia, paso):
        """Reclasifica las colas si el recurso del paso tiene la cola acotada."""
        if self.rutas[familia][paso].recurso in self.cola_max_recurso:
            self._reclasificar()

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

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Libera la plaza de entrada retenida por las piezas al comenzar su proceso."""
        if nombre in self.cola_max_recurso:
            self._reclasificar()
            self._manut_dirty = True
        for identificador, _ in piezas:
            nodo = self.en_entrada.pop((familia, identificador), None)
            if nodo is not None:
                self._liberar(nodo, 1)
        super()._ocupar(nombre, indice, familia, paso, piezas)

    def _abrir(self, nombre, indice):
        """Revisa los despachos al reabrir la máquina tras una parada."""
        self._manut_dirty = True
        super()._abrir(nombre, indice)

    def _colas_en_juego(self):
        """Colas que pueden despachar: las completas y, en vaciado, cualquiera con piezas."""
        if self._familias_completas:
            return [clave for clave, cola in self.colas.items() if cola]
        return self._colas_listas

    def _activar(self):
        """Desbloquea máquinas en salida y despacha cargas completas elegibles por antigüedad."""
        if self._despachando:
            return
        if self._manut_dirty:
            self._manut_dirty = False
            self._despachando = True
            progreso = True
            while progreso:
                if self._familias_completas:
                    self._cerrar_lotes_parciales()
                descargada = self._descargar_bloqueadas()
                progreso = self._despachar_mas_antigua() or descargada
            self._despachando = False
        if self._contar_dirty:
            self._contar()
            self._reconstruir_contar(self.ahora)

    def _descargar_bloqueadas(self):
        """Descarga las máquinas cuya salida vuelve a tener sitio."""
        descargada = False
        for nombre, indice in list(self._bloqueos_salida):
            unidad = self.recursos[nombre].parque[indice]
            familia, paso, piezas, _ = unidad.trabajo
            if self._salida_admite((familia, paso + 1), len(piezas)):
                self._bloqueo[nombre] += self._dt_ventana(
                    unidad.bloqueo_desde, self.ahora
                )
                self._bloqueos_salida.remove((nombre, indice))
                self._desbloquear(nombre, indice)
                descargada = True
        return descargada

    def _desbloquear(self, nombre, indice):
        """Imputa el bloqueo de una máquina que retenía su trabajo y termina el paso."""
        unidad = self.recursos[nombre].parque[indice]
        espera = self.ahora - unidad.bloqueo_desde
        self.recursos[nombre].bloqueo_s += espera
        self._imputar_piezas(unidad, espera)
        unidad.estado = det.OCUPADA
        self._terminar(nombre, indice)
        return espera

    def _despachar_mas_antigua(self):
        """Despacha la carga elegible cuya última pieza lleva más tiempo en cola."""
        candidatas = []
        for clave in self._colas_en_juego():
            if self._sin_medio(clave):
                continue
            carga = self._carga_lista(clave)
            if carga and self._destino_admite(clave, carga):
                candidatas.append((self.colas[clave][carga - 1][1], clave, carga))
        if not candidatas:
            return False
        _, clave, carga = min(candidatas)
        self._despachar(clave, self.colas[clave][:carga])
        return True

    def _encolar_tramo(self, clave, identificador, instante):
        """Agrega una pieza a la cola del tramo y detecta si completa una carga."""
        cola = self.colas[clave]
        completa = len(cola) + 1 == self.tramos[clave].carga
        if completa or self._familias_completas:
            self._contar()
            self._contar_dirty = self._manut_dirty = True
        elif not cola:
            self._agr_desde[clave] = self.ahora
        cola.append((identificador, instante))
        if completa:
            self._cerrar_agrupacion(clave, self.ahora)
            self._colas_listas.add(clave)

    def _despachar(self, clave, carga):
        """Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje."""
        self._contar()
        self._manut_dirty = self._contar_dirty = True
        tramo = self.tramos[clave]
        cola = self.colas[clave]
        del cola[: len(carga)]
        if not cola:
            self._cerrar_agrupacion(clave, self.ahora)
        elif len(cola) < tramo.carga and not self._familias_completas:
            self._agr_desde.setdefault(clave, self.ahora)
        if len(cola) < tramo.carga:
            self._colas_listas.discard(clave)
        self._vuelo_tramo[clave] += len(carga)
        self._reservar(tramo.destino, len(carga))
        if clave in self._recurso_final:
            self.en_vuelo_hacia[self._recurso_final[clave]] += len(carga)
        self._acumular_uso(tramo.grupo)
        self.medios[tramo.grupo] += 1
        if self.ventana[0] <= self.ahora < self.ventana[1]:
            self._stats[clave]["viajes"] += 1
        ids = [identificador for identificador, _ in carga]
        recogida = self.ahora + tramo.recogida_s
        llegada = recogida + tramo.ida_s + tramo.deposito_s
        vuelta = llegada + tramo.retorno_s + self._tiempo_retornar_extra(tramo)
        self._programar_viaje(recogida, self._recoger_tramo, clave, ids)
        self._programar_viaje(llegada, self._entregar_tramo, clave, ids)
        self._programar_viaje(vuelta, self._retornar_tramo, clave, ids)

    def _programar_viaje(self, instante, accion, clave, ids, clase=det.FIN):
        """Encola un hito del viaje con la prioridad de su primera pieza."""
        familia, paso, _ = clave
        self.programar(instante, clase, familia, ids[0], paso, accion, (clave, ids))

    def _tiempo_retornar_extra(self, tramo):
        """Gancho para demoras adicionales en el retorno del medio (p. ej. recarga)."""
        return 0.0

    def _recoger_tramo(self, clave, ids):
        """Libera el nodo origen y pasa las piezas a tránsito activo."""
        self._manut_dirty = True
        self._liberar(self.tramos[clave].origen, len(ids))
        self.en_transito.update(((clave[0], ident), None) for ident in ids)

    def _entregar_tramo(self, clave, ids):
        """Registra entrega física en destino y aplica espera de destino si procede."""
        tramo = self.tramos[clave]
        self._entregar(tramo.destino, len(ids))
        self.en_transito.update(((clave[0], ident), tramo.destino) for ident in ids)
        if tramo.espera_destino_s:
            fin = self.ahora + tramo.espera_destino_s
            self._programar_viaje(fin, self._listo_tramo, clave, ids, det.LLEGADA)
        else:
            self._listo_tramo(clave, ids)

    def _listo_tramo(self, clave, ids):
        """Completa la llegada de un lote al siguiente tramo o al recurso destino."""
        self._reclasificar()
        self._manut_dirty = True
        self._vuelo_tramo[clave] -= len(ids)
        familia, paso, indice = clave
        if clave not in self._recurso_final:
            for ident in ids:
                self._encolar_tramo((familia, paso, indice + 1), ident, self.ahora)
            return
        self.en_vuelo_hacia[self._recurso_final[clave]] -= len(ids)
        destino = self.tramos[clave].destino
        for ident in ids:
            del self.en_transito[familia, ident]
            if destino in self.plazas:
                # La capacidad reservada se libera al comenzar el proceso.
                self.en_entrada[familia, ident] = destino
            self._entrar_reservado(familia, ident, paso)

    def _retornar_tramo(self, clave, _ids):
        """Libera el medio de transporte al completar el circuito de retorno."""
        grupo = self.tramos[clave].grupo
        self._acumular_uso(grupo)
        self._reclasificar()
        self._manut_dirty = True
        self.medios[grupo] -= 1

    def _conservacion(self):
        """Comprueba la conservación total de piezas y la coherencia de ocupación en nodos."""
        total = sum(self.terminadas.values()) + len(self.en_transito)
        for recurso in self.recursos.values():
            total += recurso.esperando()
            for unidad in recurso.parque:
                trabajo = unidad.trabajo or unidad.retenida
                if trabajo is not None:
                    total += len(trabajo[2])
        if total != self.creadas:
            raise RuntimeError(
                f"No se conservan las piezas: {self.creadas} creadas y {total} contadas"
            )
        if any(
            not 0 <= self.entregado[n] <= self.ocupacion[n] <= c
            for n, c in self.plazas.items()
        ):
            raise RuntimeError("Capacidad de nodo incoherente")

    def resumen_manutencion(self):
        """Devuelve el resumen agregado de viajes, esperas, bloqueos y ocupación de nodos."""
        self._contar()
        self._vaciar_agr(self.ahora)
        for g in self.medios:
            self._acumular_uso(g)
        for rec in self.recursos.values():
            self._actualizar_inactividad(rec, rec._inact_libres)
        bloqueo = dict(self._bloqueo)
        for nombre, indice in self._bloqueos_salida:
            unidad = self.recursos[nombre].parque[indice]
            bloqueo[nombre] += self._dt_ventana(unidad.bloqueo_desde, self.ahora)
        duracion = self.ventana[1] - self.ventana[0]
        return {
            "tramos": {k: dict(v) for k, v in self._stats.items()},
            "bloqueo_s": bloqueo,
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
