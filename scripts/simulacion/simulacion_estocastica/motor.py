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
from collections import defaultdict, deque
from collections.abc import Sequence
from dataclasses import dataclass, field
from heapq import heappush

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

AVERIADA = 4
ESPERANDO_PERSONAL = 1
EJECUTANDO_MANUAL = 2
EJECUTANDO_AUTOMATICO = 3
_VUELO = "_vuelo"


def validar_personal(
    rutas, parque, dotacion, fases, grupo_por_recurso=None
) -> tuple[dict[str, str], dict[str, int], dict[str, tuple]]:
    """Valida dotación, mapa de grupos y fases de atención devolviendo copias defensivas."""
    mapa_grupos = (
        {recurso: recurso for recurso in parque}
        if grupo_por_recurso is None
        else dict(grupo_por_recurso)
    )
    if set(mapa_grupos) != set(parque) or set(dotacion) != set(mapa_grupos.values()):
        raise ValueError("dotacion incompleta")
    dotacion_copia = dict(dotacion)
    for n in dotacion_copia.values():
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError("dotacion entera positiva obligatoria")
    fases_copia: dict[str, tuple] = {}
    for ruta in rutas.values():
        for paso in ruta:
            for sub in paso.suboperaciones:
                lista = fases.get(sub.id)
                if not lista:
                    raise ValueError(f"faltan fases: {sub.id}")
                tramos = tuple(lista)
                for fase in tramos:
                    if (
                        isinstance(fase.duracion_s, bool)
                        or not isinstance(fase.duracion_s, int | float)
                        or not math.isfinite(fase.duracion_s)
                        or fase.duracion_s < 0
                        or not isinstance(fase.manual, bool)
                        or not isinstance(fase.fundamento, str)
                        or not fase.fundamento.strip()
                    ):
                        raise ValueError("fase incompleta")
                if not math.isclose(
                    sum(f.duracion_s for f in tramos),
                    sub.proceso_s,
                    rel_tol=1e-9,
                    abs_tol=1e-6,
                ):
                    raise ValueError(f"fases no concilian ciclo: {sub.id}")
                fases_copia[sub.id] = tramos
    return mapa_grupos, dotacion_copia, fases_copia


@dataclass(slots=True)
class _Segmento:
    """Tramo elemental de preparación o fase de atención dentro de un paso."""

    sub_id: str
    operacion: str
    duracion_s: float
    manual: bool
    es_prep: bool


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


def _parcial_tramos_sin_personal(tramos, elapsed: float) -> tuple[float, float]:
    """Calcula la preparación y el proceso devengados hasta ``elapsed`` sin personal."""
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
    return hecho_prep, hecho_proc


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
    libre_s: float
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
    ):
        """Inicializa el motor estocástico con o sin restricción de personal."""
        super().__init__(rutas, parque, cola_max)
        self.politica = politica
        self.rng_ciclos = rng_ciclos
        self.rng_fallos = rng_fallos
        self.rng_ciclos_por_clave = (
            dict(rng_ciclos_por_clave) if rng_ciclos_por_clave is not None else None
        )
        self.rng_fallos_por_unidad = (
            dict(rng_fallos_por_unidad) if rng_fallos_por_unidad is not None else None
        )
        self.horizonte_s = horizonte_s
        self.conservar_intervalos = bool(conservar_intervalos)
        self._conservar_intervalos = self.conservar_intervalos
        if cortes_s is None:
            self.cortes_s: tuple[float, ...] = ()
        else:
            cortes_val = []
            for t in cortes_s:
                if isinstance(t, bool) or not isinstance(t, int | float):
                    raise TypeError("corte")
                tf = float(t)
                if not math.isfinite(tf) or tf < 0.0:
                    raise ValueError("corte")
                cortes_val.append(tf)
            self.cortes_s = tuple(sorted(cortes_val))
        self._instantaneas_cortes: list[InstantaneaCorte] = []
        self._familias_conocidas = tuple(dict.fromkeys((*determinista.FAMILIAS, *rutas)))
        self.creadas_por_familia: dict[str, int] = dict.fromkeys(
            self._familias_conocidas, 0
        )
        self.reparacion_s = 0.0
        self.espera_mantenimiento_s = 0.0
        self.libre_s = 0.0
        self.fallos = 0
        self.reparacion_por_recurso_s: dict[str, float] = {r: 0.0 for r in parque}
        self.espera_mantenimiento_por_recurso_s: dict[str, float] = {
            r: 0.0 for r in parque
        }
        self.fallos_por_recurso: dict[str, int] = {r: 0 for r in parque}
        self.mantenedores_ocupados = 0
        self.cola_mant: list[tuple[str, int]] = []
        self.medios_ocupados = 0
        self.cola_medios: list[tuple] = []
        self.averia_pieza_s: defaultdict[tuple[str, int], float] = defaultdict(float)

        if dotacion is None:
            if fases is not None or grupo_por_recurso is not None:
                raise ValueError("fases y grupo_por_recurso requieren dotacion")
            self._con_personal = False
            self.dotacion = None
            self.grupo_por_recurso = None
            self.fases = None
            self.registrar_traza = False
            self.libres: dict[str, list[int]] = {}
            self.peticiones: dict[str, deque] = {}
            self.espera_personal_s: dict[str, float] = {}
            self.espera_personal_pieza_s: defaultdict[tuple[str, int], float] = (
                defaultdict(float)
            )
            self.reserva_personal_s: dict[str, float] = {}
            self.peticiones_demoradas: dict[str, int] = {}
            self.traza_personal: list[dict] = []
        else:
            if fases is None:
                raise ValueError("faltan fases")
            self.grupo_por_recurso, self.dotacion, self.fases = validar_personal(
                rutas, parque, dotacion, fases, grupo_por_recurso
            )
            self._con_personal = True
            self.registrar_traza = bool(registrar_traza)
            self.libres = {g: list(range(n)) for g, n in self.dotacion.items()}
            self.peticiones = {g: deque() for g in self.dotacion}
            self.espera_personal_s = {r: 0.0 for r in parque}
            self.espera_personal_pieza_s = defaultdict(float)
            self.reserva_personal_s = {r: 0.0 for r in parque}
            self.peticiones_demoradas = {r: 0 for r in parque}
            self.traza_personal = []

        for recurso in self.recursos.values():
            for unidad in recurso.parque:
                unidad.libre_desde = 0.0
                unidad.token = 0
                unidad.interrumpida = False
                unidad.interrupcion_inicio = None
                unidad.fallo_al_soltar = False
                unidad.reparacion_prevista = 0.0
                unidad.reparacion_inicio = None
                unidad.espera_desde = None
                unidad.cuenta_fallos = 0
                unidad.op_fallo_desde = None
                unidad.op_fallo_programado_en = None
                unidad.ttf_operativo_restante = None
                unidad.reparacion_siguiente = 0.0
                unidad.op_fallo_token = 0
                unidad.tope_fallos_alcanzado = False
                unidad.liquidada = False
                unidad.fase_estado = None
                unidad.sub_actual_id = None
                unidad.sub_inicio_s = 0.0
                unidad.sub_anotada = False
                unidad.segmento_actual = None
                unidad.segmentos_sub = deque()
                unidad.subops_pendientes = deque()
                unidad.persona_actual = None
                unidad.solicitud_personal_desde = 0.0
                unidad.fase_inicio = 0.0
                unidad.fase_fin = 0.0
                unidad.traza_activa = None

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
            if self.horizonte_s is not None and t_corte > self.horizonte_s:
                continue
            self.secuencia += 1
            heappush(
                self.eventos,
                (
                    t_corte,
                    -1,
                    -1,
                    -1,
                    -1,
                    self.secuencia,
                    lambda t=t_corte: self._capturar_corte(t),
                ),
            )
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
        if comprobar and self._con_personal and self.registrar_traza:
            self._comprobar_traza_personal()
        max_fallos_obs = 0
        unidades_tope: dict[str, int] = {}
        for nombre, recurso in self.recursos.items():
            en_tope = sum(1 for u in recurso.parque if u.tope_fallos_alcanzado)
            if en_tope:
                unidades_tope[nombre] = en_tope
            for u in recurso.parque:
                max_fallos_obs = max(max_fallos_obs, u.cuenta_fallos)
        return ResultadoEstocastico(
            base=base,
            reparacion_s=self.reparacion_s,
            espera_mantenimiento_s=self.espera_mantenimiento_s,
            libre_s=self.libre_s,
            fallos=self.fallos,
            espera_personal_s=(
                dict(self.espera_personal_s) if self._con_personal else {}
            ),
            espera_personal_pieza_s=(
                dict(self.espera_personal_pieza_s) if self._con_personal else {}
            ),
            reserva_personal_s=(
                dict(self.reserva_personal_s) if self._con_personal else {}
            ),
            peticiones_demoradas=(
                dict(self.peticiones_demoradas) if self._con_personal else {}
            ),
            averia_pieza_s=dict(self.averia_pieza_s),
            sobre_recurso_s=self._sobre_recurso_medio(),
            traza_personal=(
                tuple(self.traza_personal)
                if self._con_personal and self.registrar_traza
                else ()
            ),
            reparacion_por_recurso_s=dict(self.reparacion_por_recurso_s),
            espera_mantenimiento_por_recurso_s=dict(
                self.espera_mantenimiento_por_recurso_s
            ),
            fallos_por_recurso=dict(self.fallos_por_recurso),
            instantaneas_cortes=tuple(self._instantaneas_cortes),
            eventos_procesados=int(self.eventos_procesados),
            max_fallos_por_unidad_observado=max_fallos_obs,
            unidades_en_tope_fallos_por_recurso=unidades_tope,
            tope_fallos_alcanzado=bool(unidades_tope),
            salidas_piezas=self._salidas_piezas,
        )

    def _sobre_recurso_medio(self) -> dict[str, float]:
        """Calcula la media por pieza terminada de preparación, proceso y bloqueo."""
        familias = tuple(dict.fromkeys((*determinista.FAMILIAS, *self.rutas)))
        acumulado = dict.fromkeys(familias, 0.0)
        cuentas = dict.fromkeys(familias, 0)
        for (familia, identificador), ficha in self.piezas.items():
            if ficha["fin"] is None:
                continue
            clave = (familia, identificador)
            cuentas[familia] += 1
            acumulado[familia] += (
                ficha["sobre_recurso"]
                - self.espera_personal_pieza_s.get(clave, 0.0)
                - self.averia_pieza_s.get(clave, 0.0)
            )
        return {
            familia: (
                acumulado[familia] / cuentas[familia] if cuentas[familia] else 0.0
            )
            for familia in familias
        }

    def _cortar(self):
        """Detiene la cola de eventos al alcanzar el horizonte configurado."""
        self.eventos.clear()

    def _ley_de(self, nombre: str) -> LeyFallo | None:
        """Devuelve la ley de fallos aplicable al recurso ``nombre``."""
        if self.politica.leyes_por_recurso is not None:
            return self.politica.leyes_por_recurso.get(nombre)
        return self.politica.ley

    def _comprobar_unidades(self):
        """Comprueba que todos los fallos explícitos y leyes apunten a recursos válidos."""
        for fallo in self.politica.fallos:
            recurso = self.recursos.get(fallo.recurso)
            if recurso is None or fallo.unidad >= recurso.unidades:
                raise ValueError("fallo fuera de parque")
        if self.politica.leyes_por_recurso is not None:
            for nombre in self.politica.leyes_por_recurso:
                if nombre not in self.recursos:
                    raise ValueError("ley de fallo fuera de parque")

    def _programar_fallos(self):
        """Programa fallos explícitos o el primer fallo aleatorio de cada unidad."""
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
        if self.politica.ley is None and not self.politica.leyes_por_recurso:
            return
        for nombre in sorted(self.recursos):
            ley = self._ley_de(nombre)
            if ley is None:
                continue
            for indice in range(self.recursos[nombre].unidades):
                if ley.reloj == RELOJ_OPERATIVO:
                    self._preparar_fallo_operativo(nombre, indice)
                else:
                    self._siguiente_fallo(nombre, indice, 0.0)

    def _siguiente_fallo(self, nombre, indice, desde):
        """Programa el siguiente fallo exponencial en reloj de pared."""
        ley = self._ley_de(nombre)
        unidad = self.recursos[nombre].parque[indice]
        if ley is None:
            return
        if unidad.cuenta_fallos >= ley.max_fallos_por_unidad:
            unidad.tope_fallos_alcanzado = True
            return
        rng_f = (
            self.rng_fallos_por_unidad[(nombre, indice)]
            if self.rng_fallos_por_unidad is not None
            else self.rng_fallos
        )
        espera = exponencial(rng_f, ley.media_ttf_s)
        reparacion = exponencial(rng_f, ley.media_reparacion_s)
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

    def _preparar_fallo_operativo(self, nombre, indice):
        """Extrae el próximo TTF operativo (busy-time) y reparación para la unidad."""
        ley = self._ley_de(nombre)
        unidad = self.recursos[nombre].parque[indice]
        unidad.op_fallo_desde = None
        unidad.op_fallo_programado_en = None
        unidad.op_fallo_token += 1
        if ley is None:
            unidad.ttf_operativo_restante = None
            unidad.reparacion_siguiente = 0.0
            return
        if unidad.cuenta_fallos >= ley.max_fallos_por_unidad:
            unidad.tope_fallos_alcanzado = True
            unidad.ttf_operativo_restante = None
            unidad.reparacion_siguiente = 0.0
            return
        rng_f = (
            self.rng_fallos_por_unidad[(nombre, indice)]
            if self.rng_fallos_por_unidad is not None
            else self.rng_fallos
        )
        unidad.ttf_operativo_restante = exponencial(rng_f, ley.media_ttf_s)
        unidad.reparacion_siguiente = exponencial(
            rng_f, ley.media_reparacion_s
        )

    def _programar_sonda_operativa(self, nombre, indice, instante):
        """Programa una única sonda de fallo operativo pendiente para la unidad."""
        if self.horizonte_s is not None and instante >= self.horizonte_s:
            return
        unidad = self.recursos[nombre].parque[indice]
        unidad.op_fallo_token += 1
        unidad.op_fallo_programado_en = instante
        self.programar(
            instante,
            determinista.CIERRE,
            "",
            -1,
            indice,
            self._fallar_operativo_si,
            (nombre, indice, unidad.op_fallo_token),
        )

    def _activar_reloj_operativo(
        self, nombre, indice, limite_s: float | None = None
    ):
        """Reanuda el descuento de TTF operativo mientras la unidad está ``OCUPADA``.

        Mantiene a lo sumo una sonda pendiente por unidad en la cola de eventos:
        como la exposición solo avanza estando ocupada, la fecha del fallo no
        puede adelantarse a la sonda ya programada.
        """
        unidad = self.recursos[nombre].parque[indice]
        if unidad.ttf_operativo_restante is None or unidad.op_fallo_desde is not None:
            return
        unidad.op_fallo_desde = self.ahora
        if limite_s is not None and unidad.ttf_operativo_restante > limite_s:
            return
        if unidad.op_fallo_programado_en is not None and unidad.ttf_operativo_restante > 0.0:
            return
        self._programar_sonda_operativa(
            nombre, indice, self.ahora + unidad.ttf_operativo_restante
        )

    def _pausar_reloj_operativo(self, nombre, indice):
        """Congela el contador de TTF operativo al salir la unidad de ``OCUPADA``."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.op_fallo_desde is None:
            return
        consumido = max(0.0, self.ahora - unidad.op_fallo_desde)
        if unidad.ttf_operativo_restante is not None:
            unidad.ttf_operativo_restante = max(
                0.0, unidad.ttf_operativo_restante - consumido
            )
        unidad.op_fallo_desde = None

    def _fallar_operativo_si(self, nombre, indice, token_op):
        """Ejecuta el fallo operativo si agotó su TTF o reprograma la sonda única."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.op_fallo_token != token_op:
            return determinista._EVENTO_OBSOLETO
        unidad.op_fallo_programado_en = None
        if (
            unidad.ttf_operativo_restante is None
            or unidad.op_fallo_desde is None
            or unidad.estado != determinista.OCUPADA
        ):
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
        unidad.op_fallo_token += 1
        self._fallar(nombre, indice, unidad.reparacion_siguiente)

    def _terminar(self, nombre, indice):
        """Congela el reloj operativo al concluir el paso y delega el cierre."""
        self._pausar_reloj_operativo(nombre, indice)
        return super()._terminar(nombre, indice)

    def _crear(self, familia, identificador, instante):
        """Registra una pieza nueva por familia y delega la entrada."""
        self.creadas_por_familia[familia] = (
            self.creadas_por_familia.get(familia, 0) + 1
        )
        return super()._crear(familia, identificador, instante)

    def _programar_llegada(self, llegada, ordinal):
        """Programa la llegada siguiente si cae antes del horizonte."""
        if self.horizonte_s is None:
            return super()._programar_llegada(llegada, ordinal)
        if ordinal >= llegada.piezas:
            return
        instante = llegada.inicio_s + ordinal * llegada.intervalo_s
        if instante >= self.horizonte_s:
            return
        super()._programar_llegada(llegada, ordinal)

    def _muestrear_suboperacion(
        self,
        recurso,
        sub,
        num_piezas: int,
        familia: str | None = None,
        nombre: str | None = None,
    ) -> tuple[float, float]:
        """Extrae cobro de preparación y duración de proceso y avanza el contador de lote."""
        contador = recurso.contadores.get(sub.grupo, 0)
        rng_c = (
            self.rng_ciclos_por_clave[(familia, nombre)]
            if self.rng_ciclos_por_clave is not None
            and familia is not None
            and nombre is not None
            else self.rng_ciclos
        )
        preparacion_unitaria = duracion(
            rng_c, sub.preparacion_s, self.politica.cv_preparacion
        )
        proceso_unitario = duracion(
            rng_c, sub.proceso_s, self.politica.cv_proceso
        )
        cobro = (
            determinista._inicios_de_lote(contador, num_piezas, sub.lote_preparacion)
            * preparacion_unitaria
        )
        recurso.contadores[sub.grupo] = contador + num_piezas
        return cobro, proceso_unitario

    def _imputar_espera_personal(self, nombre, familia, piezas, espera: float) -> None:
        """Registra la espera de personal por petición y por pieza sobre la máquina."""
        if espera <= 0.0:
            return
        self.espera_personal_s[nombre] += espera
        self.peticiones_demoradas[nombre] += 1
        espera_pieza = self.espera_personal_pieza_s
        piezas_map = self.piezas
        for identificador, _desde in piezas:
            clave = (familia, identificador)
            espera_pieza[clave] += espera
            piezas_map[clave]["sobre_recurso"] += espera

    def _imputar_segmento(
        self,
        nombre,
        indice,
        seg: _Segmento,
        hecho: float,
        *,
        liberar_persona: bool = False,
        truncar_traza: bool = False,
    ) -> str | None:
        """Devenga trabajo de un segmento y, si procede, libera la persona asignada."""
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        familia, _paso, piezas, _tramos = unidad.trabajo
        if seg.es_prep:
            recurso.preparacion_s += hecho
        else:
            recurso.proceso_s += hecho
        for identificador, _desde in piezas:
            self.piezas[(familia, identificador)]["sobre_recurso"] += hecho
        if not liberar_persona:
            return None
        self.reserva_personal_s[nombre] += hecho
        if truncar_traza and unidad.traza_activa is not None:
            unidad.traza_activa["fin_s"] = self.ahora
        grupo = self.grupo_por_recurso[nombre]
        self.libres[grupo].append(unidad.persona_actual)
        unidad.persona_actual = None
        unidad.traza_activa = None
        return grupo

    def _imputar_averia_interrumpida(self, unidad) -> None:
        """Imputa a las piezas retenidas el tiempo transcurrido en ``AVERIADA``."""
        if (
            not unidad.interrumpida
            or unidad.trabajo is None
            or unidad.interrupcion_inicio is None
        ):
            return
        parada = self.ahora - unidad.interrupcion_inicio
        familia, _paso, piezas, _tramos = unidad.trabajo
        for identificador, _desde in piezas:
            clave = (familia, identificador)
            self.averia_pieza_s[clave] += parada
            self.piezas[clave]["sobre_recurso"] += parada
        unidad.interrupcion_inicio = None

    def _cerrar_subop_actual(
        self, unidad, indice: int, *, corte_parcial: bool = False
    ) -> None:
        """Anota en ``ops`` el tramo de la suboperación en curso."""
        familia, _paso, piezas, _tramos = unidad.trabajo
        if corte_parcial:
            if self.ahora > unidad.sub_inicio_s:
                self._anotar_op(
                    piezas,
                    familia,
                    unidad.sub_actual_id,
                    unidad.sub_inicio_s,
                    self.ahora,
                    indice,
                )
                unidad.sub_anotada = True
            return
        if (
            self.ahora > unidad.sub_inicio_s or not unidad.sub_anotada
        ) and self.conservar_intervalos:
            for identificador, _desde in piezas:
                self.piezas[(familia, identificador)]["ops"].append(
                    (unidad.sub_actual_id, unidad.sub_inicio_s, self.ahora, indice)
                )
        unidad.sub_actual_id = None
        unidad.sub_anotada = False

    def _tiene_trabajo_restante_personal(self, unidad) -> bool:
        """Indica si queda algún segmento con duración positiva en la unidad."""
        if any(seg.duracion_s > 0.0 for seg in unidad.segmentos_sub):
            return True
        return any(
            seg.duracion_s > 0.0
            for _sub_id, segs in unidad.subops_pendientes
            for seg in segs
        )

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Ocupa una unidad con muestreo único de preparación y proceso por suboperación."""
        recurso = self.recursos[nombre]
        definicion = self.rutas[familia][paso]
        unidad = recurso.parque[indice]
        if not self._con_personal:
            preparacion = 0.0
            proceso = 0.0
            cursor = 0.0
            tramos = []
            for sub in definicion.suboperaciones:
                cobro, proceso_unitario = self._muestrear_suboperacion(
                    recurso, sub, len(piezas), familia, nombre
                )
                inicio = cursor
                cursor += cobro
                fin_prep = cursor
                cursor += proceso_unitario
                preparacion += cobro
                proceso += proceso_unitario
                tramos.append((sub.id, inicio, fin_prep, cursor))
            self._sumar_libre(unidad)
            unidad.estado = determinista.OCUPADA
            unidad.inicio = self.ahora
            unidad.fin_trabajo = self.ahora + cursor
            unidad.preparacion = preparacion
            unidad.proceso = proceso
            unidad.trabajo = (familia, paso, piezas, tramos)
            unidad.interrumpida = False
            unidad.interrupcion_inicio = None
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
            self._activar_reloj_operativo(
                nombre, indice, limite_s=unidad.fin_trabajo - self.ahora
            )
            return

        self._sumar_libre(unidad)
        unidad.estado = determinista.OCUPADA
        unidad.inicio = self.ahora
        unidad.preparacion = 0.0
        unidad.proceso = 0.0
        unidad.trabajo = (familia, paso, piezas, [])
        unidad.interrumpida = False
        unidad.interrupcion_inicio = None
        unidad.fase_estado = None
        unidad.sub_actual_id = None
        unidad.sub_inicio_s = self.ahora
        unidad.sub_anotada = False
        unidad.segmento_actual = None
        unidad.subops_pendientes.clear()
        unidad.persona_actual = None
        unidad.solicitud_personal_desde = 0.0
        unidad.fase_inicio = 0.0
        unidad.fase_fin = 0.0
        unidad.traza_activa = None

        n_piezas = len(piezas)
        fases_map = self.fases
        subops_pend = unidad.subops_pendientes
        for sub in definicion.suboperaciones:
            cobro, proceso_unitario = self._muestrear_suboperacion(
                recurso, sub, n_piezas, familia, nombre
            )
            sub_id = sub.id
            segmentos: deque[_Segmento] = deque()
            if cobro > 0:
                segmentos.append(
                    _Segmento(sub_id, f"{sub_id}:prep", cobro, True, True)
                )
            # Factor único por suboperación: conserva la distribución lognormal y el CRN.
            escala = (proceso_unitario / sub.proceso_s) if sub.proceso_s > 0 else 1.0
            for fase in fases_map[sub_id]:
                segmentos.append(
                    _Segmento(
                        sub_id,
                        sub_id,
                        fase.duracion_s * escala,
                        fase.manual,
                        False,
                    )
                )
            subops_pend.append((sub_id, segmentos))
        self._activar_reloj_operativo(nombre, indice)
        self._suboperacion(nombre, indice)

    def _suboperacion(self, nombre, indice):
        """Avanza a la siguiente suboperación o cierra el paso si no quedan."""
        unidad = self.recursos[nombre].parque[indice]
        if not unidad.subops_pendientes:
            familia, paso, piezas, _tramos = unidad.trabajo
            unidad.fin_trabajo = self.ahora
            unidad.preparacion = 0.0
            unidad.proceso = 0.0
            unidad.trabajo = (familia, paso, piezas, [])
            unidad.fase_estado = None
            unidad.sub_actual_id = None
            unidad.segmento_actual = None
            self._terminar(nombre, indice)
            return
        sub_id, segmentos = unidad.subops_pendientes.popleft()
        unidad.sub_actual_id = sub_id
        unidad.sub_inicio_s = self.ahora
        unidad.sub_anotada = False
        unidad.segmentos_sub = segmentos
        self._fases(nombre, indice)

    def _fases(self, nombre, indice):
        """Avanza al siguiente segmento de la suboperación actual o la cierra."""
        unidad = self.recursos[nombre].parque[indice]
        if not unidad.segmentos_sub:
            self._cerrar_subop_actual(unidad, indice)
            self._suboperacion(nombre, indice)
            return
        unidad.segmento_actual = unidad.segmentos_sub.popleft()
        self._iniciar_segmento_actual(nombre, indice)

    def _iniciar_segmento_actual(self, nombre, indice):
        """Arranca el segmento activo solicitando persona o programando fin automático."""
        unidad = self.recursos[nombre].parque[indice]
        seg = unidad.segmento_actual
        if seg.manual and seg.duracion_s > 0:
            self._solicitar(nombre, indice)
            return
        familia, paso, piezas, _tramos = unidad.trabajo
        unidad.fase_estado = EJECUTANDO_AUTOMATICO
        unidad.persona_actual = None
        unidad.traza_activa = None
        unidad.fase_inicio = self.ahora
        unidad.fase_fin = self.ahora + seg.duracion_s
        unidad.token += 1
        self.programar(
            unidad.fase_fin,
            determinista.FIN,
            familia,
            piezas[0][0],
            paso,
            self._fin_segmento_si,
            (nombre, indice, unidad.token),
        )

    def _solicitar(self, nombre, indice):
        """Encola una petición de personal para la unidad y dispara el despacho."""
        unidad = self.recursos[nombre].parque[indice]
        grupo = self.grupo_por_recurso[nombre]
        unidad.fase_estado = ESPERANDO_PERSONAL
        unidad.persona_actual = None
        unidad.traza_activa = None
        unidad.solicitud_personal_desde = self.ahora
        unidad.token += 1
        token = unidad.token
        self.peticiones[grupo].append((self.ahora, nombre, indice, token))
        self._despachar_personal(grupo)

    def _despachar_personal(self, grupo):
        """Asigna FCFS personas libres del ``grupo`` a peticiones vigentes."""
        while self.libres[grupo] and self.peticiones[grupo]:
            solicitud, nombre, indice, token = self.peticiones[grupo].popleft()
            unidad = self.recursos[nombre].parque[indice]
            if (
                unidad.token != token
                or unidad.estado != determinista.OCUPADA
                or unidad.fase_estado != ESPERANDO_PERSONAL
            ):
                continue
            persona = min(self.libres[grupo])
            self.libres[grupo].remove(persona)
            seg = unidad.segmento_actual
            familia, paso, piezas, _tramos = unidad.trabajo
            self._imputar_espera_personal(
                nombre, familia, piezas, self.ahora - solicitud
            )
            unidad.fase_estado = EJECUTANDO_MANUAL
            unidad.persona_actual = persona
            unidad.fase_inicio = self.ahora
            unidad.fase_fin = self.ahora + seg.duracion_s
            if self.registrar_traza:
                fila = {
                    "recurso": nombre,
                    "grupo": grupo,
                    "persona": persona,
                    "unidad": indice,
                    "operacion": seg.operacion,
                    "solicitud_s": solicitud,
                    "inicio_s": self.ahora,
                    "fin_s": unidad.fase_fin,
                }
                self.traza_personal.append(fila)
                unidad.traza_activa = fila
            else:
                unidad.traza_activa = None
            unidad.token += 1
            nuevo_token = unidad.token
            self.programar(
                unidad.fase_fin,
                determinista.FIN,
                familia,
                piezas[0][0],
                paso,
                self._fin_segmento_si,
                (nombre, indice, nuevo_token),
            )

    def _fin_segmento_si(self, nombre, indice, token):
        """Cierra un segmento si el token y el estado de la unidad siguen vigentes."""
        unidad = self.recursos[nombre].parque[indice]
        if (
            unidad.token != token
            or unidad.trabajo is None
            or unidad.estado != determinista.OCUPADA
            or unidad.segmento_actual is None
        ):
            return determinista._EVENTO_OBSOLETO
        era_manual = unidad.fase_estado == EJECUTANDO_MANUAL
        seg = unidad.segmento_actual
        grupo = self._imputar_segmento(
            nombre,
            indice,
            seg,
            seg.duracion_s,
            liberar_persona=era_manual,
        )
        unidad.segmento_actual = None
        unidad.fase_estado = None
        if grupo is not None and self.peticiones[grupo]:
            self._despachar_personal(grupo)
        self._fases(nombre, indice)

    def _cancelar_peticion(self, grupo, nombre, indice):
        """Elimina de la cola de personal el ticket activo de ``(nombre, indice)``."""
        self.peticiones[grupo] = deque(
            item
            for item in self.peticiones[grupo]
            if item[1] != nombre or item[2] != indice
        )

    def _terminar_si(self, nombre, indice, token):
        """Termina el paso sin personal si no fue invalidado por una avería."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.token != token or unidad.trabajo is None:
            return determinista._EVENTO_OBSOLETO
        if unidad.estado != determinista.OCUPADA:
            return determinista._EVENTO_OBSOLETO
        self._terminar(nombre, indice)

    def _soltar_unidad(self, nombre, indice):
        """Suelta la unidad tras terminar y aplica ``fallo_al_soltar`` si procede."""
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
        """Reabre la unidad tras una parada o aplica ``fallo_al_soltar`` pendiente."""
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

    def _duracion_traslado(self, familia, paso):
        """Devuelve el tiempo de viaje hacia un paso de la ruta."""
        return self.politica.transporte_s

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Ingresa la pieza en el paso destino o inicia el transporte intermedio."""
        ruta = self.rutas[familia]
        if (
            paso <= 0
            or paso >= len(ruta)
            or self._duracion_traslado(familia, paso) <= 0
        ):
            return super()._entrar(familia, identificador, paso, lista_desde)
        destino = ruta[paso].recurso
        rec_destino = self.recursos[destino]
        reserva = rec_destino.formando.setdefault((_VUELO, familia), [])
        reserva.append((identificador, lista_desde))
        rec_destino._esperando += 1
        self._pedir_medio(familia, identificador, paso, destino)

    def _pedir_medio(self, familia, identificador, paso, destino):
        """Asigna un medio de transporte libre o encola la solicitud."""
        if self.politica.medios is None or self.medios_ocupados < self.politica.medios:
            if self.politica.medios is not None:
                self.medios_ocupados += 1
            self._salir_vuelo(familia, identificador, paso, destino)
            return
        self.cola_medios.append((familia, identificador, paso, destino))

    def _salir_vuelo(self, familia, identificador, paso, destino):
        """Programa la llegada de una pieza transportada al recurso destino."""
        self.programar(
            self.ahora + self._duracion_traslado(familia, paso),
            determinista.LLEGADA,
            familia,
            identificador,
            paso,
            lambda familia=familia, identificador=identificador, paso=paso, destino=destino: (
                self._aterrizar(familia, identificador, paso, destino)
            ),
        )

    def _aterrizar(self, familia, identificador, paso, destino):
        """Libera el medio al llegar e ingresa la pieza en el recurso destino."""
        if self.politica.medios is not None:
            self.medios_ocupados -= 1
        rec_destino = self.recursos[destino]
        reserva = rec_destino.formando.get((_VUELO, familia), [])
        nueva = [item for item in reserva if item[0] != identificador]
        rec_destino.formando[(_VUELO, familia)] = nueva
        rec_destino._esperando -= len(reserva) - len(nueva)
        self._despachar_medios()
        if self.recursos[destino].cabe(self.ahora):
            super()._entrar(familia, identificador, paso, self.ahora)
            return
        self._entrar_reservado(familia, identificador, paso)

    def _despachar_medios(self):
        """Despacha solicitudes en espera de medio de transporte por orden de llegada."""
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
        recurso._esperando += 1
        if len(grupo) < definicion.piezas_ciclo and not self._debe_cerrar_lote_parcial(
            familia, paso
        ):
            return
        piezas = tuple(recurso.formando.pop(clave))
        for identificador_lote, desde in piezas:
            self.piezas[(familia, identificador_lote)]["formacion"] += (
                self.ahora - desde
            )
        recurso.cola.append((familia, paso, piezas))
        if len(recurso.cola) == 1:
            recurso._sync_inactivo()
        self._arrancar(definicion.recurso)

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
        """Interrumpe una unidad ocupada guardando el trabajo restante para reanudarlo."""
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        if not self._con_personal:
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
            unidad.proceso = sum(
                fin - fin_prep for _op, _inicio, fin_prep, fin in nuevos
            )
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
            unidad.interrupcion_inicio = self.ahora
            self._pedir_mantenimiento(nombre, indice)
            return

        familia, paso, piezas, _tramos = unidad.trabajo
        seg = unidad.segmento_actual
        if unidad.fase_estado == ESPERANDO_PERSONAL:
            unidad.token += 1
            grupo = self.grupo_por_recurso[nombre]
            self._cancelar_peticion(grupo, nombre, indice)
            self._imputar_espera_personal(
                nombre, familia, piezas, self.ahora - unidad.solicitud_personal_desde
            )
            self._cerrar_subop_actual(unidad, indice, corte_parcial=True)
            unidad.fase_estado = None
            unidad.estado = AVERIADA
            unidad.interrumpida = True
            unidad.interrupcion_inicio = self.ahora
            self._pedir_mantenimiento(nombre, indice)
            return

        elapsed = max(0.0, min(seg.duracion_s, self.ahora - unidad.fase_inicio))
        restante = 0.0 if self.ahora >= unidad.fase_fin else seg.duracion_s - elapsed
        era_manual = unidad.fase_estado == EJECUTANDO_MANUAL
        unidad.token += 1

        if restante > 0:
            grupo = self._imputar_segmento(
                nombre,
                indice,
                seg,
                elapsed,
                liberar_persona=era_manual,
                truncar_traza=era_manual,
            )
            seg.duracion_s = restante
            self._cerrar_subop_actual(unidad, indice, corte_parcial=True)
            unidad.fase_estado = None
            unidad.estado = AVERIADA
            unidad.interrumpida = True
            unidad.interrupcion_inicio = self.ahora
            if grupo is not None:
                self._despachar_personal(grupo)
            self._pedir_mantenimiento(nombre, indice)
            return

        # Fallo en el instante exacto de fin del segmento (CIERRE < FIN, restante <= 0).
        grupo = self._imputar_segmento(
            nombre,
            indice,
            seg,
            seg.duracion_s,
            liberar_persona=era_manual,
            truncar_traza=era_manual,
        )
        unidad.segmento_actual = None
        unidad.fase_estado = None

        if self._tiene_trabajo_restante_personal(unidad):
            if not unidad.segmentos_sub:
                self._cerrar_subop_actual(unidad, indice)
            else:
                self._cerrar_subop_actual(unidad, indice, corte_parcial=True)
            unidad.estado = AVERIADA
            unidad.interrumpida = True
            unidad.interrupcion_inicio = self.ahora
            if grupo is not None:
                self._despachar_personal(grupo)
            self._pedir_mantenimiento(nombre, indice)
            return

        # Solo quedan segmentos nulos o ninguno: cerrar el paso en self.ahora.
        self._cerrar_subop_actual(unidad, indice, corte_parcial=True)
        unidad.sub_actual_id = None
        unidad.sub_anotada = False
        unidad.segmentos_sub.clear()
        unidad.subops_pendientes.clear()
        unidad.fin_trabajo = self.ahora
        unidad.preparacion = 0.0
        unidad.proceso = 0.0
        unidad.trabajo = (familia, paso, piezas, [])
        unidad.estado = determinista.OCUPADA
        unidad.fallo_al_soltar = True
        if grupo is not None:
            self._despachar_personal(grupo)
        self._terminar(nombre, indice)

    def _anotar_op(self, piezas, familia, identificador_op, inicio, fin, indice):
        """Registra un tramo no vacío de operación en la ficha de cada pieza."""
        if not self.conservar_intervalos or fin <= inicio:
            return
        for identificador, _desde in piezas:
            self.piezas[(familia, identificador)]["ops"].append(
                (identificador_op, inicio, fin, indice)
            )

    def _pedir_mantenimiento(self, nombre, indice):
        """Solicita un mantenedor para la unidad averiada o la deja en espera."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.espera_desde = self.ahora
        if self.mantenedores_ocupados < self.politica.mantenedores:
            self._iniciar_reparacion(nombre, indice)
            return
        self.cola_mant.append((nombre, indice))

    def _iniciar_reparacion(self, nombre, indice):
        """Asigna un mantenedor y programa el fin de reparación."""
        unidad = self.recursos[nombre].parque[indice]
        self.mantenedores_ocupados += 1
        espera = self.ahora - unidad.espera_desde
        self.espera_mantenimiento_s += espera
        self.espera_mantenimiento_por_recurso_s[nombre] += espera
        unidad.espera_desde = None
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
        """Completa la reparación, imputa el tiempo de avería y reanuda o libera."""
        self.mantenedores_ocupados -= 1
        self.reparacion_s += duracion_rep
        self.reparacion_por_recurso_s[nombre] += duracion_rep
        unidad = self.recursos[nombre].parque[indice]
        unidad.reparacion_inicio = None
        self._imputar_averia_interrumpida(unidad)
        ley = self._ley_de(nombre)
        if ley is not None and ley.reloj == RELOJ_OPERATIVO:
            self._preparar_fallo_operativo(nombre, indice)
        tiene_trabajo_pendiente = (
            unidad.interrumpida
            and unidad.trabajo is not None
            and (
                (
                    unidad.segmento_actual is not None
                    or bool(unidad.segmentos_sub)
                    or bool(unidad.subops_pendientes)
                )
                if self._con_personal
                else unidad.preparacion + unidad.proceso > 0
            )
        )
        if tiene_trabajo_pendiente:
            self._reanudar(nombre, indice)
        else:
            unidad.interrumpida = False
            unidad.interrupcion_inicio = None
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
        if ley is not None and ley.reloj == RELOJ_PARED:
            self._siguiente_fallo(nombre, indice, self.ahora)

    def _despachar_mantenedores(self):
        """Despacha mantenedores libres hacia unidades averiadas en cola."""
        while (
            self.cola_mant and self.mantenedores_ocupados < self.politica.mantenedores
        ):
            nombre, indice = self.cola_mant.pop(0)
            self._iniciar_reparacion(nombre, indice)

    def _reanudar(self, nombre, indice):
        """Reanuda el trabajo interrumpido tras concluir la reparación."""
        unidad = self.recursos[nombre].parque[indice]
        if not self._con_personal:
            unidad.estado = determinista.OCUPADA
            unidad.interrumpida = False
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
            self._activar_reloj_operativo(
                nombre, indice, limite_s=unidad.fin_trabajo - self.ahora
            )
            return

        unidad.estado = determinista.OCUPADA
        unidad.interrumpida = False
        unidad.sub_inicio_s = self.ahora
        self._activar_reloj_operativo(nombre, indice)
        if unidad.segmento_actual is not None:
            self._iniciar_segmento_actual(nombre, indice)
        elif unidad.sub_actual_id is not None:
            self._fases(nombre, indice)
        else:
            self._suboperacion(nombre, indice)

    def _sumar_libre(self, unidad):
        """Acumula el tiempo que la unidad permaneció libre hasta ``self.ahora``."""
        if unidad.libre_desde is None:
            return
        self.libre_s += self.ahora - unidad.libre_desde
        unidad.libre_desde = None

    def _conservacion(self):
        """Verifica invariantes de piezas, unidades, personal y cola de atención."""
        super()._conservacion()
        if not self._con_personal:
            return
        esperando_unidades: set[tuple[str, int, int]] = set()
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                if unidad.estado != determinista.OCUPADA:
                    if (
                        unidad.persona_actual is not None
                        or unidad.fase_estado is not None
                    ):
                        raise RuntimeError(
                            f"Unidad no ocupada {nombre}[{indice}] retiene estado de personal"
                        )
                    continue
                if (
                    unidad.trabajo is None
                    or unidad.segmento_actual is None
                    or unidad.fase_estado
                    not in (
                        ESPERANDO_PERSONAL,
                        EJECUTANDO_MANUAL,
                        EJECUTANDO_AUTOMATICO,
                    )
                ):
                    raise RuntimeError(
                        f"Unidad ocupada {nombre}[{indice}] con estado de fase inconsistente"
                    )
                if unidad.fase_estado == EJECUTANDO_MANUAL:
                    if unidad.persona_actual is None:
                        raise RuntimeError(
                            f"Unidad en fase manual {nombre}[{indice}] sin persona"
                        )
                else:
                    if unidad.persona_actual is not None:
                        raise RuntimeError(
                            f"Unidad fuera de fase manual {nombre}[{indice}] retiene persona"
                        )
                    if unidad.fase_estado == ESPERANDO_PERSONAL:
                        esperando_unidades.add((nombre, indice, unidad.token))

        tickets_vistos: set[tuple[str, int, int]] = set()
        for grupo, total in self.dotacion.items():
            libres_g = self.libres[grupo]
            asignadas_g = [
                unidad.persona_actual
                for nombre, recurso in self.recursos.items()
                if self.grupo_por_recurso[nombre] == grupo
                for unidad in recurso.parque
                if unidad.estado == determinista.OCUPADA
                and unidad.persona_actual is not None
            ]
            if (
                len(libres_g) + len(asignadas_g) != total
                or len(set(libres_g)) != len(libres_g)
                or len(set(asignadas_g)) != len(asignadas_g)
                or set(libres_g) | set(asignadas_g) != set(range(total))
            ):
                raise RuntimeError(f"No se conserva el personal del grupo {grupo}")
            if libres_g and self.peticiones[grupo]:
                raise RuntimeError(
                    f"Grupo {grupo} incumple work-conserving con libres y peticiones"
                )
            for _solicitud, nombre, indice, token in self.peticiones[grupo]:
                if self.grupo_por_recurso[nombre] != grupo:
                    raise RuntimeError("Ticket en grupo incorrecto")
                clave = (nombre, indice, token)
                if clave not in esperando_unidades or clave in tickets_vistos:
                    raise RuntimeError(
                        f"Ticket inválido o duplicado para {nombre}[{indice}]"
                    )
                tickets_vistos.add(clave)
        if tickets_vistos != esperando_unidades:
            raise RuntimeError("Unidad esperando personal sin ticket activo")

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

    def _capturar_corte(self, instante_s: float) -> None:
        """Captura acumulados y estados fraccionando los tramos que cruzan ``instante_s``."""
        entradas = dict(self.creadas_por_familia)
        terminadas = {f: self.terminadas.get(f, 0) for f in self._familias_conocidas}
        wip = {
            f: entradas.get(f, 0) - terminadas.get(f, 0)
            for f in self._familias_conocidas
        }
        proceso_s = {n: r.proceso_s for n, r in self.recursos.items()}
        preparacion_s = {n: r.preparacion_s for n, r in self.recursos.items()}
        bloqueo_s = {n: r.bloqueo_s for n, r in self.recursos.items()}
        reparacion_s = self.reparacion_s
        espera_mantenimiento_s = self.espera_mantenimiento_s
        reparacion_por_recurso_s = dict(self.reparacion_por_recurso_s)
        espera_mantenimiento_por_recurso_s = dict(
            self.espera_mantenimiento_por_recurso_s
        )
        espera_personal_s = (
            dict(self.espera_personal_s) if self._con_personal else {}
        )
        reserva_personal_s = (
            dict(self.reserva_personal_s) if self._con_personal else {}
        )
        en_reparacion = 0
        en_espera_mantenimiento = 0

        for nombre, recurso in self.recursos.items():
            for unidad in recurso.parque:
                if unidad.estado == determinista.OCUPADA:
                    if not self._con_personal:
                        if unidad.trabajo is None:
                            continue
                        elapsed = max(0.0, self.ahora - unidad.inicio)
                        hecho_prep, hecho_proc = _parcial_tramos_sin_personal(
                            unidad.trabajo[3], elapsed
                        )
                        preparacion_s[nombre] += hecho_prep
                        proceso_s[nombre] += hecho_proc
                    elif unidad.fase_estado == ESPERANDO_PERSONAL:
                        espera_personal_s[nombre] += max(
                            0.0, self.ahora - unidad.solicitud_personal_desde
                        )
                    elif (
                        unidad.fase_estado
                        in (EJECUTANDO_MANUAL, EJECUTANDO_AUTOMATICO)
                        and unidad.segmento_actual is not None
                    ):
                        seg = unidad.segmento_actual
                        hecho = max(
                            0.0, min(seg.duracion_s, self.ahora - unidad.fase_inicio)
                        )
                        if seg.es_prep:
                            preparacion_s[nombre] += hecho
                        else:
                            proceso_s[nombre] += hecho
                        if unidad.fase_estado == EJECUTANDO_MANUAL:
                            reserva_personal_s[nombre] += hecho
                elif unidad.estado == determinista.BLOQUEADA:
                    bloqueo_s[nombre] += max(0.0, self.ahora - unidad.bloqueo_desde)
                elif unidad.estado == AVERIADA:
                    if unidad.reparacion_inicio is not None:
                        en_reparacion += 1
                        parcial = max(0.0, self.ahora - unidad.reparacion_inicio)
                        reparacion_s += parcial
                        reparacion_por_recurso_s[nombre] += parcial
                    elif unidad.espera_desde is not None:
                        en_espera_mantenimiento += 1
                        parcial = max(0.0, self.ahora - unidad.espera_desde)
                        espera_mantenimiento_s += parcial
                        espera_mantenimiento_por_recurso_s[nombre] += parcial

        self._instantaneas_cortes.append(
            InstantaneaCorte(
                instante_s=float(instante_s),
                entradas_por_familia=entradas,
                terminadas_por_familia=terminadas,
                wip_por_familia=wip,
                fallos=int(self.fallos),
                reparacion_s=float(reparacion_s),
                espera_mantenimiento_s=float(espera_mantenimiento_s),
                en_reparacion=en_reparacion,
                en_espera_mantenimiento=en_espera_mantenimiento,
                proceso_s=proceso_s,
                preparacion_s=preparacion_s,
                bloqueo_s=bloqueo_s,
                reparacion_por_recurso_s=reparacion_por_recurso_s,
                espera_mantenimiento_por_recurso_s=espera_mantenimiento_por_recurso_s,
                fallos_por_recurso=dict(self.fallos_por_recurso),
                espera_personal_s=espera_personal_s,
                reserva_personal_s=reserva_personal_s,
                peticiones_demoradas=(
                    dict(self.peticiones_demoradas) if self._con_personal else {}
                ),
            )
        )

    def _resultado(self, en_curso):
        """Liquida trabajo y averías en curso al cierre y delega en el motor base."""
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                if unidad.estado == determinista.LIBRE:
                    self._sumar_libre(unidad)
                elif unidad.estado == determinista.OCUPADA and not unidad.liquidada:
                    self._liquidar_trabajo(nombre, indice)
                elif unidad.estado == AVERIADA:
                    if unidad.reparacion_inicio is not None:
                        parcial = self.ahora - unidad.reparacion_inicio
                        self.reparacion_s += parcial
                        self.reparacion_por_recurso_s[nombre] += parcial
                        unidad.reparacion_inicio = None
                    elif unidad.espera_desde is not None:
                        parcial = self.ahora - unidad.espera_desde
                        self.espera_mantenimiento_s += parcial
                        self.espera_mantenimiento_por_recurso_s[nombre] += parcial
                        unidad.espera_desde = None
                    self._imputar_averia_interrumpida(unidad)
        salidas_por_fam: dict[str, list[tuple[int, float, float]]] = {
            f: [] for f in self._familias_conocidas
        }
        for (familia, identificador), ficha in self.piezas.items():
            if ficha["fin"] is None:
                continue
            salidas_por_fam.setdefault(familia, []).append(
                (identificador, ficha["llegada"], ficha["fin"])
            )
        for lista in salidas_por_fam.values():
            lista.sort(key=lambda item: item[0])
        self._salidas_piezas = {f: tuple(lista) for f, lista in salidas_por_fam.items()}
        base = super()._resultado(en_curso)
        if not self.conservar_intervalos:
            base.intervalos = {}
        return base

    def _liquidar_trabajo(self, nombre, indice):
        """Liquida hasta ``self.ahora`` el trabajo activo al cortarse por horizonte."""
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        if not self._con_personal:
            familia, _paso, piezas, tramos = unidad.trabajo
            elapsed = self.ahora - unidad.inicio
            hecho_prep, hecho_proc = _parcial_tramos_sin_personal(tramos, elapsed)
            recurso.preparacion_s += hecho_prep
            recurso.proceso_s += hecho_proc
            for identificador, _desde in piezas:
                self.piezas[(familia, identificador)]["sobre_recurso"] += (
                    hecho_prep + hecho_proc
                )
            unidad.liquidada = True
            return

        if unidad.trabajo is None or unidad.segmento_actual is None:
            unidad.liquidada = True
            return
        familia, _paso, piezas, _tramos = unidad.trabajo
        seg = unidad.segmento_actual
        if unidad.fase_estado == ESPERANDO_PERSONAL:
            grupo = self.grupo_por_recurso[nombre]
            self._cancelar_peticion(grupo, nombre, indice)
            espera = max(0.0, self.ahora - unidad.solicitud_personal_desde)
            self._imputar_espera_personal(nombre, familia, piezas, espera)
            unidad.fase_estado = None
        elif unidad.fase_estado in (EJECUTANDO_MANUAL, EJECUTANDO_AUTOMATICO):
            hecho = max(0.0, min(seg.duracion_s, self.ahora - unidad.fase_inicio))
            era_manual = unidad.fase_estado == EJECUTANDO_MANUAL
            self._imputar_segmento(
                nombre,
                indice,
                seg,
                hecho,
                liberar_persona=era_manual,
                truncar_traza=era_manual,
            )
            unidad.fase_estado = None
        unidad.liquidada = True
