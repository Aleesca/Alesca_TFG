"""Atención limitada sobre las rutas y cestas del motor determinista.

Las fases descomponen el ciclo; nunca se añaden al ciclo publicado. Este modo
no admite averías ni cortes de calendario: no sustituye la capa estocástica.
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from dataclasses import dataclass

from simulacion_determinista import simulacion_determinista as base


@dataclass(frozen=True)
class FaseAtencion:
    """Describe una fase temporizada con su reserva humana y su fundamento."""

    duracion_s: float
    manual: bool
    fundamento: str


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


class MotorPersonal(base.Motor):
    """Grupos FCFS de atención, dedicados por defecto; la máquina espera ocupada.

    La preparación completa solicita una persona del mismo pool. Los contadores
    de preparación son los de planta del motor original, no por máquina.
    """

    def __init__(
        self, rutas, parque, dotacion, fases, cola_max=None, *, grupo_por_recurso=None
    ):
        """Configura grupos, dotaciones y fases de atención para cada recurso."""
        super().__init__(rutas, parque, cola_max)
        self.grupo_por_recurso, dotacion, self.fases = validar_personal(
            rutas, parque, dotacion, fases, grupo_por_recurso
        )
        self.libres = {r: list(range(n)) for r, n in dotacion.items()}
        self.peticiones = {grupo: deque() for grupo in dotacion}
        self.traza_personal = []
        self.espera_personal_s = defaultdict(float)
        self.espera_personal_pieza_s = defaultdict(float)
        self.reserva_personal_s = defaultdict(float)

    def correr(self, llegadas, paradas=(), **kwargs):
        """Ejecuta el escenario de cobertura continua con el motor determinista."""
        if paradas:
            raise ValueError(
                "usar cobertura continua; calendarios pendientes de relevo"
            )
        return super().correr(llegadas, **kwargs)

    def _ocupar(self, nombre, indice, familia, paso, piezas):
        """Reserva la unidad y ordena fases de preparación y proceso por trabajo."""
        recurso = self.recursos[nombre]
        unidad = recurso.parque[indice]
        definicion = self.rutas[familia][paso]
        unidad.estado = base.OCUPADA
        unidad.inicio = self.ahora
        unidad.preparacion = 0.0
        unidad.proceso = 0.0
        unidad.trabajo = (familia, paso, piezas, [])
        pendientes = deque()
        for sub in definicion.suboperaciones:
            cobro = recurso.iniciar_lotes(sub, len(piezas)) * sub.preparacion_s
            unidad.preparacion += cobro
            unidad.proceso += sub.proceso_s
            pendientes.append((sub.id, cobro, self.fases[sub.id]))
        self._suboperacion(nombre, indice, pendientes)

    def _suboperacion(self, nombre, indice, pendientes):
        """Ejecuta la preparación que corresponde al lote y encadena sus fases."""
        unidad = self.recursos[nombre].parque[indice]
        if not pendientes:
            unidad.fin_trabajo = self.ahora
            super()._terminar(nombre, indice)
            return
        op, prep, fases = pendientes.popleft()
        inicio = self.ahora - unidad.inicio

        def despues_preparacion():
            fin_prep = self.ahora - unidad.inicio

            def acabar():
                unidad.trabajo[3].append(
                    (op, inicio, fin_prep, self.ahora - unidad.inicio)
                )
                self._suboperacion(nombre, indice, pendientes)

            self._fases(nombre, indice, op, deque(fases), acabar)

        if prep:
            self._solicitar(nombre, indice, op + ":prep", prep, despues_preparacion)
        else:
            despues_preparacion()

    def _fases(self, nombre, indice, op, pendientes, acabar):
        """Avanza por la secuencia de fases con o sin solicitud de operario."""
        if not pendientes:
            acabar()
            return
        fase = pendientes.popleft()

        def siguiente():
            self._fases(nombre, indice, op, pendientes, acabar)

        if fase.manual and fase.duracion_s:
            self._solicitar(nombre, indice, op, fase.duracion_s, siguiente)
        else:
            self._programar_fin(nombre, indice, fase.duracion_s, siguiente)

    def _programar_fin(self, nombre, indice, duracion, accion):
        """Encola el fin de fase con las prioridades del motor determinista."""
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _tramos = unidad.trabajo
        # Conservar las prioridades del motor publicado también en los
        # finales de fase: la liberación simultánea de una cesta crea varios
        # FIN y su orden decide qué pieza toma cada unidad aguas abajo.
        self.programar(
            self.ahora + duracion, base.FIN, familia, piezas[0][0], paso, accion
        )

    def _solicitar(self, nombre, indice, op, duracion, siguiente):
        """Añade una petición a la cola del grupo de personal asignado."""
        grupo = self.grupo_por_recurso[nombre]
        self.peticiones[grupo].append(
            (self.ahora, nombre, indice, op, duracion, siguiente)
        )
        self._despachar_personal(grupo)

    def _despachar_personal(self, grupo):
        """Asigna operarios en orden de solicitud y mide su espera y ocupación."""
        while self.libres[grupo] and self.peticiones[grupo]:
            persona = min(self.libres[grupo])
            self.libres[grupo].remove(persona)
            solicitud, nombre, indice, op, duracion, siguiente = self.peticiones[
                grupo
            ].popleft()
            inicio = self.ahora
            espera = inicio - solicitud
            self.espera_personal_s[nombre] += espera
            unidad = self.recursos[nombre].parque[indice]
            familia, _paso, piezas, _tramos = unidad.trabajo
            for identificador, _desde in piezas:
                clave = familia, identificador
                self.espera_personal_pieza_s[clave] += espera
                self.piezas[clave]["sobre_recurso"] += espera
            self.reserva_personal_s[nombre] += duracion
            self.traza_personal.append(
                {
                    "recurso": nombre,
                    "grupo": grupo,
                    "persona": persona,
                    "unidad": indice,
                    "operacion": op,
                    "solicitud_s": solicitud,
                    "inicio_s": inicio,
                    "fin_s": inicio + duracion,
                }
            )

            def liberar(persona=persona, siguiente=siguiente, grupo=grupo):
                self.libres[grupo].append(persona)
                # Peticiones anteriores tienen precedencia sobre la nueva fase.
                self._despachar_personal(grupo)
                siguiente()

            self._programar_fin(nombre, indice, duracion, liberar)


def fases_reserva(rutas):
    """H-RES-01: presencia reservada durante todo proceso, incluido automático.

    No estima trabajo humano activo ni habilita compartir familias/puestos.
    Cada preparación también retiene una persona por su duración completa.
    """
    return {
        sub.id: (
            FaseAtencion(sub.proceso_s, True, "H-RES-01: cobertura de ciclo completo"),
        )
        for ruta in rutas.values()
        for paso in ruta
        for sub in paso.suboperaciones
    }


def pico_reserva(traza, recursos):
    """Mínimo exacto de personas para reproducir intervalos fijos sin demora."""
    eventos = {r: [] for r in recursos}
    for fila in traza:
        if fila["fin_s"] > fila["inicio_s"]:
            eventos[fila["recurso"]].extend(
                ((fila["inicio_s"], 1), (fila["fin_s"], -1))
            )
    picos = {}
    for r, lista in eventos.items():
        actual = pico = 0
        for _instante, cambio in sorted(lista):
            actual += cambio
            pico = max(pico, actual)
        picos[r] = pico
    return picos
