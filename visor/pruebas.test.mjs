import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Box3, Vector3 } from "three";
import { repartir } from "./nave.mjs";
import { aplicar, puesto as ver, situacion } from "./poses.mjs";
import { agarres, apoyos, esqueleto } from "./personas.mjs";
import { esquemas } from "./esquemas.mjs";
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
const poses = (...args) => ver(...args).partes;

// Un ciclo de la operación con las duraciones de la ruta. Las fases con persona salen del turno.
function cicloDe(op) {
  const { recurso, fases } = turno.modelo.ruta[op];
  const atendidas = new Set(
    [...turno.porPuesto.values()]
      .flat()
      .filter((e) => e.operacion === op && e.persona != null)
      .map((e) => e.fase),
  );
  let t = 0;
  return fases.map(({ nombre, s }, j) => ({
    tipo: "fases",
    recurso,
    operacion: op,
    ciclo: 1,
    fase: j + 1,
    nombre,
    persona: atendidas.has(j + 1) ? 0 : null,
    inicio_s: t,
    fin_s: (t += s),
  }));
}
const enCurso = (historial, t) => historial.find((e) => e.inicio_s <= t && t < e.fin_s);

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
    if (id in esquemas) continue;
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
  const op = "CUL-01.2+CUL-01.3+CUL-01.4",
    puerta = "08 Puerta izquierda · abierta",
    culata = {
      cierres: "Culata con el plano inferior terminado",
      laterales: "Culata girada 90 grados",
    };
  const historial = cicloDe(op);
  const t = historial.at(-1).fin_s;
  const ver = (instante) => {
    const [maquina, cierres, laterales] = poses(
      fichas,
      "lagun-l2000",
      [op],
      situacion(turno.modelo, fichas["lagun-l2000"], historial, instante, enCurso(historial, instante)),
    );
    return [
      Math.round(maquina.nodos[puerta][12]),
      cierres.base ? cierres.nodos[culata.cierres] !== null : null,
      laterales.base ? laterales.nodos[culata.laterales] !== null : null,
    ];
  };
  const mitad = (nombre, u) => {
    const e = historial.findLast((x) => x.nombre === nombre);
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
  const banco = (fase, actual) =>
    situacion(turno.modelo, fichas["banco-ciguenal"], [fase], 20, actual).presente;
  const fase = {
    tipo: "fases",
    operacion: "OP-10",
    ciclo: 1,
    fase: 2,
    inicio_s: 0,
    fin_s: 10,
  };
  assert.equal(banco(fase), false);
  assert.equal(banco(fase, { tipo: "bloqueos" }), true);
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

test("la tapa pasa de las manos al útil sin saltos y nadie queda dentro al cerrar", () => {
  const LAGUN = "lagun-l2000",
    TAPA = "Tapa de culata · junta arriba";
  const historial = cicloDe("TAP-01");
  const { centro_mm } = fichas["amarre-tapa"].piezas[0];
  const ciclo = historial.at(-1).fin_s;
  const PASO_S = 0.05;
  function instante(t) {
    const s = situacion(turno.modelo, fichas[LAGUN], historial, t, enCurso(historial, t));
    const { partes, persona } = ver(fichas, LAGUN, ["TAP-01"], s);
    const amarre = partes.find((p) => p.modelo === "amarre-tapa");
    const tapa = amarre.nodos[TAPA];
    const manos =
      persona &&
      agarres(esqueleto(persona)).map((p) => [p.x * 1000, -p.z * 1000, p.y * 1000]);
    return {
      s,
      persona,
      manos,
      tapa: tapa && aplicar(amarre.base, aplicar(tapa, centro_mm)),
    };
  }
  const distancia = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
  const instantes = Array.from({ length: Math.floor(ciclo / PASO_S) }, (_, i) => i * PASO_S);
  // En desorden, para comprobar que ningún instante depende del anterior.
  const vistos = new Map(
    instantes.toSorted((a, b) => Math.sin(1e4 * a) - Math.sin(1e4 * b)).map((t) => [t, instante(t)]),
  );
  let antes;
  for (const t of instantes) {
    const { s, persona, manos, tapa } = vistos.get(t);
    if (manos) {
      manos.forEach((m, i) =>
        assert.ok(distancia(m, persona.manos[i]) < 0.1, `mano ${i} estirada en ${t}`),
      );
      // Con una hoja en movimiento, las manos están fuera del plano de las puertas.
      if (s.puerta_i < 1 || s.puerta_d < 1)
        assert.ok(manos.every((m) => m[1] < 200), `mano dentro en ${t}`);
      if (antes?.manos && antes.s.gesto.b.haz === s.gesto.b.haz)
        manos.forEach((m, i) => assert.ok(distancia(m, antes.manos[i]) < 3500 * PASO_S, `tirón en ${t}`));
    }
    if (tapa && antes?.tapa)
      assert.ok(distancia(tapa, antes.tapa) < 2500 * PASO_S, `la tapa salta en ${t}`);
    antes = vistos.get(t);
  }
  const fase = (nombre) => historial.find((e) => e.nombre === nombre);
  const verificacion = fase("verificacion_referencias");
  assert.equal(vistos.get(instantes.findLast((t) => t < verificacion.inicio_s + 10)).s.puerta_d, 1);
  assert.equal(instante(verificacion.fin_s).s.puerta_d, 0);
  // El apriete nuevo sujeta antes de soltar el anterior.
  for (const [nombre, viejo, nuevo] of [
    ["cambio_de_apriete_JA_a_JI1", "JA", "JI1"],
    ["traslado_de_apriete_JI1_a_JI2", "JI1", "JI2"],
  ]) {
    const { inicio_s, fin_s } = fase(nombre);
    for (const t of instantes.filter((x) => inicio_s <= x && x < fin_s))
      assert.ok(Math.max(vistos.get(t).s[viejo], vistos.get(t).s[nuevo] ?? 0) === 1, `suelta en ${t}`);
    assert.equal(instante(fin_s).s[viejo], 0);
  }
});

test("una avería a mitad de la carga deja la tapa apoyada y el gesto se retoma", () => {
  const [carga] = cicloDe("TAP-01");
  const historial = [
    { ...carga, fin_s: 9 },
    { tipo: "incidentes", inicio_s: 9, fin_s: 100 },
    { ...carga, inicio_s: 100, fin_s: 121 },
  ];
  const s = (t) => situacion(turno.modelo, fichas["lagun-l2000"], historial, t, enCurso(historial, t));
  const tapa = (t) =>
    ver(fichas, "lagun-l2000", ["TAP-01"], s(t))
      .partes.find((p) => p.modelo === "amarre-tapa")
      .nodos["Tapa de culata · junta arriba"];
  assert.equal(s(50).gesto.b.pieza, "umbral");
  const { centro_mm } = fichas["amarre-tapa"].piezas[0];
  // Con la mesa en el sitio de carga, 200 mm más cerca de la puerta.
  const [x, y, z] = aplicar(tapa(50), centro_mm);
  assert.deepEqual(
    [x, y - 200, z].map(Math.round),
    fichas["lagun-l2000"].puesto.sitios_pieza.entrada.slice(0, 3),
  );
  assert.deepEqual(s(100).gesto, s(50).gesto);
});

test("al andar, el pie de apoyo no resbala", () => {
  const huella = (f, lado) => [lado * 110, 2000 * f, 0, 0];
  let quietos = 0;
  for (let i = 1; i <= 400; i++) {
    const [a, b] = [i - 1, i].map((k) => apoyos(5, k / 400, huella));
    const parado = a.map((p, k) => p.every((v, n) => Math.abs(v - b[k][n]) < 1e-9));
    assert.ok(parado.some(Boolean), "los dos pies se mueven a la vez en " + i);
    quietos += parado.filter(Boolean).length;
  }
  assert.ok(quietos >= 400);
  assert.deepEqual(apoyos(5, 1, huella).map((p) => p[1]), [2000, 2000]);
});
