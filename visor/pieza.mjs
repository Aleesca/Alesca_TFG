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
  const rasgo = suyos[i];
  const tramo = u - i;
  if (!rasgo || rasgo.plano || !UTILES[op]?.fresa) return { rasgo, i, g: tramo, retirada: 0 };
  // Dentro de cada intervalo ilustrativo, acercar, cortar y retirar sin deshacer la superficie.
  const g = T.MathUtils.clamp((tramo - 0.1) / 0.75, 0, 1);
  const retirada = Math.max(0, 1 - tramo / 0.1, (tramo - 0.85) / 0.15);
  return { rasgo, i, g, retirada };
}

// Los útiles de Fusion se colocan en el mismo sistema que la pieza, sin duplicar la preforma.
export function utillaje(raiz, cad, ficha, base) {
  const modelo = cad.getObjectByName("maquina");
  const escala = new T.Matrix4().makeScale(...Array(3).fill(modelo.scale.x * 1000));
  const partes = modelo.children.filter((n) => !ficha.piezas.some((p) => p.nodo === n.userData.name)).map((n) => n.clone());
  raiz.add(...partes);
  return (poses) => {
    for (const nodo of partes) {
      const pose = poses[nodo.userData.name];
      nodo.visible = pose !== null;
      nodo.matrixAutoUpdate = false;
      nodo.matrix.copy(base);
      if (pose) nodo.matrix.multiply(new T.Matrix4().fromArray(pose));
      nodo.matrix.multiply(escala);
      nodo.matrixWorldNeedsUpdate = true;
    }
  };
}

export function celdaPieza(raiz, datos, maquinas, fichas) {
  const amarres = new Map();
  function montar(id) {
    if (id && !amarres.has(id)) {
      const grupo = new T.Group();
      grupo.name = id;
      const [x, y, z] = fichas[id].piezas[0].centro_mm;
      const base = new T.Matrix4().makeRotationX(-Math.PI / 2).scale(new T.Vector3(0.01, 0.01, 0.01));
      base.multiply(new T.Matrix4().makeTranslation(-x, -y, -z));
      utillaje(grupo, maquinas[id], fichas[id], base)({});
      amarres.set(id, grupo);
      raiz.add(grupo);
    }
    for (const [k, grupo] of amarres) grupo.visible = k === id;
  }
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
  const metal = new T.MeshStandardMaterial({ color: 0x9ca9b4, metalness: 0.65, roughness: 0.29 });
  const carburo = new T.MeshStandardMaterial({ color: 0xe7a735, metalness: 0.55, roughness: 0.28 });
  function montarMalla(padre, geo, material, x, y, z) {
    const m = new T.Mesh(geo, material);
    m.position.set(x, y, z);
    padre.add(m);
    return m;
  }
  // Plato de tres garras y contrapunto. El eje de giro del cigüeñal es X.
  const torno = new T.Group();
  const plato = new T.Group();
  torno.add(plato);
  const axial = (r, largo) => new T.CylinderGeometry(r, r, largo, 64).rotateZ(Math.PI / 2);
  montarMalla(plato, axial(0.86, 0.54), acero, -4.01, 0, 0);
  montarMalla(plato, axial(0.78, 0.06), metal, -3.72, 0, 0);
  const contrapunto = new T.Group();
  torno.add(contrapunto);
  montarMalla(contrapunto, axial(0.42, 0.65), acero, 4.22, 0, 0);
  montarMalla(contrapunto, new T.ConeGeometry(0.27, 0.35, 40).rotateZ(Math.PI / 2), metal, 3.8, 0, 0);
  for (let k = 0; k < 3; k++) {
    const a = k * 2 * Math.PI / 3;
    const garra = montarMalla(plato, new T.BoxGeometry(0.34, 0.35, 0.2), acero, -3.53, 0.51 * Math.cos(a), 0.51 * Math.sin(a));
    garra.name = "Garra";
    garra.rotation.x = a;
    montarMalla(plato, axial(0.05, 0.07), acero, -3.68, -0.61 * Math.cos(a), -0.61 * Math.sin(a));
  }
  const opuesto = plato.clone();
  opuesto.rotation.y = Math.PI;
  // La nariz es más estrecha que la brida del extremo contrario.
  for (const garra of opuesto.children) {
    if (garra.name !== "Garra") continue;
    const radio = 0.16 + garra.geometry.parameters.height / 2;
    garra.position.y = radio * Math.cos(garra.rotation.x);
    garra.position.z = radio * Math.sin(garra.rotation.x);
  }
  torno.add(opuesto);
  // Luneta en la pista central, con abertura hacia la herramienta.
  const luneta = new T.Group();
  const apoyo = (-355 - modelos.CIG.centro[0]) / 100;
  luneta.position.x = apoyo;
  montarMalla(luneta, new T.BoxGeometry(0.18, 0.72, 0.68), acero, 0, -0.91, 0);
  const arco = new T.TorusGeometry(0.56, 0.1, 12, 48, Math.PI * 1.4);
  arco.rotateZ(Math.PI * 0.3).rotateY(-Math.PI / 2);
  montarMalla(luneta, arco, acero, 0, 0, 0);
  for (const a of [-1.25, 1.25, Math.PI]) {
    montarMalla(luneta, axial(0.11, 0.16), metal, 0, 0.43 * Math.sin(a), 0.43 * Math.cos(a));
  }
  const inductor = montarMalla(raiz, new T.TorusGeometry(0.41, 0.045, 12, 48).rotateY(Math.PI / 2),
    new T.MeshStandardMaterial({ color: 0xbd693d, metalness: 0.7, roughness: 0.32 }), 0, 0, 0);
  raiz.add(luneta);
  const husillo = new T.Group();
  for (const [radio, alto, y, acabado] of [
    [0.26, 0.13, 0.12, acero], [0.32, 0.06, 0.22, metal],
    [0.35, 0.38, 0.44, acero], [0.39, 0.07, 0.66, metal], [0.5, 0.68, 1.04, acero],
  ]) montarMalla(husillo, new T.CylinderGeometry(radio, radio, alto, 48), acabado, 0, y, 0);
  util.add(husillo);
  const dientes = new T.Group();
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4;
    montarMalla(dientes, new T.BoxGeometry(0.11, 0.09, 0.1), carburo, 0.45 * Math.cos(a), 0.04, -0.45 * Math.sin(a)).rotation.y = a;
  }
  const mango = montarMalla(util, new T.BoxGeometry(0.19, 1.1, 0.23), acero, 0, 0.66, 0);
  placa.material = carburo;
  porta.material = metal;
  const corona = new T.Group();
  for (let k = 0; k < 18; k++) {
    const a = k * Math.PI / 9;
    montarMalla(corona, new T.BoxGeometry(0.19, 0.06, 0.07), carburo, 0, 0.43 * Math.cos(a), 0.43 * Math.sin(a)).rotation.x = a;
  }
  util.add(corona);
  const cubo = montarMalla(util, axial(0.18, 0.34), metal, 0, 0, 0);
  const cabezal = new T.Group();
  montarMalla(cabezal, axial(0.115, 0.5), metal, 0.32, 0, 0);
  montarMalla(cabezal, new T.BoxGeometry(0.32, 0.8, 0.38), acero, 0.57, 0.32, 0);
  montarMalla(cabezal, new T.BoxGeometry(0.55, 0.22, 0.5), metal, 0.57, 0.83, 0);
  util.add(cabezal);
  disco.material = new T.MeshStandardMaterial({ color: 0x83776a, roughness: 0.89 });
  util.add(dientes);
  raiz.add(util, torno);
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
        new T.MeshStandardMaterial({ color, metalness: 0.55, roughness: brillo, side: T.DoubleSide });
      const m = new T.Mesh(geo, material());
      cuerpo.add(m);
      return { m, geo, material };
    }
    const bruto = malla(0, base, COLOR.bruto, 0.7).m;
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

  function util3d(op, rasgo, t, frente) {
    const u = UTILES[op];
    util.visible = !!rasgo && !!u && !u.caliente;
    if (!util.visible) return;
    husillo.visible = filo.visible = porta.visible = !!u.fresa;
    disco.visible = !!u.disco;
    placa.visible = mango.visible = !u.fresa && !u.disco;
    corona.visible = op === "OP-40";
    corona.position.y = 0.45;
    corona.rotation.x = t * 7;
    disco.material.color.setHex(corona.visible ? 0x455462 : 0x83776a);
    cabezal.visible = cubo.visible = disco.visible;
    cabezal.position.y = cubo.position.y = (u.disco ?? 0) / 200;
    cabezal.rotation.y = frente.x > 0 ? Math.PI : 0;
    const d = (u.fresa ?? 0) / 100;
    dientes.visible = d >= 0.63;
    dientes.scale.set(d, Math.min(1, d), d);
    dientes.rotation.y = t * 9;
    filo.scale.set(d, (dientes.visible ? 0.28 : 0.65) + rasgo.largo / 100, d);
    porta.scale.set(Math.max(0.35, d * 0.6), 1.2, Math.max(0.35, d * 0.6));
    porta.position.y = filo.scale.y;
    husillo.position.y = filo.scale.y + 0.33;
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
      const amarre = {
        "CUL-01.1": "base", "CUL-01.2": "cierres", "CUL-01.3": "laterales",
        "CUL-01.4": "cierres", "CUL-01.5G": "guias", "CUL-01.5C": "guias",
      }[op];
      montar(amarre && "amarre-culata-" + amarre);
      const { rasgo, i, g, retirada } = reparto(grupos, op, f);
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
        // RTX puede conservar el último lote de triángulos cuando el rango pasa a cero.
        p.hecha.visible = n > 0;
        p.pendiente.visible = n < p.n;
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
      // Indexar las galerías con la boca de entrada arriba y mantener la inclinación del CAD.
      const galeria = op === "OP-60" && !!rasgo;
      let angulo = cfg.giro && f > 0 && f < 1 ? t * cfg.giro * 2 * Math.PI : 0;
      if (galeria && rasgo.eje[2] < 0) angulo = Math.PI;
      cuerpo.quaternion.premultiply(giro.setFromAxisAngle(LARGO, angulo));
      torno.visible = familia === "CIG" && (!!cfg.giro || galeria) && !cfg.caliente;
      opuesto.visible = ["OP-30", "OP-40", "OP-50", "OP-90"].includes(op);
      contrapunto.visible = !opuesto.visible;
      plato.rotation.x = opuesto.rotation.x = angulo;
      if (rasgo) {
        const local = new T.Vector3(...rasgo.eje).applyQuaternion(cuerpo.quaternion);
        if (familia === "CUL") {
          cuerpo.quaternion.premultiply(giro.setFromAxisAngle(LARGO, Math.atan2(-local.z, local.y)));
        } else if (cfg.giro) eje.set(0, 1, 0);
        else eje.copy(local);
        boca.set(...rasgo.centro.map((v, k) => (v - centro[k]) / 100)).applyQuaternion(cuerpo.quaternion);
        if (rasgo.plano) boca.x += (rasgo.radio / 100) * (1 - 2 * g);
        else if (cfg.giro) boca.x += ((rasgo.eje[0] * rasgo.largo) / 100) * (0.5 - g);
        boca.addScaledVector(
          eje,
          cfg.giro ? rasgo.radio / 100 : (rasgo.largo / 100) * (0.5 - (rasgo.plano ? 0 : g)),
        );
        if (retirada) boca.addScaledVector(eje, retirada * (0.22 + g * rasgo.largo / 100));
      }
      luneta.visible = ["OP-30", "OP-40", "OP-50", "OP-90"].includes(op) && Math.abs(boca.x - apoyo) > 0.25;
      inductor.visible = !!cfg.caliente && !!rasgo && f > 0 && f < 1;
      if (inductor.visible) inductor.position.copy(boca).addScaledVector(eje, -rasgo.radio / 100);
      util3d(op, rasgo && f > 0 && f < 1 ? rasgo : null, t, boca);
      return rasgo && [i + 1, partes.reduce((n, p) => n + (p.ops.includes(op) ? p.rasgos.length : 0), 0)];
    },
  };
}
