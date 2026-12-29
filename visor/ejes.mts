import type { Modelo, Paso, Segundos } from "./datos.mjs";
// Movimiento propio de la máquina durante las fases automáticas.
import { recorrido } from "./turno.mjs";

const acotar = (u: number) => Math.max(0, Math.min(1, u));
export const suave = (u: number) => acotar(u) ** 2 * (3 - 2 * acotar(u));
const tramo = (v: number, a: number, b: number) => suave((v - a) / (b - a));
const LAVADO = /^(asperjado|lavado|aclarado)/;

const ARRANQUE_S = 1.5;
/** Fracción del giro total, con arranque y parada en rampa. */
export function girado(hecho: Segundos, total: Segundos) {
  const r = Math.min(ARRANQUE_S, total / 2),
    queda = total - hecho;
  const s = hecho < r ? hecho ** 2 / (2 * r) : queda < r ? total - r - queda ** 2 / (2 * r) : hecho - r / 2;
  return s / (total - r);
}
/** Vueltas del rotor de una lavadora. */
export const lavado = (nombre: string, hecho: Segundos, total: Segundos) => (LAVADO.test(nombre) ? girado(hecho, total) : 0);

// Segundos que tarda el cabezal en ir al punto de cambio y el doble brazo en cambiar la herramienta.
const SUBIDA_S = 0.5,
  CAMBIO_S = 2;
// Un cambio de herramienta de la culata en el motor.
const CADA_CAMBIO_S = 12;
const RADIO_BRAZO_MM = 269;
export const BRAZO = { centro: [2400 - RADIO_BRAZO_MM, 910, 0], radio: RADIO_BRAZO_MM, baja: 120 };

/** Doble brazo a mitad de cambio: giro del brazo, giro de las herramientas y descenso, según `v` de 0 a 1. */
export function dobleBrazo(v: number) {
  const vuelta = 180 * tramo(v, 0.36, 0.64);
  return {
    giro: 90 * (tramo(v, 0, 0.16) + tramo(v, 0.84, 1) - 1) + vuelta,
    vuelta,
    baja: BRAZO.baja * (tramo(v, 0.16, 0.36) - tramo(v, 0.64, 0.84)),
  };
}

const caminos = new WeakMap<Modelo, ReturnType<typeof recorrido>>();
const camino = (modelo: Modelo) => {
  if (!caminos.has(modelo))
    caminos.set(modelo, recorrido(modelo.tapa, modelo.ruta["TAP-01"].fases));
  return caminos.get(modelo)!;
};

// Altura del cabezal y avance del doble brazo en un cambio que ocupa `total`.
const cambiar = (hecho: Segundos, final: boolean) => ({
  altura: 1 - suave(hecho / SUBIDA_S) + (final ? 0 : suave((hecho - SUBIDA_S - CAMBIO_S) / SUBIDA_S)),
  cambio: acotar((hecho - SUBIDA_S) / CAMBIO_S),
});

/** Trayectoria de la receta de TAP-01 y herramienta montada en un instante de la fase `n`. */
export function cicloTapa(modelo: Modelo, n: number, hecho: Segundos, total: Segundos) {
  const { fases } = modelo.ruta["TAP-01"];
  const cambia = (j: number) => fases[j].nombre.startsWith("ATC");
  const util = (j: number) =>
    fases.slice(0, j + 1).findLast((f) => f.nombre.startsWith("ATC"))?.nombre === "ATC_a_fresa" ? "fresa" : "mandrinado";
  const ultima = n === fases.length;
  const { altura, cambio } = cambia(n - 1) ? cambiar(hecho, ultima) : { altura: 1, cambio: 1 };
  return {
    ...camino(modelo)(n, hecho, total),
    altura,
    // Tras el último cambio, la mesa vuelve al sitio de carga.
    regreso: ultima ? suave((hecho - total + 2) / 2) : 0,
    herramienta: { sale: n > 1 ? util(n - 2) : "mandrinado", entra: util(n - 1), cambio },
  };
}

const OTRA = "mandrinado";
/**
 * Cambios de herramienta de un amarre de culata, cuyas operaciones usan por orden las de `utiles`. El último cambio monta la de la operación que sigue. Las que pasan antes por el husillo no están definidas.
 */
export function cicloCulata(utiles: string[], fases: Paso[], n: number, hecho: Segundos, total: Segundos) {
  const cambia = ({ nombre }: { nombre?: string }) => nombre === "cambios",
    anteriores = fases.slice(0, n - 1),
    cortes = anteriores.filter((f) => f.nombre === "mecanizado").length;
  const montada = utiles.at(cortes - 1)!,
    pedida = utiles[Math.min(cortes, utiles.length - 1)];
  // Tras el último corte, la mesa vuelve al sitio de carga.
  const regreso = n === fases.length ? suave((hecho - total + 2) / 2) : 0;
  if (!cambia(fases[n - 1])) {
    const util = cambia(anteriores.findLast((f) => cambia(f) || f.nombre === "mecanizado") ?? {}) ? pedida : montada;
    return { altura: 1, regreso, herramienta: { sale: util, entra: util, cambio: 1 } };
  }
  const veces = Math.round(total / CADA_CAMBIO_S),
    k = Math.min(veces - 1, Math.floor(hecho / CADA_CAMBIO_S));
  const { altura, cambio } = cambiar(hecho - k * CADA_CAMBIO_S, false);
  return {
    altura,
    regreso,
    herramienta: { sale: k ? OTRA : montada, entra: k === veces - 1 ? pedida : OTRA, cambio },
  };
}
