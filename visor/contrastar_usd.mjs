// Compara lo medido en Omniverse con las poses, el plano y los GLB de la aplicación compilada.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Box3, Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { repartir } from "./nave.mjs";
import { puesto } from "./nombres.mjs";

const UI = new URL("../build/u45/app/ui/", import.meta.url);
const { poses, situacion } = await import(new URL("poses.mjs", UI));
const { clave, leer } = await import(new URL("turno.mjs", UI));
const TOLERANCIA_MM = 0.01;
const { escena, nodos, cotas_mm } = JSON.parse(readFileSync(process.argv[2]));
const json = (nombre) => JSON.parse(readFileSync(new URL(nombre, UI)));
const fichas = json("maquinas.json");
const turno = await leer(readFileSync(new URL("turno.jsonl.gz", UI)));
if (escena.ejecucion !== turno.meta.runId)
  throw Error("La escena es de otro turno");
const { unidades, ruta, plano } = turno.modelo;
const { puestos } = repartir(unidades, json("implantacion.json"));

let comparados = 0,
  moviendo = 0,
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
  const ocupadas = new Map(
    turno
      .activos(t)
      .filter((e) => e.recurso && e.tipo !== "colas")
      .map((e) => [clave(e), e]),
  );
  unidades.forEach((u, j) => {
    const m = medidos[puesto(u) + "/Máquina"];
    // Una escena de prueba puede tener un solo puesto.
    if (!m) return;
    const { modelo, x_m, y_m, giro_grados } = puestos[j];
    const nombre = puesto(u);
    const operaciones = Object.keys(ruta).filter(
      (op) => ruta[op].recurso === u.recurso,
    );
    const e = ocupadas.get(clave(u));
    const s = situacion(ruta, turno.porPuesto.get(clave(u)) ?? [], t, e);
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
    const [maquina, ...montados] = poses(fichas, modelo, operaciones, s);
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
  });
}
for (const id of Object.keys(fichas)) {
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
  `${comparados} comparaciones, ${moviendo} con la puerta a medio abrir. Diferencia máxima ${peor} mm.`,
);
if (fallos.length || !moviendo) {
  console.error(fallos.slice(0, 20).join("\n"));
  process.exit(1);
}
