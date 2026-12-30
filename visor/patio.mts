import type { Camion, Metros, Segundos } from "./datos.mjs";
interface Trayecto { poses: number[][]; parada: number | null }
interface Articulacion { conjunto?: string; x: Metros; y: Metros; tractora: number; semirremolque: number; extras?: number[] }
// Camiones en el patio. Cada fase de la visita dice qué recorrido hace o dónde espera, y aquí sale su pose.
import { cuantos } from "./turno.mjs";

// El modelo engancha el semirremolque más adelante que el vehículo de estudio. Así su trasera toca el muelle.
const ADELANTO_M = 0.26;
const LINK_ENGANCHE_M = 8.76;
const SEMI_ENGANCHE_M = 12.0;
const DOLLY_ENGANCHE_M = 3.5;
const RADIO_RUEDA_M = 0.506; // de los modelos de camión
const ABRIR_S = 25; // abrir o cerrar las dos puertas de la caja
const PUERTA_S = 12; // recorrido de la puerta del muelle
const RAMPA_S = 15;

const acotar = (u: number) => Math.max(0, Math.min(1, u));
const suave = (u: number) => u * u * (3 - 2 * u);

/** Fila del recorrido en su segundo `s`, interpolada. */
function enRuta(poses: number[][], s: Segundos) {
  const i = Math.min(poses.length - 1, Math.max(1, cuantos(poses, (p) => p[0] < s)));
  const [a, b] = [poses[i - 1], poses[i]];
  const u = acotar((s - a[0]) / (b[0] - a[0]));
  return { fila: a.map((v, k) => v + (b[k] - v) * u), retrocede: b[6] < a[6] };
}
/** Segundo del recorrido a los `s` de empezarlo. Lo que sobra se queda en la parada en que se abre o cierra la caja. */
function marcha({ poses, parada }: Trayecto, s: Segundos, dura: Segundos) {
  const total = poses.at(-1)![0];
  if (parada === null) return { s: Math.min(total, s * Math.max(1, total / dura)), pausa: 0, espera: 0 };
  // En una fase corta se comprime también la apertura, sin abrir la caja en movimiento.
  const escala = Math.min(1, dura / (total + ABRIR_S));
  const espera = dura - total * escala, alto = poses[parada][0] * escala;
  const pausa = acotar((s - alto) / espera);
  return { s: (s - pausa * espera) / escala, pausa, espera, retroceso: alto + espera };
}

export function retrocesos(camiones: Camion[], rutas: Record<string, Trayecto>) {
  return camiones.flatMap((c) => {
    if (c.conjunto !== "ems" && c.conjunto !== "duo") return [];
    const f = c.fases.find((f) => f.nombre === "maniobra");
    if (!f?.ruta) return [];
    const { retroceso } = marcha(rutas[f.ruta], 0, f.fin_s - f.inicio_s);
    if (retroceso === undefined) return [];
    return [{ nombre: c.conjunto === "ems" ? "EMS" : "Dúo-tráiler", puerta: c.puerta, t: f.inicio_s + retroceso }];
  });
}

/**
 * Pose de un camión: `x`, `y`, rumbos de la tractora y del semirremolque en radianes, giro de las ruedas y de la
 * dirección, puertas de la caja y estado de la puerta del muelle. Sin nada si no está en el recinto.
 */
export function enPatio(camion: Camion, rutas: Record<string, Trayecto>, t: Segundos) {
  const { fases, puerta } = camion;
  if (t < fases[0].inicio_s || t >= fases.at(-1)!.fin_s) return null;
  const i = Math.max(0, fases.findLastIndex((f) => f.inicio_s <= t));
  const f = fases[i];
  let fila,
    marchaAtras = false,
    pausa = 0,
    espera = 0;
  if (f.ruta) {
    const r = rutas[f.ruta];
    const m = marcha(r, t - f.inicio_s, f.fin_s - f.inicio_s);
    [pausa, espera] = [m.pausa, m.espera];
    const movimiento = enRuta(r.poses, m.s);
    fila = movimiento.fila;
    marchaAtras = movimiento.retrocede && pausa === 1;
  } else {
    // Quieto donde acabó el último recorrido.
    const previa = fases.slice(0, i).findLast((x) => x.ruta);
    fila = rutas[previa!.ruta!].poses.at(-1)!;
  }
  const [, x, y, tractora, semirremolque, curvatura, metros, ...extras] = fila;
  // La caja se abre en la parada del retroceso y se cierra en la de salida.
  const tramo = Math.min(1, ABRIR_S / Math.max(espera, 1e-6));
  const atracada = fases.findIndex((k) => k.nombre === "maniobra");
  const girando = suave(acotar(pausa / tramo));
  const caja = f.nombre === "maniobra" ? (f.ruta && espera ? girando : 1) : f.nombre === "salida" ? (espera ? 1 - girando : 0) : i > atracada ? 1 : 0;
  const servicio = fases.filter((k) => ["preparacion", "manipulacion", "cierre"].includes(k.nombre));
  const [a, b] = [servicio[0]?.inicio_s ?? Infinity, servicio.at(-1)!?.fin_s ?? -Infinity];
  const abierta = (desde: Segundos, dura: Segundos) => (t < a || t > b ? 0 : suave(acotar(Math.min(t - a - desde, b - t - desde) / dura)));
  return {
    fase: f.nombre,
    puerta,
    conjunto: camion.conjunto ?? "convencional",
    x,
    y,
    tractora,
    semirremolque,
    extras,
    direccion: Math.atan(curvatura * 3.6),
    ruedas: metros / RADIO_RUEDA_M,
    caja,
    marchaAtras,
    muelle: { hoja: abierta(5, PUERTA_S), rampa: abierta(5 + PUERTA_S, RAMPA_S) },
    atracado: t >= a && f.nombre !== "salida",
  };
}
/** Módulos articulados tras la tractora, con su pivote delantero y rumbo. El último es el semirremolque trasero. */
export function modulos({ conjunto = "convencional", x, y, tractora, semirremolque, extras = [] }: Articulacion, enganche: Metros) {
  const p0 = [x + enganche * Math.cos(tractora), y + enganche * Math.sin(tractora)];
  const atras = ([ox, oy]: Metros[], rumbo: number, largo: Metros) => [ox - largo * Math.cos(rumbo), oy - largo * Math.sin(rumbo)];
  if (conjunto === "ems" && extras.length >= 1) {
    const [link] = extras;
    const p1 = atras(p0, link, LINK_ENGANCHE_M);
    return [
      { nombre: "Link", modelo: "Link", x: p0[0], y: p0[1], rumbo: link, puertas: false },
      { nombre: "Semirremolque", modelo: "Semirremolque", x: p1[0], y: p1[1], rumbo: semirremolque, puertas: true },
    ];
  }
  if (conjunto === "duo" && extras.length >= 2) {
    const [semi1, dolly] = extras;
    const p1 = atras(p0, semi1, SEMI_ENGANCHE_M);
    const p2 = atras(p1, dolly, DOLLY_ENGANCHE_M);
    return [
      { nombre: "SemirremolqueDelantero", modelo: "Semirremolque", x: p0[0], y: p0[1], rumbo: semi1, puertas: false },
      { nombre: "Dolly", modelo: "Dolly", x: p1[0], y: p1[1], rumbo: dolly, puertas: false },
      { nombre: "Semirremolque", modelo: "Semirremolque", x: p2[0], y: p2[1], rumbo: semirremolque, puertas: true },
    ];
  }
  return [{ nombre: "Semirremolque", modelo: "Semirremolque", x: p0[0], y: p0[1], rumbo: semirremolque, puertas: true }];
}
/** Sitio de un punto de la caja trasera y su giro, con el camión en esa pose. El `[0, 0, 0]` es su pivote de enganche. */
export function enCaja(p: Articulacion, [px, py, giro]: number[], enganche: Metros) {
  const trasero = modulos(p, enganche).at(-1)!;
  const [c, s] = [Math.cos(trasero.rumbo), Math.sin(trasero.rumbo)];
  const [kx, ky] = [trasero.x + ADELANTO_M * c, trasero.y + ADELANTO_M * s];
  return { x: kx + c * px - s * py, y: ky + s * px + c * py, z: 0, giro: giro + (trasero.rumbo * 180) / Math.PI };
}
