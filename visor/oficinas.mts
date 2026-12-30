import type { Segundos } from "./datos.mjs";
type Acto = { manos: number[][]; mira: number[]; agarre: Mano };
// Figuras decorativas de SUP-08. No salen del motor ni cuentan como operarios. Su postura solo depende del instante.
import { AGARRES, type Mano, delCuerpo, entreAgarres, pasoCorto, pisar } from "./personas.mjs";
import { personaje } from "./personajes.mjs";

// Silla de cada figura en la escena, en metros, con el piso y hacia dónde mira. Las diez del prototipo.
const SILLAS = [
  [0, 79.3, 40.34, 180],
  [1, 57.3, 43.12, 0],
  [1, 70.5, 43.12, 0],
  [1, 61.7, 37.52, 0],
  [1, 74.9, 37.52, 0],
  [1, 66.1, 31.92, 0],
  [2, 57.3, 43.12, 0],
  [2, 70.5, 43.12, 0],
  [2, 66.1, 37.52, 0],
  [2, 61.7, 31.92, 0],
];
// Reunión en la sala de la segunda planta, dos a cada lado de la mesa.
const REUNION = [
  [1, 80.9, 35.1, 180],
  [1, 83.7, 35.1, 180],
  [1, 82.3, 38.1, 0],
  [1, 85.1, 38.1, 0],
];
const PISOS_M = [0.075, 3.71, 7.26];
const ASIENTO_MM = 560;

// Manos y mirada desde la silla: izquierda, frente y altura en mm.
const ACTOS = {
  teclea: { manos: [[170, 500, 842], [-70, 500, 842]], mira: [-150, 960, 1090], agarre: "teclea" },
  lee: { manos: [[210, 440, 835], [-280, 520, 842]], mira: [340, 960, 1100], agarre: "teclea" },
  para: { manos: [[140, 310, 655], [-140, 310, 655]], mira: [0, 1600, 1250], agarre: "apoya" },
  escucha: { manos: [[190, 470, 850], [-190, 470, 850]], agarre: "apoya" },
  habla: { manos: [[230, 420, 960], [-230, 440, 1010]], agarre: "sostiene" },
} satisfies Record<string, Partial<Acto>>;
const A_SOLAS = ["teclea", "lee", "teclea", "para"] as const;
const azar = (i: number, n: number) => Math.floor(1e4 * Math.abs(Math.sin(12.9898 * i + 78.233 * n))) % 97;

// Acto en curso y el anterior, con la parte hecha del cambio entre los dos. Cada figura lleva su ritmo.
function turno(t: Segundos, dura_s: Segundos, desfase_s: Segundos) {
  const x = (t + desfase_s) / dura_s,
    n = Math.floor(x),
    u = Math.min(1, ((x - n) * dura_s) / 1.8);
  return { n, u: u * u * (3 - 2 * u) };
}
function sentada([piso, x, z, giro]: number[], a: Acto, b: Acto, u: number, mueve: number[][]) {
  const sitio = [0, 0, giro];
  const punto = (p: number[]) => delCuerpo(sitio, p);
  const mano = (k: number) => pasoCorto(a.manos[k], b.manos[k], u).map((v, i) => v + (mueve?.[k][i] ?? 0));
  return {
    piso,
    lugar: [x, PISOS_M[piso], z],
    postura: {
      sitio,
      alto: ASIENTO_MM,
      inclina: 4,
      pies: [1, -1].map((lado) => pisar(delCuerpo(sitio, [0, 410, 0]).with(2, giro), lado)),
      manos: [0, 1].map((k) => punto(mano(k))),
      agarre: [0, 1].map(() => entreAgarres(AGARRES[a.agarre], AGARRES[b.agarre], u)),
      mira: punto(pasoCorto(a.mira, b.mira, u)),
    },
  };
}

/** Figuras de las oficinas en el instante t. Sin `detalle` conservan la postura, con las manos quietas. */
export function oficinistas(t: Segundos, detalle = true) {
  const solas = SILLAS.map((silla, i) => {
    const { n, u } = turno(t, 70 + 13 * (i % 5), 37 * i);
    const [a, b] = [n - 1, n].map((k) => A_SOLAS[azar(i, k) % A_SOLAS.length]);
    const pulsa = (k: number) => [0, 0, b === "teclea" && detalle ? 9 * u * Math.max(0, Math.sin(16 * t + 2.3 * i + 2 * k)) : 0];
    return sentada(silla, ACTOS[a], ACTOS[b], u, [pulsa(0), pulsa(1)]);
  });
  // En la reunión habla una persona y las demás la miran.
  const { n, u } = turno(t, 34, 0);
  const [antes, ahora] = [n - 1, n].map((k) => azar(5, k) % REUNION.length);
  const cara = (i: number, j: number) => {
    const [, x, z, giro] = REUNION[i],
      [, x2, z2] = REUNION[j],
      s = giro ? -1 : 1;
    return [-s * 1000 * (x2 - x), s * 1000 * (z - z2), 1180];
  };
  const reunidas = REUNION.map((silla, i) => {
    const acto = (habla: number) =>
      i === habla ? { ...ACTOS.habla, mira: cara(i, (i + 2) % 4) } : { ...ACTOS.escucha, mira: cara(i, habla) };
    const gesto = (k: number) =>
      i === ahora && detalle ? [30, 25, 45].map((mm, e) => mm * u * Math.sin(2.1 * t + 1.7 * k + e)) : [0, 0, 0];
    return sentada(silla, acto(antes), acto(ahora), u, [gesto(0), gesto(1)]);
  });
  return [...solas, ...reunidas].map((x, i) => ({ ...x, nombre: "Oficina " + (i + 1), personaje: personaje("oficina", i) }));
}
