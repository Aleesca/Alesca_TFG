"""Contrasta las citas y la espera del día punta de U-45-COM."""

from collections import deque
from dataclasses import dataclass

JORNADA_MIN = 24 * 60
FAMILIAS = ("culata", "cigüeñal", "tapa")


@dataclass(frozen=True)
class Viaje:
    """Cita de una visita, medida en minutos desde el inicio de la jornada."""

    cita: int
    flujo: str
    familia: str


def citas_dia():
    """Cinco olas de tres familias por flujo, escalonadas entre IN y OUT."""
    return [
        Viaje(90 * (len(FAMILIAS) * ola + familia) + desfase, flujo, nombre)
        for ola in range(5)
        for familia, nombre in enumerate(FAMILIAS)
        for flujo, desfase in (("IN", 0), ("OUT", 45))
    ]


def comprobar(llegadas, servicio, maniobra, *, un_solo_vehiculo=False):
    """Resuelve citas a minuto entero con una puerta por flujo y playa exclusiva.

    La salida de una puerta lista tiene prioridad. La siguiente entrada se elige
    por antigüedad entre las que pueden iniciar maniobra. Cada puerta se ocupa
    desde el inicio de la entrada hasta el final de la salida.
    """
    pendientes = deque(sorted(llegadas, key=lambda fila: (fila[0], fila[1].cita)))
    cola = []
    puertas = dict.fromkeys(servicio)
    espera_max = dict.fromkeys(servicio, 0)
    entrada_max = 0
    espera_conjunta_max = 0
    salidas = []
    playa_libre = 0
    minuto = 0
    while len(salidas) < len(llegadas):
        while pendientes and pendientes[0][0] == minuto:
            cola.append(pendientes.popleft())
        if minuto >= playa_libre:
            listas = [(fin, flujo) for flujo, fin in puertas.items() if fin is not None]
            if listas and min(listas)[0] <= minuto:
                _, flujo = min(listas)
                playa_libre = minuto + maniobra
                puertas[flujo] = None
                salidas.append(playa_libre)
            elif not (un_solo_vehiculo and listas):
                for indice, (llegada, viaje) in enumerate(cola):
                    if puertas[viaje.flujo] is None:
                        playa_libre = minuto + maniobra
                        puertas[viaje.flujo] = playa_libre + servicio[viaje.flujo]
                        entrada_max = max(entrada_max, minuto - llegada)
                        cola.pop(indice)
                        break
        espera_conjunta_max = max(espera_conjunta_max, len(cola))
        for flujo in espera_max:
            espera_max[flujo] = max(
                espera_max[flujo], sum(viaje.flujo == flujo for _, viaje in cola)
            )
        minuto += 1
    return (
        espera_conjunta_max,
        espera_max["IN"],
        espera_max["OUT"],
        entrada_max,
        max(salidas),
    )


def main():
    """Compara el día base con retrasos, servicio más largo y puertas excluyentes."""
    citas = citas_dia()
    en_hora = [(viaje.cita, viaje) for viaje in citas]
    solape = [(viaje.cita + (45 if viaje.cita == 360 else 0), viaje) for viaje in citas]
    racimo = [
        (450 if 360 <= viaje.cita <= 495 else viaje.cita, viaje) for viaje in citas
    ]
    base = {"IN": 55, "OUT": 45}
    extendido = {"IN": 60, "OUT": 50}
    lento = {"IN": 70, "OUT": 60}
    casos = (
        ("Citas base", comprobar(en_hora, base, 8)),
        ("Coincidencia IN/OUT", comprobar(solape, base, 8)),
        ("Coincidencia con servicio extendido", comprobar(solape, extendido, 10)),
        ("Servicio prolongado", comprobar(en_hora, lento, 12)),
        ("Coincidencia y servicio prolongado", comprobar(solape, lento, 12)),
        ("Cuatro llegadas juntas", comprobar(racimo, lento, 12)),
        (
            "Un solo vehículo en playa y muelles",
            comprobar(en_hora, base, 8, un_solo_vehiculo=True),
        ),
    )
    print(
        "Escenario | Espera conjunta/IN/OUT | Espera máxima (min) | Última salida desde el inicio"
    )
    for nombre, (junta, entrada, salida, demora, fin) in casos:
        horas, minutos = divmod(fin, 60)
        print(
            f"{nombre} | {junta}/{entrada}/{salida} | {demora} | {horas:02}:{minutos:02}"
        )
    print(f"Jornada en minutos: {JORNADA_MIN}")


if __name__ == "__main__":
    main()
