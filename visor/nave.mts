import type { Fase, Metros, Mision, Modelo, Ocupacion, Segundos, Unidad } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import type { Fichas } from "./maquinas.mjs";
import type { Red } from "./personal.mjs";
import type { Situacion } from "./poses.mjs";
import type { Planta } from "./proceso.mjs";
import type { Caminos, Vehiculo } from "./vehiculos.mjs";
type Parte = { geometry: T.BufferGeometry; material: T.Material };
type Mallas = T.InstancedMesh[];
type Lote = ReturnType<typeof lote>;
interface Instalada { bloque: string; x_m: Metros; y_m: Metros; giro_grados: number; modelo: string }
export interface Campo { matriz: number[]; ojo: Metros[]; alto: number; orto: boolean; fachada?: boolean }
export interface Planos {
  caminos: Caminos; a_pie: Red; fichas: Fichas; implantacion: Instalada[];
  maquinas: Record<string, T.Object3D>; pilares?: { centros: Record<string, number[]>; seccion_m: number[] };
}
export interface Posicion {
  modelo: string; base: T.Matrix4; centro: T.Vector3; tam: T.Vector3; desde: number[]; operaciones: string[];
  partes: (Lote & { i: number })[]; marca: T.Matrix4; baliza: number[];
  resumen?: { fase?: Fase | null; gesto?: string; huesos: T.Matrix4[] | null };
}
import * as T from "three";
import { esquemas } from "./esquemas.mjs";
import { plantilla as personal } from "./personal.mjs";
import { oficinistas } from "./oficinas.mjs";
import { CAMISA, OFICINA, PARTES, cuerpo, esqueleto } from "./personas.mjs";
import { amarres, anexos, posesDe, puesto, situacion } from "./poses.mjs";
import { ALERTAS, puesto as nombrePuesto } from "./nombres.mjs";
import { clave, exigir } from "./turno.mjs";
import { trafico } from "./vehiculos.mjs";

import { colores, estado } from "./nombres.mjs";
const AVISOS = [...ALERTAS];

const caja = new T.BoxGeometry(),
  tono = new T.Color(),
  matriz = new T.Matrix4();
// Una llamada de dibujo por parte y modelo, también para todo el personal.
function serie(grupo: T.Object3D, partes: Parte[], cantidad: number) {
  return partes.map(({ geometry, material }) => {
    const m = new T.InstancedMesh(geometry, material, cantidad);
    m.frustumCulled = false;
    m.castShadow = m.receiveShadow = false;
    grupo.add(m);
    return m;
  });
}
// Nombre de cada instancia en la escena de Omniverse, de lo general a lo particular.
function nombrar(mallas: Mallas, ruta: (i: number) => string[]) {
  mallas.forEach((m, k) => {
    m.userData.ruta = (i: number) => [...ruta(i), `Malla ${k + 1}`];
  });
}
function desplazar(lotes: Mallas, i: number, base: T.Matrix4) {
  for (const m of lotes) {
    m.setMatrixAt(i, base);
    m.count = i + 1;
    m.instanceMatrix.needsUpdate = true;
  }
}

// De milímetros con Z hacia arriba a metros con Y hacia arriba.
export const METROS = new T.Matrix4().set(
  0.001,
  0,
  0,
  0,
  0,
  0,
  0.001,
  0,
  0,
  -0.001,
  0,
  0,
  0,
  0,
  0,
  1,
);
const QUIETA = new T.Matrix4().toArray();
const NADA = new T.Matrix4().makeScale(0, 0, 0);

// Mallas de un modelo instaladas en todos sus puestos, agrupadas por nodo de Fusion.
function lote(grupo: T.Object3D, escena: T.Object3D, cantidad: number) {
  const raiz = escena.getObjectByName("maquina")!;
  const paso = new T.Matrix4().makeScale(...new T.Vector3().setScalar(raiz.scale.x * 1000).toArray());
  const nodos = new Map<string, Mallas>(),
    duenos: string[][] = [];
  for (const nodo of raiz.children) {
    const mallas = serie(grupo, (nodo instanceof T.Mesh ? [nodo] : nodo.children) as T.Mesh<T.BufferGeometry, T.Material>[], cantidad);
    for (const m of mallas) {
      m.castShadow = !m.material.transparent;
      m.receiveShadow = true;
    }
    nombrar(mallas, (i) => [...duenos[i], nodo.userData.name]);
    nodos.set(nodo.userData.name, mallas);
  }
  return { nodos, paso, caja: new T.Box3().setFromObject(escena), duenos, n: 0 };
}
const enPuesto = (base: T.Matrix4, pose: number[]) =>
  new T.Matrix4().fromArray(pose).premultiply(METROS).premultiply(base);
// `suelo` lleva las cotas en mm del modelo a la planta. Sin él o sin pose, el nodo no se ve.
function colocar(mallas: Mallas, i: number, suelo: T.Matrix4 | null, pose?: number[] | null, paso?: T.Matrix4) {
  if (suelo && pose) matriz.fromArray(pose).premultiply(suelo).multiply(paso!);
  for (const m of mallas) {
    m.setMatrixAt(i, suelo && pose ? matriz : NADA);
    m.instanceMatrix.needsUpdate = true;
  }
}

// Copia translúcida de la carcasa de un modelo, para ver el interior de la máquina elegida.
const VIDRIO = new T.MeshStandardMaterial({ color: 0xcfdde6, roughness: 0.3, transparent: true, opacity: 0.05, depthWrite: false });
function vidriera(grupo: T.Object3D, { nodos }: Lote, id: string, carcasa: string[]) {
  return carcasa.map((nodo) => {
    const mallas = serie(grupo, nodos.get(nodo)!.map(({ geometry }) => ({ geometry, material: VIDRIO })), 1);
    nombrar(mallas, () => ["Carcasas", id, nodo]);
    for (const m of mallas) m.visible = false;
    return { nodo, mallas };
  });
}

// Vehículo de cada subflota y sitio de su carga, en metros respecto al vehículo elevado.
// La carga genérica es ilustrativa. Las horquillas toman la cesta por su lado largo,
// separada del talón lo que sobresale el carro del horno.
const VEHICULOS: Record<string, { modelo: string; carga?: T.Vector3Tuple; sube_mm: number; escala?: number[]; cesta?: T.Matrix4 }> = {
  Al: { modelo: "pudu-mp2000", carga: [-0.265, 0.2, 0], sube_mm: 120 },
  Fe: { modelo: "pudu-mp2000", carga: [-0.265, 0.2, 0], sube_mm: 120 },
  termico: {
    modelo: "maxmover-cb-d-2000",
    sube_mm: 100,
    cesta: new T.Matrix4()
      .makeRotationY(Math.PI / 2)
      .setPosition(-1.838, 0.09, 0),
  },
  CUL01_CELDA: {
    modelo: "pudu-t300",
    carga: [-0.1, 0.333, 0],
    escala: [0.68, 0.35, 0.61],
    sube_mm: 60,
  },
};

// Oscurece el suelo junto a la máquina, donde la luz ambiente no llega.
function contacto(cantidad: number) {
  const n = 64,
    datos = new Uint8Array(n * n * 4);
  for (let i = 0; i < n * n; i++) {
    const [u, v] = [i % n, Math.floor(i / n)].map((k) =>
      Math.min(1, Math.min(k, n - 1 - k) / (n * 0.2)),
    );
    datos[4 * i + 3] = 150 * (u * v) ** 1.5;
  }
  const textura = new T.DataTexture(datos, n, n);
  textura.magFilter = T.LinearFilter;
  textura.needsUpdate = true;
  const plano = new T.PlaneGeometry().rotateX(-Math.PI / 2);
  return new T.InstancedMesh(
    plano,
    new T.MeshBasicMaterial({
      map: textura,
      transparent: true,
      depthWrite: false,
    }),
    cantidad,
  );
}

// Cada unidad del motor ocupa, por orden, una máquina de su bloque en el plano de implantación.
export function repartir(unidades: Unidad[], implantacion: Instalada[]) {
  const puestos = unidades.map((u) => implantacion[u.maquina]);
  exigir(puestos.every(Boolean), "Faltan máquinas en el plano de implantación");
  return { puestos, reserva: implantacion.filter((m) => !puestos.includes(m)) };
}

// Vista de un puesto de frente y algo por encima, a la distancia que encuadra la máquina entera.
export function encuadre({ base, tam, desde }: Posicion) {
  const ancho = Math.hypot(tam.x, tam.y, tam.z) / 2;
  const vuelta = new T.Vector3(...desde)
    .normalize()
    .transformDirection(base)
    .multiplyScalar(ancho * 3.1);
  return { ancho, vuelta };
}

// Cámaras del recinto logístico: ojo y punto al que miran, en metros de nave con la cota al final.
export const RECINTO: Record<string, number[][]> = {
  recepcion: [[19, 85, 5.5], [0, 80.5, 1]],
  expedicion: [[21, 73, 6], [0, 64.5, 1]],
  pasillo: [[37, 90.2, 2.4], [12, 90.4, 2.6]],
  patio: [[-46, 44, 9], [-8, 76, 1]],
  aparcamiento: [[20, -62, 14], [75, -22, -1]],
};
const PISOS = ["baja", "oficina2", "oficina3"];
// Cámara de cada vista. `escala` y `ancho` son la media altura y la media anchura que deben caber.
// Desde `dentro` se ven la cubierta y las fachadas.
export function camara(modo: string, p: Posicion, tapa: boolean, plano: Modelo["plano"]) {
  if (modo in RECINTO) {
    const [ojo, objetivo] = RECINTO[modo].map(([x, y, z]) => [x - plano.largo_m / 2, z, plano.ancho_m / 2 - y]);
    return { orto: false, dentro: true, piso: -1, objetivo, desde: ojo.map((v, k) => v - objetivo[k]) };
  }
  const piso = PISOS.indexOf(modo);
  if (modo === "foco") {
    const { ancho, vuelta } = encuadre(p);
    return { orto: false, piso, escala: 75, ancho, objetivo: p.centro.toArray(), desde: vuelta.toArray() };
  }
  if (modo === "pieza") {
    const estudio = { orto: true, piso, escala: 2.5, ancho: 4.65, objetivo: [0, 0, 0] };
    if (tapa) return { ...estudio, ancho: 4.15, objetivo: [0, 0.3, 0], desde: [-1, 8, 5] };
    if (p.operaciones.some((op) => op.startsWith("OP-"))) {
      // De frente se distinguen los dos extremos. Desde arriba se ve la entrada de la broca.
      const taladro = p.operaciones.includes("OP-60");
      return { ...estudio, ancho: 4.95, desde: taladro ? [0, 6, 8] : [1, 2.8, 10] };
    }
    return { ...estudio, desde: [-2, 5, 8] };
  }
  if (piso >= 0)
    return {
      ...{ orto: true, piso, escala: piso ? 13 : 19, ancho: 22 },
      ...{ objetivo: [72, piso * 3.55, piso ? 36.6 : 44.6], desde: [4, 38, 25] },
    };
  const desde = modo === "plano" ? [0, 240, 0.001] : [30, 230, 127];
  return { orto: true, piso, escala: 75, ancho: 109, objetivo: [0, 0, 0], desde };
}

// En perspectiva, la altura de la ventana se mide a un metro del ojo.
export function visibilidad({ matriz, ojo, alto, orto, fachada }: Campo) {
  const campo = new T.Frustum().setFromProjectionMatrix(new T.Matrix4().fromArray(matriz));
  const origen = new T.Vector3(...ojo);
  const ve = (centro: T.Vector3, radio: number) => campo.intersectsSphere(new T.Sphere(centro, radio));
  return {
    ojo: origen,
    fachada,
    ve,
    detalle: ({ centro, tam }: Pick<Posicion, "centro" | "tam">) =>
      alto * (orto ? 1 : centro.distanceTo(origen)) < 35 && ve(centro, tam.length() / 2 + 2),
  };
}

export function nave<R extends { dataset: { estado?: string }; textContent: string | null }>(
  grupo: T.Object3D,
  modelo: Planta,
  modelos: T.Object3D,
  // El gemelo no pasa los pilares: en Omniverse vienen con el edificio.
  { caminos, a_pie, fichas, implantacion, maquinas: cad, pilares }: Planos,
  crearRotulo: (texto: string) => R,
) {
  const { plano, unidades, dotacion, flota, ruta } = modelo;
  const maquinas = { ...cad };
  for (const [id, dibujar] of Object.entries(esquemas)) maquinas[id] = dibujar();
  const plantilla = (id: string) => modelos.getObjectByName(id)!;
  const pisos = PISOS.map(plantilla);
  const almacen = plantilla("almacen");
  grupo.add(...pisos, almacen);
  for (const p of grupo.children)
    p.traverse((o) => {
      if (o instanceof T.Mesh) {
        o.castShadow = !o.material.transparent;
        o.receiveShadow = true;
      }
    });
  const origen = (x: number, y: number) =>
    new T.Vector3(x - plano.largo_m / 2, 0, plano.ancho_m / 2 - y);
  if (pilares) {
    const centros = Object.values(pilares.centros),
      [a, b] = pilares.seccion_m,
      alto = 10;
    const bosque = new T.InstancedMesh(caja, new T.MeshStandardMaterial({ color: 0x8b979e, roughness: 0.6 }), centros.length);
    centros.forEach(([x, y], i) => bosque.setMatrixAt(i, matriz.makeScale(a, alto, b).setPosition(origen(x, y).setY(alto / 2))));
    bosque.castShadow = bosque.receiveShadow = true;
    grupo.add(bosque);
  }
  const rotulos: { ids: number[]; p: T.Vector3; label: R; ancho: number }[] = [];
  const paleta: Record<string, number> = {
    prod: 0xc9d2d4,
    aisle: 0x718493,
    wip: 0xf9cd7e,
    warehouse: 0xa7bebf,
    quarantine: 0xe7a6a5,
    reserve: 0xe3e6e5,
  };
  const suelo = new T.InstancedMesh(
    caja,
    new T.MeshStandardMaterial(),
    plano.elementos.length * 3,
  );
  suelo.receiveShadow = true;
  suelo.count = 0;
  const { puestos, reserva } = repartir(unidades, implantacion);
  const instaladas = [...puestos, ...reserva];
  const baldosas = new T.InstancedMesh(
    caja,
    new T.MeshStandardMaterial(),
    unidades.length,
  );
  baldosas.receiveShadow = true;
  const balizas = new T.InstancedMesh(
    new T.CylinderGeometry(0.09, 0.09, 0.32, 16),
    new T.MeshBasicMaterial(),
    unidades.length,
  );
  const sombras = contacto(instaladas.length);
  // Solo recibe el puntero: la máquina entera sirve para elegir su puesto.
  const volumenes = new T.InstancedMesh(caja, undefined, unidades.length);
  volumenes.visible = false;
  const marca = new T.Mesh(caja, new T.MeshBasicMaterial({ color: 0x17242b }));
  grupo.add(suelo, baldosas, balizas, sombras, volumenes, marca);
  function losa(x: number, z: number, w: number, h: number, color: number, y = -0.16) {
    suelo.setMatrixAt(
      suelo.count,
      matriz.makeScale(w, 0.3, h).setPosition(x, y, z),
    );
    suelo.setColorAt(suelo.count++, tono.setHex(color));
  }
  for (const b of plano.elementos) {
    const { x_m: x, y_m: y, ancho_m: w, alto_m: h } = b;
    const p = origen(x + w / 2, y + h / 2);
    losa(p.x, p.z, w - 0.04, h - 0.04, paleta[b.categoria] ?? 0xcad3da);
    if (b.categoria === "aisle")
      for (const sign of [-1, 1]) {
        const horizontal = w > h;
        losa(
          p.x + (horizontal ? 0 : sign * (w / 2 - 0.2)),
          p.z + (horizontal ? sign * (h / 2 - 0.2) : 0),
          horizontal ? w : 0.09,
          horizontal ? 0.09 : h,
          0xffcf57,
          -0.15,
        );
      }
    const ids = unidades.flatMap((u, j) => (u.bloque === b.id ? [j] : []));
    if (ids.length || b.categoria === "warehouse" || b.id === "SUP-08-PB") {
      const label = crearRotulo(b.id === "SUP-08-PB" ? "SUP-08 · Oficinas" : b.id);
      rotulos.push({
        ids,
        p: p.clone().setY(b.id === "SUP-08-PB" ? 11 : 4),
        label,
        ancho: w,
      });
    }
  }
  const operaciones = unidades.map((u) =>
    Object.keys(ruta).filter((op) => ruta[op].recurso === u.recurso),
  );
  const usos = new Map<string, number>();
  instaladas.forEach((m, j) => {
    const montados = [amarres, anexos].flatMap((de) =>
      de(fichas[m.modelo], operaciones[j] ?? []).map((a) => a.modelo),
    );
    for (const id of [m.modelo, ...montados])
      usos.set(id, (usos.get(id) ?? 0) + 1);
  });
  const lotes = new Map(
    [...usos].map(([id, n]) => [id, lote(grupo, maquinas[id], n)]),
  );
  const vidrieras = new Map(
    [...lotes].flatMap(([id, l]) => (fichas[id]?.carcasa ? [[id, vidriera(grupo, l, id, fichas[id].carcasa)]] : [])),
  );
  let conVidrio = -1; // puesto con la carcasa translúcida
  const vacio = (id: string) => situacion(modelo, fichas[id], [], 0);
  const nombre = (j: number) => ["Puestos", unidades[j] ? nombrePuesto(unidades[j]) : `Equipo auxiliar ${j + 1}`];
  nombrar([baldosas], (j) => [...nombre(j), "Suelo"]);
  nombrar([balizas], (j) => [...nombre(j), "Baliza"]);
  nombrar([suelo], (i) => ["Suelo", `Losa ${i + 1}`]);
  const posiciones: Posicion[] = instaladas.map((m, j) => {
    const { caja: c } = lotes.get(m.modelo)!;
    const base = new T.Matrix4()
      .makeRotationY((m.giro_grados * Math.PI) / 180)
      .setPosition(origen(m.x_m, m.y_m));
    const tam = c.getSize(new T.Vector3()),
      centro = c.getCenter(new T.Vector3());
    const huella = (margen: number, alto: number, y: number) =>
      new T.Matrix4()
        .makeTranslation(centro.x, y, centro.z)
        .scale(new T.Vector3(tam.x + margen, alto, tam.z + margen))
        .premultiply(base);
    // Un equipo auxiliar no tiene puesto de operario ni ocupa toda su envolvente en el suelo.
    const auxiliar = !fichas[m.modelo].operario_mm;
    sombras.setMatrixAt(j, auxiliar ? NADA : huella(0.9, 1, 0.045));
    const { partes: suyas } = puesto(fichas, m.modelo, operaciones[j] ?? [], vacio(m.modelo));
    const partes = suyas.map(
      ({ modelo: id, base: lugar }, k) => {
        const l = lotes.get(id)!,
          i = l.n++;
        l.duenos[i] = [...nombre(j), k ? "Amarre " + id : "Máquina"];
        for (const mallas of l.nodos.values())
          colocar(mallas, i, enPuesto(base, lugar ?? QUIETA), QUIETA, l.paso);
        return { ...l, i };
      },
    );
    if (j < unidades.length) {
      baldosas.setMatrixAt(j, huella(0.8, 0.045, 0.018));
      volumenes.setMatrixAt(j, huella(0, tam.y, tam.y / 2));
    }
    return {
      modelo: m.modelo,
      // Dirección desde la que se ve trabajar a la persona.
      desde: fichas[m.modelo].desde ?? [-0.45, 0.4, 1],
      operaciones: operaciones[j] ?? [],
      base,
      partes,
      tam,
      centro: centro.clone().applyMatrix4(base),
      marca: huella(1, 0.02, 0.006),
      baliza: [centro.x, tam.y + 0.3, centro.z],
    };
  });
  // Coloca las partes del puesto y devuelve la postura de quien lo atiende.
  function animar(j: number, s: Situacion) {
    const p = posiciones[j];
    const { partes, persona } = puesto(fichas, p.modelo, p.operaciones, s);
    const montados = amarres(fichas[p.modelo], p.operaciones).length;
    partes.forEach(({ base, nodos }, k) => {
      const { nodos: mallas, paso, i } = p.partes[k];
      const suelo = base && enPuesto(p.base, base);
      // La máquina y los esquemas no se mueven enteros. El amarre viaja con la mesa.
      const viaja = k > 0 && k <= montados;
      for (const [nodo, m] of viaja ? mallas : Object.keys(nodos).map((n) => [n, mallas.get(n)!] as const))
        colocar(m, i, suelo, nodo in nodos ? nodos[nodo] : QUIETA, paso);
    });
    if (j === conVidrio) {
      const { nodos: mallas, paso, i } = p.partes[0];
      for (const { nodo, mallas: suyas } of vidrieras.get(p.modelo)!) {
        colocar(suyas, 0, enPuesto(p.base, QUIETA), partes[0].nodos[nodo] ?? QUIETA, paso);
        colocar(mallas.get(nodo)!, i, null);
      }
    }
    return persona;
  }
  function vidriar(j: number) {
    if (j === conVidrio) return;
    for (const k of [conVidrio, j]) {
      if (k < 0) continue;
      const { modelo: id, base, partes: [{ nodos, paso, i }] } = posiciones[k];
      for (const { nodo, mallas } of vidrieras.get(id)!) {
        for (const m of mallas) m.visible = k === j;
        colocar(nodos.get(nodo)!, i, enPuesto(base, QUIETA), QUIETA, paso);
      }
      // Las puertas vuelven a su pose al animar el puesto.
      posiciones[k].resumen = undefined;
    }
    conVidrio = j;
  }
  reserva.forEach((m, k) => animar(unidades.length + k, vacio(m.modelo)));
  marca.matrixAutoUpdate = false;
  const tela = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
  const personas = serie(
    grupo,
    cuerpo().map((geometry) => ({ geometry, material: tela })),
    Object.values(dotacion).reduce((a, b) => a + b),
  );
  // Cada persona ocupa siempre la misma instancia.
  const gente = Object.entries(dotacion).flatMap(([equipo, n]) => Array.from({ length: n }, (_, i) => equipo + "/" + i));
  const plaza = new Map(gente.map((quien, i) => [quien, i]));
  personas.forEach((m, k) => {
    m.castShadow = true;
    nombrar([m], (i) => ["Personal", gente[i], PARTES[k]]);
  });
  function vestir(i: number, huesos: T.Matrix4[] | null) {
    personas.forEach((m, k) => {
      m.setMatrixAt(i, huesos ? huesos[k] : NADA);
      m.instanceMatrix.needsUpdate = true;
    });
  }
  // Cada piso lleva a su gente, así que se oculta con él.
  const oficina = cuerpo(OFICINA).map((geometry) => ({ geometry, material: tela }));
  const porPiso = pisos.map((piso, p) => {
    const suyos = oficinistas(0).filter((x) => x.piso === p);
    const mallas = serie(piso, oficina, suyos.length);
    mallas.forEach((m, k) => nombrar([m], (i) => ["Oficinas", suyos[i].nombre, PARTES[k]]));
    return mallas;
  });
  function sentados(t: Segundos, detalle: boolean) {
    return oficinistas(t, detalle).map(({ postura, lugar, ...x }) => ({
      ...x,
      huesos: esqueleto(postura).map((m) => m.premultiply(matriz.makeTranslation(...lugar as T.Vector3Tuple))),
    }));
  }
  function llenarOficinas(t: Segundos, detalle: boolean) {
    const n = pisos.map(() => 0);
    for (const { piso, huesos, camisa } of sentados(t, detalle)) {
      huesos.forEach((m, k) => {
        desplazar([porPiso[piso][k]], n[piso], m);
        if (CAMISA.has(PARTES[k])) porPiso[piso][k].setColorAt(n[piso], tono.setHex(camisa));
      });
      n[piso]++;
    }
  }
  const enPlano = new T.Matrix4().setPosition(origen(0, 0));
  const plantillas = new WeakMap<Turno, ReturnType<typeof personal>>();
  // Personas sin tarea en el instante t, con la matriz de cada parte. Quien no se dibuja no la lleva.
  function libres(turno: Turno, t: Segundos, zancada: boolean) {
    if (!plantillas.has(turno)) plantillas.set(turno, personal(modelo, fichas, puestos, a_pie, turno, (viajes, s) => transportes(turno, viajes, s)));
    return plantillas.get(turno)!(t, zancada).map(({ nombre, destino, postura }) => ({
      nombre,
      destino,
      huesos: postura && esqueleto(postura).map((m) => m.premultiply(enPlano)),
    }));
  }
  const n = Object.values(flota).reduce((a, b) => a + b);
  const cargas = serie(grupo, plantilla("carga").children as T.Mesh<T.BufferGeometry, T.Material>[], n);
  const parque = Map.groupBy(Object.keys(flota), (f) => VEHICULOS[f].modelo);
  const vehiculos = Object.fromEntries(
    [...parque].map(([id, flotas]) => [
      id,
      lote(
        grupo,
        maquinas[id],
        flotas.reduce((s, f) => s + flota[f], 0),
      ),
    ]),
  );
  // La de la carretilla y las que esperan en el carro de cada horno.
  const cestas = lote(grupo, maquinas["cesta-revenido"], flota.termico + unidades.filter((u) => u.recurso === "horno_revenido_OP80").length);
  const rodantes = [...Object.values(vehiculos), cestas];
  for (const [id, l] of [...Object.entries(vehiculos), ["cesta-revenido", cestas] as const])
    Object.assign(l.duenos, Array.from({ length: n }, (_, i) => ["Vehículos", `${id} ${i + 1}`]));
  nombrar(cargas, (i) => ["Vehículos", `Carga ${i + 1}`]);
  function rodar(l: Lote, donde: T.Matrix4, nodos: Record<string, number[] | null> = {}) {
    const suelo = enPuesto(donde, QUIETA);
    for (const [nodo, mallas] of l.nodos) {
      colocar(mallas, l.n, suelo, nodos[nodo] ?? QUIETA, l.paso);
      for (const m of mallas) m.count = l.n + 1;
    }
    l.n++;
  }
  // Las alertas se reconocen en la planta por una baliza más grande, no solo por el color.
  function baliza(p: Posicion, k: string) {
    const alerta = ALERTAS.has(k) ? 3 : 1,
      [x, y, z] = p.baliza;
    return new T.Matrix4()
      .makeScale(alerta, alerta, alerta)
      .setPosition(x, y + alerta * 0.16, z)
      .premultiply(p.base);
  }
  // Vehículo en su sitio con las horquillas a `mm` del suelo, y lo que lleva encima.
  function rodado({ flota: tipo, xy, giro, alza, mm, cargado }: Vehiculo) {
    const { modelo: vehiculo, carga, escala, cesta, sube_mm } = VEHICULOS[tipo];
    const sube = mm ?? alza! * sube_mm;
    const base = new T.Matrix4().makeRotationY((giro * Math.PI) / 180).setPosition(origen(xy[0], xy[1]));
    const lugar = cesta?.clone() ?? new T.Matrix4().makeTranslation(...carga!);
    if (escala) lugar.scale(new T.Vector3(...escala));
    lugar.premultiply(matriz.makeTranslation(0, (sube - sube_mm) / 1000, 0)).premultiply(base);
    return {
      modelo: vehiculo,
      base,
      nodos: posesDe(fichas[vehiculo], { elevacion: sube / sube_mm }),
      cesta: cargado && cesta ? lugar : null,
      carga: cargado && carga ? lugar : null,
    };
  }
  const agendas = new WeakMap<Turno, ReturnType<typeof trafico>>();
  /** Vehículos en el instante t. La carretilla del horno sigue su propia agenda y se ve todo el turno. */
  function transportes(turno: Turno, viajes: Mision[], t: Segundos) {
    if (!agendas.has(turno)) agendas.set(turno, trafico(modelo, fichas, puestos, caminos, turno));
    return agendas.get(turno)!(viajes, t);
  }
  return {
    suelo,
    baldosas,
    baliza,
    transportes,
    libres,
    sentados,
    rotulos,
    volumenes,
    posiciones,
    pisos,
    conCarcasa: (j: number) => vidrieras.has(posiciones[j].modelo),
    actualizar(turno: Turno, ocupadas: Map<string, Ocupacion>, viajes: Mision[], t: Segundos, seleccion: number, zancada: boolean, campo: ReturnType<typeof visibilidad> | undefined | null, vidrio: boolean) {
      let presentes = 0,
        c = 0,
        gesto = "";
      for (const m of cargas) m.count = 0;
      const vistos = new Set();
      const elegida = posiciones[seleccion];
      vidriar(vidrio && vidrieras.has(elegida.modelo) && (!campo || campo.detalle(elegida)) ? seleccion : -1);
      for (const l of rodantes) {
        l.n = 0;
        for (const mallas of l.nodos.values())
          for (const m of mallas) m.count = 0;
      }
      unidades.forEach((u, j) => {
        const e = ocupadas.get(clave(u)),
          p = posiciones[j];
        // En vista general basta una postura por fase manual y la máquina en reposo.
        const detalle = !campo || campo.detalle(p);
        const fase = e?.tipo === "fases" && e.persona != null ? e : null;
        if (detalle || p.resumen?.fase !== fase) {
          const s = detalle || fase
            ? situacion(modelo, fichas[p.modelo], turno.porPuesto.get(clave(u)) ?? [], detalle ? t : e!.inicio_s, e)
            : vacio(p.modelo);
          const persona = animar(j, s);
          p.resumen = {
            fase: detalle ? undefined : fase,
            gesto: s.gesto?.b.haz,
            huesos: persona && esqueleto(persona).map((m) => m.premultiply(p.base)),
          };
        }
        const { huesos } = p.resumen!;
        tono.setHex(colores[estado(e)]);
        baldosas.setColorAt(j, tono);
        balizas.setColorAt(j, tono);
        balizas.setMatrixAt(j, baliza(p, estado(e)));
        if (huesos) {
          const i = plaza.get(u.grupo + "/" + e!.persona)!;
          vestir(i, huesos);
          vistos.add(i);
          presentes++;
        }
        if (j === seleccion) {
          if (huesos) gesto = p.resumen!.gesto ?? "";
          marca.matrix.copy(p.marca);
          marca.matrixWorldNeedsUpdate = true;
        }
      });
      llenarOficinas(t, zancada);
      const sueltas = libres(turno, t, zancada);
      for (const { nombre: quien, huesos } of sueltas) {
        vestir(plaza.get(quien)!, huesos);
        vistos.add(plaza.get(quien)!);
      }
      for (const i of plaza.values()) if (!vistos.has(i)) vestir(i, null);
      if (sueltas.some((x) => x.destino === seleccion)) gesto ||= "En camino";
      for (const { ids, label } of rotulos) {
        const peor = AVISOS.find((k) =>
          ids.some((j) => estado(ocupadas.get(clave(unidades[j]))) === k),
        );
        if (label.dataset.estado === peor) continue;
        if (peor) label.dataset.estado = peor;
        else delete label.dataset.estado;
      }
      balizas.instanceMatrix.needsUpdate = true;
      balizas.instanceColor!.needsUpdate = true;
      baldosas.instanceColor!.needsUpdate = true;
      const enMarcha = transportes(turno, viajes, t);
      almacen.visible = !turno.logistica;
      for (const v of enMarcha) {
        const { modelo: vehiculo, base, nodos, cesta, carga } = rodado(v);
        if (!v.apoyada) rodar(vehiculos[vehiculo], base, nodos);
        if (cesta) rodar(cestas, cesta);
        // El bastidor de esa misión lo dibuja la logística.
        if (carga && !turno.identificadas.has(v.viaje!.id)) desplazar(cargas, c++, carga);
      }
      return { presentes, gesto, enMarcha };
    },
  };
}
