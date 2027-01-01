import type { Modelo, Ocupacion, Ruta, Segundos } from "./datos.mjs";
import type { Amarre, Ficha, Fichas, Lugar, Movimiento, Pieza, Portico, Puntos, Sitios, Util } from "./maquinas.mjs";
import type { Avance } from "./turno.mjs";
import type { Estado, Planta, Proceso, Solido } from "./proceso.mjs";

type Matriz = number[];
type Nodos = Record<string, Matriz | null>;
type Ciclo = typeof LIBRE & { taladros?: number[][]; pose?: { xyz: number[] } | null; regreso?: number };
type Gesto = Omit<ReturnType<typeof gesto>, "vaiven"> & { vaiven?: number[] };
type Accion = Gesto["a"];
export interface Situacion {
  puerta_i?: number; puerta_d?: number; JA?: number; JI1?: number; JI2?: number; garras?: number; carro_dentro?: number;
  t: Segundos; atendido: boolean; presente: boolean; cierre: number; apertura: number;
  elevacion: number; bobinas: number; bobinas_s: number; acceso?: number;
  avance?: Avance; centrada?: number; desde?: number[]; gesto?: Gesto; operacion?: string; proceso?: Proceso | null;
  indexado?: number; cabezal_z?: number; giro_util?: number; marco?: number; ciclo?: Ciclo;
}
type Mandos = Situacion | Record<string, number>;
// Pose de cada parte móvil en un instante, sin gráficos. Cotas en mm con Z hacia arriba, como en Fusion.
import { BRAZO, cicloCulata, cicloTapa, dobleBrazo, lavado, suave } from "./ejes.mjs";
import { AGARRES, type Mano, delCuerpo, entreAgarres, pasoCorto, pasos, suelta } from "./personas.mjs";
import { UTILES as CORTES, aparta, apuntar, encajar, procesoEn, separacion } from "./proceso.mjs";
import { UTILES, gesto, preparacion } from "./tareas.mjs";
import { cuantos, faseEn } from "./turno.mjs";

const IDENTIDAD = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const limitar = (u: number) => Math.max(0, Math.min(1, u));

// La operación que sigue en la misma máquina trabaja la pieza ya montada.
function continua(ruta: Ruta, op: string) {
  const operaciones = Object.keys(ruta);
  return ruta[operaciones[operaciones.indexOf(op) + 1]]?.recurso === ruta[op].recurso;
}

// Quien sigue sin pausa en el puesto parte de donde acabó su tarea anterior.
function enlazada(s: Situacion, modelo: Modelo, ficha: Ficha, historial: Ocupacion[], actual: Ocupacion): Situacion {
  if (!s.atendido || !s.gesto!.empieza) return s;
  const previa = historial[cuantos(historial, (e) => e.inicio_s < actual.inicio_s) - 1];
  if (previa?.persona !== actual.persona || actual.inicio_s - previa.fin_s >= 1e-6) return s;
  const desde = sitioEn(modelo, ficha, historial, previa.fin_s - 1e-3, previa);
  return { ...s, desde, gesto: { ...s.gesto!, a: { ...s.gesto!.a, en: "desde" } } };
}

/**
 * Mandos del puesto en el instante `t`. La fase detenida por una avería conserva su avance. `modelo` es el de la planta,
 * con los sólidos de `piezas` si interesa lo que hacen los útiles.
 */
export function situacion(modelo: Modelo | Planta, ficha: Ficha, historial: Ocupacion[], t: Segundos, actual?: Ocupacion): Situacion {
  const prepara = actual?.tipo === "fases" && !actual.fase;
  const fase = !prepara && faseEn(historial, t);
  const s: Situacion = { t, atendido: actual?.tipo === "fases" && actual.persona != null, presente: false, cierre: 1, apertura: 0, elevacion: 0, bobinas: 0, bobinas_s: 0 };
  if (!fase) {
    Object.assign(s, { cierre_i: 1, cierre_d: 1, JA_suelto: 1, carro_dentro: 1 });
    // El horno que espera su primera cesta del turno la recibe abierto y con el carro fuera.
    if (ficha.puesto?.carretilla_mm && historial.find((e) => e.tipo === "fases")?.fase === 1)
      Object.assign(s, { cierre: 0, carro_dentro: 0 });
    return prepara
      ? enlazada(
          { ...s, gesto: preparacion(t - actual.inicio_s, actual.intervencion, actual.con_ajuste) },
          modelo,
          ficha,
          historial,
          actual,
        )
      : s;
  }
  const { hecho, total } = fase,
    { operacion, fase: n } = fase.e,
    { fases } = modelo.ruta[operacion];
  const g = gesto(ficha, operacion, fases, n, hecho, total);
  const mando = (k: string) => pasoCorto([g.a.mandos[k] ?? 0], [g.b.mandos[k] ?? 0], g.u)[0];
  const acabado =
    hecho >= total && n === fases.length && actual?.tipo !== "bloqueos" && !continua(modelo.ruta, operacion);
  const proceso = "piezas" in modelo ? procesoEn(modelo, fase) : null;
  Object.assign(s, { avance: fase, proceso, giro: proceso?.giro, giro_util: proceso?.vueltas_util, lavado: lavado(fases[n - 1].nombre, hecho, total) });
  for (const k of Object.keys(g.b.mandos)) Reflect.set(s, k, mando(k));
  s.apertura = Math.max(mando("puerta"), mando("puerta_s"));
  Object.assign(s, {
    operacion,
    gesto: g,
    cierre: 1 - s.apertura,
    cierre_i: 1 - mando("puerta_i"),
    cierre_d: 1 - mando("puerta_d"),
    JA_suelto: 1 - mando("JA"),
    carro_dentro: 1 - mando("carro"),
    presente: !acabado && g.b.piezas[0] !== null,
  });
  if (ficha.husillo_mm) {
    s.ciclo =
      operacion === "TAP-01" ? cicloTapa(modelo, n, hecho, total) : cicloCulata(operacion.split("+").map((op) => CORTES[op].nombre!), fases, n, hecho, total);
    s.acceso = Math.max(s.acceso!, s.ciclo!.regreso!);
  }
  return enlazada(s, modelo, ficha, historial, actual!);
}

// En un banco de dos familias, la persona se pone delante de su pieza. Un banco no tiene panel y se prepara desde la pantalla.
const sitiosDe = (ficha: Ficha, s: Situacion): Sitios => {
  const { sitios } = ficha.puesto ?? {};
  return { panel: sitios?.pantalla, ...sitios, ...piezas(ficha, s)[0]?.sitios, desde: s.desde! };
};
// Dónde está de pie quien atiende el puesto.
export function sitioEn(modelo: Modelo, ficha: Ficha, historial: Ocupacion[], t: Segundos, actual: Ocupacion): number[] {
  const s = situacion(modelo, ficha, historial, t, actual);
  const sitios: Sitios = sitiosDe(ficha, s),
    { a, b, u } = s.gesto!;
  return pasoCorto(sitios[a.en!], sitios[b.en!], u);
}

// Matriz por columnas del movimiento acumulado.
function mover(movimientos: Movimiento[], s: Mandos) {
  let m = IDENTIDAD;
  for (const {
    mando,
    entre,
    desplaza_mm,
    eje,
    centro_mm,
    vueltas,
    giro_grados,
    estira,
  } of movimientos) {
    const u = entre
      ? limitar(((s as Record<string, number>)[mando] - entre[0]) / (entre[1] - entre[0]))
      : (s as Record<string, number>)[mando];
    if (!u) continue;
    m = producto(
      desplaza_mm
        ? desplazar(desplaza_mm.map((v) => v * u))
        : estira
          ? estirar(2, estira.desde_mm, 1 + (estira.veces - 1) * u)
          : girar(
            eje,
            centro_mm,
            (vueltas ? vueltas * 2 * Math.PI : (giro_grados * Math.PI) / 180) *
              u,
          ),
      m,
    );
  }
  return m;
}
const desplazar = ([x, y, z]: number[]) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];
// Alarga un tramo de cadena o un brazo telescópico a lo largo de un eje, desde una cota fija.
const estirar = (eje: number, desde: number, k: number) =>
  IDENTIDAD.map((v, i) => (i === 5 * eje ? k : i === 12 + eje ? desde * (1 - k) : v));
// Inversa de un giro con desplazamiento.
function inversa(m: Matriz) {
  const r = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, 0, 0, 0, 1];
  return producto(r, desplazar([-m[12], -m[13], -m[14]]));
}
export const aplicar = (m: Matriz, [x, y, z]: number[]) =>
  [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
// Las dos son movimientos: su última fila es siempre 0, 0, 0, 1.
function producto(a: Matriz, b: Matriz) {
  const r = new Array<number>(16);
  for (let j = 0; j < 16; j += 4) {
    const x = b[j], y = b[j + 1], z = b[j + 2], w = b[j + 3];
    for (let i = 0; i < 3; i++) r[j + i] = a[i] * x + a[4 + i] * y + a[8 + i] * z + a[12 + i] * w;
    r[j + 3] = w;
  }
  return r;
}
function girar([x, y, z]: number[], c: number[], angulo: number) {
  const cos = Math.cos(angulo),
    sen = Math.sin(angulo),
    k = 1 - cos;
  const r = [
    [k * x * x + cos, k * x * y + sen * z, k * x * z - sen * y],
    [k * x * y - sen * z, k * y * y + cos, k * y * z + sen * x],
    [k * x * z + sen * y, k * y * z - sen * x, k * z * z + cos],
  ];
  const t = c.map(
    (v, i) => v - r[0][i] * c[0] - r[1][i] * c[1] - r[2][i] * c[2],
  );
  return [...r[0], 0, ...r[1], 0, ...r[2], 0, ...t, 1];
}

// Posición de un útil cuyo origen no es el de la máquina.
const situar = (lugar: Lugar | undefined) =>
  lugar
    ? [
        ...girar(
          [0, 0, 1],
          [0, 0, 0],
          (lugar.giro_grados * Math.PI) / 180,
        ).slice(0, 12),
        ...lugar.desplaza_mm,
        1,
      ]
    : IDENTIDAD;

const compatible = (x: { operaciones?: string[] }, operaciones: string[]) =>
  !x.operaciones || x.operaciones.some((op) => operaciones.includes(op));
export const amarres = (ficha: Ficha, operaciones: string[]) =>
  (ficha.amarres ?? []).filter((a) => compatible(a, operaciones));
// Equipo esquemático del puesto, dibujado sin CAD.
export const anexos = (ficha: Ficha, operaciones: string[]) =>
  (ficha.anexos ?? []).filter((a) => compatible(a, operaciones));

const EJE_X = [1, 0, 0],
  EJE_Z = [0, 0, 1],
  ORIGEN = [0, 0, 0];
export const giroX = (grados: number) => girar(EJE_X, ORIGEN, (grados * Math.PI) / 180);
const giroZ = (grados: number) => girar(EJE_Z, ORIGEN, (grados * Math.PI) / 180);
// Lleva el centro de la pieza a un lugar. `giro` es hacia dónde queda su lado largo.
const colocada = ([x, y, z, giro]: number[], { centro_mm, giro_grados = 0 }: Pieza) =>
  producto(desplazar([x, y, z]), producto(giroZ(giro - giro_grados), desplazar(centro_mm.map((v) => -v))));

const piezas = (ficha: Ficha, s: Situacion) =>
  (ficha.piezas ?? []).filter((p) => compatible(p, [s.operacion!]));

const contactosDe = new WeakMap<Pieza, Map<string, Puntos>>();
// Puntos de la pieza que toca la persona, según sus medidas y los cuartos de vuelta que lleva dados en el divisor.
function puntosPieza(pieza: Pieza, nodo: string, cuartos: number) {
  const suyos = contactosDe.getOrInsertComputed(pieza, () => new Map());
  return suyos.getOrInsertComputed(nodo + "/" + cuartos, () => calcularPuntos(pieza, nodo, cuartos));
}
function calcularPuntos({ centro_mm, medio_mm, giro_grados = 0, agarre_mm }: Pieza, nodo: string, cuartos: number) {
  const [a, b, c] = cuartos % 2 ? [medio_mm[0], medio_mm[2], medio_mm[1]] : medio_mm;
  const [ga, gb, gc] = agarre_mm ?? [a + 12, 0.8 * b, 0];
  const giro = cuartos ? girar(EJE_X, ORIGEN, (-cuartos * Math.PI) / 2) : giroZ(giro_grados);
  const xyz = (p: number[]) => aplicar(producto(desplazar(centro_mm), giro), p);
  const lista = (nombre: string, n: number, p: (x: number) => number[]) =>
    Array.from({ length: n }, (_, k) => [`${nombre}_${k + 1}`, p(n > 1 ? (2 * k) / (n - 1) - 1 : 0)]);
  return Object.fromEntries(
    [
      ["pieza", [0, 0, 0]],
      ["pieza_i", [-ga, -gb, gc]],
      ["pieza_d", [ga, -gb, gc]],
      // Agarre por los lados, cerca de un extremo.
      ["canto_i", [-0.64 * a, b, 0]],
      ["canto_d", [-0.64 * a, -b, 0]],
      ["soplado", [0, -0.5 * b, c + 170]],
      ["sujeta", [-0.75 * a, -b, c]],
      ...lista("medida", 3, (x) => [0.4 * a * x + 40, -0.5 * b, c + 44]),
      ...lista("borde", 4, (x) => [0.8 * a * x, -b, c + 10]),
      ...lista("boca", 7, (x) => [0.7 * a * x, (x > 0 ? -0.5 : -0.75) * b, c + 60]),
    ].map(([nombre, p]) => [nombre, { nodo, xyz: xyz(p as number[]) }]),
  );
}

const ALTO_SOBRE_MM = 130;
/** Centro de la pieza en cada lugar con nombre. `asiento` es la pose de su sitio en la máquina. */
function lugares({ puesto }: Ficha, pieza: Pieza, i: number, asiento: Matriz, en?: number[] | null) {
  const centro = aplicar(asiento, pieza.centro_mm),
    { giro_grados = 0, medio_mm } = pieza,
    { portico } = puesto;
  const [x, y, z] = centro;
  // El pórtico no sigue a la pieza cuando la máquina la mueve.
  const [px, py, pz] = portico ? pieza.centro_mm : centro;
  const fijos: Sitios = {
    asiento: [x, y, z],
    sobre: [x, y, z + ALTO_SOBRE_MM],
    ...(portico && {
      cuna: [px, portico.y_mm, pz],
      sobre_cuna: [px, portico.y_mm, pz + portico.alto_mm],
      sobre_asiento: [px, py, pz + portico.alto_mm],
      colgada: [px, portico.cuna === false ? py : portico.y_mm, pz + 420],
    }),
    ...(puesto.colgada_mm && { colgada: [x, y, z + puesto.colgada_mm] }),
  };
  return (nombre: string) => {
    if (nombre === "brazos") return [...delCuerpo(en!, puesto.brazos_mm), en![2]];
    const sale = nombre.endsWith("_s");
    const lugar = fijos[sale ? nombre.slice(0, -2) : nombre];
    if (lugar) return [...lugar.map((v, i) => v + (sale ? (portico.salida_mm?.[i] ?? 0) : 0)), giro_grados];
    const sitio = pieza.sitios_pieza?.[nombre] ?? puesto.sitios_pieza[nombre];
    const [sx, sy, sz, giro] = (Array.isArray(sitio[i]) ? sitio[i] : sitio) as number[];
    return [sx, sy, sz + medio_mm[2], giro];
  };
}

const SIN_MOVIMIENTOS: Movimiento[] = [];
const porNodo = new WeakMap<Movimiento[], Map<string, Movimiento[]>>();
/** Movimientos que llevan a cada nodo, en el orden de la ficha. */
const movimientosDe = (movimientos = SIN_MOVIMIENTOS) =>
  porNodo.getOrInsertComputed(movimientos, () => {
    const nodos = new Set(movimientos.flatMap((m) => m.nodos));
    return new Map([...nodos].map((n) => [n, movimientos.filter((m) => m.nodos.includes(n))]));
  });
const movida = ({ movimientos }: Pick<Ficha, "movimientos">, nodo: string, mandos: Mandos) => mover(movimientosDe(movimientos).get(nodo) ?? SIN_MOVIMIENTOS, mandos);

/** Pose de cada nodo móvil de una ficha con unos mandos. */
export function posesDe({ movimientos }: Ficha, mandos: Mandos) {
  const poses: Record<string, Matriz> = {};
  for (const [nodo, suyos] of movimientosDe(movimientos)) if (nodo !== "amarre") poses[nodo] = mover(suyos, mandos);
  return poses;
}

// Pieza en su asiento a partir del STEP: `step_grados` es su giro sobre X y después sobre Z.
const delStep = ({ centro_mm, step_grados: [x, z] }: Pieza, { centro }: Solido) =>
  producto(desplazar(centro_mm), producto(giroZ(z), producto(giroX(x), desplazar(centro.map((v) => -v)))));
// Giro del divisor que pone hacia el útil lo que en la pieza queda a `A` grados.
const divisor = ({ step_grados: [x, z] }: Pieza, A: number) => (z ? x - A : A - x);

/** Giro del divisor de un amarre de culata. Sin operación en marcha queda como se atiende. */
export const indexado = ({ piezas: [pieza], indexado_reposo = 0 }: Ficha, proceso: Proceso | null | undefined) =>
  proceso && pieza.step_grados ? divisor(pieza, proceso.A!) : indexado_reposo;
/** Punta de la herramienta sobre un amarre de culata, con la mesa en su origen, y la pieza que trabaja. */
export function sobreAmarre(suya: Ficha, proceso: Proceso) {
  const [pieza] = suya.piezas,
    step = delStep(pieza, proceso.solido);
  const en = (A: number) => producto(movida(suya, pieza.nodo, { indexado: divisor(pieza, A) }), step);
  return { punta: apuntar(proceso, ({ A, p }) => aplicar(en(A!), p!)), pieza: en(proceso.A!) };
}

const LARGO_UTIL_MM = 190;
// La mesa lleva cada punto del proceso bajo el husillo y el cabezal baja la punta a su cota.
function ejesLagun(ficha: Ficha, suya: Ficha, { acceso, ciclo, proceso }: Situacion) {
  const [hx, hy, hz] = ficha.husillo_mm,
    [cx, cy, cz] = suya.cero_mm,
    [x, y, z] = ciclo!.pose?.xyz ?? ORIGEN;
  // La receta de la tapa se da desde su cero, con Y y Z al revés.
  const [px, py, pz] = proceso ? sobreAmarre(suya, proceso).punta : [cx + x, cy - y, cz - z];
  const trabajo = 1 - acceso!;
  return {
    mesa_x: trabajo * (hx - px),
    mesa_y: trabajo * (hy - py) + acceso! * ficha.acceso_mm,
    cabezal_z: trabajo * ciclo!.altura * (pz + LARGO_UTIL_MM - hz),
  };
}

const SIN_ALCANCE_MM = 10,
  SUELTA_LUNETA = 0.2;
// Carros de las máquinas en las que gira el cigüeñal. Cada útil va por X y por la dirección en la que toca la pieza.
// Una luneta que corre por las mismas guías no tiene radio. La que está fija se retira de la zona en la que estorba.
function ejesTorno({ utiles, movimientos, piezas: [pieza] }: Ficha, { solido, giro }: Proceso, e: Estado) {
  const step = producto(movida({ movimientos }, pieza.nodo, { giro }), delStep(pieza, solido));
  const [medio, y, z] = aplicar(step, e.rasgo.centro),
    [, cy, cz] = pieza.centro_mm;
  // Trabaja el útil que alcanza la mitad de la superficie, o el que se queda más cerca.
  const ceder = ({ alcance_mm: [min, max] = [-Infinity, Infinity] }: Pick<Util, "alcance_mm">, v: number) => Math.max(min, Math.min(max, v));
  const lejos = (q: Util) => Math.abs(medio - ceder(q, medio));
  const trabaja = utiles.filter((q) => q.radio_mm !== undefined).reduce((p, q) => (lejos(q) < lejos(p) ? q : p));
  const [x] = aplicar(step, [encajar(solido, e, trabaja.ancho_mm), ...e.rasgo.centro.slice(1)]);
  const hasta = ceder(trabaja, x),
    dx = hasta - trabaja.punta_mm[0];
  // Donde no llega, espera fuera de la pieza.
  const retirada = Math.max(e.retirada, limitar(Math.abs(x - hasta) / SIN_ALCANCE_MM));
  return Object.fromEntries(
    utiles.flatMap((q) => {
      if (q.estorba_mm) return [[q.mando + "_r", Number(ceder({ alcance_mm: q.estorba_mm }, medio) === medio)]];
      // Lo que va por las mismas guías solo se mueve si el útil va hacia ello, y lo hace a la vez.
      const suyo = q === trabaja,
        va = suyo || (q.punta_mm[0] - trabaja.punta_mm[0]) * dx > 0 ? dx : 0;
      let r = 0;
      if (suyo) {
        const [, uy, uz] = q.punta_mm,
          [, hy, hz] = q.hacia,
          desde = (a: number, b: number) => (a - cy) * hy + (b - cz) * hz;
        r = separacion({ ...e, retirada }, q.radio_mm!, desde(y, z), (y - cy) * hz - (z - cz) * hy, solido.libre_mm) - desde(uy, uz);
      } else if (q.radio_mm === undefined) r = Number(va !== 0);
      return [[q.mando + "_x", va], [q.mando + "_r", r]];
    }),
  );
}
// Carros y mesa del centro de taladrado. La broca entra por -Y, y la pieza le ofrece la boca con sus dos giros.
function ejesTaladro({ utiles: [{ punta_mm }], movimientos, piezas: [pieza] }: Ficha, { solido }: Proceso, e: Estado) {
  const step = delStep(pieza, solido),
    indexado = divisor(pieza, e.A!) - 90;
  const fija = producto(movida({ movimientos }, pieza.nodo, { indexado }), step);
  const [o, q] = [ORIGEN, e.eje!].map((p) => aplicar(fija, p));
  const mesa = (Math.atan2(q[0] - o[0], q[1] - o[1]) * 180) / Math.PI;
  const p = aplicar(producto(movida({ movimientos }, pieza.nodo, { indexado, mesa }), step), e.p!);
  return { indexado, mesa, ...Object.fromEntries(["x", "y", "z"].map((k, i) => ["broca_" + k, p[i] - punta_mm[i]])) };
}
// Mandos de los carros en el instante del proceso. En reposo valen cero.
function ejesProceso(ficha: Ficha, { proceso }: Situacion) {
  if (!ficha.utiles || !proceso) return {};
  const { a, b, u } = proceso;
  const [de, hasta] = [a, b].map((e): Record<string, number> => (e ? (e.p ? ejesTaladro : ejesTorno)(ficha, proceso, e) : {}));
  const mandos: Record<string, number> = {};
  let v = u,
    luneta;
  if ((de.luneta_x ?? 0) !== (hasta.luneta_x ?? 0)) {
    // La luneta suelta antes de que los carros se muevan y vuelve a sujetar cuando paran.
    const ini = de.luneta_r ? 0 : SUELTA_LUNETA,
      fin = hasta.luneta_r ? 1 : 1 - SUELTA_LUNETA;
    v = suave(limitar((u - ini) / (fin - ini)));
    luneta = Math.min(1, ini ? u / ini : 1, fin < 1 ? (1 - u) / (1 - fin) : 1);
  }
  for (const k of Object.keys({ ...de, ...hasta })) mandos[k] = (de[k] ?? 0) + ((hasta[k] ?? 0) - (de[k] ?? 0)) * v;
  if (luneta !== undefined) mandos.luneta_r = luneta;
  const giro = Math.max(...["indexado", "mesa"].map((k) => Math.abs((hasta[k] ?? 0) - (de[k] ?? 0))));
  if (giro) mandos.broca_y += aparta(giro, u);
  return mandos;
}

// Herramientas y doble brazo de la Lagun.
// De las que se cambian por otra igual hay un repuesto.
export const FRESAS = Object.values(CORTES).filter((u): u is typeof u & { nombre: string; fresa: number } => !!u.nombre && !!u.fresa);
const HERRAMIENTAS = ["mandrinado", "fresa", ...FRESAS.map((u) => u.nombre), ...["mandrinado", FRESAS[0].nombre].map((n) => n + " de repuesto")];
const LIBRE = { altura: 1, herramienta: { sale: "mandrinado", entra: "mandrinado", cambio: 1 } };
function cambiador({ altura, herramienta: { sale, entra, cambio } }: Ciclo = LIBRE, cabezal: Matriz) {
  const { giro, vuelta, baja } = dobleBrazo(cambio);
  const cambiando = cambio > 0 && cambio < 1;
  const eje = (grados: number) =>
    producto(desplazar([0, 0, -baja]), girar(EJE_Z, BRAZO.centro, (grados * Math.PI) / 180));
  const poses: Nodos = Object.fromEntries(HERRAMIENTAS.map((n) => [n, null]));
  poses["Doble brazo"] = altura < 1 ? eje(giro) : null;
  if (cambiando) poses[entra === sale ? entra + " de repuesto" : entra] = eje(vuelta + 180);
  poses[cambio >= 1 ? entra : sale] = cambiando ? eje(vuelta) : cabezal;
  return poses;
}

// Pórtico esquemático: el mástil sube y baja, y el brazo telescópico entra en la máquina con la pinza.
function cargador({ cenital, cuna, columna = "izquierda", salida_mm, dedos = "Dedos" }: Portico, base: Matriz, pinza: number[], z: number) {
  const [x, y, alto] = aplicar(inversa(base), pinza);
  const enMastil = [x, cenital ? y : 0, alto],
    enPinza = desplazar([x, y, alto]);
  const si = (visible: unknown, pose = IDENTIDAD) => (visible ? pose : null);
  const pie = estirar(2, 0, (z - 120) / 1000),
    apoyos = desplazar([0, 0, z]);
  return {
    "Columna izquierda": si(columna === "izquierda"),
    "Columna derecha": si(columna === "derecha"),
    "Columna retirada": si(columna === "retirada"),
    Viga: si(!cenital),
    Carro: si(!cenital, desplazar([x, 0, 0])),
    "Viga cenital": si(cenital),
    "Carro cenital": si(cenital, desplazar([0, y, 0])),
    Prolongación: si(salida_mm),
    "Pie de la cuna": si(cuna !== false, pie),
    "Apoyos de la cuna": si(cuna !== false, apoyos),
    "Pie de la cuna de salida": si(salida_mm, pie),
    "Apoyos de la cuna de salida": si(salida_mm, apoyos),
    Mástil: desplazar(enMastil),
    "Brazo telescópico": cenital || y < 1 ? null : producto(desplazar([x, 0, alto]), estirar(1, 0, y / 1000)),
    Pinza: enPinza,
    Dedos: si(dedos === "Dedos", enPinza),
    "Dedos estrechos": si(dedos === "Dedos estrechos", enPinza),
  };
}

// Gancho de la pluma en un lugar dado por giro, radio y altura.
function pluma([giro, radio, alto]: number[], techo: number) {
  const brazo = giroZ(giro);
  const en = (z: number) => producto(brazo, desplazar([radio, 0, z]));
  return {
    Brazo: brazo,
    Polipasto: en(0),
    Cable: producto(en(alto), estirar(2, 0, (techo - alto) / 1000)),
    Gancho: en(alto),
  };
}
const enGancho = ([giro, radio, alto]: number[]) => aplicar(giroZ(giro), [radio, 0, alto]);

// Cómo se toma cada punto por el principio de su nombre, y cada útil de mano. Lo que falta se toca con la mano abierta.
const TOMA: Record<string, Mano> = {
  reposo: "suelta", pieza: "sostiene", canto: "sostiene", tirador: "empuna", botonera: "empuna", puerta: "empuna",
  carro: "agarra", marco: "agarra", eslinga: "agarra", valvula: "agarra", toma: "agarra", esquina: "agarra", abatible: "agarra",
  marcha: "pulsa", cesta: "pulsa", teclado: "teclea", bandeja: "pinza",
};
const EMPUNA: Record<string, Mano> = { "Pistola de soplado": "dispara", Comparador: "reloj", "Lima neumática": "guia", Sonda: "pinza" };
const agarreDe = (nombre: string, util?: string | null) => AGARRES[(util && EMPUNA[util]) || TOMA[nombre.split("_")[0]] || "apoya"];

/** Postura de quien atiende el puesto, con las manos en lo que toca. */
function postura(sitios: Sitios, puntos: Puntos, piezas: Puntos[], s: Situacion, poseDe: (n: string) => Matriz) {
  const { a, b, u, vaiven } = s.gesto!;
  const [en, hacia] = [sitios[a.en!], sitios[b.en!]];
  const sitio = pasoCorto(en, hacia, u);
  const punto = ({ cual }: Accion, nombre: string, lado?: string) => {
    if (nombre === "reposo") return suelta(sitio, lado === "i" ? 1 : -1);
    const { nodo, xyz } = puntos[nombre] ?? piezas[cual]?.[nombre] ?? puntos.centro;
    return nodo ? aplicar(poseDe(nodo), xyz) : xyz;
  };
  const manos = [
    pasoCorto(punto(a, a.izq, "i"), punto(b, b.izq, "i"), u),
    pasoCorto(punto(a, a.der, "d"), punto(b, b.der, "d"), u),
  ];
  if (vaiven) manos[1] = manos[1].map((v, i) => v + vaiven[i]);
  const ver = (e: Accion) => (e.mira ? punto(e, e.mira) : delCuerpo(sitio, [0, 1200, 1150]));
  return {
    sitio,
    pies: pasos(en, hacia, u),
    manos,
    agarre: [entreAgarres(agarreDe(a.izq), agarreDe(b.izq), u), entreAgarres(agarreDe(a.der, a.util), agarreDe(b.der, b.util), u)],
    mira: pasoCorto(ver(a), ver(b), u),
    inclina: pasoCorto([a.inclina], [b.inclina], u)[0],
    ladea: pasoCorto([a.ladea], [b.ladea], u)[0],
    util: b.util ? { nodo: b.util, pose: producto(desplazar(manos[1]), giroZ(sitio[2])) } : null,
  };
}

/**
 * Partes del puesto con la pose de sus nodos móviles y postura de quien lo atiende. Una pose nula oculta el nodo o el
 * modelo. La de cada nodo es relativa a la base de su modelo.
 */
export function puesto(fichas: Fichas, modelo: string, operaciones: string[], s: Situacion) {
  const ficha = fichas[modelo];
  const g = s.gesto!;
  const marco = Math.round(s.marco ?? 0);
  const montado = (a: Amarre) => (a.marco === undefined || a.marco === marco) && (!a.con_pieza || s.presente);
  const montados = amarres(ficha, operaciones);
  const mandos = {
    ...s,
    ...(s.ciclo ? ejesLagun(ficha, fichas[montados.find(montado)!.modelo], s) : ejesProceso(ficha, s)),
  };
  // El divisor es de cada amarre y los carros, de la máquina.
  const mandosDe = (suya: Ficha) => (suya === ficha || !suya.piezas ? mandos : { ...mandos, indexado: indexado(suya, s.proceso) });
  const pose = (suya: Ficha, nodo: string) => movida(suya, nodo, mandosDe(suya));
  const poses = (suya: Ficha): Nodos => posesDe(suya, mandosDe(suya));
  const { puntos: propios_ } = ficha.puesto ?? {};
  // Un banco no tiene mando de marcha y se prepara con el teclado.
  const contactos: Puntos[] = [];
  const puntos: Puntos = { centro: { xyz: ficha.puesto?.mira_mm }, marcha: propios_?.teclado_d, ...propios_ },
    // Pose de lo que tocan las manos y no es un nodo de la máquina.
    sueltos: Record<string, Matriz> = {};
  const sitios = sitiosDe(ficha, s);
  let pinza: number[] | null = null;
  // Coloca las piezas de un modelo situado en `base`.
  function poner(suya: Ficha, nodos: Nodos, base: Matriz) {
    for (const { nodo } of suya.piezas ?? []) nodos[nodo] = null;
    if (!s.presente) return;
    const { a, b, u } = g;
    const en = b.en ? pasoCorto(sitios[a.en!], sitios[b.en!], u) : null;
    piezas(suya, s).forEach((p, i) => {
      const asiento = producto(base, pose(suya, p.nodo));
      const lugar = lugares(ficha, p, i, asiento, en);
      // Si una avería corta el gesto, lo que iba en las manos espera en su último apoyo. Lo del pórtico sigue colgado.
      const enManos = a.piezas[i] !== a.apoyos[i] && u < 1;
      const [de, hasta] = s.atendido ? [a.piezas[i], b.piezas[i]] : [a.apoyos[i], (enManos ? a : b).apoyos[i]];
      const puesta =
        de === "asiento" && hasta === "asiento" ? asiento : colocada(pasoCorto(lugar((de ?? hasta)!), lugar(hasta!), u), p);
      nodos[p.nodo] = producto(inversa(base), puesta);
      sueltos["pieza " + i] = puesta;
      if (i === b.cual) sueltos.pieza = puesta;
      // La culata girada en el divisor vuelve a tener arriba otra cara.
      contactos[i] = puntosPieza(p, "pieza " + i, p.volcada ? Math.round(mandosDe(suya).indexado! / 90) : 0);
      if (i !== b.cual) return;
      const agarra = (e: Accion, pieza: string | null) => lugar(e.pinza === "pieza" ? pieza! : e.pinza);
      if (ficha.puesto.portico) pinza = pasoCorto(agarra(a, de), agarra(b, hasta), u).slice(0, 3);
    });
  }
  const nodos = poses(ficha);
  for (const d of ficha.dotacion ?? [])
    if (!compatible(d, operaciones)) nodos[d.nodo] = null;
  for (const u of s.operacion ? (ficha.utillaje ?? []) : [])
    if (!compatible(u, [s.operacion!])) for (const nodo of u.nodos) nodos[nodo] = null;
  poner(ficha, nodos, IDENTIDAD);
  const partes: { modelo: string; base: Matriz | null; nodos: Nodos }[] = [{ modelo, base: IDENTIDAD, nodos }];

  const jib = anexos(ficha, operaciones).find((a) => a.modelo === "pluma-ligera");
  const gancho = jib && (g ? pasoCorto(jib!.lugares[g.a.pluma], jib!.lugares[g.b.pluma], g.u) : jib!.lugares.peana);
  for (const a of montados) {
    const suya = fichas[a.modelo],
      puesta = montado(a),
      base = producto(pose(ficha, "amarre"), situar(a.lugar)),
      propios = poses(suya);
    if (puesta) {
      poner(suya, propios, base);
      Object.assign(puntos, suya.puntos);
      sueltos.amarre = base;
    } else if (suya.cuelga) {
      // El marco superior va colgado de la pluma, o espera en su peana, hasta que queda puesto.
      const [x, y, z] = enGancho(gancho!).map((v, i) => v - enGancho(jib!.lugares.puesto)[i]);
      sueltos.marco = desplazar([x, y + ficha.acceso_mm, z]);
      for (const nodo of [...Object.keys(propios), ...suya.cuelga.fijos])
        propios[nodo] = suya.cuelga.nodos.includes(nodo)
          ? producto(inversa(base), producto(sueltos.marco, propios[nodo]!))
          : null;
    }
    if (suya.cuelga) {
      sueltos.marco ??= base;
      Object.assign(puntos, suya.cuelga.puntos);
    }
    partes.push({ modelo: a.modelo, base: puesta || suya.cuelga ? base : null, nodos: propios });
  }
  const persona = s.atendido && g.b.en ? postura(sitios, puntos, contactos, s, (n) => sueltos[n] ?? nodos[n]) : null;
  for (const { modelo: id, lugar, nodos: suyos_ } of anexos(ficha, operaciones)) {
    const base = situar(lugar);
    let suyos: Nodos = {};
    // Lo que va montado en un carro de la máquina se mueve con él.
    if (suyos_) suyos = Object.fromEntries(Object.entries(suyos_).map(([n, carro]) => [n, pose(ficha, carro)]));
    if (id === "cambio-lagun") {
      const cabezal = producto(desplazar([0, 0, mandos.cabezal_z ?? 0]), girar(EJE_Z, ficha.husillo_mm, 2 * Math.PI * (s.giro_util ?? 0)));
      suyos = cambiador(s.ciclo, cabezal);
    }
    if (id === "pluma-ligera") suyos = pluma(gancho!, jib!.techo_mm);
    if (id === "cargador-portico") {
      const [p] = ficha.piezas;
      pinza ??= lugares(ficha, p, 0, IDENTIDAD)("colgada").slice(0, 3);
      suyos = cargador(ficha.puesto.portico, base, pinza, p.centro_mm[2]);
    }
    if (id === "utiles-de-mano")
      for (const nodo of UTILES)
        suyos[nodo] = persona?.util?.nodo === nodo ? persona.util.pose : null;
    partes.push({ modelo: id, base, nodos: suyos });
  }
  return { partes, persona };
}
