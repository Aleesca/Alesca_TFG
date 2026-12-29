// Movimiento propio de la máquina durante las fases automáticas.
import { recorrido } from "./turno.mjs";

const acotar = (u) => Math.max(0, Math.min(1, u));
export const suave = (u) => acotar(u) ** 2 * (3 - 2 * acotar(u));
const tramo = (v, a, b) => suave((v - a) / (b - a));

// Segundos que tarda el cabezal en ir al punto de cambio y el doble brazo en cambiar la herramienta.
const SUBIDA_S = 0.5,
  CAMBIO_S = 2;
const RADIO_BRAZO_MM = 269;
export const BRAZO = { centro: [2400 - RADIO_BRAZO_MM, 910, 0], radio: RADIO_BRAZO_MM, baja: 120 };

/** Doble brazo a mitad de cambio: giro del brazo, giro de las herramientas y descenso, según `v` de 0 a 1. */
export function dobleBrazo(v) {
  const vuelta = 180 * tramo(v, 0.36, 0.64);
  return {
    giro: 90 * (tramo(v, 0, 0.16) + tramo(v, 0.84, 1) - 1) + vuelta,
    vuelta,
    baja: BRAZO.baja * (tramo(v, 0.16, 0.36) - tramo(v, 0.64, 0.84)),
  };
}

const caminos = new WeakMap();
const camino = (modelo) => {
  if (!caminos.has(modelo))
    caminos.set(modelo, recorrido(modelo.tapa, modelo.ruta["TAP-01"].fases));
  return caminos.get(modelo);
};

/** Trayectoria de la receta de TAP-01 y herramienta montada en un instante de la fase `n`. */
export function cicloTapa(modelo, n, hecho, total) {
  const { fases } = modelo.ruta["TAP-01"];
  const cambia = (j) => fases[j].nombre.startsWith("ATC");
  const util = (j) =>
    fases.slice(0, j + 1).findLast((f) => f.nombre.startsWith("ATC"))?.nombre === "ATC_a_fresa" ? "fresa" : "mandrinado";
  const cambio = cambia(n - 1) ? acotar((hecho - SUBIDA_S) / CAMBIO_S) : 1;
  const ultima = n === fases.length;
  return {
    ...camino(modelo)(n, hecho, total),
    // Fuera del cambio, el cabezal está a la altura de trabajo.
    altura: cambia(n - 1)
      ? 1 - suave(hecho / SUBIDA_S) + (ultima ? 0 : suave((hecho - SUBIDA_S - CAMBIO_S) / SUBIDA_S))
      : 1,
    // Tras el último cambio, la mesa vuelve al sitio de carga.
    regreso: ultima ? suave((hecho - total + 2) / 2) : 0,
    herramienta: { sale: n > 1 ? util(n - 2) : "mandrinado", entra: util(n - 1), cambio },
  };
}
