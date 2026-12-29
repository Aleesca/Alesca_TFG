import type { Fase, Metros, Milimetros, Mision, Modelo, Ocupacion, Segundos } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
type XY = Metros[];
type Via = ReturnType<typeof via>;
export type Caminos = Record<string, XY[]>;
interface Vuelta { toma_s: Segundos; deja_s: Segundos; camino: Via }
interface Estado { xy: XY; giro: number; mm: Milimetros; cargado: boolean }
type Paso = Estado & { dura: Segundos; acelera_s: Segundos };
type Accion = (e: Estado) => Paso[];
interface Sitio { pasillo: XY; dentro: XY[]; apoyo_mm?: Milimetros; horno?: boolean }
interface Instalacion { modelo: string; x_m: Metros; y_m: Metros }
interface FichaHorno { puesto?: { carretilla_mm?: Milimetros[][] }; amarres: { lugar: { desplaza_mm: Milimetros[] } }[] }
interface Horno { x_m: Metros; y_m: Metros; horno_mm: Milimetros[][]; alto_mm: Milimetros; historial: Ocupacion[] }
interface Tarea { horno: Horno; e: Fase }
interface Agenda { misiones: Mision[]; plano: Modelo["plano"]; hornos: Horno[]; caminos: Caminos }
export interface Vehiculo {
  xy: XY; giro: number; cargado: boolean; flota: string; viaje?: Mision | { id: number };
  mm?: Milimetros; alza?: number; apoyada?: boolean; vuelta?: boolean;
}
// Dónde está cada vehículo en un instante. Cotas del plano en metros y giros en grados desde su eje X.
import { clave, cuantos } from "./turno.mjs";

const suave = (u: number) => u * u * (3 - 2 * u);
const acotar = (u: number) => Math.max(0, Math.min(1, u));
const giroCorto = (a: number, b: number) => ((((b - a) % 360) + 540) % 360) - 180;
const largo = (a: XY, b: XY) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const rumbo = (a: XY, b: XY) => (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;

// Avance de 0 a 1 que acelera y frena igual y va a velocidad constante entre medias. `rampa` es lo que dura cada una.
function marcha(u: number, rampa: number) {
  const v = 1 / (1 - rampa);
  if (u < rampa) return (v * u * u) / (2 * rampa);
  if (u > 1 - rampa) return 1 - (v * (1 - u) ** 2) / (2 * rampa);
  return v * (u - rampa / 2);
}

const CURVA_M = 1.2,
  ACELERAR_S = 2,
  ELEVAR_S = 3,
  MEDIA_VUELTA_S = 6;
/** Camino con las esquinas redondeadas. */
export function via(puntos: XY[]) {
  const xy = [puntos[0]];
  for (let i = 1; i < puntos.length - 1; i++) {
    const [a, p, b] = [puntos[i - 1], puntos[i], puntos[i + 1]];
    if (Math.abs(giroCorto(rumbo(a, p), rumbo(p, b))) < 1) continue;
    const r = Math.min(CURVA_M, largo(a, p) / 2, largo(p, b) / 2);
    const hacia = (q: XY) => p.map((v, k) => v + ((q[k] - v) * r) / largo(p, q));
    const [de, hasta] = [hacia(a), hacia(b)];
    for (let k = 0; k <= 8; k++) {
      const u = k / 8;
      xy.push(p.map((v, j) => (1 - u) ** 2 * de[j] + 2 * u * (1 - u) * v + u * u * hasta[j]));
    }
  }
  xy.push(puntos.at(-1)!);
  const acumulado = [0];
  for (let i = 1; i < xy.length; i++) acumulado.push(acumulado[i - 1] + largo(xy[i - 1], xy[i]));
  return { xy, acumulado, largo: acumulado.at(-1)! };
}
function enVia({ xy, acumulado, largo: total }: Via, s: Metros) {
  const punto = (d: Metros) => {
    const i = Math.min(xy.length - 1, Math.max(1, cuantos(acumulado, (v) => v < d)));
    const [a, b] = [xy[i - 1], xy[i]],
      u = (d - acumulado[i - 1]) / (acumulado[i] - acumulado[i - 1]);
    return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
  };
  return { xy: punto(s), giro: rumbo(punto(Math.max(0, s - 0.3)), punto(Math.min(total, s + 0.3))) };
}

/** Vehículo de una misión. Va y vuelve por el mismo camino y está parado mientras recoge y deposita. `alza` va de 0 a 1.
 * Un bastidor `propia` cambia de sitio en `recogida_s`, así que el vehículo lo levanta desde entonces y no antes. */
export function enMision(e: Mision, camino: Via, t: Segundos, propia = false) {
  if (t >= e.retorno_s) return null;
  const anda_s = Math.max(1, e.entrega_s - e.recogida_s - (e.deposito_s ?? 0)),
    rampa = Math.min(1 / 3, ACELERAR_S / anda_s);
  const antes_s = propia ? 0 : ELEVAR_S;
  if (t < e.entrega_s)
    return {
      ...enVia(camino, camino.largo * marcha(acotar((t - e.recogida_s) / anda_s), rampa)),
      cargado: t >= e.recogida_s - antes_s,
      alza: suave(acotar(Math.min(t - e.recogida_s + antes_s, e.entrega_s - t) / ELEVAR_S)),
    };
  // Lo que sobra de la vuelta se reparte entre los dos extremos. Si da tiempo, se vuelve antes de salir.
  const vuelta_s = Math.min(anda_s, e.retorno_s - e.entrega_s),
    parada_s = (e.retorno_s - e.entrega_s - vuelta_s) / 2;
  const u = acotar((t - e.entrega_s - parada_s) / vuelta_s);
  const { xy, giro } = enVia(camino, camino.largo * (1 - marcha(u, Math.min(1 / 3, ACELERAR_S / vuelta_s))));
  // Bajo una estantería no hay sitio para girar y sale marcha atrás.
  const gira = parada_s >= MEDIA_VUELTA_S && !/^ALM/.test(e.destino);
  return { xy, giro: giro + (gira ? 180 * suave(acotar((t - e.entrega_s) / MEDIA_VUELTA_S)) : 0), cargado: false, alza: 0 };
}

/** Vuelta ilustrativa de un AGV con un bastidor vacío, siguiendo el camino real entre `toma_s` y `deja_s`. */
function enVuelta({ toma_s, deja_s, camino }: Vuelta, t: Segundos) {
  if (t < toma_s || t >= deja_s) return null;
  const anda_s = Math.max(1, deja_s - toma_s),
    rampa = Math.min(1 / 3, ACELERAR_S / anda_s);
  return {
    ...enVia(camino, camino.largo * marcha(acotar((t - toma_s) / anda_s), rampa)),
    cargado: true,
    vuelta: true,
    alza: suave(acotar(Math.min(t - toma_s, deja_s - t) / ELEVAR_S)),
  };
}

// Contrapesada del horno. Se lleva la cuenta de su eje motriz, sobre el que gira, y de hacia dónde miran las horquillas.
const ANDAR_M_S = 1.5,
  ENTRAR_M_S = 0.5,
  ACELERA_M_S2 = 0.5,
  GIRAR_GRADOS_S = 30,
  ELEVAR_MM_S = 150;
// Con cuánta antelación queda la cesta en el carro del horno, como mínimo.
const ANTES_DE_CARGA_S = 5;
// Del centro de la carretilla al eje motriz y de este al centro de la cesta.
const EJE_M = 0.555,
  CESTA_M = 1.283;
// Altura de las horquillas al andar, y lo que suben sobre un apoyo para tomar o soltar la cesta sin rozarlo.
const MARCHA_MM = 100,
  HOLGURA_MM = 40;
// Las horquillas entran en la cesta 10 mm por debajo de su cota de apoyo.
const BAJO_CESTA_MM = 10;
// En las esperas de suelo la cesta queda a 0,6 m del pasillo.
const FONDO_M = 0.6;
// Cargador reservado para la carretilla junto a TRUNK-SEP-FE y ramal por el que cambia de pasillo.
const CARGADOR = { pasillo: [177.38, 85], dentro: [[177.38, 80.58]] },
  RAMAL_X_M = 189.25;
const EN_CARGADOR = { xy: CARGADOR.dentro[0], giro: -90, mm: 0, cargado: false };

const elevar = (mm: Milimetros) => (e: Estado) => [{ ...e, mm, dura: Math.abs(mm - e.mm) / ELEVAR_MM_S, acelera_s: 0 }];
/** Pasos para ir por unos puntos. Gira parada y anda hacia delante o hacia atrás, lo que pida menos giro. */
function andar(puntos: XY[], { despacio = false, dePunta = false } = {}) {
  return (e: Estado) => {
    const pasos: Paso[] = [];
    const agregar = (paso: Paso) => { pasos.push(paso); e = paso; };
    puntos.forEach((xy, i) => {
      const d = largo(e.xy, xy);
      if (d < 1e-6) return;
      const ultimo = i === puntos.length - 1;
      let gira = giroCorto(e.giro, rumbo(e.xy, xy));
      if (Math.abs(gira) > 90.001 && !(dePunta && ultimo)) gira -= 180 * Math.sign(gira);
      if (Math.abs(gira) > 1e-6) agregar({ ...e, giro: e.giro + gira, dura: Math.abs(gira) / GIRAR_GRADOS_S, acelera_s: 0 });
      const v = Math.min(despacio && ultimo ? ENTRAR_M_S : ANDAR_M_S, Math.sqrt(d * ACELERA_M_S2));
      agregar({ ...e, xy, dura: d / v + v / ACELERA_M_S2, acelera_s: v / ACELERA_M_S2 });
    });
    return pasos;
  };
}
function encadenar(estado: Estado, acciones: Accion[]) {
  const pasos = [];
  for (const accion of acciones)
    for (const paso of accion(estado)) {
      pasos.push({ a: estado, b: paso, dura: paso.dura, acelera_s: paso.acelera_s });
      estado = paso;
    }
  return { pasos, estado, dura: pasos.reduce((s, p) => s + p.dura, 0) };
}
const cambioDePasillo = (a: XY, b: XY) => (a[1] === b[1] ? [b] : [[RAMAL_X_M, a[1]], [RAMAL_X_M, b[1]], b]);

/**
 * Agenda de la contrapesada en todo el turno. El motor solo fija cuándo está disponible cada cesta y cuándo se
 * entrega; el camino hasta ella y la maniobra se intercalan en los huecos. `horno_mm` son las posiciones de su eje
 * motriz delante del horno y `alto_mm`, la altura del carro.
 */
export function carretilla({ misiones, plano, hornos, caminos }: Agenda) {
  const zonas = new Map(plano.elementos.map((z) => [z.id, z]));
  const libres: Record<"carga" | "descarga", Tarea[]> = { carga: [], descarga: [] };
  for (const horno of hornos)
    for (const e of horno.historial)
      if (e.tipo === "fases" && (e.fase === 1 || e.fase === 3))
        libres[e.fase === 1 ? "carga" : "descarga"].push({ horno, e });
  libres.carga.sort((p, q) => p.e.inicio_s - q.e.inicio_s);
  libres.descarga.sort((p, q) => p.e.fin_s - q.e.fin_s);
  // Las cestas se atienden por orden, así que cada misión toma la primera tarea del horno que encaja.
  function tomar(lista: Tarea[], vale: (t: Tarea) => boolean) {
    const i = lista.findIndex(vale);
    return i < 0 ? null : lista.splice(i, 1)[0];
  }

  const suelo = (nombre: string, pasillo: XY) => {
    const { y_m, alto_m } = zonas.get(nombre)!;
    const lado = Math.sign(y_m + alto_m / 2 - pasillo[1]);
    const borde = lado > 0 ? y_m : y_m + alto_m;
    return { pasillo, dentro: [[pasillo[0], borde + lado * (FONDO_M - CESTA_M)]], apoyo_mm: BAJO_CESTA_MM };
  };
  const delante = ({ horno: { x_m, y_m, horno_mm, alto_mm } }: Tarea, y: Metros) => {
    const [gira, entrega] = horno_mm.map(([a, b]) => [x_m + a / 1000, y_m + b / 1000]);
    return { pasillo: [gira[0], y], dentro: [gira, entrega], apoyo_mm: alto_mm + BAJO_CESTA_MM, horno: true };
  };

  const linea: (ReturnType<typeof encadenar>["pasos"][number] & { t: Segundos })[] = [],
    posadas: { de_s: Segundos; hasta_s: Segundos; sitio: Sitio }[] = [];
  let sitio: Sitio = CARGADOR,
    estado = EN_CARGADOR,
    libre_s = -Infinity;
  // `prisa` acorta todos los pasos por igual.
  function hacer(inicio_s: Segundos, acciones: Accion[], prisa = 1) {
    const plan = encadenar(estado, acciones);
    let t = inicio_s;
    for (const p of plan.pasos) {
      const dura = p.dura * prisa;
      linea.push({ ...p, t, dura, acelera_s: p.acelera_s * prisa });
      t += dura;
    }
    estado = plan.estado;
    return (libre_s = t);
  }
  const salir = (de: Sitio = sitio) => [andar([...de.dentro.slice(0, -1).reverse(), de.pasillo])];
  const entrar = (a: Sitio, mm: Milimetros, de: Sitio = sitio) => [
    andar([...cambioDePasillo(de.pasillo, a.pasillo), ...a.dentro.slice(0, -1)]),
    elevar(mm),
    andar([a.dentro.at(-1)!], { despacio: true, dePunta: true }),
  ];
  const tardaria = (acciones: Accion[]) => encadenar(estado, acciones).dura;

  for (const m of misiones) {
    const puntos = caminos[m.origen + "/" + m.destino];
    const [de, a] = [m.origen, m.destino].map((x) => x.split(":")[0]);
    const saca = de === "OP-80" && tomar(libres.descarga, ({ e }) => e.fin_s <= m.inicio_s + 1e-3 && e.fin_s > m.inicio_s - 600);
    const mete = a === "OP-80" && tomar(libres.carga, ({ e }) => e.inicio_s >= m.entrega_s - 1e-3);
    // En los bordes del turno falta la tarea del horno y no se sabe cuál es.
    if ((de === "OP-80" && !saca) || (a === "OP-80" && !mete)) continue;
    const origen = saca ? delante(saca, puntos[0][1]) : suelo(de, puntos[0]),
      destino = mete ? delante(mete, puntos.at(-1)![1]) : suelo(a, puntos.at(-1)!);

    const bajas = Math.max(0, origen.apoyo_mm - HOLGURA_MM);
    const pasarPorCargador = () => {
      const [antes, donde] = [estado, sitio];
      const ida = encadenar(estado, [...salir(), ...entrar(CARGADOR, 0)]);
      estado = ida.estado;
      sitio = CARGADOR;
      const vuelta = tardaria([...salir(), ...entrar(origen, bajas)]);
      [estado, sitio] = [antes, donde];
      return libre_s + ida.dura + vuelta < m.inicio_s;
    };
    if (sitio !== CARGADOR && pasarPorCargador()) {
      hacer(libre_s, [...salir(), ...entrar(CARGADOR, 0)]);
      sitio = CARGADOR;
    }
    const acercarse = [...salir(), ...entrar(origen, bajas)];
    const llevar = [
      elevar(origen.apoyo_mm + HOLGURA_MM),
      ...salir(origen),
      elevar(MARCHA_MM),
      ...entrar(destino, destino.apoyo_mm + HOLGURA_MM, origen),
      elevar(destino.apoyo_mm),
    ];
    // Si viene de otro encargo con la cesta ya pedida, abrevia para dejarla antes de que empiece la carga del horno.
    const sale_s = Math.max(libre_s, m.inicio_s - tardaria(acercarse)),
      queda_s = mete ? mete.e.inicio_s - ANTES_DE_CARGA_S - sale_s : Infinity,
      prisa = Math.min(1, queda_s / tardaria([...acercarse, ...llevar]));
    hacer(sale_s, acercarse, prisa);
    sitio = origen;
    const toma_s = Math.max(libre_s, m.inicio_s);
    if (saca) posadas.push({ de_s: saca.e.fin_s, hasta_s: toma_s, sitio: origen });
    estado = { ...estado, cargado: true };
    hacer(toma_s, llevar, prisa);
    if (mete) posadas.push({ de_s: libre_s, hasta_s: mete.e.inicio_s, sitio: destino });
    sitio = destino;
    estado = { ...estado, cargado: false };
    hacer(libre_s, [elevar(Math.max(0, destino.apoyo_mm - HOLGURA_MM))]);
    // Del horno se aparta enseguida, porque la persona tiene que acercarse al carro.
    if ("horno" in destino && destino.horno) {
      hacer(libre_s, [...salir(), elevar(MARCHA_MM)]);
      sitio = { pasillo: destino.pasillo, dentro: [destino.pasillo], apoyo_mm: 0 };
    }
  }
  return { linea, posadas };
}

// El modelo tiene su origen en el centro del cuerpo y las horquillas hacia -X.
function pose({ xy, giro, mm, cargado }: Estado) {
  const a = (giro * Math.PI) / 180;
  return { xy: [xy[0] - EJE_M * Math.cos(a), xy[1] - EJE_M * Math.sin(a)], giro: giro + 180, mm, cargado };
}
/** Carretilla en el instante t y cestas que esperan en un carro de horno, como si las sostuviera ella. */
export function enAgenda({ linea, posadas }: ReturnType<typeof carretilla>, t: Segundos) {
  const i = cuantos(linea, (p) => p.t <= t) - 1;
  let ahora = EN_CARGADOR;
  if (i >= 0) {
    const { a, b, t: inicio_s, dura, acelera_s } = linea[i];
    const u = dura ? acotar((t - inicio_s) / dura) : 1,
      f = acelera_s ? marcha(u, acelera_s / dura) : suave(u);
    ahora = {
      xy: a.xy.map((v, k) => v + (b.xy[k] - v) * f),
      giro: a.giro + (b.giro - a.giro) * f,
      mm: a.mm + (b.mm - a.mm) * f,
      cargado: b.cargado,
    };
  }
  return {
    carretilla: pose(ahora),
    cestas: posadas
      .filter((p) => p.de_s <= t && t < p.hasta_s)
      .map(({ sitio }) => pose({ xy: sitio.dentro.at(-1)!, giro: 0, mm: sitio.apoyo_mm!, cargado: true })),
  };
}

// Contorno en planta de cada vehículo desde su origen: de atrás adelante y media anchura. La cesta va de través.
export const CONTORNO_M: Record<string, number[]> = {
  Al: [-0.792, 0.792, 0.455],
  Fe: [-0.792, 0.792, 0.455],
  termico: [-2.363, 1.166, 0.625],
  CUL01_CELDA: [-0.652, 0.445, 0.33],
};
const CONTORNO_CESTA_M = [-2.314, -1.362, 1.1];
/** Distancia en planta de un punto al vehículo y a su cesta. */
export function separacion({ flota, xy, giro, cargado }: Vehiculo, [x, y]: XY) {
  const a = (giro * Math.PI) / 180,
    [dx, dy] = [x - xy[0], y - xy[1]];
  const [u, v] = [dx * Math.cos(a) + dy * Math.sin(a), Math.abs(dy * Math.cos(a) - dx * Math.sin(a))];
  const hasta = ([atras, delante, medio]: number[]) => Math.hypot(Math.max(atras - u, 0, u - delante), Math.max(v - medio, 0));
  const cuerpo = hasta(CONTORNO_M[flota]);
  return flota === "termico" && cargado ? Math.min(cuerpo, hasta(CONTORNO_CESTA_M)) : cuerpo;
}

// Centro de las horquillas del AGV de taller respecto a su origen.
export const HORQUILLAS_M = -0.265;
/** El camino une los centros de dos sitios. Sus extremos se corrigen para que ahí quede la carga y no el vehículo. */
function bajoLaCarga(xy: XY[]) {
  const mover = (p: XY, de: XY, a: XY) => p.map((v, k) => v - (HORQUILLAS_M * (a[k] - de[k])) / largo(de, a));
  return [mover(xy[0], xy[0], xy[1]), ...xy.slice(1, -1), mover(xy.at(-1)!, xy.at(-2)!, xy.at(-1)!)];
}
/** Vehículos del turno en un instante, con los viajes en marcha. `apoyada` marca una cesta que espera sin carretilla. */
export function trafico(modelo: Modelo, fichas: Record<string, FichaHorno>, puestos: Instalacion[], caminos: Caminos, turno: Turno) {
  const vias = new Map(Object.entries(caminos).map(([k, xy]) => [k, via(xy)]));
  // Una misión que lleva un bastidor identificado llega hasta su sitio.
  const propias = new Map((turno.logistica?.vias ?? []).map(([id, xy]) => [id, via(bajoLaCarga(xy))]));
  // Las consultas se repiten en cada cuadro y al decidir quién cede el paso.
  const caminoDe = new Map(
    turno.misiones.flatMap((m) => (m.flota === "termico" ? [] : [[m.id, propias.get(m.id) ?? vias.get(m.origen + "/" + m.destino)]])),
  );
  const vueltas = new Map(
    (turno.logistica?.vueltas ?? []).map(([id, toma_s, deja_s, flota, xy]) => [id, { id, toma_s, deja_s, flota, camino: via(bajoLaCarga(xy)) }]),
  );
  // Una vuelta puede seguir activa tras el fin de su misión. Conserva el orden del archivo en cada minuto.
  const porMinuto = new Map<number, (Vuelta & { id: number; flota: string })[]>();
  for (const vuelta of vueltas.values()) {
    for (let k = Math.floor(vuelta.toma_s / 60); k * 60 < vuelta.deja_s; k++) {
      if (!porMinuto.has(k)) porMinuto.set(k, []);
      porMinuto.get(k)!.push(vuelta);
    }
  }
  const hornos = modelo.unidades.flatMap((u, j) => {
    const { puesto, amarres } = fichas[puestos[j].modelo];
    if (!puesto?.carretilla_mm) return [];
    const { x_m, y_m } = puestos[j];
    const [{ lugar }] = amarres;
    return [{ x_m, y_m, horno_mm: puesto.carretilla_mm, alto_mm: lugar.desplaza_mm[2], historial: turno.porPuesto.get(clave(u)) ?? [] }];
  });
  const agenda = carretilla({
    misiones: turno.misiones.filter((m) => m.flota === "termico"),
    plano: modelo.plano,
    hornos,
    caminos,
  });
  return (viajes: Mision[], t: Segundos): Vehiculo[] => {
    const { carretilla: suya, cestas } = enAgenda(agenda, t);
    const activasVuelta = new Set();
    const enViaje = viajes.flatMap<Vehiculo>((e) => {
      const vuelta = vueltas.get(e.id);
      if (vuelta && t >= e.entrega_s) {
        if (t >= vuelta.toma_s && t < vuelta.deja_s) {
          activasVuelta.add(e.id);
          return [{ flota: e.flota, viaje: e, ...enVuelta(vuelta, t)! }];
        }
        // Antes de tomar el vacío o tras soltarlo, espera parado en el extremo correspondiente.
        const pos = t < vuelta.toma_s ? enVia(vuelta.camino, 0) : enVia(vuelta.camino, vuelta.camino.largo);
        return t < e.retorno_s ? [{ flota: e.flota, viaje: e, ...pos, cargado: false, alza: 0 }] : [];
      }
      const camino = caminoDe.get(e.id);
      const v = camino && enMision(e, camino, t, propias.has(e.id));
      return v ? [{ flota: e.flota, viaje: e, ...v }] : [];
    });
    // Vueltas de vacíos cuyo viaje de ida terminó antes de la apertura o superó `retorno_s`.
    const vueltasSueltas = (porMinuto.get(Math.floor(t / 60)) ?? []).flatMap((vu) => {
      if (activasVuelta.has(vu.id) || t < vu.toma_s || t >= vu.deja_s) return [];
      return [{ flota: vu.flota, viaje: { id: vu.id }, ...enVuelta(vu, t)! }];
    });
    return [
      ...enViaje,
      ...vueltasSueltas,
      { flota: "termico", ...suya },
      ...cestas.map((c) => ({ flota: "termico", apoyada: true, ...c })),
    ];
  };
}
