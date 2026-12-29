import type { Bastidor, Cambio, Logistica, Movimiento, Segundos, Tabla } from "./datos.mjs";
interface Inventario { sitios: string[]; piezas: number[]; estados: string[] }
// Dónde está cada bastidor en un instante. El exportador guarda la apertura y los cambios de sitio, de piezas y de
// estado en su orden. Aquí se aplican desde el corte más cercano, así que retroceder da lo mismo que avanzar.
import { cuantos, exigir } from "./turno.mjs";

const CADA = 400; // cambios entre dos cortes guardados
const LLENO = 12;

/** Filas de una tabla con sus columnas en la primera. */
export const filas = ([campos, ...valores]: Tabla) =>
  valores.map((v) => Object.fromEntries(campos.map((k, i) => [k, v[i]])) as unknown as Movimiento);

/** Un lugar en movimiento no es un hueco: `CAMION/id/k`, o el medio que lleva la carga y su unidad. */
export function historia({ bastidores, apertura, cambios }: Pick<Logistica, "apertura" | "bastidores" | "cambios">) {
  const n = bastidores.length;
  exigir(apertura.length === n, "Falta la apertura de algún bastidor");
  const corte = ({ sitios, piezas, estados }: Inventario) => ({ sitios: [...sitios], piezas: [...piezas], estados: [...estados] });
  const sitios = apertura.map(([sitio]) => sitio);
  const piezas = apertura.map(([, cantidad]) => cantidad);
  const estados = apertura.map(([, , estado]) => estado);
  let i = 0,
    ahora = { sitios, piezas, estados };
  const cortes = [corte(ahora)];
  const aplicar = ([, b, sitio, cantidad, estado]: Cambio) => {
    ahora.sitios[b] = sitio;
    ahora.piezas[b] = cantidad;
    ahora.estados[b] = estado;
  };
  while (i < cambios.length) {
    aplicar(cambios[i++]);
    if (i % CADA === 0) cortes.push(corte(ahora));
  }
  /** Estado tras los cambios anteriores o simultáneos a `t`. No hay que modificarlo. */
  return (t: Segundos) => {
    const hasta = cuantos(cambios, (c) => c[0] <= t);
    const k = Math.floor(hasta / CADA);
    if (hasta < i || k * CADA > i) {
      ahora = corte(cortes[k]);
      i = k * CADA;
    }
    while (i < hasta) aplicar(cambios[i++]);
    return ahora;
  };
}

/** Modelo con el que se dibuja un bastidor. Los que llevan lo mismo comparten geometría. */
export function clase(bastidor: Bastidor, piezas: number) {
  const n = Math.min(piezas, LLENO),
    suyas = clases.getOrInsertComputed(bastidor, () => []);
  return (suyas[n] ??= `${bastidor[1]}-${bastidor[2]}-${n}`);
}
const clases = new WeakMap<Bastidor, string[]>();
