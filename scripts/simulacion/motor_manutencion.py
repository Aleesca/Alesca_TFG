"""Manutención por cargas completas, con reservas de capacidad y retorno vacío.

El retorno representa un circuito hasta el origen; no se modela el traslado de
un medio entre orígenes distintos. Los nodos no incluidos en plazas son infinitos.
"""

import math
from dataclasses import dataclass

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.motor import _VUELO, MotorEstocastico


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
        self._envolver_eventos = True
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
        self._colas_listas = set()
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
        self._uso_desde = dict.fromkeys(flota, 0.0)
        self._bloqueo = dict.fromkeys(self.recursos, 0.0)
        self._inactividad = dict.fromkeys(self.recursos, 0.0)
        self._hambre_con_carga_sin_medio = dict.fromkeys(self.recursos, 0.0)
        self._agr_desde: dict[tuple, float] = {}
        self._contar_dirty = False
        self._colas_contar: list[tuple[dict, str]] = []
        self._esperando_medio: set[str] = set()
        self._familias_completas: set[str] = set()
        self._pasos_por_lote = {
            (f, p): self.recursos[paso.recurso]
            for f, ruta in self.rutas.items()
            for p, paso in enumerate(ruta) if paso.piezas_ciclo > 1
        }
        # Cada punto de vaciado solo depende de los tramos anteriores de su familia.
        puntos = [(f, p, None) for f, p in self._pasos_por_lote]
        puntos.extend(k for k, tramo in self.tramos.items() if tramo.carga > 1)
        self._tramos_previos = {
            (f, p, i): tuple(
                k for k in self.tramos if k[0] == f and (
                    k[1] < p or (k[1] == p and (i is None or k[2] < i))
                )
            )
            for f, p, i in puntos
        }
        self._recursos_ruta = {
            f: tuple(self.recursos[paso.recurso] for paso in ruta)
            for f, ruta in self.rutas.items()
        }
        self._pausa_ventana: tuple[float, float] | None = None
        self._en_pausa = False
        for rec in self.recursos.values():
            rec._inact_libres = rec.libres if not rec.cola and rec.libres else 0
            rec._inact_desde = 0.0
            rec._on_inact = self._actualizar_inactividad

    def _duracion_traslado(self, familia, paso):
        """Devuelve la duración fija de traslado auxiliar para un paso si existe."""
        return self.traslados.get((familia, paso), 0.0)

    def _dt_ventana(self, desde, hasta):
        """Duración del intervalo ``[desde, hasta]`` dentro de la ventana de medida."""
        v0, v1 = self.ventana
        if hasta <= desde or hasta <= v0 or desde >= v1:
            return 0.0
        return min(hasta, v1) - max(desde, v0)

    def _actualizar_inactividad(self, recurso, nuevo, hasta=None):
        """Devenga la inactividad (y hambre por falta de medio) solo cuando cambia el recurso."""
        ahora = self.ahora if hasta is None else hasta
        anterior = recurso._inact_libres
        if anterior:
            dt = self._dt_ventana(recurso._inact_desde, ahora)
            if dt:
                t_lib = dt * anterior
                self._inactividad[recurso.nombre] += t_lib
                if recurso.nombre in self._esperando_medio:
                    self._hambre_con_carga_sin_medio[recurso.nombre] += t_lib
        recurso._inact_libres = nuevo
        recurso._inact_desde = ahora

    def _acumular_uso(self, grupo, hasta):
        """Devenga el tiempo de ocupación del grupo de flota antes de cambiar ``medios``."""
        n = self.medios[grupo]
        if n:
            dt = self._dt_ventana(self._uso_desde[grupo], hasta)
            if dt:
                self._uso[grupo] += n * dt
        self._uso_desde[grupo] = hasta

    def _vaciar_agr(self, hasta):
        """Devenga todas las esperas de agrupación abiertas antes de entrar en vaciado."""
        if not self._agr_desde:
            return
        for clave, desde in self._agr_desde.items():
            dt = self._dt_ventana(desde, hasta)
            if dt:
                self._stats[clave]["espera_agrupacion_s"] += dt
        self._agr_desde.clear()

    def _reconstruir_contar(self, hasta=None):
        """Clasifica las colas listas (o todas durante vaciado) y sincroniza ``_esperando_medio``."""
        colas_contar: list[tuple[dict, str]] = []
        esperando_medio: set[str] = set()
        completas = self._familias_completas
        en_vaciado = bool(completas)
        claves = self._colas_activas if en_vaciado else self._colas_listas
        if claves:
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
            for clave in claves:
                n_cola = len(colas[clave])
                tramo = tramos[clave]
                carga_req = tramo.carga
                if en_vaciado and n_cola < carga_req and clave[0] in completas and es_ultima(clave):
                    carga_req = n_cola
                if n_cola < carga_req:
                    colas_contar.append((stats[clave], "espera_agrupacion_s"))
                else:
                    limite = flota[tramo.grupo]
                    sin_medio = limite is not None and medios[tramo.grupo] >= limite
                    sin_destino = not cabe(tramo.destino, carga_req) or (
                        cmax_map[clave] and not admite_rec(dests[clave], carga_req)
                    )
                    if sin_medio and sin_destino:
                        colas_contar.append((stats[clave], "sin_medio_ni_destino_s"))
                    elif sin_medio:
                        colas_contar.append((stats[clave], "sin_medio_s"))
                        esperando_medio.add(dests[clave])
                    elif sin_destino:
                        colas_contar.append((stats[clave], "sin_destino_s"))
        if esperando_medio != self._esperando_medio:
            inst = self.ahora if hasta is None else hasta
            for nombre in self._esperando_medio ^ esperando_medio:
                rec = self.recursos[nombre]
                self._actualizar_inactividad(rec, rec._inact_libres, inst)
            self._esperando_medio = esperando_medio
        self._colas_contar = colas_contar
        self._contar_dirty = False

    def _sincronizar_pausa(self):
        """Divide los acumulados perezosos al cruzar el inicio o fin de pausa de calendario."""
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
            self._familias_completas = self._familias_admitidas()
        if not self._familias_completas:
            for clave in self._colas_activas:
                if len(self.colas[clave]) < self.tramos[clave].carga:
                    self._agr_desde.setdefault(clave, hito)
        self._reconstruir_contar(hito)
        self._manut_dirty = True

    def _contar(self, hasta=None):
        """Acumula de forma perezosa las esperas de colas listas o en vaciado hasta ``hasta``."""
        if hasta is None and self._pausa_ventana is not None:
            p0, p1 = self._pausa_ventana
            if (p0 <= self.ahora < p1) != self._en_pausa:
                self._sincronizar_pausa()
        ahora = self.ahora if hasta is None else hasta
        if ahora <= self._ultimo:
            return
        dt = self._dt_ventana(self._ultimo, ahora)
        if dt:
            if self._contar_dirty:
                self._reconstruir_contar(self._ultimo)
            for st, campo in self._colas_contar:
                st[campo] += dt
        self._ultimo = ahora

    def _crear(self, familia, identificador, instante):
        """Propaga la creación y marca recálculo si se completa la admisión parcial."""
        completa_ahora = (
            self.permitir_ultima_carga_parcial
            and familia not in self._familias_completas
            and (total := self._objetivo_llegadas_actual(familia)) > 0
            and self.creadas_por_familia.get(familia, 0) + 1 >= total
        )
        if completa_ahora:
            self._contar()
            self._vaciar_agr(self.ahora)
        super()._crear(familia, identificador, instante)
        if completa_ahora and self._admision_completa(familia):
            self._familias_completas.add(familia)
            self._contar_dirty = True
            self._manut_dirty = True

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
        """Agrega una pieza a la cola del tramo manteniendo los conjuntos activos."""
        cola = self.colas[clave]
        n = len(cola) + 1
        carga = self.tramos[clave].carga
        en_vaciado = bool(self._familias_completas)
        if en_vaciado or n == carga:
            self._contar()
        cola.append((identificador, instante))
        if n == 1:
            self._colas_activas.add(clave)
            if n >= carga:
                self._colas_listas.add(clave)
                self._manut_dirty = True
                self._contar_dirty = True
            elif en_vaciado:
                self._manut_dirty = True
                self._contar_dirty = True
            else:
                self._agr_desde[clave] = self.ahora
        elif n == carga:
            desde = self._agr_desde.pop(clave, None)
            if desde is not None:
                dt = self._dt_ventana(desde, self.ahora)
                if dt:
                    self._stats[clave]["espera_agrupacion_s"] += dt
            self._colas_listas.add(clave)
            self._manut_dirty = True
            self._contar_dirty = True
        elif en_vaciado:
            self._manut_dirty = True
            self._contar_dirty = True

    def _objetivo_llegadas_actual(self, familia):
        """Devuelve el total de entradas comprometidas en la etapa actual de calendario."""
        return self._total_llegadas.get(familia, 0)

    def _hay_piezas_antes(self, familia, paso, indice=None):
        """Indica si aún quedan piezas de la familia aguas arriba del punto indicado."""
        if familia not in self._familias_completas:
            return True
        # Las piezas en cola de retrabajo siguen en cuarentena hasta su reentrada.
        for f, _ in getattr(self, "en_cuarentena", ()):
            if f == familia:
                return True
        for clave in self._tramos_previos[familia, paso, indice]:
            if self.colas[clave] or self._vuelo_tramo[clave]:
                return True
        for rec in self._recursos_ruta[familia][:paso]:
            for (f_form, p_form), pcs in rec.formando.items():
                if f_form == _VUELO:
                    f_form, p_form = p_form
                if pcs and f_form == familia and p_form < paso:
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

    def _cerrar_lotes_parciales(self):
        """Espera al final del evento para no dividir una transferencia de varias piezas."""
        for clave, recurso in self._pasos_por_lote.items():
            if clave not in recurso.formando or recurso.formando.get((_VUELO, clave)):
                continue
            if not self._hay_piezas_antes(*clave):
                self._encolar_lote(recurso, *clave, tuple(recurso.formando.pop(clave)))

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
            if self._colas_listas or self._familias_completas:
                self._contar()
                self._contar_dirty = True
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
            if self._colas_listas or self._familias_completas:
                self._contar()
                self._contar_dirty = True
            self.ocupacion[nodo] -= cantidad
            self.entregado[nodo] -= cantidad
            self._manut_dirty = True

    def _terminar(self, nombre, indice):
        """Finaliza el paso en máquina y bloquea la descarga si el origen o destino está lleno."""
        if self._familias_completas:
            self._contar()
            self._manut_dirty = True
            self._contar_dirty = True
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
        ruta = self.rutas[familia]
        if (
            paso < len(ruta)
            and ruta[paso].recurso in self.cola_max_recurso
            and (self._colas_listas or self._familias_completas)
        ):
            self._contar()
            self._contar_dirty = True
        super()._entrar(familia, identificador, paso, lista_desde)

    def _aterrizar(self, familia, identificador, paso, destino):
        """Invalida la clasificación de colas al aterrizar un traslado auxiliar."""
        if familia in self._familias_completas:
            self._manut_dirty = True
        if destino in self.cola_max_recurso and (
            self._colas_listas or self._familias_completas
        ):
            self._contar()
            self._contar_dirty = True
        super()._aterrizar(familia, identificador, paso, destino)

    def _arrancar(self, nombre):
        """Devenga esperas de colas listas antes de retirar trabajo de un recurso con cola acotada."""
        if nombre in self.cola_max_recurso and (
            self._colas_listas or self._familias_completas
        ):
            recurso = self.recursos[nombre]
            if recurso.cola and recurso.libres:
                self._contar()
                self._contar_dirty = True
        super()._arrancar(nombre)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Libera la plaza de entrada retenida por las piezas al comenzar su proceso."""
        if nombre in self.cola_max_recurso:
            self._manut_dirty = True
            if self._colas_listas or self._familias_completas:
                self._contar_dirty = True
        for identificador, _ in piezas:
            nodo = self.en_entrada.pop((familia, identificador), None)
            if nodo is not None:
                self._liberar(nodo, 1)
        super()._ocupar(nombre, indice, familia, paso, piezas)

    def _activar(self):
        """Desbloquea máquinas en salida y despacha cargas completas elegibles por antigüedad."""
        if self._despachando:
            return
        if not self._manut_dirty:
            if self._contar_dirty:
                self._contar()
                self._reconstruir_contar()
            return
        if (
            not self._bloqueos_salida
            and not self._colas_listas
            and not self._familias_completas
        ):
            self._manut_dirty = False
            if self._contar_dirty:
                self._contar()
                self._reconstruir_contar()
            return
        self._despachando = True
        self._manut_dirty = False
        try:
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
                if self._familias_completas:
                    self._cerrar_lotes_parciales()
                for nombre, indice in list(self._bloqueos_salida):
                    unidad = self.recursos[nombre].parque[indice]
                    familia, paso, piezas, _ = unidad.trabajo
                    clave_sal = (familia, paso + 1)
                    nodo = self.cadenas[clave_sal][0].origen
                    if cabe(
                        nodo, len(piezas)
                    ) and not self._salida_bloqueada_por_cola_destino(clave_sal):
                        dt_bloq = self._dt_ventana(unidad.bloqueo_desde, self.ahora)
                        if dt_bloq:
                            self._bloqueo[nombre] += dt_bloq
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
                candidato = None
                completas = self._familias_completas
                claves = self._colas_activas if completas else self._colas_listas
                for clave in claves:
                    cola = colas[clave]
                    tramo = tramos[clave]
                    g = tramo.grupo
                    if flota[g] is not None and medios[g] >= flota[g]:
                        continue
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
                    opcion = (cola[cant - 1][1], clave, cant)
                    if candidato is None or opcion < candidato:
                        candidato = opcion
                if candidato is not None:
                    _, clave, cant = candidato
                    self._despachar(clave, colas[clave][:cant])
                    progreso = True
                if not progreso:
                    break
        finally:
            self._despachando = False
            if self._contar_dirty:
                self._contar()
                self._reconstruir_contar()

    def _soltar_unidad(self, nombre, indice):
        """Marca estado sucio de manutención al liberar la máquina."""
        if self._familias_completas:
            self._contar()
            self._manut_dirty = True
            self._contar_dirty = True
        super()._soltar_unidad(nombre, indice)

    def _abrir(self, nombre, indice):
        """Marca estado sucio de manutención al reabrir la máquina tras parada."""
        self._manut_dirty = True
        super()._abrir(nombre, indice)

    def _recoger_tramo(self, tramo, familia, ids):
        """Libera el nodo origen y pasa las piezas a tránsito activo."""
        self._manut_dirty = True
        self._liberar(tramo.origen, len(ids))
        for ident in ids:
            self.en_transito[(familia, ident)] = None

    def _listo_tramo(self, clave, tramo, familia, paso, indice, recurso_destino, ids):
        """Completa la llegada de un lote al siguiente tramo o al recurso destino."""
        if self._colas_listas or self._familias_completas:
            self._contar()
            self._contar_dirty = True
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

    def _entregar_tramo(self, clave, tramo, familia, paso, indice, recurso_destino, ids):
        """Registra entrega física en destino y aplica espera de destino si procede."""
        self._entregar(tramo.destino, len(ids))
        for ident in ids:
            self.en_transito[(familia, ident)] = tramo.destino
        if tramo.espera_destino_s:
            self.programar(
                self.ahora + tramo.espera_destino_s,
                det.LLEGADA,
                familia,
                ids[0],
                paso,
                self._listo_tramo,
                (clave, tramo, familia, paso, indice, recurso_destino, ids),
            )
        else:
            self._listo_tramo(clave, tramo, familia, paso, indice, recurso_destino, ids)

    def _retornar_tramo(self, grupo):
        """Libera el medio de transporte al completar el circuito de retorno."""
        self._acumular_uso(grupo, self.ahora)
        if self._colas_listas or self._familias_completas:
            self._contar()
            self._contar_dirty = True
        self._manut_dirty = True
        self.medios[grupo] -= 1

    def _despachar(self, clave, carga):
        """Reserva destino y medio, y programa recogida, entrega y retorno vacío del viaje."""
        self._contar()
        self._manut_dirty = True
        self._contar_dirty = True
        familia, paso, indice = clave
        tramo = self.tramos[clave]
        n_carga = len(carga)
        cola = self.colas[clave]
        del cola[:n_carga]
        if not cola:
            self._colas_activas.discard(clave)
            self._colas_listas.discard(clave)
            desde = self._agr_desde.pop(clave, None)
            if desde is not None:
                dt = self._dt_ventana(desde, self.ahora)
                if dt:
                    self._stats[clave]["espera_agrupacion_s"] += dt
        elif len(cola) < tramo.carga:
            self._colas_listas.discard(clave)
            if not self._familias_completas:
                self._agr_desde.setdefault(clave, self.ahora)
        self._vuelo_tramo[clave] += n_carga
        self._reservar(tramo.destino, n_carga)
        recurso_destino = self.puestos_destino[clave]
        if self._es_ultimo_mapa[clave]:
            self.en_vuelo_hacia[recurso_destino] += n_carga
        self._acumular_uso(tramo.grupo, self.ahora)
        self.medios[tramo.grupo] += 1
        if self.ventana[0] <= self.ahora < self.ventana[1]:
            self._stats[clave]["viajes"] += 1
        ids = [x[0] for x in carga]
        extra_ret = self._tiempo_retornar_extra(tramo)
        ahora = self.ahora
        primer_id = ids[0]
        self.programar(
            ahora + tramo.recogida_s,
            det.FIN,
            familia,
            primer_id,
            paso,
            self._recoger_tramo,
            (tramo, familia, ids),
        )
        llegada = ahora + tramo.recogida_s + tramo.ida_s + tramo.deposito_s
        self.programar(
            llegada,
            det.FIN,
            familia,
            primer_id,
            paso,
            self._entregar_tramo,
            (clave, tramo, familia, paso, indice, recurso_destino, ids),
        )
        self.programar(
            llegada + tramo.retorno_s + extra_ret,
            det.FIN,
            familia,
            primer_id,
            paso,
            self._retornar_tramo,
            (tramo.grupo,),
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
        self._vaciar_agr(self.ahora)
        for g in self.medios:
            self._acumular_uso(g, self.ahora)
        for rec in self.recursos.values():
            self._actualizar_inactividad(rec, rec._inact_libres)
        bloqueo = dict(self._bloqueo)
        for nombre, indice in self._bloqueos_salida:
            dt_bloq = self._dt_ventana(
                self.recursos[nombre].parque[indice].bloqueo_desde, self.ahora
            )
            if dt_bloq:
                bloqueo[nombre] += dt_bloq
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
