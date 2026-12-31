import type { Milimetros, Segundos } from "./datos.mjs";
import type { Agarre, Mano, Postura } from "./personas.mjs";
/** Manos y mirada respecto al cuerpo: izquierda, frente y altura en mm. */
export interface Gesto { manos: number[][]; mira: number[]; agarre: [Mano, Mano]; inclina?: number; util?: [nombre: string, mano: number] }
export interface Pose extends Postura { agarre: Agarre[] }
// Gestos de las salas de apoyo. Son una propuesta, sin cronometrar: el motor solo da la duración de los ensayos.
import { giroCorto } from "./andar.mjs";
import { AGARRES, delCuerpo, entreAgarres, pasoCorto, pasos, pisar, suelta } from "./personas.mjs";

const onda = (t: Segundos, periodo_s: Segundos, fase = 0) => Math.sin(((t / periodo_s + fase) * 2 * Math.PI));
export const suave = (u: number) => {
  const v = Math.min(1, Math.max(0, u));
  return v * v * (3 - 2 * v);
};
/** Recorre unos puntos: va a cada uno en la mitad de su tiempo y se queda en él la otra mitad. */
function turnos(t: Segundos, dura_s: Segundos, puntos: number[][]) {
  const x = Math.max(0, t / dura_s),
    k = Math.floor(x),
    de = (i: number) => puntos[((i % puntos.length) + puntos.length) % puntos.length];
  return pasoCorto(de(k - 1), de(k), suave((x - k) * 2));
}

/** Lo que hacen las manos a los `t` segundos de empezar, con el trabajo a la altura `h`. */
export const GESTOS: Record<string, (t: Segundos, h: Milimetros) => Gesto> = {
  teclea: (t, h) => ({
    manos: [1, -1].map((l) => [l * 105 + 22 * onda(t, 3.1, l), 400, h + 48 + 9 * Math.max(0, onda(t, 0.42, l * 0.27))]),
    mira: [0, 700, h + 330], agarre: ["teclea", "teclea"],
  }),
  palanca_cmm: (t, h) => ({
    manos: [[150 + 14 * onda(t, 4.3), 400 + 12 * onda(t, 5.9), h + 60], [-150, 400, h + 48 + 8 * Math.max(0, onda(t, 0.5))]],
    mira: turnos(t, 7, [[0, 700, h + 330], [-1400, 700, h + 300]]), agarre: ["empuna", "teclea"],
  }),
  escribe: (t, h) => ({
    manos: [[190, 360, h + 25], [-90 + 45 * onda(t, 5.3), 390 + 12 * onda(t, 0.7), h + 45]], mira: [-40, 430, h], agarre: ["apoya", "pinza"], inclina: 8,
  }),
  tableta: (t) => ({
    manos: [[85, 330, 1120], [-20 + 35 * onda(t, 3.7), 345 + 25 * onda(t, 2.3), 1165 + 12 * Math.max(0, onda(t, 1.1))]], mira: [40, 420, 1120], agarre: ["sostiene", "pulsa"], util: ["Tableta", 0],
  }),
  monta: (t, h) => ({
    manos: [[95, 400, h + 130], [-85 + 45 * onda(t, 1.9), 410 + 40 * onda(t, 1.9, 0.25), h + 150]], mira: [0, 420, h + 90], agarre: ["empuna", "guia"], inclina: 6, util: ["Llave fija", 1],
  }),
  // Coge de los estantes y mira lo que lleva la pieza o la gaveta.
  coge: (t) => ({
    manos: [[130, 330, 1120], turnos(t, 3.2, [[-120, 560, 1480], [-70, 330, 1130], [-190, 560, 1120], [-70, 330, 1130], [-60, 560, 800], [-70, 330, 1130]])],
    mira: turnos(t, 3.2, [[-120, 600, 1480], [0, 350, 1120], [-190, 600, 1120], [0, 350, 1120], [-60, 600, 800], [0, 350, 1120]]), agarre: ["sostiene", "pinza"],
  }),
  mide: (t, h) => ({
    manos: [[180, 420, h + 35], [-50, 440, h + 220 + 90 * onda(t, 9)]], mira: [-50, 520, h + 220], agarre: ["apoya", "reloj"], inclina: 6,
  }),
  taladra: (t, h) => ({
    manos: [[130, 400, h - 20], [-230, 330 + 60 * onda(t, 6), h + 520 - 110 * (0.5 - 0.5 * Math.cos((t * Math.PI) / 3))]], mira: [0, 420, h], agarre: ["apoya", "empuna"], inclina: 5,
  }),
  esmerila: (t) => ({
    manos: [1, -1].map((l) => [-185 + l * 75 + 25 * onda(t, 2.6), 395, 1000]), mira: [-185, 480, 1010], agarre: ["pinza", "pinza"], inclina: 8,
  }),
  prensa: (t) => ({ manos: [[120, 480, 960], [-420, 470, 1180 + 90 * onda(t, 2.4)]], mira: [0, 620, 1000], agarre: ["apoya", "empuna"], inclina: 5 }),
  microscopio: (t, h) => ({
    manos: [[150, 420 + 5 * onda(t, 3), h + 115], [-150, 420 + 5 * onda(t, 2.1), h + 115]], mira: [0, 480, h + 300], agarre: ["pinza", "pinza"], inclina: 16,
  }),
  pule: (t, h) => ({
    manos: [[190, 380, h + 60], [-15 + 55 * onda(t, 2.7), 540 + 35 * onda(t, 2.7, 0.25), h + 395]], mira: [-15, 560, h + 350], agarre: ["apoya", "pinza"], inclina: 8,
  }),
  manipula: (t, h) => ({
    manos: [1, -1].map((l) => [l * 95 + 25 * onda(t, 4.1, l * 0.2), 440 + 30 * onda(t, 3.3, l * 0.3), h + 110 + 25 * onda(t, 5.2, l)]), mira: [0, 480, h + 90], agarre: ["pinza", "pinza"], inclina: 5,
  }),
  enjuaga: (t) => ({
    manos: [[230, 420, 1165], [-150 + 150 * onda(t, 5), 420 + 40 * onda(t, 3.4), 1290]], mira: [-150, 600, 1130], agarre: ["pinza", "dispara"], inclina: 6,
  }),
  // Portamembranas de la cabina, bajo la cubeta.
  filtra: (t) => ({
    manos: [[-170 + 20 * onda(t, 6), 300, 740], [-290 + 20 * onda(t, 4), 300, 720]], mira: [-230, 380, 620], agarre: ["pinza", "guia"], inclina: 14,
  }),
  estufa: (t, h) => ({ manos: [[170, 330, h + 160], [-90, 470 + 60 * onda(t, 7), h + 330]], mira: [0, 600, h + 350], agarre: ["sostiene", "agarra"] }),
  // Toma una gota con la varilla, la mira a contraluz y apunta el resultado.
  muestra: (t) => {
    const u = t % 26;
    if (u > 17) return GESTOS.tableta(t, 0);
    const v = suave((u - 7) / 2) * (1 - suave((u - 15) / 2));
    return { manos: [pasoCorto([120, 480, 960], [110, 330, 1300], v), pasoCorto([-90, 500, 960], [-35, 230, 1545], v)], mira: pasoCorto([-60, 520, 930], [-30, 1200, 1640], v), agarre: ["pinza", "guia"], util: ["Refractómetro", 1] };
  },
  bomba: (t) => ({
    manos: [[190, 520, 560], turnos(t, 4, [[-130, 560, 520], [-60, 600, 640], [-220, 540, 430]])], mira: [0, 640, 480], agarre: ["apoya", "guia"], inclina: 24, util: ["Llave fija", 1],
  }),
  // Saca el carro de lodos del tambor, lo rasca y lo devuelve.
  lodo: (t) => ({ manos: [1, -1].map((l) => [l * 150, 460 + 45 * onda(t, 5, l * 0.25), 660]), mira: [0, 560, 480], agarre: ["agarra", "agarra"], inclina: 18 }),
  repara: (t) => {
    const p = turnos(t, 11, [[0, 520, 1150], [70, 500, 880], [-90, 540, 1350], [40, 480, 680]]);
    return { manos: [[p[0] + 130, p[1] + 10, p[2] - 40], [p[0] - 70 + 40 * onda(t, 1.7), p[1], p[2] + 35 * onda(t, 1.7, 0.25)]], mira: [p[0], p[1] + 130, p[2]], agarre: ["apoya", "guia"], inclina: 8, util: ["Llave fija", 1] };
  },
  consigna: () => ({ manos: [[110, 430, 1390], [-60, 440, 1430]], mira: [0, 560, 1420], agarre: ["pinza", "pinza"] }),
  senala: (t) => ({ manos: [[235, 20, 850], turnos(t, 5, [[-60, 470, 1500], [-280, 440, 1600], [150, 470, 1350]])], mira: turnos(t, 5, [[-60, 700, 1500], [-280, 700, 1600], [150, 700, 1350]]), agarre: ["suelta", "pulsa"] }),
};

/** Postura quieta de un gesto. `k` va de 0, con los brazos caídos, a 1. Sentado, la silla se toma desde `llega`. */
export function posar(sitio: number[], g: Gesto, k: number, alto?: Milimetros, llega?: number[]): Pose {
  const aqui = llega ? pasoCorto(llega, sitio, k) : sitio;
  const manos = [1, -1].map((lado, i) => pasoCorto(suelta(aqui, lado), delCuerpo(aqui, g.manos[i]), k));
  return {
    sitio: aqui,
    pies: [1, -1].map((lado) => pasoCorto(pisar(aqui, lado), alto ? pisar([...delCuerpo(aqui, [0, 380, 0]).slice(0, 2), aqui[2]], lado) : pisar(aqui, lado), k)),
    manos,
    mira: delCuerpo(aqui, pasoCorto([0, 1200, 1450], g.mira, k)),
    inclina: (g.inclina ?? 0) * k,
    // Con la cadera casi arriba sigue de pie.
    alto: alto && k > 0.02 ? 880 + (alto - 880) * k : undefined,
    agarre: g.agarre.map((a) => entreAgarres(AGARRES.suelta, AGARRES[a], k)),
  };
}

const EN_BRAZOS = [0, 400, 1060];
/** Una muestra en brazos, con las manos en sus extremos. */
export function lleva(postura: Postura, medio: Milimetros): Pose & { pieza: number[] } {
  const { sitio } = postura;
  const pieza = delCuerpo(sitio, EN_BRAZOS);
  return { ...postura, manos: [1, -1].map((l) => delCuerpo(sitio, [l * medio, EN_BRAZOS[1], EN_BRAZOS[2] - 25])), agarre: [AGARRES.sostiene, AGARRES.sostiene], pieza: [...pieza, sitio[2]] };
}
/**
 * Pasa una muestra de `a`, delante del sitio `sa`, a `b`, delante de `sb`. `u` va de 0 a 1 y `medio` es la media anchura
 * de la pieza. Devuelve también dónde está la pieza, con su giro. `a` y `b` pueden llevar el suyo si no es el del cuerpo.
 */
export function traslado(u: number, sa: number[], a: number[], sb: number[], b: number[], medio: Milimetros): Pose & { pieza: number[] } {
  const anda = suave((u - 0.34) / 0.32);
  const sitio = pasoCorto(sa, sb, anda);
  const [ca, cb] = [sa, sb].map((s) => delCuerpo(s, EN_BRAZOS));
  const [sube, baja] = [suave((u - 0.16) / 0.18), suave((u - 0.66) / 0.18)];
  const p = u < 0.34 ? pasoCorto(a.slice(0, 3), ca, sube) : u < 0.66 ? delCuerpo(sitio, EN_BRAZOS) : pasoCorto(cb, b.slice(0, 3), baja);
  const giro = u < 0.5 ? giroCorto(a[3] ?? sa[2], sitio[2], sube) : giroCorto(sitio[2], b[3] ?? sb[2], baja);
  const k = suave(u / 0.16) * (1 - suave((u - 0.84) / 0.16));
  const g = (sitio[2] * Math.PI) / 180;
  return {
    sitio,
    pies: pasos(sa, sb, anda),
    manos: [1, -1].map((l) => pasoCorto(suelta(sitio, l), [p[0] - l * medio * Math.cos(g), p[1] - l * medio * Math.sin(g), p[2] - 25], k)),
    mira: p,
    agarre: [1, 2].map(() => entreAgarres(AGARRES.suelta, AGARRES.sostiene, k)),
    pieza: [...p, giro],
  };
}
