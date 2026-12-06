"""Contraste determinista de cunas finitas entre los tres amarres de CUL-01."""

from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count
from math import inf

from simulacion_determinista import simulacion_determinista as det

PIEZAS_CUNA = 4
MISION_CORTA = (15, 45, 60)
MISIONES_LARGAS = ((20, 80, 130), (25, 95, 150))


@dataclass
class ColaCunas:
    """Guarda piezas en origen, ocupaciones de cuna y reservas de destino."""

    origen: deque = field(default_factory=deque)
    destino: deque = field(default_factory=deque)
    en_servicio: bool = False
    reserva_destino: int = 0
    en_viaje: int = 0
    viajes: int = 0
    pico_origen: int = 0
    pico_destino: int = 0
    pico_wip: int = 0

    def siguiente(self, fin_serie):
        """Ofrece una cuna completa o las piezas restantes al cierre de la serie."""
        cantidad = min(PIEZAS_CUNA, len(self.origen))
        if cantidad and (cantidad == PIEZAS_CUNA or fin_serie):
            return self.origen[cantidad - 1], cantidad
        return inf, 0

    def registrar(self):
        """Registra picos y devuelve las piezas físicamente presentes o en viaje."""
        ocupacion = len(self.destino) + self.reserva_destino
        piezas = len(self.origen) + sum(self.destino) + self.en_viaje
        self.pico_origen = max(self.pico_origen, len(self.origen))
        self.pico_destino = max(self.pico_destino, ocupacion)
        self.pico_wip = max(self.pico_wip, piezas)
        return piezas


@dataclass
class Grupo:
    """Guarda centros libres, piezas retenidas y métricas de un amarre."""

    libres: int
    bloqueadas: int = 0
    iniciadas: int = 0
    procesadas: int = 0
    bloqueo_s: float = 0
    hambre_s: float = 0


@dataclass
class EnlaceCunasCerradas:
    """Conserva el inventario físico cerrado de cunas llenas, vacías y en tránsito."""

    n_cunas: int
    cap_extremo: int
    orig_cunas: deque = field(default_factory=deque)
    orig_vacias: int = 0
    viaje_cargada: int = 0
    viaje_piezas: int = 0
    dest_cunas: deque = field(default_factory=deque)
    res_dest: int = 0
    dest_vacias: int = 0
    viaje_vacia: int = 0
    base_vacias: int = 0
    en_servicio: bool = False
    viajes_llenas: int = 0
    viajes_vacia_acoplado: int = 0
    viajes_vacia_independiente: int = 0
    viajes_vacia_independiente_ventana: int = 0
    viajes_reserva_base: int = 0
    pico_orig_plazas: int = 0
    pico_orig_total: int = 0
    pico_dest_plazas: int = 0
    pico_dest_total: int = 0
    pico_dest_vacias: int = 0
    pico_base_vacias: int = 0

    def __post_init__(self):
        """Inicializa las cunas vacías repartidas entre el origen y la base."""
        self.orig_vacias = min(self.n_cunas, self.cap_extremo)
        self.base_vacias = self.n_cunas - self.orig_vacias

    def total_cunas(self):
        """Devuelve el total de cunas físicas presentes en el enlace."""
        return (
            len(self.orig_cunas)
            + self.orig_vacias
            + self.viaje_cargada
            + len(self.dest_cunas)
            + self.dest_vacias
            + self.viaje_vacia
            + self.base_vacias
        )

    def registrar(self):
        """Actualiza los picos de ocupación y devuelve las piezas en el enlace."""
        orig_tot = len(self.orig_cunas) + self.orig_vacias
        ocup_dest = len(self.dest_cunas) + self.res_dest
        dest_tot = ocup_dest + self.dest_vacias
        self.pico_orig_plazas = max(self.pico_orig_plazas, len(self.orig_cunas))
        self.pico_orig_total = max(self.pico_orig_total, orig_tot)
        self.pico_dest_plazas = max(self.pico_dest_plazas, ocup_dest)
        self.pico_dest_total = max(self.pico_dest_total, dest_tot)
        self.pico_dest_vacias = max(self.pico_dest_vacias, self.dest_vacias)
        self.pico_base_vacias = max(self.pico_base_vacias, self.base_vacias)
        return (
            sum(c[0] for c in self.orig_cunas)
            + self.viaje_piezas
            + sum(self.dest_cunas)
        )


@dataclass
class _EstadoFlujo:
    """Estado compartido de eventos y contadores para simular los tres amarres."""

    intervalo: float
    ciclos: tuple
    grupos: list
    enlaces: list
    piezas: int
    plazas: int
    inicio_medida: float
    fin_medida: float
    eventos: list = field(default_factory=list)
    orden: count = field(default_factory=count)
    ahora: float = 0.0
    admitidas: int = 0
    esperando: int = 0
    entradas_medidas: int = 0
    salidas: int = 0

    def programar(self, t, accion, *args):
        """Inserta un evento ordenado por instante y secuencia."""
        heappush(self.eventos, (t, next(self.orden), accion, args))

    def entrada(self):
        """Admite una nueva pieza al inicio y programa la siguiente llegada."""
        self.admitidas += 1
        self.esperando += 1
        self.entradas_medidas += self.inicio_medida <= self.ahora < self.fin_medida
        if self.admitidas < self.piezas:
            self.programar(self.admitidas * self.intervalo, self.entrada)

    def fin_ciclo(self, i):
        """Registra la finalización de ciclo en el amarre i."""
        grupo = self.grupos[i]
        grupo.procesadas += 1
        if i == 2:
            grupo.libres += 1
            self.salidas += self.inicio_medida <= self.ahora < self.fin_medida
        else:
            grupo.bloqueadas += 1

    def avanzar_y_ejecutar_lote(self):
        """Acumula tiempos en ventana hasta el próximo evento y ejecuta su lote."""
        t = self.eventos[0][0]
        medido = max(0, min(t, self.fin_medida) - max(self.ahora, self.inicio_medida))
        for grupo in self.grupos:
            grupo.bloqueo_s += grupo.bloqueadas * medido
            grupo.hambre_s += grupo.libres * medido
        self.ahora = t
        while self.eventos and self.eventos[0][0] == self.ahora:
            _, _, accion, args = heappop(self.eventos)
            accion(*args)

    def arrancar_cnc(self, consumir_enlace, extra_cul_a_s=0):
        """Asigna piezas disponibles a los centros libres de cada amarre."""
        for i, grupo in enumerate(self.grupos):
            enlace_prev = self.enlaces[i - 1] if i else None
            ciclo = self.ciclos[i]
            while grupo.libres:
                if enlace_prev is None:
                    if not self.esperando:
                        break
                    self.esperando -= 1
                elif not consumir_enlace(enlace_prev):
                    break
                reglaje = (
                    ciclo.preparacion_s
                    if grupo.iniciadas % ciclo.lote_preparacion == 0
                    else 0
                )
                duracion = ciclo.proceso_s + reglaje + (extra_cul_a_s if i == 1 else 0)
                grupo.iniciadas += 1
                grupo.libres -= 1
                self.programar(self.ahora + duracion, self.fin_ciclo, i)


def _crear_estado_base(referencia, centros, piezas, plazas, enlaces, ventana):
    """Construye el estado inicial compartido de eventos y medidas."""
    intervalo = referencia["intervalo_s"]
    ciclos = tuple(paso.suboperaciones[0] for paso in referencia["rutas"]["CUL"][1:4])
    inicio_medida, fin_medida = (punto * intervalo for punto in ventana)
    return _EstadoFlujo(
        intervalo=intervalo,
        ciclos=ciclos,
        grupos=[Grupo(n) for n in centros],
        enlaces=enlaces,
        piezas=piezas,
        plazas=plazas,
        inicio_medida=inicio_medida,
        fin_medida=fin_medida,
    )


def _recoger_abierto(enlace, cantidad):
    """Retira del origen las piezas embarcadas en una cuna."""
    for _ in range(cantidad):
        enlace.origen.popleft()
    enlace.en_viaje = cantidad


def _entregar_abierto(enlace, cantidad):
    """Deposita en el destino la cuna recibida y libera su reserva."""
    enlace.reserva_destino -= 1
    enlace.en_viaje = 0
    enlace.destino.append(cantidad)


def _retornar_enlace(enlace):
    """Marca el enlace como libre tras completar el retorno."""
    enlace.en_servicio = False


def _descargar_abierto(st, capacidad):
    """Transfiere piezas bloqueadas a la cola de origen cuando hay capacidad."""
    for grupo, enlace in zip(st.grupos[:2], st.enlaces, strict=True):
        huecos = min(grupo.bloqueadas, capacidad - len(enlace.origen))
        enlace.origen.extend([st.ahora] * huecos)
        grupo.bloqueadas -= huecos
        grupo.libres += huecos


def _consumir_abierto(enlace_prev):
    """Consume una pieza del destino del enlace previo en el circuito abierto."""
    cola = enlace_prev.destino
    if not cola:
        return False
    if cola[0] == 1:
        cola.popleft()
    else:
        cola[0] -= 1
    return True


def _despachar_abierto(st, tiempos, recorrido_largo):
    """Programa traslados de cunas listas respetando capacidad y exclusividad."""
    if not recorrido_largo and any(enlace.en_servicio for enlace in st.enlaces):
        return
    candidatos = []
    for i, enlace in enumerate(st.enlaces):
        if (
            enlace.en_servicio
            or len(enlace.destino) + enlace.reserva_destino >= st.plazas
        ):
            continue
        listo, cantidad = enlace.siguiente(st.grupos[i].procesadas == st.piezas)
        if cantidad:
            candidatos.append((listo, i, cantidad))
    for _, i, cantidad in sorted(candidatos):
        enlace = st.enlaces[i]
        enlace.en_servicio = True
        enlace.reserva_destino += 1
        enlace.viajes += 1
        toma, entrega, vuelta = tiempos[i]
        st.programar(st.ahora + toma, _recoger_abierto, enlace, cantidad)
        st.programar(st.ahora + entrega, _entregar_abierto, enlace, cantidad)
        st.programar(st.ahora + vuelta, _retornar_enlace, enlace)
        if not recorrido_largo:
            break


def _comprobar_abierto(st, centros, capacidad, estacionadas):
    """Verifica conservación de piezas y cotas físicas en circuito abierto."""
    en_cnc = sum(n - g.libres for n, g in zip(centros, st.grupos, strict=True))
    if st.grupos[2].procesadas + st.esperando + en_cnc + estacionadas != st.admitidas:
        raise RuntimeError("No se conservan las piezas")
    if any(
        enlace.pico_destino > st.plazas or enlace.pico_wip > 2 * capacidad
        for enlace in st.enlaces
    ):
        raise RuntimeError("Se ha rebasado el límite físico de cuna")


def simular(
    referencia,
    centros,
    piezas,
    plazas,
    *,
    ventana=(0, inf),
    recorrido_largo=False,
    extra_cul_a_s=0,
    comprobar=False,
):
    """Acopla CNC y traslados con reserva de cuna y retirada instantánea de vacías."""
    if piezas < 1 or plazas < 1 or len(centros) != 3 or min(centros) < 1:
        raise ValueError("Se requieren piezas, plazas y centros en los tres amarres")
    tiempos = MISIONES_LARGAS if recorrido_largo else (MISION_CORTA, MISION_CORTA)
    capacidad = plazas * PIEZAS_CUNA
    st = _crear_estado_base(
        referencia, centros, piezas, plazas, [ColaCunas(), ColaCunas()], ventana
    )

    st.programar(0, st.entrada)
    while st.eventos:
        st.avanzar_y_ejecutar_lote()
        _descargar_abierto(st, capacidad)
        for enlace in st.enlaces:
            enlace.registrar()
        st.arrancar_cnc(_consumir_abierto, extra_cul_a_s=extra_cul_a_s)
        _despachar_abierto(st, tiempos, recorrido_largo)
        estacionadas = sum(enlace.registrar() for enlace in st.enlaces)
        if comprobar:
            _comprobar_abierto(st, centros, capacidad, estacionadas)

    if st.grupos[2].procesadas != piezas:
        raise RuntimeError("El flujo se interrumpe antes de vaciar la serie")
    return {
        "entradas": st.entradas_medidas,
        "salidas": st.salidas,
        "variacion_wip": st.entradas_medidas - st.salidas,
        "terminadas": st.grupos[2].procesadas,
        "vaciado_s": st.ahora,
        "bloqueo_s": tuple(grupo.bloqueo_s for grupo in st.grupos),
        "hambre_s": tuple(grupo.hambre_s for grupo in st.grupos),
        "pico_origen": tuple(enlace.pico_origen for enlace in st.enlaces),
        "pico_destino": tuple(enlace.pico_destino for enlace in st.enlaces),
        "pico_wip": tuple(enlace.pico_wip for enlace in st.enlaces),
        "viajes": tuple(enlace.viajes for enlace in st.enlaces),
    }


def _promover_vacias_dest(enlace, plazas_vacias_extremo):
    """Promueve cunas ya vaciadas en destino al almacén de vacías disponibles."""
    while enlace.dest_vacias < plazas_vacias_extremo:
        idx = next((k for k, pcs in enumerate(enlace.dest_cunas) if pcs == 0), None)
        if idx is None:
            break
        del enlace.dest_cunas[idx]
        enlace.dest_vacias += 1


def _depositar_vacia(enlace, cap_extremo):
    """Completa la entrega de una cuna vacía en origen o en la base intermedia."""
    enlace.viaje_vacia -= 1
    if len(enlace.orig_cunas) + enlace.orig_vacias < cap_extremo:
        enlace.orig_vacias += 1
    else:
        enlace.base_vacias += 1


def _recoger_full(enlace, cantidad, cap_extremo, lleva_reserva=False):
    """Retira del origen una cuna llena y deposita la vacía de reserva si aplica."""
    cuna = enlace.orig_cunas.popleft()
    assert cuna[0] == cantidad
    enlace.viaje_cargada += 1
    enlace.viaje_piezas = cantidad
    if lleva_reserva:
        _depositar_vacia(enlace, cap_extremo)


def _entregar_full(st, i, cantidad, tiempos_vacia, plazas_vacias_extremo, cap_extremo):
    """Entrega una cuna cargada en destino y acopla retorno de vacía si procede."""
    enlace = st.enlaces[i]
    enlace.res_dest -= 1
    enlace.viaje_cargada -= 1
    enlace.viaje_piezas = 0
    enlace.dest_cunas.append(cantidad)
    t_pick_v, t_haul_v, t_drop_v, t_ret_o, t_ret_d = tiempos_vacia[i]
    if enlace.dest_vacias > 0:
        enlace.dest_vacias -= 1
        _promover_vacias_dest(enlace, plazas_vacias_extremo)
        enlace.viaje_vacia += 1
        enlace.viajes_vacia_acoplado += 1
        t_dep = t_pick_v + t_haul_v + t_drop_v
        st.programar(st.ahora + t_dep, _depositar_vacia, enlace, cap_extremo)
        st.programar(st.ahora + t_dep + t_ret_o, _retornar_enlace, enlace)
    else:
        st.programar(st.ahora + t_ret_d, _retornar_enlace, enlace)


def _recoger_vacia_indep(st, i, tiempos_vacia, plazas_vacias_extremo, cap_extremo):
    """Retira una cuna vacía de destino en viaje independiente hacia el origen."""
    enlace = st.enlaces[i]
    assert enlace.dest_vacias > 0
    enlace.dest_vacias -= 1
    _promover_vacias_dest(enlace, plazas_vacias_extremo)
    enlace.viaje_vacia += 1
    _, t_haul_v, t_drop_v, t_ret_o, _ = tiempos_vacia[i]
    t_dep = t_haul_v + t_drop_v
    st.programar(st.ahora + t_dep, _depositar_vacia, enlace, cap_extremo)
    st.programar(st.ahora + t_dep + t_ret_o, _retornar_enlace, enlace)


def _descargar_cerrado(st):
    """Carga piezas bloqueadas en las cunas disponibles en el extremo de origen."""
    for grupo, enlace in zip(st.grupos[:2], st.enlaces, strict=True):
        while grupo.bloqueadas > 0:
            if enlace.orig_cunas and enlace.orig_cunas[-1][0] < PIEZAS_CUNA:
                enlace.orig_cunas[-1][0] += 1
                enlace.orig_cunas[-1][1] = st.ahora
                grupo.bloqueadas -= 1
                grupo.libres += 1
            elif len(enlace.orig_cunas) < st.plazas and enlace.orig_vacias > 0:
                enlace.orig_vacias -= 1
                enlace.orig_cunas.append([1, st.ahora])
                grupo.bloqueadas -= 1
                grupo.libres += 1
            else:
                break


def _consumir_cerrado(enlace_prev, plazas_vacias_extremo):
    """Extrae una pieza de las cunas en destino y promueve cuna vacía al agotarse."""
    idx = next(
        (k for k, pcs in enumerate(enlace_prev.dest_cunas) if pcs > 0),
        None,
    )
    if idx is None:
        return False
    if enlace_prev.dest_cunas[idx] == 1:
        if enlace_prev.dest_vacias < plazas_vacias_extremo:
            del enlace_prev.dest_cunas[idx]
            enlace_prev.dest_vacias += 1
        else:
            enlace_prev.dest_cunas[idx] = 0
    else:
        enlace_prev.dest_cunas[idx] -= 1
    return True


def _candidatos_cerrados(st):
    """Lista las misiones elegibles (llena o retorno independiente de vacía)."""
    candidatos = []
    for i, enlace in enumerate(st.enlaces):
        if enlace.en_servicio:
            continue
        if len(enlace.dest_cunas) + enlace.res_dest < st.plazas and enlace.orig_cunas:
            cantidad, t_lista = enlace.orig_cunas[0]
            if cantidad == PIEZAS_CUNA or (
                st.grupos[i].procesadas == st.piezas and len(enlace.orig_cunas) == 1
            ):
                candidatos.append((0, t_lista, i, "full", cantidad))
                continue
        if enlace.orig_vacias == 0 and enlace.dest_vacias > 0:
            candidatos.append((1, st.ahora, i, "empty", 0))
    return sorted(candidatos)


def _despachar_cerrado(
    st, tiempos_full, tiempos_vacia, plazas_vacias_extremo, cap_extremo, compartido
):
    """Programa misiones cerradas de cunas llenas o retorno de vacías."""
    if compartido and any(enlace.en_servicio for enlace in st.enlaces):
        return
    for _, _, i, tipo, cantidad in _candidatos_cerrados(st):
        enlace = st.enlaces[i]
        if enlace.en_servicio:
            continue
        enlace.en_servicio = True
        if tipo == "full":
            enlace.res_dest += 1
            enlace.viajes_llenas += 1
            lleva_reserva = enlace.orig_vacias == 0 and enlace.base_vacias > 0
            t_extra = 0.0
            if lleva_reserva:
                enlace.base_vacias -= 1
                enlace.viaje_vacia += 1
                enlace.viajes_reserva_base += 1
                t_pick_v, _, t_drop_v, _, _ = tiempos_vacia[i]
                t_extra = t_pick_v + t_drop_v
            t_toma, t_entrega = tiempos_full[i]
            st.programar(
                st.ahora + t_toma + t_extra,
                _recoger_full,
                enlace,
                cantidad,
                cap_extremo,
                lleva_reserva,
            )
            st.programar(
                st.ahora + t_entrega + t_extra,
                _entregar_full,
                st,
                i,
                cantidad,
                tiempos_vacia,
                plazas_vacias_extremo,
                cap_extremo,
            )
        else:
            enlace.viajes_vacia_independiente += 1
            if st.inicio_medida <= st.ahora < st.fin_medida:
                enlace.viajes_vacia_independiente_ventana += 1
            t_pick_v, _, _, _, t_ret_d = tiempos_vacia[i]
            st.programar(
                st.ahora + t_ret_d + t_pick_v,
                _recoger_vacia_indep,
                st,
                i,
                tiempos_vacia,
                plazas_vacias_extremo,
                cap_extremo,
            )
        if compartido:
            break


def _comprobar_cerrado(
    st, centros, n_cunas_por_enlace, plazas_vacias_extremo, cap_extremo, en_enlaces
):
    """Comprueba conservación de piezas, de cunas y límites físicos de plaza."""
    en_cnc = sum(n - g.libres for n, g in zip(centros, st.grupos, strict=True))
    if st.grupos[2].procesadas + st.esperando + en_cnc + en_enlaces != st.admitidas:
        raise RuntimeError("No se conservan las piezas")
    if any(enlace.total_cunas() != n_cunas_por_enlace for enlace in st.enlaces):
        raise RuntimeError("No se conservan las cunas físicas")
    if any(
        enlace.pico_orig_plazas > st.plazas
        or enlace.pico_orig_total > cap_extremo
        or enlace.pico_dest_plazas > st.plazas
        or enlace.pico_dest_vacias > plazas_vacias_extremo
        or enlace.pico_dest_total > cap_extremo
        for enlace in st.enlaces
    ):
        raise RuntimeError("Se ha rebasado el límite físico de plazas de cuna")


def simular_cunas_cerradas(
    referencia,
    centros,
    piezas,
    plazas,
    n_cunas_por_enlace,
    tiempos_full,
    tiempos_vacia,
    *,
    plazas_vacias_extremo=1,
    compartido=False,
    ventana=(0, inf),
    comprobar=False,
) -> dict:
    """Simula los tres amarres con circuito físico cerrado 3+1 y base intermedia."""
    if (
        piezas < 1
        or plazas < 1
        or plazas_vacias_extremo < 1
        or n_cunas_por_enlace < 1
        or len(centros) != 3
        or min(centros) < 1
        or len(tiempos_full) != 2
        or len(tiempos_vacia) != 2
    ):
        raise ValueError(
            "Se requieren piezas, plazas, plazas vacías, cunas, "
            "3 amarres y tiempos para 2 enlaces"
        )

    cap_extremo = plazas + plazas_vacias_extremo
    enlaces = [
        EnlaceCunasCerradas(n_cunas_por_enlace, cap_extremo),
        EnlaceCunasCerradas(n_cunas_por_enlace, cap_extremo),
    ]
    st = _crear_estado_base(referencia, centros, piezas, plazas, enlaces, ventana)

    def _consumir(enlace_prev):
        return _consumir_cerrado(enlace_prev, plazas_vacias_extremo)

    st.programar(0, st.entrada)
    while st.eventos:
        st.avanzar_y_ejecutar_lote()
        _descargar_cerrado(st)
        st.arrancar_cnc(_consumir)
        _despachar_cerrado(
            st,
            tiempos_full,
            tiempos_vacia,
            plazas_vacias_extremo,
            cap_extremo,
            compartido,
        )
        en_enlaces = sum(enlace.registrar() for enlace in st.enlaces)
        if comprobar:
            _comprobar_cerrado(
                st,
                centros,
                n_cunas_por_enlace,
                plazas_vacias_extremo,
                cap_extremo,
                en_enlaces,
            )

    if st.grupos[2].procesadas != piezas:
        raise RuntimeError(
            "El flujo con cunas cerradas se bloquea antes de vaciar la serie"
        )
    return {
        "entradas": st.entradas_medidas,
        "salidas": st.salidas,
        "variacion_wip": st.entradas_medidas - st.salidas,
        "terminadas": st.grupos[2].procesadas,
        "vaciado_s": st.ahora,
        "bloqueo_s": tuple(grupo.bloqueo_s for grupo in st.grupos),
        "hambre_s": tuple(grupo.hambre_s for grupo in st.grupos),
        "viajes_llenas": tuple(enlace.viajes_llenas for enlace in st.enlaces),
        "viajes_vacia_acoplado": tuple(
            enlace.viajes_vacia_acoplado for enlace in st.enlaces
        ),
        "viajes_vacia_independiente": tuple(
            enlace.viajes_vacia_independiente for enlace in st.enlaces
        ),
        "viajes_vacia_independiente_ventana": tuple(
            enlace.viajes_vacia_independiente_ventana for enlace in st.enlaces
        ),
        "viajes_reserva_base": tuple(
            enlace.viajes_reserva_base for enlace in st.enlaces
        ),
        "pico_orig_plazas": tuple(enlace.pico_orig_plazas for enlace in st.enlaces),
        "pico_orig_total": tuple(enlace.pico_orig_total for enlace in st.enlaces),
        "pico_dest_plazas": tuple(enlace.pico_dest_plazas for enlace in st.enlaces),
        "pico_dest_total": tuple(enlace.pico_dest_total for enlace in st.enlaces),
        "pico_dest_vacias": tuple(enlace.pico_dest_vacias for enlace in st.enlaces),
        "pico_base_vacias": tuple(enlace.pico_base_vacias for enlace in st.enlaces),
    }


def main():
    """Publica caudal, cambio de inventario y pérdidas por grupo en la ventana fija."""
    referencia = det.construir_referencia()
    intervalo = referencia["intervalo_s"]
    ventana = (1_000, 8_000)
    objetivo = ventana[1] - ventana[0]
    print(f"Objetivo: {objetivo} salidas a {3600 / intervalo:.3f} entradas/h efectiva")
    print("Los tiempos de CNC se dividen por las entradas de la ventana.")
    print("Caso | CNC | Salidas | Δ WIP | Bloqueo (s/ent) | Sin piezas (s/ent)")
    for nombre, plazas, largo, extra in (
        ("Corto, 1 plaza", 1, False, 0),
        ("Corto, 2 plazas", 2, False, 0),
        ("Corto, 3 plazas", 3, False, 0),
        ("Largo, 3 plazas", 3, True, 0),
        ("Corto, 3 plazas, +10 s en CUL-A", 3, False, 10),
    ):
        for centros in ((9, 20, 20), (9, 21, 20)):
            resultado = simular(
                referencia,
                centros,
                9_000,
                plazas,
                ventana=ventana,
                recorrido_largo=largo,
                extra_cul_a_s=extra,
                comprobar=True,
            )
            bloqueo = "/".join(f"{s / objetivo:.3f}" for s in resultado["bloqueo_s"])
            hambre = "/".join(f"{s / objetivo:.3f}" for s in resultado["hambre_s"])
            print(
                f"{nombre} | {sum(centros)} | {resultado['salidas']} | "
                f"{resultado['variacion_wip']:+d} | {bloqueo} | {hambre}"
            )


if __name__ == "__main__":
    main()
