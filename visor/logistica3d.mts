import type { Recinto, Lugar } from "./carretillas.mjs";
import type { Objeto, Segundos } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import type { Vehiculo } from "./vehiculos.mjs";
type Camion = NonNullable<ReturnType<typeof enPatio>>;
type Carretilla = ReturnType<ReturnType<typeof carretillas>["enLinea"]>;
type Centros = Record<string, number[]>;
export type Ejes = Record<string, Record<string, Centros>>;
type Posicion = Pick<Lugar, "x" | "y"> & Partial<Lugar>;
type Carga = Lugar & { viaja?: boolean; pasillo?: number | false };
type Partes = Record<string, T.Matrix4 | null>;
interface Campo { orto?: boolean; fachada?: boolean; ojo?: T.Vector3; ve(centro: T.Vector3, radio: number): boolean }
// Almacenes, muelles y patio para Omniverse. Solo hay nodos con su modelo y su pose: la malla la carga la aplicación.
import * as T from "three";
import { carretillas } from "./carretillas.mjs";
import { clase, filas, historia } from "./logistica.mjs";
import { enCaja, enPatio, modulos } from "./patio.mjs";
import { AGARRES, esqueleto } from "./personas.mjs";
import { exigir } from "./turno.mjs";
import { HORQUILLAS_M } from "./vehiculos.mjs";
import { figura, personaje } from "./personajes.mjs";

const SUBE_M = 0.12; // elevación del AGV de taller
const ALTO_BASTIDOR_M = 1.45;
const BORDILLO_M = 0.15; // la isleta sobre el patio
const PLUMA_ABIERTA = 85; // grados
const EJE_PLUMA = [0, 0, 0.9];
const HOJA_M = 3.2; // recorrido vertical de la puerta de muelle
const GRADO = Math.PI / 180;
const CUADROS = 4; // los que la aplicación puede llevar de retraso
const ESPERA_A_BORDO_S = 120; // en las paradas más largas se dibuja la carretilla sin conductor

const trasladar = (x: number, y: number, z: number) => new T.Matrix4().makeTranslation(x, y, z);
/** Giro alrededor de un punto del modelo. */
const girar = (eje: "Y" | "Z", a: number, [x, y, z]: number[]) =>
  trasladar(x, y, z).multiply(new T.Matrix4()[`makeRotation${eje}`](a)).multiply(trasladar(-x, -y, -z));

// Partes que se mueven y su punto de giro, en metros del modelo: X hacia delante y Z hacia arriba.
const PARTES = {
  Tractora: (p: Camion, centros: Centros) => {
    const partes: Partes = { Cuerpo: null };
    for (const [nombre, centro] of Object.entries(centros)) {
      const rueda = girar("Y", p.ruedas, centro);
      partes[nombre] = nombre === "EjeMotriz" ? rueda : girar("Z", p.direccion, centro).multiply(rueda);
    }
    return partes;
  },
  Retractil: ({ z, r }: Carretilla) => ({
    Cuerpo: null,
    Mastil: trasladar(r, 0, 0),
    Tramo2: trasladar(r, 0, Math.max(0, z - 1.2) / 2),
    Tramo3: trasladar(r, 0, Math.max(0, z - 1.2)),
    Horquillas: trasladar(r, 0, z),
  }),
  Contrapesada: ({ z }: Carretilla) => ({
    Cuerpo: null,
    RuedasD: null,
    RuedasT: null,
    Mastil: null,
    Tramo2: trasladar(0, 0, Math.max(0, z - 0.9)),
    Horquillas: trasladar(0, 0, z),
  }),
};
export const MODELO: Record<string, string> = { retractil: "Retractil", contrapesada: "Contrapesada" };
// Postura de quien conduce, en milímetros del modelo. En la retráctil va sentado de lado, con la palanca del mástil a la derecha.
export const AL_MANDO = {
  contrapesada: {
    sitio: [-300, 0, -90],
    alto: 1200,
    pies: [[110, 110, 580, -90], [110, -110, 580, -90]],
    manos: [[165, 120, 1290], [165, -120, 1290]],
    agarre: [AGARRES.agarra, AGARRES.agarra],
    mira: [4000, 0, 1000],
  },
  retractil: {
    sitio: [-575, 330, 180],
    alto: 780,
    pies: [[-465, -120, 300, 180], [-685, -120, 300, 180]],
    manos: [[-250, -120, 1120], [-700, -60, 950]],
    agarre: [AGARRES.agarra, AGARRES.agarra],
    mira: [1500, -1800, 900],
  },
};
const PONER_EN_PIE = new T.Matrix4().makeRotationX(Math.PI / 2);

/** Apertura de cada barrera, de 0 a 1. Sube cuando llega un camión y baja cuando ha pasado entero. */
export function barreras(camiones: Iterable<Camion>, sitios: Recinto["cierre"]["barreras"], enganche: number) {
  const abiertas = Object.fromEntries(Object.keys(sitios).map((nombre) => [nombre, 0]));
  for (const p of camiones) {
    const nombre = p.fase === "salida" ? "Salida" : "Entrada";
    const linea = sitios[nombre][1];
    const morro = p.y + 5 * Math.sin(p.tractora), cola = enCaja(p, [-12.1, 0, 0], enganche).y;
    const lejos = Math.max(Math.min(morro, cola) - linea, linea - Math.max(morro, cola), 0);
    const u = Math.max(0, Math.min(1, (8 - lejos) / 6));
    abiertas[nombre] = Math.max(abiertas[nombre], u * u * (3 - 2 * u));
  }
  return abiertas;
}

export function logistica(grupo: T.Object3D, geo: Recinto) {
  const [largo, ancho] = geo.nave_m;
  const PATIO_Z = geo.patio_z_m;
  const raiz = new T.Group();
  raiz.name = "Logística";
  grupo.add(raiz);
  const nombres = Object.keys(geo.sitios);
  // Los huecos no se mueven, así que su sitio se calcula una vez.
  const huecoDe = new Map(
    nombres.map((nombre, i) => {
      const [x, y, z, giro] = geo.sitios[nombre];
      const [zona, , lado] = nombre.split("/");
      const lugar: Carga = { x, y, z, giro, pasillo: zona in geo.almacenes && (lado === "N" ? 1 : -1) };
      return [nombre, { i, lugar }];
    }),
  );
  const nodos = new Map<string, T.Object3D>();
  let usados = new Set<T.Object3D>();
  const suelo = ({ x, y, z = 0, giro = 0 }: Posicion) =>
    trasladar(x - largo / 2, z, ancho / 2 - y).multiply(new T.Matrix4().makeRotationY(giro * GRADO)).multiply(new T.Matrix4().makeRotationX(-Math.PI / 2));

  /** Pone un modelo con nombre en una pose. Lo que no se ponga en un instante no se ve. */
  function poner(ruta: string[], modelo: string, matriz: T.Matrix4) {
    const clave = ruta.join("/");
    let nodo = nodos.get(clave);
    if (!nodo) {
      nodo = new T.Object3D();
      nodo.matrixAutoUpdate = false;
      nodo.userData = { modelo, ruta: () => ["Logística", ...ruta] };
      nodos.set(clave, nodo);
      raiz.add(nodo);
    }
    nodo.visible = true;
    nodo.matrix.copy(matriz);
    nodo.matrixWorldNeedsUpdate = true;
    usados.add(nodo);
  }
  const conductores = new Map<string, { poner: ReturnType<typeof figura>; huesos: T.Matrix4[] }>();
  /** Sienta a alguien en la carretilla mientras trabaja. En una espera larga queda vacía. */
  function conducir(clave: string, medio: string, base: T.Matrix4, aBordo: boolean, campo?: Campo | null) {
    const { poner, huesos } = conductores.getOrInsertComputed(clave, () => {
      const suyo = personaje("logistica", conductores.size);
      return {
        poner: figura(raiz, suyo, ["Logística", "Conductores", clave.replace("/", " ")]),
        huesos: esqueleto(AL_MANDO[medio as keyof typeof AL_MANDO], suyo.cuerpo).map((h) => h.premultiply(PONER_EN_PIE)),
      };
    });
    poner(aBordo ? huesos.map((h) => base.clone().multiply(h)) : null, campo);
  }
  const vehiculo = (ruta: string[], modelo: string, base: T.Matrix4, pose: Camion | Carretilla, centros: Centros = {}) => {
    for (const [parte, mueve] of Object.entries("ruedas" in pose ? (modelo === "Tractora" ? PARTES.Tractora(pose, centros) : { Cuerpo: null }) : (modelo === "Retractil" ? PARTES.Retractil : PARTES.Contrapesada)(pose)))
      poner([...ruta, parte], `${modelo}/${parte}`, mueve ? base.clone().multiply(mueve) : base);
  };

  const jornadas = new WeakMap<Turno, ReturnType<typeof abrir> & { ejes?: Ejes }>();
  function abrir(turno: Turno) {
    const { bastidores, apertura, cambios, camiones: visitas, movimientos } = turno.logistica!;
    const camiones = new Map(visitas.map((c) => [c.id, c]));
    const atraques = Object.fromEntries(
      Object.keys(geo.puertas).map((p) => {
        const [, x, y, tractora, semirremolque] = geo.rutas["salida/" + p].poses[0];
        return [p, { x, y, tractora, semirremolque }];
      }),
    );
    const equipo = carretillas({ ...geo, atraques, camiones });
    const viajes = filas(movimientos).map((m) => ({ ...m, unidad: String(m.unidad) }));
    const porUnidad = Map.groupBy(
      viajes.filter((m) => m.medio in MODELO),
      (m) => m.medio + "/" + m.unidad,
    );
    const agendas = equipo.agendas(
      [...porUnidad].map(([clave, lista]) => {
        const [medio, unidad] = clave.split("/");
        return { clave, medio, unidad, movimientos: lista.toSorted((a, b) => a.toma_s - b.toma_s) };
      }),
    );
    for (const sitio of [...apertura.map((a) => a[0]), ...cambios.map((c) => c[2])])
      exigir(huecoDe.has(sitio) || !/^(ENT|PT|LLENOS|VACIOS|PEDIDO|RETORNO)/.test(sitio), "Sitio desconocido: " + sitio);
    return { bastidores, camiones, agendas, equipo, estado: historia({ bastidores, apertura, cambios }) };
  }
  const de = (turno: Turno) => {
    if (!jornadas.has(turno)) jornadas.set(turno, abrir(turno));
    return jornadas.get(turno)!;
  };

  let dibujados: string[] = [];
  // Dónde quedó cada bastidor y cada camión en el último cuadro, en metros de nave. Los anteriores se guardan
  // porque la aplicación puede preguntar por el que aún tiene en pantalla.
  let sitioDe = new Map<number, Carga>(),
    camionEn = new Map<string, Camion>(),
    recientes: [Segundos, typeof sitioDe, typeof camionEn][] = [];
  const alMundo = ({ x, y, z = 0 }: Posicion) => [x - largo / 2, z, ancho / 2 - y];
  /** Coordenadas de un punto en los ejes de otro sitio. */
  const enEjes = ({ x, y, giro = 0 }: Posicion, p: Posicion) => {
    const [c, s] = [Math.cos(giro * GRADO), Math.sin(giro * GRADO)];
    return [(p.x - x) * c + (p.y - y) * s, (p.y - y) * c - (p.x - x) * s];
  };
  const centro = (p: Camion) => ({ ...enCaja(p, [-5.5, 0, 0], geo.enganche_m), z: PATIO_Z + 4.2 });
  return {
    de,
    /** Sitio de cada bastidor en el último cuadro, en metros de nave. */
    bastidores: () => sitioDe,
    /** Punto de la escena sobre un bastidor o un camión. Nada si no está en el recinto. */
    donde([tipo, id]: Objeto) {
      if (tipo === "camion") return camionEn.has(id) ? alMundo(centro(camionEn.get(id)!)) : null;
      const l = sitioDe.get(id);
      return l ? alMundo({ ...l, z: (l.z ?? 0) + ALTO_BASTIDOR_M }) : null;
    },
    /** Desde dónde se mira de cerca, respecto a ese punto. En una estantería, desde su pasillo. */
    cerca([tipo, id]: Objeto) {
      if (tipo === "camion") return [16, 7, 14];
      const { pasillo } = sitioDe.get(id) ?? {};
      return pasillo ? [2.6, 0.9, 3.4 * pasillo] : [4.5, 2.2, 3];
    },
    /** Bastidor o camión al que pertenece un punto de la escena en el cuadro del instante `t`. */
    tocado([x, z, y]: number[], t: Segundos): Objeto | null {
      if (!recientes.length) return null;
      const [, sitioDe, camionEn] = recientes.findLast((c) => c[0] === t) ?? recientes.at(-1)!;
      const p = { x: x + largo / 2, y: ancho / 2 - y };
      for (const [b, l] of sitioDe) {
        const [u, v] = enEjes(l, p).map(Math.abs);
        const alto = z - (l.z ?? 0);
        if (u < 0.53 && v < 0.63 && alto > -0.02 && alto < ALTO_BASTIDOR_M + 0.1) return ["bastidor", b];
      }
      for (const [id, c] of camionEn) {
        const [u, v] = enEjes(enCaja(c, [0, 0, 0], geo.enganche_m), p);
        const [w, k] = enEjes({ x: c.x, y: c.y, giro: c.tractora / GRADO }, p);
        if ((u > -12.4 && u < 1.6 && Math.abs(v) < 1.4) || (w > -1.5 && w < 5.6 && Math.abs(k) < 1.5)) return ["camion", id];
      }
      return null;
    },
    /** Coloca lo que se mueve y devuelve los huecos cuyo contenido ha cambiado desde la llamada anterior. */
    actualizar(turno: Turno, vehiculos: Vehiculo[], t: Segundos, campo?: Campo | null) {
      raiz.visible = Boolean(turno.logistica);
      if (!turno.logistica) return [];
      const { bastidores, camiones, agendas, equipo, estado, ejes } = de(turno);
      const antes = usados;
      usados = new Set();
      const cuenta = new Map<string, number>();
      function carga(b: number, piezas: number, lugar: Carga, visible = true) {
        sitioDe.set(b, lugar);
        if (!visible) return;
        const c = clase(bastidores[b], piezas);
        const k = cuenta.get(c) ?? 0;
        cuenta.set(c, k + 1);
        poner(["Cargas", c, `Bastidor ${k + 1}`], "Cargas/" + c, suelo(lugar));
      }
      const enTurno = new Set(agendas.map((a) => a.clave));
      for (const [clave, { poner: sentar }] of conductores) if (!enTurno.has(clave)) sentar(null);
      const poses = new Map<string, Lugar>();
      for (const { clave, medio, unidad, linea } of agendas) {
        const p = equipo.enLinea(linea, t);
        poses.set(clave, equipo.sobre(medio, p));
        const base = suelo({ x: p.x, y: p.y, giro: p.giro });
        vehiculo(["Carretillas", `${MODELO[medio]} ${unidad}`], MODELO[medio], base, p);
        conducir(clave, medio, base, p.espera_s < ESPERA_A_BORDO_S, campo);
      }
      for (const v of vehiculos)
        if (v.viaje) {
          const a = v.giro * GRADO;
          const [x, y] = [v.xy[0] + HORQUILLAS_M * Math.cos(a), v.xy[1] + HORQUILLAS_M * Math.sin(a)];
          poses.set((v.vuelta ? "agv/" : "mision/") + v.viaje.id, { x, y, z: v.alza! * SUBE_M, giro: v.giro - 90 });
        }
      const puertas = Object.fromEntries(Object.keys(geo.puertas).map((p) => [p, { hoja: 0, rampa: 0, ocupada: false }]));
      sitioDe = new Map();
      camionEn = new Map();
      recientes = [...recientes.slice(1 - CUADROS), [t, sitioDe, camionEn]];
      const visibles = new Set();
      // En las vistas aéreas el ojo se proyecta dentro de la planta, pero está sobre la cubierta.
      const interior = campo?.fachada && !campo.orto && campo.ojo &&
        Math.abs(campo.ojo.x) < largo / 2 && Math.abs(campo.ojo.z) < ancho / 2;
      for (const c of camiones.values()) {
        const p = enPatio(c, geo.rutas, t);
        if (!p) continue;
        camionEn.set(c.id, p);
        if (p.atracado) puertas[c.puerta] = { ...p.muelle, ocupada: true };
        if (interior) {
          // Desde la nave solo hay línea de visión por la puerta abierta del muelle.
          const boca = new T.Vector3(-largo / 2, 1.5, ancho / 2 - geo.puertas[c.puerta]);
          if (!p.atracado || !p.muelle.hoja || !campo.ve(boca, 2.5)) continue;
        }
        const partes = modulos(p, geo.enganche_m);
        const enCampo = ({ x, y }: Posicion, radio: number) => campo!.ve(new T.Vector3(x - largo / 2, PATIO_Z + 2, ancho / 2 - y), radio);
        if (campo && !enCampo(p, 6) && !partes.some((m) => enCampo(m, 13))) continue;
        visibles.add(c.id);
        vehiculo(["Camiones", c.id, "Tractora"], "Tractora", suelo({ x: p.x, y: p.y, z: PATIO_Z, giro: p.tractora / GRADO }), p, ejes?.[c.id]?.Tractora);
        for (const m of partes) {
          const baseMod = m.puertas
            ? { ...enCaja(p, [0, 0, 0], geo.enganche_m), z: PATIO_Z }
            : { x: m.x, y: m.y, z: PATIO_Z, giro: m.rumbo / GRADO };
          const ruta = ["Camiones", c.id, m.nombre];
          const base = suelo(baseMod);
          vehiculo(ruta, m.modelo, base, p);
          for (const [parte, centro] of Object.entries(ejes?.[c.id]?.[m.modelo] ?? {})) {
            const angulo = (parte === "PuertaI" ? -265 : 265) * GRADO * (m.puertas ? p.caja : 0);
            const giro = parte.startsWith("Puerta") ? girar("Z", angulo, centro) : girar("Y", p.ruedas, centro);
            poner([...ruta, parte], m.modelo + "/" + parte, base.clone().multiply(giro));
          }
        }
      }
      for (const [puerta, { hoja, rampa, ocupada }] of Object.entries(puertas)) {
        const base = suelo({ x: 0, y: geo.puertas[puerta] });
        const parte = (nombre: string, mueve?: T.Matrix4) => poner(["Puertas", puerta, nombre], "Puerta/" + nombre, mueve ? base.clone().multiply(mueve) : base);
        parte("Marco");
        parte("Hoja", trasladar(0, 0, HOJA_M * hoja));
        parte("Rampa");
        parte("Labio", trasladar(0.4 * (1 - rampa), 0, 0));
        parte(ocupada ? "SemaforoRojo" : "SemaforoVerde");
      }
      for (const [nombre, abierta] of Object.entries(barreras(camionEn.values(), geo.cierre.barreras, geo.enganche_m))) {
        const [x, y, giro] = geo.cierre.barreras[nombre];
        const base = suelo({ x, y, z: PATIO_Z + BORDILLO_M, giro });
        poner(["Portería", nombre, "Cuerpo"], "Barrera/Cuerpo", base);
        poner(["Portería", nombre, "Pluma"], "Barrera/Pluma", base.clone().multiply(girar("Y", -PLUMA_ABIERTA * GRADO * abierta, EJE_PLUMA)));
      }
      const ahora = estado(t);
      const huecos = new Array<string>(nombres.length).fill("");
      ahora.sitios.forEach((sitio, b) => {
        const hueco = huecoDe.get(sitio);
        if (hueco) {
          huecos[hueco.i] = clase(bastidores[b], ahora.piezas[b]);
          sitioDe.set(b, hueco.lugar);
          return;
        }
        if (sitio.startsWith("CAMION/")) {
          const [, id, k] = sitio.split("/");
          const p = camionEn.get(id);
          if (p) carga(b, ahora.piezas[b], { ...enCaja(p, geo.caja[camiones.get(id)!.plazas][Number(k)], geo.enganche_m), viaja: !p.atracado }, visibles.has(id));
        } else if (poses.has(sitio)) carga(b, ahora.piezas[b], poses.get(sitio)!);
      });
      for (const nodo of antes) if (!usados.has(nodo)) nodo.visible = false;
      const cambian: [number, string][] = [];
      huecos.forEach((c, i) => {
        if (c !== (dibujados[i] ?? "")) cambian.push([i, c]);
      });
      dibujados = huecos;
      return cambian;
    },
  };
}
