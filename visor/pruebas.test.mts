import type { Fase, Movimiento, Ocupacion } from "./datos.mjs";
import type { Pieza } from "./maquinas.mjs";
import type { Rasgo, Solido } from "./proceso.mjs";
import { json } from "./recursos.mjs";
import { situar } from "./informe.mjs";
import { preparacion } from "./tareas.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { Box3, BoxGeometry, Raycaster, Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, Triangle, Vector3 } from "three";
import { camara, nave, repartir, visibilidad } from "./nave.mjs";
import { anexos, aplicar, puesto as ver, sitioEn, situacion } from "./poses.mjs";
import { espejo } from "./espejo.mjs";
import { equipar } from "./interiores.mjs";
import { figura, personaje } from "./personajes.mjs";
import { conectarPisos, oficinistas, tramo } from "./oficinas.mjs";
import { plantilla } from "./personal.mjs";
import { PARTES, type Cuerpo, type Postura, agarres, apoyos, cuerpos, delCuerpo, esqueleto, pisar, suelta } from "./personas.mjs";
import { esquemas } from "./esquemas.mjs";
import { carretillas } from "./carretillas.mjs";
import { consultas } from "./existencias.mjs";
import { ficha, horario, suceso } from "./informe.mjs";
import { averias, pistaRecurso, recursosGantt, tramos } from "./linea.mjs";
import { ratoEn } from "./agenda.mjs";
import { rotulo } from "./letras.mjs";
import { recintos } from "./recintos.mjs";
import { filas, historia } from "./logistica.mjs";
import { volumenes } from "./contactos.mjs";
import { AL_MANDO, barreras, logistica } from "./logistica3d.mjs";
import { COLOR, fase, lineas, modelo, puesto } from "./nombres.mjs";
import { enCaja, enPatio, modulos, retrocesos } from "./patio.mjs";
import { celdaPieza, piezaEnCurso } from "./pieza.mjs";
import { UTILES, piezas, procesoEn, rasgosDe, trabajados } from "./proceso.mjs";
import { galerias } from "./reservas.mjs";
import { diferencial, resultados } from "./resultados.mjs";
import { celdaTapa } from "./tapa.mjs";
import { avanceEn, clave, faseEn, leer, pendientes, recorrido } from "./turno.mjs";
import { separacion, trafico } from "./vehiculos.mjs";

function incidente(inicio_s: number, fin_s: number) {
  const parada = [...turno.porPuesto.values()].flat().find((e) => e.tipo === "incidentes");
  assert.ok(parada);
  return { ...parada, inicio_s, fin_s };
}
const archivos = "../build/plantasim/recursos/";
const base = readFileSync(archivos + "turno.jsonl.gz");
const turno = await leer(base);
const { inicio_s, fin_s } = turno.config;

// El modelo de la planta con los sólidos de las piezas, como lo recibe el simulador.
const planta = { ...turno.modelo, piezas: piezas(new Uint8Array(gunzipSync(readFileSync(archivos + "piezas.bin.gz")))) };

const fichas = json("maquinas.json");
const poses = (...args: Parameters<typeof ver>) => ver(...args).partes;

// Dónde quedan las manos de esa persona, en mm del puesto.
const manosDe = (postura: Postura, cuerpo: Cuerpo = "hombre") =>
  agarres(esqueleto(postura, cuerpo), postura.agarre).map((p) => [p.x * 1000, -p.z * 1000, p.y * 1000]);
// Un ciclo de la operación con las duraciones de la ruta. Las fases con persona salen del turno.
function cicloDe(op: string) {
  const { recurso, fases } = turno.modelo.ruta[op];
  const atendidas = new Set(
    [...turno.porPuesto.values()]
      .flat()
      .filter((e) => e.operacion === op && e.persona != null)
      .map((e) => e.fase),
  );
  let t = 0;
  return fases.map(({ nombre, s }, j): Fase & { nombre: string } => ({
    id: j, unidad: 0, solicitud_s: t, visitas: [], piezas: [], familia: turno.modelo.ruta[op].familia,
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
const enCurso = (historial: Ocupacion[], t: number) => historial.find((e) => e.inicio_s <= t && t < e.fin_s);
const { puestos: instalados } = repartir(turno.modelo.unidades, json("implantacion.json"));
const modeloDe = Object.fromEntries(turno.modelo.unidades.map((u, i) => [u.recurso, instalados[i].modelo]));
const distancia = (a: number[], b: number[]) => Math.hypot(...a.map((v, i) => v - b[i]));

// El puesto en cada instante de un ciclo. Se calcula en desorden, así que ninguno puede depender del anterior.
function filmar(op: string, paso_s: number) {
  const historial = cicloDe(op),
    { recurso } = turno.modelo.ruta[op],
    id = modeloDe[recurso],
    operaciones = Object.keys(turno.modelo.ruta).filter((o) => turno.modelo.ruta[o].recurso === recurso);
  function instante(t: number) {
    const s = situacion(planta, fichas[id], historial, t, enCurso(historial, t));
    const { partes, persona } = ver(fichas, id, operaciones, s);
    // Centro de cada nodo visible, con las piezas aparte.
    const piezas = new Map<string, number[]>(),
      equipo = new Map<string, number[]>();
    for (const { modelo, base, nodos } of partes)
      for (const [nodo, m] of Object.entries(nodos)) {
        const pieza = fichas[modelo]?.piezas?.find((p) => p.nodo === nodo);
        if (base && m)
          (pieza ? piezas : equipo).set(nodo, aplicar(base, aplicar(m, pieza?.centro_mm ?? [0, 0, 0])));
      }
    return {
      s,
      persona,
      piezas,
      equipo,
      manos: persona && cuerpos.map((c) => manosDe(persona, c)),
    };
  }
  const instantes = Array.from({ length: Math.floor(historial.at(-1)!.fin_s / paso_s) }, (_, i) => i * paso_s);
  const vistos = new Map(
    instantes.toSorted((a, b) => Math.sin(1e4 * a) - Math.sin(1e4 * b)).map((t) => [t, instante(t)]),
  );
  return { historial, instante, instantes, vistos };
}

test("los 117 puestos usan un modelo a escala 1 con todos los nodos de su ficha", async () => {
  const { puestos, reserva } = repartir(
    turno.modelo.unidades,
    json("implantacion.json"),
  );
  assert.equal(new Set(puestos).size, 117);
  assert.deepEqual(
    reserva.map((m) => m.bloque),
    ["OP-20-RES", "OP-30-50", "OP-30-50"],
  );
  assert.equal(new Set(puestos.map((m) => m.modelo)).size, 16);
  const cajas: Record<string, number[]> = {};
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
      scene.getObjectByName("maquina")!.children.map((n) => n.userData.name),
    );
    const {
      movimientos = [],
      piezas: montadas = [],
      dotacion = [],
      utillaje = [],
      anexos: anejos = [],
      carcasa = [],
    } = fichas[id];
    const citados = [
      ...carcasa,
      ...utillaje.flatMap((u) => u.nodos),
      ...anejos.flatMap((a) => Object.values(a.nodos ?? {})),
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

test("la lista llega a los 117 puestos con su nombre y el de su máquina", () => {
  const indices = [...lineas(turno.modelo).values()].flat();
  assert.deepEqual(
    indices.toSorted((a, b) => a - b),
    turno.modelo.unidades.map((_, i) => i),
  );
  assert.equal(new Set(turno.modelo.unidades.map(puesto)).size, 117);
  assert.ok(
    !turno.modelo.unidades.some((u) => puesto(u).includes("undefined")),
  );
  assert.ok(json("implantacion.json").every((m) => modelo(m.modelo)));
  assert.equal(fase("ATC_a_9_6"), "Cambio a 9,6");
  assert.equal(fase("verificacion_referencias"), "Verificación referencias");
});

test("los resultados reparten el turno entero de cada puesto y señalan un posible cuello por familia", () => {
  const { grupos } = resultados(turno);
  const puestos = grupos.flatMap((g) => g.puestos);
  assert.equal(new Set(puestos.map((p) => p.i)).size, 117);
  for (const p of puestos)
    assert.ok(Math.abs(Object.values(p.reparto).reduce((a, b) => a + b) - 1) < 1e-9, p.nombre);
  // Una parada que empieza antes del turno y acaba dentro solo cuenta desde que empieza el turno.
  const u = turno.modelo.unidades[0];
  const cortado = { ...turno, colas: [], porPuesto: new Map([[clave(u), [incidente(inicio_s - 3600, inicio_s + (fin_s - inicio_s) / 4)]]]) };
  const suyo = resultados(cortado).grupos.flatMap((g) => g.puestos).find((p) => p.i === 0)!;
  assert.deepEqual([suyo.reparto.incidentes, suyo.reparto.libre, suyo.trabajando], [0.25, 0.75, 0]);
  assert.deepEqual(grupos.filter((g) => g.cuello).map((g) => g.linea), ["Culata", "Tapa", "Cigüeñal"]);
});

test("el diferencial resta A de B por unidad y rechaza puestos desplazados", () => {
  const vacio = {...turno,porPuesto:new Map()};
  const delta = diferencial(vacio,turno);
  assert.equal(delta.length,117);
  assert.ok(delta.some(([uso])=>uso>0));
  assert.deepEqual(diferencial(turno,vacio),delta.map(f=>f.map(x=>x ? -x : 0)));
  const otro = {...turno,modelo:{...turno.modelo,unidades:turno.modelo.unidades.toReversed()}};
  assert.throws(()=>diferencial(turno,otro),/implantación/);
});

test("las pistas conservan el instante absoluto y el puesto de la atención", () => {
  const recursos = recursosGantt(turno);
  const lab = recursos.findIndex((r) => "equipo" in r && r.equipo === "CMM");
  const ensayos = pistaRecurso(turno, lab);
  assert.deepEqual(ensayos.map((e) => e.t), turno.ensayos.filter((e) => e.equipo === "CMM").map((e) => Math.max(inicio_s,e.inicio_s)));
  const persona = recursos.findIndex((r) => "persona" in r);
  const pista = pistaRecurso(turno, persona);
  const atencion = pista[0];
  const u = turno.modelo.unidades[atencion.i!];
  assert.ok(tramos(turno, u).some((b) => b.k === "manual" && b.t === atencion.t));
  for (let i = 1; i < pista.length; i++) assert.ok(pista[i - 1].b <= pista[i].a + 1e-9);
  const p = resultados(turno).grupos.flatMap((g) => g.puestos).find((p) => p.i === atencion.i)!;
  assert.ok(p.saltos.manual!.t <= atencion.t);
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
  const t = historial.at(-1)!.fin_s;
  const ver = (instante: number) => {
    const [maquina, cierres, laterales] = poses(
      fichas,
      "lagun-l2000",
      [op],
      situacion(planta, fichas["lagun-l2000"], historial, instante, enCurso(historial, instante)),
    );
    return [
      Math.round(maquina.nodos[puerta]![12]),
      cierres.base ? cierres.nodos[culata.cierres] !== null : null,
      laterales.base ? laterales.nodos[culata.laterales] !== null : null,
    ];
  };
  const mitad = (nombre: string, u: number) => {
    const e = historial.findLast((x) => x.nombre === nombre);
    assert.ok(e);
    return e.inicio_s + u * (e.fin_s - e.inicio_s);
  };
  // La puerta se guarda abierta: 983 mm es cerrada. El marco cuelga de la pluma hasta que se monta en el relevo.
  const esperado: [number, (number | boolean | null)[]][] = [
    [mitad("carga_y_amarre", 0), [983, true, false]],
    [mitad("carga_y_amarre", 0.1), [0, true, false]],
    [mitad("carga_y_amarre", 0.6), [0, true, false]],
    [mitad("relevo_bridas", 0.4), [0, true, false]],
    [mitad("relevo_bridas", 0.9), [0, null, true]],
    [mitad("mecanizado", 0.5), [983, null, true]],
    [mitad("desamarre_y_descarga", 0.2), [0, null, true]],
    [mitad("desamarre_y_descarga", 0.4), [0, true, false]],
    [t + 100, [983, false, false]],
  ];
  // En orden inverso para comprobar que el resultado no depende de lo mostrado antes.
  for (const [instante, estado] of esperado.toReversed())
    assert.deepEqual(ver(instante), estado, String(instante));
});

test("un banco conserva la pieza bloqueada y un giro mantiene su eje", () => {
  const banco = (fase: Fase, actual?: Ocupacion) =>
    situacion(planta, fichas["banco-ciguenal"], [fase], 20, actual).presente;
  const fase = { ...cicloDe("OP-10")[1], inicio_s: 0, fin_s: 10 };
  assert.equal(banco(fase), false);
  assert.equal(banco(fase, { ...fase, tipo: "bloqueos", operacion: undefined, fase: undefined, persona: undefined }), true);
  const [horno] = poses(fichas, "nabertherm-w2200", [], situacion(planta, fichas["nabertherm-w2200"], [], 0));
  const m = horno.nodos["13 Puerta batiente · fuera de cuerpo"];
  assert.ok(m);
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

// Nadie trabaja y la pieza está en su asiento.
const REPOSO = situacion(planta, fichas["nabertherm-w2200"], [], 0);
const APOYADA = { ...preparacion(0).a, piezas: ["asiento"], apoyos: ["asiento"], cual: 0 };
const EN_SU_SITIO = { a: APOYADA, b: APOYADA, u: 1, empieza: true };
test("lo que cada equipo de carga apoya en el suelo es lo que reserva su ficha", () => {
  let equipos = 0;
  for (const [id, m] of Object.entries(fichas))
    for (const { modelo, operaciones = Object.keys(m.tareas ?? {}), suelo_mm } of m.anexos ?? []) {
      if (!suelo_mm) continue;
      const parte = poses(fichas, id, operaciones, situacion(planta, m, [], 0)).find((p) => p.modelo === modelo);
      assert.ok(parte?.base);
      const apoyos: number[][] = [];
      esquemas[modelo as keyof typeof esquemas]().traverse((malla) => {
        const pose = parte.nodos[malla.userData.name];
        if (!(malla instanceof Mesh) || pose === null) return;
        const { array } = malla.geometry.attributes.position,
          caja = new Box3();
        for (let i = 0; i < array.length; i += 3) {
          const punto = aplicar(pose ?? [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], [array[i], array[i + 1], array[i + 2]]);
          const [x, y, z] = aplicar(parte.base!, punto);
          if (z < 1) caja.expandByPoint(new Vector3(x, y, 0));
        }
        if (!caja.isEmpty()) apoyos.push([caja.min.x, caja.min.y, caja.max.x, caja.max.y]);
      });
      assert.equal(apoyos.length, suelo_mm.length, id);
      apoyos.flat().forEach((v, i) => assert.ok(Math.abs(v - suelo_mm.flat()[i]) < 0.1, `${id}: ${apoyos}`));
      equipos++;
    }
  assert.equal(equipos, 10);
});

test("la cesta entra en el horno con el carro y solo está mientras hay piezas", () => {
  const cesta = (presente: boolean, cierre: number) =>
    poses(fichas, "nabertherm-w2200", ["OP-80"], {
      ...REPOSO, presente,
      cierre,
      carro_dentro: cierre,
      operacion: "OP-80",
      gesto: EN_SU_SITIO,
    })[1].base;
  assert.equal(cesta(false, 0), null);
  const fuera = cesta(true, 0),
    dentro = cesta(true, 1);
  assert.ok(fuera && dentro);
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

test("los vehículos no saltan ni corren y la carretilla deja la cesta antes de que empiece la carga", () => {
  const en = (t: number) => vehiculos(turno.misiones.filter((m) => m.inicio_s <= t && t < m.fin_s), t);
  const PASO_S = 0.5;
  let antes: ReturnType<typeof en> = [];
  for (let t = inicio_s + 1; t < inicio_s + 14400; t += PASO_S) {
    const ahora = en(t);
    assert.equal(ahora.filter((v) => v.flota === "termico" && !v.apoyada).length, 1);
    ahora.forEach((v) => {
      const w = antes.find((w) => w.flota === v.flota && w.viaje === v.viaje && !w.apoyada);
      if (!w || v.apoyada) return;
      const d = distancia(v.xy, w.xy);
      assert.ok(d <= 2 * PASO_S, `${v.flota} a ${d / PASO_S} m/s en ${t}`);
      assert.ok(Math.abs(Math.sin(((v.giro - w.giro) * Math.PI) / 360)) < 0.4, `${v.flota} gira de golpe en ${t}`);
    });
    antes = ahora;
  }
  // En cuanto empieza la carga la cesta ya está en el carro y la carretilla se ha apartado.
  turno.modelo.unidades.forEach((u, j) => {
    const { puesto, amarres } = fichas[instalados[j].modelo];
    if (!puesto?.carretilla_mm) return;
    const [cx, cy] = amarres[0].lugar.desplaza_mm.map((v, k) => v / 1000 + [instalados[j].x_m, instalados[j].y_m, 0][k]);
    for (const e of turno.porPuesto.get(clave(u))!.filter((x) => x.tipo === "fases" && x.fase === 1 && x.inicio_s > inicio_s + 60)) {
      const cestas = (t: number) => en(t).filter((v) => v.cargado && distancia([v.xy[0] + 1.838, v.xy[1]], [cx, cy]) < 0.01);
      assert.equal(cestas(e.inicio_s - 0.1).length, 1, "sin cesta en " + e.inicio_s);
      assert.equal(cestas(e.inicio_s + 0.1).length, 0);
    }
  });
});

test("la última llegada anterior al cierre pertenece al turno", () => {
  for (const [f, wip, salidas] of turno.indicadores(fin_s)) {
    assert.equal(wip, turno.balance[f].final);
    assert.equal(salidas, turno.balance[f].buenas);
  }
  const enPlanta = turno
    .activos(fin_s)
    .filter((e) => e.tipo !== "misiones" || e.entrega_s >= fin_s);
  const ids = enPlanta.flatMap((e) => e.piezas.map((i) => String(e.familia) + i));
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
  assert.ok(anterior);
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
  const n = (nombre: string) => fases.findIndex((f) => f.nombre === nombre) + 1;
  fases.forEach(({ nombre, s }, j) => {
    if (!tapa.recorrido[nombre]) return;
    // Al empezar, la herramienta sigue en el punto de cambio: la reserva no es negativa.
    assert.deepEqual(estado(j + 1, 0, s).pose!.xyz, [0, 0, 0], nombre);
    assert.ok(
      estado(j + 1, s, s).pose!.xyz.every((v) => Math.abs(v) < 1e-9),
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
  const tramo = (a: number, b: number) => ({
    ...cicloDe("TAP-01")[9],
    operacion: "TAP-01",
    ciclo: 1,
    fase: 10,
    inicio_s: a,
    fin_s: b,
  });
  const historial = [
    tramo(0, 10),
    incidente(10, 100),
    tramo(100, 130),
  ];
  for (const [t, hecho] of [
    [5, 5],
    [50, 10],
    [110, 20],
  ])
    assert.deepEqual(
      [faseEn(historial, t)!.hecho, faseEn(historial, t)!.total],
      [hecho, 40],
    );
});

test("la retirada de la broca no vuelve a llenar la galería terminada", () => {
  const historial = cicloDe("OP-60");
  const corte = historial.find((e) => e.nombre === "proceso_de_estacion")!;
  const galerias = rasgosDe(planta.piezas.CIG, "OP-60");
  let antes = [0, 0, 0, 0];
  for (let t = corte.inicio_s; t < corte.fin_s; t += 0.05) {
    const p = procesoEn(planta, faseEn(historial, t)!);
    const hechos = galerias.map((r, k) => trabajados(r, k, p!));
    hechos.forEach((n, k) => assert.ok(n >= antes[k], `galería ${k} en ${t}`));
    antes = hechos;
  }
  assert.deepEqual(antes, galerias.map((r) => r.triangulos));
});

test("los STEP de entrada conservan reservas y los siete pasos cónicos de la tapa", () => {
  for (const [familia, eje] of [["CUL", 2], ["CIG", 0]] as const) {
    const { preforma, vertices, paso } = planta.piezas[familia];
    const max = (v: Int16Array) => v.reduce((m, x, i) => i % 3 === eje ? Math.max(m, x) : m, -Infinity);
    assert.ok(Math.abs((max(preforma) - max(vertices)) * paso - 3) < 0.05);
  }
  const { preforma, centro, paso } = planta.piezas.TAP;
  const { ejes, junta_z_mm, fresa } = planta.tapa;
  const a = 8 * Math.PI / 180;
  for (const [x,y] of ejes) {
    const bocas = new Set();
    for (let i = 0; i < preforma.length; i += 3) {
      const [u,v,w] = centro.map((c,k) => c + preforma[i+k] * paso);
      const r = Math.hypot(u-x, v*Math.cos(a)-w*Math.sin(a)-y);
      const z = v*Math.sin(a)+w*Math.cos(a) - (junta_z_mm - fresa.ap_mm);
      if (Math.abs(z) < 0.04 && Math.abs(r-4) < 0.04) bocas.add("junta");
      if (Math.abs(z-11.5) < 0.04 && Math.abs(r-3.7) < 0.04) bocas.add("brida");
    }
    assert.equal(bocas.size, 2, String([x,y]));
  }
});

test("el asiento del cigüeñal en cada máquina coincide con la pieza de su CAD", async () => {
  const solido = planta.piezas.CIG;
  const { preforma, centro, paso } = solido;
  const forja: Vector3[] = [];
  for (let i = 0; i < preforma.length; i += 3) forja.push(new Vector3(...centro.map((c, k) => c + preforma[i + k] * paso)));
  for (const id of ["cemb-zbk200-ta", "inductoheat-crankpro", "lpw-powerjet-1400"]) {
    const [pieza] = fichas[id].piezas;
    const { scene } = await new GLTFLoader().parseAsync(new Uint8Array(gunzipSync(readFileSync(archivos + "maquinas/" + id + ".glb.gz"))).buffer, "");
    scene.updateMatrixWorld(true);
    const suyos: Vector3[] = [];
    scene.traverse((n) => {
      if (n.userData.name !== pieza.nodo) return;
      n.traverse((m) => {
        if (!(m instanceof Mesh)) return;
        const p = m.geometry.getAttribute("position");
        for (let i = 0; i < p.count; i++) {
          const { x, y, z } = new Vector3().fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).multiplyScalar(1000);
          suyos.push(new Vector3(x, -z, y));
        }
      });
    });
    const asentada = forja.map((v) => new Vector3(...delStep(pieza, solido, v.toArray())));
    const [caja, cad] = [asentada, suyos].map((v) => new Box3().setFromPoints(v));
    assert.ok(caja.min.distanceTo(cad.min) < 5 && caja.max.distanceTo(cad.max) < 5, id);
    // La brida y la primera muñequilla fijan el sentido y el giro. La forja de presentación es algo menor.
    const muestra = suyos.filter((_, i) => i % 40 === 0);
    const lejos = muestra.map((v) => Math.min(...asentada.map((a) => a.distanceTo(v)))).sort((a, b) => a - b);
    assert.ok(lejos[Math.floor(lejos.length * 0.9)] < 12, `${id}: ${lejos.at(-1)}`);
  }
});

test("OP-15 deja un punto de centrado en cada extremo de la forja y nada más", () => {
  const { preforma, conPuntos, centro, paso } = planta.piezas.CIG;
  const xyz = (v: Int16Array) => Array.from({ length: v.length / 3 }, (_, i) => centro.map((c, k) => c + v[3 * i + k] * paso));
  const [antes, despues] = [preforma, conPuntos!].map(xyz);
  const extremos = [Math.min(...antes.map((p) => p[0])), Math.max(...antes.map((p) => p[0]))];
  extremos.forEach((x, k) => {
    assert.ok(Math.abs([Math.min, Math.max][k](...despues.map((p) => p[0])) - x) < 0.05);
    const punto = despues.filter((p) => Math.hypot(p[1], p[2]) < 4.3 && Math.abs(p[0] - x) < 20);
    assert.ok(Math.abs(Math.max(...punto.map((p) => Math.abs(p[0] - x))) - 7.4) < 0.05, "fondo");
    assert.ok(Math.abs(Math.max(...punto.map((p) => Math.hypot(p[1], p[2]))) - 4.25) < 0.05, "boca");
    assert.ok(!antes.some((p) => Math.hypot(p[1], p[2]) < 4.3 && Math.abs(p[0] - x) < 20));
  });
  // El refrentado quita 3 mm por extremo y deja el resto del punto en la pieza terminada.
  const cuerpo = new Group();
  piezaEnCurso(cuerpo, planta)(faseEn(cicloDe("OP-20"), cicloDe("OP-20")[0].inicio_s)!, null);
  const capa: number[][] = [];
  cuerpo.traverse((m) => {
    if (m.name !== "Reserva OP-50") return;
    const p = (m as Mesh).geometry.getAttribute("position");
    for (let i = 0; i < p.count; i++) capa.push([0, 1, 2].map((k) => p.getComponent(i, k) + centro[k]));
  });
  const terminada = xyz(planta.piezas.CIG.vertices);
  extremos.forEach((x, k) => {
    const radios = (puntos: number[][], en: number) => puntos.filter((p) => Math.abs(p[0] - en) < 0.03).map((p) => Math.hypot(p[1], p[2]));
    const cara = x + (k ? -3 : 3);
    assert.ok(Math.abs(Math.min(...radios(terminada, cara)) - (4.25 - 3 * Math.tan(Math.PI / 6))) < 0.06, "boca tras refrentar");
    assert.ok(Math.abs(Math.min(...radios(capa, x)) - 4.25) < 0.08, "boca en la reserva");
    assert.ok(terminada.some((p) => Math.abs(p[0] - (x + (k ? -7.4 : 7.4))) < 0.05 && Math.hypot(p[1], p[2]) < 2.1), "fondo terminado");
  });
});

test("las galerías rectas quedan cerradas a ras hasta OP-60 y abiertas en el STEP", () => {
  const solido = planta.piezas.CIG;
  const cuerpo = new Group();
  const poner = galerias(cuerpo, solido, 2.5);
  const visibles = () => cuerpo.children.filter((m) => m.visible).map((m) => m.name);
  const en = (hechas: string[]) => { poner(false, new Set(hechas), null); return visibles(); };
  assert.equal(en([]).length, 12);
  assert.deepEqual(en(["OP-20", "OP-30", "OP-40"]), Array(4).fill("Núcleo OP-60"));
  assert.deepEqual(en(["OP-20", "OP-30", "OP-40", "OP-60"]), []);
  cuerpo.updateMatrixWorld(true);
  const pistas = solido.grupos.filter((g) => g.ops.includes("OP-70")).flatMap((g) => g.rasgos);
  for (const m of cuerpo.children as Mesh[]) {
    // Cada extremo del núcleo descansa en la superficie semiacabada y el suplemento llega a la de forja.
    const p = m.geometry.getAttribute("position");
    const restos = Array.from({ length: p.count }, (_, i) => {
      const [x, y, z] = new Vector3().fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).toArray().map((v, k) => v + solido.centro[k]);
      const suya = pistas.filter((r) => Math.abs(x - r.centro[0]) < r.largo / 2)
        .map((r) => Math.hypot(y - r.centro[1], z - r.centro[2]) - r.radio);
      return Math.min(...suya.map(Math.abs));
    });
    const cotas = m.name.startsWith("Boca") ? [0.4, 2.5] : [0.4];
    for (const r of restos) assert.ok(cotas.some((c) => Math.abs(r - c) < 0.05), `${m.name}: ${r}`);
  }
  // Las paredes son caras del STEP y llegan a las dos superficies que comunican.
  const paredes = rasgosDe(solido, "OP-60");
  assert.equal(paredes.length, 4);
  for (const r of paredes) assert.ok(Math.abs(r.radio - 2.5) < 0.05 && r.largo > 120);
});

test("cada operación de corte tiene superficies y las combinadas avanzan por orden", () => {
  const modelos = planta.piezas;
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
            e: { ...cicloDe(operacion)[fase - 1], operacion, familia, fase },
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

test("en todas las operaciones las manos alcanzan lo que tocan y nada da tirones", () => {
  for (const [op, { fases }] of Object.entries(turno.modelo.ruta)) {
    const paso_s = fases.some((f) => f.s > 1000) ? 0.5 : 0.1;
    const { instante, instantes, vistos } = filmar(op, paso_s);
    let antes: ReturnType<typeof instante> | undefined;
    for (const t of instantes) {
      const { s, persona, piezas, manos } = vistos.get(t)!;
      const donde = `${op} en ${t}: ${s.gesto!.b.haz}`;
      manos?.forEach((suyas, c) => suyas.forEach((m, i) => assert.ok(distancia(m, persona!.manos[i]) < 0.1, `mano estirada, ${cuerpos[c]}, ${donde}`)));
      // Entre fases con persona distinta, la figura puede empezar en otro sitio.
      if (antes?.manos && manos && antes.s.gesto!.b.haz === s.gesto!.b.haz)
        manos[0].forEach((m, i) => assert.ok(distancia(m, antes!.manos![0][i]) < 3000 * paso_s, "tirón, " + donde));
      for (const [nodo, xyz] of piezas)
        assert.ok(distancia(xyz, antes?.piezas.get(nodo) ?? xyz) < 3200 * paso_s, `salta ${nodo}, ${donde}`);
      antes = vistos.get(t)!;
    }
  }
});

test("los pórticos no superan las velocidades ni las aceleraciones de su referencia", () => {
  const PASO_S = 0.05;
  // Güdel ZP-4 con 800 N: a lo ancho y en vertical, en m/s y m/s².
  const limites = { x: [3.33, 5], y: [3.33, 5], z: [2, 7.5] };
  const conPortico = Object.keys(turno.modelo.ruta).filter((op) => fichas[modeloDe[turno.modelo.ruta[op].recurso]].puesto?.portico);
  assert.ok(conPortico.length > 5);
  for (const op of conPortico) {
    const { instantes, vistos } = filmar(op, PASO_S);
    for (let i = 2; i < instantes.length; i++) {
      const [a, b, c] = [2, 1, 0].map((k) => vistos.get(instantes[i - k])!);
      if (a.s.gesto!.b !== c.s.gesto!.b) continue;
      Object.entries(limites).forEach(([eje, [v, acel]], k) => {
        const [p, q, r] = [a, b, c].map((x) => x.equipo.get("Pinza")![k] / 1000);
        assert.ok(Math.abs(r - q) <= v * PASO_S * 1.01, `${op} corre en ${eje}, ${instantes[i]}`);
        assert.ok(Math.abs(r - 2 * q + p) <= acel * PASO_S ** 2 * 1.01, `${op} acelera de más en ${eje}, ${instantes[i]}`);
      });
    }
  }
});

// Útil de cada operación de corte: nodo que lo lleva y su punta, o su centro si es redondo, con la máquina en reposo.
const LAGUN = { punta: [2400, 910, 1750] };
const TORNO = { nodo: "BOT Turret ST30-35", punta: [3145, 620.3, 1114.7] };
const unidad = (lado: string, n: string, x: number) => ({ nodo: `${n} Unidad de fresado interior ${lado} / cabezal`, punta: [x, 1400, 1300] });
const TALADRO = { nodo: "10 Columna, carros y husillo / broca", punta: [1266.5, 1300, 1240] };
const EN_MAQUINA: Record<string, { nodo?: string; punta: number[] }[]> = {
  "CUL-01.1": [LAGUN],
  "CUL-01.2+CUL-01.3+CUL-01.4": [LAGUN],
  "CUL-01.5G+CUL-01.5C": [LAGUN],
  "OP-20": [TORNO],
  "OP-30": [unidad("izquierda", "05", 3130), unidad("derecha", "06", 3440)],
  "OP-40": [unidad("izquierda", "05", 3130), unidad("derecha", "06", 3440)],
  "OP-50": [unidad("izquierda", "05", 3130), unidad("derecha", "06", 3440)],
  "OP-60": [TALADRO],
  "OP-90": [{ nodo: "09 Carro Z-X y cabezal de rectificado con muela CBN / cabezal", punta: [1676, 1060, 1080] }],
  "OP-100": [TORNO],
  "OP-110": [TALADRO],
};
// Partes del puesto y proceso en un instante de un ciclo.
function enPuesto(op: string, historial: Ocupacion[], t: number) {
  const { recurso } = turno.modelo.ruta[op],
    id = modeloDe[recurso];
  const s = situacion(planta, fichas[id], historial, t, enCurso(historial, t));
  const partes = poses(fichas, id, Object.keys(turno.modelo.ruta).filter((o) => turno.modelo.ruta[o].recurso === recurso), s);
  const pieza = partes.flatMap(({ modelo, base, nodos }) => {
    const p = base && fichas[modelo]?.piezas?.find((x) => nodos[x.nodo]);
    return p ? [{ p, a: (v: number[]) => aplicar(base!, aplicar(nodos[p.nodo]!, v)) }] : [];
  })[0];
  return { s, partes, pieza };
}
// Un vértice del STEP en el modelo de la máquina, con la pieza en su asiento.
function delStep({ centro_mm, step_grados: [x, z] = [0, 0] }: Pieza, { centro }: Solido, v: number[]) {
  const m = new Matrix4().makeRotationZ((z * Math.PI) / 180).multiply(new Matrix4().makeRotationX((x * Math.PI) / 180));
  return new Vector3(...v.map((c, i) => c - centro[i])).applyMatrix4(m).add(new Vector3(...centro_mm)).toArray();
}
const vertices = ({ vertices: v, paso, centro }: Solido, { desde, triangulos }: Rasgo) =>
  Array.from({ length: triangulos * 3 }, (_, i) => [0, 1, 2].map((k) => v[desde + 3 * i + k] * paso + centro[k]));

test("en la máquina el útil toca la superficie que se está trabajando y no se mete en ella", () => {
  for (const [op, utiles] of Object.entries(EN_MAQUINA)) {
    const historial = cicloDe(op),
      tocadas = new Set();
    for (const e of historial.filter((x) => /^(mecanizado|proceso_de_estacion)$/.test(x.nombre)))
      for (let i = 0; i < 90; i++) {
        const t = e.inicio_s + ((i + 0.5) / 90) * (e.fin_s - e.inicio_s);
        const { s, partes, pieza } = enPuesto(op, historial, t);
        const { corta, a: estado, solido, op: sub } = s.proceso!;
        if (!corta) continue;
        assert.ok(estado);
        const { fresa, giro } = UTILES[sub];
        // La galería no está en la malla: se comprueba al entrar por su boca.
        const puntos = vertices(solido, estado.rasgo).map((v) => pieza.a(delStep(pieza.p, solido, v)));
        const [{ nodos }] = partes;
        const puntas = utiles.map(({ nodo, punta }) =>
          nodo ? aplicar(nodos[nodo]!, punta) : [punta[0], punta[1], punta[2] + nodos["05 Cabezal BBT40 · nariz a 820 de la mesa"]![14]],
        );
        const donde = `${sub} en ${t.toFixed(1)}`;
        if (fresa) {
          const filo = new Vector3(...puntas[0]);
          const v = puntos.map((p) => new Vector3(...p));
          let d = Infinity;
          // Al planear pasa por encima de los huecos de la cara: basta con que vaya a su altura.
          if (estado.rasgo.plano) d = Math.abs(filo.z - v[0].z);
          else
            for (let k = 0; k < v.length; k += 3)
              d = Math.min(d, new Triangle(v[k], v[k + 1], v[k + 2]).closestPointToPoint(filo, new Vector3()).distanceTo(filo));
          assert.ok(d < (estado.rasgo.plano ? 0.1 : fresa / 2 + 1), `${donde}: a ${d} mm`);
        } else {
          const radiosPorOp: Record<string, number> = { "OP-90": 250, "OP-30": -165, "OP-40": -165, "OP-50": -165 };
          const radio = radiosPorOp[sub] ?? 0;
          const x = puntas.reduce((m, p) => (distancia([p[0]], [puntos[0][0]]) < distancia([m[0]], [puntos[0][0]]) ? p : m));
          // Hombros y acuerdos quedan de lado: se mide a la profundidad de la pista.
          const radios = puntos.map((p) => Math.hypot(p[1] - x[1], p[2] - x[2]));
          const holgura = radio < 0 ? -radio - Math.max(...radios) : Math.min(...radios) - radio;
          // Las unidades de la Komatsu no llegan a la brida ni a la punta de la nariz: esperan abiertas, sin tocar.
          if (sub === "OP-50" && (estado.x! < -600 || estado.x! > 0)) {
            assert.ok(holgura > 0, `${donde}: holgura de ${holgura} mm`);
            tocadas.add(sub + estado.k);
            continue;
          }
          assert.ok(Math.abs(holgura) < 5, `${donde}: holgura de ${holgura} mm`);
          assert.ok(giro && giro > 0);
        }
        tocadas.add(sub + estado.k);
      }
    const suyas = op.split("+").reduce((n, sub) => n + rasgosDe(planta.piezas[turno.modelo.ruta[op].familia], sub).length, 0);
    assert.ok(tocadas.size > 0.6 * suyas, `${op}: ${tocadas.size} de ${suyas}`);
  }
});

const leerGlb = async (id: string) => (await new GLTFLoader().parseAsync(new Uint8Array(gunzipSync(readFileSync(`${archivos}maquinas/${id}.glb.gz`))).buffer, "")).scene;
test("los cabezales de fresado y rectificado no se meten en los platos que amarran el cigüeñal", async () => {
  const PASO_MM = 4,
    AMARRE = /(plato|garra \d)$/;
  // Los nodos del GLB pierden los signos que three no admite en un nombre.
  const llano = (n: string) => n.replace(/[\s_]/g, " ").replace(/[[\].:/]/g, "");
  for (const op of ["OP-30", "OP-40", "OP-50", "OP-90"]) {
    const id = modeloDe[turno.modelo.ruta[op].recurso],
      escena = await leerGlb(id),
      { centro_mm: [, cy, cz] } = fichas[id].movimientos.find((m) => m.mando === "giro")!;
    escena.updateMatrixWorld(true);
    const mallas: Record<string, number[][]> = {};
    escena.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      const nodo = Object.keys(enPuesto(op, cicloDe(op), 0).partes[0].nodos).find((n) => [o.name, o.parent!.name].some((x) => llano(x) === llano(n)));
      if (!nodo || !/ \/ (plato|garra \d|cabezal|fresa|muela)$/.test(nodo)) return;
      // Vértices en el orden de los triángulos.
      (mallas[nodo] ??= []).push(...Array.from(o.geometry.index.array as Uint32Array, (i) => {
        const v = new Vector3().fromBufferAttribute(o.geometry.attributes.position, i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
        return [v.x, -v.z, v.y];
      }));
    });
    const radio = (p: number[]) => Math.hypot(p[1] - cy, p[2] - cz);
    // Radio del plato en cada tramo de su eje. Gira, así que ocupa todo el círculo.
    const perfil = new Map(),
      tramo = (x: number) => Math.round(x / PASO_MM);
    for (const [, puntos] of Object.entries(mallas).filter(([n]) => AMARRE.test(n)))
      for (let i = 0; i < puntos.length; i += 3) {
        const cara = puntos.slice(i, i + 3),
          xs = cara.map((p) => tramo(p[0]));
        for (let x = Math.min(...xs); x <= Math.max(...xs); x++) perfil.set(x, Math.max(perfil.get(x) ?? 0, ...cara.map(radio)));
      }
    const utiles = Object.entries(mallas).filter(([n]) => !AMARRE.test(n));
    assert.ok(perfil.size > 5 && utiles.length >= 2, id);
    const historial = cicloDe(op);
    for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.5) {
      const { nodos } = enPuesto(op, historial, t).partes[0];
      for (const [nodo, puntos] of utiles)
        for (const p of puntos) {
          const q = aplicar(nodos[nodo]!, p),
            plato = perfil.get(tramo(q[0]));
          if (radio(q) < plato) assert.fail(`${op} en ${t}: ${nodo} entra en el plato en ${q.map(Math.round)}`);
        }
    }
  }
});

// Cajas de los nodos de una máquina que cumplen `cuales`, con su nombre en la ficha.
async function cajasDe(id: string, cuales: RegExp) {
  const llano = (n: string) => n.replace(/[\s_]/g, " ").replace(/[[\].:/]/g, ""),
    nombres = [...new Set(fichas[id].movimientos.flatMap((m) => m.nodos))].filter((n) => cuales.test(n)),
    escena = await leerGlb(id),
    cajas = new Map<string, number[][]>();
  escena.updateMatrixWorld(true);
  escena.traverse((o) => {
    const nodo = nombres.find((n) => llano(o.name) === llano(n));
    if (!nodo) return;
    const { min, max } = new Box3().setFromObject(o);
    cajas.set(nodo, [[min.x, -max.z, min.y], [max.x, -min.z, max.y]].map((v) => v.map((c) => 1000 * c)));
  });
  return cajas;
}

test("el pórtico mete y saca el cigüeñal con las garras fuera de su paso", async () => {
  for (const op of ["OP-30", "OP-50", "OP-90"]) {
    const garras = await cajasDe(modeloDe[turno.modelo.ruta[op].recurso], /garra \d$/),
      historial = cicloDe(op);
    let vistos = 0;
    for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.05) {
      const { s, partes, pieza } = enPuesto(op, historial, t);
      if (!pieza) continue;
      const { centro_mm, medio_mm } = pieza.p,
        [x, y, z] = pieza.a(centro_mm);
      // Solo cuenta mientras la pieza baja a su asiento o sube desde él.
      if (Math.abs(y - centro_mm[1]) > 1 || z - centro_mm[2] < 1) continue;
      vistos++;
      for (const [nodo, [min, max]] of garras) {
        const dx = partes[0].nodos[nodo]![12];
        assert.ok(max[0] + dx < x - medio_mm[0] || min[0] + dx > x + medio_mm[0], `${op} en ${t.toFixed(2)}: ${nodo}`);
      }
      assert.ok(s.garras === 1);
    }
    assert.ok(garras.size >= 3 && vistos > 3, `${op}: ${vistos}`);
  }
});

test("el pórtico no se toca, ni toca las máquinas, ni se clava en la pieza en todo el ciclo", async () => {
  // Cada caja del esquema, en mm. Un roce de 1 mm no cuenta.
  const cajas = esquemas["cargador-portico"]().getObjectByName("maquina")!.children.flatMap((n) => {
    const p = (n as Mesh).geometry.attributes.position;
    return Array.from({ length: p.count / 24 }, (_, i) => [
      n.userData.name,
      new Box3().setFromPoints(Array.from({ length: 24 }, (_, j) => new Vector3().fromBufferAttribute(p, 24 * i + j))).expandByScalar(-1),
    ]);
  });
  const punto = (m: number[] | null, p: Vector3) => new Vector3(...(m ? aplicar(m, p.toArray()) : p));
  const tri = new Triangle(),
    toques = new Set();
  for (const [op, { recurso }] of Object.entries(turno.modelo.ruta)) {
    const id = modeloDe[recurso];
    if (!fichas[id].puesto?.portico) continue;
    const mallas: { nodo: string; puntos: Vector3[]; pose?: string; en: Vector3[]; caja: Box3 }[] = [];
    const escena = await leerGlb(id);
    escena.updateMatrixWorld(true);
    for (const n of escena.getObjectByName("maquina")!.children)
      n.traverse((o) => {
        if (!(o instanceof Mesh)) return;
        const { index, attributes } = o.geometry;
        const puntos = Array.from({ length: index.count }, (_, i) => {
          const { x, y, z } = new Vector3().fromBufferAttribute(attributes.position, index.getX(i)).applyMatrix4(o.matrixWorld);
          return new Vector3(1000 * x, -1000 * z, 1000 * y);
        });
        mallas.push({ nodo: n.userData.name, puntos, en: [], caja: new Box3() });
      });
    const historial = cicloDe(op);
    let antes;
    for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.1) {
      const { partes } = enPuesto(op, historial, t),
        [{ nodos }] = partes,
        portico = partes.find((p) => p.modelo === "cargador-portico")!;
      const ahora = JSON.stringify([nodos, portico.nodos]);
      if (ahora === antes) continue;
      antes = ahora;
      const puestas = cajas
        .filter(([n]) => portico.nodos[n] !== null)
        .map(([n, c]) => [n, new Box3().setFromPoints([c.min, c.max].map((p) => punto(portico.base, punto(portico.nodos[n], p))))]);
      const [fijas, moviles] = [/^(Viga|Columna|Prolongación)/, /^(Mástil|Brazo|Pinza|Dedos)/].map((r) => puestas.filter(([n]) => r.test(n)));
      for (const [n, c] of moviles) for (const [k, f] of fijas) if (c.intersectsBox(f)) toques.add(`${op}: ${n} con ${k}`);
      for (const malla of mallas) {
        const m = nodos[malla.nodo];
        if (m === null) continue;
        const pose = JSON.stringify(m ?? 0);
        if (malla.pose !== pose) {
          malla.pose = pose;
          malla.en = malla.puntos.map((p) => punto(m, p));
          malla.caja = new Box3().setFromPoints(malla.en);
        }
        for (const [n, c] of puestas) {
          if (!c.intersectsBox(malla.caja)) continue;
          for (let i = 0; i < malla.en.length; i += 3)
            if (c.intersectsTriangle(tri.set(malla.en[i], malla.en[i + 1], malla.en[i + 2]))) {
              toques.add(`${op}: ${n} con ${malla.nodo}`);
              break;
            }
        }
      }
    }
  }
  assert.deepEqual([...toques], []);
});

test("la cadena portacables de la Junker no se rompe al correr el carro", async () => {
  const cajas = await cajasDe(modeloDe[turno.modelo.ruta["OP-90"].recurso], /eslabón \d+$/),
    // Del ramal de abajo al de arriba, pasando por el codo.
    orden = [4, 3, 2, 1, 32, 31, 30, 20].map((n) => [...cajas].find(([k]) => k.endsWith(" " + n))!),
    historial = cicloDe("OP-90");
  for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.2) {
    const { nodos } = enPuesto("OP-90", historial, t).partes[0];
    const centros = orden.map(([nodo, [min, max]]) => aplicar(nodos[nodo]!, min.map((v, i) => (v + max[i]) / 2)));
    for (let i = 1; i < centros.length; i++) {
      const d = distancia(centros[i - 1], centros[i]);
      assert.ok(d > 35 && d < 75, `${d} mm entre eslabones en ${t}`);
    }
  }
});

test("los hombros de apoyo conservan 1,5 mm hasta OP-30 y la pista torneada deja de ser forja", () => {
  const raiz = new Group(), celda = celdaPieza(raiz, planta, {}, fichas);
  function fin(op: string) {
    const h = cicloDe(op);
    celda.actualizar(faseEn(h, h.at(-1)!.fin_s)!);
    let hombros = 0;
    raiz.traverseVisible((m) => {
      if (!(m instanceof Mesh)) return;
      if (m.name === "Reserva OP-90") assert.equal(m.material.color.getHex(), COLOR.semi);
      if (m.name !== "Reserva OP-30") return;
      const pos = m.geometry.getAttribute("position");
      const planos = new Set<number>();
      for (let i = 0; i < pos.count; i += 2)
        if (Math.abs(Math.abs(pos.getX(i)-pos.getX(i+1))-1.5) < 0.001) planos.add(pos.getX(i+1));
      hombros += planos.size;
    });
    return hombros;
  }
  assert.equal(fin("OP-20"), 9);
  assert.equal(fin("OP-30"), 0);
  assert.equal(fin("OP-20"), 9);
});

test("la reserva de rectificado acompaña al cigüeñal por temple y revenido", () => {
  const raiz = new Group(), celda = celdaPieza(raiz, planta, {}, fichas);
  const foto = (op: string, alFinal = false) => {
    const h = cicloDe(op);
    celda.actualizar(faseEn(h, alFinal ? h.at(-1)!.fin_s : h[0].inicio_s)!);
    const capas: number[] = [];
    raiz.traverseVisible((m) => {
      if (!(m instanceof Mesh) || m.name !== "Reserva OP-90") return;
      const pos = m.geometry.getAttribute("position");
      const a = new Vector3().fromBufferAttribute(pos, 0), b = new Vector3().fromBufferAttribute(pos, 1);
      capas.push(a.distanceTo(b));
    });
    return capas;
  };
  const antes = foto("OP-60");
  assert.ok(antes.length && antes.every((d) => Math.abs(d - 0.4) < 0.001));
  for (const op of ["OP-70", "OP-80", "OP-90"]) assert.deepEqual(foto(op), antes);
  assert.deepEqual(foto("OP-90", true), []);
  assert.deepEqual(foto("OP-100"), []);
  assert.deepEqual(foto("OP-70"), antes);
});

test("OP-110 abre la brida al atravesarla y conserva los diez taladros al retroceder", () => {
  const raiz = new Group(), celda = celdaPieza(raiz, planta, {}, fichas);
  const historial = cicloDe("OP-110"), fase = historial.find((e) => e.nombre === "proceso_de_estacion")!;
  const estado = (t: number) => faseEn(historial, t)!;
  const foto = (t: number) => {
    celda.actualizar(estado(t));
    const fondo = raiz.getObjectByName("Fondo de broca")!;
    return {
      cerrados: Array.from({ length: 10 }, (_, k) => raiz.getObjectByName("Brida " + (k+1))!.visible),
      fondo: fondo.visible ? fondo.children.map((m) => m.visible ? m.scale.y : 0) : [],
    };
  };
  const tiempos = new Map<string, number>();
  for (let t = fase.inicio_s; t < fase.fin_s; t += 0.005) {
    const p = procesoEn(planta, estado(t))!;
    if (p.i === 1 && !p.corta) tiempos.set("retirada", t);
    if (!p.corta || p.i) continue;
    const profundidad = p.a!.p![0] - p.a!.rasgo.caja[0][0];
    if (profundidad > 5 && profundidad < 6) tiempos.set("ciego", t);
    if (profundidad > 17 && profundidad < 18) tiempos.set("pasante", t);
  }
  assert.equal(tiempos.size, 3);
  assert.ok(foto(fase.inicio_s).cerrados.every(Boolean));
  const ciego = foto(tiempos.get("ciego")!);
  assert.ok(ciego.fondo[0] > 10 && ciego.fondo[0] < 12);
  const abierto = foto(tiempos.get("pasante")!);
  assert.equal(abierto.fondo[0], 0);
  assert.ok(abierto.fondo.at(-1)! > 0);
  assert.deepEqual(foto(tiempos.get("retirada")!), { cerrados: [false, ...Array(9).fill(true)], fondo: [] });
  assert.deepEqual(foto(fase.fin_s), { cerrados: Array(10).fill(false), fondo: [] });
  assert.deepEqual(foto(tiempos.get("ciego")!), ciego);
  assert.deepEqual(foto(tiempos.get("pasante")!), abierto);
});

test("Pieza y la máquina llevan la herramienta al mismo punto de la pieza en el mismo instante", async () => {
  const cad = Object.fromEntries(
    await Promise.all(Object.keys(fichas).filter((id) => id.startsWith("amarre-culata")).map(async (id) => [id, await leerGlb(id)] as const)),
  );
  const raiz = new Group();
  const celda = celdaPieza(raiz, planta, cad, fichas);
  const inversaDe = (m: Matrix4) => new Matrix4().copy(m).invert();
  let vistos = 0;
  for (const op of ["CUL-01.1", "CUL-01.2+CUL-01.3+CUL-01.4", "CUL-01.5G+CUL-01.5C", "OP-60", "OP-110"]) {
    const historial = cicloDe(op);
    for (const e of historial.filter((x) => /^(mecanizado|proceso_de_estacion)$/.test(x.nombre)))
      for (let i = 0; i < 60; i++) {
        const t = e.inicio_s + ((i + 0.5) / 60) * (e.fin_s - e.inicio_s);
        const { s, partes, pieza } = enPuesto(op, historial, t);
        // Entre dos superficies, cada máquina va por su camino.
        if (!s.proceso!.corta) continue;
        celda.actualizar(faseEn(historial, t)!);
        const cuerpo = raiz.children.find((n) => n.visible && n.children.length > 10 && n.children[0] instanceof Mesh && !n.name);
        const util = raiz.children.find((n) => n.children.some((m) => m instanceof Mesh && m.geometry.type === "ConeGeometry"));
        assert.ok(cuerpo && util && s.proceso);
        const { centro } = s.proceso!.solido;
        const enPieza = util.position.clone().applyMatrix4(inversaDe(cuerpo.matrix)).add(new Vector3(...centro));
        const [{ nodos }] = partes,
          [{ nodo, punta }] = EN_MAQUINA[op];
        const [o, ...ejes] = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]].map((v) => new Vector3(...pieza.a(delStep(pieza.p, s.proceso!.solido, v))));
        const step = new Matrix4().makeBasis(...ejes.map((v) => v.sub(o)) as [Vector3, Vector3, Vector3]).setPosition(o);
        const enMaquina = new Vector3(...(nodo ? aplicar(nodos[nodo]!, punta) : [2400, 910, 1750 + nodos["05 Cabezal BBT40 · nariz a 820 de la mesa"]![14]])).applyMatrix4(inversaDe(step));
        assert.ok(enPieza.distanceTo(enMaquina) < 0.01, `${op} en ${t}: ${enPieza.toArray()} y ${enMaquina.toArray()}`);
        vistos++;
      }
  }
  assert.ok(vistos > 150);
});

test("los carros, la mesa y la pieza no dan saltos en ninguna máquina de corte", () => {
  const PASO_S = 0.05;
  for (const op of [...Object.keys(EN_MAQUINA), "OP-70", "OP-130"]) {
    const historial = cicloDe(op);
    // Lo que gira se mide junto a la pieza.
    const { mira_mm } = fichas[modeloDe[turno.modelo.ruta[op].recurso]].puesto;
    let antes: Map<string, number[]> | undefined;
    for (let t = 0; t < historial.at(-1)!.fin_s + 1; t += PASO_S) {
      const { s, partes, pieza } = enPuesto(op, historial, t);
      const puntos = new Map(
        Object.entries(partes[0].nodos).flatMap(([nodo, m]) => (m && /^(03 Mesa|05 (Cab|Uni)|06 Uni|0[78] Lun|09 Car|10 Col|BOT|Tail)/.test(nodo) && !/muela|fresa|broca/.test(nodo) ? [[nodo, aplicar(m, mira_mm)]] : [])),
      );
      // Un vértice de la pieza delata un giro brusco, también al pasar de un amarre al otro.
      if (pieza && s.gesto!.a.piezas[0] === "asiento" && s.gesto!.b.piezas[0] === "asiento")
        puntos.set("pieza", pieza.a(delStep(pieza.p, s.proceso!.solido, s.proceso!.solido.caja[0])));
      for (const [nodo, xyz] of puntos) {
        const v = distancia(xyz, antes?.get(nodo) ?? xyz) / PASO_S;
        assert.ok(v < 2200, `${op}: ${nodo} a ${v} mm/s en ${t}`);
      }
      antes = puntos;
    }
  }
});

test("la herramienta de la culata gira siempre que corta y la del cigüeñal se retira para cruzar un apoyo", () => {
  const PASO_S = 0.05;
  for (const op of Object.keys(EN_MAQUINA)) {
    const historial = cicloDe(op);
    let antes;
    for (let t = 0; t < historial.at(-1)!.fin_s; t += PASO_S) {
      const actual = faseEn(historial, t)!,
        proceso = procesoEn(planta, actual!)!,
        { a, b, corta, op: sub, vueltas_util } = proceso,
        donde = `${sub} en ${t.toFixed(2)}`;
      if (UTILES[sub].fresa && op.startsWith("CUL") && corta && antes?.corta && antes.op === sub && antes.a!.k === a!.k)
        assert.ok(vueltas_util > antes.vueltas_util, `corta parada, ${donde}`);
      if (!UTILES[sub].fresa && a && b && !a.retirada && !b.retirada && Math.abs(a.rasgo.centro[2]) > 1)
        for (const apoyo of [-241, -355, -469])
          assert.ok((a.x! - apoyo) * (b.x! - apoyo) > 0, `cruza el apoyo ${apoyo}, ${donde}`);
      antes = proceso;
    }
  }
});

test("la luneta de la Junker suelta el apoyo central solo mientras lo rectifica la muela", () => {
  const historial = cicloDe("OP-90"),
    retirada = new Map();
  for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.1) {
    const { s, partes } = enPuesto("OP-90", historial, t);
    if (!s.proceso!.corta) continue;
    const { rasgo } = s.proceso!.a!;
    const central = Math.abs(rasgo.centro[2]) < 1 && Math.abs(rasgo.centro[0] + 355) < 20;
    retirada.set(central, (retirada.get(central) ?? new Set()).add(partes[0].nodos["08 Luneta autocentrante de tres puntos / cuerpo"]![13]));
  }
  assert.deepEqual([...retirada.get(false)], [0]);
  assert.deepEqual([...retirada.get(true)], [-75.8]);
});

test("cada escalera atraviesa el forjado y desemboca sobre suelo firme", async () => {
  const { scene } = await new GLTFLoader().parseAsync(new Uint8Array(gunzipSync(readFileSync(archivos + "nave.glb.gz"))).buffer, "");
  const pisos = ["baja", "oficina2", "oficina3"].map(nombre => scene.getObjectByName(nombre)!);
  conectarPisos(pisos);
  scene.updateMatrixWorld();
  for (let i = 0; i < 2; i++) {
    const [[x, y, z], [, h, fin]] = tramo(i);
    const suelo = (d: number, altura = h) => new Raycaster(new Vector3(x, altura + 0.3, d), new Vector3(0, -1, 0)).intersectObjects(pisos.slice(0, i + 2))[0];
    const mitad = suelo((z + fin) / 2);
    assert.equal(mitad.object.name, "Escalera");
    assert.ok(Math.abs(mitad.point.y - (y + h) / 2) < 0.2);
    assert.ok(Math.abs(suelo(fin - 0.5).point.y - h) < 0.01);
    assert.ok(Math.abs(suelo(z + 0.5, y).point.y - y) < 0.03);
    const borde = new Raycaster(new Vector3(x, h + 1, z + 0.5), new Vector3(0, 0, -1), 0, 0.6);
    assert.equal(borde.intersectObject(pisos[i + 1]).length > 0, i === 1);
  }
});

test("las cabinas y las guías de espera quedan dentro de sus zonas sin ocupar los pasillos", () => {
  const zonas = planta.plano.elementos.filter(b => b.categoria === "wip" || b.id.startsWith("ASEO-"));
  assert.ok(zonas.length > 2);
  for (const b of zonas) {
    const m = equipar(b, new Vector3());
    assert.ok(m, b.id);
    const caja = new Box3().setFromObject(m);
    assert.ok(caja.min.y >= -1e-5 && caja.max.y > 0.3, b.id);
    for (const v of [caja.min, caja.max]) {
      assert.ok(Math.abs(v.x) <= b.ancho_m / 2 + 1e-5 && Math.abs(v.z) <= b.alto_m / 2 + 1e-5, b.id);
    }
  }
});

test("la solera cubre los huecos y cada puesto se encuadra dentro de la nave", async () => {
  const mapa = await montarNave();
  const { largo_m, ancho_m } = planta.plano;
  for (const x of [-1, 0, 1]) for (const z of [-1, 0, 1]) {
    const rayo = new Raycaster(new Vector3(x * (largo_m / 2 - 0.01), 1, z * (ancho_m / 2 - 0.01)), new Vector3(0, -1, 0));
    assert.ok(rayo.intersectObject(mapa.suelo)[0]?.point.y > -0.02);
  }
  for (const p of mapa.posiciones) {
    const c = camara("foco", p, false, planta.plano);
    assert.ok("dentro" in c && c.dentro);
    assert.deepEqual(c.objetivo, p.centro.toArray());
  }
});

async function montarNave(grupo = new Group()) {
  const maquinas = Object.fromEntries(await Promise.all(Object.keys(fichas).map(async (id) => [id, await leerGlb(id)] as const)));
  const catalogo = (await new GLTFLoader().parseAsync(new Uint8Array(gunzipSync(readFileSync(archivos + "nave.glb.gz"))).buffer, "")).scene;
  const mapa = nave(grupo, planta, catalogo, { caminos: json("pasillos.json"), a_pie: json("a_pie.json"), fichas, implantacion: json("implantacion.json"), maquinas }, (textContent) => ({ textContent, dataset: {} }));
  return mapa;
}

test("ver el interior solo cambia la carcasa de la máquina elegida y al quitarlo la recupera donde estaba", async () => {

  const grupo = new Group(), mapa = await montarNave(grupo);
  const cambios = espejo({ Planta: grupo });
  const rutas = new Map<number, string>(),
    vistas = new Map<number, number[]>();
  // Matriz de cada nodo de carcasa que se ve, con la máquina abierta o cerrada.
  function foto(t: number, elegida: number, interior: boolean) {
    const ocupadas = situar(turno, t).ocupadas;
    mapa.actualizar(turno, ocupadas, [], t, elegida, false, undefined, interior);
    const { nuevas, ids, matrices, ocultas } = cambios();
    for (const m of nuevas.mallas) m.rutas.forEach((r, i) => rutas.set(m.primero + i, r.slice(1).join("/")));
    for (const i of ocultas) vistas.delete(i);
    ids.forEach((id, i) => vistas.set(id, [...matrices.subarray(16 * i, 16 * i + 16)]));
    return new Map([...vistas].map(([id, m]) => [rutas.get(id)!, m] as const).filter(([r]) => /^(Puestos|Carcasas)\//.test(r)));
  }
  const t = inicio_s + 5000;
  const opaca = foto(t, 0, false);
  for (const id of new Set(mapa.posiciones.map((p) => p.modelo))) {
    const j = mapa.posiciones.findIndex((p) => p.modelo === id);
    if (!mapa.conCarcasa(j)) continue;
    const abierta = foto(t, j, true);
    const faltan = [...opaca.keys()].filter((r) => !abierta.has(r));
    assert.ok(faltan.length, id);
    assert.equal(new Set(faltan.map((r) => r.split("/")[1])).size, 1, id);
    assert.equal(abierta.size, opaca.size - faltan.length, id);
  }
  assert.deepEqual(foto(t, 0, false), opaca);
});

test("una avería a mitad del corte detiene el útil, la pieza y los giros donde estaban", () => {
  for (const op of ["CUL-01.1", "OP-40", "OP-60", "OP-90"]) {
    const ciclo = cicloDe(op),
      j = ciclo.findIndex((e) => /^(mecanizado|proceso_de_estacion)$/.test(e.nombre)),
      e = ciclo[j],
      corte = e.inicio_s + 0.43 * (e.fin_s - e.inicio_s);
    const historial = [
      ...ciclo.slice(0, j),
      { ...e, fin_s: corte },
      incidente(corte, corte + 100),
      { ...e, inicio_s: corte + 100, fin_s: e.fin_s + 100 },
    ];
    const foto = (t: number) => enPuesto(op, historial, t).partes;
    assert.deepEqual(foto(corte + 10), foto(corte + 90), op);
    assert.deepEqual(foto(corte + 100), foto(corte + 90), op);
    // Y después sigue.
    assert.notDeepEqual(foto(corte + 101), foto(corte + 90), op);
  }
});

test("la inducción calienta las muñequillas en la primera estación y los apoyos en la segunda, con las bobinas cerradas", () => {
  const historial = cicloDe("OP-70");
  const vistas = new Set();
  for (let t = 0; t < historial.at(-1)!.fin_s; t += 0.1) {
    const { s, pieza } = enPuesto("OP-70", historial, t);
    const en = pieza && Math.round(pieza.a(pieza.p.centro_mm)[0]);
    if (s.bobinas > 0) assert.equal(en, 1690, `en ${t}`);
    if (s.bobinas_s > 0) assert.equal(en, 3690, `en ${t}`);
    if (!s.proceso!.corta) continue;
    const { solido, i, hasta } = s.proceso!;
    const segunda = rasgosDe(solido, "OP-70").slice(i, hasta).every((r) => Math.abs(r.centro[2]) < 1);
    assert.deepEqual([s.bobinas, s.bobinas_s, en], segunda ? [0, 1, 3690] : [1, 0, 1690], `en ${t}`);
    vistas.add(hasta - i);
  }
  assert.deepEqual([...vistas], [4, 5]);
});

test("ninguna forja se levanta a pulso", () => {
  const ciguenal = Object.keys(turno.modelo.ruta).filter((op) => op.startsWith("OP-"));
  for (const op of ciguenal) {
    const { instantes, vistos } = filmar(op, op === "OP-80" ? 0.5 : 0.1);
    for (let i = 1; i < instantes.length; i++) {
      const [a, b] = [i - 1, i].map((k) => vistos.get(instantes[k])!);
      if (a.s.gesto!.b !== b.s.gesto!.b) continue;
      const paso = (grupo: "piezas" | "equipo", nodo: string) => {
        const [de, hasta] = [a[grupo].get(nodo), b[grupo].get(nodo)];
        return de && hasta ? hasta.map((v, n) => v - de[n]) : [0, 0, 0];
      };
      for (const nodo of b.piezas.keys()) {
        const suyo = paso("piezas", nodo);
        if (suyo[2] < 0.1) continue;
        // Sube a la vez que la pinza del pórtico, el gancho o la mesa.
        assert.ok(
          [...b.equipo.keys()].some((n) => distancia(paso("equipo", n), suyo) < 1e-6),
          `${op} en ${instantes[i]}`,
        );
      }
    }
  }
});

test("el cigüeñal sigue en la máquina entre OP-30, OP-40 y OP-50", () => {
  const presente = (op: string, dentro: number) => {
    const historial = cicloDe(op);
    return situacion(planta, fichas["komatsu-gpm320"], historial, historial.at(-1)!.fin_s + dentro).presente;
  };
  assert.deepEqual(["OP-30", "OP-40", "OP-50"].map((op) => presente(op, 5)), [true, true, false]);
});

test("nadie queda dentro de la Lagun al cerrar y la tapa siempre está sujeta", () => {
  const { historial, instante, instantes, vistos } = filmar("TAP-01", 0.05);
  for (const { s, manos } of vistos.values())
    // Con una hoja en movimiento, las manos están fuera del plano de las puertas.
    if (manos && (s.puerta_i! < 1 || s.puerta_d! < 1)) assert.ok(manos.flat().every((m) => m[1] < 200), `mano dentro en ${s.t}`);
  const fase = (nombre: string) => historial.find((e) => e.nombre === nombre);
  const verificacion = fase("verificacion_referencias")!;
  assert.equal(vistos.get(instantes.findLast((t) => t < verificacion.inicio_s + 10)!)!.s.puerta_d, 1);
  assert.equal(instante(verificacion.fin_s).s.puerta_d, 0);
  // El apriete nuevo sujeta antes de soltar el anterior.
  for (const [nombre, viejo, nuevo] of [
    ["cambio_de_apriete_JA_a_JI1", "JA", "JI1"],
    ["traslado_de_apriete_JI1_a_JI2", "JI1", "JI2"],
  ] as const) {
    const { inicio_s, fin_s } = fase(nombre)!;
    for (const t of instantes.filter((x) => inicio_s <= x && x < fin_s))
      assert.ok(Math.max(vistos.get(t)!.s[viejo]!, vistos.get(t)!.s[nuevo] ?? 0) === 1, `suelta en ${t}`);
    assert.equal(instante(fin_s).s[viejo], 0);
  }
});

test("una avería a mitad de la carga deja la tapa apoyada y el gesto se retoma", () => {
  const [carga] = cicloDe("TAP-01");
  const { centro_mm, medio_mm } = fichas["amarre-tapa"].piezas[0];
  const [ex, ey, ez] = fichas["lagun-l2000"].puesto.sitios_pieza.entrada as number[];
  const apoyos = new Set();
  for (let corte = 0.3; corte < carga.fin_s; corte += 0.3) {
    const historial = [
      { ...carga, fin_s: corte },
      incidente(corte, 100),
      { ...carga, inicio_s: 100, fin_s: 100 + carga.fin_s - corte },
    ];
    const s = (t: number) => situacion(planta, fichas["lagun-l2000"], historial, t, enCurso(historial, t));
    const { nodos } = ver(fichas, "lagun-l2000", ["TAP-01"], s(50)).partes.find((p) => p.modelo === "amarre-tapa")!;
    const [x, y, z] = aplicar(nodos["Tapa de culata · junta arriba"]!, centro_mm);
    // O sigue en el soporte, 200 mm más cerca de la puerta por la mesa, o está en el útil.
    const enSoporte = distancia([x, y - 200, z - medio_mm[2]], [ex, ey, ez]) < 1;
    if (!enSoporte) assert.ok(distancia([x, y, z], centro_mm) < 1, "suspendida al cortar en " + corte);
    apoyos.add(enSoporte);
    assert.deepEqual(s(100).gesto, s(50).gesto);
  }
  assert.equal(apoyos.size, 2);
});

test("la preparación entre ciclos lleva al operario al panel sin enseñar la descarga anterior", () => {
  const j = turno.modelo.unidades.findIndex((u) => turno.porPuesto.get(clave(u))?.some((e) => e.tipo === "fases" && !e.fase));
  const u = turno.modelo.unidades[j],
    ficha = fichas[instalados[j].modelo];
  const historial = turno.porPuesto.get(clave(u))!;
  const e = historial.find((x): x is Fase => x.tipo === "fases" && !x.fase);
  assert.ok(e);
  const operaciones = Object.keys(turno.modelo.ruta).filter((o) => turno.modelo.ruta[o].recurso === u.recurso);
  // También cuando el turno empieza con ella.
  for (const suyo of [historial, [e]]) {
    const s = situacion(planta, ficha, suyo, e.inicio_s + 60, e);
    const { persona } = ver(fichas, instalados[j].modelo, operaciones, s);
    assert.equal(s.gesto!.b.haz, preparacion(60, e.intervencion, e.con_ajuste).b.haz);
    assert.equal(s.presente, false);
    assert.deepEqual(persona!.sitio, ficha.puesto.sitios.panel);
  }
});

test("la vista de la tapa no depende de lo que se haya consultado antes", async () => {
  const { buffer } = new Uint8Array(readFileSync(archivos + "tapa.glb"));
  const { scene } = await new GLTFLoader().parseAsync(buffer, "");
  const caras = new Float32Array(new Uint8Array(readFileSync(archivos + "junta.bin")).buffer);
  const amarre = new Uint8Array(gunzipSync(readFileSync(archivos + "maquinas/amarre-tapa.glb.gz")));
  const cad = await new GLTFLoader().parseAsync(amarre.buffer, "");
  const celda = celdaTapa(scene, planta, fichas, caras, cad.scene);
  const historial = cicloDe("TAP-01");
  const foto = (t: number) => {
    celda.actualizar(historial, t, enCurso(historial, t));
    scene.updateMatrixWorld(true);
    const vistas: number[][] = [];
    scene.traverseVisible((o) => o instanceof Mesh && vistas.push(o.matrixWorld.toArray()));
    return vistas;
  };
  // El cambio de herramienta dura 2 s.
  const instantes = Array.from({ length: Math.floor(historial.at(-1)!.fin_s) }, (_, i) => i + 0.4);
  const ida = instantes.map(foto);
  // Se retrocede de 59 en 59 s, así que a cada cambio de herramienta se llega desde el planeado.
  for (const i of instantes.keys()) {
    const k = (253 * i) % ida.length;
    assert.deepEqual(foto(instantes[k]), ida[k], "en " + instantes[k]);
  }
});

test("la ficha de un puesto se renueva cada vez que cambian sus datos", () => {
  for (const u of turno.modelo.unidades) {
    const vistas = new Map();
    for (let t = inicio_s; t < fin_s; t += 97) {
      const e = enCurso(turno.porPuesto.get(clave(u)) ?? [], t);
      const k = suceso(turno, u, e, t),
        datos = JSON.stringify(ficha(turno, u, e, t));
      assert.equal(vistas.get(k) ?? datos, datos, puesto(u) + " en " + t);
      vistas.set(k, datos);
    }
  }
});

test("al andar, el pie de apoyo no resbala", () => {
  const huella = (f: number, lado: number) => [lado * 110, 2000 * f, 0, 0];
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

test("al girar, ni el tobillo ni la cadera se retuercen", () => {
  const frente = (m: Matrix4) => Math.atan2(m.elements[8], m.elements[10]);
  for (const cuerpo of cuerpos)
    for (const giro of [0, 90, 179, -179, 270]) {
      // Los pies siguen donde estaban y el cuerpo ya mira a otro lado.
      const pies = [1, -1].map((lado) => pisar([0, 0, 0], lado));
      const huesos = esqueleto({ sitio: [0, 0, giro], pies, manos: [1, -1].map((lado) => suelta([0, 0, giro], lado)) }, cuerpo);
      const parte = (nombre: string) => huesos[PARTES.indexOf(nombre)];
      for (const lado of ["_i", "_d"])
        for (const [a, b] of [["pelvis", "muslo" + lado], ["pierna" + lado, "pie" + lado]]) {
          const tuerce = Math.abs(Math.atan2(Math.sin(frente(parte(a)) - frente(parte(b))), Math.cos(frente(parte(a)) - frente(parte(b)))));
          assert.ok(tuerce < 0.7, `${b} a ${tuerce.toFixed(2)} rad de ${a} con el cuerpo a ${giro}°`);
        }
    }
});

const vehiculos = trafico(turno.modelo, fichas, instalados, json("pasillos.json"), turno);
const libres = plantilla(turno.modelo, fichas, instalados, json("a_pie.json"), turno, vehiculos);
// Dónde está cada persona del turno en un instante, en mm del plano. Quien va corriendo no tiene sitio.
function personal() {
  const historiales = turno.porPuesto;
  return (t: number) => {
    const sitios = libres(t).map(({ nombre, postura }): [string, number[]] => [nombre, postura!.sitio.slice(0, 2)]);
    turno.modelo.unidades.forEach((u, j) => {
      const historial = historiales.get(clave(u)) ?? [];
      const e = enCurso(historial, t);
      if (e?.persona == null) return;
      const { modelo: id, x_m, y_m, giro_grados } = instalados[j];
      const [x, y] = sitioEn(turno.modelo, fichas[id], historial, t, e);
      sitios.push([u.grupo + "/" + e.persona, delCuerpo([x_m * 1000, y_m * 1000, giro_grados], [-x, y, 0]).slice(0, 2)]);
    });
    return sitios;
  };
}

test("cada persona está en un solo sitio todo el turno, llega a tiempo y nadie corre", () => {
  const donde = personal();
  const plantillaCompleta = new Set(donde(inicio_s).map(([nombre]) => nombre));
  const inicios = turno.modelo.unidades.flatMap((u) =>
    turno.porPuesto.get(clave(u))!.flatMap((e) => (e.persona != null && e.inicio_s > inicio_s ? [e.inicio_s] : [])),
  );
  // El comienzo de una tarea es donde se vería un salto. Se añaden instantes sueltos en desorden.
  const instantes = Array.from({ length: 250 }, (_, i) => inicios[(i * 7919) % inicios.length] - 0.05).concat(
    Array.from({ length: 250 }, (_, i) => inicio_s + ((i * 6151.7) % (fin_s - inicio_s - 1))),
  );
  for (const t of instantes) {
    const [antes, luego] = [donde(t), donde(t + 0.1)];
    assert.equal(antes.length, plantillaCompleta.size, "personas en " + t);
    const previos = new Map(antes);
    assert.equal(previos.size, plantillaCompleta.size, "dos sitios en " + t);
    for (const [nombre, sitio] of luego)
      assert.ok(distancia(sitio, previos.get(nombre)!) <= 200 + 1e-6, `${nombre} corre en ${t}`);
  }
});

test("al andar nadie atraviesa un pórtico, una pluma ni una mesa", () => {
  const operaciones = (j: number) =>
    Object.keys(turno.modelo.ruta).filter((o) => turno.modelo.ruta[o].recurso === turno.modelo.unidades[j].recurso);
  const huellas = instalados.flatMap(({ modelo, x_m, y_m, giro_grados }, j) =>
    anexos(fichas[modelo], operaciones(j)).flatMap(({ suelo_mm = [] }) =>
      suelo_mm.map(([x0, y0, x1, y1]) => {
        const p = [[x0, y0], [x1, y1]].map(([x, y]) => delCuerpo([x_m * 1000, y_m * 1000, giro_grados], [-x, y, 0]));
        return new Box3().setFromPoints(p.map(([x, y]) => new Vector3(x, y, 0)));
      }),
    ),
  );
  assert.ok(huellas.length > 100);
  for (let t = inicio_s; t < fin_s; t += 7.3)
    for (const { nombre, postura } of libres(t, false)) {
      const [x, y] = postura!.sitio;
      assert.ok(!huellas.some((h) => h.containsPoint(new Vector3(x, y, 0))), `${nombre} en ${t}`);
    }
});

test("quien va a pie deja pasar a los vehículos y espera sin salirse de su camino", () => {
  const sinTrafico = plantilla(turno.modelo, fichas, instalados, json("a_pie.json"), turno, () => []);
  const rozados = (gente: typeof libres) => {
    const pares = new Set();
    for (let t = inicio_s; t < fin_s; t += 1.5) {
      const cerca = vehiculos(turno.misiones.filter((m) => m.inicio_s <= t && t < m.fin_s), t).filter((v) => !v.apoyada);
      for (const { nombre, postura } of gente(t, false))
        for (const v of cerca)
          if (postura && separacion(v, postura.sitio.map((x) => x / 1000)) < 0.25) pares.add([nombre, v.flota, v.viaje && "inicio_s" in v.viaje ? v.viaje.inicio_s : undefined].join());
    }
    return pares.size;
  };
  // Puede quedar alguno, cuando el motor no deja tiempo para esperar.
  assert.ok(rozados(libres) < rozados(sinTrafico));
});

test("el personal de las salas de apoyo encadena sus tareas sin saltos ni atravesar muebles", async () => {
  const { apoyo } = await montarNave();
  const transportes = (suyos: Parameters<typeof vehiculos>[0], t: number) => vehiculos(suyos, t);
  const plan = apoyo.preparar(turno, transportes);
  // Lo que se mueve o se abre no cuenta como mueble, y en una silla hay que sentarse.
  const muebles = Object.entries(recintos).flatMap(([zona, { nodos }]) => {
    const { x_m, y_m } = turno.modelo.plano.elementos.find((e) => e.id === zona)!;
    return Object.entries(nodos()).filter(([n]) => !/puerta|Transpaleta|Contenedor|Viruta|Carro de|Silla/i.test(n)).flatMap(([, formas]) =>
      formas.flatMap((g) => {
        const caja = new Box3().setFromObject(new Mesh(g));
        return caja.max.z > 250 && caja.min.z < 1700 ? [caja.translate(new Vector3(x_m * 1000, y_m * 1000, 0))] : [];
      }));
  });
  assert.ok(muebles.length > 500);
  const tecnico = plan.de("Técnico de laboratorio");
  for (let t = inicio_s; t < fin_s; t += 2.9)
    for (const [familia, pieza] of apoyo.enMarcha(plan, t, apoyo.postura(tecnico, ratoEn(tecnico, t), t, false).sitio))
      assert.ok(pieza.every(Number.isFinite), `${familia} en ${t}`);
  for (const agenda of plan.lista) {
    const { nombre, ratos } = agenda;
    assert.equal(ratos[0].desde_s, inicio_s, nombre);
    assert.ok(ratos.at(-1)!.hasta_s >= fin_s, nombre);
    ratos.slice(1).forEach((r, i) => assert.ok(Math.abs(r.desde_s - ratos[i].hasta_s) < 1e-6, `${nombre} en ${r.desde_s}`));
    const donde = (t: number) => apoyo.postura(agenda, ratoEn(agenda, t), t, false).sitio;
    for (let t = inicio_s; t < fin_s - 1; t += 3.7) {
      const sitio = donde(t);
      assert.ok(distancia(sitio.slice(0, 2), donde(t + 0.1).slice(0, 2)) < 300, `${nombre} salta en ${t}`);
      assert.ok(!muebles.some((m) => sitio[0] > m.min.x && sitio[0] < m.max.x && sitio[1] > m.min.y && sitio[1] < m.max.y), `${nombre} en ${t}`);
    }
  }
});

test("el técnico de laboratorio atiende todos los ensayos", async () => {
  const { apoyo } = await montarNave();
  const plan = apoyo.preparar(turno, () => []);
  const atendidos = new Set(plan.de("Técnico de laboratorio").ratos.map((r) => r.e));
  assert.ok(turno.ensayos.length > 50);
  for (const e of turno.ensayos) if (e.libre_s > inicio_s && e.inicio_s < fin_s) assert.ok(atendidos.has(e), `${e.equipo} en ${e.inicio_s}`);
});

test("con una sala fuera de cámara no queda ninguna muestra ni útil sin colocar", async () => {
  const grupo = new Group(), mapa = await montarNave(grupo);
  const cambios = espejo({ Planta: grupo });
  const t = inicio_s + 5000;
  const lejos = { ve: () => false, detalle: () => false } as unknown as ReturnType<typeof visibilidad>;
  mapa.actualizar(turno, situar(turno, t).ocupadas, [], t, 0, false, lejos, false);
  const { nuevas, ids, matrices } = cambios();
  const rutas = new Map(nuevas.mallas.flatMap((m) => m.rutas.map((r, i) => [m.primero + i, r.slice(1)] as const)));
  const suyas = [...ids].flatMap((id, k) => (rutas.get(id)?.[0] === "Servicios técnicos" ? [[rutas.get(id)!.join("/"), new Matrix4().fromArray(matrices, 16 * k)] as const] : []));
  assert.ok(suyas.length > 50);
  // Las cotas de los modelos van en milímetros y la escena en metros.
  for (const [ruta, m] of suyas) assert.ok(Math.abs(m.determinant()) < 1e-6, ruta);
});

test("los rótulos distinguen mayúsculas y minúsculas", () => {
  const mezcla = rotulo("AlSi7MgCu0,5", [0, 0, 0], 100, 0xffffff);
  const mayus = rotulo("ALSI7MGCU0,5", [0, 0, 0], 100, 0xffffff);
  assert.notEqual(mezcla.length, mayus.length);
  for (const ch of "abcdefghijklmnopqrstuvwxyzñáéíóúü") assert.ok(rotulo(ch, [0, 0, 0], 100, 0xffffff).length > 0, ch);
});

test("si un viaje obliga a correr, la persona no se dibuja y su destino lo indica", () => {
  const caminos = json("a_pie.json");
  let t = inicio_s,
    viaje;
  while (!viaje) viaje = libres((t += 5)).find((x) => x.destino !== undefined);
  const k = clave(turno.modelo.unidades[viaje.destino!]);
  // La misma tarea, como si la hubieran llamado tres décimas antes de empezar.
  const todos = turno.porPuesto.get(k)!;
  const i = todos.findIndex((e) => e.inicio_s > t && viaje.nombre.endsWith("/" + e.persona));
  const tarde = { ...todos[i], solicitud_s: todos[i].inicio_s - 0.3 };
  const historiales = new Map(turno.porPuesto).set(k, todos.with(i, tarde));
  const { postura, destino } = plantilla(turno.modelo, fichas, instalados, caminos, { ...turno, porPuesto: historiales }, vehiculos)(tarde.inicio_s - 0.1).find(
    (x) => x.nombre === viaje.nombre,
  )!;
  assert.deepEqual([postura, destino], [null, viaje.destino]);
});

test("las figuras de oficina siguen sentadas en su silla y mueven las manos sin saltos", () => {
  const instantes = Array.from({ length: 1500 }, (_, i) => inicio_s + i * 0.1);
  const vistos = new Map(
    instantes.toSorted((a, b) => Math.sin(1e4 * a) - Math.sin(1e4 * b)).map((t) => [t, oficinistas(t)]),
  );
  const actos = new Set();
  instantes.slice(1).forEach((t, i) =>
    vistos.get(t)!.forEach(({ nombre, lugar, postura, personaje }, k) => {
      const antes = vistos.get(instantes[i])![k];
      assert.deepEqual([lugar, postura.sitio], [antes.lugar, antes.postura.sitio]);
      const manos = manosDe(postura, personaje.cuerpo);
      manos.forEach((m, lado) => {
        assert.ok(distancia(m, postura.manos[lado]) < 0.1, `${nombre} no llega en ${t}`);
        assert.ok(distancia(m, antes.postura.manos[lado]) < 80, `${nombre} da un tirón en ${t}`);
      });
      actos.add(k + ":" + Math.round(postura.manos[0][2] / 100));
    }),
  );
  // Cada figura cambia de postura a lo largo de un par de minutos.
  assert.ok(actos.size > 14);
});

test("el espejo manda cada cambio una vez y reproduce la escena entera", () => {
  const raiz = new Group(),
    piso = new Group();
  const material = new MeshStandardMaterial();
  const lote = new InstancedMesh(new BoxGeometry(), material, 3);
  const suelta = new Mesh(new BoxGeometry(), material);
  piso.add(suelta);
  raiz.add(lote, piso);
  const cambios = espejo({ Planta: raiz });
  const vista = new Map();
  const seguir = () => {
    const c = cambios();
    c.ids.forEach((id, i) => vista.set(id, c.matrices[16 * i + 12]));
    c.ocultas.forEach((id) => vista.delete(id));
    return [...c.ids, ...c.ocultas];
  };
  const poner = (i: number, x: number, alto = 1) => {
    lote.setMatrixAt(i, new Matrix4().makeScale(1, alto, 1).setPosition(x, 0, 0));
    lote.instanceMatrix.needsUpdate = true;
  };
  [1, 2, 3].forEach((x, i) => poner(i, x));
  assert.equal(seguir().length, 4);
  assert.deepEqual(seguir(), []);
  lote.position.x = 2;
  assert.equal(seguir().length, 3);
  lote.position.x = 0;
  assert.equal(seguir().length, 3);
  assert.deepEqual([...vista.values()], [1, 2, 3, 0]);
  // Se mueve una, se esconde otra aplastada, y una más queda fuera de la cuenta con el piso oculto.
  poner(0, 5);
  poner(1, 0, 0);
  lote.count = 2;
  piso.visible = false;
  assert.equal(seguir().length, 4);
  assert.deepEqual([...vista], [[0, 5]]);
  lote.count = 3;
  piso.visible = true;
  suelta.position.x = 7;
  assert.equal(seguir().length, 2);
  assert.deepEqual([...vista.values()].toSorted(), [3, 5, 7]);
});

const jornada = await leer(readFileSync(archivos + "jornada.jsonl.gz"));
assert.ok(jornada.logistica);
const recinto = json("logistica.json");
const movimientos = filas(jornada.logistica!.movimientos);
const barajar = (lista: number[]) => lista.toSorted((a, b) => Math.sin(1e4 * a) - Math.sin(1e4 * b));
const cada = (paso_s: number) => Array.from({ length: 86400 / paso_s }, (_, i) => jornada.config.inicio_s + i * paso_s);
const dentro = (t: number) => t > jornada.config.inicio_s + 1 && t < jornada.config.fin_s - 1;

test("las existencias de un instante no dependen del camino seguido para llegar", () => {
  const copia = ({ sitios, piezas, estados }: ReturnType<ReturnType<typeof historia>>) => [[...sitios], [...piezas], [...estados]];
  const seguida = historia(jornada.logistica!);
  const vistos = new Map(cada(1777).map((t) => [t, copia(seguida(t))]));
  for (const t of [...vistos.keys()].toReversed()) assert.deepEqual(copia(seguida(t)), vistos.get(t));
  for (const t of barajar([...vistos.keys()]).slice(0, 12)) assert.deepEqual(copia(historia(jornada.logistica!)(t)), vistos.get(t));
  // Cada hueco tiene como mucho un bastidor.
  for (const [sitios] of vistos.values()) {
    const fijos = sitios.filter((s) => s in recinto.sitios);
    assert.equal(fijos.length, new Set(fijos).size);
  }
});

test("cada bastidor pasa de su apoyo a las horquillas y de ellas al destino sin saltar", () => {
  const almacenes = logistica(new Group(), recinto);
  const vias = trafico(jornada.modelo, fichas, instalados, json("pasillos.json"), jornada);
  const en = (m: Movimiento, t: number) => {
    almacenes.actualizar(jornada, vias(jornada.misiones.filter((x) => x.inicio_s <= t && t < x.fin_s), t), t);
    return almacenes.donde(["bastidor", m.bastidor]);
  };
  let vistos = 0;
  for (const m of movimientos.filter((x) => dentro(x.toma_s) && dentro(x.deja_s)).filter((_, i) => i % 23 === 0))
    for (const t of [m.toma_s, m.deja_s]) {
      const [antes, despues] = [en(m, t - 0.01), en(m, t + 0.01)];
      if (!antes || !despues) continue; // empieza o acaba en un puesto del taller
      assert.ok(distancia(antes, despues) < 0.15, `${m.medio} de ${m.origen} a ${m.destino} salta ${distancia(antes, despues)} m`);
      vistos++;
    }
  assert.ok(vistos > 200);
});

test("cada visita mueve la carga que declara y ocupa sola su puerta y el patio de maniobras", () => {
  const { camiones } = jornada.logistica!;
  const enteras = camiones.filter((c) => dentro(c.fases[0].inicio_s) && dentro(c.fases.at(-1)!.fin_s));
  assert.ok(enteras.length > 20);
  for (const c of enteras) {
    const suyos = (lado: "origen" | "destino") => movimientos.filter((m) => m[lado].startsWith(`CAMION/${c.id}/`)).length;
    assert.deepEqual([suyos("origen"), suyos("destino")], [c.trae, c.lleva], c.id);
  }
  const sinSolape = (tramos: [number, number, string][], que: string) => {
    const orden = tramos.toSorted((a, b) => a[0] - b[0]);
    orden.slice(1).forEach(([a, , id], i) => assert.ok(orden[i][1] <= a + 1e-6, `${que}: ${orden[i][2]} y ${id}`));
  };
  const de = (nombres: string[]) => camiones.flatMap((c) => c.fases.filter((f) => nombres.includes(f.nombre)).map((f) => [f.inicio_s, f.fin_s, c.id] as [number, number, string]));
  sinSolape(de(["maniobra", "salida"]), "maniobras");
  for (const puerta of Object.keys(recinto.puertas))
    sinSolape(camiones.filter((c) => c.puerta === puerta).map((c) => [c.fases.find((f) => f.nombre === "maniobra")!.inicio_s, c.fases.at(-1)!.inicio_s, c.id]), puerta);
});

test("el EMS retrocede de una vez y el dúo corrige hacia delante antes del atraque", () => {
  for (const conjunto of ["ems", "duo"]) {
    const ruta = "directo_" + conjunto + "/OUT-1";
    const { poses, parada } = recinto.rutas[ruta];
    assert.ok(parada);
    const camion = jornada.logistica!.camiones.find((c) => c.conjunto === conjunto);
    assert.ok(camion, conjunto);
    const fase = camion.fases.find((f) => f.ruta === ruta);
    assert.ok(fase);
    const { inicio_s, fin_s } = fase;
    const pose = (t: number) => enPatio(camion, recinto.rutas, t)!;
    const alto = inicio_s + poses[parada][0];
    assert.equal(pose(alto + 2).ruedas, pose(alto + 23).ruedas);
    const sentidos: number[] = [];
    const [salto] = retrocesos([camion], recinto.rutas);
    assert.ok(pose(salto.t + 0.1).marchaAtras);
    for (let t = salto.t + 0.1; t < fin_s; t += 0.1) {
      const p = pose(t);
      assert.equal(p.caja, 1);
      const sentido = Math.sign(p.ruedas - pose(t - 0.05).ruedas);
      if (sentido && sentido !== sentidos.at(-1)) {
        assert.equal(p.marchaAtras, sentido < 0);
        sentidos.push(sentido);
      }
    }
    assert.deepEqual(sentidos, conjunto === "duo" ? [-1, 1, -1] : [-1]);
    const final = pose(fin_s - 0.01);
    const cola = enCaja(final, [-12, 0, 0], recinto.enganche_m);
    assert.ok(Math.abs(cola.y - recinto.puertas["OUT-1"]) < 0.01 && Math.abs(cola.x) < 0.3);
    assert.ok(final.extras.every((a) => Math.abs(a - final.tractora) < 0.001));
  }
});

test("los camiones del recinto no se pisan", () => {
  const caja = (x: number, y: number, a: number, [x0, x1]: number[], medio: number) => {
    const [c, s] = [Math.cos(a), Math.sin(a)];
    return [[x0, -medio], [x1, -medio], [x1, medio], [x0, medio]].map(([u, v]) => [x + u * c - v * s, y + u * s + v * c]);
  };
  // Dos rectángulos se separan si alguno de sus lados deja al otro fuera.
  const separados = (p: number[][], q: number[][]) =>
    [p, q].some((r) =>
      [0, 1].some((i) => {
        const n = [r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]];
        const [a, b] = [p, q].map((k) => k.map(([x, y]) => x * n[0] + y * n[1]));
        return Math.max(...a) < Math.min(...b) || Math.max(...b) < Math.min(...a);
      }),
    );
  let juntos = 0;
  for (const t of cada(5)) {
    const huellas = jornada.logistica!.camiones.flatMap((c) => {
      const p = enPatio(c, recinto.rutas, t);
      if (!p) return [];
      const k = enCaja(p, [0, 0, 0], recinto.enganche_m);
      const intermedios = modulos(p, recinto.enganche_m).slice(0, -1).map((m) =>
        caja(m.x, m.y, m.rumbo, m.nombre === "Link" ? [-8.8, 0.95] : m.nombre === "Dolly" ? [-5.1, 0] : [-12, 1.7], 1.28));
      return [{ id: c.id, cajas: [caja(p.x, p.y, p.tractora, [-0.9, 5.1], 1.25), ...intermedios, caja(k.x, k.y, p.semirremolque, [-12, 1.5], 1.275)] }];
    });
    huellas.forEach((a, i) =>
      huellas.slice(i + 1).forEach((b) => {
        juntos++;
        for (const p of a.cajas) for (const q of b.cajas) assert.ok(separados(p, q), `${a.id} y ${b.id} en ${t}`);
      }),
    );
  }
  assert.ok(juntos > 1000);
});

test("un bastidor o un camión se elige por el punto pulsado y su ficha sigue la jornada", () => {
  const almacenes = logistica(new Group(), recinto);
  const datos = consultas(jornada, almacenes.de(jornada).estado, Object.keys(recinto.sitios));
  const carga = movimientos.find((m) => m.destino.startsWith("CAMION/") && dentro(m.toma_s) && dentro(m.deja_s));
  assert.ok(carga);
  const id = carga.destino.split("/")[1];
  almacenes.actualizar(jornada, [], carga.toma_s - 1);
  for (const objeto of [["bastidor", carga.bastidor], ["camion", id]] as import("./datos.mjs").Objeto[]) {
    const [x, y, z] = almacenes.donde(objeto)!;
    // El punto de un camión queda sobre el techo de la caja.
    assert.deepEqual(almacenes.tocado([x, y - 0.1, z], carga.toma_s - 1), objeto);
  }
  const cargados = (t: number) => Object.fromEntries(datos.ficha(["camion", id], t).datos).Carga;
  assert.notEqual(cargados(carga.toma_s), cargados(carga.deja_s));
  const [antes, despues] = datos.saltos(["bastidor", carga.bastidor], carga.toma_s - 1);
  assert.equal(despues, carga.toma_s);
  assert.ok(antes === null || antes < despues);
  const { familias } = datos.resumen(jornada.config.fin_s - 1);
  const expedidos = familias.reduce((n, f) => n + Number(f.at(-1)), 0);
  assert.equal(expedidos, movimientos.filter((m) => m.piezas && m.destino.startsWith("CAMION/") && m.deja_s >= jornada.config.inicio_s && m.deja_s < jornada.config.fin_s - 1).length);
  const porId = new Map(jornada.misiones.map((m) => [String(m.id), m.familia]));
  const cruzado = movimientos.find(
    (m) => m.medio === "mision" && dentro(m.toma_s) && porId.get(String(m.ref)) && porId.get(String(m.ref)) !== jornada.logistica!.bastidores[m.bastidor][2],
  );
  assert.ok(cruzado);
  const fichaCruzado = datos.ficha(["bastidor", cruzado.bastidor], (cruzado.toma_s + cruzado.deja_s) / 2);
  assert.match(Object.fromEntries(fichaCruzado.datos).Destino, /\(misión de .+\)$/);
  assert.ok(fichaCruzado.filas.some((f) => f.actual && /\(misión de .+\)$/.test(f.texto)));
});

test("todas las preparaciones de la jornada tienen a la persona delante de su mando", () => {
  let vistas = 0;
  jornada.modelo.unidades.forEach((u, j) => {
    const { modelo: id } = instalados[j];
    const operaciones = Object.keys(jornada.modelo.ruta).filter((o) => jornada.modelo.ruta[o].recurso === u.recurso);
    const historial = jornada.porPuesto.get(clave(u)) ?? [];
    for (const e of historial.filter((x) => x.tipo === "fases" && x.fase === 0 && x.persona != null)) {
      const s = situacion({ ...jornada.modelo, piezas: planta.piezas }, fichas[id], historial, (e.inicio_s + e.fin_s) / 2, e);
      const { persona } = ver(fichas, id, operaciones, s);
      for (const c of cuerpos)
        manosDe(persona!, c).forEach((m, i) => assert.ok(distancia(m, persona!.manos[i]) < 0.1, `${puesto(u)} en ${e.inicio_s}, ${c}`));
      vistas++;
    }
  });
  assert.ok(vistas > 20);
});

test("la barra de la jornada lleva la hora civil y el día que empieza a medianoche", () => {
  const horas = horario(jornada);
  assert.deepEqual([horas[0], horas[1], horas.at(-1)], ["22 h", "15 ene", "22 h"]);
  assert.equal(horario(turno).length, 9);
});

test("quien conduce llega a los mandos y apoya los pies en su cabina", () => {
  for (const [medio, postura] of Object.entries(AL_MANDO)) {
    for (const cuerpo of cuerpos) {
      const huesos = esqueleto(postura, cuerpo);
      agarres(huesos, postura.agarre).forEach((mano, i) => {
        const [x, y, z] = postura.manos[i];
        assert.ok(mano.distanceTo({ x: x / 1000, y: z / 1000, z: -y / 1000 }) < 0.01, medio + ": mano " + i);
      });
      ["pie_i", "pie_d"].map((p) => PARTES.indexOf(p)).forEach((k, i) => {
        const alto = huesos[k].elements[13] - postura.pies[i][2] / 1000;
        assert.ok(Math.abs(alto - 0.1) < 0.01, medio + ": pie " + i);
      });
    }
  }
});

test("la carga entra en su hueco a la altura del hueco y los AGV no cruzan la cabecera de la fila", () => {
  const almacenes = logistica(new Group(), recinto);
  let cerca = 0;
  for (const m of movimientos.filter((x) => x.medio === "retractil" && dentro(x.toma_s) && dentro(x.deja_s)).filter((_, i) => i % 29 === 0))
    for (let t = m.toma_s + 0.5; t < m.deja_s; t += 0.5) {
      almacenes.actualizar(jornada, [], t);
      const l = almacenes.bastidores().get(m.bastidor)!;
      const huecos = [m.origen, m.destino].map((s) => recinto.sitios[s]).filter(Boolean);
      for (const [x, y] of huecos) {
        // Al cambiar de nivel en la misma columna vale el más bajo de los dos.
        const z = Math.min(...huecos.filter((h) => h[0] === x && h[1] === y).map((h) => h[2]));
        if (Math.abs(l.x - x) > 0.05 || Math.abs(l.y - y) > 1.15) continue;
        assert.ok(l.z > z - 1e-6, `${m.origen} a ${m.destino} en ${t}`);
        cerca++;
      }
    }
  assert.ok(cerca > 200);
  const huecos = Object.entries(recinto.sitios).filter(([k]) => k.split("/")[0] in recinto.almacenes);
  const [, via] = jornada.logistica!.vias.find(([, v]) => huecos.some(([, s]) => Math.hypot(s[0] - v[0][0], s[1] - v[0][1]) < 0.01))!;
  assert.ok(Math.abs(via[1][0] - via[0][0]) < 0.01 && Math.abs(via[1][1] - via[0][1]) > 1.8);
});

test("los volúmenes de un tramo llevan cada bastidor una vez y dejan fuera lo que queda lejos", () => {
  const vias = trafico(jornada.modelo, fichas, instalados, json("pasillos.json"), jornada);
  const desde = movimientos.find((m) => m.origen.startsWith("CAMION/") && dentro(m.toma_s))!.toma_s;
  const v = volumenes(jornada, recinto, (t) => vias(jornada.misiones.filter((x) => x.inicio_s <= t && t < x.fin_s), t), { desde, hasta: desde + 10, paso: 0.5 });
  assert.equal(v.pasos, 21);
  const bastidores = [...v.moviles, ...v.fijos].map((x) => x.nombre).filter((n) => n.startsWith("Bastidor"));
  assert.equal(bastidores.length, new Set(bastidores).size);
  const enSitios = historia(jornada.logistica!)(desde).sitios.filter((s) => s in recinto.sitios).length;
  assert.ok(bastidores.length > 0 && bastidores.length < enSitios);
  assert.ok(v.moviles.every((m) => m.poses.length === 4 * v.pasos));
  assert.ok(v.fijos.some((f) => f.nombre.startsWith("Estantería")));
  // La trasera del semirremolque llega mucho antes que su enganche.
  const camion = jornada.logistica!.camiones.find((c) => c.fases.some((f) => f.nombre === "maniobra" && dentro(f.inicio_s)));
  assert.ok(camion);
  const atraca = camion.fases.find((f) => f.nombre === "maniobra")!.fin_s;
  const { fijos } = volumenes(jornada, recinto, () => [], { desde: atraca - 5, hasta: atraca, paso: 0.5 });
  for (const nombre of ["Guía de rueda de ", "Fachada"]) assert.ok(fijos.some((f) => f.nombre.startsWith(nombre)), nombre);
});

test("una carretilla con dos encargos muy seguidos no retrocede en el tiempo", () => {
  const equipo = carretillas({ ...recinto, atraques: {}, camiones: new Map() });
  const hueco = (c: number) => `ENT/1/N/${c}/1`;
  for (const pausa of [3, 7, 12, 40]) {
    const linea = equipo.agenda("retractil", [
      { origen: hueco(1), destino: hueco(2), toma_s: 1000, deja_s: 1040 },
      { origen: hueco(2), destino: hueco(3), toma_s: 1040 + pausa, deja_s: 1080 + pausa },
    ], "ENT-1");
    assert.ok(linea.every((p, i) => !i || p.t >= linea[i - 1].t - 1e-9), `${pausa} s`);
  }
  const larga = equipo.agenda("retractil", [{ origen: "PT/10/S/50/5", destino: "PT/10/S/27/1", toma_s: 1000, deja_s: 1080 }], "PT-1");
  assert.ok(larga.every((p, i) => !i || p.t >= larga[i - 1].t - 1e-9), "primera aproximación larga");
});

test("ninguna carretilla espera parada dentro de otra", () => {
  const { agendas, equipo } = logistica(new Group(), recinto).de(jornada);
  for (const t of cada(5)) {
    const paradas = agendas
      .map((a) => ({ clave: a.clave, p: equipo.enLinea(a.linea, t) }))
      .filter(({ p }) => p.espera_s > 0);
    for (let i = 0; i < paradas.length; i++)
      for (let j = i + 1; j < paradas.length; j++) {
        const d = Math.hypot(paradas[i].p.x - paradas[j].p.x, paradas[i].p.y - paradas[j].p.y);
        assert.ok(d > 2.2, `${paradas[i].clave} y ${paradas[j].clave} paradas juntas en ${t} (d=${d.toFixed(2)})`);
      }
  }
});

test("el zoom recupera la animación solo en los puestos dentro de campo", () => {
  const puesto = { centro: new Vector3(), tam: new Vector3(3, 2, 4) };
  const vista = (alto: number) => visibilidad({
    matriz: new Matrix4().makeOrthographic(-alto, alto, alto / 2, -alto / 2, 0.1, 500).multiply(new Matrix4().makeTranslation(0, 0, -100)).elements,
    ojo: [0, 0, 100],
    orto: true,
    alto,
  });
  assert.equal(vista(150).detalle(puesto), false);
  assert.equal(vista(12).detalle(puesto), true);
  puesto.centro.x = 80;
  assert.equal(vista(12).detalle(puesto), false);
});

test("una persona fuera de cámara no se mueve, pero sale de la imagen y vuelve a su sitio al enfocarla", () => {
  const grupo = new Group();
  const poner = figura(grupo, personaje("mecanizado", 0), ["Personal", "0"]);
  const partes = grupo.children[0] as InstancedMesh;
  const en = (x: number) => PARTES.map(() => new Matrix4().makeTranslation(x, 1, 0));
  const cerca = (centro: number) => ({ ve: ({ x }: Vector3, radio: number) => Math.abs(x - centro) < 10 + radio });
  const sitio = () => partes.visible && partes.instanceMatrix.array[12];
  poner(en(50), cerca(0));
  assert.equal(sitio(), false);
  poner(en(5), cerca(0));
  assert.equal(sitio(), 5);
  poner(en(50), cerca(0));
  assert.equal(sitio(), 50);
  poner(en(60), cerca(0));
  assert.equal(sitio(), 50);
  poner(en(200), cerca(50));
  assert.equal(sitio(), 200);
  poner(en(210), null);
  assert.equal(sitio(), 210);
  poner(null, cerca(0));
  assert.equal(sitio(), false);
});

test("ningún camión cruza una barrera cerrada, ni la rodea, ni pisa la isleta o la garita", () => {
  const { barreras: sitios, pluma_m, isleta, garita } = recinto.cierre;
  let cruces = 0;
  for (const c of jornada.logistica!.camiones)
    for (const f of c.fases.filter((f) => f.ruta && ["acceso", "salida"].includes(f.nombre)))
      for (let t = f.inicio_s; t < f.fin_s; t += 0.5) {
        const p = enPatio(c, recinto.rutas, t)!;
        if (p.y > -60) continue;
        const nombre = f.nombre === "salida" ? "Salida" : "Entrada";
        const cuerpos: [number, number, number, number, number][] = [[p.x, p.y, p.tractora, -1, 5]];
        for (const m of modulos(p, recinto.enganche_m)) if (m.nombre !== "Dolly") cuerpos.push([m.x, m.y, m.rumbo, m.modelo === "Link" ? -8.8 : -12.1, 1.5]);
        for (const [x, y, a, atras, delante] of cuerpos)
          for (let s = atras; s <= delante; s += 0.4)
            for (const v of [-1.275, 1.275]) {
              const [px, py] = [x + s * Math.cos(a) - v * Math.sin(a), y + s * Math.sin(a) + v * Math.cos(a)];
              for (const [x0, y0, x1, y1] of [isleta, garita]) assert.ok(px < x0 || px > x1 || py < y0 || py > y1, `${c.id} pisa en ${px}, ${py}`);
              if (Math.abs(py - sitios[nombre][1]) > 0.3) continue;
              assert.equal(barreras([p], sitios, recinto.enganche_m)[nombre], 1, c.id);
              assert.ok(Math.abs(px - sitios[nombre][0]) < pluma_m, `${c.id} rodea la pluma en ${px}`);
              cruces++;
            }
      }
  assert.ok(cruces > 100);
});

test("ocultar el camión conserva su ubicación y al volver al patio se recupera la pose", () => {
  const grupo = new Group();
  const almacen = logistica(grupo, recinto);
  const c = jornada.logistica!.camiones.find((c) => c.fases.some((f) => f.nombre === "maniobra" && dentro(f.inicio_s)));
  assert.ok(c);
  const fase = c.fases.find((f) => f.nombre === "maniobra")!;
  const t = (fase.inicio_s + fase.fin_s) / 2;
  almacen.actualizar(jornada, [], t);
  const tractora = grupo.children[0].children.find((n) => n.userData.ruta().join("/") === `Logística/Camiones/${c.id}/Tractora/Cuerpo`);
  assert.ok(tractora);
  const inicial = tractora.matrix.clone();
  const { nuevas } = espejo({ Planta: grupo })();
  const partes = nuevas.modelos.filter(({ rutas: [ruta] }) => ruta[2] === "Camiones" && ruta[3] === c.id);
  assert.ok(partes.length > 1 && partes.every((m) => m.visita === c.id));
  almacen.actualizar(jornada, [], t + 1, { ve: () => false });
  assert.equal(tractora.visible, false);
  assert.ok(almacen.donde(["camion", c.id]));
  almacen.actualizar(jornada, [], t + 2, { fachada: true, ojo: new Vector3(), ve: () => true });
  assert.equal(tractora.visible, false);
  const cenital = visibilidad({
    matriz: new Matrix4().makeScale(0.002, 0.002, 0.002).toArray(),
    ojo: [0, 240, 0], alto: 176, orto: true, fachada: true,
  });
  almacen.actualizar(jornada, [], t + 2, cenital);
  assert.equal(tractora.visible, true);
  almacen.actualizar(jornada, [], fase.fin_s - 1, { ve: () => true });
  assert.equal(tractora.visible, true);
  assert.ok(!tractora.matrix.equals(inicial));
});

test("el eje del remolque gira sin desplazar el centro de su variante", () => {
  const grupo = new Group();
  const almacen = logistica(grupo, recinto);
  const c = jornada.logistica!.camiones.find((c) => c.fases.some((f) => f.nombre === "maniobra" && dentro(f.inicio_s)));
  assert.ok(c);
  const fase = c.fases.find((f) => f.nombre === "maniobra")!;
  const centro = [-6.39, 0, 0.512];
  almacen.de(jornada).ejes = { [c.id]: { Semirremolque: { Eje1: centro } } };
  for (const u of [0.2, 0.6, 0.9]) {
    almacen.actualizar(jornada, [], fase.inicio_s + u * (fase.fin_s - fase.inicio_s));
    const punto = (parte: string): Vector3 => {
      const nodo = grupo.children[0].children.find((n) => n.userData.ruta().join("/") === `Logística/Camiones/${c.id}/Semirremolque/${parte}`);
      assert.ok(nodo && nodo.visible);
      return new Vector3(...centro).applyMatrix4(nodo.matrix);
    };
    assert.ok(punto("Eje1").distanceTo(punto("Cuerpo")) < 1e-8);
  }
});

test("los vacíos de vuelta viajan sobre el AGV y los remolques de 26 plazas no giran la carga ni invaden LLENOS", () => {
  const almacenes = logistica(new Group(), recinto);
  const vias = trafico(jornada.modelo, fichas, instalados, json("pasillos.json"), jornada);
  const en = (t: number) => {
    almacenes.actualizar(jornada, vias(jornada.misiones.filter((x) => x.inicio_s <= t && t < x.fin_s), t), t);
    return almacenes.bastidores();
  };
  const vueltas = movimientos.filter((m) => m.medio === "agv" && dentro(m.toma_s) && dentro(m.deja_s));
  assert.ok(vueltas.length > 50);
  for (const m of vueltas) {
    const mid = en((m.toma_s + m.deja_s) / 2).get(m.bastidor);
    assert.ok(mid && mid.z > 0.05, `vacío ${m.bastidor} no se dibuja sobre el AGV ${m.ref}`);
    for (const t of [m.toma_s, m.deja_s]) {
      const a = en(t - 0.01).get(m.bastidor),
        b = en(t + 0.01).get(m.bastidor);
      if (a && b) assert.ok(Math.hypot(a.x - b.x, a.y - b.y) < 0.15, `agv ${m.ref} (${m.origen}->${m.destino}) salta`);
    }
  }
  const camiones26 = new Set(jornada.logistica!.camiones.filter((c) => c.plazas === 26).map((c) => c.id));
  const de26 = movimientos.filter(
    (m) =>
      m.medio === "contrapesada" &&
      dentro(m.toma_s) &&
      dentro(m.deja_s) &&
      [m.origen, m.destino].some((s) => s.startsWith("CAMION/") && camiones26.has(s.split("/")[1])),
  );
  assert.ok(de26.length > 20);
  const saltoGiro = (a: number, b: number) => Math.abs(((((b - a) % 180) + 270) % 180) - 90);
  const { agendas, equipo } = almacenes.de(jornada);
  const porUnidad = new Map(agendas.map((a) => [a.unidad, a.linea]));
  const llenosNorte = Math.max(...Object.entries(recinto.sitios).filter(([k]) => k.startsWith("LLENOS/")).map(([, s]) => s[1])) + 0.6;
  const outSur = Math.min(...Object.entries(recinto.sitios).filter(([k]) => k.startsWith("PEDIDO-") || k.startsWith("RETORNO-")).map(([, s]) => s[1])) - 0.6;
  for (const m of de26.filter((_, i) => i % 5 === 0)) {
    let prev = en(m.toma_s - 0.01).get(m.bastidor);
    for (let t = m.toma_s + 0.01; t <= m.deja_s + 0.01; t += 0.2) {
      const act = en(t).get(m.bastidor);
      assert.ok(prev && act);
      assert.ok(Math.hypot(prev.x - act.x, prev.y - act.y) < 0.9, `${m.origen}->${m.destino} salta posición en ${t}`);
      assert.ok(saltoGiro(prev.giro, act.giro) < 25, `${m.origen}->${m.destino} salta giro en ${t}`);
      if (m.origen.startsWith("VACIOS/") && t > m.toma_s + 2 && t < m.deja_s - 2) {
        const p = equipo.enLinea(porUnidad.get(String(m.unidad))!, t);
        if (p.x > 3.5 && p.x < 21.5) assert.ok(p.y - 1.05 > llenosNorte, `contrapesada invade LLENOS en ${t} (y=${p.y.toFixed(2)})`);
      }
      prev = act;
    }
  }
  const deOut = movimientos.filter(
    (m) =>
      m.medio === "contrapesada" &&
      dentro(m.toma_s) &&
      dentro(m.deja_s) &&
      (m.origen.startsWith("RETORNO-") || m.destino.startsWith("RETORNO-")),
  );
  for (const m of deOut.filter((_, i) => i % 10 === 0)) {
    for (let t = m.toma_s + 2; t < m.deja_s - 2; t += 0.5) {
      const p = equipo.enLinea(porUnidad.get(String(m.unidad))!, t);
      if (p.x > 3.5 && p.x < 20.8 && p.y < 70.0) {
        assert.ok(p.y + 1.05 < outSur, `contrapesada invade PEDIDO en ${t} (y=${p.y.toFixed(2)})`);
      }
    }
  }
});

test("al reparar una máquina con pórtico, el mantenedor y su carro quedan fuera de la zona de la garra", async () => {
  const { apoyo } = await montarNave();
  const plan = apoyo.preparar(jornada, () => []);
  const { puestos } = repartir(jornada.modelo.unidades, json("implantacion.json"));
  let comprobadas = 0;
  for (const persona of plan.lista) {
    for (const r of persona.ratos) {
      if (r.acto !== "repara" || !r.en.clave.startsWith("unidad ")) continue;
      const j = Number(r.en.clave.slice(7));
      const p = puestos[j];
      const f = fichas[p.modelo];
      const portico = f.anexos?.find((a) => a.modelo === "cargador-portico");
      const cajas = (portico as { suelo_mm?: number[][] } | undefined)?.suelo_mm;
      if (!f.puesto?.portico || !cajas) continue;
      comprobadas++;
      const rad = (p.giro_grados * Math.PI) / 180;
      const local = ([x, y]: number[]) => {
        const [dx, dy] = [x - p.x_m * 1000, y - p.y_m * 1000];
        return [dx * Math.cos(rad) + dy * Math.sin(rad), -dx * Math.sin(rad) + dy * Math.cos(rad)];
      };
      const carro = delCuerpo(r.en.sitio, [(r.en.lado ?? 1) * 900, -300, 0]);
      for (const [quien, [lx, ly]] of [["persona", local(r.en.sitio)], ["carro", local(carro)]] as [string, number[]][])
        for (const [x0, y0, x1, y1] of cajas)
          assert.ok(lx < x0 - 150 || lx > x1 + 150 || ly < y0 - 150 || ly > y1 + 150, `${jornada.modelo.unidades[j].maquina} (${p.modelo}) ${quien}: [${lx.toFixed(0)}, ${ly.toFixed(0)}] cerca de [${x0}, ${y0}, ${x1}, ${y1}]`);
    }
  }
  assert.ok(comprobadas > 0);
});

test("cada incidente y bloque preventivo va a la especialidad que decide el motor", async () => {
  const { apoyo } = await montarNave();
  const plan = apoyo.preparar(jornada, () => []);
  assert.ok(jornada.preventivos.length > 0);
  const deEspecialidad: Record<string, string[]> = { mec: ["Mecánico"], elec: ["Eléctrico"], poli: ["Polivalente 1", "Polivalente 2"] };
  const incidentes = [...jornada.porPuesto.values()].flat().flatMap((e) => (e.tipo === "incidentes" && e.tecnico ? [e] : []));
  assert.ok(incidentes.length > 0);
  for (const e of incidentes) {
    const nombres = deEspecialidad[e.tecnico!];
    assert.ok(
      nombres.some((n) => plan.de(n).ratos.some((r) => r.acto === "repara" && r.desde_s <= e.reparacion_s + 1 && r.hasta_s >= e.reparacion_s)),
      `${e.recurso}/${e.unidad} (${e.tecnico}) en ${e.reparacion_s}`,
    );
  }
  for (const p of jornada.preventivos) {
    const nombres = deEspecialidad[p.tecnico];
    assert.ok(
      nombres.some((n) => plan.de(n).ratos.some((r) => r.texto === "Mantenimiento preventivo" && r.desde_s <= p.inicio_s + 1 && r.hasta_s >= p.fin_s - 1)),
      `preventivo (${p.tecnico}) en ${p.inicio_s}`,
    );
  }
});

test("las reposiciones de herramienta y sus verificaciones se distinguen en la ficha y el gesto", () => {
  const intervenciones = [...jornada.porPuesto.values()]
    .flat()
    .filter((e): e is Fase => e.tipo === "fases" && !e.fase && Boolean(e.intervencion));
  assert.ok(intervenciones.length > 0);
  const ejemplo = intervenciones[0];
  const u = jornada.modelo.unidades.find((x) => clave(x) === clave(ejemplo))!;
  const datos = Object.fromEntries(ficha(jornada, u, ejemplo, ejemplo.inicio_s).datos);
  assert.notEqual(datos.Tarea, "Preparación o tarea auxiliar");
  assert.equal(preparacion(1, "recarga", false).b.haz, "Recarga herramientas");
  assert.equal(preparacion(1, "recarga", true).b.haz, "Recarga herramientas y ajusta");
  assert.equal(preparacion(1, "sustitucion", false).b.haz, "Sustituye herramienta");
  assert.equal(preparacion(1, "verificacion", false).b.haz, "Verifica la primera pieza");
});
