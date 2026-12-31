import type { Metros, Milimetros, Segundos } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import type { trafico } from "./vehiculos.mjs";
export type XY = Milimetros[];
export interface Red { maquinas: number[]; nodos: Metros[][]; siguiente: number[][]; puertas: Record<string, number>; viruta: Record<string, { viajes_dia: number; camino: Metros[][] }> }
export interface Tramo { desde_s: Segundos; hasta_s: Segundos; largo: Milimetros; puntos: XY[]; acumulado: Milimetros[]; destino?: number }
// Cómo anda una persona por un camino de esquinas. Solo depende del instante. Cotas en mm del plano.
import { apoyos, delCuerpo, pasoCorto, pisar, suelta } from "./personas.mjs";
import { cuantos } from "./turno.mjs";
import { separacion } from "./vehiculos.mjs";

// Velocidad a pie del motor. Por encima del máximo no se dibuja a nadie corriendo.
export const ANDAR_MM_S = 1200,
  MAXIMO_MM_S = 2000;
const ZANCADA_MM = 700;
// Los vehículos tienen preferencia. Quien va a pie se queda a esta distancia de ellos, medida desde su eje.
const APARTADO_M = 0.35,
  MIRA_S = 0.5,
  MIRA_MM = 250,
  PAUSA_S = 0.5,
  ANTES_MM = 12000, // no se espera más lejos del cruce
  // Ningún vehículo ni su cesta sobresale tanto de su origen. Sirve para descartar los lejanos.
  ALCANCE_M = 3;
export const distancia = (a: XY, b: XY) => Math.hypot(b[0] - a[0], b[1] - a[1]);

function alSegmento([x, y]: number[], a: number[], b: number[]) {
  const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
  const u = Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(a[0] + u * dx - x, a[1] + u * dy - y);
}

/** Esquinas del camino entre dos sitios de la red, con sus extremos. */
export function esquinas({ nodos, siguiente }: Red, a: number, b: number) {
  const puntos = [nodos[a]];
  for (let n = a; n !== b; puntos.push(nodos[n])) n = siguiente[b][n];
  return puntos.map((p) => p.map((v) => v * 1000));
}

export function tramo(desde_s: Segundos, hasta_s: Segundos, puntos: XY[]) {
  const acumulado = [0];
  for (let i = 1; i < puntos.length; i++) acumulado.push(acumulado[i - 1] + distancia(puntos[i - 1], puntos[i]));
  return { desde_s, hasta_s, puntos, acumulado, largo: acumulado.at(-1)! };
}

// Punto del camino a `s` mm de su origen. El cuerpo mira hacia donde va y al llegar se vuelve hacia su sitio.
function punto({ puntos, acumulado }: Tramo, s: Milimetros) {
  const i = Math.min(puntos.length - 1, Math.max(1, cuantos(acumulado, (v) => v < s)));
  const largo = acumulado[i] - acumulado[i - 1];
  return pasoCorto(puntos[i - 1].slice(0, 2), puntos[i].slice(0, 2), largo ? (s - acumulado[i - 1]) / largo : 1);
}
export const giroCorto = (a: number, b: number, u: number) => a + (((((b - a) % 360) + 540) % 360) - 180) * u;
export function enCamino(x: Tramo, s: Milimetros) {
  const [atras, delante] = [punto(x, Math.max(0, s - 250)), punto(x, Math.min(x.largo, s + 250))];
  const rumbo = (Math.atan2(atras[0] - delante[0], delante[1] - atras[1]) * 180) / Math.PI;
  const cerca = Math.min(400, x.largo / 2) || 1;
  const giro =
    s < cerca
      ? giroCorto(x.puntos[0][2], rumbo, s / cerca)
      : giroCorto(rumbo, x.puntos.at(-1)![2], Math.max(0, 1 - (x.largo - s) / cerca));
  return [...punto(x, s), giro];
}
function partido(x: Tramo, s: Milimetros, pausa_s: Segundos) {
  const v = x.largo / (x.hasta_s - x.desde_s - pausa_s),
    i = cuantos(x.acumulado, (a) => a <= s),
    para = enCamino(x, s),
    llega_s = x.desde_s + s / v;
  return [
    { ...x, ...tramo(x.desde_s, llega_s, [...x.puntos.slice(0, i), para]) },
    { ...x, ...tramo(llega_s + pausa_s, x.hasta_s, [para, ...x.puntos.slice(i)]) },
  ];
}
/** Parte los tramos en los que hay que dejar pasar a un vehículo. `vehiculos` da los que circulan en un instante. */
export function cortesia({ misiones }: Turno, vehiculos: ReturnType<typeof trafico>) {
  // El turno ordena las misiones por inicio. Las que acaban antes pueden empezar después.
  let fin = -Infinity;
  const fines = misiones.map((m) => (fin = Math.max(fin, m.fin_s)));
  /**
   * El tramo, partido por una espera si hay que dejar pasar a un vehículo. No cambian la salida ni la llegada: lo que
   * se espera se recupera andando más deprisa. De las esperas que evitan todos los cruces se elige la más corta y,
   * a igualdad, la más cercana al cruce. Si no basta ninguna, el tramo sigue igual. Quien lleva un carro se aparta más.
   */
  return function cediendo(x: Tramo, apartado_m: Metros = APARTADO_M) {
    const { desde_s, hasta_s, largo } = x,
      dura_s = hasta_s - desde_s;
    if (largo < 1 || largo > MAXIMO_MM_S * dura_s) return [x];
    const primeroPosible = cuantos(fines, (fin) => fin <= desde_s);
    const limite = cuantos(misiones, (m) => m.inicio_s < hasta_s);
    const viajes = misiones.slice(primeroPosible, limite).filter((m) => m.fin_s > desde_s);
    const instantes = Array.from({ length: Math.ceil(dura_s / MIRA_S) + 1 }, (_, i) => Math.min(hasta_s, desde_s + i * MIRA_S));
    // Solo cuentan los instantes con algún vehículo junto al camino.
    const camino_m = x.puntos.map((p) => p.map((v): Metros => v / 1000));
    const junto = (xy: Metros[]) => camino_m.some((q, i) => i && alSegmento(xy, camino_m[i - 1], q) < ALCANCE_M + apartado_m);
    const cerca = instantes.flatMap((t) => {
      const suyos = vehiculos(viajes.filter((m) => m.inicio_s <= t && t < m.fin_s), t).filter((v) => !v.apoyada && junto(v.xy));
      return suyos.length ? [{ t, suyos }] : [];
    });
    // Primer instante en el que se arrima a un vehículo si espera `pausa_s` tras andar `para_mm`.
    const choque = (para_mm: Milimetros, pausa_s: Segundos) => {
      const v = largo / (dura_s - pausa_s);
      return cerca.find(({ t, suyos }) => {
        const libre = (t - desde_s) * v;
        const s = libre <= para_mm ? libre : Math.max(para_mm, libre - pausa_s * v);
        const p = punto(x, Math.min(largo, s)).map((c) => c / 1000);
        return suyos.some((w) => separacion(w, p) < apartado_m);
      })?.t;
    };
    const primero = choque(largo, 0);
    if (primero === undefined) return [x];
    const cruce_mm = ((primero - desde_s) * largo) / dura_s;
    for (let pausa_s = PAUSA_S; pausa_s <= dura_s - largo / MAXIMO_MM_S; pausa_s += PAUSA_S)
      for (let s = cruce_mm; s > Math.max(-MIRA_MM, cruce_mm - ANTES_MM); s -= MIRA_MM) if (choque(Math.max(0, s), pausa_s) === undefined) return partido(x, Math.max(0, s), pausa_s);
    return [x];
  }
}
/** Sitio de la planta de un punto de la máquina `m`, en mm. */
export const enPuestoMm = ({ x_m, y_m, giro_grados }: { x_m: Metros; y_m: Metros; giro_grados: number }, [x, y, giro]: number[]) =>
  [...delCuerpo([x_m * 1000, y_m * 1000, giro_grados], [-x, y, 0]).slice(0, 2), giro + giro_grados];
export function andando(x: Tramo, t: Segundos, zancada: boolean) {
  const u = Math.max(0, Math.min(1, (t - x.desde_s) / (x.hasta_s - x.desde_s)));
  const sitio = enCamino(x, u * x.largo);
  if (!zancada) return de_pie(sitio);
  const pies = apoyos(Math.max(2, Math.round(x.largo / ZANCADA_MM)), u, (f, lado) =>
    pisar(enCamino(x, f * x.largo), lado),
  );
  const g = (sitio[2] * Math.PI) / 180;
  // Cada brazo acompaña al pie contrario.
  const adelanta = pies.map((p) => (sitio[0] - p[0]) * Math.sin(g) + (p[1] - sitio[1]) * Math.cos(g));
  return {
    sitio,
    pies,
    manos: [1, -1].map((lado, i) => suelta(sitio, lado, 0.5 * adelanta[1 - i])),
    inclina: 3,
  };
}
export const de_pie = (sitio: XY) => ({
  sitio,
  pies: [1, -1].map((lado) => pisar(sitio, lado)),
  manos: [1, -1].map((lado) => suelta(sitio, lado)),
});
