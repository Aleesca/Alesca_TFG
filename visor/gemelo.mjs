// Mueve la planta sin dibujarla. La aplicación de Omniverse le pide instantes por la entrada estándar, una orden JSON
// por línea, y recibe en cada respuesta la longitud de la cabecera, la cabecera JSON y los datos binarios que cita.
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { once } from "node:events";
import { gunzipSync } from "node:zlib";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { espejo } from "./espejo.mjs";
import { logistica } from "./logistica3d.mjs";
import {
  AVISO,
  PISOS,
  SIN_ZANCADA,
  VISTAS,
  VISTAS_RECINTO,
  apertura,
  avance,
  balance,
  esTapa,
  ficha,
  hora,
  leyenda,
  nota,
  situar,
  suceso,
  velocidades,
  verPieza,
  verPlanta,
} from "./informe.mjs";
import { averias, tramos } from "./linea.mjs";
import { camara, colores, nave } from "./nave.mjs";
import { ALERTAS, ESTADOS, LINEAS, lineas, modelo as nombreModelo, puesto } from "./nombres.mjs";
import { celdaPieza } from "./pieza.mjs";
import { recorrido } from "./recorrido.mjs";
import { celdaTapa } from "./tapa.mjs";
import { clave, exigir, leer } from "./turno.mjs";

const RECURSOS = new URL("../build/u45/recursos/", import.meta.url);
const bytes = (nombre) => readFileSync(new URL(nombre, RECURSOS));
const json = (nombre) => JSON.parse(bytes(nombre));
async function glb(datos) {
  return (await new GLTFLoader().parseAsync(new Uint8Array(datos).buffer, "")).scene;
}

async function planta(modelo) {
  // «nave» crea los rótulos como elementos del documento. Aquí solo interesan su texto y su estado.
  globalThis.document = { createElement: () => ({ dataset: {} }) };
  const fichas = json("maquinas.json");
  const maquinas = Object.fromEntries(
    await Promise.all(
      Object.keys(fichas).map(async (id) => [id, await glb(gunzipSync(bytes("maquinas/" + id + ".glb.gz")))]),
    ),
  );
  const raices = { Planta: new T.Group(), Tapa: await glb(bytes("tapa.glb")), Pieza: new T.Group() };
  const mapa = nave(
    raices.Planta,
    modelo,
    await glb(gunzipSync(bytes("nave.glb.gz"))),
    {
      caminos: json("pasillos.json"),
      a_pie: json("a_pie.json"),
      fichas,
      implantacion: json("implantacion.json"),
      maquinas,
    },
    { append() {} },
  );
  const junta = bytes("junta.bin");
  const tapa = celdaTapa(raices.Tapa, modelo, fichas, new Float32Array(new Uint8Array(junta).buffer));
  const pieza = celdaPieza(raices.Pieza, new Uint8Array(gunzipSync(bytes("piezas.bin.gz"))));
  const almacenes = logistica(raices.Planta, json("logistica.json"));
  const huecos = [];
  const mostrar = (nombre) => {
    for (const [k, r] of Object.entries(raices)) r.visible = k === nombre;
  };
  return {
    mapa,
    cambios: espejo(raices),
    // Contenido nuevo de los huecos de almacén y las calles de suelo desde el cuadro anterior.
    huecos: () => huecos.splice(0),
    graficos: {
      planta(suyo, ocupadas, viajes, t, ...resto) {
        mostrar("Planta");
        const lectura = mapa.actualizar(suyo, ocupadas, viajes, t, ...resto);
        huecos.push(...almacenes.actualizar(suyo, lectura.enMarcha, t));
        return lectura;
      },
      tapa(...args) {
        mostrar("Tapa");
        return tapa.actualizar(...args);
      },
      pieza(...args) {
        mostrar("Pieza");
        return pieza.actualizar(...args);
      },
      vacio: () => mostrar(null),
    },
  };
}

let turno, escena;
const ordenes = {
  async turno({ archivo }) {
    const nuevo = await leer(readFileSync(archivo ?? new URL("turno.jsonl.gz", RECURSOS)));
    if (turno)
      exigir(JSON.stringify(turno.modelo) === JSON.stringify(nuevo.modelo), "Ese turno es de otro modelo de planta");
    turno = nuevo;
    escena ??= await planta(turno.modelo);
    const { unidades } = turno.modelo;
    const { inicio_s, fin_s } = turno.config;
    return {
      ejecucion: turno.meta.runId,
      inicio_s,
      fin_s,
      ...apertura(turno),
      jornada: Boolean(turno.logistica),
      colores,
      estados: ESTADOS,
      alertas: [...ALERTAS],
      familias: LINEAS,
      vistas: turno.logistica ? { ...VISTAS, ...VISTAS_RECINTO } : VISTAS,
      pisos: PISOS,
      sin_zancada: SIN_ZANCADA,
      aviso: AVISO,
      puestos: unidades.map((u, j) => ({
        nombre: puesto(u),
        bloque: u.bloque,
        equipo: nombreModelo(escena.mapa.posiciones[j].modelo),
        centro_tapa: u.recurso === "centro_tapa" ? u.unidad : null,
      })),
      lineas: [...lineas(turno.modelo)],
      averias: averias(turno),
      rotulos: escena.mapa.rotulos.map(({ ids, p, label, ancho }) => ({ ids, p: p.toArray(), texto: label.textContent, ancho })),
    };
  },
  vista({ modo, seleccion }) {
    const u = turno.modelo.unidades[seleccion];
    const { posiciones, pisos } = escena.mapa;
    const c = camara(modo, posiciones[seleccion], esTapa(modo, u), turno.modelo.plano);
    pisos.forEach((g, i) => (g.visible = c.piso < 0 || i <= c.piso));
    return {
      camara: c,
      leyenda: leyenda(modo, u),
      nota: nota(modo, u),
      velocidades: velocidades(modo),
      pista: tramos(turno, u),
    };
  },
  // `conocido` es el último evento cuyos datos ya tiene la interfaz.
  cuadro({ t, modo, seleccion, zancada, conocido }) {
    const { modelo } = turno;
    const u = modelo.unidades[seleccion];
    const situacion = situar(turno, t);
    const e = situacion.ocupadas.get(clave(u));
    const evento = suceso(turno, u, e, t);
    const lectura =
      modo === "pieza"
        ? verPieza(escena.graficos, turno, u, t)
        : verPlanta(escena.graficos, turno, situacion, t, modo, seleccion, zancada);
    const { nuevas, ids, matrices, ocultas, ...resto } = escena.cambios();
    return {
      t,
      hora: hora(t),
      lectura,
      estados: situacion.estados,
      produccion: turno.indicadores(t),
      ...avance(e, t),
      evento,
      ficha: evento === conocido ? null : ficha(turno, u, e, t),
      ...resto,
      huecos: escena.huecos(),
      nuevas,
      ids,
      matrices,
      ocultas,
    };
  },
  recorrido({ t }) {
    const { inicio_s, fin_s } = turno.config;
    return recorrido(turno.modelo.plano)((t - inicio_s) / (fin_s - inicio_s));
  },
  balance: () => ({ csv: balance(turno) }),
};

// Los vectores viajan detrás de la cabecera, que guarda su tipo, su posición y su longitud.
async function responder(datos) {
  const trozos = [];
  let byte = 0;
  const cabecera = Buffer.from(
    JSON.stringify(datos, (_, v) => {
      if (!ArrayBuffer.isView(v)) return v;
      const cita = { $: v instanceof Uint32Array ? "<u4" : "<f4", byte, n: v.length };
      trozos.push(Buffer.from(v.buffer, v.byteOffset, v.byteLength));
      byte += v.byteLength;
      return cita;
    }),
  );
  const largos = Buffer.alloc(8);
  largos.writeUInt32LE(cabecera.length, 0);
  largos.writeUInt32LE(byte, 4);
  if (!process.stdout.write(Buffer.concat([largos, cabecera, ...trozos]))) await once(process.stdout, "drain");
}

for await (const linea of createInterface({ input: process.stdin })) {
  const { orden, ...datos } = JSON.parse(linea);
  let respuesta;
  try {
    respuesta = await ordenes[orden](datos);
  } catch (e) {
    respuesta = { error: orden === "turno" && (e instanceof TypeError || e instanceof SyntaxError) ? "El archivo no contiene un turno" : e.message };
  }
  await responder(respuesta);
}
