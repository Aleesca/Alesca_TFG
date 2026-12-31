import type { Familia, Milimetros, Modelo, Segundos } from "./datos.mjs";
import type { Avance } from "./turno.mjs";
type Caja = [Milimetros[], Milimetros[]];
export interface Rasgo {
  centro: Milimetros[]; eje: number[]; radio: Milimetros; largo: Milimetros; plano: boolean;
  triangulos: number; desde: number; caja: Caja;
}
export interface Solido {
  centro: Milimetros[]; paso: Milimetros; triangulos: number; base: number; vertices: Int16Array;
  broca?: { punta: number; recorrido: number };
  entrada: number; preforma: Int16Array;
  /** Triángulos de la forja con los puntos de centrado de OP-15 y sus vértices. */
  centrada?: number; conPuntos?: Int16Array;
  grupos: { ops: string[]; rasgos: Rasgo[] }[]; libre_mm: Milimetros; caja: Caja;
}
export interface Planta extends Modelo { piezas: Record<Familia, Solido> }
export interface Util { fresa?: number; nombre?: string; giro?: number; radio?: number; calor?: boolean; canal?: boolean }
export interface Estado {
  op: string; k: number; g: number; retirada: number; rasgo: Rasgo;
  eje?: number[]; A?: number; p?: Milimetros[]; x?: Milimetros;
}
export interface Proceso {
  solido: Solido; op: string; a: Estado | null; b: Estado | null; u: number; A?: number;
  i: number; hasta: number; g: number; giro: number; vueltas_util: number; corta: boolean;
}
type Retorno = string | false | undefined;
type Cache<K, V> = WeakMap<Solido, Map<K, V>>;
type Tramo = { fijo?: Segundos; s?: Segundos } & (
  { k: number; hasta: number } | { a: Estado | null; b: Estado | null }
);
// Movimiento del útil y de la pieza en las operaciones cuyas superficies salen del CAD, sin gráficos. «Pieza» y las
// máquinas de la planta leen de aquí el mismo instante. Cotas en mm y ángulos en grados, en los ejes del STEP.
import { girado, suave } from "./ejes.mjs";
import { ENTRADA_S, INDUCCION } from "./tareas.mjs";

// Diámetros de herramienta de docs/rutas-fabricacion.md. `giro` son las vueltas por segundo que da la pieza en la
// vista. `radio` es el del útil que toca la pieza girando: el de la corona de la Komatsu, que corta por dentro, es el de
// su CAD, y el de la muela está reducido para dejar ver la superficie. Sin radio, corta una plaquita.
export const UTILES: Record<string, Util> = {
  "CUL-01.1": { fresa: 25, nombre: "Fresa Ø25" },
  "CUL-01.2": { fresa: 125, nombre: "Plato Ø125" },
  "CUL-01.3": { fresa: 63, nombre: "Plato Ø63" },
  "CUL-01.4": { fresa: 5, nombre: "Fresa esférica Ø5", canal: true },
  "CUL-01.5G": { fresa: 6, nombre: "Broca plana Ø6" },
  "CUL-01.5C": { fresa: 20, nombre: "Fresa Ø20" },
  "OP-20": { giro: 1.2 },
  "OP-30": { giro: 1.2, radio: -165 },
  "OP-40": { giro: 0.15, radio: -165 },
  "OP-50": { giro: 1.2, radio: -165 },
  "OP-60": { fresa: 5 },
  "OP-70": { calor: true },
  "OP-90": { giro: 0.5, radio: 75 },
  "OP-100": { giro: 1.2 },
  "OP-110": { fresa: 10 },
  "OP-130": { giro: 0.8 },
};
export const CORTE = /^(mecanizado|proceso_de_estacion)$/;

// Movimientos en vacío, ilustrativos. La velocidad es la media, con arranque y parada.
const RAPIDO_MM_S = 400,
  INDEXA_GRADOS_S = 60,
  VACIO_MM = 5;
// El útil se aparta hasta 300 mm del eje A antes de indexar: lo que falta desde la cara, a 145 mm.
const APARTA_MM = 155;
// Un apoyo mide como mucho 70,5 mm entre contraplatos y una muñequilla 41 mm. Dentro de ellos el útil no se retira. Las
// dos muñequillas centrales están en fase y a 73 mm, con contrapesos entre medias.
const MISMO_APOYO_MM = 75,
  MISMA_MUNEQUILLA_MM = 45;
const SOLAPE = 0.7;
const VUELTAS_INTERPOLADAS = 3;
const VUELTAS_UTIL_S = 1.5;

const grados = (a: number) => (a * 180) / Math.PI;
/** Giro sobre X que pone un eje de herramienta hacia +Z, entre -135 y 225 grados. */
const indexado = ([, y, z]: number[]) => ((grados(Math.atan2(y, z)) + 495) % 360) - 135;

// Pasadas paralelas a X sobre una cara plana, de ida y vuelta.
function filas({ caja: [min, max], eje }: Rasgo, diametro: Milimetros) {
  const w = Math.abs(eje[2]) > 0.5 ? 1 : 2;
  const n = Math.ceil((max[w] - min[w]) / (SOLAPE * diametro));
  return { w, n, x: [max[0], min[0]], desde: min[w], paso: (max[w] - min[w]) / n };
}

/** Sólidos de cada familia: vértices y superficies trabajadas, en el orden en que las recorre la herramienta. */
export function piezas(datos: Uint8Array) {
  const salto = datos.indexOf(10);
  const modelos: Planta["piezas"] = JSON.parse(new TextDecoder().decode(datos.subarray(0, salto)));
  let byte = salto + 1;
  for (const m of Object.values(modelos)) {
    const fin = byte + m.triangulos * 18;
    const v = (m.vertices = new Int16Array(datos.slice(byte, fin).buffer));
    byte = fin + m.entrada * 18;
    if (!m.entrada || byte > datos.length) throw Error("Regenera piezas.bin.gz con las preformas de recepción");
    m.preforma = new Int16Array(datos.slice(fin, byte).buffer);
    if (m.centrada) {
      m.conPuntos = new Int16Array(datos.slice(byte, byte + m.centrada * 18).buffer);
      byte += m.centrada * 18;
    }
    let i = 9 * m.base;
    const cota = (j: number) => v[j] * m.paso + m.centro[j % 3];
    m.libre_mm = 0;
    for (let j = 2; j < i; j += 3) m.libre_mm = Math.max(m.libre_mm, Math.abs(cota(j)));
    m.caja = [Array(3).fill(Infinity), Array(3).fill(-Infinity)];
    for (const { ops, rasgos } of m.grupos) {
      const desde = i;
      for (const r of rasgos) {
        r.desde = i;
        i += 9 * r.triangulos;
        r.caja = [Array(3).fill(Infinity), Array(3).fill(-Infinity)];
        for (let j = r.desde; j < i; j++)
          for (const c of [r.caja, m.caja]) {
            c[0][j % 3] = Math.min(c[0][j % 3], cota(j));
            c[1][j % 3] = Math.max(c[1][j % 3], cota(j));
          }
      }
      const { fresa } = UTILES[ops[0]] ?? {};
      if (!fresa) continue;
      // Seguido, todo lo que se trabaja con el mismo indexado. El último deja la culata junto a la puerta para medirla.
      const vuelta = (r: Rasgo) => Math.round(indexado(r.eje) + 360) % 360;
      rasgos.sort((a, b) => vuelta(b) - vuelta(a));
      const nuevos = new Int16Array(i - desde);
      let k = 0;
      for (const r of rasgos) {
        const lista = Array.from({ length: r.triangulos }, (_, n) => r.desde + 9 * n);
        const f = r.plano && filas(r, fresa);
        if (f && f.n > 1) {
          // La superficie se colorea por donde ya ha pasado la herramienta.
          const medio = (j: number, eje: number) => (cota(j + eje) + cota(j + 3 + eje) + cota(j + 6 + eje)) / 3;
          const orden = new Map(lista.map((j) => {
            const fila = Math.min(f.n - 1, Math.floor((medio(j, f.w) - f.desde) / f.paso));
            const u = (f.x[0] - medio(j, 0)) / (f.x[0] - f.x[1]);
            return [j, fila + (fila % 2 ? 1 - u : u)];
          }));
          lista.sort((a, b) => orden.get(a)! - orden.get(b)!);
        }
        r.desde = desde + k;
        for (const j of lista) {
          nuevos.set(v.subarray(j, j + 9), k);
          k += 9;
        }
      }
      v.set(nuevos, desde);
    }
  }
  return modelos;
}

// Punta de la herramienta en la parte `g` de un rasgo.
function punta(rasgo: Rasgo, g: number, { fresa, canal }: Util) {
  if (!fresa) throw Error("Falta el diámetro de fresa");
  const { centro, eje, radio, largo, plano, caja } = rasgo;
  if (plano) {
    const { w, n, x, desde, paso } = filas(rasgo, fresa);
    const fila = Math.min(n - 1, Math.floor(g * n)),
      u = g * n - fila;
    const p = [...centro];
    p[0] = x[0] + (x[1] - x[0]) * (fila % 2 ? 1 - u : u);
    p[w] = desde + (fila + 0.5) * paso;
    // Entre dos pasadas, el paso lateral va con el final de la primera y el principio de la segunda.
    const pasa = Math.min(0.1, u, 1 - u) / 0.1;
    if (u < 0.1 && fila) p[w] -= (paso / 2) * (1 - pasa);
    if (u > 0.9 && fila < n - 1) p[w] += (paso / 2) * (1 - pasa);
    return p;
  }
  if (canal) {
    // Media caña a lo largo de X, de radio igual a su fondo. La bola la recorre en arcos que avanzan por X.
    const bola = fresa / 2,
      arco = Math.PI * (0.5 - 0.5 * Math.cos(2 * Math.PI * VUELTAS_INTERPOLADAS * g));
    return [
      caja[1][0] - bola - (caja[1][0] - caja[0][0] - fresa) * g,
      centro[1] + (largo - bola) * Math.cos(arco),
      caja[1][2] - (largo - bola) * Math.sin(arco) - bola,
    ];
  }
  const p = centro.map((v, i) => v + eje[i] * largo * (0.5 - g));
  // Un hueco mayor que la herramienta se abre interpolando en hélice.
  const vuelo = radio - fresa / 2;
  if (vuelo < 0.5) return p;
  const a = 2 * Math.PI * VUELTAS_INTERPOLADAS * g,
    [, y, z] = eje;
  return [p[0] + vuelo * Math.cos(a), p[1] + vuelo * Math.sin(a) * z, p[2] - vuelo * Math.sin(a) * y];
}

// Lo que hay que retirar la herramienta por su eje para salir de la pieza.
const salida = ([min, max]: Caja, p: number[], eje: number[]) =>
  Math.max(0, Math.min(...eje.flatMap((e, i) => (Math.abs(e) > 1e-3 ? [((e > 0 ? max : min)[i] - p[i]) / e] : []))));

const memoria = <K, V>(mapas: Cache<K, V>, solido: Solido, clave: K, calcular: () => V) => {
  if (!mapas.has(solido)) mapas.set(solido, new Map());
  const mapa = mapas.get(solido)!;
  if (!mapa.has(clave)) mapa.set(clave, calcular());
  return mapa.get(clave)!;
};
const listas: Cache<string, Rasgo[]> = new WeakMap();
/** Superficies de la operación en el orden en que se trabajan. */
export const rasgosDe = (solido: Solido, op: string) =>
  memoria(listas, solido, op, () => {
    const suyos = solido.grupos.flatMap((g) => (g.ops.includes(op) ? g.rasgos : []));
    // La célula templa las muñequillas en su primera estación y los apoyos en la segunda.
    return UTILES[op]?.calor ? suyos.toSorted((a, b) => Number(enApoyo(a)) - Number(enApoyo(b))) : suyos;
  });
const enApoyo = ({ centro }: Rasgo) => Math.abs(centro[2]) < 1;

// El útil sobre el rasgo `k` con la parte `g` hecha. Con `retirada` 1 está fuera de la pieza.
function estado(solido: Solido, op: string, k: number, g: number, retirada: number): Estado {
  const cfg = UTILES[op],
    rasgo = rasgosDe(solido, op)[k],
    { centro, eje, largo } = rasgo;
  const base = { op, k, g, retirada, rasgo };
  if (!cfg.fresa) return { ...base, x: centro[0] + largo * (0.5 - g) };
  const p = punta(rasgo, g, cfg);
  if (op === "OP-110") {
    const extra = (solido.broca!.recorrido - largo) * g;
    for (let j = 0; j < 3; j++) p[j] -= extra * eje[j];
  }
  const fuera = retirada * (salida(solido.caja, p, eje) + VACIO_MM);
  return { ...base, eje, A: indexado(eje), p: p.map((v, i) => v + eje[i] * fuera) };
}

const mismoApoyo = (r: Rasgo, { centro: [x2, , z2] }: Rasgo) =>
  Math.abs(r.centro[0] - x2) < (enApoyo(r) ? MISMO_APOYO_MM : MISMA_MUNEQUILLA_MM) && Math.abs(r.centro[2] - z2) < 1;

const huecos: Cache<Rasgo, number[]> = new WeakMap();
/** Cota X del centro de un útil de cierto ancho, que no cabe más allá de los hombros del apoyo que trabaja. */
export function encajar(solido: Solido, { x: centro, rasgo }: Estado, ancho = 0) {
  const x = centro!;
  if (!ancho) return x;
  const [min, max] = memoria(huecos, solido, rasgo, () => {
    // El hueco llega hasta los acuerdos, 1,5 mm mayores que el apoyo. Lo que tiene más radio queda fuera.
    const suyos = solido.grupos.flatMap((g) => g.rasgos).filter((r) => mismoApoyo(rasgo, r) && r.radio < rasgo.radio + 1.8);
    return [Math.min(...suyos.map((r) => r.caja[0][0])), Math.max(...suyos.map((r) => r.caja[1][0]))];
  });
  return max - min < ancho ? (min + max) / 2 : Math.max(min + ancho / 2, Math.min(max - ancho / 2, x));
}

const programas: Cache<string, (Tramo & { inicio: number; dura: number })[]> = new WeakMap();
// Tramos de la operación durante su fase de corte. `vuelve` es la operación cuyo comienzo espera la máquina al acabar.
// Es falso si espera donde acaba y no está definido si la máquina vuelve a su reposo.
const programa = (solido: Solido, op: string, total: Segundos, vuelve: Retorno) =>
  memoria(programas, solido, [op, total.toFixed(3), vuelve].join(), () => {
    const cfg = UTILES[op],
      rasgos = rasgosDe(solido, op),
      n = rasgos.length,
      en = (k: number, g: number, retirada: number) => estado(solido, op, k, g, retirada);
    const tramos: Tramo[] = [];
    const espera = (a: Estado | null, b: Estado | null, fijo: Segundos) => tramos.push({ a, b, fijo });
    function vacio(a: Estado, b: Estado) {
      const mm = cfg.fresa
        ? Math.hypot(...a.p!.map((v, i) => v - b.p![i]))
        : Math.abs(a.x! - b.x!) + Math.abs(a.retirada - b.retirada) * (solido.libre_mm - a.rasgo.radio);
      tramos.push({ a, b, s: 0.1 + Math.max(mm / RAPIDO_MM_S, Math.abs((b.A ?? 0) - (a.A ?? 0)) / INDEXA_GRADOS_S) });
    }
    const corta = (k: number, hasta = k + 1) => tramos.push({ k, hasta });
    if (cfg.calor) {
      // Cada estación calienta a la vez todo lo suyo.
      const segunda = rasgos.findIndex(enApoyo);
      espera(en(0, 0, 0), en(0, 0, 0), INDUCCION.antes_s);
      corta(0, segunda);
      espera(en(segunda, 0, 0), en(segunda, 0, 0), INDUCCION.entre_s);
      corta(segunda, n);
      espera(en(n - 1, 1, 0), en(n - 1, 1, 0), INDUCCION.despues_s);
    } else if (n) {
      // El cigüeñal parte de la máquina en reposo y vuelve a ella. La culata ya llega colocada.
      if (vuelve === undefined) espera(null, en(0, 0, 1), ENTRADA_S);
      vacio(en(0, 0, 1), en(0, 0, 0));
      for (let k = 0; k < n; k++) {
        corta(k);
        if (k < n - 1 && cfg.giro && mismoApoyo(rasgos[k], rasgos[k + 1])) {
          vacio(en(k, 1, 0), en(k + 1, 0, 0));
          continue;
        }
        vacio(en(k, 1, 0), en(k, 1, 1));
        if (k === n - 1) break;
        vacio(en(k, 1, 1), en(k + 1, 0, 1));
        vacio(en(k + 1, 0, 1), en(k + 1, 0, 0));
      }
      if (vuelve === undefined) espera(en(n - 1, 1, 1), null, ENTRADA_S);
      if (vuelve) vacio(en(n - 1, 1, 1), estado(solido, vuelve, 0, 0, 1));
    }
    // Lo que no es vacío se reparte por igual entre los cortes.
    const suma = (k: "fijo" | "s") => tramos.reduce((t, x) => t + (x[k] ?? 0), 0);
    const queda = total - suma("fijo"),
      escala = Math.min(1, (0.7 * queda) / (suma("s") || 1)),
      corte = (queda - suma("s") * escala) / tramos.filter((x) => "hasta" in x).length;
    let t = 0;
    return tramos.map((x) => {
      const inicio = t;
      const dura = "hasta" in x ? corte : (x.fijo ?? x.s! * escala);
      t += dura;
      return { ...x, inicio, dura };
    });
  });

const quieto = (e: Estado | null) => ({ a: e, b: e, u: 0, A: e?.A });
// Estado del programa a los `hecho` segundos de su fase. Van hechos `i` rasgos y, del corte en curso, la parte `g`.
function enPrograma(solido: Solido, op: string, hecho: Segundos, total: Segundos, vuelve: Retorno) {
  const x = programa(solido, op, total, vuelve).findLast((y) => y.inicio <= hecho);
  if (!x) return { ...quieto(null), i: 0, hasta: 0, g: 0 };
  const u = x.dura ? Math.min(1, (hecho - x.inicio) / x.dura) : 1;
  if ("hasta" in x) return { ...quieto(estado(solido, op, x.k, u, 0)), corta: hecho < total, i: x.k, hasta: x.hasta, g: u };
  const { a, b } = x,
    v = suave(u),
    de = (a ?? b)!,
    i = de.g === 1 ? de.k + 1 : de.k;
  return { a, b, u: v, A: de.A === undefined ? undefined : de.A + ((b ?? a)!.A! - de.A) * v, i, hasta: i, g: 0 };
}

/**
 * Lo que hacen el útil y la pieza en un instante de la fase: el tramo entre los estados `a` y `b`, el indexado `A`, las
 * vueltas de la pieza y del útil y la superficie en curso. Un estado nulo es la máquina en reposo. Es nulo si la
 * operación no tiene superficies ni giro.
 */
export function procesoEn({ piezas: solidos, ruta }: Planta, { e, hecho, total }: Avance): Proceso | null {
  const { familia, fases } = ruta[e.operacion],
    solido = solidos[familia],
    subs = e.operacion.split("+");
  if (!UTILES[subs[0]]) return null;
  const cortes = fases.flatMap((f, k) => (CORTE.test(f.nombre) ? [k] : []));
  const j = e.fase - 1,
    previas = cortes.filter((c) => c < j).length;
  const culata = familia === "CUL";
  const hechos = previas === cortes.length ? rasgosDe(solido, subs.at(-1)!).length : 0;
  const comun = { solido, giro: 0, vueltas_util: 0, corta: false, i: hechos, hasta: hechos, g: 0 };
  // La culata queda como se cargó al acabar el último corte del amarre.
  const enCorte = (k: number, hecho_: Segundos, total_: Segundos) =>
    enPrograma(solido, subs[k], hecho_, total_, culata ? k === subs.length - 1 && subs[0] : undefined);
  if (cortes[previas] === j) {
    const op = subs[previas],
      // La culata ya llega colocada y se corta desde el principio de la fase.
      entrada = culata ? 0 : ENTRADA_S,
      dura = total - 2 * entrada;
    // Gira lo que queda entre la entrada y la salida, y un número entero de vueltas la deja como la amarró el pórtico.
    const vueltas = (por_s: number) =>
      dura > 0 ? Math.round(por_s * dura) * girado(Math.max(0, Math.min(dura, hecho - entrada)), dura) : 0;
    return {
      ...comun,
      op,
      ...enCorte(previas, hecho, total),
      giro: vueltas(UTILES[op].giro ?? 0),
      vueltas_util: vueltas(VUELTAS_UTIL_S),
    };
  }
  const op = subs[Math.min(previas, subs.length - 1)];
  if (!culata) return { ...comun, op, ...quieto(null) };
  const empieza = estado(solido, subs[previas % subs.length], 0, 0, 1);
  if (!previas || previas === subs.length) return { ...comun, op, ...quieto(empieza) };
  // Entre dos cortes, el útil espera donde acabó y viaja en la aproximación o, si la hay, en el indexado.
  const { s } = fases[cortes[previas - 1]];
  const { b: acaba } = enCorte(previas - 1, s, s);
  const viaje = fases.findLastIndex((f, k) => k < cortes[previas] && /^(aproximacion|indexado_A)$/.test(f.nombre));
  if (j !== viaje) return { ...comun, op, ...quieto(j < viaje ? acaba : empieza) };
  const u = suave((hecho - 1) / 4);
  return { ...comun, op, a: acaba, b: empieza, u, A: acaba!.A! + (empieza.A! - acaba!.A!) * u };
}

/** Triángulos ya trabajados de la superficie `k` de la operación. Lo que se templa a la vez se calienta entero. */
export const trabajados = ({ triangulos }: Rasgo, k: number, { op, i, hasta, g }: Proceso) =>
  k < i ? triangulos : k < hasta ? (UTILES[op].calor ? triangulos : Math.round(triangulos * g)) : 0;

/** Lo que se aparta de más el útil a mitad de un giro de la pieza, para no tocarla. */
export const aparta = (giro: number, u: number) => Math.min(APARTA_MM, 3 * Math.abs(giro)) * Math.sin(Math.PI * u);

/** Punto entre los dos estados del proceso. `poseDe` coloca la pieza con un indexado y el útil baja por Z. */
export function apuntar({ a, b, u }: Proceso, poseDe: (e: Estado) => number[]) {
  const [de, hasta] = [a ?? b, b ?? a].map((e) => ({ A: e!.A!, p: poseDe(e!) }));
  const p = de.p.map((v, i) => v + (hasta.p[i] - v) * u);
  p[2] += aparta(hasta.A - de.A, u);
  return p;
}

/**
 * Distancia del eje de giro de la pieza al centro del útil, hacia él. El centro del rasgo está a `hacia` y `traves` del
 * eje, así que en una muñequilla el útil sigue su órbita. `radio` es el del útil, negativo si corta por dentro.
 */
export function separacion({ rasgo, retirada }: Estado, radio: number, hacia: number, traves: number, libre_mm: Milimetros) {
  const toca = hacia + (radio < 0 ? -1 : 1) * Math.sqrt((radio + rasgo.radio) ** 2 - traves ** 2);
  return toca + (libre_mm + VACIO_MM + radio - toca) * retirada;
}
