import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { equipo } from "./nave.mjs";
import { leer, pendientes, recorrido } from "./turno.mjs";

const archivos = "../build/u45/app/ui/";
const base = readFileSync(archivos + "turno.jsonl.gz");
const turno = await leer(base);
const { inicio_s, fin_s } = turno.config;

test("el catálogo cubre el parque y cada misión tiene un recorrido entre accesos", async () => {
  const glb = gunzipSync(readFileSync(archivos + "nave.glb.gz"));
  const { scene } = await new GLTFLoader().parseAsync(
    glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length),
    "",
  );
  for (const { bloque } of turno.modelo.unidades)
    assert.ok(
      scene.getObjectByName(equipo(bloque))?.children.some((m) => m.userData.parte === "faro"),
      bloque,
    );
  const vias = JSON.parse(readFileSync(archivos + "pasillos.json"));
  const [campos, ...filas] = JSON.parse(gunzipSync(base).toString().split("\n")[1]).eventos.misiones;
  for (const fila of filas) {
    const k = fila[campos.indexOf("origen")] + "/" + fila[campos.indexOf("destino")];
    assert.ok(vias[k]?.length >= 2, k);
  }
});

test("la última llegada anterior al cierre pertenece al turno", () => {
  for (const [f, wip, salidas] of turno.indicadores(fin_s)) {
    assert.equal(wip, turno.balance[f].final);
    assert.equal(salidas, turno.balance[f].buenas);
  }
  const enPlanta = turno.activos(fin_s).filter((e) => e.tipo !== "misiones" || e.entrega_s >= fin_s);
  const ids = enPlanta.flatMap((e) => e.piezas.map((i) => e.familia + i));
  assert.equal(ids.length, new Set(ids).size);
  assert.equal(
    ids.length,
    turno.indicadores(fin_s).reduce((n, f) => n + f[1], 0),
  );
});

test("salto de tiempo, ocupación previa y límite exacto de fase", () => {
  const activas = turno.activos(inicio_s);
  const anterior = activas.find((e) => e.tipo === "fases" && e.inicio_s < inicio_s);
  assert.ok(!turno.activos(anterior.fin_s).includes(anterior));
  assert.deepEqual(turno.activos(inicio_s), activas);
});

test("la lectura rechaza una ejecución alterada", async () => {
  const datos = gunzipSync(base);
  datos[datos.length - 2] ^= 1;
  await assert.rejects(leer(gzipSync(datos)), /Huella/);
});

test("primer contacto reversible y volumen frente al corte plano del estudio", () => {
  const ruta = recorrido(turno.modelo.tapa);
  const datos = readFileSync(archivos + "junta.bin");
  const caras = new Float32Array(datos.buffer, datos.byteOffset, datos.length / 4);
  const n = pendientes(caras, 0);
  const mitad = pendientes(caras, 12);
  assert.equal(ruta.pasos.length, 7);
  assert.ok(Math.abs(ruta.fin - 24.016) < 0.01);
  assert.ok(mitad > 0 && mitad < n);
  assert.equal(pendientes(caras, ruta.fin), 0);
  assert.equal(pendientes(caras, 12), mitad);
  const volumen = (n * 0.8 ** 2 * turno.modelo.tapa.fresa.ap_mm) / 1000;
  assert.ok(Math.abs(volumen / 70.07401 - 1) < 0.01);
  assert.ok(Math.abs((volumen + 3.22445) / turno.modelo.tapa.volumen_step_cm3 - 1) < 0.01);
});
