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
    intervalo = referencia["intervalo_s"]
    ciclos = tuple(paso.suboperaciones[0] for paso in referencia["rutas"]["CUL"][1:4])
    grupos = [Grupo(n) for n in centros]
    enlaces = [ColaCunas(), ColaCunas()]
    eventos = []
    orden = count()
    base = (MISION_CORTA, MISION_CORTA)
    tiempos = MISIONES_LARGAS if recorrido_largo else base
    capacidad = plazas * PIEZAS_CUNA
    inicio_medida, fin_medida = (punto * intervalo for punto in ventana)
    ahora = 0.0
    admitidas = esperando = entradas_medidas = salidas = 0

    def programar(t, accion, *args):
        heappush(eventos, (t, next(orden), accion, args))

    def entrada():
        nonlocal admitidas, esperando, entradas_medidas
        admitidas += 1
        esperando += 1
        entradas_medidas += inicio_medida <= ahora < fin_medida
        if admitidas < piezas:
            programar(admitidas * intervalo, entrada)

    def fin_ciclo(i):
        nonlocal salidas
        grupo = grupos[i]
        grupo.procesadas += 1
        if i == 2:
            grupo.libres += 1
            salidas += inicio_medida <= ahora < fin_medida
        else:
            grupo.bloqueadas += 1

    def recoger(enlace, cantidad):
        for _ in range(cantidad):
            enlace.origen.popleft()
        enlace.en_viaje = cantidad

    def entregar(enlace, cantidad):
        enlace.reserva_destino -= 1
        enlace.en_viaje = 0
        enlace.destino.append(cantidad)

    def retornar(enlace):
        enlace.en_servicio = False

    def descargar():
        for grupo, enlace in zip(grupos[:2], enlaces, strict=True):
            huecos = min(grupo.bloqueadas, capacidad - len(enlace.origen))
            enlace.origen.extend([ahora] * huecos)
            grupo.bloqueadas -= huecos
            grupo.libres += huecos

    def arrancar():
        nonlocal esperando
        for i, grupo in enumerate(grupos):
            cola = enlaces[i - 1].destino if i else None
            ciclo = ciclos[i]
            while grupo.libres and (esperando if cola is None else cola):
                if cola is None:
                    esperando -= 1
                elif cola[0] == 1:
                    cola.popleft()
                else:
                    cola[0] -= 1
                reglaje = (
                    ciclo.preparacion_s
                    if grupo.iniciadas % ciclo.lote_preparacion == 0
                    else 0
                )
                duracion = ciclo.proceso_s + reglaje + (extra_cul_a_s if i == 1 else 0)
                grupo.iniciadas += 1
                grupo.libres -= 1
                programar(ahora + duracion, fin_ciclo, i)

    def despachar():
        if not recorrido_largo and any(enlace.en_servicio for enlace in enlaces):
            return
        candidatos = []
        for i, enlace in enumerate(enlaces):
            if (
                enlace.en_servicio
                or len(enlace.destino) + enlace.reserva_destino >= plazas
            ):
                continue
            listo, cantidad = enlace.siguiente(grupos[i].procesadas == piezas)
            if cantidad:
                candidatos.append((listo, i, cantidad))
        for _, i, cantidad in sorted(candidatos):
            enlace = enlaces[i]
            enlace.en_servicio = True
            enlace.reserva_destino += 1
            enlace.viajes += 1
            toma, entrega, vuelta = tiempos[i]
            programar(ahora + toma, recoger, enlace, cantidad)
            programar(ahora + entrega, entregar, enlace, cantidad)
            programar(ahora + vuelta, retornar, enlace)
            if not recorrido_largo:
                break

    programar(0, entrada)
    while eventos:
        t = eventos[0][0]
        medido = max(0, min(t, fin_medida) - max(ahora, inicio_medida))
        for grupo in grupos:
            grupo.bloqueo_s += grupo.bloqueadas * medido
            grupo.hambre_s += grupo.libres * medido
        ahora = t
        while eventos and eventos[0][0] == ahora:
            _, _, accion, args = heappop(eventos)
            accion(*args)
        descargar()
        for enlace in enlaces:
            enlace.registrar()
        arrancar()
        despachar()
        estacionadas = sum(enlace.registrar() for enlace in enlaces)
        if comprobar:
            en_cnc = sum(n - g.libres for n, g in zip(centros, grupos, strict=True))
            if grupos[2].procesadas + esperando + en_cnc + estacionadas != admitidas:
                raise RuntimeError("No se conservan las piezas")
            if any(
                enlace.pico_destino > plazas or enlace.pico_wip > 2 * capacidad
                for enlace in enlaces
            ):
                raise RuntimeError("Se ha rebasado el límite físico de cuna")

    if grupos[2].procesadas != piezas:
        raise RuntimeError("El flujo se interrumpe antes de vaciar la serie")
    return {
        "entradas": entradas_medidas,
        "salidas": salidas,
        "variacion_wip": entradas_medidas - salidas,
        "terminadas": grupos[2].procesadas,
        "vaciado_s": ahora,
        "bloqueo_s": tuple(grupo.bloqueo_s for grupo in grupos),
        "hambre_s": tuple(grupo.hambre_s for grupo in grupos),
        "pico_origen": tuple(enlace.pico_origen for enlace in enlaces),
        "pico_destino": tuple(enlace.pico_destino for enlace in enlaces),
        "pico_wip": tuple(enlace.pico_wip for enlace in enlaces),
        "viajes": tuple(enlace.viajes for enlace in enlaces),
    }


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
        self.orig_vacias = min(self.n_cunas, self.cap_extremo)
        self.base_vacias = self.n_cunas - self.orig_vacias

    def total_cunas(self):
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
            "Se requieren piezas, plazas, plazas vacías, cunas, 3 amarres y tiempos para 2 enlaces"
        )

    cap_extremo = plazas + plazas_vacias_extremo
    intervalo = referencia["intervalo_s"]
    ciclos = tuple(paso.suboperaciones[0] for paso in referencia["rutas"]["CUL"][1:4])
    grupos = [Grupo(n) for n in centros]
    enlaces = [
        EnlaceCunasCerradas(n_cunas_por_enlace, cap_extremo),
        EnlaceCunasCerradas(n_cunas_por_enlace, cap_extremo),
    ]
    eventos = []
    orden = count()
    inicio_medida, fin_medida = (punto * intervalo for punto in ventana)
    ahora = 0.0
    admitidas = esperando = entradas_medidas = salidas = 0

    def programar(t, accion, *args):
        heappush(eventos, (t, next(orden), accion, args))

    def entrada():
        nonlocal admitidas, esperando, entradas_medidas
        admitidas += 1
        esperando += 1
        entradas_medidas += inicio_medida <= ahora < fin_medida
        if admitidas < piezas:
            programar(admitidas * intervalo, entrada)

    def fin_ciclo(i):
        nonlocal salidas
        grupo = grupos[i]
        grupo.procesadas += 1
        if i == 2:
            grupo.libres += 1
            salidas += inicio_medida <= ahora < fin_medida
        else:
            grupo.bloqueadas += 1

    def promover_vacias_dest(enlace):
        while enlace.dest_vacias < plazas_vacias_extremo:
            idx = next((k for k, pcs in enumerate(enlace.dest_cunas) if pcs == 0), None)
            if idx is None:
                break
            del enlace.dest_cunas[idx]
            enlace.dest_vacias += 1

    def depositar_vacia(enlace):
        enlace.viaje_vacia -= 1
        if len(enlace.orig_cunas) + enlace.orig_vacias < cap_extremo:
            enlace.orig_vacias += 1
        else:
            enlace.base_vacias += 1

    def recoger_full(enlace, cantidad, lleva_reserva=False):
        cuna = enlace.orig_cunas.popleft()
        assert cuna[0] == cantidad
        enlace.viaje_cargada += 1
        enlace.viaje_piezas = cantidad
        if lleva_reserva:
            depositar_vacia(enlace)

    def entregar_full(i, cantidad):
        enlace = enlaces[i]
        enlace.res_dest -= 1
        enlace.viaje_cargada -= 1
        enlace.viaje_piezas = 0
        enlace.dest_cunas.append(cantidad)
        t_pick_v, t_haul_v, t_drop_v, t_ret_o, t_ret_d = tiempos_vacia[i]
        if enlace.dest_vacias > 0:
            enlace.dest_vacias -= 1
            promover_vacias_dest(enlace)
            enlace.viaje_vacia += 1
            enlace.viajes_vacia_acoplado += 1
            t_dep = t_pick_v + t_haul_v + t_drop_v
            programar(ahora + t_dep, depositar_vacia, enlace)
            programar(ahora + t_dep + t_ret_o, fin_servicio, enlace)
        else:
            programar(ahora + t_ret_d, fin_servicio, enlace)

    def recoger_vacia_indep(i):
        enlace = enlaces[i]
        assert enlace.dest_vacias > 0
        enlace.dest_vacias -= 1
        promover_vacias_dest(enlace)
        enlace.viaje_vacia += 1
        _, t_haul_v, t_drop_v, t_ret_o, _ = tiempos_vacia[i]
        t_dep = t_haul_v + t_drop_v
        programar(ahora + t_dep, depositar_vacia, enlace)
        programar(ahora + t_dep + t_ret_o, fin_servicio, enlace)

    def fin_servicio(enlace):
        enlace.en_servicio = False

    def descargar():
        for grupo, enlace in zip(grupos[:2], enlaces, strict=True):
            while grupo.bloqueadas > 0:
                if enlace.orig_cunas and enlace.orig_cunas[-1][0] < PIEZAS_CUNA:
                    enlace.orig_cunas[-1][0] += 1
                    enlace.orig_cunas[-1][1] = ahora
                    grupo.bloqueadas -= 1
                    grupo.libres += 1
                elif len(enlace.orig_cunas) < plazas and enlace.orig_vacias > 0:
                    enlace.orig_vacias -= 1
                    enlace.orig_cunas.append([1, ahora])
                    grupo.bloqueadas -= 1
                    grupo.libres += 1
                else:
                    break

    def arrancar():
        nonlocal esperando
        for i, grupo in enumerate(grupos):
            enlace_prev = enlaces[i - 1] if i else None
            ciclo = ciclos[i]
            while grupo.libres:
                if enlace_prev is None:
                    if not esperando:
                        break
                    esperando -= 1
                else:
                    idx = next(
                        (k for k, pcs in enumerate(enlace_prev.dest_cunas) if pcs > 0),
                        None,
                    )
                    if idx is None:
                        break
                    if enlace_prev.dest_cunas[idx] == 1:
                        if enlace_prev.dest_vacias < plazas_vacias_extremo:
                            del enlace_prev.dest_cunas[idx]
                            enlace_prev.dest_vacias += 1
                        else:
                            enlace_prev.dest_cunas[idx] = 0
                    else:
                        enlace_prev.dest_cunas[idx] -= 1
                reglaje = (
                    ciclo.preparacion_s
                    if grupo.iniciadas % ciclo.lote_preparacion == 0
                    else 0
                )
                grupo.iniciadas += 1
                grupo.libres -= 1
                programar(ahora + ciclo.proceso_s + reglaje, fin_ciclo, i)

    def despachar():
        if compartido and any(enlace.en_servicio for enlace in enlaces):
            return
        candidatos = []
        for i, enlace in enumerate(enlaces):
            if enlace.en_servicio:
                continue
            if len(enlace.dest_cunas) + enlace.res_dest < plazas and enlace.orig_cunas:
                cantidad, t_lista = enlace.orig_cunas[0]
                if cantidad == PIEZAS_CUNA or (
                    grupos[i].procesadas == piezas and len(enlace.orig_cunas) == 1
                ):
                    candidatos.append((0, t_lista, i, "full", cantidad))
                    continue
            if enlace.orig_vacias == 0 and enlace.dest_vacias > 0:
                candidatos.append((1, ahora, i, "empty", 0))
        for _, _, i, tipo, cantidad in sorted(candidatos):
            enlace = enlaces[i]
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
                programar(ahora + t_toma + t_extra, recoger_full, enlace, cantidad, lleva_reserva)
                programar(ahora + t_entrega + t_extra, entregar_full, i, cantidad)
            else:
                enlace.viajes_vacia_independiente += 1
                if inicio_medida <= ahora < fin_medida:
                    enlace.viajes_vacia_independiente_ventana += 1
                t_pick_v, _, _, _, t_ret_d = tiempos_vacia[i]
                programar(ahora + t_ret_d + t_pick_v, recoger_vacia_indep, i)
            if compartido:
                break

    programar(0, entrada)
    while eventos:
        t = eventos[0][0]
        medido = max(0, min(t, fin_medida) - max(ahora, inicio_medida))
        for grupo in grupos:
            grupo.bloqueo_s += grupo.bloqueadas * medido
            grupo.hambre_s += grupo.libres * medido
        ahora = t
        while eventos and eventos[0][0] == ahora:
            _, _, accion, args = heappop(eventos)
            accion(*args)
        descargar()
        arrancar()
        despachar()
        en_enlaces = sum(enlace.registrar() for enlace in enlaces)
        if comprobar:
            en_cnc = sum(n - g.libres for n, g in zip(centros, grupos, strict=True))
            if grupos[2].procesadas + esperando + en_cnc + en_enlaces != admitidas:
                raise RuntimeError("No se conservan las piezas")
            if any(enlace.total_cunas() != n_cunas_por_enlace for enlace in enlaces):
                raise RuntimeError("No se conservan las cunas físicas")
            if any(
                enlace.pico_orig_plazas > plazas
                or enlace.pico_orig_total > cap_extremo
                or enlace.pico_dest_plazas > plazas
                or enlace.pico_dest_vacias > plazas_vacias_extremo
                or enlace.pico_dest_total > cap_extremo
                for enlace in enlaces
            ):
                raise RuntimeError("Se ha rebasado el límite físico de plazas de cuna")

    if grupos[2].procesadas != piezas:
        raise RuntimeError("El flujo con cunas cerradas se bloquea antes de vaciar la serie")
    return {
        "entradas": entradas_medidas,
        "salidas": salidas,
        "variacion_wip": entradas_medidas - salidas,
        "terminadas": grupos[2].procesadas,
        "vaciado_s": ahora,
        "bloqueo_s": tuple(grupo.bloqueo_s for grupo in grupos),
        "hambre_s": tuple(grupo.hambre_s for grupo in grupos),
        "viajes_llenas": tuple(enlace.viajes_llenas for enlace in enlaces),
        "viajes_vacia_acoplado": tuple(enlace.viajes_vacia_acoplado for enlace in enlaces),
        "viajes_vacia_independiente": tuple(
            enlace.viajes_vacia_independiente for enlace in enlaces
        ),
        "viajes_vacia_independiente_ventana": tuple(
            enlace.viajes_vacia_independiente_ventana for enlace in enlaces
        ),
        "viajes_reserva_base": tuple(enlace.viajes_reserva_base for enlace in enlaces),
        "pico_orig_plazas": tuple(enlace.pico_orig_plazas for enlace in enlaces),
        "pico_orig_total": tuple(enlace.pico_orig_total for enlace in enlaces),
        "pico_dest_plazas": tuple(enlace.pico_dest_plazas for enlace in enlaces),
        "pico_dest_total": tuple(enlace.pico_dest_total for enlace in enlaces),
        "pico_dest_vacias": tuple(enlace.pico_dest_vacias for enlace in enlaces),
        "pico_base_vacias": tuple(enlace.pico_base_vacias for enlace in enlaces),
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
