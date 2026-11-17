"""Capa estocástica sobre el motor determinista.

Con variación nula, sin fallos y sin transporte, los eventos coinciden con
``simulacion_determinista.Motor``. El fallo en máquina ocupada interrumpe el
tramo, retiene la pieza y reanuda el resto tras la reparación. El transporte
positivo es una hipótesis de retraso fijo entre pasos, no un layout medido.
"""

from __future__ import annotations

from dataclasses import dataclass
from heapq import heappush

from simulacion_determinista import simulacion_determinista as determinista

from .escenarios import MAX_EVENTOS, Politica, validar_politica
from .muestreo import duracion, exige_ciclo, exige_fallo, exponencial

AVERIADA = 4
_VUELO = "_vuelo"


@dataclass
class ResultadoEstocastico:
    base: determinista.Resultado
    reparacion_s: float
    espera_mantenimiento_s: float
    libre_s: float
    fallos: int


class MotorEstocastico(determinista.Motor):
    def __init__(
        self,
        rutas,
        parque,
        cola_max,
        politica: Politica,
        *,
        rng_ciclos=None,
        rng_fallos=None,
        horizonte_s: float | None = None,
    ):
        super().__init__(rutas, parque, cola_max)
        self.politica = politica
        self.rng_ciclos = rng_ciclos
        self.rng_fallos = rng_fallos
        self.horizonte_s = horizonte_s
        self.reparacion_s = 0.0
        self.espera_mantenimiento_s = 0.0
        self.libre_s = 0.0
        self.fallos = 0
        self.mantenedores_ocupados = 0
        self.cola_mant: list[tuple[str, int]] = []
        self.medios_ocupados = 0
        self.cola_medios: list[tuple] = []
        for recurso in self.recursos.values():
            for unidad in recurso.parque:
                unidad.libre_desde = 0.0
                unidad.token = 0
                unidad.interrumpida = False
                unidad.fallo_al_soltar = False
                unidad.reparacion_prevista = 0.0
                unidad.reparacion_inicio = None
                unidad.cuenta_fallos = 0
                unidad.liquidada = False

    def correr(
        self, llegadas, paradas=(), *, comprobar=False, limite_eventos=MAX_EVENTOS
    ):
        validar_politica(self.politica)
        exige_ciclo(self.politica, self.rng_ciclos)
        exige_fallo(self.politica, self.rng_fallos)
        self._comprobar_unidades()
        if self.horizonte_s is not None:
            self.secuencia += 1
            heappush(
                self.eventos,
                (self.horizonte_s, 99, 99, 0, 0, self.secuencia, self._cortar),
            )
        self._programar_fallos()
        base = super().correr(
            llegadas, paradas, comprobar=comprobar, limite_eventos=limite_eventos
        )
        return ResultadoEstocastico(
            base,
            self.reparacion_s,
            self.espera_mantenimiento_s,
            self.libre_s,
            self.fallos,
        )

    def _cortar(self):
        self.eventos.clear()

    def _comprobar_unidades(self):
        for fallo in self.politica.fallos:
            recurso = self.recursos.get(fallo.recurso)
            if recurso is None or fallo.unidad >= recurso.unidades:
                raise ValueError("fallo fuera de parque")

    def _programar_fallos(self):
        for fallo in self.politica.fallos:
            if self.horizonte_s is not None and fallo.inicio_s >= self.horizonte_s:
                continue
            self.programar(
                fallo.inicio_s,
                determinista.CIERRE,
                "",
                -1,
                fallo.unidad,
                lambda fallo=fallo: self._fallar(
                    fallo.recurso, fallo.unidad, fallo.reparacion_s
                ),
            )
        if self.politica.ley is None:
            return
        for nombre in sorted(self.recursos):
            for indice in range(self.recursos[nombre].unidades):
                self._siguiente_fallo(nombre, indice, 0.0)

    def _siguiente_fallo(self, nombre, indice, desde):
        ley = self.politica.ley
        unidad = self.recursos[nombre].parque[indice]
        if ley is None or unidad.cuenta_fallos >= ley.max_fallos_por_unidad:
            return
        espera = exponencial(self.rng_fallos, ley.media_ttf_s)
        reparacion = exponencial(self.rng_fallos, ley.media_reparacion_s)
        instante = desde + espera
        if self.horizonte_s is not None and instante >= self.horizonte_s:
            return
        self.programar(
            instante,
            determinista.CIERRE,
            "",
            -1,
            indice,
            lambda nombre=nombre, indice=indice, reparacion=reparacion: self._fallar(
                nombre, indice, reparacion
            ),
        )

    def _programar_llegada(self, llegada, ordinal):
        if self.horizonte_s is None:
            return super()._programar_llegada(llegada, ordinal)
        if ordinal >= llegada.piezas:
            return
        instante = llegada.inicio_s + ordinal * llegada.intervalo_s
        if instante >= self.horizonte_s:
            return
        super()._programar_llegada(llegada, ordinal)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        recurso = self.recursos[nombre]
        definicion = self.rutas[familia][paso]
        preparacion = 0.0
        proceso = 0.0
        cursor = 0.0
        tramos = []
        for sub in definicion.suboperaciones:
            contador = recurso.contadores.get(sub.grupo, 0)
            preparacion_unitaria = duracion(
                self.rng_ciclos, sub.preparacion_s, self.politica.cv_preparacion
            )
            proceso_unitario = duracion(
                self.rng_ciclos, sub.proceso_s, self.politica.cv_proceso
            )
            cobro = (
                determinista._inicios_de_lote(
                    contador, len(piezas), sub.lote_preparacion
                )
                * preparacion_unitaria
            )
            recurso.contadores[sub.grupo] = contador + len(piezas)
            inicio = cursor
            cursor += cobro
            fin_prep = cursor
            cursor += proceso_unitario
            preparacion += cobro
            proceso += proceso_unitario
            tramos.append((sub.id, inicio, fin_prep, cursor))
        unidad = recurso.parque[indice]
        self._sumar_libre(unidad)
        unidad.estado = determinista.OCUPADA
        unidad.inicio = self.ahora
        unidad.fin_trabajo = self.ahora + cursor
        unidad.preparacion = preparacion
        unidad.proceso = proceso
        unidad.trabajo = (familia, paso, piezas, tramos)
        unidad.interrumpida = False
        unidad.token += 1
        token = unidad.token
        self.programar(
            unidad.fin_trabajo,
            determinista.FIN,
            familia,
            piezas[0][0],
            paso,
            lambda nombre=nombre, indice=indice, token=token: self._terminar_si(
                nombre, indice, token
            ),
        )

    def _terminar_si(self, nombre, indice, token):
        unidad = self.recursos[nombre].parque[indice]
        if unidad.token != token or unidad.trabajo is None:
            return
        if unidad.estado != determinista.OCUPADA:
            return
        self._terminar(nombre, indice)

    def _soltar_unidad(self, nombre, indice):
        unidad = self.recursos[nombre].parque[indice]
        pendiente = unidad.fallo_al_soltar
        unidad.fallo_al_soltar = False
        super()._soltar_unidad(nombre, indice)
        if pendiente and unidad.estado == determinista.CERRADA:
            unidad.fallo_al_soltar = True
            return
        if unidad.estado != determinista.LIBRE:
            return
        if pendiente:
            unidad.estado = AVERIADA
            unidad.libre_desde = None
            self._pedir_mantenimiento(nombre, indice)
            return
        unidad.libre_desde = self.ahora

    def _abrir(self, nombre, indice):
        unidad = self.recursos[nombre].parque[indice]
        if unidad.estado != determinista.CERRADA:
            return
        pendiente = unidad.fallo_al_soltar
        unidad.fallo_al_soltar = False
        unidad.cerrar_hasta = None
        if pendiente:
            unidad.estado = AVERIADA
            self._pedir_mantenimiento(nombre, indice)
            return
        unidad.estado = determinista.LIBRE
        unidad.libre_desde = self.ahora
        self._arrancar(nombre)
        self._soltar_bloqueos(nombre)

    def _entrar(self, familia, identificador, paso, lista_desde):
        ruta = self.rutas[familia]
        politica = self.politica
        if paso <= 0 or paso >= len(ruta) or politica.transporte_s <= 0:
            return super()._entrar(familia, identificador, paso, lista_desde)
        destino = ruta[paso].recurso
        reserva = self.recursos[destino].formando.setdefault((_VUELO, familia), [])
        reserva.append((identificador, lista_desde))
        self._pedir_medio(familia, identificador, paso, destino)

    def _pedir_medio(self, familia, identificador, paso, destino):
        if self.politica.medios is None or self.medios_ocupados < self.politica.medios:
            if self.politica.medios is not None:
                self.medios_ocupados += 1
            self._salir_vuelo(familia, identificador, paso, destino)
            return
        self.cola_medios.append((familia, identificador, paso, destino))

    def _salir_vuelo(self, familia, identificador, paso, destino):
        self.programar(
            self.ahora + self.politica.transporte_s,
            determinista.LLEGADA,
            familia,
            identificador,
            paso,
            lambda familia=familia, identificador=identificador, paso=paso, destino=destino: (
                self._aterrizar(familia, identificador, paso, destino)
            ),
        )

    def _aterrizar(self, familia, identificador, paso, destino):
        if self.politica.medios is not None:
            self.medios_ocupados -= 1
        reserva = self.recursos[destino].formando.get((_VUELO, familia), [])
        self.recursos[destino].formando[(_VUELO, familia)] = [
            item for item in reserva if item[0] != identificador
        ]
        self._despachar_medios()
        if self.recursos[destino].cabe(self.ahora):
            super()._entrar(familia, identificador, paso, self.ahora)
            return
        self._entrar_reservado(familia, identificador, paso)

    def _despachar_medios(self):
        while self.cola_medios and (
            self.politica.medios is None or self.medios_ocupados < self.politica.medios
        ):
            familia, identificador, paso, destino = self.cola_medios.pop(0)
            if self.politica.medios is not None:
                self.medios_ocupados += 1
            self._salir_vuelo(familia, identificador, paso, destino)

    def _entrar_reservado(self, familia, identificador, paso):
        """La pieza ya tenía plaza: espera aunque el destino se pare en el vuelo."""
        definicion = self.rutas[familia][paso]
        recurso = self.recursos[definicion.recurso]
        clave = (familia, paso)
        grupo = recurso.formando.setdefault(clave, [])
        grupo.append((identificador, self.ahora))
        if len(grupo) < definicion.piezas_ciclo:
            return
        piezas = tuple(recurso.formando.pop(clave))
        for identificador_lote, desde in piezas:
            self.piezas[(familia, identificador_lote)]["formacion"] += (
                self.ahora - desde
            )
        recurso.cola.append((familia, paso, piezas))
        self._arrancar(definicion.recurso)

    def _fallar(self, nombre, indice, reparacion):
        unidad = self.recursos[nombre].parque[indice]
        if unidad.estado == AVERIADA or unidad.fallo_al_soltar:
            return
        self.fallos += 1
        unidad.cuenta_fallos += 1
        unidad.reparacion_prevista = reparacion
        if unidad.estado == determinista.OCUPADA:
            self._interrumpir(nombre, indice)
        elif unidad.estado == determinista.LIBRE:
            self._sumar_libre(unidad)
            unidad.estado = AVERIADA
            self._pedir_mantenimiento(nombre, indice)
        elif unidad.estado == determinista.BLOQUEADA:
            unidad.fallo_al_soltar = True
        else:
            raise ValueError("fallo durante una parada de calendario")

    def _interrumpir(self, nombre, indice):
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        familia, paso, piezas, tramos = unidad.trabajo
        elapsed = self.ahora - unidad.inicio
        nuevos = []
        hecho_prep = 0.0
        hecho_proc = 0.0
        for identificador_op, inicio, fin_prep, fin in tramos:
            if fin <= elapsed:
                hecho_prep += fin_prep - inicio
                hecho_proc += fin - fin_prep
                self._anotar_op(
                    piezas,
                    familia,
                    identificador_op,
                    unidad.inicio + inicio,
                    unidad.inicio + fin,
                    indice,
                )
                continue
            if inicio >= elapsed:
                nuevos.append(
                    (
                        identificador_op,
                        inicio - elapsed,
                        fin_prep - elapsed,
                        fin - elapsed,
                    )
                )
                continue
            if fin_prep > elapsed:
                hecho_prep += elapsed - inicio
            else:
                hecho_prep += fin_prep - inicio
                hecho_proc += elapsed - fin_prep
            self._anotar_op(
                piezas,
                familia,
                identificador_op,
                unidad.inicio + inicio,
                unidad.inicio + elapsed,
                indice,
            )
            nuevos.append(
                (
                    identificador_op,
                    0.0,
                    max(fin_prep - elapsed, 0.0),
                    fin - elapsed,
                )
            )
        recurso.preparacion_s += hecho_prep
        recurso.proceso_s += hecho_proc
        for identificador, _desde in piezas:
            self.piezas[(familia, identificador)]["sobre_recurso"] += (
                hecho_prep + hecho_proc
            )
        unidad.preparacion = sum(
            fin_prep - inicio for _op, inicio, fin_prep, _fin in nuevos
        )
        unidad.proceso = sum(fin - fin_prep for _op, _inicio, fin_prep, fin in nuevos)
        unidad.token += 1
        if not nuevos:
            unidad.preparacion = 0.0
            unidad.proceso = 0.0
            unidad.trabajo = (familia, paso, piezas, [])
            unidad.estado = determinista.OCUPADA
            unidad.fallo_al_soltar = True
            self._terminar(nombre, indice)
            return
        unidad.trabajo = (familia, paso, piezas, nuevos)
        unidad.estado = AVERIADA
        unidad.interrumpida = True
        self._pedir_mantenimiento(nombre, indice)

    def _anotar_op(self, piezas, familia, identificador_op, inicio, fin, indice):
        if fin <= inicio:
            return
        for identificador, _desde in piezas:
            self.piezas[(familia, identificador)]["ops"].append(
                (identificador_op, inicio, fin, indice)
            )

    def _pedir_mantenimiento(self, nombre, indice):
        unidad = self.recursos[nombre].parque[indice]
        unidad.espera_desde = self.ahora
        if self.mantenedores_ocupados < self.politica.mantenedores:
            self._iniciar_reparacion(nombre, indice)
            return
        self.cola_mant.append((nombre, indice))

    def _iniciar_reparacion(self, nombre, indice):
        unidad = self.recursos[nombre].parque[indice]
        self.mantenedores_ocupados += 1
        self.espera_mantenimiento_s += self.ahora - unidad.espera_desde
        unidad.reparacion_inicio = self.ahora
        duracion_rep = unidad.reparacion_prevista
        self.programar(
            self.ahora + duracion_rep,
            determinista.APERTURA,
            "",
            -1,
            indice,
            lambda nombre=nombre, indice=indice, duracion_rep=duracion_rep: (
                self._fin_reparacion(nombre, indice, duracion_rep)
            ),
        )

    def _fin_reparacion(self, nombre, indice, duracion_rep):
        self.mantenedores_ocupados -= 1
        self.reparacion_s += duracion_rep
        unidad = self.recursos[nombre].parque[indice]
        unidad.reparacion_inicio = None
        if (
            unidad.interrumpida
            and unidad.trabajo is not None
            and unidad.preparacion + unidad.proceso > 0
        ):
            self._reanudar(nombre, indice)
        else:
            unidad.interrumpida = False
            unidad.trabajo = None
            unidad.estado = determinista.LIBRE
            unidad.libre_desde = self.ahora
            if unidad.cerrar_hasta is not None and self.ahora < unidad.cerrar_hasta:
                unidad.estado = determinista.CERRADA
                unidad.libre_desde = None
            else:
                self._arrancar(nombre)
        self._despachar_mantenedores()
        self._soltar_bloqueos(nombre)
        if self.politica.ley is not None:
            self._siguiente_fallo(nombre, indice, self.ahora)

    def _despachar_mantenedores(self):
        while (
            self.cola_mant and self.mantenedores_ocupados < self.politica.mantenedores
        ):
            nombre, indice = self.cola_mant.pop(0)
            self._iniciar_reparacion(nombre, indice)

    def _reanudar(self, nombre, indice):
        unidad = self.recursos[nombre].parque[indice]
        unidad.estado = determinista.OCUPADA
        unidad.inicio = self.ahora
        unidad.fin_trabajo = self.ahora + unidad.preparacion + unidad.proceso
        unidad.token += 1
        token = unidad.token
        familia = unidad.trabajo[0]
        paso = unidad.trabajo[1]
        piezas = unidad.trabajo[2]
        self.programar(
            unidad.fin_trabajo,
            determinista.FIN,
            familia,
            piezas[0][0],
            paso,
            lambda nombre=nombre, indice=indice, token=token: self._terminar_si(
                nombre, indice, token
            ),
        )

    def _sumar_libre(self, unidad):
        if unidad.libre_desde is None:
            return
        self.libre_s += self.ahora - unidad.libre_desde
        unidad.libre_desde = None

    def _resultado(self, en_curso):
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                if unidad.estado == determinista.LIBRE:
                    self._sumar_libre(unidad)
                elif unidad.estado == determinista.OCUPADA and not unidad.liquidada:
                    self._liquidar_trabajo(nombre, indice)
                elif unidad.estado == AVERIADA and unidad.reparacion_inicio is not None:
                    self.reparacion_s += self.ahora - unidad.reparacion_inicio
                    unidad.reparacion_inicio = None
        return super()._resultado(en_curso)

    def _liquidar_trabajo(self, nombre, indice):
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        familia, _paso, piezas, tramos = unidad.trabajo
        elapsed = self.ahora - unidad.inicio
        hecho_prep = 0.0
        hecho_proc = 0.0
        for _op, inicio, fin_prep, fin in tramos:
            corte = min(fin, max(elapsed, inicio))
            if corte <= inicio:
                continue
            prep_hasta = min(corte, fin_prep)
            if prep_hasta > inicio:
                hecho_prep += prep_hasta - inicio
            if corte > fin_prep:
                hecho_proc += corte - max(inicio, fin_prep)
        recurso.preparacion_s += hecho_prep
        recurso.proceso_s += hecho_proc
        for identificador, _desde in piezas:
            self.piezas[(familia, identificador)]["sobre_recurso"] += (
                hecho_prep + hecho_proc
            )
        unidad.liquidada = True
