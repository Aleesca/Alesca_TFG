import type { BufferGeometry } from "three";
import { caja } from "./esquemas.mjs";
// Rótulos de los recintos, con letras de palo. Cada trazo es una lista de puntos [x, y] en una rejilla de 4 × 6.
const TRAZOS: Record<string, string> = {
  A: "00 05 16 36 45 40|03 43", B: "00 06 36 45 44 33 03|33 42 41 30 00", C: "45 36 16 05 01 10 30 41", D: "00 06 26 44 42 20 00",
  E: "46 06 00 40|03 33", F: "46 06 00|03 33", G: "45 36 16 05 01 10 30 41 43 23", H: "00 06|40 46|03 43", I: "20 26",
  J: "46 41 30 10 01", K: "00 06|46 03 40", L: "06 00 40", M: "00 06 23 46 40", N: "00 06 40 46", Ñ: "00 05 40 45|07 17 37 47",
  O: "10 01 05 16 36 45 41 30 10", P: "00 06 36 45 44 33 03", Q: "10 01 05 16 36 45 41 30 10|22 40", R: "00 06 36 45 44 33 03|23 40",
  S: "45 36 16 05 04 13 33 42 41 30 10 01", T: "06 46|26 20", U: "06 01 10 30 41 46", Ü: "06 01 10 30 41 46|07 17|37 47", V: "06 20 46", W: "06 10 23 30 46",
  X: "00 46|06 40", Y: "06 23 46|23 20", Z: "06 46 00 40",
  0: "10 01 05 16 36 45 41 30 10|01 45", 1: "05 26 20|00 40", 2: "05 16 36 45 44 00 40", 3: "06 46 23 33 42 41 30 10 01", 4: "30 36 02 42",
  5: "46 06 04 34 43 41 30 00", 6: "36 16 04 01 10 30 41 42 33 03", 7: "06 46 10", 8: "13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33",
  9: "10 30 42 45 36 16 05 04 13 43", "-": "13 33", "+": "13 33|24 22", ".": "20 21", ",": "20 10", "/": "00 46", "·": "23 24", "°": "15 16 26 25 15",
};
const ACENTOS: Record<string, string> = { Á: "A", É: "E", Í: "I", Ó: "O", Ú: "U" };
const AVANCE = 5.6;

/**
 * Texto de `alto` mm sobre una pared, centrado en `centro`. `mira` es hacia dónde da la cara: "S", "N", "E" u "O", o
 * "suelo" si se lee desde el sur tumbado en el pavimento.
 */
export function rotulo(texto: string, [x, y, z]: number[], alto: number, color: number, mira: "S" | "N" | "E" | "O" | "suelo" = "S"): BufferGeometry[] {
  const k = alto / 6,
    grueso = 0.75 * k;
  const formas = [...texto.toUpperCase()].flatMap((letra, i) => {
    const base = ACENTOS[letra] ?? letra;
    const trazos = [...(TRAZOS[base]?.split("|") ?? []), ...(letra in ACENTOS ? ["27 38"] : [])];
    return trazos.flatMap((trazo) => {
      const puntos = trazo.split(" ").map(([u, v]) => [Number(u) + i * AVANCE - (texto.length * AVANCE - 1.6) / 2, Number(v) - 3]);
      return puntos.slice(1).map((b, j) => {
        const a = puntos[j];
        const largo = Math.hypot(b[0] - a[0], b[1] - a[1]) * k + grueso;
        return caja([-largo / 2, -grueso / 2, 0], [largo / 2, grueso / 2, 3], color)
          .rotateZ(Math.atan2(b[1] - a[1], b[0] - a[0]))
          .translate(((a[0] + b[0]) / 2) * k, ((a[1] + b[1]) / 2) * k, 0);
      });
    });
  });
  const giro = { S: 0, E: Math.PI / 2, N: Math.PI, O: -Math.PI / 2, suelo: 0 }[mira];
  return formas.map((g) => (mira === "suelo" ? g : g.rotateX(Math.PI / 2).rotateZ(giro)).translate(x, y, z));
}
