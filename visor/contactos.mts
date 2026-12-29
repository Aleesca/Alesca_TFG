import type { Recinto } from "./carretillas.mjs";
import type { Turno } from "./turno.mjs";
import type { Vehiculo } from "./vehiculos.mjs";
import type { Segundos } from "./datos.mjs";
export interface Cuerpo { nombre: string; equipo: string; cajas: number[][]; poses: Float32Array }
export interface Ventana { desde: Segundos; hasta: Segundos; paso: Segundos }
// Volúmenes simplificados del almacén, los muelles y el patio para buscar contactos con PhysX en un tramo de la jornada.
// Cada caja es [x0, x1, y0, y1, z0, z1] en metros, en los ejes del modelo o de la nave, con Z hacia arriba.
import * as T from "three";
import { filas } from "./logistica.mjs";
import { MODELO, logistica } from "./logistica3d.mjs";
import { CONTORNO_M } from "./vehiculos.mjs";

const CELDA_M = 4; // lo fijo que queda fuera de las celdas por las que pasa algo en movimiento no se envía
const QUIETO_M = 0.01;
const MARGEN_S = 20; // las horquillas entran antes de tomar el bastidor y salen después de dejarlo
const lados = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => [[x0, x1, y0, y1, z0, z1], [x0, x1, -y1, -y0, z0, z1]];

const mastil = (x: number, medio: number, ancho: number, z0: number, z1: number) => lados(x - 0.05, x + 0.05, medio - ancho, medio, z0, z1);
const horquillas = (x: number) => lados(x, x + 1.15, 0.2, 0.3, 0.03, 0.07);
// Cotas de los modelos de `modelos.py`. Las ruedas del camión y el paragolpes trasero van en cajas que las envuelven.
const VOLUMENES: Record<string, number[][]> = {
  "Retractil/Cuerpo": [[-1.02, 0.02, -0.69, 0.69, 0.05, 2.24], ...lados(0, 0.92, 0.53, 0.69, 0.02, 0.32)],
  "Retractil/Mastil": mastil(0.18, 0.42, 0.09, 0.12, 3.2),
  "Retractil/Tramo2": mastil(0.2, 0.35, 0.08, 0.14, 3.16),
  "Retractil/Tramo3": mastil(0.22, 0.28, 0.07, 0.16, 3.12),
  "Retractil/Horquillas": [[0.26, 0.31, -0.42, 0.42, 0.03, 1.27], ...horquillas(0.31)],
  "Contrapesada/Cuerpo": [[-1.02, 0.68, -0.55, 0.55, 0.03, 2.14]],
  "Contrapesada/Mastil": mastil(0.82, 0.38, 0.09, 0.1, 2.15),
  "Contrapesada/Tramo2": mastil(0.85, 0.31, 0.08, 0.12, 2.12),
  "Contrapesada/Horquillas": [[0.89, 0.94, -0.46, 0.46, 0.03, 1.22], ...horquillas(0.94)],
  "Tractora/Cuerpo": [[2.3, 5.1, -1.25, 1.25, 0.3, 3.6], [-0.8, 2.3, -1.25, 1.25, 0.05, 0.95]],
  "Semirremolque/Cuerpo": [
    [-12.05, 1.4, -1.28, 1.28, 1.05, 1.28],
    ...lados(-12.0, 1.4, 1.245, 1.3, 1.28, 3.9),
    [1.35, 1.4, -1.28, 1.28, 1.28, 3.9],
    [-9.75, -6.1, -1.27, 1.27, 0.02, 1.05],
  ],
  "Link/Cuerpo": [[-8.8, 0.95, -1.28, 1.28, 0.05, 3.9]],
  "Dolly/Cuerpo": [[-5.1, 0.0, -1.28, 1.28, 0.05, 1.25]],
  "Puerta/Hoja": [[0.22, 0.27, -1.5, 1.5, 0.01, 3.3]],
  // Más grueso que el del modelo, que mide 2 cm y se quedaría en nada al descontar la holgura.
  "Puerta/Labio": [[-0.4, 0, -0.95, 0.95, -0.03, 0]],
};
const BASTIDOR = [-0.5, 0.5, -0.6, 0.6, 0.01, 1.42];
const PASO_COLUMNA_M = 1.1,
  NIVEL_M = 1.8,
  CORONACION_M = 8.7;

/** Pilares, estanterías, fachada, rampas de muelle, bolardos y guías de rueda. */
function fijos({ sitios, almacenes, pilares, nave_m: [, ancho], puertas, patio_z_m: patio }: Recinto) {
  const lista: { nombre: string; caja: number[] }[] = [];
  const poner = (nombre: string, ...cajas: number[][]) => cajas.forEach((caja) => lista.push({ nombre, caja }));
  const [a, b] = pilares.seccion_m;
  for (const [k, [x, y]] of Object.entries(pilares.centros)) poner("Pilar " + k, [x - a / 2, x + a / 2, y - b / 2, y + b / 2, 0, 10]);
  const hileras = Map.groupBy(
    Object.entries(sitios).filter(([k, s]) => k.split("/")[0] in almacenes && !s[2]),
    ([k]) => k.split("/").slice(0, 3).join("/"),
  );
  for (const [hilera, puestos] of hileras) {
    const nombre = "Estantería " + hilera;
    const y = puestos[0][1][1],
      x0 = Math.min(...puestos.map(([, s]) => s[0])) - PASO_COLUMNA_M / 2,
      // Donde hay un pilar falta un hueco, pero la estantería sigue.
      x1 = x0 + almacenes[hilera.split("/")[0]].columnas * PASO_COLUMNA_M;
    for (let x = x0; x < x1 + 0.1; x += 2 * PASO_COLUMNA_M)
      for (const s of [-0.5, 0.5]) poner(nombre, [x - 0.045, x + 0.045, y + s - 0.035, y + s + 0.035, 0, CORONACION_M]);
    for (let n = 1; n * NIVEL_M < CORONACION_M; n++)
      for (const s of [-0.52, 0.52]) poner(nombre, [x0, x1, y + s - 0.025, y + s + 0.025, n * NIVEL_M - 0.13, n * NIVEL_M - 0.005]);
    for (const [a, b] of [[x0 - 0.1, x0 - 0.02], [x1 + 0.02, x1 + 0.1]]) poner("Protección de " + hilera, [a, b, y - 0.62, y + 0.62, 0.02, 0.4]);
  }
  let y0 = 0;
  for (const [puerta, y] of Object.entries(puertas).toSorted((a, b) => a[1] - b[1])) {
    poner("Fachada", [-0.2, 0, y0, y - 1.5, 0, 3.3]);
    y0 = y + 1.5;
    poner("Rampa de " + puerta, [0, 2.5, y - 1, y + 1, -0.1, 0]);
    for (const s of [-1, 1]) {
      poner("Guía de la puerta " + puerta, [0.2, 0.3, y + s * 1.55 - 0.05, y + s * 1.55 + 0.05, 0, 6.5]);
      poner("Bolardo de " + puerta, [0.39, 0.51, y + s * 1.75 - 0.06, y + s * 1.75 + 0.06, 0, 1.1]);
      poner("Guía de rueda de " + puerta, [-5, -2, y + s * 1.4 - 0.08, y + s * 1.4 + 0.08, patio, patio + 0.28]);
    }
  }
  poner("Fachada", [-0.2, 0, y0, ancho, 0, 3.3], [-0.2, 0, 0, ancho, 3.3, 12], [-0.2, 0, 0, ancho, patio, -0.05]);
  return lista;
}

/**
 * Cuerpos de un tramo y su pose en cada instante: x, y, z y giro en grados, sin número si ese instante no está.
 * `lleva` dice qué bastidor mueve cada equipo y entre qué instantes, porque entonces el contacto es lo normal.
 */
export function volumenes(turno: Turno, geo: Recinto, vehiculosEn: (t: Segundos) => Vehiculo[], { desde, hasta, paso }: Ventana) {
  const grupo = new T.Group();
  const recinto = logistica(grupo, geo);
  const [largo, ancho] = geo.nave_m;
  const cuerpos = new Map<string, Cuerpo>();
  const n = Math.floor((hasta - desde) / paso + 1e-6) + 1;
  const cuerpo = (nombre: string, equipo: string, cajas: number[][]) =>
    cuerpos.getOrInsertComputed(nombre, () => ({ nombre, equipo, cajas, poses: new Float32Array(4 * n).fill(NaN) }));
  const poner = (k: number, nombre: string, equipo: string, cajas: number[][], pose: number[]) => cuerpo(nombre, equipo, cajas).poses.set(pose, 4 * k);
  // Son miles en cada instante, casi todos quietos.
  const bastidores: Cuerpo[] = [];
  for (let k = 0; k < n; k++) {
    const t = desde + k * paso;
    const rodando = vehiculosEn(t);
    recinto.actualizar(turno, rodando, t);
    for (const { visible, userData, matrix } of grupo.children[0].children) {
      const cajas = visible && VOLUMENES[userData.modelo];
      if (!cajas) continue;
      const [, clase, unidad, parte] = userData.ruta();
      const e = matrix.elements;
      const pose = [e[12] + largo / 2, ancho / 2 - e[14], e[13], (Math.atan2(-e[2], e[0]) * 180) / Math.PI];
      const nombre = clase === "Camiones" ? `${userData.ruta()[3]} de ${unidad}` : clase === "Puertas" ? `${parte === "Labio" ? "Rampa de" : "Puerta"} ${unidad}` : unidad;
      poner(k, clase === "Carretillas" ? `${nombre}, ${parte.toLowerCase()}` : nombre, clase === "Camiones" ? "Camión " + unidad : nombre, cajas, pose);
    }
    for (const v of rodando) {
      if (!v.viaje || v.apoyada) continue;
      const equipo = "AGV " + v.viaje.id;
      const [atras, delante, medio] = CONTORNO_M[v.flota];
      // La carga se apoya encima, así que solo se vigila la parte baja.
      poner(k, equipo, equipo, [[atras, delante, -medio, medio, 0.02, 0.12]], [...v.xy, 0, v.giro]);
    }
    // En un camión en marcha la carga va dentro de su caja.
    for (const [b, l] of recinto.bastidores()) {
      if (l.viaja) continue;
      const { poses } = (bastidores[b] ??= cuerpo(`Bastidor ${b}`, `Bastidor ${b}`, [BASTIDOR]));
      poses[4 * k] = l.x;
      poses[4 * k + 1] = l.y;
      poses[4 * k + 2] = l.z ?? 0;
      poses[4 * k + 3] = l.giro ?? 0;
    }
  }

  const pasa = new Set();
  const celda = (x: number, y: number) => Math.floor(x / CELDA_M) + "/" + Math.floor(y / CELDA_M);
  const moviles: Cuerpo[] = [],
    quietos: Cuerpo[] = [];
  /** Celdas del rectángulo que envuelve una caja girada en su sitio. */
  function cubrir([x0, x1, y0, y1]: number[], x: number, y: number, a: number) {
    const [c, s] = [Math.cos(a), Math.sin(a)];
    const [u, v, w, h] = [(x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2];
    const [cx, cy] = [x + c * u - s * v, y + s * u + c * v];
    const [mx, my] = [Math.abs(c) * w + Math.abs(s) * h, Math.abs(s) * w + Math.abs(c) * h];
    for (let i = Math.floor((cx - mx) / CELDA_M); i <= Math.floor((cx + mx) / CELDA_M); i++)
      for (let j = Math.floor((cy - my) / CELDA_M); j <= Math.floor((cy + my) / CELDA_M); j++) pasa.add(i + "/" + j);
  }
  for (const c of cuerpos.values()) {
    const p = c.poses;
    const cambia = p.some((v, i) => !(Math.abs(v - p[i % 4]) < QUIETO_M));
    const equipo = !c.nombre.startsWith("Bastidor");
    (cambia || equipo ? moviles : quietos).push(c);
    if (cambia) for (let i = 0; i < p.length; i += 4) if (p[i] === p[i]) for (const caja of c.cajas) cubrir(caja, p[i], p[i + 1], (p[i + 3] * Math.PI) / 180);
  }
  const cerca = ([x0, x1, y0, y1]: number[]) => {
    for (let x = x0; x < x1 + CELDA_M; x += CELDA_M) for (let y = y0; y < y1 + CELDA_M; y += CELDA_M) if (pasa.has(celda(Math.min(x, x1), Math.min(y, y1)))) return true;
    return false;
  };
  const enSitio = ({ nombre, poses: [x, y, z, giro] }: Cuerpo) => {
    const [a, b] = Math.abs(Math.sin((giro * Math.PI) / 180)) > 0.5 ? [0.6, 0.5] : [0.5, 0.6];
    return { nombre, caja: [x - a, x + a, y - b, y + b, z + BASTIDOR[4], z + BASTIDOR[5]] };
  };
  const lleva = [];
  for (const m of filas(turno.logistica!.movimientos)) {
    if (m.deja_s < desde - MARGEN_S || m.toma_s > hasta + MARGEN_S) continue;
    const equipo = m.medio in MODELO ? `${MODELO[m.medio]} ${m.unidad}` : "AGV " + m.unidad;
    lleva.push([equipo, "Bastidor " + m.bastidor, m.toma_s - MARGEN_S, m.deja_s + MARGEN_S]);
  }
  return { pasos: n, moviles, fijos: [...fijos(geo), ...quietos.map(enSitio)].filter((f) => cerca(f.caja)), lleva };
}
