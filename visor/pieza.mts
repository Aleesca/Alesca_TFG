import type { Ficha, Fichas } from "./maquinas.mjs";
import type { Familia } from "./datos.mjs";
import type { Planta, Proceso, Solido } from "./proceso.mjs";
import type { Avance } from "./turno.mjs";
import * as T from "three";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";
import { aplicar, giroX, indexado, posesDe, sobreAmarre } from "./poses.mjs";
import { UTILES, apuntar, procesoEn, rasgosDe, separacion, trabajados } from "./proceso.mjs";
import { galerias, taladros, reservas } from "./reservas.mjs";
import { avanceEn } from "./turno.mjs";

import { COLOR, resaltarCorte } from "./nombres.mjs";
const ARRIBA = new T.Vector3(0, 1, 0);
const LARGO = new T.Vector3(1, 0, 0);
const CALIENTE = new T.Color(COLOR.caliente);
const AMARRE: Record<string, string> = {
  "CUL-01.1": "base",
  "CUL-01.2": "cierres",
  "CUL-01.3": "laterales",
  "CUL-01.4": "laterales",
  "CUL-01.5G": "guias",
  "CUL-01.5C": "guias",
};
// Sujeción esquemática del cigüeñal, según la máquina de cada operación.
const CON_PLATO = /^OP-(20|30|40|50|60|90|100)$/,
  CON_OTRO_PLATO = /^OP-(30|40|50)$/,
  CON_LUNETA = /^OP-(30|40|50|90)$/;

/** Malla de recepción en mm, referida al mismo centro STEP que el acabado. */
export function entrada({ paso }: Solido, preforma: Int16Array) {
  const pos = Float32Array.from(preforma, (v) => v * paso);
  const geo = new T.BufferGeometry().setAttribute("position", new T.BufferAttribute(pos, 3));
  geo.computeVertexNormals();
  return geo;
}

// Los útiles de Fusion se colocan en el mismo sistema que la pieza, sin duplicar la preforma.
export function utillaje(raiz: T.Object3D, cad: T.Object3D, ficha: Ficha, base: T.Matrix4) {
  const modelo = cad.getObjectByName("maquina")!;
  const escala = new T.Matrix4().makeScale(...new T.Vector3().setScalar(modelo.scale.x * 1000).toArray());
  const partes = modelo.children.filter((n) => !ficha.piezas.some((p) => p.nodo === n.userData.name)).map((n) => n.clone());
  raiz.add(...partes);
  return (poses: Record<string, number[] | null>) => {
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

// De mm con Z hacia arriba a la escena de estudio, con `centro` en su origen.
const estudio = (centro: number[]) =>
  new T.Matrix4()
    .makeRotationX(-Math.PI / 2)
    .scale(new T.Vector3(0.01, 0.01, 0.01))
    .multiply(new T.Matrix4().makeTranslation(new T.Vector3(...centro).negate()));

// En la brida refrentada, los cilindros llenan los diez vaciados del STEP.
// Solo la perforación activa necesita discretizar el fondo cónico en coronas.
function brida(cuerpo: T.Group, solido: Solido) {
  const agujeros = rasgosDe(solido, "OP-110");
  const { punta, recorrido } = solido.broca!;
  const material = new T.MeshStandardMaterial({ color: COLOR.final, roughness: 0.4, metalness: 0.55, side: T.DoubleSide });
  const eje = new T.Vector3(-1, 0, 0);
  const macizos = agujeros.map(({ centro, largo }, k) => {
    const m = new T.Mesh(new T.CylinderGeometry(5, 5, largo, 64), material);
    m.name = "Brida " + (k + 1);
    m.quaternion.setFromUnitVectors(ARRIBA, eje);
    m.position.fromArray(centro).sub(new T.Vector3(...solido.centro));
    cuerpo.add(m);
    return m;
  });
  const fondo = new T.Group();
  fondo.name = "Fondo de broca";
  fondo.quaternion.setFromUnitVectors(ARRIBA, eje);
  cuerpo.add(fondo);
  const n = 32;
  for (let j = 0; j < n; j++) {
    const r = 5 * j / n, R = 5 * (j + 1) / n;
    const perfil = [[r,0],[R,0],[R,1],[r,1],[r,0]].map(([x,y]) => new T.Vector2(x,y));
    fondo.add(new T.Mesh(new T.LatheGeometry(perfil, 64), material));
  }
  return (hecha: boolean, proceso: Proceso | null) => {
    const i = hecha ? agujeros.length : proceso?.i ?? 0;
    const avance = proceso?.corta ? proceso.g * recorrido : 0;
    macizos.forEach((m,k) => { m.visible = k > i || (k === i && avance === 0); });
    fondo.visible = avance > 0 && i < agujeros.length && avance < agujeros[i].largo + punta;
    if (!fondo.visible) return;
    const espesor = agujeros[i].largo;
    fondo.position.copy(macizos[i].position).addScaledVector(eje, -espesor / 2);
    fondo.children.forEach((m,j) => {
      // La corona central abre al cruzar la punta. La exterior espera al diámetro completo.
      const penetracion = Math.max(0, avance - punta * j / (n - 1));
      m.visible = penetracion < espesor;
      m.scale.y = Math.max(0, espesor - penetracion);
    });
  };
}

export const enBruto = (op: string, f: number) =>
  ["CUL-R", "TAP-R", "OP-10", "OP-15"].includes(op) || (["CUL-01.1", "OP-20"].includes(op) && f === 0);

/** La vista de detalle y la máquina abierta usan las mismas reservas y el mismo reloj. */
export function piezaEnCurso(raiz: T.Object3D, planta: Planta) {
  const modelos = planta.piezas;
  const cuerpos: Partial<Record<Familia, ReturnType<typeof construir>>> = {};
  function construir(familia: Familia) {
    const { vertices, paso, base, grupos, centro } = modelos[familia];
    // Los vértices van en mm desde el centro del STEP.
    const deStep = new T.Matrix4().makeTranslation(new T.Vector3(...centro));
    const escala = paso;
    const cuerpo = new T.Group();
    cuerpo.matrixAutoUpdate = false;
    function malla(desde: number, n: number, color: number, brillo: number) {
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
    const { preforma: recibida, conPuntos } = modelos[familia];
    const forjas = [recibida, ...(conPuntos ? [conPuntos] : [])].map((v) => {
      const m = new T.Mesh(entrada(modelos[familia], v), bruto.material);
      cuerpo.add(m);
      return m;
    });
    let desde = base;
    const partes = grupos.map(({ ops, rasgos }) => {
      const n = rasgos.reduce((s, r) => s + r.triangulos, 0);
      const { m: hecha, geo, material } = malla(desde, n, COLOR.final, 0.4);
      desde += n;
      const otra = new T.BufferGeometry();
      for (const k of ["position", "normal"]) otra.setAttribute(k, geo.getAttribute(k));
      const pendiente = new T.Mesh(otra, material());
      cuerpo.add(pendiente);
      return { ops, rasgos, n, hecha, pendiente, capas: reservas(cuerpo, ops, rasgos, geo) };
    });
    raiz.add(cuerpo);
    const perforar = familia === "CIG" ? brida(cuerpo, modelos.CIG) : null;
    const op = familia === "CIG" ? "OP-60" : "CUL-01.5G";
    const radio = UTILES[op].fresa! / 2;
    const taladrar = familia === "CIG" ? galerias(cuerpo, modelos.CIG, radio) : taladros(cuerpo, modelos[familia], op, radio);
    return { cuerpo, bruto, forjas, partes, deStep, perforar, taladrar };
  }

  return (actual: Avance, proceso: Proceso | null) => {
    const { familia } = planta.ruta[actual.e.operacion];
    const { op, f, hechas } = avanceEn(planta.ruta, actual);
    const { cuerpo, bruto, forjas, partes, deStep, perforar, taladrar } = (cuerpos[familia] ??= construir(familia));
    for (const [k, c] of Object.entries(cuerpos)) c.cuerpo.visible = k === familia;
    const cfg = UTILES[op] ?? {},
      orden = new Map(rasgosDe(modelos[familia], op).map((r, k) => [r, k]));
    const entera = enBruto(op, f);
    // Los puntos aparecen al acabar OP-15 y la forja los lleva hasta que empieza el torneado.
    const centrada = hechas.has("OP-15") || (op === "OP-15" && f >= 1);
    forjas.forEach((m, k) => { m.visible = entera && k === Number(centrada); });
    bruto.visible = !entera;
    taladrar(entera, hechas, proceso);
    perforar?.(entera || hechas.has("OP-110") || (op === "OP-110" && f >= 1), op === "OP-110" ? proceso : null);
    for (const p of partes) {
      const ahora = p.ops.includes(op) && proceso;
      const previas = p.ops.filter((o) => hechas.has(o)).length;
      const tono = (k: number) => (!k ? COLOR.bruto : k === p.ops.length ? COLOR.final : COLOR.semi);
      const n = ahora ? p.rasgos.reduce((s, r) => s + trabajados(r, orden.get(r)!, proceso), 0) : 0;
      for (const capa of p.capas) {
        capa.actualizar(entera, hechas, op, n);
        if (capa.op === "OP-90" && capa.m.visible) {
          capa.m.material.color.setHex(resaltarCorte && ahora && !previas && n && f < 1 ? COLOR.ahora : COLOR.semi);
          if (ahora && cfg.calor && n && orden.get(p.rasgos[0])! >= proceso.i) capa.m.material.color.lerp(CALIENTE, proceso.g);
        }
      }
      // RTX puede conservar el último lote de triángulos cuando el rango pasa a cero.
      p.hecha.visible = !entera && n > 0;
      p.pendiente.visible = !entera && n < p.n && (p.ops[0] !== "OP-60" || hechas.has("OP-60"));
      p.hecha.geometry.setDrawRange(0, n * 3);
      p.pendiente.geometry.setDrawRange(n * 3, (p.n - n) * 3);
      p.pendiente.material.color.setHex(tono(previas));
      const acabada = f >= 1 || (cfg.calor && ahora && orden.get(p.rasgos[0])! < proceso.i);
      p.hecha.material.color.setHex(acabada ? tono(previas + 1) : cfg.calor ? tono(previas) : resaltarCorte ? COLOR.ahora : 0xe2e6e9);
      if (cfg.calor && !acabada && ahora) p.hecha.material.color.lerp(CALIENTE, proceso.g);
    }
    bruto.material.transparent = op === "OP-60";
    bruto.material.opacity = op === "OP-60" ? 0.32 : 1;
    bruto.material.depthWrite = op !== "OP-60";

    return { op, f, cuerpo, deStep, cfg, orden, familia };
  };
}

/** Vista de la pieza con el útil que la trabaja. `planta` es el modelo del turno con los sólidos de `piezas`. */
export function celdaPieza(raiz: T.Object3D, planta: Planta, maquinas: Record<string, T.Object3D>, fichas: Fichas) {
  const amarres = new Map<string, { grupo: T.Group; colocar: ReturnType<typeof utillaje> }>();
  function montar(id: string | null) {
    if (id && !amarres.has(id)) {
      const grupo = new T.Group();
      grupo.name = id;
      grupo.matrixAutoUpdate = false;
      amarres.set(id, { grupo, colocar: utillaje(grupo, maquinas[id], fichas[id], new T.Matrix4()) });
      raiz.add(grupo);
    }
    for (const [k, { grupo }] of amarres) grupo.visible = k === id;
    return id ? amarres.get(id) : undefined;
  }
  const modelos = planta.piezas;
  const representar = piezaEnCurso(raiz, planta);
  const util = new T.Group();
  util.name = "Herramienta";
  const acero = new T.MeshStandardMaterial({ color: 0x4d565e, metalness: 0.5, roughness: 0.35 });
  const cilindro = new T.CylinderGeometry(0.5, 0.5, 1, 40).translate(0, 0.5, 0);
  const [filo, porta, muela, placa] = [
    cilindro,
    cilindro,
    new T.CylinderGeometry(1, 1, 0.18, 56).rotateZ(Math.PI / 2),
    new T.ConeGeometry(0.06, 0.5, 4).rotateX(Math.PI).translate(0, 0.25, 0),
  ].map((geo) => { const m = new T.Mesh(geo, acero); util.add(m); return m; });
  const metal = new T.MeshStandardMaterial({ color: 0x9ca9b4, metalness: 0.65, roughness: 0.29 });
  const cono = new T.Mesh(new T.ConeGeometry(0.05, 1, 48).rotateX(Math.PI).translate(0, 0.5, 0), metal);
  util.add(cono);
  const carburo = new T.MeshStandardMaterial({ color: 0xe7a735, metalness: 0.55, roughness: 0.28 });
  function montarMalla(padre: T.Object3D, geo: T.BufferGeometry, material: T.Material, x: number, y: number, z: number) {
    const m = new T.Mesh(geo, material);
    m.position.set(x, y, z);
    padre.add(m);
    return m;
  }
  // Viruta y refrigeración ilustrativas durante el taladrado.
  const residuos = new T.Group();
  const chorro = new T.MeshStandardMaterial({ color: 0x9cdbec, transparent: true, opacity: 0.42 });
  const liquido = montarMalla(residuos, new T.CylinderGeometry(0.009, 0.016, 0.33, 8), chorro, 0, 0, 0);
  liquido.rotation.z = -Math.PI / 4;
  const rizo = new T.TorusGeometry(0.014, 0.003, 5, 12, 4.8);
  const virutas = Array.from({length: 7}, () => montarMalla(residuos, rizo, acero, 0, 0, 0));
  raiz.add(residuos);
  // Plato de tres garras y contrapunto. El eje de giro del cigüeñal es X.
  const torno = new T.Group();
  const plato = new T.Group();
  torno.add(plato);
  const axial = (r: number, largo: number) => new T.CylinderGeometry(r, r, largo, 64).rotateZ(Math.PI / 2);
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
    const radio = 0.16 + (garra as T.Mesh<T.BoxGeometry>).geometry.parameters.height / 2;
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
  // Un inductor por cada superficie que calienta a la vez una estación.
  const cobre = new T.MeshStandardMaterial({ color: 0xbd693d, metalness: 0.7, roughness: 0.32 });
  const aro = new T.TorusGeometry(0.41, 0.045, 12, 48).rotateY(Math.PI / 2);
  const inductores = Array.from({ length: 5 }, () => montarMalla(raiz, aro, cobre, 0, 0, 0));
  // Rodillos de la equilibradora bajo los apoyos extremos y disco de arrastre junto a la brida.
  const rodillos = new T.Group();
  for (const x of [-602, -110])
    for (const lado of [-1, 1]) montarMalla(rodillos, axial(0.21, 0.14), metal, (x - modelos.CIG.centro[0]) / 100, -0.44, 0.37 * lado);
  const arrastre = montarMalla(rodillos, axial(0.62, 0.18), acero, -3.75, 0, 0);
  raiz.add(luneta, rodillos);
  const husillo = new T.Group();
  for (const [radio, alto, y, acabado] of [
    [0.26, 0.13, 0.12, acero], [0.32, 0.06, 0.22, metal],
    [0.35, 0.38, 0.44, acero], [0.39, 0.07, 0.66, metal], [0.5, 0.68, 1.04, acero],
  ] as const) montarMalla(husillo, new T.CylinderGeometry(radio, radio, alto, 48), acabado, 0, y, 0);
  util.add(husillo);
  const dientes = new T.Group();
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4;
    montarMalla(dientes, new T.BoxGeometry(0.11, 0.09, 0.1), carburo, 0.45 * Math.cos(a), 0.04, -0.45 * Math.sin(a)).rotation.y = a;
  }
  const mango = montarMalla(util, new T.BoxGeometry(0.19, 1.1, 0.23), acero, 0, 0.66, 0);
  placa.material = carburo;
  porta.material = metal;
  // Corona de la fresadora, que rodea la pieza y corta por dentro.
  const corona = new T.Group();
  const perfil = [[1.72, -0.29], [2.15, -0.29], [2.15, 0.29], [1.72, 0.29], [1.72, -0.29]];
  montarMalla(corona, new T.LatheGeometry(perfil.map((p) => new T.Vector2(...p)), 64).rotateZ(Math.PI / 2), acero, 0, 0, 0);
  for (let k = 0; k < 16; k++) {
    const a = k * Math.PI / 8;
    montarMalla(corona, new T.BoxGeometry(0.38, 0.1, 0.14), carburo, 0, 1.7 * Math.cos(a), 1.7 * Math.sin(a)).rotation.x = a;
  }
  util.add(corona);
  const cubo = montarMalla(util, axial(0.18, 0.34), metal, 0, 0, 0);
  const cabezal = new T.Group();
  montarMalla(cabezal, axial(0.115, 0.5), metal, 0.32, 0, 0);
  montarMalla(cabezal, new T.BoxGeometry(0.32, 0.8, 0.38), acero, 0.57, 0.32, 0);
  montarMalla(cabezal, new T.BoxGeometry(0.55, 0.22, 0.5), metal, 0.57, 0.83, 0);
  util.add(cabezal);
  muela.material = new T.MeshStandardMaterial({ color: 0x83776a, roughness: 0.89 });
  util.add(dientes);
  raiz.add(util, torno);

  // Dibuja el útil de la operación con la punta, o el centro si es redondo, en `lugar`.
  function util3d(op: string, lugar: T.Vector3, hacia: T.Vector3, largo: number, vueltas: number) {
    const { fresa, radio } = UTILES[op];
    husillo.visible = filo.visible = porta.visible = !!fresa;
    muela.visible = cubo.visible = cabezal.visible = (radio ?? 0) > 0;
    corona.visible = (radio ?? 0) < 0;
    placa.visible = mango.visible = !fresa && !radio;
    corona.rotation.x = 2 * Math.PI * vueltas;
    muela.scale.set(1, (radio ?? 1) / 100, (radio ?? 1) / 100);
    cabezal.rotation.y = lugar.x > 0 ? Math.PI : 0;
    const d = (fresa ?? 0) / 100;
    dientes.visible = d >= 0.63;
    dientes.scale.set(d, Math.min(1, d), d);
    dientes.rotation.y = 2 * Math.PI * vueltas;
    filo.scale.set(d, (dientes.visible ? 0.28 : 0.65) + largo / 100, d);
    porta.scale.set(Math.max(0.35, d * 0.6), 1.2, Math.max(0.35, d * 0.6));
    cono.visible = op === "OP-110";
    cono.scale.y = modelos.CIG.broca!.punta / 100;
    filo.position.y = cono.visible ? cono.scale.y : 0;
    porta.position.y = filo.scale.y + filo.position.y;
    husillo.position.y = porta.position.y + 0.33;
    util.quaternion.setFromUnitVectors(ARRIBA, hacia);
    util.position.copy(lugar);
  }
  // Pieza y punta del útil, en mm con Z hacia arriba y el útil por encima. El amarre de la culata es el de la Lagun.
  function escenificar(op: string, proceso: Proceso, amarre: Ficha) {
    const { solido, a, b, u, A = 0, giro } = proceso,
      [de, hasta] = [a ?? b, b ?? a];
    if (amarre) {
      const { punta, pieza } = sobreAmarre(amarre, proceso);
      return { pieza, punta, centro: aplicar(pieza, solido.centro) };
    }
    const centro = [solido.centro[0], 0, 0],
      pieza = giroX(A + 360 * giro);
    if (!de?.p && !(UTILES[op].giro && de)) return { pieza, centro };
    if (de.p) {
      const eje = [de, hasta].map((e) => new T.Vector3(...aplicar(giroX(e!.A!), e!.eje!)));
      return { pieza, centro, punta: apuntar(proceso, (e) => aplicar(giroX(e.A!), e.p!)), eje: eje[0].lerp(eje[1], u).normalize() };
    }
    const [x, z] = [de, hasta!]
      .map((e) => {
        const [, traves, hacia] = aplicar(pieza, e.rasgo.centro);
        return [e.x!, separacion(e, UTILES[op].radio ?? 0, hacia, traves, solido.libre_mm)];
      })
      .reduce((p, q) => p.map((v, i) => v + (q[i] - v) * u));
    return { pieza, centro, punta: [x, 0, z] };
  }

  return {
    /** Dibuja la fase `actual` y devuelve las superficies que se cortan, el total de la operación y su nombre. */
    actualizar(actual: Avance) {
      const proceso = procesoEn(planta, actual);
      const { op, f, cuerpo, deStep, cfg, orden, familia } = representar(actual, proceso);
      const id = proceso && AMARRE[op] && "amarre-culata-" + AMARRE[op],
        soporte = montar(id),
        amarre = fichas[id!];
      const { pieza, centro, punta, eje } = proceso
        ? escenificar(op, proceso, amarre)
        : { pieza: giroX(0), centro: modelos[familia].centro };
      const base = estudio(centro);
      cuerpo.matrix.copy(base).multiply(new T.Matrix4().fromArray(pieza)).multiply(deStep);
      cuerpo.matrixWorldNeedsUpdate = true;
      if (soporte) {
        soporte.grupo.matrix.copy(base);
        soporte.grupo.matrixWorldNeedsUpdate = true;
        soporte.colocar(posesDe(amarre, { indexado: indexado(amarre, proceso) }));
      }

      const trabaja = f > 0 && f < 1;
      const angulo = ((proceso?.A ?? 0) * Math.PI) / 180 + 2 * Math.PI * (proceso?.giro ?? 0);
      torno.visible = CON_PLATO.test(op);
      opuesto.visible = CON_OTRO_PLATO.test(op);
      contrapunto.visible = !opuesto.visible;
      rodillos.visible = op === "OP-130";
      plato.rotation.x = opuesto.rotation.x = arrastre.rotation.x = angulo;
      util.visible = trabaja && !!punta;
      if (util.visible && proceso && punta) {
        const lugar = new T.Vector3(...punta).applyMatrix4(base);
        util3d(op, lugar, eje ? eje.applyAxisAngle(LARGO, -Math.PI / 2) : ARRIBA, (proceso.a ?? proceso.b)!.rasgo.largo, proceso.vueltas_util);
      }
      luneta.visible = CON_LUNETA.test(op) && !(util.visible && Math.abs(util.position.x - apoyo) <= 0.25);
      const { i = 0, hasta = 0, corta = false } = proceso ?? {};
      residuos.visible = corta && trabaja && !!proceso?.a &&
        (op === "OP-60" || op === "CUL-01.5G" || (op === "OP-110" &&
          proceso.g * modelos.CIG.broca!.recorrido < proceso.a.rasgo.largo + modelos.CIG.broca!.punta));
      if (residuos.visible && proceso?.a) {
        const r = proceso.a.rasgo;
        const mundo = base.clone().multiply(new T.Matrix4().fromArray(pieza));
        const salida = new T.Vector3(...r.eje).normalize();
        residuos.position.fromArray(r.centro).addScaledVector(salida, r.largo / 2).applyMatrix4(mundo);
        salida.transformDirection(mundo);
        liquido.visible = op !== "CUL-01.5G";
        if (op === "OP-60") {
          // Retorno por la boca del taladro con refrigeración interior.
          liquido.scale.y = 0.3;
          liquido.position.copy(salida).multiplyScalar(0.33 * 0.15);
          liquido.quaternion.setFromUnitVectors(ARRIBA, salida);
        } else {
          liquido.scale.y = 1;
          liquido.position.set(0.115, 0.118, 0);
          liquido.rotation.set(0, 0, -Math.PI / 4);
        }
        virutas.forEach((v, k) => {
          const u = (proceso.g * 6 + k / virutas.length) % 1;
          v.position.set(0, 0.05 + 0.29 * u - 0.7 * u * u, 0.14 * u * Math.sin(k * 4)).addScaledVector(salida, 0.2 * u);
          v.rotation.set(k, u * 14, u * 9);
        });
      }
      const calienta = [...orden.keys()].slice(i, hasta);
      inductores.forEach((aro_, k) => {
        aro_.visible = !!cfg.calor && trabaja && corta && k < calienta.length;
        if (aro_.visible) aro_.position.fromArray(calienta[k].centro).applyMatrix4(base);
      });
      return { op, corta: trabaja && corta ? [i + 1, hasta, orden.size] : null, trabaja: trabaja && orden.size > 0 };
    },
  };
}
