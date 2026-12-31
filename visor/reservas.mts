import * as T from "three";
import type { Proceso, Rasgo, Solido } from "./proceso.mjs";
import { COLOR } from "./nombres.mjs";
import { rasgosDe } from "./proceso.mjs";

// Espesores nominales en mm de docs/definicion-preformas.md y docs/rutas-fabricacion.md.
// Cada capa se quita en el orden de los triángulos del programa. La inducción no quita metal.
function espesores(ops: string[], r: Rasgo): [string, number][] {
  const [op] = ops;
  if (op === "CUL-01.1" || op === "CUL-01.2") return [[op, 3]];
  if (op === "CUL-01.3") return [[op, 2]];
  if (op === "CUL-01.4") return [[op, 1]];
  if (op === "CUL-01.5C") return [[op, 0.5]];
  if (ops.includes("OP-70")) return [[op, 2.5], ["OP-90", 0.4]];
  if (op === "OP-50") {
    const mm = r.largo === 0 ? (r.centro[0] === 70 || r.centro[0] < -650 ? 3 : 1.5) : r.largo < 3 ? Math.SQRT2 : 2;
    return [[op, mm], ["OP-100", 0.3]];
  }
  if (ops.includes("OP-90") && r.largo === 0) return [[op, 1.5]];
  return [];
}

export function reservas(cuerpo: T.Group, ops: string[], rasgos: Rasgo[], geo: T.BufferGeometry) {
  const capas = rasgos.map((r) => espesores(ops, r)).find((c) => c.length) ?? [];
  const { position, normal } = geo.attributes;
  return capas.map(([op], k) => {
    const pos = new Float32Array(position.count * 6);
    const indices = new Uint32Array(position.count * 7);
    // Prismas unidos por los lados. Solo cambia el rango visible, nunca los vértices.
    let i = 0;
    for (const r of rasgos) {
      const mm = espesores(ops, r)[k]?.[1] ?? 0;
      for (let j = 0; j < r.triangulos; j++, i += 3) {
        for (let v = i; v < i + 3; v++) {
          const a = 2 * v, b = 2 * (v === i + 2 ? i : v + 1);
          // El refrentado corta el punto de OP-15: su cono de 60° se abre hacia la cara de la forja.
          const radio = Math.hypot(position.getY(v), position.getZ(v));
          const abre = op === "OP-50" && r.largo === 0 && radio < 4 ? mm * Math.tan(Math.PI / 6) / radio : 0;
          for (let d = 0; d < 3; d++) {
            const x = position.getComponent(v, d);
            pos[a * 3 + d] = x * (d ? 1 + abre : 1) + mm * normal.getComponent(v, d);
            pos[a * 3 + 3 + d] = x;
          }
          indices.set([a, a + 1, b, b, a + 1, b + 1], 7 * i + 3 + (v - i) * 6);
        }
        indices.set([2*i, 2*i+2, 2*i+4], 7*i);
      }
    }
    const g = new T.BufferGeometry().setAttribute("position", new T.BufferAttribute(pos, 3));
    g.setIndex(new T.BufferAttribute(indices, 1));
    g.computeVertexNormals();
    const m = new T.Mesh(g, new T.MeshStandardMaterial({ color: k ? COLOR.semi : COLOR.bruto,
      metalness: 0.55, roughness: k ? 0.45 : 0.72, side: T.DoubleSide }));
    m.name = "Reserva " + op;
    cuerpo.add(m);
    return { op, m, actualizar(oculta: boolean, hechas: Set<string>, actual: string, n: number) {
      const desde = actual === op ? n * 21 : 0;
      m.visible = !oculta && !hechas.has(op) && desde < indices.length;
      if (m.visible) g.setDrawRange(desde, indices.length - desde);
    }};
  });
}

// Núcleo de una galería entre las dos superficies que atraviesa, con `mm` de reserva sobre cada una.
// El origen está en la boca de salida y la altura es la unidad, para acortarlo con la escala.
function nucleo(solido: Solido, { centro, eje, largo }: Rasgo, radio: number, desde: Corte, hasta: Corte) {
  const lados = 32;
  const hacia = new T.Vector3(...eje).normalize();
  const giro = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), hacia);
  const medio = new T.Vector3(...centro);
  // Cota sobre el eje del taladro en la que la recta desplazada `w` sale del cilindro de eje X.
  const cota = ({ r, mm, sentido }: Corte, w: T.Vector3) => {
    const y = medio.y + w.y - r.centro[1], z = medio.z + w.z - r.centro[2];
    const a = hacia.y ** 2 + hacia.z ** 2, b = y * hacia.y + z * hacia.z;
    const c = y * y + z * z - (r.radio + mm) ** 2;
    return ((-b + sentido * Math.sqrt(b * b - a * c)) / a + largo / 2) / largo;
  };
  const geo = new T.CylinderGeometry(radio, radio, 1, lados);
  const p = geo.getAttribute("position");
  for (let i = 0; i < p.count; i++) {
    const w = new T.Vector3(p.getX(i), 0, p.getZ(i)).applyQuaternion(giro);
    p.setY(i, cota(p.getY(i) < 0 ? desde : hasta, w));
  }
  geo.computeVertexNormals();
  return geo;
}
interface Corte { r: Rasgo; mm: number; sentido: 1 | -1 }

/**
 * Bocas de las galerías de OP-60. Antes del taladro, el núcleo las cierra a ras de la reserva de rectificado, y un
 * suplemento por boca llega a la forja hasta que se tornea o se fresa ese apoyo o esa muñequilla.
 */
export function galerias(cuerpo: T.Group, solido: Solido, radio: number) {
  const piel = new T.MeshStandardMaterial({ color: COLOR.semi, metalness: 0.55, roughness: 0.45 });
  const forja = new T.MeshStandardMaterial({ color: COLOR.bruto, metalness: 0.55, roughness: 0.72 });
  const pistas = solido.grupos.filter((g) => g.ops.includes("OP-70"))
    .flatMap(({ ops, rasgos }) => rasgos.map((r) => ({ ops, r })));
  const taladrado = rasgosDe(solido, "OP-60").map((g) => {
    const hacia = new T.Vector3(...g.eje).normalize();
    // El eje sale por el lado +eje de la muñequilla y por el lado -eje del apoyo.
    const [apoyo, muneca] = ([-1, 1] as const).map((sentido) => {
      const boca = new T.Vector3(...g.centro).addScaledVector(hacia, (sentido * g.largo) / 2);
      const falta = ({ r }: { r: Rasgo }) =>
        Math.abs(Math.hypot(boca.y - r.centro[1], boca.z - r.centro[2]) - r.radio) + Math.abs(boca.x - r.centro[0]);
      const { ops, r } = pistas.toSorted((a, b) => falta(a) - falta(b))[0];
      const [bruta, rectificada] = espesores(ops, r).map(([, mm]) => mm);
      return { op: ops[0], semi: { r, mm: rectificada, sentido }, bruto: { r, mm: bruta, sentido } };
    });
    const poner = (desde: Corte, hasta: Corte, material: T.Material, nombre: string) => {
      const m = new T.Mesh(nucleo(solido, g, radio, desde, hasta), material);
      m.position.fromArray(g.centro).sub(new T.Vector3(...solido.centro)).addScaledVector(hacia, -g.largo / 2);
      m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), hacia);
      m.scale.y = g.largo;
      m.name = nombre;
      cuerpo.add(m);
      return m;
    };
    return {
      largo: g.largo,
      m: poner(apoyo.semi, muneca.semi, piel, "Núcleo OP-60"),
      bocas: [apoyo, muneca].map(({ op, semi, bruto }) => ({
        op, m: poner(semi.sentido < 0 ? bruto : semi, semi.sentido < 0 ? semi : bruto, forja, "Boca en bruto " + op),
      })),
    };
  });
  return (oculta: boolean, hechas: Set<string>, p: Proceso | null) =>
    taladrado.forEach(({ largo, m, bocas }, k) => {
      const u = p?.op !== "OP-60" || k > p.i ? 0 : k < p.i ? 1 : p.g;
      m.visible = !oculta && !hechas.has("OP-60") && u < 1;
      m.scale.y = largo * (1 - u);
      for (const b of bocas) b.m.visible = !oculta && !hechas.has(b.op);
    });
}

// El frente plano ilustrativo avanza desde la boca y no vuelve a cerrar el paso al salir.
export function taladros(cuerpo: T.Group, solido: Solido, op: string, radio: number) {
  const piel = new T.MeshStandardMaterial({ color: COLOR.bruto, roughness: 0.72 });
  const cilindro = new T.CylinderGeometry(radio, radio, 1, 32).translate(0, 0.5, 0);
  const tapones = rasgosDe(solido, op).map(({ centro, eje, largo }) => {
    const m = new T.Mesh(cilindro, piel);
    const hacia = new T.Vector3(...eje).normalize();
    m.position.fromArray(centro).sub(new T.Vector3(...solido.centro)).addScaledVector(hacia, -largo/2);
    m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0), hacia);
    m.name = "Núcleo " + op;
    cuerpo.add(m);
    return {m,largo};
  });
  return (oculta: boolean, hechas: Set<string>, p: Proceso | null) => {
    tapones.forEach(({m,largo}, k) => {
      const u = p?.op !== op || k > p.i ? 0 : k < p.i ? 1 : p.g;
      m.visible = !oculta && !hechas.has(op) && u < 1;
      m.scale.y = largo * (1-u);
    });
  };
}
