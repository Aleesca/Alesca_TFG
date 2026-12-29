// Movimiento propio de la máquina durante las fases automáticas.
import { recorrido } from "./turno.mjs";

const acotar = (u) => Math.max(0, Math.min(1, u));
export const suave = (u) => acotar(u) ** 2 * (3 - 2 * acotar(u));
const tramo = (v, a, b) => suave((v - a) / (b - a));
const CORTE = /^(mandrinado|planeado|mecanizado|proceso_de_estacion)/,
  LAVADO = /^(asperjado|lavado|aclarado)/;

// Fracción del giro total, con arranque y parada en rampa.
const ARRANQUE_S = 1.5;
function girado(hecho, total) {
  const r = Math.min(ARRANQUE_S, total / 2),
    queda = total - hecho;
  const s = hecho < r ? hecho ** 2 / (2 * r) : queda < r ? total - r - queda ** 2 / (2 * r) : hecho - r / 2;
  return s / (total - r);
}

// Pasadas de ida y vuelta: aproximación rápida, avance uniforme y retirada. `x` va de -1 a 1 y `z` es 1 en el corte.
function pasada(hecho, total, cada) {
  const n = Math.max(1, Math.round(total / cada)),
    dura = total / n,
    k = Math.min(n - 1, Math.floor(hecho / dura)),
    v = hecho / dura - k,
    sentido = k % 2 ? -1 : 1;
  const desde = k ? -sentido : 0,
    sale = k === n - 1 ? 0 : sentido;
  const x =
    v < 0.08
      ? desde + (-sentido - desde) * tramo(v, 0, 0.08)
      : v < 0.92
        ? sentido * (2 * acotar((v - 0.12) / 0.76) - 1)
        : sentido + (sale - sentido) * tramo(v, 0.92, 1);
  // Cada pasada va por su fila: -1, 0 o 1.
  const en = (j) => (j < 0 || j === n ? 0 : (j % 3) - 1);
  const fila = en(k) + (en(k - 1) - en(k)) * (1 - tramo(v, 0, 0.08)) + (k === n - 1 ? -en(k) * tramo(v, 0.92, 1) : 0);
  return { x, z: tramo(v, 0.08, 0.12) - tramo(v, 0.88, 0.92), fila };
}

/** Ejes, giros y tambor de una máquina sin receta. */
export function ejes(nombre, hecho, total) {
  const corta = CORTE.test(nombre) && pasada(hecho, total, 8);
  return {
    acercamiento: corta ? corta.z : 0,
    vaiven: corta ? corta.x : 0,
    giro: corta ? girado(hecho, total) : 0,
    lavado: LAVADO.test(nombre) ? girado(hecho, total) : 0,
  };
}

// Segundos que tarda el cabezal en ir al punto de cambio y el doble brazo en cambiar la herramienta.
const SUBIDA_S = 0.5,
  CAMBIO_S = 2;
// Un cambio de herramienta de la culata en el motor.
const CADA_CAMBIO_S = 12;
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

// Altura del cabezal y avance del doble brazo en un cambio que ocupa `total`.
const cambiar = (hecho, final) => ({
  altura: 1 - suave(hecho / SUBIDA_S) + (final ? 0 : suave((hecho - SUBIDA_S - CAMBIO_S) / SUBIDA_S)),
  cambio: acotar((hecho - SUBIDA_S) / CAMBIO_S),
});

/** Trayectoria de la receta de TAP-01 y herramienta montada en un instante de la fase `n`. */
export function cicloTapa(modelo, n, hecho, total) {
  const { fases } = modelo.ruta["TAP-01"];
  const cambia = (j) => fases[j].nombre.startsWith("ATC");
  const util = (j) =>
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

// Recorrido de las pasadas sobre la culata y separación en vacío, en mm.
const PASADA = { x: 210, y: 70, vacio: 120, cada: 6 };

/** Pasadas ilustrativas sobre la culata, con sus cambios de herramienta y el giro del divisor. */
export function cicloCulata(fases, n, hecho, total) {
  const { nombre } = fases[n - 1];
  const cambios = (lista) => lista.reduce((k, f) => k + (f.nombre === "cambios" ? Math.round(f.s / CADA_CAMBIO_S) : 0), 0);
  const util = (k) => (k % 2 ? "fresa" : "mandrinado");
  let montada = cambios(fases.slice(0, n - 1));
  let [altura, cambio] = [1, 1],
    entra = util(montada);
  if (nombre === "cambios") {
    const k = Math.min(Math.round(total / CADA_CAMBIO_S) - 1, Math.floor(hecho / CADA_CAMBIO_S));
    ({ altura, cambio } = cambiar(hecho - k * CADA_CAMBIO_S, false));
    montada += k;
    entra = util(montada + 1);
  }
  const corta = nombre === "mecanizado";
  const { x, z, fila } = corta || nombre === "aproximacion" ? pasada(hecho, total, PASADA.cada) : { x: 0, z: 0, fila: 0 };
  // En la aproximación la herramienta baja sin tocar.
  const xyz = [PASADA.x * x, PASADA.y * fila, -PASADA.vacio * (1 - z * (corta ? 1 : 0.7))];
  const gira = fases.findIndex((f) => f.nombre === "indexado_A") + 1;
  const vuelve = fases.findIndex((f, j) => j >= gira && f.nombre === "aproximacion") + 1;
  const indexado = !gira || n < gira || n > vuelve ? 0 : n === gira ? suave((hecho - 1) / 4) : n === vuelve ? 1 - suave(hecho / 4) : 1;
  return { pose: { xyz }, altura, regreso: 0, herramienta: { sale: util(montada), entra, cambio }, indexado };
}
