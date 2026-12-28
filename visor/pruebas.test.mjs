import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Box3, Vector3 } from "three";
import { repartir } from "./nave.mjs";
import { poses, situacion } from "./poses.mjs";
import { averias } from "./linea.mjs";
import { fase, lineas, modelo, puesto } from "./nombres.mjs";
import { piezas } from "./pieza.mjs";
import { avanceEn, faseEn, leer, pendientes, recorrido } from "./turno.mjs";

const archivos = "../build/u45/app/ui/";
const base = readFileSync(archivos + "turno.jsonl.gz");
const turno = await leer(base);
const { inicio_s, fin_s } = turno.config;

const json = (nombre) => JSON.parse(readFileSync(archivos + nombre));
const fichas = json("maquinas.json");

test("los 116 puestos usan un modelo a escala 1 con todos los nodos de su ficha", async () => {
  const { puestos, reserva } = repartir(
    turno.modelo.unidades,
    json("implantacion.json"),
  );
  assert.equal(new Set(puestos).size, 116);
  assert.deepEqual(
    reserva.map((m) => m.bloque),
    ["OP-20-RES", "OP-30-50", "OP-30-50"],
  );
  assert.equal(new Set(puestos.map((m) => m.modelo)).size, 15);
  const cajas = {};
  for (const id of Object.keys(fichas)) {
    const glb = gunzipSync(
      readFileSync(archivos + "maquinas/" + id + ".glb.gz"),
    );
    const { scene } = await new GLTFLoader().parseAsync(
      new Uint8Array(glb).buffer,
      "",
    );
    cajas[id] = new Box3()
      .setFromObject(scene)
      .getSize(new Vector3())
      .toArray();
    const nodos = new Set(
      scene.getObjectByName("maquina").children.map((n) => n.userData.name),
    );
    const {
      movimientos = [],
      piezas: montadas = [],
      dotacion = [],
    } = fichas[id];
    const citados = [
      ...movimientos.flatMap((m) => m.nodos),
      ...[...montadas, ...dotacion].map((x) => x.nodo),
    ];
    assert.deepEqual(
      citados.filter((n) => n !== "amarre" && !nodos.has(n)),
      [],
      id,
    );
  }
  // Envolvente de la ficha de Lagun: ancho, alto y fondo.
  cajas["lagun-l2000"].forEach((v, i) =>
    assert.ok(Math.abs(v - [4.8, 3.385, 3.19][i]) < 0.02, String(v)),
  );
});

test("la lista llega a los 116 puestos con su nombre y el de su máquina", () => {
  const indices = [...lineas(turno.modelo).values()].flat();
  assert.deepEqual(
    indices.toSorted((a, b) => a - b),
    turno.modelo.unidades.map((_, i) => i),
  );
  assert.equal(new Set(turno.modelo.unidades.map(puesto)).size, 116);
  assert.ok(
    !turno.modelo.unidades.some((u) => puesto(u).includes("undefined")),
  );
  assert.ok(json("implantacion.json").every((m) => modelo(m.modelo)));
  assert.equal(fase("ATC_a_9_6"), "Cambio a 9,6");
  assert.equal(fase("verificacion_referencias"), "Verificación referencias");
});

test("los saltos recorren todas las averías que empiezan en el turno", () => {
  const paradas = averias(turno);
  const total = [...turno.porPuesto.values()]
    .flat()
    .filter((e) => e.tipo === "incidentes" && e.inicio_s >= inicio_s).length;
  assert.equal(paradas.length, total);
  assert.ok(paradas.every((a, i) => !i || paradas[i - 1].t <= a.t));
});

test("la puerta abre en carga y descarga y la pieza solo está entre ambas", () => {
  const { ruta } = turno.modelo;
  const op = "CUL-01.2+CUL-01.3+CUL-01.4",
    puerta = "08 Puerta izquierda · abierta",
    culata = {
      cierres: "Culata con el plano inferior terminado",
      laterales: "Culata girada 90 grados",
    };
  let t = 0;
  const historial = ruta[op].fases.map(({ s }, j) => ({
    tipo: "fases",
    operacion: op,
    ciclo: 1,
    fase: j + 1,
    inicio_s: t,
    fin_s: (t += s),
  }));
  const ver = (instante) => {
    const [maquina, cierres, laterales] = poses(
      fichas,
      "lagun-l2000",
      [op],
      situacion(ruta, historial, instante),
    );
    return [
      Math.round(maquina.nodos[puerta][12]),
      cierres.base ? cierres.nodos[culata.cierres] !== null : null,
      laterales.base ? laterales.nodos[culata.laterales] !== null : null,
    ];
  };
  const mitad = (nombre, u) => {
    const e = historial.findLast(
      (x) => ruta[op].fases[x.fase - 1].nombre === nombre,
    );
    return e.inicio_s + u * (e.fin_s - e.inicio_s);
  };
  // La puerta se guarda abierta: 983 mm es cerrada. El amarre cambia durante el relevo.
  const esperado = [
    [mitad("carga_y_amarre", 0), [983, false, null]],
    [mitad("carga_y_amarre", 0.4), [0, false, null]],
    [mitad("carga_y_amarre", 0.6), [0, true, null]],
    [mitad("relevo_bridas", 0.4), [0, true, null]],
    [mitad("relevo_bridas", 0.6), [0, null, true]],
    [mitad("mecanizado", 0.5), [983, null, true]],
    [mitad("desamarre_y_descarga", 0.4), [0, null, true]],
    [mitad("desamarre_y_descarga", 0.6), [0, false, null]],
    [t + 100, [983, false, null]],
  ];
  // En orden inverso para comprobar que el resultado no depende de lo mostrado antes.
  for (const [instante, estado] of esperado.toReversed())
    assert.deepEqual(ver(instante), estado, String(instante));
});

test("un banco conserva la pieza bloqueada y un giro mantiene su eje", () => {
  const { ruta } = turno.modelo;
  const fase = {
    tipo: "fases",
    operacion: "OP-10",
    ciclo: 1,
    fase: 2,
    inicio_s: 0,
    fin_s: 10,
  };
  assert.equal(situacion(ruta, [fase], 20).presente, false);
  assert.equal(
    situacion(ruta, [fase], 20, { tipo: "bloqueos" }).presente,
    true,
  );
  const [horno] = poses(fichas, "nabertherm-w2200", [], { cierre: 1 });
  const m = horno.nodos["13 Puerta batiente · fuera de cuerpo"];
  const bisagra = [1948, 190, 0];
  [0, 1, 2].forEach((i) =>
    assert.ok(
      Math.abs(
        m[i] * bisagra[0] +
          m[4 + i] * bisagra[1] +
          m[8 + i] * bisagra[2] +
          m[12 + i] -
          bisagra[i],
      ) < 1e-9,
    ),
  );
  // La hoja abierta mira hacia el operario y cerrada cruza la boca hacia la izquierda.
  assert.ok(m[0] * 2200 + m[4] * -1200 + m[12] < 700);
});

test("la cesta entra en el horno con el carro y solo está mientras hay piezas", () => {
  const cesta = (presente, cierre) =>
    poses(fichas, "nabertherm-w2200", ["OP-80"], {
      presente,
      cierre,
      operacion: "OP-80",
    })[1].base;
  assert.equal(cesta(false, 0), null);
  const fuera = cesta(true, 0),
    dentro = cesta(true, 1);
  assert.deepEqual(fuera.slice(12, 15), [1135, -1135, 640]);
  assert.deepEqual(dentro.slice(12, 15), [1135, 1445, 640]);
  // El lado largo de la cesta sigue el fondo del horno.
  assert.ok(Math.abs(dentro[1] - 1) < 1e-12);
});

test("cada misión tiene un recorrido entre accesos", () => {
  const vias = json("pasillos.json");
  const [campos, ...filas] = JSON.parse(
    gunzipSync(base).toString().split("\n")[1],
  ).eventos.misiones;
  for (const fila of filas) {
    const k =
      fila[campos.indexOf("origen")] + "/" + fila[campos.indexOf("destino")];
    assert.ok(vias[k]?.length >= 2, k);
  }
});

test("la última llegada anterior al cierre pertenece al turno", () => {
  for (const [f, wip, salidas] of turno.indicadores(fin_s)) {
    assert.equal(wip, turno.balance[f].final);
    assert.equal(salidas, turno.balance[f].buenas);
  }
  const enPlanta = turno
    .activos(fin_s)
    .filter((e) => e.tipo !== "misiones" || e.entrega_s >= fin_s);
  const ids = enPlanta.flatMap((e) => e.piezas.map((i) => e.familia + i));
  assert.equal(ids.length, new Set(ids).size);
  assert.equal(
    ids.length,
    turno.indicadores(fin_s).reduce((n, f) => n + f[1], 0),
  );
});

test("salto de tiempo, ocupación previa y límite exacto de fase", () => {
  const activas = turno.activos(inicio_s);
  const anterior = activas.find(
    (e) => e.tipo === "fases" && e.inicio_s < inicio_s,
  );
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
  const caras = new Float32Array(
    datos.buffer,
    datos.byteOffset,
    datos.length / 4,
  );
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
  const historial = [
    tramo(0, 10),
    { tipo: "incidentes", inicio_s: 10, fin_s: 100 },
    tramo(100, 130),
  ];
  for (const [t, hecho] of [
    [5, 5],
    [50, 10],
    [110, 20],
  ])
    assert.deepEqual(
      [faseEn(historial, t).hecho, faseEn(historial, t).total],
      [hecho, 40],
    );
});

test("cada operación de corte tiene superficies y las combinadas avanzan por orden", () => {
  const modelos = piezas(
    new Uint8Array(gunzipSync(readFileSync(archivos + "piezas.bin.gz"))),
  );
  const { ruta } = turno.modelo;
  for (const [operacion, { familia, fases }] of Object.entries(ruta)) {
    const cortes = fases.flatMap((f, j) =>
      f.nombre === "mecanizado" ? [j + 1] : [],
    );
    const subs = operacion.split("+");
    if (!cortes.length) continue;
    assert.deepEqual(
      cortes.map(
        (fase) =>
          avanceEn(ruta, {
            e: { operacion, familia, fase },
            hecho: 1,
            total: 2,
          }).op,
      ),
      subs,
    );
    for (const op of subs)
      assert.ok(
        modelos[familia].grupos.some((g) => g.ops.includes(op)),
        op,
      );
  }
  for (const { triangulos, base, grupos, vertices } of Object.values(modelos)) {
    const suma = grupos
      .flatMap((g) => g.rasgos)
      .reduce((s, r) => s + r.triangulos, base);
    assert.deepEqual([suma, vertices.length], [triangulos, triangulos * 9]);
  }
});
