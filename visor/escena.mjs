import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { nave } from "./nave.mjs";
import { celdaPieza } from "./pieza.mjs";
import { celdaTapa } from "./tapa.mjs";

export async function escena(canvas, modelo, { glb, caras, piezas, catalogo, ...planos }, elegir) {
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
  const mapa = nave(planta, modelo, modelos, { ...planos, maquinas }, canvas.parentElement);
  const orto = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 1000),
    perspectiva = new T.PerspectiveCamera(35, 1, 0.1, 400);
  let cam = orto;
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
    orto.top = Math.max(escala, ancho / aspecto);
    orto.bottom = -orto.top;
    orto.right = orto.top * aspecto;
    orto.left = -orto.right;
    perspectiva.aspect = aspecto;
    cam.updateProjectionMatrix();
    proyectar();
  }
  new ResizeObserver(ajustar).observe(canvas);
  function vista(modo, j) {
    detalle = modo === "pieza";
    tapa.visible = suelta.visible = false;
    planta.visible = !detalle;
    const piso = ["baja", "oficina2", "oficina3"].indexOf(modo);
    mapa.pisos.forEach((g, i) => (g.visible = piso < 0 || i <= piso));
    const foco = modo === "foco";
    cerca = foco || piso >= 0;
    cam = control.object = foco ? perspectiva : orto;
    const p = mapa.posiciones[j];
    const objetivo = control.target;
    objetivo.set(0, 0, 0);
    [escala, ancho] = [75, 109];
    // De frente y algo por encima, a la distancia que encuadra la máquina entera.
    const vuelta = new T.Vector3(-0.45, 0.4, 1).normalize();
    if (foco) {
      objetivo.copy(p.centro);
      ancho = Math.hypot(p.tam.x, p.tam.y, p.tam.z) / 2;
      vuelta.transformDirection(p.base).multiplyScalar(ancho * 3.1);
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
            : foco
              ? vuelta.toArray()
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
  const celda = celdaTapa(tapa, modelo.tapa, caras);
  const taller = celdaPieza(suelta, piezas);
  // La culata y el cigüeñal son más largos que la tapa y quedan centrados en el origen.
  function mostrar(grupo) {
    if (grupo.visible) return;
    tapa.visible = grupo === tapa;
    suelta.visible = grupo === suelta;
    [escala, ancho] = tapa.visible ? [2.45, 4.6] : [2.6, 4.4];
    control.target.y = tapa.visible ? 0.5 : 0;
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
    const hit = ray.intersectObject(mapa.volumenes)[0];
    if (hit) elegir(hit.instanceId);
  });
  return {
    vista,
    planta(...args) {
      const personal = mapa.actualizar(...args);
      render.shadowMap.needsUpdate ||= cerca;
      pintar();
      return personal;
    },
    vacio() {
      tapa.visible = suelta.visible = false;
      pintar();
    },
    tapa(...args) {
      mostrar(tapa);
      const volumen = celda.actualizar(...args);
      pintar();
      return volumen;
    },
    pieza(...args) {
      mostrar(suelta);
      const pasada = taller.actualizar(...args);
      pintar();
      return pasada;
    },
  };
}
