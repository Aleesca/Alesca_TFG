import type { Postura } from "./personas.mjs";
import type { Object3D } from "three";
import { json, RECURSOS } from "./recursos.mjs";
import { situar } from "./informe.mjs";
type Medidas = Record<string, number[]>;
interface Captura {
  ejecucion: string; nodos: Record<string, Medidas>; formas: Record<string, [number[], number[]]>;
  huecos: Record<string, Record<string, string>>; sitios: Medidas; juntas: Record<string, number>;
  piezas: { t: number; puesto: number; triangulos: number[] }[];
}
// Compara lo que hay en la escena de Omniverse con las poses, el plano y los GLB, sin pasar por el dibujo.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Group, Mesh, Box3, Matrix4, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { PLANTILLA, ratoEn } from "./agenda.mjs";
import { esquemas } from "./esquemas.mjs";
import { carretillas, type Lugar } from "./carretillas.mjs";
import { clase, filas, historia } from "./logistica.mjs";
import { METROS } from "./lotes.mjs";
import { repartir } from "./nave.mjs";
import { puesto as nombrePuesto } from "./nombres.mjs";
import { oficinistas } from "./oficinas.mjs";
import { plantilla } from "./personal.mjs";
import { type Personaje, personaje, reparto } from "./personajes.mjs";
import { PARTES, agarres, esqueleto } from "./personas.mjs";
import { enCaja, enPatio, modulos } from "./patio.mjs";
import { puesto, situacion } from "./poses.mjs";
import { piezas, procesoEn, rasgosDe, trabajados } from "./proceso.mjs";
import { enBruto } from "./pieza.mjs";
import { servicios } from "./servicios.mjs";
import { avanceEn, clave, faseEn, leer } from "./turno.mjs";
import { HORQUILLAS_M, trafico } from "./vehiculos.mjs";

// La aplicación guarda las matrices en coma flotante de 32 bits: a 100 m del origen, saltos de 0,008 mm.
const TOLERANCIA_MM = 0.02;
const { ejecucion, nodos, formas, huecos, sitios, juntas, piezas: enPieza }: Captura = JSON.parse(readFileSync(process.argv[2], "utf8"));
const fichas = json("maquinas.json");
const turno = await leer(readFileSync(new URL("jornada.jsonl.gz", RECURSOS)));
if (ejecucion !== turno.meta.runId) throw Error("La escena es de otra jornada");
const { unidades, ruta, plano } = turno.modelo;
const { puestos } = repartir(unidades, json("implantacion.json"));
const vehiculos = trafico(turno.modelo, fichas, puestos, json("pasillos.json"), turno);
const personajes = reparto(turno.modelo.dotacion);
const libres = plantilla(turno.modelo, fichas, puestos, json("a_pie.json"), turno, vehiculos);
const recinto = json("logistica.json");
const existencias = historia(turno.logistica!);
const enPlano = new Matrix4().setPosition(-plano.largo_m / 2, 0, plano.ancho_m / 2);

const cuenta = { comparaciones: 0, puertas: 0, trabajando: 0, caminando: 0, apoyo: 0, oficina: 0, vehiculos: 0, camiones: 0, huecos: 0, cargas: 0, superficies: 0 };
let peor = 0;
const fallos: string[] = [];
function comparar(donde: string, a: number[] | null | undefined, b: number[] | null | undefined) {
  cuenta.comparaciones++;
  const error = a?.length && b ? Math.max(...a.map((v, i) => Math.abs(v - b[i]))) : a || b ? Infinity : 0;
  peor = Math.max(peor, error);
  if (!(error <= TOLERANCIA_MM)) fallos.push(donde + ": " + error);
}
const mm = (m: number[]) => m?.map((v) => v * 1000);

const modelos: Record<string, Object3D> = {};
for (const id of Object.keys(fichas).filter((k) => !(k in esquemas))) {
  const glb = gunzipSync(readFileSync(new URL("maquinas/" + id + ".glb.gz", RECURSOS)));
  const { scene } = await new GLTFLoader().parseAsync(new Uint8Array(glb).buffer, "");
  modelos[id] = scene;
}
// Escala de los vértices de cada modelo a milímetros.
const escalar = (id: string) => {
  const e = modelos[id] ? modelos[id].getObjectByName("maquina")!.scale.x * 1000 : 1;
  return new Matrix4().makeScale(e, e, e);
};

// Pose en la escena de algo que apoya en unas cotas de la nave.
const enNave = ({ x, y, z = 0, giro = 0 }: { x: number; y: number; z?: number; giro?: number }) =>
  new Matrix4()
    .makeTranslation(x - plano.largo_m / 2, z, plano.ancho_m / 2 - y)
    .multiply(new Matrix4().makeRotationY((giro * Math.PI) / 180))
    .multiply(new Matrix4().makeRotationX(-Math.PI / 2));
const PATIO_Z = recinto.patio_z_m;
const ELEVA_AGV_M = 0.12;
const EN_MARCHA = { mision: 1, agv: 1, retractil: 1, contrapesada: 1 };
const camiones = new Map(turno.logistica!.camiones.map((c) => [c.id, c]));
const equipo = carretillas({
  ...recinto,
  camiones,
  atraques: Object.fromEntries(
    Object.keys(recinto.puertas).map((p) => {
      const [, x, y, tractora, semirremolque] = recinto.rutas["salida/" + p].poses[0];
      return [p, { x, y, tractora, semirremolque }];
    }),
  ),
});
const agendas = equipo
  .agendas(
    Object.entries(
      Object.groupBy(
        filas(turno.logistica!.movimientos).filter((m) => ["retractil", "contrapesada"].includes(m.medio)),
        (m) => m.medio + "/" + m.unidad,
      ),
    ).map(([clave, lista]) => {
      const [medio, unidad] = clave.split("/");
      return { clave, medio, unidad, movimientos: lista!.toSorted((a, b) => a.toma_s - b.toma_s) };
    }),
  )
  .map(({ clave, linea }) => [clave, linea] as const);
for (const [sitio, medido] of Object.entries(sitios)) {
  const [x, y, z] = recinto.sitios[sitio];
  comparar("Hueco " + sitio, mm(medido), mm([x - plano.largo_m / 2, z, plano.ancho_m / 2 - y]));
}

// La piel de las personas se dobla por las mismas juntas que calcula la postura.
for (const [t, separadas] of Object.entries(juntas)) comparar("Juntas de las personas en " + t, mm([separadas]), [0]);

/** Camiones, carretillas, AGV y bastidores de un instante. */
function contrastarLogistica(t: number, medidos: Medidas, ocupados: Record<string, string>) {
  const { sitios: donde, piezas: cuantas } = existencias(t);
  const soportes = new Map<string, Lugar>();
  for (const [quien, linea] of agendas) {
    const [medio, unidad] = quien.split("/");
    const p = equipo.enLinea(linea, t);
    soportes.set(quien, equipo.sobre(medio, p));
    const nombre = `Logística/Carretillas/${medio === "retractil" ? "Retractil" : "Contrapesada"} ${unidad}/`;
    comparar(`${nombre} en ${t}`, mm(medidos[nombre + "Cuerpo"]), mm(enNave({ x: p.x, y: p.y, giro: p.giro }).elements));
    comparar(`${nombre} horquillas en ${t}`, [medidos[nombre + "Horquillas"][13] * 1000], [p.z * 1000]);
    cuenta.vehiculos++;
  }
  const rodando = vehiculos(turno.activos(t).filter((e) => e.tipo === "misiones"), t);
  const dibujados = Object.entries(medidos).filter(([k]) => /^Vehículos\/(?!Carga|cesta)/.test(k));
  for (const v of rodando) {
    if (v.viaje && (v.vuelta || turno.identificadas.has(v.viaje.id))) {
      const a = (v.giro * Math.PI) / 180;
      const [x, y] = [v.xy[0] + HORQUILLAS_M * Math.cos(a), v.xy[1] + HORQUILLAS_M * Math.sin(a)];
      soportes.set((v.vuelta ? "agv/" : "mision/") + v.viaje.id, { x, y, z: v.alza! * ELEVA_AGV_M, giro: v.giro - 90 });
    }
    if (v.apoyada) continue;
    const [x, z] = [v.xy[0] - plano.largo_m / 2, plano.ancho_m / 2 - v.xy[1]];
    const error = Math.min(...dibujados.map(([, m]) => Math.hypot(m[12] - x, m[14] - z)));
    comparar(`${v.flota} en ${t}`, [error * 1000], [0]);
    cuenta.vehiculos++;
  }
  const enPlaya = new Map<string, NonNullable<ReturnType<typeof enPatio>>>();
  for (const [id, c] of camiones) {
    const p = enPatio(c, recinto.rutas, t);
    comparar(`Tractora ${id} en ${t}`, mm(medidos[`Logística/Camiones/${id}/Tractora/Cuerpo`]), p && mm(enNave({ x: p.x, y: p.y, z: PATIO_Z, giro: (p.tractora * 180) / Math.PI }).elements));
    if (p) {
      for (const m of modulos(p, recinto.enganche_m)) {
        const poseMod = m.puertas
          ? { ...enCaja(p, [0, 0, 0], recinto.enganche_m), z: PATIO_Z }
          : { x: m.x, y: m.y, z: PATIO_Z, giro: (m.rumbo * 180) / Math.PI };
        comparar(`${m.nombre} ${id} en ${t}`, mm(medidos[`Logística/Camiones/${id}/${m.nombre}/Cuerpo`]), mm(enNave(poseMod).elements));
      }
      enPlaya.set(id, p);
      cuenta.camiones++;
    }
  }
  // Las misiones sin bastidor identificado llevan la carga genérica, y las demás no.
  const sueltas = rodando.filter((v) => v.viaje && v.cargado && !v.apoyada && v.flota !== "termico" && !turno.identificadas.has(v.viaje.id)).length;
  const genericas = Object.keys(medidos).filter((k) => k.startsWith("Vehículos/Carga")).length;
  if (genericas !== sueltas) fallos.push(`${genericas} cargas genéricas en ${t} en vez de ${sueltas}`);
  // Cada bastidor está en su hueco o sobre lo que lo lleva, y no hay ninguno más.
  const cargas = Map.groupBy(
    Object.entries(medidos).filter(([k]) => k.startsWith("Logística/Cargas/")),
    ([k]) => k.split("/")[2],
  );
  const sobran = new Set(Object.keys(ocupados));
  let llevados = 0;
  donde.forEach((sitio, b) => {
    const c = clase(turno.logistica!.bastidores[b], cuantas[b]);
    if (sitio in recinto.sitios) {
      if (ocupados[sitio] !== c) fallos.push(`${sitio} en ${t}: ${ocupados[sitio]} en vez de ${c}`);
      sobran.delete(sitio);
      cuenta.huecos++;
      return;
    }
    const [zona, id, k] = sitio.split("/");
    const lugar = zona !== "CAMION" ? soportes.get(sitio) : enPlaya.has(id) && enCaja(enPlaya.get(id)!, recinto.caja[camiones.get(id)!.plazas][Number(k)], recinto.enganche_m);
    if (!lugar) {
      if (zona in EN_MARCHA) fallos.push(`Bastidor ${b} sin ${zona} que lo lleve en ${t}`);
      return;
    }
    const esperado = enNave(lugar).elements;
    const suyas = cargas.get(c) ?? [];
    const distancia = ([, m]: [string, number[]]) => Math.max(...m.map((v, i) => Math.abs(v - esperado[i])));
    const cerca = suyas.map(distancia);
    const k_ = cerca.indexOf(Math.min(...cerca));
    comparar(`Bastidor ${b} en ${sitio} en ${t}`, [cerca[k_] * 1000], [0]);
    // Cada bastidor dibujado responde por uno solo.
    if (cerca.length) suyas.splice(k_, 1);
    llevados++;
  });
  for (const s of sobran) fallos.push(`${s} ocupado de más en ${t}`);
  for (const [k] of [...cargas.values()].flat()) fallos.push(`${k} sobra en ${t}`);
  cuenta.cargas += llevados;
}

// Triángulos ya trabajados y pendientes de cada grupo de superficies de la pieza.
const conPiezas = { ...turno.modelo, piezas: piezas(new Uint8Array(gunzipSync(readFileSync(new URL("piezas.bin.gz", RECURSOS))))) };
for (const { t, puesto: j, triangulos } of enPieza) {
  const actual = faseEn(turno.porPuesto.get(clave(unidades[j])) ?? [], t);
  if (!actual || actual.e.operacion === "TAP-01") continue;
  const proceso = procesoEn(conPiezas, actual),
    solido = conPiezas.piezas[actual.e.familia];
  const suyos = proceso ? rasgosDe(solido, proceso.op) : [];
  const { op, f, hechas } = avanceEn(ruta, actual);
  const entrada = enBruto(op, f);
  const esperados = [entrada ? solido.entrada : solido.base];
  for (const { rasgos, ops } of entrada ? [] : solido.grupos) {
    const hechos = rasgos.reduce((n, r) => n + (suyos.includes(r) ? trabajados(r, suyos.indexOf(r), proceso!) : 0), 0);
    esperados.push(hechos);
    if (ops[0] !== "OP-60" || hechas.has("OP-60"))
      esperados.push(rasgos.reduce((n, r) => n + r.triangulos, 0) - hechos);
  }
  // Además de la pieza se dibuja la herramienta, así que lo esperado tiene que estar entre lo medido.
  const quedan = [...triangulos];
  for (const n of esperados.filter(Boolean)) {
    const k = quedan.indexOf(n);
    if (k < 0) fallos.push(`${nombrePuesto(unidades[j])} en ${t}: falta una superficie de ${n} triángulos`);
    else quedan.splice(k, 1);
    cuenta.superficies++;
  }
}

const apoyo = servicios(new Group(), { modelo: conPiezas, fichas, maquinas: modelos, a_pie: json("a_pie.json"), puestos, origen: (x, y) => new Vector3(x - plano.largo_m / 2, 0, plano.ancho_m / 2 - y) });
const deApoyo = apoyo.preparar(turno, vehiculos).lista;
for (const [instante, medidos] of Object.entries(nodos)) {
  const t = Number(instante);
  contrastarLogistica(t, medidos, huecos[instante]);
  const pendientes = new Set(Object.keys(medidos).filter((k) => /^(Puestos|Personal|Oficinas|Preformas)\//.test(k)));
  const medido = (ruta_: string) => {
    pendientes.delete(ruta_);
    return medidos[ruta_];
  };
  const persona = (ruta_: string, postura: Postura | null, base: Matrix4, { cuerpo }: Personaje) => {
    const huesos = postura && esqueleto(postura, cuerpo);
    return PARTES.map((parte, i) => {
      const m = medido(ruta_ + "/" + parte);
      comparar(`${ruta_}/${parte} en ${t}`, mm(m), huesos && mm(huesos[i].premultiply(base).elements));
      return m;
    });
  };
  for (const { nombre, postura, lugar, personaje } of oficinistas(t)) {
    persona("Oficinas/" + nombre, postura, new Matrix4().setPosition(new Vector3(...lugar)), personaje);
    cuenta.oficina++;
  }
  for (const { nombre, destino, postura } of libres(t)) {
    persona("Personal/" + nombre, postura, enPlano, personajes.get(nombre)!);
    if (postura && destino !== undefined) cuenta.caminando++;
  }
  deApoyo.forEach((agenda, i) => {
    const { util, ...postura } = apoyo.postura(agenda, ratoEn(agenda, t), t, true);
    persona("Personal/" + agenda.nombre, postura, enPlano, personaje(PLANTILLA[i].ropa, i));
    if (util && !medido(`Personal/${agenda.nombre} · útil/${util[0]}`)) fallos.push(`${agenda.nombre} sin ${util[0]} en ${t}`);
    cuenta.apoyo++;
  });
  const { ocupadas } = situar(turno, t);
  unidades.forEach((u, j) => {
    const { modelo, x_m, y_m, giro_grados } = puestos[j];
    const nombre = "Puestos/" + nombrePuesto(u);
    const e = ocupadas.get(clave(u));
    const s = situacion(conPiezas, fichas[modelo], turno.porPuesto.get(clave(u)) ?? [], t, e);
    const operaciones = Object.keys(ruta).filter((op) => ruta[op].recurso === u.recurso);
    const { partes, persona: quien } = puesto(fichas, modelo, operaciones, s);
    // La posición y el giro de la máquina salen del plano de implantación.
    const suelo = new Matrix4()
      .makeRotationY((giro_grados * Math.PI) / 180)
      .setPosition(x_m - plano.largo_m / 2, 0, plano.ancho_m / 2 - y_m);
    partes.forEach(({ modelo: id, base, nodos: suyos }, k) => {
      const lugar = suelo.clone().multiply(METROS);
      if (base) lugar.multiply(new Matrix4().fromArray(base));
      const preforma = "Preformas/" + nombrePuesto(u) + "/" + id + "/" + s.operacion;
      if (id === "schenck-400-tbtz" && s.presente) {
        const centro = lugar.clone().multiply(new Matrix4().makeTranslation(1950, 2000, 1000 + 1350 * (1 - (s.centrada ?? 0))));
        comparar(preforma + " en " + t, mm(medido(preforma)), mm(centro.elements));
      }
      for (const [nodo, pose] of Object.entries(suyos)) {
        const se_ve = pose && (base || k === 0);
        const pieza = fichas[id]?.piezas?.find((p) => p.nodo === nodo);
        const entrada = pieza && se_ve && (
          (id === "banco-recepcion" || (id === "banco-ciguenal" && s.operacion === "OP-10")) ||
          (id === "amarre-tapa" && !s.ciclo?.taladros?.[0][0]) ||
          (id === "amarre-culata-base" && !s.proceso?.i && !s.proceso?.g));
        const posicion = se_ve && lugar.clone().multiply(new Matrix4().fromArray(pose));
        if (entrada && posicion) {
          const centro = id === "amarre-tapa" ? fichas[id].cero_mm : pieza.centro_mm;
          const esperado = posicion.clone().multiply(new Matrix4().makeTranslation(new Vector3(...centro)));
          comparar(preforma + " en " + t, mm(medido(preforma)), mm(esperado.elements));
        }
        const esperado = !entrada && posicion && posicion.multiply(escalar(id));
        const donde = `${nombre}/${k ? "Amarre " + id : "Máquina"}/${nodo}`;
        comparar(`${donde} en ${t}`, mm(medido(donde)), esperado ? mm(esperado.elements) : null);
        if (/puerta/i.test(nodo) && s.apertura > 0 && s.apertura < 1) cuenta.puertas++;
      }
    });
    // Las manos medidas en la escena tienen que estar en lo que tocan, y los pies, en su sitio.
    if (!quien) return;
    cuenta.trabajando++;
    const matrices = persona(`Personal/${u.grupo}/${e!.persona}`, quien, suelo, personajes.get(`${u.grupo}/${e!.persona}`)!);
    if (!matrices.every(Boolean)) return;
    const alPuesto = suelo.clone().invert();
    const enPuesto = (v: Vector3) => {
      const p = v.applyMatrix4(alPuesto);
      return [p.x * 1000, -p.z * 1000, p.y * 1000];
    };
    const huesos = matrices.map((m) => new Matrix4().fromArray(m));
    agarres(huesos, quien.agarre).forEach((mano, i) => comparar(`${nombre}/mano ${i} en ${t}`, enPuesto(mano), [...quien.manos[i]]));
    // La cadera retrocede al inclinarse, como mucho 12 cm.
    const [x, y] = enPuesto(new Vector3().setFromMatrixPosition(huesos[0]));
    const lejos = Math.hypot(x - quien.sitio[0], y - quien.sitio[1]);
    if (!(lejos < 120)) fallos.push(`${nombre}/Operario fuera de su sitio: ${lejos}`);
  });
  // Ninguna persona de más. Los nodos fijos y la pieza que no se nombran en las poses no se comparan.
  for (const k of pendientes) if (!k.startsWith("Puestos/")) fallos.push(`${k} sobra en ${t}`);
}

// Las cotas de cada modelo, a partir de las formas de sus nodos.
const cajas = new Map<string, Box3>();
for (const [ruta_, [min, max]] of Object.entries(formas)) {
  const [, , parte, nodo] = ruta_.split("/");
  if (!ruta_.startsWith("Puestos/") || !nodo) continue;
  const id = parte === "Máquina" ? puestos[unidades.findIndex((u) => ruta_.split("/")[1] === nombrePuesto(u))]?.modelo : parte.replace("Amarre ", "");
  if (!id) continue;
  if (!cajas.has(id)) cajas.set(id, new Box3());
  cajas.get(id)!.union(new Box3(new Vector3(...min), new Vector3(...max)));
}
for (const [id, caja] of cajas) {
  if (!modelos[id]) continue;
  const local = new Box3();
  modelos[id].getObjectByName("maquina")!.traverse((o) => {
    if (o instanceof Mesh) local.union(new Box3().setFromBufferAttribute(o.geometry.attributes.position));
  });
  const { x: e } = modelos[id].getObjectByName("maquina")!.scale;
  const cotas = (c: Box3) => c.getSize(new Vector3()).multiplyScalar(e * 1000).toArray();
  comparar("Cotas de " + id, cotas(caja), cotas(local));
}
console.log(
  `${cuenta.comparaciones} comparaciones con ${cuenta.trabajando} personas trabajando, ${cuenta.caminando} caminando, ${cuenta.apoyo} en salas de apoyo, ${cuenta.oficina} en oficinas, ${cuenta.puertas} puertas a medio abrir, ${cuenta.vehiculos} vehículos, ${cuenta.camiones} camiones, ${cuenta.huecos} huecos ocupados, ${cuenta.cargas} bastidores en marcha y ${cuenta.superficies} superficies en Pieza. Diferencia máxima ${peor.toFixed(4)} mm.`,
);
if (fallos.length || !Object.values(cuenta).every(Boolean)) {
  console.error(fallos.slice(0, 20).join("\n"));
  process.exit(1);
}
