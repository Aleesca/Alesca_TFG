// Escribe un tramo del turno en USD con los mismos GLB y poses que la aplicación. Cada código de tiempo es
// un fotograma del vídeo. Dentro de una máquina las cotas siguen en mm con Z hacia arriba, como en Fusion.
import {
  createWriteStream,
  mkdirSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import { once } from "node:events";
import { dirname } from "node:path";
import { pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";
import { parseArgs } from "node:util";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { esquemas } from "./esquemas.mjs";
import { METROS, colores, encuadre, estado, nave } from "./nave.mjs";
import { ESTADOS, modelo as nombreModelo, puesto as nombrePuesto } from "./nombres.mjs";
import { CAMISAS } from "./oficinas.mjs";
import { CAMISA, OFICINA, PARTES, cuerpo, esqueleto } from "./personas.mjs";
import { puesto, situacion } from "./poses.mjs";
import { clave, exigir, leer } from "./turno.mjs";

const UI = new URL("../build/u45/app/ui/", import.meta.url);
const FPS = 30;
// Vuelo del vídeo: fracción del turno, ojo y punto de mira en metros del plano (x, y, altura).
const RECORRIDO = [
  [0, [96, -95, 95], [96, 58, 0]],
  [0.12, [96, -60, 70], [96, 58, 0]],
  [0.24, [92, 0, 22], [106, 30, 0]],
  [0.36, [138, -8, 26], [128, 30, 0]],
  [0.48, [165, 46, 26], [140, 66, 0]],
  [0.6, [140, 70, 20], [110, 92, 0]],
  [0.72, [100, 76, 16], [75, 102, 0]],
  [0.84, [40, 60, 30], [70, 95, 0]],
  [1, [-10, -50, 85], [96, 60, 0]],
];

const NOTA =
  "Carreras sin fuente, gestos y circulación ilustrativos. No acredita holguras ni colisiones. Solo el Haas ST-30L parte de CAD del fabricante.";

const json = (nombre) => JSON.parse(readFileSync(new URL(nombre, UI)));
async function glb(nombre) {
  const bytes = new Uint8Array(gunzipSync(readFileSync(new URL(nombre, UI))));
  return (await new GLTFLoader().parseAsync(bytes.buffer, "")).scene;
}
const id = (texto) =>
  "_" +
  texto
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/[^A-Za-z0-9]+/g, "_");
const n = (v) => String(Math.round(v * 1e6) / 1e6 || 0);
const tupla = (v) => "(" + Array.from(v, n).join(",") + ")";
const lista = (v, ancho) =>
  "[" +
  Array.from({ length: v.length / ancho }, (_, i) =>
    ancho === 1 ? n(v[i]) : tupla(v.slice(ancho * i, ancho * (i + 1))),
  ).join(",") +
  "]";
const matriz = (m) =>
  "(" + [0, 4, 8, 12].map((i) => tupla(m.slice(i, i + 4))).join(",") + ")";

// Valores de un atributo en el tiempo. Solo guarda los que no salen de interpolar sus vecinos.
class Canal {
  claves = [];
  anotar(c, v) {
    const [a, b] = this.claves.slice(-2);
    const sobra =
      b &&
      (typeof v === "string"
        ? a[1] === b[1] && b[1] === v
        : v.every(
            (x, i) =>
              Math.abs(
                a[1][i] +
                  ((x - a[1][i]) * (b[0] - a[0])) / (c - a[0]) -
                  b[1][i],
              ) < 1e-6,
          ));
    if (sobra) this.claves.pop();
    this.claves.push([c, v]);
  }
  texto(nombre, formato) {
    const [primera, ...resto] = this.claves.map(([c, v]) => [c, formato(v)]);
    return resto.every(([, v]) => v === primera[1])
      ? `${nombre} = ${primera[1]}\n`
      : `${nombre}.timeSamples = {${[primera, ...resto].map(([c, v]) => c + ":" + v).join(",")}}\n`;
  }
}
// Un nodo con su matriz y su visibilidad. Sin pose está oculto y conserva la última posición.
class Nodo {
  pose = new Canal();
  vista = new Canal();
  hijos = new Map();
  constructor(texto = "") {
    this.contenido = texto;
  }
  hijo(nombre, texto) {
    if (!this.hijos.has(nombre)) this.hijos.set(nombre, new Nodo(texto));
    return this.hijos.get(nombre);
  }
  anotar(c, m) {
    const v = m?.elements ? [...m.elements] : m;
    if (v) this.pose.anotar(c, v);
    this.vista.anotar(c, v ? "inherited" : "invisible");
  }
  *escribir(nombre) {
    const usd = id(nombre);
    const referencia = this.contenido.startsWith("<");
    const meta = referencia
      ? `instanceable = true\nprepend references = ${this.contenido}\n`
      : "";
    yield `def Xform "${usd}" (${meta}displayName = ${JSON.stringify(nombre)}) {\n`;
    if (!referencia) yield this.contenido;
    if (this.pose.claves.length)
      yield (
        this.pose.texto("matrix4d xformOp:transform", matriz) +
        'uniform token[] xformOpOrder = ["xformOp:transform"]\n'
      );
    if (this.vista.claves.length)
      yield this.vista.texto("token visibility", (v) => `"${v}"`);
    for (const [k, h] of this.hijos) yield* h.escribir(k);
    yield "}\n";
  }
}

const enlace = (material) =>
  `rel material:binding = </U45/Materiales/${material}>\n`;
function malla(nombre, geometria, escala, material, tono) {
  const { position, normal, color } = geometria.attributes;
  const cuenta = position.count;
  const leerlos = (a, k) => {
    const v = new Float64Array(k * cuenta);
    for (let i = 0; i < cuenta; i++)
      for (let j = 0; j < k; j++) v[k * i + j] = a.getComponent(i, j);
    return v;
  };
  const indices = geometria.index.array;
  const opacidad =
    color?.itemSize === 4
      ? `float[] primvars:displayOpacity = ${lista(
          leerlos(color, 4).filter((_, i) => i % 4 === 3),
          1,
        )} (interpolation = "vertex")\n`
      : "";
  return (
    `def Mesh "${nombre}" (prepend apiSchemas = ["MaterialBindingAPI"]) {\n` +
    'uniform token subdivisionScheme = "none"\nuniform bool doubleSided = 1\n' +
    `int[] faceVertexCounts = [${Array(indices.length / 3)
      .fill(3)
      .join(",")}]\n` +
    `int[] faceVertexIndices = [${Array.from(indices).join(",")}]\n` +
    `point3f[] points = ${lista(
      leerlos(position, 3).map((v) => v * escala),
      3,
    )}\n` +
    `normal3f[] normals = ${lista(leerlos(normal, 3), 3)} (interpolation = "vertex")\n` +
    `color3f[] primvars:displayColor = ${
      tono
        ? `[${tupla(tono.toArray())}] (interpolation = "constant")`
        : `${lista(leerlos(color, 3), 3)} (interpolation = "vertex")`
    }\n` +
    opacidad +
    enlace(material) +
    "}\n"
  );
}
const mallas = (objetos, escala = 1) =>
  objetos
    .map((o, i) =>
      malla(
        "malla" + i,
        o.geometry,
        escala,
        o.material.transparent ? "cristal" : "opaco",
      ),
    )
    .join("");

function material(nombre, entradas, lector = "") {
  return `def Material "${nombre}" {
token outputs:surface.connect = </U45/Materiales/${nombre}/Sombreado.outputs:surface>
def Shader "Sombreado" {
uniform token info:id = "UsdPreviewSurface"
${entradas.replaceAll("@", `/U45/Materiales/${nombre}/`)}
token outputs:surface
}
${lector}}
`;
}
const lector = (nombre, primvar, tipo) => `def Shader "${nombre}" {
uniform token info:id = "UsdPrimvarReader_${tipo}"
string inputs:varname = "${primvar}"
${tipo === "float" ? "float" : "float3"} outputs:result
}
`;
const COLOR = "color3f inputs:diffuseColor.connect = <@Color.outputs:result>\n";
const MATERIALES =
  material(
    "opaco",
    COLOR + "float inputs:roughness = 0.55\nfloat inputs:metallic = 0.1",
    lector("Color", "displayColor", "float3"),
  ) +
  material(
    "cristal",
    COLOR +
      "float inputs:opacity.connect = <@Opacidad.outputs:result>\nfloat inputs:roughness = 0.2",
    lector("Color", "displayColor", "float3") +
      lector("Opacidad", "displayOpacity", "float"),
  ) +
  Object.entries(colores)
    .map(([k, tono]) => {
      const rgb = tupla(new T.Color(tono).toArray());
      return material(
        "estado_" + k,
        `color3f inputs:diffuseColor = ${rgb}\ncolor3f inputs:emissiveColor = ${rgb}\nfloat inputs:roughness = 0.6`,
      );
    })
    .join("");

// Mismo campo de visión vertical que la vista «Puesto» de la aplicación.
const LENTE = `float horizontalAperture = 36
float verticalAperture = 20.25
float focalLength = ${n(10.125 / Math.tan((17.5 * Math.PI) / 180))}
float2 clippingRange = (0.1, 1000)
`;
const mirar = (ojo, objetivo) =>
  new T.Matrix4()
    .lookAt(ojo, objetivo, new T.Vector3(0, 1, 0))
    .setPosition(ojo);
const camara = (nombre, pose, lente = LENTE) =>
  `def Camera "${nombre}" {\n${lente}${pose.texto("matrix4d xformOp:transform", matriz)}uniform token[] xformOpOrder = ["xformOp:transform"]\n}\n`;

// Rótulos del vídeo para ffmpeg. La hora sale de la marca de cada fotograma, en segundos del turno.
function rotular(carpeta, desde) {
  const letra = "fontfile='C\\:/Windows/Fonts/segoeui.ttf':fontcolor=0x17242b";
  const texto = (archivo, contenido, resto) => {
    writeFileSync(new URL(archivo, carpeta), contenido);
    return `drawtext=${letra}:textfile=${archivo}:${resto}`;
  };
  const filtros = [
    "drawbox=x=0:y=ih-84:w=iw:h=84:color=white@0.85:t=fill",
    texto(
      "hora.txt",
      `%{pts:gmtime:${desde}:%H\\:%M}`,
      "x=40:y=h-68:fontsize=44",
    ),
    texto("nota.txt", NOTA, "expansion=none:x=200:y=h-34:fontsize=20"),
  ];
  Object.entries(ESTADOS).forEach(([k, nombre], i) => {
    const x = 200 + 240 * i,
      tono = colores[k].toString(16).padStart(6, "0");
    filtros.push(
      `drawbox=x=${x}:y=ih-66:w=20:h=20:color=0x${tono}:t=fill`,
      texto(`${k}.txt`, nombre, `x=${x + 28}:y=h-69:fontsize=22`),
    );
  });
  filtros.push(`setpts=N/${FPS}/TB`, "format=yuv420p");
  writeFileSync(new URL("rotulos.txt", carpeta), filtros.join(",\n"));
}

async function exportar({ salida, desde, hasta, velocidad, solo }) {
  const turno = await leer(readFileSync(new URL("turno.jsonl.gz", UI)));
  const { modelo, config } = turno;
  const { unidades, plano } = modelo;
  desde ??= config.inicio_s;
  hasta ??= config.fin_s;
  exigir(
    config.inicio_s <= desde && desde < hasta && hasta <= config.fin_s,
    "Tramo fuera del turno",
  );
  const fichas = json("maquinas.json");
  const maquinas = Object.fromEntries(
    await Promise.all(
      Object.keys(fichas).map(async (k) => [
        k,
        await glb("maquinas/" + k + ".glb.gz"),
      ]),
    ),
  );
  const modelos = await glb("nave.glb.gz");
  const plantilla = (k) => modelos.getObjectByName(k).children;
  const fijas = ["baja", "oficina2", "oficina3", "almacen"].map((k) => [
    k,
    mallas(plantilla(k)),
  ]);
  const formas = [
    ["carga", mallas(plantilla("carga"))],
    ...cuerpo().map((g, i) => ["operario_" + PARTES[i], malla("malla", g, 1, "opaco")]),
    ...CAMISAS.flatMap((camisa, k) =>
      cuerpo(OFICINA).map((g, i) => {
        // La aplicación tiñe la camisa al dibujar. Aquí el color va en la propia malla.
        const { r, g: verde, b } = new T.Color(CAMISA.has(PARTES[i]) ? camisa : 0xffffff);
        g.attributes.color.applyMatrix4(new T.Matrix4().makeScale(r, verde, b));
        return [`oficina_${k}_${PARTES[i]}`, malla("malla", g, 1, "opaco")];
      }),
    ),
  ];
  // «nave» solo usa el documento para los rótulos, que no se exportan.
  globalThis.document = { createElement: () => ({}) };
  const mapa = nave(
    new T.Group(),
    modelo,
    modelos,
    {
      caminos: json("pasillos.json"),
      a_pie: json("a_pie.json"),
      fichas,
      implantacion: json("implantacion.json"),
      maquinas,
    },
    { append() {} },
  );

  for (const [k, dibujar] of Object.entries(esquemas)) maquinas[k] = dibujar();
  const geometria = new Map();
  for (const [k, escena] of Object.entries(maquinas)) {
    const raiz = escena.getObjectByName("maquina");
    geometria.set(
      k,
      new Map(
        raiz.children.map((o) => [
          o.userData.name,
          mallas(o.isMesh ? [o] : o.children, raiz.scale.x * 1000),
        ]),
      ),
    );
  }
  const forma = (k) => `</U45/Formas/${k}>`;
  function montar(padre, nombre, k) {
    const nodo = padre.hijo(nombre);
    for (const parte of geometria.get(k).keys())
      nodo.hijo(parte, `</U45/Formas/${id(k)}/${id(parte)}>`);
    return nodo;
  }
  const mover = (c, nodo, pose, nodos) => {
    nodo.anotar(c, pose);
    for (const [k, m] of Object.entries(nodos)) nodo.hijos.get(k).anotar(c, m);
  };

  const puestos = new Nodo(),
    vehiculos = new Nodo(),
    personal = new Nodo();
  const elegidos = mapa.posiciones.flatMap((p, j) =>
    solo === undefined || solo === j ? [j] : [],
  );
  const fijo = new Canal();
  const montados = new Map(
    elegidos.map((j) => {
      const p = mapa.posiciones[j],
        u = unidades[j];
      const { ancho, vuelta } = encuadre(p);
      const pose = new Canal();
      pose.anotar(0, mirar(p.centro.clone().add(vuelta), p.centro).elements);
      const nodo = puestos.hijo(
        u ? nombrePuesto(u) : `Equipo auxiliar ${j + 1}`,
        `custom string u45:equipo = ${JSON.stringify(nombreModelo(p.modelo))}\n` +
          camara("Camara", pose),
      );
      const partes = puesto(
        fichas,
        p.modelo,
        p.operaciones,
        situacion(modelo, fichas[p.modelo], [], 0),
      ).partes.map(({ modelo: k }, i) =>
        montar(nodo, i ? "Amarre " + k : "Máquina", k),
      );
      return [j, { p, u, nodo, partes, ancho }];
    }),
  );
  const activos = new Map();
  const paso = velocidad / FPS,
    fin = Math.floor((hasta - desde) / paso + 1e-9);
  for (let c = 0; c <= fin; c++) {
    const t = desde + c * paso;
    const ocupadas = new Map(),
      viajes = new Map();
    for (const e of turno.activos(t))
      if (e.tipo === "misiones") {
        const v = solo === undefined && mapa.transporte(e, t);
        if (v) viajes.set(e, v);
      } else if (e.tipo !== "colas" && e.recurso) ocupadas.set(clave(e), e);
    for (const { p, u, nodo, partes } of montados.values()) {
      if (!u && c) continue;
      const e = u && ocupadas.get(clave(u));
      const s = situacion(
        modelo,
        fichas[p.modelo],
        (u && turno.porPuesto.get(clave(u))) ?? [],
        t,
        e,
      );
      const base = p.base.clone().multiply(METROS);
      const { partes: poses, persona } = puesto(fichas, p.modelo, p.operaciones, s);
      poses.forEach((x, i) =>
        mover(
          c,
          partes[i],
          x.base && base.clone().multiply(new T.Matrix4().fromArray(x.base)),
          x.nodos,
        ),
      );
      if (!u) continue;
      const k = estado(e);
      for (const otro of Object.keys(colores))
        nodo
          .hijo("Estado " + otro, forma("estado_" + otro))
          .anotar(c, otro === k ? mapa.baliza(p, otro) : null);
      const operario = nodo.hijo("Operario");
      const huesos = persona && esqueleto(persona);
      PARTES.forEach((parte, i) =>
        operario
          .hijo(parte, forma("operario_" + parte))
          .anotar(c, huesos ? huesos[i].premultiply(p.base) : null),
      );
    }
    if (solo === undefined)
      for (const { nombre, huesos, camisa } of [...mapa.libres(turno.porPuesto, t, true), ...mapa.sentados(t, true)]) {
        const nodo = personal.hijo(nombre);
        nodo.usado = c;
        const ropa = camisa === undefined ? "operario_" : `oficina_${CAMISAS.indexOf(camisa)}_`;
        PARTES.forEach((parte, i) => nodo.hijo(parte, forma(ropa + parte)).anotar(c, huesos?.[i] ?? null));
      }
    for (const nodo of personal.hijos.values()) nodo.vista.anotar(c, nodo.usado === c ? "inherited" : "invisible");
    // Cada misión conserva su vehículo mientras dura. El número es solo de la escena.
    for (const e of activos.keys()) if (!viajes.has(e)) activos.delete(e);
    for (const e of viajes.keys())
      if (!activos.has(e)) {
        const usados = new Set(activos.values());
        let i = 1;
        while (usados.has(e.flota + " " + i)) i++;
        activos.set(e, e.flota + " " + i);
      }
    for (const [e, v] of viajes) {
      const nodo = vehiculos.hijo("Vehículo " + activos.get(e));
      if (!nodo.hijos.size) {
        montar(nodo, "Equipo", v.modelo);
        if (e.flota === "termico") montar(nodo, "Cesta", "cesta-revenido");
        else nodo.hijo("Carga", forma("carga"));
      }
      nodo.usado = c;
      mover(
        c,
        nodo.hijos.get("Equipo"),
        v.base.clone().multiply(METROS),
        v.nodos,
      );
      nodo.hijos.get("Carga")?.anotar(c, v.carga);
      nodo.hijos.get("Cesta")?.anotar(c, v.cesta?.clone().multiply(METROS));
    }
    for (const nodo of vehiculos.hijos.values())
      nodo.vista.anotar(c, nodo.usado === c ? "inherited" : "invisible");
  }

  const suelo = [];
  const m = new T.Matrix4(),
    tono = new T.Color();
  for (let i = 0; i < mapa.suelo.count; i++) {
    mapa.suelo.getMatrixAt(i, m);
    mapa.suelo.getColorAt(i, tono);
    suelo.push(
      malla(
        "losa" + i,
        mapa.suelo.geometry.clone().applyMatrix4(m),
        1,
        "opaco",
        tono,
      ),
    );
  }
  const baldosas = [...montados].flatMap(([j, { u, nodo }]) => {
    if (!u) return [];
    mapa.baldosas.getMatrixAt(j, m);
    const g = mapa.baldosas.geometry.clone().applyMatrix4(m);
    // La baldosa no crece con la baliza: hay una por estado y solo se ve la del estado actual.
    return Object.entries(colores).map(([k, color]) => {
      const canal = nodo.hijos.get("Estado " + k).vista;
      const texto = malla("malla", g, 1, "opaco", new T.Color(color));
      const h = nodo.hijo("Suelo " + k, texto);
      h.vista = canal;
      return h;
    });
  });
  exigir(
    solo !== undefined || baldosas.length === 6 * unidades.length,
    "Faltan puestos",
  );
  for (const [k] of Object.entries(colores))
    formas.push([
      "estado_" + k,
      malla(
        "malla",
        new T.CylinderGeometry(0.09, 0.09, 0.32, 16),
        1,
        "estado_" + k,
        new T.Color(colores[k]),
      ),
    ]);

  const vuelo = new Canal();
  const punto = (v) =>
    new T.Vector3(v[0] - plano.largo_m / 2, v[2], plano.ancho_m / 2 - v[1]);
  const [ojos, miras] = [1, 2].map(
    (k) =>
      new T.CatmullRomCurve3(
        RECORRIDO.map((r) => punto(r[k])),
        false,
        "centripetal",
      ),
  );
  for (let c = 0; c <= fin; c++) {
    const f =
      (desde + c * paso - config.inicio_s) / (config.fin_s - config.inicio_s);
    const k = Math.max(
      1,
      RECORRIDO.findIndex((r) => r[0] >= f - 1e-12),
    );
    const [a, b] = [RECORRIDO[k - 1][0], RECORRIDO[k][0]];
    const u = (k - 1 + (f - a) / (b - a)) / (RECORRIDO.length - 1);
    vuelo.anotar(c, mirar(ojos.getPoint(u), miras.getPoint(u)).elements);
  }
  // Encuadre de la vista «Planta» en 16:9. La apertura se mide en décimas de metro.
  const alto = 2 * Math.max(75, (109 * 9) / 16);
  fijo.anotar(0, mirar(new T.Vector3(30, 230, 127), new T.Vector3()).elements);
  const orto = `token projection = "orthographic"
float horizontalAperture = ${n((alto * 160) / 9)}
float verticalAperture = ${n(alto * 10)}
float2 clippingRange = (0.1, 1000)
`;

  mkdirSync(dirname(salida), { recursive: true });
  const archivo = createWriteStream(salida);
  const escribir = async (texto) => {
    if (!archivo.write(texto)) await once(archivo, "drain");
  };
  await escribir(`#usda 1.0
(
defaultPrim = "U45"
metersPerUnit = 1
upAxis = "Y"
startTimeCode = 0
endTimeCode = ${fin}
timeCodesPerSecond = ${FPS}
framesPerSecond = ${FPS}
customLayerData = {
bool solo = ${solo === undefined ? 0 : 1}
string ejecucion = "${turno.meta.runId}"
double inicio_s = ${desde}
double segundos_por_codigo = ${paso}
string nota = "${NOTA}"
}
)
def Xform "U45" {
def Scope "Materiales" {
${MATERIALES}}
def Scope "Luces" {
def DomeLight "Cielo" {
float inputs:intensity = 700
color3f inputs:color = (0.93, 0.96, 1)
}
def DistantLight "Sol" {
float inputs:intensity = 1800
float inputs:angle = 1.5
color3f inputs:color = (1, 0.97, 0.91)
matrix4d xformOp:transform = ${matriz(mirar(new T.Vector3(-80, 165, 65), new T.Vector3()).elements)}
uniform token[] xformOpOrder = ["xformOp:transform"]
}
}
def Scope "Camaras" {
${camara("Planta", fijo, orto)}${camara("Recorrido", vuelo)}}
def Scope "Formas" {
token visibility = "invisible"
`);
  for (const [k, texto] of formas)
    await escribir(`def Xform "${k}" {\n${texto}}\n`);
  for (const [k, partes] of geometria) {
    await escribir(`def Xform "${id(k)}" {\n`);
    for (const [parte, texto] of partes)
      await escribir(`def Xform "${id(parte)}" {\n${texto}}\n`);
    await escribir("}\n");
  }
  await escribir("}\n");
  if (solo === undefined)
    for (const [k, texto] of [...fijas, ["suelo", suelo.join("")]])
      await escribir(`def Xform "${k}" {\n${texto}}\n`);
  for (const [k, nodo] of [
    ["Puestos", puestos],
    ["Vehículos", vehiculos],
    ["Personal", personal],
  ])
    for (const trozo of nodo.escribir(k)) await escribir(trozo);
  archivo.end("}\n");
  await once(archivo, "finish");
  rotular(new URL(".", pathToFileURL(salida)), desde);
  return fin;
}

const { values: v } = parseArgs({
  options: {
    salida: { type: "string", default: "build/u45/omniverse/turno.usda" },
    desde: { type: "string" },
    hasta: { type: "string" },
    velocidad: { type: "string", default: "120" },
    puesto: { type: "string" },
  },
});
const numero = (x) => (x === undefined ? undefined : Number(x));
const fin = await exportar({
  salida: v.salida,
  desde: numero(v.desde),
  hasta: numero(v.hasta),
  velocidad: Number(v.velocidad),
  solo: numero(v.puesto),
});
console.log(v.salida, fin + 1, "fotogramas");
