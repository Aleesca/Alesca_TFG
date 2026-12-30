import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import type { Modelo } from "./datos.mjs";

type Zona = Modelo["plano"]["elementos"][number];
const acero = 0x455664, blanco = 0xf3f5f2, azul = 0x145582, amarillo = 0xf6b226;

// Una malla estática por conjunto. Coordenadas locales en metros, con Y vertical.
export class Conjunto {
  partes: T.BufferGeometry[] = [];

  pieza(color: number, x: number, y: number, z: number, ancho: number, alto: number, fondo: number, giro = 0) {
    const g = new T.BoxGeometry(ancho, alto, fondo).rotateX(giro).translate(x, y, z);
    const c = new T.Color(color);
    g.setAttribute("color", new T.Float32BufferAttribute(Array.from({ length: g.attributes.position.count }, () => c.toArray()).flat(), 3));
    this.partes.push(g);
  }

  malla(nombre: string) {
    const m = new T.Mesh(mergeGeometries(this.partes), new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.58 }));
    m.name = nombre;
    return m;
  }
}

function aseos(este: boolean) {
  const c = new Conjunto(), pieza = c.pieza.bind(c);
  const fondo = este ? 6 : 4, ancho = este ? 4 : 6;
  const divisiones = este ? [-2, 0.35, 2] : [-3, -0.5, 1.25, 3];
  pieza(0xb9cdd0, 0, 0.02, 0, ancho, 0.04, fondo);
  pieza(0xdfe7e7, 0, 1.35, fondo / 2 - 0.06, ancho, 2.7, 0.12);
  for (const x of divisiones)
    pieza(0xdfe7e7, x === -ancho / 2 ? x + 0.06 : x === ancho / 2 ? x - 0.06 : x, 1.35, 0, 0.12, 2.7, fondo);
  for (let i = 1; i < divisiones.length; i++) {
    const a = divisiones[i - 1], b = divisiones[i], x = (a + b) / 2, z = -fondo / 2;
    // Corredera recogida hacia el paño fijo. La primera cabina tiene barras de apoyo.
    pieza(azul, x, 2.43, z + 0.08, b - a, 0.54, 0.14);
    pieza(0x87a9b5, b - 0.42, 1.1, z + 0.08, 0.72, 2.12, 0.08);
    pieza(acero, b - 0.71, 1.1, z + 0.026, 0.04, 0.36, 0.04);
    pieza(blanco, x, 0.51, -z - 0.25, 0.5, 0.95, 0.23);
    pieza(blanco, x, 0.26, -z - 0.63, 0.42, 0.44, 0.58);
    pieza(0x77919a, x, 0.49, -z - 0.62, 0.27, 0.02, 0.38);
    if (i === 1)
      for (const lado of [-1, 1]) pieza(acero, x + lado * 0.42, 0.8, -z - 0.61, 0.05, 0.05, 0.9);
    pieza(blanco, b - 0.33, 0.85, z + 1.22, 0.52, 0.2, 0.72);
    pieza(0x77919a, b - 0.35, 0.96, z + 1.22, 0.32, 0.02, 0.48);
    pieza(acero, b - 0.16, 1.06, z + 1.22, 0.05, 0.22, 0.05);
    pieza(0x93c1cf, b - 0.13, 1.62, z + 1.22, 0.04, 0.83, 0.68);
  }
  return c;
}

export function equipar(b: Zona, centro: T.Vector3) {
  const este = b.id === "ASEO-T3";
  if (este || b.id === "ASEO-T2") {
    const m = aseos(este).malla(b.id);
    m.position.copy(centro);
    if (este) m.rotation.y = -Math.PI / 2;
    return m;
  }
  if (b.categoria !== "wip") return;
  // Guías, topes y marcas de suelo. El contenido corresponde a la simulación.
  const c = new Conjunto(), largo = Math.max(b.ancho_m, b.alto_m), fondo = Math.min(b.ancho_m, b.alto_m);
  const n = Math.floor(largo / 1.5), paso = (largo - 0.4) / n;
  for (let i = 0; i <= n; i++) {
    const x = (i - n / 2) * paso;
    c.pieza(blanco, x, 0.006, 0, 0.07, 0.012, fondo - 0.4);
    for (const lado of [-1, 1]) {
      const z = lado * (fondo / 2 - 0.32);
      c.pieza(acero, x, 0.06, z, 0.22, 0.12, 0.32);
      c.pieza(amarillo, x, 0.24, z, 0.12, 0.3, 0.12);
      c.pieza(acero, x, 0.31, z, 0.13, 0.08, 0.13);
    }
    if (i === n) break;
    for (const lado of [-1, 1])
      c.pieza(acero, x + paso / 2 + lado * 0.43, 0.035, 0, 0.11, 0.07, fondo - 1);
  }
  const m = c.malla(b.id);
  m.position.copy(centro);
  if (b.alto_m > b.ancho_m) m.rotation.y = Math.PI / 2;
  return m;
}
