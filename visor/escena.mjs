import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { pendientes } from "./turno.mjs";
import { nave } from "./nave.mjs";

const cubo = new T.BoxGeometry();
function lote(padre, n, geo = cubo, color = 0xffffff) {
  const m = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ color }), n);
  padre.add(m);
  return m;
}
const matriz = new T.Matrix4();

function poner(m, i, x, y, z, w, h, d) {
  m.setMatrixAt(i, matriz.makeScale(w, h, d).setPosition(x, y, z));
}

export async function escena(canvas, modelo, glb, caras, catalogo, caminos, elegir) {
  const render = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  render.setPixelRatio(Math.min(1.5, devicePixelRatio));
  const mundo = new T.Scene(),
    planta = new T.Group();
  mundo.background = new T.Color(0xe4ebef);
  const luz = new T.DirectionalLight(0xfff9ed, 2.6);
  const lateral = new T.DirectionalLight(0xcce7ff, 1.2);
  lateral.position.set(6, 3, -4);
  const loader = new GLTFLoader();
  const [{ scene: tapa }, { scene: modelos }] = await Promise.all(
    [glb, catalogo].map((b) => loader.parseAsync(b, "")),
  );
  render.shadowMap.enabled = true;
  render.shadowMap.autoUpdate = false;
  luz.castShadow = true;
  luz.shadow.mapSize.set(2048, 2048);
  luz.shadow.normalBias = 0.035;
  luz.shadow.bias = -0.00015;
  mundo.add(luz.target);
  mundo.add(planta, tapa, luz, lateral, new T.HemisphereLight(0xffffff, 0xadc2db, 1.25));
  const mapa = nave(planta, modelo, modelos, caminos, canvas.parentElement);
  const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000);
  const control = new OrbitControls(cam, canvas);
  control.maxPolarAngle = Math.PI / 2;
  const pintar = () => render.render(mundo, cam);
  function proyectar() {
    pintar();
    for (const { p, label, ancho } of mapa.rotulos) {
      label.hidden =
        !planta.visible || cerca || (ancho * cam.zoom * canvas.clientWidth) / (cam.right * 2) < 50;
      if (!label.hidden) {
        const punto = p.clone().project(cam);
        label.style.left = (punto.x + 1) * 50 + "%";
        label.style.top = (1 - punto.y) * 50 + "%";
      }
    }
  }
  control.addEventListener("change", proyectar);
  let detalle = false,
    escala = 75,
    ancho = 109,
    cerca = false;
  function ajustar() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight,
      aspecto = w / h;
    render.setSize(w, h, false);
    cam.top = Math.max(escala, ancho / aspecto);
    cam.bottom = -cam.top;
    cam.right = cam.top * aspecto;
    cam.left = -cam.right;
    cam.updateProjectionMatrix();
    proyectar();
  }
  new ResizeObserver(ajustar).observe(canvas);
  function vista(modo, j) {
    detalle = modo === "tapa" || modo === "demo";
    tapa.visible = detalle;
    planta.visible = !detalle;
    const piso = ["baja", "oficina2", "oficina3"].indexOf(modo);
    mapa.pisos.forEach((g, i) => (g.visible = piso < 0 || i <= piso));
    cerca = modo === "foco" || piso >= 0;
    const p = mapa.posiciones[j];
    const objetivo = control.target;
    objetivo.set(0, detalle ? 0.5 : 0, 0);
    [escala, ancho] = detalle ? [2.45, 4.6] : [75, 109];
    if (modo === "foco") {
      objetivo.set(p.a, 1.65, p.z + 0.5);
      escala = Math.max(2.6, p.dx * 0.47);
      ancho = escala * 1.35;
    } else if (piso >= 0) {
      objetivo.set(72, piso * 3.55, piso ? 36.6 : 44.6);
      escala = piso ? 13 : 19;
      ancho = 22;
    }
    cam.zoom = 1;
    cam.position
      .set(
        ...(modo === "plano"
          ? [0, 240, 0.001]
          : detalle
            ? [-2, 7, 5]
            : modo === "foco"
              ? [2, 4, 10]
              : piso >= 0
                ? [4, 38, 25]
                : [30, 230, 127]),
      )
      .add(objetivo);
    const radio = cerca ? ancho * 1.45 : 128;
    luz.position.set(-80, 165, 65).add(objetivo);
    luz.target.position.copy(objetivo);
    Object.assign(luz.shadow.camera, { left: -radio, right: radio, top: radio, bottom: -radio });
    luz.shadow.camera.updateProjectionMatrix();
    render.shadowMap.needsUpdate = true;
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
    const hit = ray.intersectObject(mapa.baldosas)[0];
    if (hit) elegir(hit.instanceId);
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

  return {
    vista,
    planta(...args) {
      const personal = mapa.actualizar(...args);
      pintar();
      return personal;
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
