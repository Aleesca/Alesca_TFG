"""Contraste determinista de cunas finitas entre los tres amarres de CUL-01."""

from collections import Counter, deque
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

    centros: int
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
    plazas_vacias: int
    cap_extremo: int
    t_llena: tuple
    t_vacia: tuple
    orig_cunas: deque = field(default_factory=deque)
    orig_vacias: int = 0
    viaje_piezas: int = 0  # Piezas de la cuna llena en viaje, si la hay.
    dest_cunas: list = field(default_factory=list)
    res_dest: int = 0
    dest_vacias: int = 0
    viaje_vacia: int = 0
    base_vacias: int = 0
    en_servicio: bool = False
    viajes: Counter = field(default_factory=Counter)
    picos: Counter = field(default_factory=Counter)

    def __post_init__(self):
        """Inicializa las cunas vacías repartidas entre el origen y la base."""
        self.orig_vacias = min(self.n_cunas, self.cap_extremo)
        self.base_vacias = self.n_cunas - self.orig_vacias

    def total_cunas(self):
        """Devuelve el total de cunas físicas presentes en el enlace."""
        return (
            len(self.orig_cunas)
            + self.orig_vacias
            + (self.viaje_piezas > 0)
            + len(self.dest_cunas)
            + self.dest_vacias
            + self.viaje_vacia
            + self.base_vacias
        )

    def promover_vacias(self):
        """Pasa cunas ya vaciadas en destino a las plazas de vacías libres."""
        while self.dest_vacias < self.plazas_vacias and 0 in self.dest_cunas:
            self.dest_cunas.remove(0)
            self.dest_vacias += 1

    def registrar(self):
        """Actualiza los picos de ocupación y devuelve las piezas en el enlace."""
        orig, dest = len(self.orig_cunas), len(self.dest_cunas) + self.res_dest
        for clave, valor in (
            ("orig_plazas", orig),
            ("orig_total", orig + self.orig_vacias),
            ("dest_plazas", dest),
            ("dest_total", dest + self.dest_vacias),
            ("dest_vacias", self.dest_vacias),
            ("base_vacias", self.base_vacias),
        ):
            self.picos[clave] = max(self.picos[clave], valor)
        return (
            sum(piezas for piezas, _ in self.orig_cunas)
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

    def comprobar_piezas(self, en_enlaces):
        """Verifica que las piezas admitidas están terminadas, en cola, CNC o enlace."""
        en_cnc = sum(g.centros - g.libres for g in self.grupos)
        if (
            self.grupos[2].procesadas + self.esperando + en_cnc + en_enlaces
            != self.admitidas
        ):
            raise RuntimeError("No se conservan las piezas")

    def resumir(self):
        """Devuelve caudal y pérdidas de la ventana tras vaciar la serie."""
        if self.grupos[2].procesadas != self.piezas:
            raise RuntimeError("El flujo se interrumpe antes de vaciar la serie")
        return {
            "entradas": self.entradas_medidas,
            "salidas": self.salidas,
            "variacion_wip": self.entradas_medidas - self.salidas,
            "terminadas": self.grupos[2].procesadas,
            "vaciado_s": self.ahora,
            "bloqueo_s": tuple(grupo.bloqueo_s for grupo in self.grupos),
            "hambre_s": tuple(grupo.hambre_s for grupo in self.grupos),
        }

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
        grupos=[Grupo(n, n) for n in centros],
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


def _comprobar_abierto(st, capacidad):
    """Verifica las cotas físicas de cuna en circuito abierto."""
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
            st.comprobar_piezas(estacionadas)
            _comprobar_abierto(st, capacidad)

    return st.resumir() | {
        clave: tuple(getattr(enlace, clave) for enlace in st.enlaces)
        for clave in ("pico_origen", "pico_destino", "pico_wip", "viajes")
    }


def _depositar_vacia(enlace):
    """Completa la entrega de una cuna vacía en origen o en la base intermedia."""
    enlace.viaje_vacia -= 1
    if len(enlace.orig_cunas) + enlace.orig_vacias < enlace.cap_extremo:
        enlace.orig_vacias += 1
    else:
        enlace.base_vacias += 1


def _recoger_llena(enlace, lleva_vacia):
    """Retira del origen una cuna llena y deposita la vacía de base si la traía."""
    enlace.viaje_piezas, _ = enlace.orig_cunas.popleft()
    if lleva_vacia:
        _depositar_vacia(enlace)


def _entregar_llena(st, enlace):
    """Entrega una cuna cargada en destino y acopla retorno de vacía si procede."""
    enlace.res_dest -= 1
    enlace.dest_cunas.append(enlace.viaje_piezas)
    enlace.viaje_piezas = 0
    t_toma, t_ida, t_deposito, _, t_base = enlace.t_vacia
    if enlace.dest_vacias:
        enlace.viajes["vacia_acoplado"] += 1
        _retornar_vacia(st, enlace, t_toma + t_ida + t_deposito)
    else:
        st.programar(st.ahora + t_base, _retornar_enlace, enlace)


def _retornar_vacia(st, enlace, t_deposito):
    """Retira una cuna vacía de destino y programa su depósito y la vuelta a base."""
    enlace.dest_vacias -= 1
    enlace.promover_vacias()
    enlace.viaje_vacia += 1
    st.programar(st.ahora + t_deposito, _depositar_vacia, enlace)
    st.programar(st.ahora + t_deposito + enlace.t_vacia[3], _retornar_enlace, enlace)


def _descargar_cerrado(st):
    """Carga piezas bloqueadas en las cunas disponibles en el extremo de origen."""
    for grupo, enlace in zip(st.grupos[:2], st.enlaces, strict=True):
        while grupo.bloqueadas:
            if not enlace.orig_cunas or enlace.orig_cunas[-1][0] == PIEZAS_CUNA:
                if len(enlace.orig_cunas) >= st.plazas or not enlace.orig_vacias:
                    break
                enlace.orig_vacias -= 1
                enlace.orig_cunas.append([0, st.ahora])
            enlace.orig_cunas[-1][0] += 1
            enlace.orig_cunas[-1][1] = st.ahora
            grupo.bloqueadas -= 1
            grupo.libres += 1


def _consumir_cerrado(enlace):
    """Extrae una pieza de las cunas en destino y promueve cuna vacía al agotarse."""
    for i, piezas in enumerate(enlace.dest_cunas):
        if piezas:
            enlace.dest_cunas[i] -= 1
            enlace.promover_vacias()
            return True
    return False


def _despachar_cerrado(st, compartido):
    """Programa misiones de cunas llenas o, si faltan vacías en origen, su retorno."""
    if compartido and any(enlace.en_servicio for enlace in st.enlaces):
        return
    candidatos = []
    for i, enlace in enumerate(st.enlaces):
        if enlace.en_servicio:
            continue
        fin_serie = st.grupos[i].procesadas == st.piezas
        if (
            enlace.orig_cunas
            and len(enlace.dest_cunas) + enlace.res_dest < st.plazas
            and (
                enlace.orig_cunas[0][0] == PIEZAS_CUNA
                or (fin_serie and len(enlace.orig_cunas) == 1)
            )
        ):
            candidatos.append((0, enlace.orig_cunas[0][1], i))
        elif not enlace.orig_vacias and enlace.dest_vacias:
            candidatos.append((1, st.ahora, i))
    for solo_vacia, _, i in sorted(candidatos)[: 1 if compartido else None]:
        enlace = st.enlaces[i]
        enlace.en_servicio = True
        t_toma_v, t_ida_v, t_deposito_v, _, t_base = enlace.t_vacia
        if solo_vacia:
            enlace.viajes["vacia_independiente"] += 1
            if st.inicio_medida <= st.ahora < st.fin_medida:
                enlace.viajes["vacia_independiente_ventana"] += 1
            st.programar(
                st.ahora + t_base + t_toma_v,
                _retornar_vacia,
                st,
                enlace,
                t_ida_v + t_deposito_v,
            )
            continue
        enlace.res_dest += 1
        enlace.viajes["llenas"] += 1
        lleva_vacia = not enlace.orig_vacias and enlace.base_vacias > 0
        t_extra = 0.0
        if lleva_vacia:
            enlace.base_vacias -= 1
            enlace.viaje_vacia += 1
            enlace.viajes["reserva_base"] += 1
            t_extra = t_toma_v + t_deposito_v
        t_toma, t_entrega = enlace.t_llena
        st.programar(st.ahora + t_toma + t_extra, _recoger_llena, enlace, lleva_vacia)
        st.programar(st.ahora + t_entrega + t_extra, _entregar_llena, st, enlace)


def _comprobar_cerrado(st):
    """Comprueba conservación de cunas y límites físicos de plaza."""
    for enlace in st.enlaces:
        if enlace.total_cunas() != enlace.n_cunas:
            raise RuntimeError("No se conservan las cunas físicas")
        picos = enlace.picos
        if (
            max(picos["orig_plazas"], picos["dest_plazas"]) > st.plazas
            or max(picos["orig_total"], picos["dest_total"]) > enlace.cap_extremo
            or picos["dest_vacias"] > enlace.plazas_vacias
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
        min(piezas, plazas, plazas_vacias_extremo, n_cunas_por_enlace, *centros) < 1
        or len(centros) != 3
        or not len(tiempos_full) == len(tiempos_vacia) == 2
    ):
        raise ValueError(
            "Se requieren piezas, plazas, plazas vacías, cunas, "
            "3 amarres y tiempos para 2 enlaces"
        )
    enlaces = [
        EnlaceCunasCerradas(
            n_cunas_por_enlace,
            plazas_vacias_extremo,
            plazas + plazas_vacias_extremo,
            t_llena,
            t_vacia,
        )
        for t_llena, t_vacia in zip(tiempos_full, tiempos_vacia, strict=True)
    ]
    st = _crear_estado_base(referencia, centros, piezas, plazas, enlaces, ventana)

    st.programar(0, st.entrada)
    while st.eventos:
        st.avanzar_y_ejecutar_lote()
        _descargar_cerrado(st)
        st.arrancar_cnc(_consumir_cerrado)
        _despachar_cerrado(st, compartido)
        en_enlaces = sum(enlace.registrar() for enlace in st.enlaces)
        if comprobar:
            st.comprobar_piezas(en_enlaces)
            _comprobar_cerrado(st)

    resultado = st.resumir()
    for clave in (
        "llenas",
        "vacia_acoplado",
        "vacia_independiente",
        "vacia_independiente_ventana",
        "reserva_base",
    ):
        resultado[f"viajes_{clave}"] = tuple(e.viajes[clave] for e in enlaces)
    for clave in (
        "orig_plazas",
        "orig_total",
        "dest_plazas",
        "dest_total",
        "dest_vacias",
        "base_vacias",
    ):
        resultado[f"pico_{clave}"] = tuple(e.picos[clave] for e in enlaces)
    return resultado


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
