// Compara lo que hay en la escena de Omniverse con las poses, el plano y los GLB, sin pasar por el dibujo.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Box3, Matrix4, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { esquemas } from "./esquemas.mjs";
import { METROS, repartir } from "./nave.mjs";
import { puesto as nombrePuesto } from "./nombres.mjs";
import { oficinistas } from "./oficinas.mjs";
import { plantilla } from "./personal.mjs";
import { PARTES, agarres, esqueleto } from "./personas.mjs";
import { puesto, situacion } from "./poses.mjs";
import { clave, leer } from "./turno.mjs";
import { trafico } from "./vehiculos.mjs";

const RECURSOS = new URL("../build/u45/recursos/", import.meta.url);
// La aplicación guarda las matrices en coma flotante de 32 bits: a 100 m del origen, saltos de 0,008 mm.
const TOLERANCIA_MM = 0.02;
const { ejecucion, nodos, formas } = JSON.parse(readFileSync(process.argv[2]));
const json = (nombre) => JSON.parse(readFileSync(new URL(nombre, RECURSOS)));
const fichas = json("maquinas.json");
const turno = await leer(readFileSync(new URL("turno.jsonl.gz", RECURSOS)));
if (ejecucion !== turno.meta.runId) throw Error("La escena es de otro turno");
const { unidades, ruta, plano } = turno.modelo;
const { puestos } = repartir(unidades, json("implantacion.json"));
const libres = plantilla(turno.modelo, fichas, puestos, json("a_pie.json"), turno, trafico(turno.modelo, fichas, puestos, json("pasillos.json"), turno));
const enPlano = new Matrix4().setPosition(-plano.largo_m / 2, 0, plano.ancho_m / 2);

const cuenta = { comparaciones: 0, puertas: 0, trabajando: 0, caminando: 0, oficina: 0 };
let peor = 0;
const fallos = [];
function comparar(donde, a, b) {
  cuenta.comparaciones++;
  const error = a?.length && b ? Math.max(...a.map((v, i) => Math.abs(v - b[i]))) : a || b ? Infinity : 0;
  peor = Math.max(peor, error);
  if (!(error <= TOLERANCIA_MM)) fallos.push(donde + ": " + error);
}
const mm = (m) => m?.map((v) => v * 1000);

const modelos = {};
for (const id of Object.keys(fichas).filter((k) => !(k in esquemas))) {
  const glb = gunzipSync(readFileSync(new URL("maquinas/" + id + ".glb.gz", RECURSOS)));
  const { scene } = await new GLTFLoader().parseAsync(new Uint8Array(glb).buffer, "");
  modelos[id] = scene;
}
// Escala de los vértices de cada modelo a milímetros.
const escalar = (id) => {
  const e = modelos[id] ? modelos[id].getObjectByName("maquina").scale.x * 1000 : 1;
  return new Matrix4().makeScale(e, e, e);
};

for (const [instante, medidos] of Object.entries(nodos)) {
  const t = Number(instante);
  const pendientes = new Set(Object.keys(medidos).filter((k) => /^(Puestos|Personal|Oficinas)\//.test(k)));
  const medido = (ruta_) => {
    pendientes.delete(ruta_);
    return medidos[ruta_];
  };
  const persona = (ruta_, postura, base) => {
    const huesos = postura && esqueleto(postura);
    return PARTES.map((parte, i) => {
      const m = medido(ruta_ + "/" + parte);
      comparar(`${ruta_}/${parte} en ${t}`, mm(m), huesos && mm(huesos[i].premultiply(base).elements));
      return m;
    });
  };
  for (const { nombre, postura, lugar } of oficinistas(t)) {
    persona("Oficinas/" + nombre, postura, new Matrix4().setPosition(...lugar));
    cuenta.oficina++;
  }
  for (const { nombre, destino, postura } of libres(t)) {
    persona("Personal/" + nombre, postura, enPlano);
    if (postura && destino !== undefined) cuenta.caminando++;
  }
  const ocupadas = new Map(
    turno.activos(t).flatMap((e) => (e.recurso && e.tipo !== "colas" ? [[clave(e), e]] : [])),
  );
  unidades.forEach((u, j) => {
    const { modelo, x_m, y_m, giro_grados } = puestos[j];
    const nombre = "Puestos/" + nombrePuesto(u);
    const e = ocupadas.get(clave(u));
    const s = situacion(turno.modelo, fichas[modelo], turno.porPuesto.get(clave(u)) ?? [], t, e);
    const operaciones = Object.keys(ruta).filter((op) => ruta[op].recurso === u.recurso);
    const { partes, persona: quien } = puesto(fichas, modelo, operaciones, s);
    // La posición y el giro de la máquina salen del plano de implantación.
    const suelo = new Matrix4()
      .makeRotationY((giro_grados * Math.PI) / 180)
      .setPosition(x_m - plano.largo_m / 2, 0, plano.ancho_m / 2 - y_m);
    partes.forEach(({ modelo: id, base, nodos: suyos }, k) => {
      const lugar = suelo.clone().multiply(METROS);
      if (base) lugar.multiply(new Matrix4().fromArray(base));
      for (const [nodo, pose] of Object.entries(suyos)) {
        const se_ve = pose && (base || k === 0);
        const esperado = se_ve && lugar.clone().multiply(new Matrix4().fromArray(pose)).multiply(escalar(id));
        const donde = `${nombre}/${k ? "Amarre " + id : "Máquina"}/${nodo}`;
        comparar(`${donde} en ${t}`, mm(medido(donde)), esperado && mm(esperado.elements));
        if (/puerta/i.test(nodo) && s.apertura > 0 && s.apertura < 1) cuenta.puertas++;
      }
    });
    // Las manos medidas en la escena tienen que estar en lo que tocan, y los pies, en su sitio.
    if (!quien) return;
    cuenta.trabajando++;
    const matrices = persona(`Personal/${u.grupo}/${e.persona}`, quien, suelo);
    if (!matrices.every(Boolean)) return;
    const alPuesto = suelo.clone().invert();
    const enPuesto = (v) => {
      const p = v.applyMatrix4(alPuesto);
      return [p.x * 1000, -p.z * 1000, p.y * 1000];
    };
    const huesos = matrices.map((m) => new Matrix4().fromArray(m));
    agarres(huesos).forEach((mano, i) => comparar(`${nombre}/mano ${i} en ${t}`, enPuesto(mano), [...quien.manos[i]]));
    // La cadera retrocede al inclinarse, como mucho 12 cm.
    const [x, y] = enPuesto(new Vector3().setFromMatrixPosition(huesos[0]));
    const lejos = Math.hypot(x - quien.sitio[0], y - quien.sitio[1]);
    if (!(lejos < 120)) fallos.push(`${nombre}/Operario fuera de su sitio: ${lejos}`);
  });
  // Ninguna persona de más. Los nodos fijos y la pieza que no se nombran en las poses no se comparan.
  for (const k of pendientes) if (!k.startsWith("Puestos/")) fallos.push(`${k} sobra en ${t}`);
}

// Las cotas de cada modelo, a partir de las formas de sus nodos.
const cajas = new Map();
for (const [ruta_, [min, max]] of Object.entries(formas)) {
  const [, , parte, nodo] = ruta_.split("/");
  if (!ruta_.startsWith("Puestos/") || !nodo) continue;
  const id = parte === "Máquina" ? puestos[unidades.findIndex((u) => ruta_.split("/")[1] === nombrePuesto(u))]?.modelo : parte.replace("Amarre ", "");
  if (!id) continue;
  if (!cajas.has(id)) cajas.set(id, new Box3());
  cajas.get(id).union(new Box3(new Vector3(...min), new Vector3(...max)));
}
for (const [id, caja] of cajas) {
  if (!modelos[id]) continue;
  const local = new Box3();
  modelos[id].getObjectByName("maquina").traverse((o) => {
    if (o.isMesh) local.union(new Box3().setFromBufferAttribute(o.geometry.attributes.position));
  });
  const { x: e } = modelos[id].getObjectByName("maquina").scale;
  const cotas = (c) => c.getSize(new Vector3()).multiplyScalar(e * 1000).toArray();
  comparar("Cotas de " + id, cotas(caja), cotas(local));
}
console.log(
  `${cuenta.comparaciones} comparaciones con ${cuenta.trabajando} personas trabajando, ${cuenta.caminando} caminando, ${cuenta.oficina} en oficinas y ${cuenta.puertas} puertas a medio abrir. Diferencia máxima ${peor.toFixed(4)} mm.`,
);
if (fallos.length || !Object.values(cuenta).every(Boolean)) {
  console.error(fallos.slice(0, 20).join("\n"));
  process.exit(1);
}
