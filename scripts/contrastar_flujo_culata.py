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
