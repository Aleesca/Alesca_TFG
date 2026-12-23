"""Capa estocástica sobre el motor determinista.

Con variación nula, sin fallos y sin transporte, los eventos coinciden con
``simulacion_determinista.Motor`` (o con ``MotorPersonal`` cuando se aporta
``dotacion``). Con ``cv_proceso > 0`` y personal, cada suboperación se escala
mediante un único factor aleatorio ``proceso_unitario / sub.proceso_s``,
conservando la lognormal del ciclo y la semilla común respecto al modo sin
personal. El fallo en máquina ocupada interrumpe el tramo mediante
``preempt-resume``, libera de inmediato a la persona retenida o cancela la
petición en cola, retiene la pieza y reanuda el resto tras la reparación. El
transporte positivo es una hipótesis de retraso fijo entre pasos, no un layout
medido.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict, deque
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import NamedTuple

from simulacion_determinista import simulacion_determinista as determinista

from .escenarios import (
    LIMITE_EVENTOS_DEFECTO,
    RELOJ_OPERATIVO,
    RELOJ_PARED,
    LeyFallo,
    Politica,
    validar_politica,
)
from .muestreo import duracion, exige_ciclo, exige_fallo, exponencial
from .personal_planta import validar_personal

AVERIADA = 4
ESPERANDO_PERSONAL = 1
EJECUTANDO_MANUAL = 2
EJECUTANDO_AUTOMATICO = 3


class _Segmento(NamedTuple):
    """Tramo elemental de preparación o fase de atención dentro de un paso."""

    operacion: str
    duracion_s: float
    manual: bool
    es_prep: bool = False


@dataclass
class _Unidad(determinista._Unidad):
    """Añade a la unidad el estado de avería, reloj operativo y atención en curso."""

    token: int = 0  # Invalida los fines programados antes de una interrupción.
    interrumpida_desde: float | None = None
    fallo_al_soltar: bool = False
    espera_desde: float | None = None
    reparacion_prevista: float = 0.0
    reparacion_inicio: float | None = None
    cuenta_fallos: int = 0
    tope_fallos_alcanzado: bool = False
    # Exposición restante hasta el próximo fallo y única sonda que la vigila.
    ttf_operativo_restante: float | None = None
    reparacion_siguiente: float = 0.0
    op_fallo_desde: float | None = None
    op_fallo_token: int = 0
    op_fallo_en_cola: bool = False
    # Suboperación y segmento en curso cuando la fase depende de personal.
    subops_pendientes: deque = field(default_factory=deque)
    segmentos_sub: deque = field(default_factory=deque)
    segmento_actual: _Segmento | None = None
    duracion_segmento_s: float = 0.0
    escala: float = 1.0
    sub_actual_id: str | None = None
    sub_inicio_s: float = 0.0
    sub_anotada: bool = False
    fase_estado: int | None = None
    fase_inicio: float = 0.0
    fase_fin: float = 0.0
    persona_actual: int | None = None
    solicitud_personal_desde: float = 0.0
    traza_activa: dict | None = None


@dataclass(frozen=True)
class InstantaneaCorte:
    """Estado acumulado e instantáneo de la planta justo antes de los eventos de un corte."""

    instante_s: float
    entradas_por_familia: dict[str, int]
    terminadas_por_familia: dict[str, int]
    wip_por_familia: dict[str, int]
    fallos: int
    reparacion_s: float
    espera_mantenimiento_s: float
    en_reparacion: int
    en_espera_mantenimiento: int
    proceso_s: dict[str, float]
    preparacion_s: dict[str, float]
    bloqueo_s: dict[str, float]
    reparacion_por_recurso_s: dict[str, float]
    espera_mantenimiento_por_recurso_s: dict[str, float]
    fallos_por_recurso: dict[str, int]
    espera_personal_s: dict[str, float] = field(default_factory=dict)
    reserva_personal_s: dict[str, float] = field(default_factory=dict)
    peticiones_demoradas: dict[str, int] = field(default_factory=dict)


@dataclass
class ResultadoEstocastico:
    """Resultado agregado de una réplica estocástica con métricas de personal.

    En ambos modos (con y sin ``dotacion``), el tiempo que una pieza permanece
    retenida sobre una máquina ``AVERIADA`` se registra en ``averia_pieza_s`` y
    se excluye de ``base.espera_media_s`` (espera fuera de recurso) y de
    ``sobre_recurso_s`` (media por pieza terminada de preparación, proceso y
    bloqueo). Con ``horizonte_s``, ``espera_personal_pieza_s`` y
    ``averia_pieza_s`` incluyen también las piezas ``en_curso`` liquidadas al
    corte, mientras ``sobre_recurso_s`` promedia únicamente piezas terminadas.
    """

    base: determinista.Resultado
    reparacion_s: float
    espera_mantenimiento_s: float
    fallos: int
    espera_personal_s: dict[str, float] = field(default_factory=dict)
    espera_personal_pieza_s: dict[tuple[str, int], float] = field(default_factory=dict)
    reserva_personal_s: dict[str, float] = field(default_factory=dict)
    peticiones_demoradas: dict[str, int] = field(default_factory=dict)
    averia_pieza_s: dict[tuple[str, int], float] = field(default_factory=dict)
    sobre_recurso_s: dict[str, float] = field(default_factory=dict)
    traza_personal: tuple[dict, ...] = ()
    reparacion_por_recurso_s: dict[str, float] = field(default_factory=dict)
    espera_mantenimiento_por_recurso_s: dict[str, float] = field(default_factory=dict)
    fallos_por_recurso: dict[str, int] = field(default_factory=dict)
    instantaneas_cortes: tuple[InstantaneaCorte, ...] = ()
    eventos_procesados: int = 0
    max_fallos_por_unidad_observado: int = 0
    unidades_en_tope_fallos_por_recurso: dict[str, int] = field(default_factory=dict)
    tope_fallos_alcanzado: bool = False
    salidas_piezas: dict[str, tuple[tuple[int, float, float], ...]] = field(
        default_factory=dict
    )


class MotorEstocastico(determinista.Motor):
    """Motor de eventos discretos con variación, averías, transporte y personal."""

    def __init__(
        self,
        rutas,
        parque,
        cola_max,
        politica: Politica,
        *,
        rng_ciclos=None,
        rng_fallos=None,
        rng_ciclos_por_clave=None,
        rng_fallos_por_unidad=None,
        horizonte_s: float | None = None,
        dotacion: dict[str, int] | None = None,
        fases=None,
        grupo_por_recurso: dict[str, str] | None = None,
        registrar_traza: bool = True,
        cortes_s: Sequence[float] | None = None,
        conservar_intervalos: bool = True,
        traslados: dict[tuple[str, int], float] | None = None,
    ):
        """Inicializa el motor estocástico con o sin restricción de personal.

        ``traslados`` fija el transporte hacia cada ``(familia, paso)`` y sustituye
        al retraso común de la política.
        """
        super().__init__(rutas, parque, cola_max)
        self.politica = politica
        self.rng_ciclos = rng_ciclos
        self.rng_fallos = rng_fallos
        self.rng_ciclos_por_clave = rng_ciclos_por_clave
        self.rng_fallos_por_unidad = rng_fallos_por_unidad
        self.horizonte_s = math.inf if horizonte_s is None else horizonte_s
        self.traslados = traslados
        self._conservar_intervalos = conservar_intervalos
        self.cortes_s = sorted(float(t) for t in cortes_s or ())
        if any(not math.isfinite(t) or t < 0.0 for t in self.cortes_s):
            raise ValueError("corte")
        self._instantaneas_cortes: list[InstantaneaCorte] = []
        self.creadas_por_familia = dict.fromkeys(determinista.FAMILIAS, 0)
        self.fallos = 0
        self.reparacion_s = 0.0
        self.espera_mantenimiento_s = 0.0
        self.fallos_por_recurso = dict.fromkeys(parque, 0)
        self.reparacion_por_recurso_s = dict.fromkeys(parque, 0.0)
        self.espera_mantenimiento_por_recurso_s = dict.fromkeys(parque, 0.0)
        self.averia_pieza_s = defaultdict(float)
        self.mantenedores_ocupados = 0
        self.cola_mant: list[tuple[str, int]] = []
        self.medios_ocupados = 0
        self.cola_medios = deque()
        # Piezas en transporte hacia cada ``(familia, paso)``, con plaza reservada.
        self.en_vuelo = defaultdict(list)
        for recurso in self.recursos.values():
            recurso.parque = [_Unidad(_recurso=recurso) for _ in recurso.parque]

        self._con_personal = dotacion is not None
        self.dotacion = self.grupo_por_recurso = self.fases = None
        if self._con_personal:
            if fases is None:
                raise ValueError("faltan fases")
            self.grupo_por_recurso, self.dotacion, self.fases = validar_personal(
                rutas, parque, dotacion, fases, grupo_por_recurso
            )
            # Las colas pertenecen a cada unidad. Los tiempos nominales son comunes.
            self._segmentos_nominales = {
                op: tuple(_Segmento(op, float(f.duracion_s), f.manual) for f in tramos)
                for op, tramos in self.fases.items()
            }
        elif fases is not None or grupo_por_recurso is not None:
            raise ValueError("fases y grupo_por_recurso requieren dotacion")
        grupos = self.dotacion or {}
        atendidos = parque if self._con_personal else ()
        self.registrar_traza = registrar_traza
        self.libres = {g: list(range(n)) for g, n in grupos.items()}
        self.peticiones = {g: deque() for g in grupos}
        self.espera_personal_s = dict.fromkeys(atendidos, 0.0)
        self.espera_personal_pieza_s = defaultdict(float)
        self.reserva_personal_s = dict.fromkeys(atendidos, 0.0)
        self.peticiones_demoradas = dict.fromkeys(atendidos, 0)
        self.traza_personal: list[dict] = []

    def correr(
        self,
        llegadas,
        paradas=(),
        *,
        comprobar=False,
        limite_eventos=LIMITE_EVENTOS_DEFECTO,
    ):
        """Ejecuta la simulación estocástica y devuelve ``ResultadoEstocastico``."""
        if self._con_personal and paradas:
            raise ValueError(
                "usar cobertura continua; calendarios pendientes de relevo"
            )
        validar_politica(self.politica)
        exige_ciclo(self.politica, self.rng_ciclos)
        exige_fallo(self.politica, self.rng_fallos)
        self._comprobar_unidades()
        for t_corte in self.cortes_s:
            if t_corte <= self.horizonte_s:
                self.programar_hito(
                    t_corte, determinista.CORTE, self._capturar_corte, (t_corte,)
                )
        if self.horizonte_s < math.inf:
            self.programar_hito(
                self.horizonte_s, determinista.HORIZONTE, self.eventos.clear
            )
        self._programar_fallos()
        base = super().correr(
            llegadas, paradas, comprobar=comprobar, limite_eventos=limite_eventos
        )
        if comprobar:
            self._comprobar_traza_personal()
        unidades = [(n, u) for n, r in self.recursos.items() for u in r.parque]
        en_tope = Counter(n for n, u in unidades if u.tope_fallos_alcanzado)
        return ResultadoEstocastico(
            base=base,
            reparacion_s=self.reparacion_s,
            espera_mantenimiento_s=self.espera_mantenimiento_s,
            fallos=self.fallos,
            espera_personal_s=dict(self.espera_personal_s),
            espera_personal_pieza_s=dict(self.espera_personal_pieza_s),
            reserva_personal_s=dict(self.reserva_personal_s),
            peticiones_demoradas=dict(self.peticiones_demoradas),
            averia_pieza_s=dict(self.averia_pieza_s),
            sobre_recurso_s=self._sobre_recurso_medio(),
            traza_personal=tuple(self.traza_personal),
            reparacion_por_recurso_s=dict(self.reparacion_por_recurso_s),
            espera_mantenimiento_por_recurso_s=dict(
                self.espera_mantenimiento_por_recurso_s
            ),
            fallos_por_recurso=dict(self.fallos_por_recurso),
            instantaneas_cortes=tuple(self._instantaneas_cortes),
            eventos_procesados=self.eventos_procesados,
            max_fallos_por_unidad_observado=max(u.cuenta_fallos for _, u in unidades),
            unidades_en_tope_fallos_por_recurso=dict(en_tope),
            tope_fallos_alcanzado=bool(en_tope),
            salidas_piezas=self._salidas_piezas(),
        )

    def _sobre_recurso_medio(self) -> dict[str, float]:
        """Calcula la media por pieza terminada de preparación, proceso y bloqueo."""
        acumulado = dict.fromkeys(determinista.FAMILIAS, 0.0)
        cuentas = dict.fromkeys(determinista.FAMILIAS, 0)
        for clave, ficha in self.piezas.items():
            if ficha["fin"] is not None:
                cuentas[clave[0]] += 1
                acumulado[clave[0]] += (
                    ficha["sobre_recurso"]
                    - self.espera_personal_pieza_s.get(clave, 0.0)
                    - self.averia_pieza_s.get(clave, 0.0)
                )
        return determinista._medias(acumulado, cuentas)

    def _salidas_piezas(self):
        """Ordena por identificador la llegada y la salida de cada pieza terminada."""
        salidas = {f: [] for f in determinista.FAMILIAS}
        for (familia, identificador), ficha in self.piezas.items():
            if ficha["fin"] is not None:
                salidas[familia].append((identificador, ficha["llegada"], ficha["fin"]))
        return {f: tuple(sorted(lista)) for f, lista in salidas.items()}

    def _ley_de(self, nombre: str) -> LeyFallo | None:
        """Devuelve la ley de fallos aplicable al recurso ``nombre``."""
        leyes = self.politica.leyes_por_recurso
        return self.politica.ley if leyes is None else leyes.get(nombre)

    def _comprobar_unidades(self):
        """Comprueba que todos los fallos explícitos y leyes apunten a recursos válidos."""
        for fallo in self.politica.fallos:
            recurso = self.recursos.get(fallo.recurso)
            if recurso is None or fallo.unidad >= recurso.unidades:
                raise ValueError("fallo fuera de parque")
        if not self.recursos.keys() >= (self.politica.leyes_por_recurso or {}).keys():
            raise ValueError("ley de fallo fuera de parque")

    def _programar_fallos(self):
        """Programa fallos explícitos o el primer fallo aleatorio de cada unidad."""
        for fallo in self.politica.fallos:
            self._programar_fallo(
                fallo.recurso, fallo.unidad, fallo.inicio_s, fallo.reparacion_s
            )
        for nombre in sorted(self.recursos):
            ley = self._ley_de(nombre)
            if ley is None:
                continue
            for indice in range(self.recursos[nombre].unidades):
                if ley.reloj == RELOJ_OPERATIVO:
                    self._preparar_fallo_operativo(nombre, indice)
                else:
                    self._siguiente_fallo(nombre, indice)

    def _programar_fallo(self, nombre, indice, instante, reparacion):
        """Encola el fallo de una unidad si cae antes del horizonte."""
        if instante < self.horizonte_s:
            self.programar_hito(
                instante,
                determinista.CIERRE,
                self._fallar,
                (nombre, indice, reparacion),
                indice,
            )

    def _sortear_fallo(self, nombre, indice):
        """Extrae tiempo hasta el fallo y reparación, o None si la unidad llegó al tope."""
        ley = self._ley_de(nombre)
        unidad = self.recursos[nombre].parque[indice]
        if unidad.cuenta_fallos >= ley.max_fallos_por_unidad:
            unidad.tope_fallos_alcanzado = True
            return None
        rng = (
            self.rng_fallos
            if self.rng_fallos_por_unidad is None
            else self.rng_fallos_por_unidad[(nombre, indice)]
        )
        return exponencial(rng, ley.media_ttf_s), exponencial(
            rng, ley.media_reparacion_s
        )

    def _siguiente_fallo(self, nombre, indice):
        """Programa el siguiente fallo exponencial en reloj de pared."""
        sorteo = self._sortear_fallo(nombre, indice)
        if sorteo is not None:
            espera, reparacion = sorteo
            self._programar_fallo(nombre, indice, self.ahora + espera, reparacion)

    def _preparar_fallo_operativo(self, nombre, indice):
        """Sortea la próxima exposición en marcha y su reparación para la unidad."""
        sorteo = self._sortear_fallo(nombre, indice)
        self._fijar_fallo_operativo(nombre, indice, *(sorteo or (None, 0.0)))

    def _fijar_fallo_operativo(self, nombre, indice, ttf_s, reparacion_s):
        """Sustituye el fallo operativo pendiente e invalida su sonda anterior."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.op_fallo_desde = None
        unidad.op_fallo_en_cola = False
        unidad.op_fallo_token += 1
        unidad.ttf_operativo_restante = ttf_s
        unidad.reparacion_siguiente = reparacion_s

    def _programar_sonda_operativa(self, nombre, indice, instante):
        """Programa una única sonda de fallo operativo pendiente para la unidad."""
        if instante >= self.horizonte_s:
            return
        unidad = self.recursos[nombre].parque[indice]
        unidad.op_fallo_token += 1
        unidad.op_fallo_en_cola = True
        self.programar_hito(
            instante,
            determinista.CIERRE,
            self._fallar_operativo_si,
            (nombre, indice, unidad.op_fallo_token),
            indice,
        )

    def _activar_reloj_operativo(self, nombre, indice, limite_s=math.inf):
        """Reanuda el descuento de TTF operativo mientras la unidad está ``OCUPADA``.

        Mantiene a lo sumo una sonda pendiente por unidad en la cola de eventos:
        como la exposición solo avanza estando ocupada, la fecha del fallo no
        puede adelantarse a la sonda ya programada.
        """
        unidad = self.recursos[nombre].parque[indice]
        restante = unidad.ttf_operativo_restante
        if restante is None or unidad.op_fallo_desde is not None:
            return
        unidad.op_fallo_desde = self.ahora
        if restante <= limite_s and not (unidad.op_fallo_en_cola and restante > 0.0):
            self._programar_sonda_operativa(nombre, indice, self.ahora + restante)

    def _pausar_reloj_operativo(self, nombre, indice):
        """Congela el contador de TTF operativo al salir la unidad de ``OCUPADA``."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.op_fallo_desde is None:
            return
        consumido = max(0.0, self.ahora - unidad.op_fallo_desde)
        unidad.ttf_operativo_restante = max(
            0.0, unidad.ttf_operativo_restante - consumido
        )
        unidad.op_fallo_desde = None

    def _fallar_operativo_si(self, nombre, indice, token_op):
        """Ejecuta el fallo operativo si agotó su TTF o reprograma la sonda única."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.op_fallo_token != token_op:
            return determinista._EVENTO_OBSOLETO
        unidad.op_fallo_en_cola = False
        if unidad.op_fallo_desde is None or unidad.estado != determinista.OCUPADA:
            return determinista._EVENTO_OBSOLETO
        consumido = max(0.0, self.ahora - unidad.op_fallo_desde)
        restante = unidad.ttf_operativo_restante - consumido
        instante = self.ahora + restante
        if instante > self.ahora:
            unidad.ttf_operativo_restante = restante
            unidad.op_fallo_desde = self.ahora
            self._programar_sonda_operativa(nombre, indice, instante)
            return determinista._EVENTO_OBSOLETO
        unidad.op_fallo_desde = None
        unidad.ttf_operativo_restante = None
        self._fallar(nombre, indice, unidad.reparacion_siguiente)

    def _terminar(self, nombre, indice):
        """Congela el reloj operativo al concluir el paso y delega el cierre."""
        self._pausar_reloj_operativo(nombre, indice)
        super()._terminar(nombre, indice)

    def _crear(self, familia, identificador, instante):
        """Registra una pieza nueva por familia y delega la entrada."""
        self.creadas_por_familia[familia] += 1
        super()._crear(familia, identificador, instante)

    def _programar_llegada(self, llegada, ordinal):
        """Programa la llegada siguiente si cae antes del horizonte."""
        if llegada.inicio_s + ordinal * llegada.intervalo_s < self.horizonte_s:
            super()._programar_llegada(llegada, ordinal)

    def _muestrear_paso(self, nombre, familia, paso, n_piezas):
        """Sortea preparación y proceso de cada suboperación y avanza sus lotes."""
        recurso = self.recursos[nombre]
        rng = (
            self.rng_ciclos
            if self.rng_ciclos_por_clave is None
            else self.rng_ciclos_por_clave[(familia, nombre)]
        )
        muestras = []
        for sub in self.rutas[familia][paso].suboperaciones:
            preparacion = duracion(rng, sub.preparacion_s, self.politica.cv_preparacion)
            proceso = duracion(rng, sub.proceso_s, self.politica.cv_proceso)
            cobro = recurso.iniciar_lotes(sub, n_piezas) * preparacion
            muestras.append((sub, cobro, proceso))
        return muestras

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Ocupa una unidad con muestreo único de preparación y proceso por suboperación."""
        unidad = self.recursos[nombre].parque[indice]
        muestras = self._muestrear_paso(nombre, familia, paso, len(piezas))
        unidad.estado = determinista.OCUPADA
        unidad.inicio = self.ahora
        if self._con_personal:
            unidad.trabajo = (familia, paso, piezas, [])
            # El sorteo se hace al ocupar la unidad, aunque la fase empiece más tarde.
            unidad.subops_pendientes.extend(
                (sub.id, proceso / sub.proceso_s if sub.proceso_s else 1.0, cobro)
                for sub, cobro, proceso in muestras
            )
            self._activar_reloj_operativo(nombre, indice)
            self._suboperacion(nombre, indice)
            return
        unidad.preparacion = unidad.proceso = cursor = 0.0
        tramos = []
        for sub, cobro, proceso in muestras:
            inicio = cursor
            fin_prep = inicio + cobro
            cursor = fin_prep + proceso
            unidad.preparacion += cobro
            unidad.proceso += proceso
            tramos.append((sub.id, inicio, fin_prep, cursor))
        unidad.trabajo = (familia, paso, piezas, tramos)
        self._programar_paso(nombre, indice, self.ahora + cursor)

    def _programar_paso(self, nombre, indice, fin):
        """Encola un fin que la avería puede invalidar y activa el reloj operativo."""
        self._programar_fin(nombre, indice, fin, self._terminar_si)
        self._activar_reloj_operativo(nombre, indice, limite_s=fin - self.ahora)

    def _programar_fin(self, nombre, indice, fin, accion):
        """Encola el fin del trabajo en curso e invalida el que hubiera pendiente."""
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _tramos = unidad.trabajo
        unidad.token += 1
        self.programar(
            fin,
            determinista.FIN,
            familia,
            piezas[0][0],
            paso,
            accion,
            (nombre, indice, unidad.token),
        )

    def _terminar_si(self, nombre, indice, token):
        """Termina el paso sin personal si no fue invalidado por una avería."""
        if self.recursos[nombre].parque[indice].token != token:
            return determinista._EVENTO_OBSOLETO
        self._terminar(nombre, indice)

    def _suboperacion(self, nombre, indice):
        """Avanza a la siguiente suboperación o cierra el paso si no quedan."""
        unidad = self.recursos[nombre].parque[indice]
        if not unidad.subops_pendientes:
            self._terminar(nombre, indice)
            return
        sub_id, unidad.escala, cobro = unidad.subops_pendientes.popleft()
        unidad.sub_actual_id = sub_id
        unidad.sub_inicio_s = self.ahora
        unidad.sub_anotada = False
        if cobro > 0:
            unidad.segmentos_sub.append(_Segmento(f"{sub_id}:prep", cobro, True, True))
        unidad.segmentos_sub.extend(self._segmentos_nominales[sub_id])
        self._fases(nombre, indice)

    def _fases(self, nombre, indice):
        """Avanza al siguiente segmento de la suboperación actual o la cierra."""
        unidad = self.recursos[nombre].parque[indice]
        if not unidad.segmentos_sub:
            self._cerrar_subop_actual(unidad, indice)
            self._suboperacion(nombre, indice)
            return
        seg = unidad.segmento_actual = unidad.segmentos_sub.popleft()
        # Las fases nominales se comparten. Solo la unidad conserva el tiempo restante.
        unidad.duracion_segmento_s = (
            seg.duracion_s if seg.es_prep else seg.duracion_s * unidad.escala
        )
        self._iniciar_segmento_actual(nombre, indice)

    def _iniciar_segmento_actual(self, nombre, indice):
        """Arranca el segmento activo solicitando persona o programando fin automático."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.segmento_actual.manual and unidad.duracion_segmento_s > 0:
            self._solicitar(nombre, indice)
            return
        unidad.fase_estado = EJECUTANDO_AUTOMATICO
        self._programar_segmento(nombre, indice, self.ahora)

    def _programar_segmento(self, nombre, indice, inicio):
        """Fija el intervalo del segmento activo y encola su fin."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.fase_inicio = inicio
        unidad.fase_fin = inicio + unidad.duracion_segmento_s
        self._programar_fin(nombre, indice, unidad.fase_fin, self._fin_segmento_si)

    def _solicitar(self, nombre, indice):
        """Encola una petición de personal para la unidad y dispara el despacho."""
        unidad = self.recursos[nombre].parque[indice]
        grupo = self.grupo_por_recurso[nombre]
        unidad.fase_estado = ESPERANDO_PERSONAL
        unidad.solicitud_personal_desde = self.ahora
        unidad.token += 1
        self.peticiones[grupo].append((self.ahora, nombre, indice, unidad.token))
        self._despachar_personal(grupo)

    def _seleccionar_persona(self, grupo, nombre, indice):
        """Elige persona y traslado. None indica que el grupo entero debe esperar."""
        return min(self.libres[grupo]), 0.0

    def _despachar_personal(self, grupo):
        """Asigna FCFS personas libres del ``grupo`` a las peticiones en cola."""
        libres = self.libres[grupo]
        cola = self.peticiones[grupo]
        while libres and cola:
            solicitud, nombre, indice, _token = cola[0]
            asignacion = self._seleccionar_persona(grupo, nombre, indice)
            if asignacion is None:
                break
            cola.popleft()
            self._asignar_persona(grupo, nombre, indice, solicitud, asignacion)

    def _asignar_persona(self, grupo, nombre, indice, solicitud, asignacion):
        """Reserva a la persona elegida y programa el fin de la fase manual."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.persona_actual, traslado_s = asignacion
        self.libres[grupo].remove(unidad.persona_actual)
        self._imputar_espera_personal(nombre, unidad, self.ahora - solicitud)
        unidad.fase_estado = EJECUTANDO_MANUAL
        self._programar_segmento(nombre, indice, self.ahora + traslado_s)
        if self.registrar_traza:
            unidad.traza_activa = {
                "recurso": nombre,
                "grupo": grupo,
                "persona": unidad.persona_actual,
                "unidad": indice,
                "operacion": unidad.segmento_actual.operacion,
                "solicitud_s": solicitud,
                "inicio_s": unidad.fase_inicio,
                "fin_s": unidad.fase_fin,
            }
            self.traza_personal.append(unidad.traza_activa)

    def _imputar_espera_personal(self, nombre, unidad, espera: float) -> None:
        """Registra la espera de personal por petición y por pieza sobre la máquina."""
        if espera <= 0.0:
            return
        self.espera_personal_s[nombre] += espera
        self.peticiones_demoradas[nombre] += 1
        self._imputar_piezas(unidad, espera, self.espera_personal_pieza_s)

    def _imputar_piezas(self, unidad, tiempo: float, detalle=None) -> None:
        """Suma ``tiempo`` sobre el recurso, y en ``detalle``, a las piezas en máquina."""
        familia, _paso, piezas, _tramos = unidad.trabajo
        for identificador, _desde in piezas:
            clave = (familia, identificador)
            self.piezas[clave]["sobre_recurso"] += tiempo
            if detalle is not None:
                detalle[clave] += tiempo

    def _imputar_segmento(self, nombre, indice, unidad, hecho: float) -> str | None:
        """Devenga trabajo de un segmento y, si procede, libera la persona asignada."""
        recurso = self.recursos[nombre]
        if unidad.segmento_actual.es_prep:
            recurso.preparacion_s += hecho
        else:
            recurso.proceso_s += hecho
        self._imputar_piezas(unidad, hecho)
        manual = unidad.fase_estado == EJECUTANDO_MANUAL
        unidad.fase_estado = None
        if not manual:
            return None
        self.reserva_personal_s[nombre] += hecho
        if unidad.traza_activa is not None:
            if self.ahora < unidad.traza_activa["inicio_s"]:
                self.traza_personal.remove(unidad.traza_activa)
            else:
                unidad.traza_activa["fin_s"] = self.ahora
            unidad.traza_activa = None
        grupo = self.grupo_por_recurso[nombre]
        self._liberar_persona(grupo, nombre, indice, unidad)
        unidad.persona_actual = None
        return grupo

    def _liberar_persona(self, grupo, nombre, indice, unidad):
        """Devuelve la persona al grupo al terminar o interrumpirse la fase."""
        self.libres[grupo].append(unidad.persona_actual)

    def _fin_segmento_si(self, nombre, indice, token):
        """Cierra un segmento si la avería no invalidó su fin."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.token != token:
            return determinista._EVENTO_OBSOLETO
        grupo = self._imputar_segmento(
            nombre, indice, unidad, unidad.duracion_segmento_s
        )
        unidad.segmento_actual = None
        if grupo is not None and self.peticiones[grupo]:
            self._despachar_personal(grupo)
        self._fases(nombre, indice)

    def _cancelar_peticion(self, grupo, nombre, indice):
        """Elimina de la cola de personal el ticket activo de ``(nombre, indice)``."""
        self.peticiones[grupo] = deque(
            item for item in self.peticiones[grupo] if item[1:3] != (nombre, indice)
        )

    def _cerrar_subop_actual(self, unidad, indice) -> None:
        """Anota el último tramo de la suboperación, aunque sea nulo si es el único."""
        if self.ahora > unidad.sub_inicio_s or not unidad.sub_anotada:
            self._anotar_op(
                unidad,
                (unidad.sub_actual_id, unidad.sub_inicio_s, self.ahora, indice),
            )
        unidad.sub_actual_id = None

    def _partir_subop_actual(self, unidad, indice) -> None:
        """Anota el tramo no vacío de la suboperación que interrumpe una avería."""
        if self.ahora > unidad.sub_inicio_s:
            self._anotar_op(
                unidad,
                (unidad.sub_actual_id, unidad.sub_inicio_s, self.ahora, indice),
            )
            unidad.sub_anotada = True

    def _anotar_op(self, unidad, tramo):
        """Registra ``(operación, inicio, fin, unidad)`` en la ficha de cada pieza."""
        if self._conservar_intervalos:
            familia, _paso, piezas, _tramos = unidad.trabajo
            for identificador, _desde in piezas:
                self.piezas[(familia, identificador)]["ops"].append(tramo)

    def _tiene_trabajo_restante_personal(self, unidad) -> bool:
        """Indica si queda algún segmento con duración positiva en la unidad."""
        return any(
            seg.duracion_s * unidad.escala > 0 for seg in unidad.segmentos_sub
        ) or any(
            cobro > 0
            or any(seg.duracion_s * escala > 0 for seg in self._segmentos_nominales[op])
            for op, escala, cobro in unidad.subops_pendientes
        )

    def _soltar_unidad(self, nombre, indice):
        """Suelta la unidad tras terminar y aplica el fallo que esperaba a la descarga."""
        super()._soltar_unidad(nombre, indice)
        unidad = self.recursos[nombre].parque[indice]
        if unidad.fallo_al_soltar and unidad.estado == determinista.LIBRE:
            self._averiar_vacia(nombre, indice)

    def _abrir(self, nombre, indice):
        """Reabre la unidad tras una parada o aplica el fallo que esperaba."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.fallo_al_soltar and unidad.estado == determinista.CERRADA:
            unidad.cerrar_hasta = None
            self._averiar_vacia(nombre, indice)
        else:
            super()._abrir(nombre, indice)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Ingresa la pieza en el paso destino o inicia el transporte intermedio."""
        if (
            0 < paso < len(self.rutas[familia])
            and self._duracion_traslado(familia, paso) > 0
        ):
            self.en_vuelo[familia, paso].append(identificador)
            self.recursos[self.rutas[familia][paso].recurso]._esperando += 1
            self.cola_medios.append((familia, identificador, paso))
            self._despachar_medios()
        else:
            super()._entrar(familia, identificador, paso, lista_desde)

    def _duracion_traslado(self, familia, paso):
        """Devuelve el tiempo de viaje hacia un paso de la ruta."""
        if self.traslados is None:
            return self.politica.transporte_s
        return self.traslados.get((familia, paso), 0.0)

    def _despachar_medios(self):
        """Inicia por orden de llegada los transportes que tienen medio libre."""
        medios = self.politica.medios
        while self.cola_medios and (medios is None or self.medios_ocupados < medios):
            familia, identificador, paso = self.cola_medios.popleft()
            self.medios_ocupados += 1
            self.programar(
                self.ahora + self._duracion_traslado(familia, paso),
                determinista.LLEGADA,
                familia,
                identificador,
                paso,
                self._aterrizar,
                (familia, identificador, paso),
            )

    def _aterrizar(self, familia, identificador, paso):
        """Libera el medio e ingresa la pieza, que ya tenía plaza, en el destino."""
        definicion = self.rutas[familia][paso]
        recurso = self.recursos[definicion.recurso]
        self.medios_ocupados -= 1
        self.en_vuelo[familia, paso].remove(identificador)
        recurso._esperando -= 1
        self._despachar_medios()
        self._encolar(
            recurso, definicion.piezas_ciclo, familia, identificador, paso, self.ahora
        )

    def _fallar(self, nombre, indice, reparacion):
        """Aplica un fallo sobre la unidad según su estado actual."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.estado == AVERIADA or unidad.fallo_al_soltar:
            return
        self._pausar_reloj_operativo(nombre, indice)
        self.fallos += 1
        self.fallos_por_recurso[nombre] += 1
        unidad.cuenta_fallos += 1
        unidad.reparacion_prevista = reparacion
        if unidad.estado == determinista.OCUPADA:
            if self._con_personal:
                self._interrumpir_atencion(nombre, indice)
            else:
                self._interrumpir_paso(nombre, indice)
        elif unidad.estado == determinista.LIBRE:
            self._averiar_vacia(nombre, indice)
        elif unidad.estado == determinista.BLOQUEADA:
            unidad.fallo_al_soltar = True
        else:
            raise ValueError("fallo durante una parada de calendario")

    def _averiar_vacia(self, nombre, indice):
        """Avería una unidad sin pieza y pide mantenimiento."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.fallo_al_soltar = False
        unidad.estado = AVERIADA
        self._pedir_mantenimiento(nombre, indice)

    def _averiar_con_pieza(self, nombre, indice, grupo=None):
        """Retiene la pieza, reasigna a la persona liberada y pide mantenimiento."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.estado = AVERIADA
        unidad.interrumpida_desde = self.ahora
        if grupo is not None:
            self._despachar_personal(grupo)
        self._pedir_mantenimiento(nombre, indice)

    def _interrumpir_paso(self, nombre, indice):
        """Parte el paso sin personal y guarda los tramos que quedan por hacer."""
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, tramos = unidad.trabajo
        hecho = self.ahora - unidad.inicio
        self._devengar_tramos(nombre, unidad)
        pendientes = []
        for op, inicio, fin_prep, fin in tramos:
            desde, hasta = unidad.inicio + inicio, unidad.inicio + min(fin, hecho)
            if hasta > desde:
                self._anotar_op(unidad, (op, desde, hasta, indice))
            if fin > hecho:
                pendientes.append(
                    (
                        op,
                        max(inicio - hecho, 0.0),
                        max(fin_prep - hecho, 0.0),
                        fin - hecho,
                    )
                )
        unidad.token += 1
        unidad.trabajo = (familia, paso, piezas, pendientes)
        unidad.preparacion = sum((b - a for _op, a, b, _c in pendientes), 0.0)
        unidad.proceso = sum((c - b for _op, _a, b, c in pendientes), 0.0)
        if pendientes:
            self._averiar_con_pieza(nombre, indice)
        else:
            unidad.fallo_al_soltar = True
            self._terminar(nombre, indice)

    def _interrumpir_atencion(self, nombre, indice):
        """Interrumpe la fase en curso, libera a su persona y guarda el tiempo restante."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.token += 1
        if unidad.fase_estado == ESPERANDO_PERSONAL:
            self._abandonar_peticion(nombre, indice)
            self._partir_subop_actual(unidad, indice)
            self._averiar_con_pieza(nombre, indice)
            return
        hecho = self._hecho_segmento(unidad)
        restante = (
            0.0 if self.ahora >= unidad.fase_fin else unidad.duracion_segmento_s - hecho
        )
        if restante > 0:
            grupo = self._imputar_segmento(nombre, indice, unidad, hecho)
            unidad.duracion_segmento_s = restante
            self._partir_subop_actual(unidad, indice)
            self._averiar_con_pieza(nombre, indice, grupo)
            return
        # Fallo en el instante exacto de fin del segmento (CIERRE precede a FIN).
        grupo = self._imputar_segmento(
            nombre, indice, unidad, unidad.duracion_segmento_s
        )
        unidad.segmento_actual = None
        if self._tiene_trabajo_restante_personal(unidad):
            if unidad.segmentos_sub:
                self._partir_subop_actual(unidad, indice)
            else:
                self._cerrar_subop_actual(unidad, indice)
            self._averiar_con_pieza(nombre, indice, grupo)
            return
        # Solo quedan segmentos nulos o ninguno: el paso termina en este instante.
        self._partir_subop_actual(unidad, indice)
        unidad.segmentos_sub.clear()
        unidad.subops_pendientes.clear()
        unidad.fallo_al_soltar = True
        if grupo is not None:
            self._despachar_personal(grupo)
        self._terminar(nombre, indice)

    def _abandonar_peticion(self, nombre, indice):
        """Retira la petición de personal en cola e imputa la espera transcurrida."""
        unidad = self.recursos[nombre].parque[indice]
        self._cancelar_peticion(self.grupo_por_recurso[nombre], nombre, indice)
        self._imputar_espera_personal(
            nombre, unidad, self.ahora - unidad.solicitud_personal_desde
        )
        unidad.fase_estado = None

    def _pedir_mantenimiento(self, nombre, indice):
        """Solicita un mantenedor para la unidad averiada o la deja en espera."""
        self.recursos[nombre].parque[indice].espera_desde = self.ahora
        if self.mantenedores_ocupados < self.politica.mantenedores:
            self._iniciar_reparacion(nombre, indice)
        else:
            self.cola_mant.append((nombre, indice))

    def _iniciar_reparacion(self, nombre, indice):
        """Asigna un mantenedor y programa el fin de reparación."""
        unidad = self.recursos[nombre].parque[indice]
        self.mantenedores_ocupados += 1
        self._imputar_espera_mantenimiento(nombre, unidad)
        unidad.reparacion_inicio = self.ahora
        self.programar_hito(
            self.ahora + unidad.reparacion_prevista,
            determinista.APERTURA,
            self._fin_reparacion,
            (nombre, indice, unidad.reparacion_prevista),
            indice,
        )

    def _imputar_espera_mantenimiento(self, nombre, unidad):
        """Cierra la espera de mantenedor de una unidad averiada."""
        espera = self.ahora - unidad.espera_desde
        self.espera_mantenimiento_s += espera
        self.espera_mantenimiento_por_recurso_s[nombre] += espera
        unidad.espera_desde = None

    def _imputar_reparacion(self, nombre, unidad, duracion_rep):
        """Cierra la reparación en curso con la duración indicada."""
        self.reparacion_s += duracion_rep
        self.reparacion_por_recurso_s[nombre] += duracion_rep
        unidad.reparacion_inicio = None

    def _imputar_averia_pieza(self, unidad) -> bool:
        """Imputa la avería a las piezas retenidas e indica si había alguna."""
        if unidad.interrumpida_desde is None:
            return False
        self._imputar_piezas(
            unidad, self.ahora - unidad.interrumpida_desde, self.averia_pieza_s
        )
        unidad.interrumpida_desde = None
        return True

    def _fin_reparacion(self, nombre, indice, duracion_rep):
        """Completa la reparación, imputa el tiempo de avería y reanuda o libera."""
        unidad = self.recursos[nombre].parque[indice]
        self.mantenedores_ocupados -= 1
        self._imputar_reparacion(nombre, unidad, duracion_rep)
        tenia_pieza = self._imputar_averia_pieza(unidad)
        ley = self._ley_de(nombre)
        if ley is not None and ley.reloj == RELOJ_OPERATIVO:
            self._preparar_fallo_operativo(nombre, indice)
        if tenia_pieza:
            self._reanudar(nombre, indice)
        else:
            super()._soltar_unidad(nombre, indice)
            self._arrancar(nombre)
        self._despachar_mantenedores()
        self._soltar_bloqueos(nombre)
        if ley is not None and ley.reloj == RELOJ_PARED:
            self._siguiente_fallo(nombre, indice)

    def _despachar_mantenedores(self):
        """Despacha mantenedores libres hacia unidades averiadas en cola."""
        while (
            self.cola_mant and self.mantenedores_ocupados < self.politica.mantenedores
        ):
            self._iniciar_reparacion(*self.cola_mant.pop(0))

    def _reanudar(self, nombre, indice):
        """Reanuda el trabajo interrumpido tras concluir la reparación."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.estado = determinista.OCUPADA
        if not self._con_personal:
            unidad.inicio = self.ahora
            self._programar_paso(
                nombre, indice, self.ahora + unidad.preparacion + unidad.proceso
            )
            return
        unidad.sub_inicio_s = self.ahora
        self._activar_reloj_operativo(nombre, indice)
        if unidad.segmento_actual is not None:
            self._iniciar_segmento_actual(nombre, indice)
        elif unidad.sub_actual_id is not None:
            self._fases(nombre, indice)
        else:
            self._suboperacion(nombre, indice)

    def _conservacion(self):
        """Verifica invariantes de piezas, unidades, personal y cola de atención."""
        super()._conservacion()
        esperando = []
        asignadas = {g: [] for g in self.libres}
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                fase, persona = unidad.fase_estado, unidad.persona_actual
                atendible = self._con_personal and unidad.estado == determinista.OCUPADA
                if (
                    atendible != (fase is not None)
                    or (persona is not None) != (fase == EJECUTANDO_MANUAL)
                    or (atendible and None in (unidad.trabajo, unidad.segmento_actual))
                ):
                    raise RuntimeError(
                        f"Estado de atención incoherente en {nombre}[{indice}]"
                    )
                if persona is not None:
                    asignadas[self.grupo_por_recurso[nombre]].append(persona)
                if fase == ESPERANDO_PERSONAL:
                    esperando.append((nombre, indice, unidad.token))
        for grupo, libres in self.libres.items():
            if sorted(libres + asignadas[grupo]) != list(range(self.dotacion[grupo])):
                raise RuntimeError(f"No se conserva el personal del grupo {grupo}")
            if libres and self.peticiones[grupo]:
                raise RuntimeError(f"Grupo {grupo} con personas libres y peticiones")
        tickets = [
            ticket[1:]
            for grupo, cola in self.peticiones.items()
            for ticket in cola
            if self.grupo_por_recurso[ticket[1]] == grupo
        ]
        if sorted(tickets) != sorted(esperando):
            raise RuntimeError("Las peticiones no coinciden con las unidades en espera")

    def _comprobar_traza_personal(self):
        """Verifica que la traza de personal no tenga intervalos inválidos ni solapados."""
        ultimo_fin: dict[tuple[str, int], float] = {}
        for fila in sorted(
            self.traza_personal, key=lambda item: (item["inicio_s"], item["fin_s"])
        ):
            if fila["inicio_s"] < fila["solicitud_s"] - 1e-9:
                raise RuntimeError("Inicio anterior a solicitud en traza de personal")
            if fila["fin_s"] < fila["inicio_s"] - 1e-9:
                raise RuntimeError("Fin anterior a inicio en traza de personal")
            clave = (fila["grupo"], fila["persona"])
            if fila["inicio_s"] < ultimo_fin.get(clave, 0.0) - 1e-9:
                raise RuntimeError("Persona asignada a dos fases solapadas")
            ultimo_fin[clave] = fila["fin_s"]

    def _hecho_segmento(self, unidad) -> float:
        """Tiempo ya trabajado del segmento activo, sin contar el viaje de la persona."""
        return max(
            0.0, min(unidad.duracion_segmento_s, self.ahora - unidad.fase_inicio)
        )

    def _hecho_tramos(self, unidad) -> tuple[float, float]:
        """Preparación y proceso devengados del paso sin personal en curso."""
        hecho = self.ahora - unidad.inicio
        preparacion = proceso = 0.0
        for _op, inicio, fin_prep, fin in unidad.trabajo[3]:
            corte = min(fin, hecho)
            if corte > inicio:
                preparacion += min(corte, fin_prep) - inicio
                proceso += max(corte - fin_prep, 0.0)
        return preparacion, proceso

    def _devengar_tramos(self, nombre, unidad):
        """Imputa al recurso y a sus piezas el trabajo sin personal ya realizado."""
        preparacion, proceso = self._hecho_tramos(unidad)
        self.recursos[nombre].preparacion_s += preparacion
        self.recursos[nombre].proceso_s += proceso
        self._imputar_piezas(unidad, preparacion + proceso)

    def _capturar_corte(self, instante_s: float) -> None:
        """Captura acumulados y estados fraccionando los tramos que cruzan ``instante_s``."""
        terminadas = dict(self.terminadas)
        proceso_s = {n: r.proceso_s for n, r in self.recursos.items()}
        preparacion_s = {n: r.preparacion_s for n, r in self.recursos.items()}
        bloqueo_s = {n: r.bloqueo_s for n, r in self.recursos.items()}
        reparacion_s = self.reparacion_s
        espera_mantenimiento_s = self.espera_mantenimiento_s
        reparacion_por_recurso_s = dict(self.reparacion_por_recurso_s)
        espera_mant_por_recurso_s = dict(self.espera_mantenimiento_por_recurso_s)
        espera_personal_s = dict(self.espera_personal_s)
        reserva_personal_s = dict(self.reserva_personal_s)
        en_reparacion = en_espera_mantenimiento = 0
        for nombre, recurso in self.recursos.items():
            for unidad in recurso.parque:
                if unidad.estado == determinista.OCUPADA:
                    if not self._con_personal:
                        preparacion, proceso = self._hecho_tramos(unidad)
                        preparacion_s[nombre] += preparacion
                        proceso_s[nombre] += proceso
                    elif unidad.fase_estado == ESPERANDO_PERSONAL:
                        espera_personal_s[nombre] += (
                            self.ahora - unidad.solicitud_personal_desde
                        )
                    else:
                        hecho = self._hecho_segmento(unidad)
                        es_prep = unidad.segmento_actual.es_prep
                        (preparacion_s if es_prep else proceso_s)[nombre] += hecho
                        if unidad.fase_estado == EJECUTANDO_MANUAL:
                            reserva_personal_s[nombre] += hecho
                elif unidad.estado == determinista.BLOQUEADA:
                    bloqueo_s[nombre] += self.ahora - unidad.bloqueo_desde
                elif unidad.reparacion_inicio is not None:
                    en_reparacion += 1
                    parcial = self.ahora - unidad.reparacion_inicio
                    reparacion_s += parcial
                    reparacion_por_recurso_s[nombre] += parcial
                elif unidad.espera_desde is not None:
                    en_espera_mantenimiento += 1
                    parcial = self.ahora - unidad.espera_desde
                    espera_mantenimiento_s += parcial
                    espera_mant_por_recurso_s[nombre] += parcial
        self._instantaneas_cortes.append(
            InstantaneaCorte(
                instante_s=instante_s,
                entradas_por_familia=dict(self.creadas_por_familia),
                terminadas_por_familia=terminadas,
                wip_por_familia={
                    f: n - terminadas[f] for f, n in self.creadas_por_familia.items()
                },
                fallos=self.fallos,
                reparacion_s=reparacion_s,
                espera_mantenimiento_s=espera_mantenimiento_s,
                en_reparacion=en_reparacion,
                en_espera_mantenimiento=en_espera_mantenimiento,
                proceso_s=proceso_s,
                preparacion_s=preparacion_s,
                bloqueo_s=bloqueo_s,
                reparacion_por_recurso_s=reparacion_por_recurso_s,
                espera_mantenimiento_por_recurso_s=espera_mant_por_recurso_s,
                fallos_por_recurso=dict(self.fallos_por_recurso),
                espera_personal_s=espera_personal_s,
                reserva_personal_s=reserva_personal_s,
                peticiones_demoradas=dict(self.peticiones_demoradas),
            )
        )

    def _resultado(self, en_curso):
        """Liquida trabajo y averías en curso al cierre y delega en el motor base."""
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                if unidad.estado == determinista.OCUPADA:
                    if not self._con_personal:
                        self._devengar_tramos(nombre, unidad)
                    elif unidad.fase_estado == ESPERANDO_PERSONAL:
                        self._abandonar_peticion(nombre, indice)
                    else:
                        self._imputar_segmento(
                            nombre, indice, unidad, self._hecho_segmento(unidad)
                        )
                elif unidad.estado == AVERIADA:
                    if unidad.reparacion_inicio is not None:
                        self._imputar_reparacion(
                            nombre, unidad, self.ahora - unidad.reparacion_inicio
                        )
                    else:
                        self._imputar_espera_mantenimiento(nombre, unidad)
                    self._imputar_averia_pieza(unidad)
        return super()._resultado(en_curso)
