import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clave, pendientes } from "./turno.mjs";

export const colores = {
  libre: 0x8191a0,
  fases: 0x008578,
  manual: 0x2274c9,
  esperas_personal: 0xf2ae35,
  bloqueos: 0xed673b,
  incidentes: 0xb33961,
};
export const estado = (e) => (!e ? "libre" : e.tipo === "fases" && e.persona != null ? "manual" : e.tipo);

const cubo = new T.BoxGeometry();
function lote(padre, n, geo = cubo, color = 0xffffff) {
  const m = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ color }), n);
  padre.add(m);
  return m;
}
const matriz = new T.Matrix4(),
  tono = new T.Color();
function poner(m, i, x, y, z, w, h, d, c) {
  m.setMatrixAt(i, matriz.makeScale(w, h, d).setPosition(x, y, z));
  if (c != null) m.setColorAt(i, tono.setHex(c));
}

function nave(grupo, { plano, unidades, flota }, contenedor) {
  const elementos = plano.elementos;
  const suelo = lote(grupo, elementos.length);
  const maquinas = lote(grupo, unidades.length);
  const cabinas = lote(grupo, unidades.length * 3);
  const puntos = new Map(),
    posiciones = [],
    rotulos = [];
  const paleta = {
    prod: 0xc2d0d5,
    aisle: 0x94a9b5,
    wip: 0xf9cd7e,
    warehouse: 0xa7bebf,
    quarantine: 0xe7a6a5,
    reserve: 0xe3e6e5,
  };
  for (const [i, b] of elementos.entries()) {
    const { x_m: x, y_m: y, ancho_m: w, alto_m: h } = b;
    const p = new T.Vector3(x + w / 2 - plano.largo_m / 2, 0, plano.ancho_m / 2 - y - h / 2);
    puntos.set(b.canonical_id, p);
    poner(suelo, i, p.x, -0.16, p.z, w - 0.06, 0.3, h - 0.06, paleta[b.categoria] ?? 0xcad3da);
    const ids = unidades.flatMap((u, j) => (u.bloque === b.id ? [j] : []));
    if (ids.length || b.categoria === "warehouse") {
      const label = document.createElement("span");
      label.textContent = b.id;
      contenedor.append(label);
      rotulos.push({ p: p.clone().setY(3), label, ancho: w });
    }
    if (!ids.length) continue;
    const nx = Math.max(1, Math.min(ids.length, Math.round(Math.sqrt((ids.length * w) / h))));
    const dx = w / nx,
      dy = h / Math.ceil(ids.length / nx);
    ids.forEach((j, k) => {
      const a = p.x - w / 2 + dx * (0.5 + (k % nx)),
        z = p.z + h / 2 - dy * (0.5 + Math.floor(k / nx));
      posiciones[j] = [a, z, dx, dy];
      poner(maquinas, j, a, 1, z, dx * 0.86, 2, dy * 0.82, colores.libre);
      poner(cabinas, 3 * j, a, 2.1, z, dx * 0.72, 0.25, dy * 0.64, 0xf5f8fa);
      poner(cabinas, 3 * j + 1, a, 2.26, z, dx * 0.6, 0.2, dy * 0.49, 0x354858);
      poner(cabinas, 3 * j + 2, a, 2.4, z, dx * 0.51, 0.14, dy * 0.39, colores.libre);
    });
  }
  const marca = lote(grupo, 1);
  marca.frustumCulled = false;
  const personas = lote(grupo, unidades.length, new T.CylinderGeometry(0.45, 0.45, 1.9, 10), 0xffe6aa);
  const vehiculos = lote(
    grupo,
    Object.values(flota).reduce((a, b) => a + b),
    cubo,
    0x243b59,
  );
  vehiculos.frustumCulled = personas.frustumCulled = false;
  const punto = (s) => puntos.get(s.split(":")[0].replace(/^OP-(60|110)$/, "OP-60-110"));
  return {
    maquinas,
    cabinas,
    rotulos,
    actualizar(ocupadas, viajes, t, seleccion) {
      let n = 0,
        v = 0;
      unidades.forEach((u, j) => {
        const e = ocupadas.get(clave(u)),
          c = tono.setHex(colores[estado(e)]);
        maquinas.setColorAt(j, c);
        cabinas.setColorAt(3 * j + 2, c);
        const [a, z, w, h] = posiciones[j];
        if (e?.persona != null) poner(personas, n++, a, 1, z + h * 0.45, 1, 1, 1);
        if (j === seleccion) poner(marca, 0, a, 0.07, z, w * 0.99, 0.1, h * 0.99, 0xff9d12);
      });
      for (const e of viajes) {
        const a = punto(e.origen),
          b = punto(e.destino);
        if (!a || !b || t < e.recogida_s || t >= e.entrega_s) continue;
        const f = (t - e.recogida_s) / (e.entrega_s - e.recogida_s);
        poner(vehiculos, v++, a.x + (b.x - a.x) * f, 3.2, a.z + (b.z - a.z) * f, 2.1, 1.1, 1.4);
      }
      vehiculos.count = v;
      personas.count = n;
      for (const m of [maquinas, cabinas, marca]) m.instanceColor.needsUpdate = true;
      for (const m of [personas, vehiculos, marca]) m.instanceMatrix.needsUpdate = true;
    },
  };
}

export async function escena(canvas, modelo, glb, caras, elegir) {
  const render = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  render.setPixelRatio(Math.min(1.5, devicePixelRatio));
  const mundo = new T.Scene(),
    planta = new T.Group();
  mundo.background = new T.Color(0xe4ebef);
  const luz = new T.DirectionalLight(0xfff9ed, 2.6);
  luz.position.set(-5, 9, 4);
  const lateral = new T.DirectionalLight(0xcce7ff, 1.8);
  lateral.position.set(6, 3, -4);
  const { scene: tapa } = await new GLTFLoader().parseAsync(glb, "");
  mundo.add(planta, tapa, luz, lateral, new T.HemisphereLight(0xffffff, 0xadc2db, 1.7));
  const mapa = nave(planta, modelo, canvas.parentElement);
  const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000);
  const control = new OrbitControls(cam, canvas);
  control.maxPolarAngle = Math.PI / 2;
  const pintar = () => render.render(mundo, cam);
  function proyectar() {
    pintar();
    for (const { p, label, ancho } of mapa.rotulos) {
      label.hidden = !planta.visible || (ancho * cam.zoom * canvas.clientWidth) / (cam.right * 2) < 50;
      if (!label.hidden) {
        const punto = p.clone().project(cam);
        label.style.left = (punto.x + 1) * 50 + "%";
        label.style.top = (1 - punto.y) * 50 + "%";
      }
    }
  }
  control.addEventListener("change", proyectar);
  let detalle = false;
  function ajustar() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight,
      aspecto = w / h;
    render.setSize(w, h, false);
    cam.top = Math.max(detalle ? 2.45 : 75, (detalle ? 4.6 : 109) / aspecto);
    cam.bottom = -cam.top;
    cam.right = cam.top * aspecto;
    cam.left = -cam.right;
    cam.updateProjectionMatrix();
    proyectar();
  }
  new ResizeObserver(ajustar).observe(canvas);
  function vista(celda, cenital = false) {
    detalle = celda;
    tapa.visible = celda;
    planta.visible = !celda;
    control.target.set(0, celda ? 0.5 : 0, 0);
    cam.zoom = 1;
    cam.position.set(...(cenital ? [0, 240, 0.001] : celda ? [-2, 7, 5] : [30, 230, 127]));
    control.update();
    ajustar();
  }
  const ray = new T.Raycaster();
  let inicio;
  canvas.addEventListener("pointerdown", (e) => (inicio = [e.clientX, e.clientY]));
  canvas.addEventListener("click", (e) => {
    if (detalle || !inicio || Math.hypot(e.clientX - inicio[0], e.clientY - inicio[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(
      { x: (2 * (e.clientX - r.left)) / r.width - 1, y: 1 - (2 * (e.clientY - r.top)) / r.height },
      cam,
    );
    const hit = ray.intersectObjects([mapa.maquinas, mapa.cabinas])[0];
    if (hit) elegir(hit.object === mapa.maquinas ? hit.instanceId : Math.floor(hit.instanceId / 3));
  });
  const fresa = tapa.getObjectByName("Fresa");
  const origen = fresa.position.clone();
  const r = modelo.tapa;
  const [x0, y0] = r.rectas[0][0];
  // La escena de estudio usa 0,01 unidades por mm. glTF lleva Z de Blender a Y.
  const sitio = ([x, y]) => [origen.x + (x - x0) / 100, origen.z + (y - y0) / 100];
  const junta = lote(tapa, caras.length / 4, cubo, 0x138787);
  const alto = r.fresa.ap_mm / 100;
  for (let j = 0; j < caras.length; j += 4)
    poner(junta, j / 4, caras[j], caras[j + 2] + alto / 2, -caras[j + 1], 0.008, alto, 0.008);
  const ejes = lote(tapa, r.ejes.length, new T.TorusGeometry(0.082, 0.014, 6, 32), 0xf19a18);
  r.ejes.forEach((xy, i) => {
    const [x, z] = sitio(xy);
    ejes.setMatrixAt(i, matriz.makeRotationX(Math.PI / 2).setPosition(x, origen.y + 0.03, z));
  });
  vista(false);
  return {
    vista,
    planta(...args) {
      mapa.actualizar(...args);
      pintar();
    },
    detalle(t, pose) {
      fresa.visible = junta.visible = !!pose;
      ejes.visible = !pose;
      if (pose) {
        const [x, z] = sitio(pose.xy);
        fresa.position.set(x, origen.y, z);
        fresa.rotation.y = (t * r.fresa.n_rpm * Math.PI) / 30;
        junta.count = pendientes(caras, t);
      }
      pintar();
      return ((caras.length / 4 - junta.count) * 0.8 ** 2 * r.fresa.ap_mm) / 1000;
    },
  };
}
