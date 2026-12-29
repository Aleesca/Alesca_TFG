import type { Modelo } from "./datos.mjs";
import type { Planos } from "./nave.mjs";
interface Recursos extends Omit<Planos, "maquinas"> {
  glb: ArrayBuffer; caras: Float32Array; solidos: Uint8Array; catalogo: ArrayBuffer;
  maquinas: Record<string, ArrayBuffer>;
}
import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { camara, nave } from "./nave.mjs";
import { celdaPieza } from "./pieza.mjs";
import { piezas } from "./proceso.mjs";
import { celdaTapa } from "./tapa.mjs";

export async function escena(canvas: HTMLCanvasElement, modelo: Modelo, { glb, caras, solidos, catalogo, ...planos }: Recursos, elegir: (i: number) => void) {
  const render = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  render.setPixelRatio(Math.min(1.5, devicePixelRatio));
  const mundo = new T.Scene(),
    planta = new T.Group(),
    suelta = new T.Group();
  mundo.background = new T.Color(0xe4ebef);
  const luz = new T.DirectionalLight(0xfff9ed, 1.7);
  const lateral = new T.DirectionalLight(0xcce7ff, 0.4);
  lateral.position.set(6, 3, -4);
  const loader = new GLTFLoader();
  const [{ scene: tapa }, { scene: modelos }] = await Promise.all(
    [glb, catalogo].map((b) => loader.parseAsync(b, "")),
  );
  const ids = Object.keys(planos.maquinas);
  const escenas = await Promise.all(ids.map((id) => loader.parseAsync(planos.maquinas[id], "")));
  const maquinas = Object.fromEntries(ids.map((id, i) => [id, escenas[i].scene]));
  const pmrem = new T.PMREMGenerator(render);
  mundo.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  mundo.environmentIntensity = 0.5;
  pmrem.dispose();
  render.shadowMap.enabled = true;
  render.shadowMap.autoUpdate = false;
  luz.castShadow = true;
  luz.shadow.mapSize.set(2048, 2048);
  luz.shadow.normalBias = 0.035;
  luz.shadow.bias = -0.00015;
  mundo.add(luz.target);
  mundo.add(planta, tapa, suelta, luz, lateral, new T.HemisphereLight(0xffffff, 0xadc2db, 0.35));
  const conPiezas = { ...modelo, piezas: piezas(solidos) };
  const mapa = nave(planta, conPiezas, modelos, { ...planos, maquinas }, (texto) => {
    const label = document.createElement("span");
    label.className = "rotulo";
    label.textContent = texto;
    canvas.parentElement!.append(label);
    return label;
  });
  const orto = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000),
    perspectiva = new T.PerspectiveCamera(35, 1, 0.1, 400);
  let cam: T.OrthographicCamera | T.PerspectiveCamera = orto;
  const control = new OrbitControls<T.PerspectiveCamera | T.OrthographicCamera>(cam, canvas);
  control.maxPolarAngle = Math.PI / 2;
  const pintar = () => render.render(mundo, cam);
  function proyectar() {
    pintar();
    for (const { p, label, ancho } of mapa.rotulos) {
      label.hidden =
        !planta.visible || cerca || (ancho * cam.zoom * canvas.clientWidth) / (orto.right * 2) < 50;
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
    orto.top = Math.max(escala, ancho / aspecto);
    orto.bottom = -orto.top;
    orto.right = orto.top * aspecto;
    orto.left = -orto.right;
    perspectiva.aspect = aspecto;
    cam.updateProjectionMatrix();
    proyectar();
  }
  new ResizeObserver(ajustar).observe(canvas);
  function vista(modo: string, j: number) {
    detalle = modo === "pieza";
    tapa.visible = suelta.visible = false;
    planta.visible = !detalle;
    const p = mapa.posiciones[j];
    const { orto: plana, piso, ...encuadre } = camara(modo, p, p.operaciones.includes("TAP-01"), modelo.plano);
    mapa.pisos.forEach((g, i) => (g.visible = piso < 0 || i <= piso));
    cerca = !plana || piso >= 0;
    cam = control.object = plana ? orto : perspectiva;
    const objetivo = control.target;
    objetivo.fromArray(encuadre.objetivo);
    if ("escala" in encuadre) ({ escala, ancho } = encuadre);
    cam.zoom = 1;
    cam.position.fromArray(encuadre.desde).add(objetivo);
    const radio = cerca ? ancho * 1.45 : 128;
    luz.position.set(-80, 165, 65).add(objetivo);
    luz.target.position.copy(objetivo);
    Object.assign(luz.shadow.camera, { left: -radio, right: radio, top: radio, bottom: -radio });
    luz.shadow.camera.updateProjectionMatrix();
    render.shadowMap.needsUpdate = true;
    control.update();
    ajustar();
  }
  const celda = celdaTapa(tapa, modelo, planos.fichas, caras, maquinas["amarre-tapa"]);
  const taller = celdaPieza(suelta, conPiezas, maquinas, planos.fichas);
  function mostrar(grupo: T.Object3D) {
    if (grupo.visible) return;
    tapa.visible = grupo === tapa;
    suelta.visible = grupo === suelta;
  }
  const ray = new T.Raycaster();
  let inicio: number[] | undefined;
  canvas.addEventListener("pointerdown", (e) => (inicio = [e.clientX, e.clientY]));
  canvas.addEventListener("click", (e) => {
    if (detalle || !inicio || Math.hypot(e.clientX - inicio[0], e.clientY - inicio[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(
      new T.Vector2((2 * (e.clientX - r.left)) / r.width - 1, 1 - (2 * (e.clientY - r.top)) / r.height),
      cam,
    );
    const hit = ray.intersectObject(mapa.volumenes)[0];
    if (hit) elegir(hit.instanceId!);
  });
  return {
    vista,
    conCarcasa: mapa.conCarcasa,
    planta(...args: Parameters<typeof mapa.actualizar>) {
      const lectura = mapa.actualizar(...args);
      render.shadowMap.needsUpdate ||= cerca;
      pintar();
      return lectura;
    },
    vacio() {
      tapa.visible = suelta.visible = false;
      pintar();
    },
    tapa(...args: Parameters<typeof celda.actualizar>) {
      mostrar(tapa);
      const lectura = celda.actualizar(...args);
      pintar();
      return lectura;
    },
    pieza(...args: Parameters<typeof taller.actualizar>) {
      mostrar(suelta);
      const pasada = taller.actualizar(...args);
      pintar();
      return pasada;
    },
  };
}
