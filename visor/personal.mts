import type { Fase, Metros, Milimetros, Modelo, Segundos } from "./datos.mjs";
import type { Fichas } from "./maquinas.mjs";
import type { Turno } from "./turno.mjs";
import type { trafico } from "./vehiculos.mjs";
import type { Postura } from "./personas.mjs";
type XY = Milimetros[];
interface Instalada { modelo: string; x_m: Metros; y_m: Metros; giro_grados: number }
export interface Red { maquinas: number[]; nodos: Metros[][]; siguiente: number[][] }
interface Tarea { j: number; e: Fase }
interface Tramo { desde_s: Segundos; hasta_s: Segundos; largo: Milimetros; puntos: XY[]; acumulado: Milimetros[]; destino?: number }
interface Plan { tramos: Tramo[]; quieto: XY }
interface Persona { nombre: string; aparte: XY; tareas: Tarea[]; huecos: Map<number, Plan> }
interface Libre { nombre: string; destino?: number; postura: Postura | null }
// Dónde está cada persona entre una tarea y la siguiente. Solo depende del instante y de los eventos del turno.
import { apoyos, delCuerpo, pasoCorto, pisar, suelta } from "./personas.mjs";
import { sitioEn } from "./poses.mjs";
import { clave, cuantos } from "./turno.mjs";
import { separacion } from "./vehiculos.mjs";

// Velocidad a pie del motor. Por encima del máximo no se dibuja a nadie corriendo.
const ANDAR_MM_S = 1200,
  MAXIMO_MM_S = 2000,
  ZANCADA_MM = 700,
  // Con menos margen no compensa apartarse del puesto.
  ESPERA_MINIMA_S = 2;
// Sitios de espera junto al puesto, al lado contrario del soporte de piezas.
const APARTE_MM = [
  [300, -350],
  [1000, -350],
  [300, -950],
  [1000, -950],
];
// Los vehículos tienen preferencia. Quien va a pie se queda a esta distancia de ellos, medida desde su eje.
const APARTADO_M = 0.35,
  MIRA_S = 0.5,
  MIRA_MM = 250,
  PAUSA_S = 0.5;
const distancia = (a: XY, b: XY) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/**
 * Plantilla del turno. `instaladas` da la máquina de cada unidad y `red`, los caminos de `a_pie.json`.
 * Las cotas van en mm del plano y el giro, en grados desde su eje Y. `vehiculos` da los que circulan en un instante.
 */
export function plantilla(modelo: Modelo, fichas: Fichas, instaladas: Instalada[], red: Red, { porPuesto: historiales, misiones }: Turno, vehiculos: ReturnType<typeof trafico>) {
  const { unidades } = modelo;
  // El turno ordena las misiones por inicio. Las que acaban antes pueden empezar después.
  let fin = -Infinity;
  const fines = misiones.map((m) => (fin = Math.max(fin, m.fin_s)));
  const nodo = unidades.map((u) => red.maquinas.indexOf(u.maquina));
  const enPlano = (j: number, [x, y, giro]: number[]) => {
    const { x_m, y_m, giro_grados } = instaladas[j];
    return [...delCuerpo([x_m * 1000, y_m * 1000, giro_grados], [-x, y, 0]).slice(0, 2), giro + giro_grados];
  };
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
  const acceso = (j: number) => red.nodos[nodo[j]].map((v) => v * 1000);
  // Esquinas del camino entre dos puestos, con sus accesos.
  function esquinas(a: number, b: number) {
    const puntos = [acceso(a)];
    for (let n = nodo[a]; (n = red.siguiente[nodo[b]][n]) !== nodo[b]; ) puntos.push(red.nodos[n].map((v) => v * 1000));
    return [...puntos, acceso(b)];
  }
  function tramo(desde_s: Segundos, hasta_s: Segundos, puntos: XY[]) {
    const acumulado = [0];
    for (let i = 1; i < puntos.length; i++) acumulado.push(acumulado[i - 1] + distancia(puntos[i - 1], puntos[i]));
    return { desde_s, hasta_s, puntos, acumulado, largo: acumulado.at(-1)! };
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
      else tramos.push({ ...tramo(sale_s, luego.e.inicio_s, [desde, ...esquinas(antes.j, luego.j), hasta]), destino: luego.j });
    }
    const plan = { tramos: tramos.flatMap(cediendo), quieto: de ?? tramos[0].puntos[0] };
    persona.huecos.set(k, plan);
    return plan;
  }

  // Punto del camino a `s` mm de su origen. El cuerpo mira hacia donde va y al llegar se vuelve hacia su sitio.
  function punto({ puntos, acumulado }: Tramo, s: Milimetros) {
    const i = Math.min(puntos.length - 1, Math.max(1, cuantos(acumulado, (v) => v < s)));
    const largo = acumulado[i] - acumulado[i - 1];
    return pasoCorto(puntos[i - 1].slice(0, 2), puntos[i].slice(0, 2), largo ? (s - acumulado[i - 1]) / largo : 1);
  }
  const giroCorto = (a: number, b: number, u: number) => a + (((((b - a) % 360) + 540) % 360) - 180) * u;
  function enCamino(x: Tramo, s: Milimetros) {
    const [atras, delante] = [punto(x, Math.max(0, s - 250)), punto(x, Math.min(x.largo, s + 250))];
    const rumbo = (Math.atan2(atras[0] - delante[0], delante[1] - atras[1]) * 180) / Math.PI;
    const cerca = Math.min(400, x.largo / 2) || 1;
    const giro =
      s < cerca
        ? giroCorto(x.puntos[0][2], rumbo, s / cerca)
        : giroCorto(rumbo, x.puntos.at(-1)![2], Math.max(0, 1 - (x.largo - s) / cerca));
    return [...punto(x, s), giro];
  }
  /**
   * El tramo, partido por una espera si hay que dejar pasar a un vehículo. No cambian la salida ni la llegada: lo que
   * se espera se recupera andando más deprisa. De las esperas que evitan todos los cruces se elige la más corta y,
   * a igualdad, la más cercana al cruce. Si no basta ninguna, el tramo sigue igual.
   */
  function cediendo(x: Tramo) {
    const { desde_s, hasta_s, largo } = x,
      dura_s = hasta_s - desde_s;
    if (largo < 1 || largo > MAXIMO_MM_S * dura_s) return [x];
    const primeroPosible = cuantos(fines, (fin) => fin <= desde_s);
    const limite = cuantos(misiones, (m) => m.inicio_s < hasta_s);
    const viajes = misiones.slice(primeroPosible, limite).filter((m) => m.fin_s > desde_s);
    const instantes = Array.from({ length: Math.ceil(dura_s / MIRA_S) + 1 }, (_, i) => Math.min(hasta_s, desde_s + i * MIRA_S));
    const cerca = instantes.map((t) => vehiculos(viajes.filter((m) => m.inicio_s <= t && t < m.fin_s), t).filter((v) => !v.apoyada));
    const choque = (para_mm: Milimetros, pausa_s: Segundos) => {
      const v = largo / (dura_s - pausa_s);
      return instantes.findIndex((t, i) => {
        const libre = (t - desde_s) * v;
        const s = libre <= para_mm ? libre : Math.max(para_mm, libre - pausa_s * v);
        const p = punto(x, Math.min(largo, s)).map((c) => c / 1000);
        return cerca[i].some((w) => separacion(w, p) < APARTADO_M);
      });
    };
    const primero = choque(largo, 0);
    if (primero < 0) return [x];
    const cruce_mm = ((instantes[primero] - desde_s) * largo) / dura_s;
    for (let pausa_s = PAUSA_S; pausa_s <= dura_s - largo / MAXIMO_MM_S; pausa_s += PAUSA_S)
      for (let s = cruce_mm; s > -MIRA_MM; s -= MIRA_MM) if (choque(Math.max(0, s), pausa_s) < 0) return partido(x, Math.max(0, s), pausa_s);
    return [x];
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
  function postura(x: Tramo, t: Segundos, zancada: boolean) {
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
  const de_pie = (sitio: XY) => ({
    sitio,
    pies: [1, -1].map((lado) => pisar(sitio, lado)),
    manos: [1, -1].map((lado) => suelta(sitio, lado)),
  });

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
      return [{ nombre, destino: x.destino, postura: corre ? null : postura(x, t, zancada) }];
    });
}
