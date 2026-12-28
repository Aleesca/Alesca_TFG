import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { equipo } from "./nave.mjs";
import { piezas } from "./pieza.mjs";
import { avanceEn, faseEn, leer, pendientes, recorrido } from "./turno.mjs";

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

test("el ciclo de TAP-01 cabe en sus fases y acaba con todo el corte hecho", () => {
  const { tapa, ruta } = turno.modelo;
  const { fases } = ruta["TAP-01"];
  const estado = recorrido(tapa, fases);
  const n = (nombre) => fases.findIndex((f) => f.nombre === nombre) + 1;
  fases.forEach(({ nombre, s }, j) => {
    if (!tapa.recorrido[nombre]) return;
    // Al empezar, la herramienta sigue en el punto de cambio: la reserva no es negativa.
    assert.deepEqual(estado(j + 1, 0, s).pose.xyz, [0, 0, 0], nombre);
    assert.ok(
      estado(j + 1, s, s).pose.xyz.every((v) => Math.abs(v) < 1e-9),
      nombre,
    );
  });
  const total = fases[n("planeado_con_JI1") - 1].s;
  const antes = estado(n("planeado_con_JI1"), total / 2, total);
  assert.ok(antes.taladros.flat().every((u) => u === 1));
  assert.ok(antes.corte_s > 0 && antes.corte_s < tapa.avance_s);
  assert.equal(estado(n("mandrinado_9.6"), 0, 24).taladros[0].at(-1), 1);
  assert.equal(estado(n("mandrinado_9.6"), 0, 24).taladros[1][0], 0);

  const datos = readFileSync(archivos + "junta.bin");
  const caras = new Float32Array(datos.buffer, datos.byteOffset, datos.length / 4);
  const celdas = pendientes(caras, 0);
  assert.equal(pendientes(caras, estado(fases.length, 1, 1).corte_s), 0);
  const volumen = (celdas * 0.8 ** 2 * tapa.fresa.ap_mm) / 1000;
  assert.ok(Math.abs(volumen / 70.07401 - 1) < 0.01);
  assert.ok(Math.abs((volumen + 3.22445) / tapa.volumen_step_cm3 - 1) < 0.01);
});

test("una fase partida por una avería conserva lo ya mecanizado", () => {
  const tramo = (a, b) => ({
    tipo: "fases",
    operacion: "TAP-01",
    ciclo: 1,
    fase: 10,
    inicio_s: a,
    fin_s: b,
  });
  const historial = [tramo(0, 10), { tipo: "incidentes", inicio_s: 10, fin_s: 100 }, tramo(100, 130)];
  for (const [t, hecho] of [
    [5, 5],
    [50, 10],
    [110, 20],
  ])
    assert.deepEqual([faseEn(historial, t).hecho, faseEn(historial, t).total], [hecho, 40]);
});

test("cada operación de corte tiene superficies y las combinadas avanzan por orden", () => {
  const modelos = piezas(new Uint8Array(gunzipSync(readFileSync(archivos + "piezas.bin.gz"))));
  const { ruta } = turno.modelo;
  for (const [operacion, { familia, fases }] of Object.entries(ruta)) {
    const cortes = fases.flatMap((f, j) => (f.nombre === "mecanizado" ? [j + 1] : []));
    const subs = operacion.split("+");
    if (!cortes.length) continue;
    assert.deepEqual(
      cortes.map((fase) => avanceEn(ruta, { e: { operacion, familia, fase }, hecho: 1, total: 2 }).op),
      subs,
    );
    for (const op of subs)
      assert.ok(
        modelos[familia].grupos.some((g) => g.ops.includes(op)),
        op,
      );
  }
  for (const { triangulos, base, grupos, vertices } of Object.values(modelos)) {
    const suma = grupos.flatMap((g) => g.rasgos).reduce((s, r) => s + r.triangulos, base);
    assert.deepEqual([suma, vertices.length], [triangulos, triangulos * 9]);
  }
});
