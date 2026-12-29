import type { Metros } from "./datos.mjs";
type Punto = [Metros, Metros, Metros];
// Vuelo de cámara del vídeo de la planta: fracción del turno, ojo y punto de mira en metros del plano (x, y, altura).
import * as T from "three";

const PASOS: [number, Punto, Punto][] = [
  [0, [96, -95, 95], [96, 58, 0]],
  [0.12, [96, -60, 70], [96, 58, 0]],
  [0.24, [92, 0, 22], [106, 30, 0]],
  [0.36, [138, -8, 26], [128, 30, 0]],
  [0.48, [165, 46, 26], [140, 66, 0]],
  [0.6, [140, 70, 20], [110, 92, 0]],
  [0.72, [100, 76, 16], [75, 102, 0]],
  [0.84, [40, 60, 30], [70, 95, 0]],
  [1, [-10, -50, 85], [96, 60, 0]],
];

export function recorrido({ largo_m, ancho_m }: { largo_m: Metros; ancho_m: Metros }) {
  const punto = ([x, y, z]: Punto) => new T.Vector3(x - largo_m / 2, z, ancho_m / 2 - y);
  const [ojos, miras] = ([1, 2] as const).map((k) => new T.CatmullRomCurve3(PASOS.map((r) => punto(r[k])), false, "centripetal"));
  return (f: number) => {
    const k = Math.max(1, PASOS.findIndex((r) => r[0] >= f - 1e-12));
    const [a, b] = [PASOS[k - 1][0], PASOS[k][0]];
    const u = (k - 1 + (f - a) / (b - a)) / (PASOS.length - 1);
    const objetivo = miras.getPoint(u);
    return { orto: false, objetivo: objetivo.toArray(), desde: ojos.getPoint(u).sub(objetivo).toArray() };
  };
}
