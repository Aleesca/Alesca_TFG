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
          for (let d = 0; d < 3; d++) {
            const x = position.getComponent(v, d);
            pos[a * 3 + d] = x + mm * normal.getComponent(v, d);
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
