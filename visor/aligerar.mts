// Simplifica los GLB de exportar_maquinas.py y los guarda comprimidos en data/maquinaria-3d/glb.
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { MeshoptSimplifier } from "three/addons/libs/meshopt_simplifier.module.js";

const ORIGEN = new URL("../build/maquinas/", import.meta.url),
  DESTINO = new URL("../data/maquinaria-3d/glb/", import.meta.url);
// A 6 mm no se aprecia diferencia en «Ver puesto». El peso conserva el sombreado de las aristas.
const PASO_MM = 0.25,
  ERROR_MM = 6,
  PESO_NORMAL = 0.25;
const TIPOS = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array };

interface Glb {
  accessors: { bufferView: number; componentType: keyof typeof TIPOS; count: number; min?: number[]; max?: number[] }[];
  bufferViews: { byteOffset: number; byteLength: number }[];
  meshes: { primitives: { indices: number; attributes: Record<string, number> }[] }[];
  buffers: { byteLength: number }[];
}

function aligerar(archivo: Buffer<ArrayBuffer>) {
  const longitud = archivo.readUInt32LE(12),
    glb: Glb = JSON.parse(archivo.subarray(20, 20 + longitud).toString()),
    datos = archivo.subarray(28 + longitud);
  const partes: Buffer[] = [];
  let bytes = 0,
    antes = 0,
    despues = 0;
  const leer = (i: number) => {
    const { bufferView, componentType, count } = glb.accessors[i];
    const { byteOffset, byteLength } = glb.bufferViews[bufferView];
    const copia = datos.buffer.slice(
      datos.byteOffset + byteOffset,
      datos.byteOffset + byteOffset + byteLength,
    );
    const valores = new TIPOS[componentType](copia);
    return { valores, ancho: valores.length / count };
  };
  const guardar = (i: number, valores: NodeJS.TypedArray, count: number) => {
    const parte = Buffer.from(valores.buffer, valores.byteOffset, valores.byteLength),
      relleno = Buffer.alloc(-parte.length & 3),
      vista = glb.bufferViews[glb.accessors[i].bufferView];
    Object.assign(vista, { byteOffset: bytes, byteLength: parte.length });
    Object.assign(glb.accessors[i], { count });
    partes.push(parte, relleno);
    bytes += parte.length + relleno.length;
  };
  for (const { primitives } of glb.meshes)
    for (const p of primitives) {
      const indices = Uint32Array.from(leer(p.indices).valores);
      const posicion = leer(p.attributes.POSITION),
        normal = leer(p.attributes.NORMAL);
      const n = posicion.valores.length / posicion.ancho;
      const xyz = new Float32Array(3 * n),
        nxyz = new Float32Array(3 * n);
      for (let i = 0; i < n; i++)
        for (let k = 0; k < 3; k++) {
          xyz[3 * i + k] = posicion.valores[posicion.ancho * i + k];
          nxyz[3 * i + k] = normal.valores[normal.ancho * i + k] / 127;
        }
      // El error admitido es una distancia; «Prune» retira las piezas sueltas menores que ella.
      const [menos] = MeshoptSimplifier.simplifyWithAttributes(
        indices,
        xyz,
        3,
        nxyz,
        3,
        Array(3).fill(PESO_NORMAL),
        null,
        0,
        ERROR_MM / PASO_MM,
        ["ErrorAbsolute", "Prune"],
      );
      antes += indices.length / 3;
      despues += menos.length / 3;
      const orden = new Map<number, number>();
      for (const i of menos) if (!orden.has(i)) orden.set(i, orden.size);
      const usados = [...orden.keys()];
      for (const i of Object.values(p.attributes)) {
        const { valores, ancho } = leer(i);
        const nuevos = new TIPOS[glb.accessors[i].componentType](usados.length * ancho);
        usados.forEach((v, k) => nuevos.set(valores.subarray(v * ancho, (v + 1) * ancho), k * ancho));
        guardar(i, nuevos, usados.length);
        if (i === p.attributes.POSITION)
          for (const extremo of ["min", "max"] as const)
            glb.accessors[i][extremo] = [0, 1, 2].map((k) =>
              usados.reduce((m, _, v) => Math[extremo](m, nuevos[v * ancho + k]), nuevos[k]),
            );
      }
      const corto = usados.length < 65535;
      glb.accessors[p.indices].componentType = corto ? 5123 : 5125;
      guardar(
        p.indices,
        new (corto ? Uint16Array : Uint32Array)(menos.map((i) => orden.get(i)!)),
        menos.length,
      );
    }
  glb.buffers = [{ byteLength: bytes }];
  let texto = Buffer.from(JSON.stringify(glb));
  texto = Buffer.concat([texto, Buffer.alloc(-texto.length & 3, " ")]);
  const cabecera = Buffer.alloc(20),
    trozo = Buffer.alloc(8);
  cabecera.write("glTF");
  cabecera.writeUInt32LE(2, 4);
  cabecera.writeUInt32LE(28 + texto.length + bytes, 8);
  cabecera.writeUInt32LE(texto.length, 12);
  cabecera.write("JSON", 16);
  trozo.writeUInt32LE(bytes);
  trozo.write("BIN\0", 4);
  return { glb: Buffer.concat([cabecera, texto, trozo, ...partes]), antes, despues };
}

await MeshoptSimplifier.ready;
mkdirSync(DESTINO, { recursive: true });
for (const nombre of readdirSync(ORIGEN).filter((n) => n.endsWith(".glb"))) {
  const { glb, antes, despues } = aligerar(readFileSync(new URL(nombre, ORIGEN)));
  const comprimido = gzipSync(glb, { level: 9 });
  writeFileSync(new URL(nombre + ".gz", DESTINO), comprimido);
  console.log(nombre, antes, "→", despues, "triángulos,", comprimido.length, "bytes");
}
