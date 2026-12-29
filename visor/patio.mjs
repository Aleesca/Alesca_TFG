// Camiones en el patio. Cada fase de la visita dice qué recorrido hace o dónde espera, y aquí sale su pose.
import { cuantos } from "./turno.mjs";

// El modelo engancha el semirremolque más adelante que el vehículo de estudio. Así su trasera toca el muelle.
const ADELANTO_M = 0.26;
const RADIO_RUEDA_M = 0.506; // de los modelos de camión
const ABRIR_S = 25; // abrir o cerrar las dos puertas de la caja
const PUERTA_S = 12; // recorrido de la puerta del muelle
const RAMPA_S = 15;

const acotar = (u) => Math.max(0, Math.min(1, u));
const suave = (u) => u * u * (3 - 2 * u);

/** Fila del recorrido en su segundo `s`, interpolada. */
function enRuta(poses, s) {
  const i = Math.min(poses.length - 1, Math.max(1, cuantos(poses, (p) => p[0] < s)));
  const [a, b] = [poses[i - 1], poses[i]];
  const u = acotar((s - a[0]) / (b[0] - a[0]));
  return a.map((v, k) => v + (b[k] - v) * u);
}
/** Segundo del recorrido a los `s` de empezarlo. Lo que sobra se queda en la parada en que se abre o cierra la caja. */
function marcha({ poses, parada }, s, dura) {
  const total = poses.at(-1)[0];
  if (dura <= total) return { s: (s * total) / dura, pausa: 0 };
  const espera = dura - total,
    alto = parada === null ? total : poses[parada][0];
  return { s: s < alto ? s : Math.max(alto, s - espera), pausa: acotar((s - alto) / espera), espera };
}

/**
 * Pose de un camión: `x`, `y`, rumbos de la tractora y del semirremolque en radianes, giro de las ruedas y de la
 * dirección, puertas de la caja y estado de la puerta del muelle. Sin nada si no está en el recinto.
 */
export function enPatio(camion, rutas, t) {
  const { fases, puerta } = camion;
  if (t < fases[0].inicio_s || t >= fases.at(-1).fin_s) return null;
  const i = Math.max(0, fases.findLastIndex((f) => f.inicio_s <= t));
  const f = fases[i];
  let fila,
    pausa = 0,
    espera = 0;
  if (f.ruta) {
    const r = rutas[f.ruta];
    const m = marcha(r, t - f.inicio_s, f.fin_s - f.inicio_s);
    [pausa, espera] = [m.pausa, m.espera ?? 0];
    fila = enRuta(r.poses, m.s);
  } else {
    // Quieto donde acabó el último recorrido.
    const previa = fases.slice(0, i).findLast((x) => x.ruta);
    fila = rutas[previa.ruta].poses.at(-1);
  }
  const [, x, y, tractora, semirremolque, curvatura, metros] = fila;
  // La caja se abre en la parada del retroceso y se cierra en la de salida.
  const tramo = Math.min(1, ABRIR_S / Math.max(espera, 1e-6));
  const atracada = fases.findIndex((k) => k.nombre === "maniobra");
  const girando = suave(acotar(pausa / tramo));
  const caja = f.nombre === "maniobra" ? (f.ruta && espera ? girando : 1) : f.nombre === "salida" ? (espera ? 1 - girando : 0) : i > atracada ? 1 : 0;
  const servicio = fases.filter((k) => ["preparacion", "manipulacion", "cierre"].includes(k.nombre));
  const [a, b] = [servicio[0]?.inicio_s ?? Infinity, servicio.at(-1)?.fin_s ?? -Infinity];
  const abierta = (desde, dura) => (t < a || t > b ? 0 : suave(acotar(Math.min(t - a - desde, b - t - desde) / dura)));
  return {
    fase: f.nombre,
    puerta,
    x,
    y,
    tractora,
    semirremolque,
    direccion: Math.atan(curvatura * 3.6),
    ruedas: metros / RADIO_RUEDA_M,
    caja,
    marchaAtras: f.nombre === "maniobra" && f.ruta && pausa === 1,
    muelle: { hoja: abierta(5, PUERTA_S), rampa: abierta(5 + PUERTA_S, RAMPA_S) },
    atracado: t >= a && f.nombre !== "salida",
  };
}
/** Sitio de un punto de la caja y su giro, con el camión en esa pose. El `[0, 0, 0]` es el pivote de enganche. */
export function enCaja({ x, y, tractora, semirremolque }, [px, py, giro], enganche) {
  const [c, s] = [Math.cos(semirremolque), Math.sin(semirremolque)];
  const [kx, ky] = [x + enganche * Math.cos(tractora) + ADELANTO_M * c, y + enganche * Math.sin(tractora) + ADELANTO_M * s];
  return { x: kx + c * px - s * py, y: ky + s * px + c * py, z: 0, giro: giro + (semirremolque * 180) / Math.PI };
}
