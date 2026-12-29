// Compara lo medido en Omniverse con las poses, el plano y los GLB de la aplicación compilada.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Box3, Matrix4, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { esquemas } from "./esquemas.mjs";
import { repartir } from "./nave.mjs";
import { puesto as nombrePuesto } from "./nombres.mjs";
import { oficinistas } from "./oficinas.mjs";
import { plantilla } from "./personal.mjs";
import { PARTES, agarres, esqueleto } from "./personas.mjs";
import { puesto, situacion } from "./poses.mjs";
import { clave, leer } from "./turno.mjs";

const UI = new URL("../build/u45/app/ui/", import.meta.url);
const TOLERANCIA_MM = 0.01;
const { escena, nodos, cotas_mm } = JSON.parse(readFileSync(process.argv[2]));
const json = (nombre) => JSON.parse(readFileSync(new URL(nombre, UI)));
const fichas = json("maquinas.json");
const turno = await leer(readFileSync(new URL("turno.jsonl.gz", UI)));
if (escena.ejecucion !== turno.meta.runId)
  throw Error("La escena es de otro turno");
const { unidades, ruta, plano } = turno.modelo;
const { puestos } = repartir(unidades, json("implantacion.json"));

const libres = plantilla(turno.modelo, fichas, puestos, json("a_pie.json"), turno.porPuesto);
const enPlano = new Matrix4().setPosition(-plano.largo_m / 2, 0, plano.ancho_m / 2);

let comparados = 0,
  andando = 0,
  moviendo = 0,
  manos = 0,
  peor = 0;
const fallos = [];
function comparar(donde, a, b) {
  comparados++;
  const error =
    a && b
      ? Math.max(...a.map((v, i) => Math.abs(v - b[i])))
      : a || b
        ? Infinity
        : 0;
  peor = Math.max(peor, error);
  if (!(error <= TOLERANCIA_MM)) fallos.push(donde + ": " + error);
}
for (const [codigo, medidos] of Object.entries(nodos)) {
  const t = escena.inicio_s + codigo * escena.segundos_por_codigo;
  // Quien no está en una tarea, con la cadera, las manos y los pies donde los pone la aplicación.
  if (!escena.solo)
    for (const { nombre, destino, postura, lugar } of [...libres(t), ...oficinistas(t)]) {
      const huesos = postura && esqueleto(postura);
      const base = lugar ? new Matrix4().setPosition(...lugar) : enPlano;
      PARTES.forEach((parte, i) =>
        comparar(
          `${nombre}/${parte} en ${t}`,
          medidos[`${nombre}/${parte}`]?.slice(12, 15).map((v) => v * 1000),
          huesos && huesos[i].premultiply(base).elements.slice(12, 15).map((v) => v * 1000),
        ),
      );
      if (postura && destino !== undefined) andando++;
    }
  const ocupadas = new Map(
    turno
      .activos(t)
      .filter((e) => e.recurso && e.tipo !== "colas")
      .map((e) => [clave(e), e]),
  );
  unidades.forEach((u, j) => {
    const m = medidos[nombrePuesto(u) + "/Máquina"];
    // Una escena de prueba puede tener un solo puesto.
    if (!m) return;
    const { modelo, x_m, y_m, giro_grados } = puestos[j];
    const nombre = nombrePuesto(u);
    const operaciones = Object.keys(ruta).filter(
      (op) => ruta[op].recurso === u.recurso,
    );
    const e = ocupadas.get(clave(u));
    const s = situacion(turno.modelo, fichas[modelo], turno.porPuesto.get(clave(u)) ?? [], t, e);
    // La máquina mira al plano: la posición y el giro salen de la implantación, en mm.
    const g = (giro_grados * Math.PI) / 180;
    comparar(
      nombre,
      [m[12], m[13], m[14], m[0], m[2]].map((v) => v * 1000),
      [
        (x_m - plano.largo_m / 2) * 1000,
        0,
        (plano.ancho_m / 2 - y_m) * 1000,
        Math.cos(g),
        -Math.sin(g),
      ],
    );
    const { partes, persona } = puesto(fichas, modelo, operaciones, s);
    const [maquina, ...montados] = partes;
    for (const [nodo, pose] of Object.entries(maquina.nodos)) {
      comparar(
        `${nombre}/${nodo} en ${t}`,
        medidos[`${nombre}/Máquina/${nodo}`],
        pose,
      );
      if (/puerta/i.test(nodo) && s.apertura > 0 && s.apertura < 1) moviendo++;
    }
    for (const a of montados)
      for (const [nodo, pose] of Object.entries(a.nodos))
        comparar(
          `${nombre}/${nodo} en ${t}`,
          medidos[`${nombre}/Amarre ${a.modelo}/${nodo}`],
          a.base && pose,
        );
    // Las manos medidas en la escena tienen que estar en lo que tocan, y los pies, en su sitio.
    const huesos = PARTES.map((parte) => medidos[`${nombre}/Operario/${parte}`]);
    comparar(nombre + "/Operario en " + t, huesos[0] && [0], persona && [0]);
    if (!persona || !huesos[0]) return;
    manos++;
    const alPuesto = new Matrix4()
      .makeRotationY(g)
      .setPosition(x_m - plano.largo_m / 2, 0, plano.ancho_m / 2 - y_m)
      .invert();
    const enPuesto = (v) => {
      const p = v.applyMatrix4(alPuesto);
      return [p.x * 1000, -p.z * 1000, p.y * 1000];
    };
    const matrices = huesos.map((h) => new Matrix4().fromArray(h));
    agarres(matrices).forEach((mano, i) =>
      comparar(`${nombre}/mano ${i} en ${t}`, enPuesto(mano), [...persona.manos[i]]),
    );
    const pelvis = enPuesto(new Vector3().setFromMatrixPosition(matrices[0]));
    const lejos = Math.hypot(pelvis[0] - persona.sitio[0], pelvis[1] - persona.sitio[1]);
    // La cadera retrocede al inclinarse, como mucho 12 cm.
    if (!(lejos < 120)) fallos.push(`${nombre}/Operario fuera de su sitio: ${lejos}`);
  });
}
for (const id of Object.keys(fichas).filter((k) => !(k in esquemas))) {
  const glb = gunzipSync(
    readFileSync(new URL("maquinas/" + id + ".glb.gz", UI)),
  );
  const { scene } = await new GLTFLoader().parseAsync(
    new Uint8Array(glb).buffer,
    "",
  );
  const { x, y, z } = new Box3().setFromObject(scene).getSize(new Vector3());
  comparar(
    "Cotas de " + id,
    cotas_mm["_" + id.replaceAll("-", "_")],
    [x, z, y].map((v) => v * 1000),
  );
}
console.log(
  `${comparados} comparaciones, ${moviendo} con la puerta a medio abrir y ${manos} personas trabajando y ${andando} de camino. Diferencia máxima ${peor} mm.`,
);
if (fallos.length || !moviendo) {
  console.error(fallos.slice(0, 20).join("\n"));
  process.exit(1);
}
