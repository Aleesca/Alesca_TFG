import type { Fase, Metros, Modelo, Segundos } from "./datos.mjs";
import type { Fichas } from "./maquinas.mjs";
import type { Turno } from "./turno.mjs";
import type { trafico } from "./vehiculos.mjs";
import type { Postura } from "./personas.mjs";
import type { Red, Tramo, XY } from "./andar.mjs";
export type { Red };
interface Instalada { modelo: string; x_m: Metros; y_m: Metros; giro_grados: number }
interface Tarea { j: number; e: Fase }
interface Plan { tramos: Tramo[]; quieto: XY }
interface Persona { nombre: string; aparte: XY; tareas: Tarea[]; huecos: Map<number, Plan> }
interface Libre { nombre: string; destino?: number; postura: Postura | null }
// Dónde está cada persona entre una tarea y la siguiente. Solo depende del instante y de los eventos del turno.
import { ANDAR_MM_S, MAXIMO_MM_S, andando, cortesia, de_pie, distancia, enPuestoMm, esquinas, tramo } from "./andar.mjs";
import { sitioEn } from "./poses.mjs";
import { clave, cuantos } from "./turno.mjs";

// Con menos margen no compensa apartarse del puesto.
const ESPERA_MINIMA_S = 2;
// Sitios de espera junto al puesto, al lado contrario del soporte de piezas.
const APARTE_MM = [
  [300, -350],
  [1000, -350],
  [300, -950],
  [1000, -950],
];
/**
 * Plantilla del turno. `instaladas` da la máquina de cada unidad y `red`, los caminos de `a_pie.json`.
 * Las cotas van en mm del plano y el giro, en grados desde su eje Y. `vehiculos` da los que circulan en un instante.
 */
export function plantilla(modelo: Modelo, fichas: Fichas, instaladas: Instalada[], red: Red, turno: Turno, vehiculos: ReturnType<typeof trafico>) {
  const { unidades } = modelo;
  const historiales = turno.porPuesto;
  const cediendo = cortesia(turno, vehiculos);
  const nodo = unidades.map((u) => red.maquinas.indexOf(u.maquina));
  const enPlano = (j: number, punto: number[]) => enPuestoMm(instaladas[j], punto);
  const personas = new Map<string, Tarea[]>();
  unidades.forEach((u, j) => {
    for (const e of historiales.get(clave(u)) ?? [])
      if (e.tipo === "fases" && e.persona != null) {
        const k = u.grupo + "/" + e.persona;
        if (!personas.has(k)) personas.set(k, []);
        personas.get(k)!.push({ j, e });
      }
  });
  const gente: Persona[] = [...personas].map(([nombre, tareas], i) => ({
    nombre,
    aparte: APARTE_MM[i % APARTE_MM.length],
    tareas: tareas.sort((a, b) => a.e.inicio_s - b.e.inicio_s),
    huecos: new Map(),
  }));

  const sitio = ({ j, e }: Tarea, t: Segundos) =>
    enPlano(j, sitioEn(modelo, fichas[instaladas[j].modelo], historiales.get(clave(unidades[j]))!, t, e));
  const esperar = (j: number, [x, y]: XY) => {
    const { operario_mm, puesto } = fichas[instaladas[j].modelo];
    const [ox, oy] = puesto.espera_mm ?? operario_mm;
    return enPlano(j, [ox + x, oy + y, 0]);
  };
  // Ante una cuna se sale del panel de frente antes de cruzar hacia la espera.
  function apartarse(j: number, de: XY, aparte: XY) {
    const { puesto } = fichas[instaladas[j].modelo];
    if (!puesto.espera_mm || !puesto.sitios.panel || distancia(de, enPlano(j, puesto.sitios.panel)) > 1)
      return [de, aparte];
    return [de, enPlano(j, [puesto.sitios.panel[0], puesto.espera_mm[1] - 350, 0]), aparte];
  }
  // Tramos andados en el hueco que sigue a la tarea `k`. Antes de la primera tarea, `k` es -1.
  function hueco(persona: Persona, k: number) {
    if (persona.huecos.has(k)) return persona.huecos.get(k)!;
    const [antes, luego] = [persona.tareas[k], persona.tareas[k + 1]];
    const tramos: Tramo[] = [];
    const andar = (inicio_s: Segundos, puntos: XY[]) => {
      const x = tramo(inicio_s, 0, puntos);
      x.hasta_s = inicio_s + x.largo / ANDAR_MM_S;
      tramos.push(x);
    };
    const llegar = (fin_s: Segundos, puntos: XY[], sale_s: Segundos) => {
      const x = tramo(0, fin_s, puntos);
      x.desde_s = Math.max(sale_s, fin_s - x.largo / ANDAR_MM_S);
      tramos.push(x);
    };
    const de = antes && sitio(antes, antes.e.fin_s - 1e-3),
      hasta = luego && sitio(luego, luego.e.inicio_s);
    if (!antes) llegar(luego.e.inicio_s, [esperar(luego.j, persona.aparte), hasta], -Infinity);
    else if (!luego) andar(antes.e.fin_s, [de, esperar(antes.j, persona.aparte)]);
    else {
      const mismo = antes.j === luego.j,
        aparte = esperar(antes.j, persona.aparte),
        ida = apartarse(antes.j, de, aparte),
        vuelta = mismo ? apartarse(antes.j, hasta, aparte).reverse() : [aparte, hasta],
        // El motor cobra el camino justo antes de empezar: sale al acabar o cuando la llaman.
        sale_s = mismo
          ? luego.e.inicio_s - tramo(0, 0, vuelta).largo / ANDAR_MM_S
          : Math.max(antes.e.fin_s, luego.e.solicitud_s);
      const espera = sale_s - antes.e.fin_s - tramo(0, 0, ida).largo / ANDAR_MM_S > ESPERA_MINIMA_S;
      if (espera) andar(antes.e.fin_s, ida);
      const desde = espera ? aparte : de;
      if (mismo) llegar(luego.e.inicio_s, espera ? vuelta : [de, hasta], antes.e.fin_s);
      else tramos.push({ ...tramo(sale_s, luego.e.inicio_s, [desde, ...esquinas(red, nodo[antes.j], nodo[luego.j]), hasta]), destino: luego.j });
    }
    const plan = { tramos: tramos.flatMap((x) => cediendo(x)), quieto: de ?? tramos[0].puntos[0] };
    persona.huecos.set(k, plan);
    return plan;
  }

  /**
   * Personas sin tarea en el instante t. `destino` es la unidad a la que van.
   * Si el viaje exige correr, no hay postura: la figura vuelve a verse en su destino.
   */
  return (t: Segundos, zancada = true) =>
    gente.flatMap<Libre>((persona) => {
      const k = cuantos(persona.tareas, ({ e }) => e.inicio_s <= t) - 1;
      if (k >= 0 && t < persona.tareas[k].e.fin_s) return [];
      const { tramos, quieto } = hueco(persona, k);
      const x = tramos.findLast((y) => y.desde_s <= t);
      const nombre = persona.nombre;
      if (!x) return [{ nombre, postura: de_pie(quieto) }];
      if (t >= x.hasta_s) return [{ nombre, destino: x.destino, postura: de_pie(x.puntos.at(-1)!) }];
      const corre = x.largo > MAXIMO_MM_S * (x.hasta_s - x.desde_s) * (1 + 1e-9);
      return [{ nombre, destino: x.destino, postura: corre ? null : andando(x, t, zancada) }];
    });
}
