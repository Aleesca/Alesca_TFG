import * as T from "three";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";

export const COLOR = {
  bruto: 0x8b8a86,
  semi: 0xaeb6bc,
  final: 0xdde4e8,
  ahora: 0x12a594,
  caliente: 0xff6a1c,
};
const ARRIBA = new T.Vector3(0, 1, 0);
const LARGO = new T.Vector3(1, 0, 0);
// Diámetros de herramienta de docs/rutas-fabricacion.md. Sin diámetro, la forma solo indica el proceso.
const UTILES = {
  "CUL-01.1": { fresa: 25 },
  "CUL-01.2": { fresa: 125 },
  "CUL-01.3": { fresa: 63 },
  "CUL-01.4": { fresa: 5 },
  "CUL-01.5G": { fresa: 6 },
  "CUL-01.5C": { fresa: 20 },
  "OP-20": { giro: 1.2 },
  "OP-30": { giro: 1.2 },
  "OP-40": { giro: 0.15, disco: 90 },
  "OP-50": { giro: 1.2 },
  "OP-60": { fresa: 5 },
  "OP-70": { giro: 0.3, caliente: true },
  "OP-90": { giro: 0.5, disco: 150 },
  "OP-100": { giro: 1.2 },
  "OP-110": { fresa: 10 },
  "OP-130": { giro: 0.8 },
};

export function piezas(datos) {
  const salto = datos.indexOf(10);
  const modelos = JSON.parse(new TextDecoder().decode(datos.subarray(0, salto)));
  let byte = salto + 1;
  for (const m of Object.values(modelos)) {
    const fin = byte + m.triangulos * 18;
    m.vertices = new Int16Array(datos.slice(byte, fin).buffer);
    byte = fin;
  }
  return modelos;
}

// Rasgo activo y fracción hecha, con el mismo tiempo para cada rasgo de la operación.
export function reparto(grupos, op, f) {
  const suyos = grupos.flatMap((g) => (g.ops.includes(op) ? g.rasgos : []));
  const u = Math.min(1, Math.max(0, f)) * suyos.length;
  const i = Math.min(suyos.length - 1, Math.floor(u));
  return { rasgo: suyos[i], i, g: u - i };
}

export function celdaPieza(raiz, datos) {
  const modelos = piezas(datos);
  const cuerpos = {};
  const util = new T.Group();
  const acero = new T.MeshStandardMaterial({ color: 0x4d565e, metalness: 0.5, roughness: 0.35 });
  const cilindro = new T.CylinderGeometry(0.5, 0.5, 1, 40).translate(0, 0.5, 0);
  const [filo, porta, disco, placa] = [
    cilindro,
    cilindro,
    new T.CylinderGeometry(0.5, 0.5, 1, 56).rotateZ(Math.PI / 2).translate(0, 0.5, 0),
    new T.ConeGeometry(0.06, 0.5, 4).rotateX(Math.PI).translate(0, 0.25, 0),
  ].map((geo) => util.add(new T.Mesh(geo, acero)).children.at(-1));
  raiz.add(util);
  const boca = new T.Vector3(),
    eje = new T.Vector3(),
    giro = new T.Quaternion();

  function construir(familia) {
    const { vertices, paso, base, grupos, centro } = modelos[familia];
    const escala = paso / 100;
    const cuerpo = new T.Group();
    function malla(desde, n, color, brillo) {
      const pos = Float32Array.from(vertices.subarray(desde * 9, (desde + n) * 9), (v) => v * escala);
      const geo = toCreasedNormals(
        new T.BufferGeometry().setAttribute("position", new T.BufferAttribute(pos, 3)),
        0.6,
      );
      const material = () =>
        new T.MeshStandardMaterial({ color, metalness: brillo, roughness: 0.5, side: T.DoubleSide });
      const m = new T.Mesh(geo, material());
      cuerpo.add(m);
      return { m, geo, material };
    }
    const bruto = malla(0, base, COLOR.bruto, 0.15).m;
    let desde = base;
    const partes = grupos.map(({ ops, rasgos }) => {
      const n = rasgos.reduce((s, r) => s + r.triangulos, 0);
      const { m: hecha, geo, material } = malla(desde, n, COLOR.final, 0.4);
      desde += n;
      const otra = new T.BufferGeometry();
      for (const k of ["position", "normal"]) otra.setAttribute(k, geo.getAttribute(k));
      const pendiente = new T.Mesh(otra, material());
      cuerpo.add(pendiente);
      return { ops, rasgos, n, hecha, pendiente };
    });
    raiz.add(cuerpo);
    return { cuerpo, bruto, partes, grupos, centro };
  }

  function util3d(op, rasgo, g, frente) {
    const u = UTILES[op];
    util.visible = !!rasgo && !!u && !u.caliente;
    if (!util.visible) return;
    filo.visible = porta.visible = !!u.fresa;
    disco.visible = !!u.disco;
    placa.visible = !u.fresa && !u.disco;
    const d = (u.fresa ?? 0) / 100;
    filo.scale.set(d, 1.4 + rasgo.largo / 100, d);
    porta.scale.set(Math.max(0.35, d * 0.7), 1.2, Math.max(0.35, d * 0.7));
    porta.position.y = filo.scale.y;
    disco.scale.set(0.18, (u.disco ?? 0) / 100, (u.disco ?? 0) / 100);
    util.quaternion.setFromUnitVectors(ARRIBA, eje);
    util.position.copy(frente);
  }

  return {
    // `f` es la fracción de corte de la operación; `hechas`, las operaciones anteriores de la ruta.
    actualizar(familia, op, f, hechas, t) {
      const { cuerpo, bruto, partes, grupos, centro } = (cuerpos[familia] ??= construir(familia));
      for (const [k, c] of Object.entries(cuerpos)) c.cuerpo.visible = k === familia;
      const cfg = UTILES[op] ?? {};
      const { rasgo, i, g } = reparto(grupos, op, f);
      let visto = 0;
      for (const p of partes) {
        const ahora = p.ops.includes(op);
        const previas = p.ops.filter((o) => hechas.has(o)).length;
        const tono = (k) => (!k ? COLOR.bruto : k === p.ops.length ? COLOR.final : COLOR.semi);
        let n = 0;
        if (ahora)
          for (const r of p.rasgos) {
            n += visto < i ? r.triangulos : visto === i ? Math.round(r.triangulos * g) : 0;
            visto++;
          }
        p.hecha.geometry.setDrawRange(0, n * 3);
        p.pendiente.geometry.setDrawRange(n * 3, (p.n - n) * 3);
        p.hecha.material.color.setHex(cfg.caliente && ahora ? COLOR.caliente : COLOR.ahora);
        p.pendiente.material.color.setHex(tono(previas));
        if (f >= 1 && ahora) p.hecha.material.color.setHex(tono(previas + 1));
      }
      bruto.material.transparent = op === "OP-60";
      bruto.material.opacity = op === "OP-60" ? 0.32 : 1;
      bruto.material.depthWrite = op !== "OP-60";
      // La cara que se trabaja mira al husillo. En cigüeñal, la pieza gira sobre los apoyos.
      eje.set(0, 1, 0);
      cuerpo.quaternion.identity();
      // El STEP tiene Z hacia arriba y Three.js, Y.
      cuerpo.rotation.set(-Math.PI / 2, 0, 0);
      if (cfg.giro && f > 0 && f < 1)
        cuerpo.quaternion.premultiply(giro.setFromAxisAngle(LARGO, t * cfg.giro * 2 * Math.PI));
      if (rasgo) {
        const local = new T.Vector3(...rasgo.eje).applyQuaternion(cuerpo.quaternion);
        if (familia === "CUL") {
          cuerpo.quaternion.premultiply(giro.setFromAxisAngle(LARGO, Math.atan2(-local.z, local.y)));
        } else if (cfg.giro) eje.set(0, 0, 1);
        else eje.copy(local);
        boca.set(...rasgo.centro.map((v, k) => (v - centro[k]) / 100)).applyQuaternion(cuerpo.quaternion);
        if (rasgo.plano) boca.x += (rasgo.radio / 100) * (1 - 2 * g);
        else if (cfg.giro) boca.x += ((rasgo.eje[0] * rasgo.largo) / 100) * (0.5 - g);
        boca.addScaledVector(
          eje,
          cfg.giro ? rasgo.radio / 100 : (rasgo.largo / 100) * (0.5 - (rasgo.plano ? 0 : g)),
        );
      }
      util3d(op, rasgo && f > 0 && f < 1 ? rasgo : null, g, boca);
      return rasgo && [i + 1, partes.reduce((n, p) => n + (p.ops.includes(op) ? p.rasgos.length : 0), 0)];
    },
  };
}
