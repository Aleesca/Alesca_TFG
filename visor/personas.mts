import type { Milimetros, Metros } from "./datos.mjs";
export interface Postura {
  sitio: number[]; pies: number[][]; manos: Milimetros[][]; mira?: Milimetros[];
  alto?: Milimetros; inclina?: number;
}
interface Ropa { pantalon: number; camisa: number; manos: number; calzado: number; manga?: number; chaleco?: number; gorra?: number; pelo?: number }
type Acabado = [color: number, posicion?: number[], escala?: number[]];
// Figura articulada en trece partes rígidas. La postura sale de dónde están los pies y las manos, sin animación grabada.
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

export const PARTES = [
  "pelvis",
  "torso",
  "cabeza",
  "brazo_i",
  "antebrazo_i",
  "brazo_d",
  "antebrazo_d",
  "muslo_i",
  "pierna_i",
  "pie_i",
  "muslo_d",
  "pierna_d",
  "pie_d",
];
// Medidas del cuerpo en metros, para una persona de 1,76 m. La mano se mide hasta el centro del agarre.
const CADERA = 0.885,
  ANCHO_CADERA = 0.095,
  CINTURA = 0.09,
  HOMBRO = 0.44,
  ANCHO_HOMBRO = 0.2,
  CUELLO = 0.52,
  BRAZO = 0.3,
  ANTEBRAZO = 0.33,
  MUSLO = 0.42,
  PIERNA = 0.4,
  TOBILLO = 0.08;
export const ALCANCE = BRAZO + ANTEBRAZO;
// A partir de aquí la persona se inclina en vez de estirar el brazo.
const COMODO = 0.92 * ALCANCE;
const PASO_CORTO_MM = 450;
const LADOS = [1, -1];

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const X = V(1, 0, 0),
  Y = V(0, 1, 0);
// De milímetros del puesto, con Z hacia arriba, a metros con Y hacia arriba.
const enMetros = ([x, y, z = 0]: Milimetros[]) => V(x / 1000, z / 1000, -y / 1000);
const acotar = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

// Punto fijo al cuerpo: izquierda, frente y altura en mm. `giro` es 0 cuando mira hacia +Y.
export function delCuerpo([x, y, giro]: number[], [izquierda, frente, z]: Milimetros[]) {
  const g = (giro * Math.PI) / 180,
    [c, s] = [Math.cos(g), Math.sin(g)];
  return [x - izquierda * c - frente * s, y - izquierda * s + frente * c, z];
}

export const pisar = (sitio: number[], lado: number) => [
  ...delCuerpo(sitio, [lado * 110, 0, 0]),
  sitio[2],
];
export const pasoCorto = (a: number[], b: number[], u: number) => a.map((v, i) => v + (b[i] - v) * u);

// Pies al pasar de un sitio a otro. Cada pie se queda clavado entre dos apoyos y nunca resbala.
export function pasos(a: number[], b: number[], u: number) {
  const largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const n = Math.ceil(
    Math.max(largo / PASO_CORTO_MM, Math.abs(b[2] - a[2]) / 60),
  );
  if (!n) return LADOS.map((lado) => pisar(a, lado));
  return apoyos(Math.max(2, n), u, (f, lado) =>
    pisar(pasoCorto(a, b, f), lado),
  );
}
// Reparte `n` pasos alternos sobre un recorrido. `huella` da el apoyo de cada pie en una fracción.
export function apoyos(n: number, u: number, huella: (f: number, lado: number) => number[]) {
  const k = Math.min(n - 1, Math.floor(u * n)),
    f = u * n - k;
  const cae = (j: number) => (j <= 0 ? 0 : Math.min(1, (j + 0.5) / (n - 0.5)));
  return LADOS.map((lado, i) => {
    // El pie derecho sale primero. `ultimo` es el paso con el que pisó donde está.
    const mueve = k % 2 !== i;
    const ultimo = mueve ? k - 1 : k;
    const desde = huella(cae(ultimo), lado);
    if (!mueve) return desde;
    const v = f * f * (3 - 2 * f);
    const p = pasoCorto(desde, huella(cae(k + 1), lado), v);
    p[2] += 70 * Math.sin(Math.PI * f);
    return p;
  });
}

// Matriz de un hueso que cuelga de `a` y acaba en `b`. `lateral` fija hacia dónde mira.
function hueso(a: T.Vector3, b: T.Vector3, lateral: T.Vector3) {
  const y = a.clone().sub(b).normalize();
  const z = lateral.clone().cross(y).normalize();
  return new T.Matrix4().makeBasis(y.clone().cross(z), y, z).setPosition(a);
}
// Codo o rodilla por trigonometría. `guia` es el lado hacia el que se dobla.
function articular(a: T.Vector3, meta: T.Vector3, largo1: Metros, largo2: Metros, guia: T.Vector3, signo: number) {
  const linea = meta.clone().sub(a);
  const d = acotar(linea.length(), 0.12, (largo1 + largo2) * 0.9999);
  linea.normalize();
  const lateral = linea.clone().cross(guia).multiplyScalar(signo).normalize();
  const afuera = linea.clone().cross(lateral).normalize();
  if (afuera.dot(guia) < 0) afuera.negate();
  const cerca = (largo1 ** 2 - largo2 ** 2 + d ** 2) / (2 * d);
  const media = a
    .clone()
    .addScaledVector(linea, cerca)
    .addScaledVector(afuera, Math.sqrt(Math.max(0, largo1 ** 2 - cerca ** 2)));
  const fin = a.clone().addScaledVector(linea, d);
  return { fin, partes: [hueso(a, media, lateral), hueso(media, fin, lateral)] };
}

/**
 * Matrices de las trece partes, en metros y en el orden de PARTES.
 * `sitio` es [x, y, giro]; `pies`, dos apoyos [x, y, z, giro]; `manos` y `mira`, puntos del puesto en mm.
 * `alto` baja la cadera para sentarse e `inclina` es la inclinación mínima del tronco en grados.
 */
export function esqueleto({ sitio, pies, manos, mira, alto, inclina = 0 }: Postura) {
  const rumbo = Math.PI + (sitio[2] * Math.PI) / 180;
  const cuerpo = new T.Quaternion().setFromAxisAngle(Y, rumbo);
  const frente = V(0, 0, 1).applyQuaternion(cuerpo);
  const suelo = enMetros(sitio.slice(0, 2));
  const metas = manos.map(enMetros);
  const tobillos = pies.map((p) => enMetros(p).setY(p[2] / 1000 + TOBILLO));

  // Para alcanzar algo bajo dobla también las rodillas.
  const bajo = Math.min(...metas.map((m) => m.y));
  let altura = alto ? alto / 1000 : CADERA - acotar(0.6 * (0.78 - bajo), 0, 0.3);
  const largoPierna = (MUSLO + PIERNA) * 0.998;
  if (!alto)
    LADOS.forEach((lado, i) => {
      const c = V(lado * ANCHO_CADERA).applyQuaternion(cuerpo).add(suelo);
      const separa = Math.hypot(c.x - tobillos[i].x, c.z - tobillos[i].z);
      const tope = tobillos[i].y + Math.sqrt(largoPierna ** 2 - Math.min(separa, 0.5) ** 2);
      altura = Math.min(altura, Math.max(tope, CADERA - 0.05));
    });

  // El tronco gira hacia las manos y se inclina lo justo para que lleguen las dos.
  const medio = metas[0].clone().add(metas[1]).multiplyScalar(0.5).sub(suelo);
  medio.applyQuaternion(cuerpo.clone().invert());
  const vuelta = acotar(Math.atan2(medio.x, Math.abs(medio.z) + 0.35), -0.6, 0.6);
  const tronco = (angulo: number) => {
    const giro = cuerpo
      .clone()
      .multiply(new T.Quaternion().setFromAxisAngle(Y, vuelta))
      .multiply(new T.Quaternion().setFromAxisAngle(X, angulo));
    const cadera = suelo
      .clone()
      .setY(altura)
      .addScaledVector(frente, alto ? 0 : -0.12 * Math.sin(angulo));
    const cintura = cadera.clone().addScaledVector(Y, CINTURA);
    const hombros = LADOS.map((lado) =>
      V(lado * ANCHO_HOMBRO, HOMBRO).applyQuaternion(giro).add(cintura),
    );
    const falta = Math.max(...hombros.map((h, i) => h.distanceTo(metas[i]))) - COMODO;
    return { giro, cadera, cintura, hombros, falta };
  };
  const minimo = (inclina * Math.PI) / 180;
  let angulo = minimo,
    mejor = tronco(minimo);
  for (let a = minimo; mejor.falta > 0 && a < 1.1; a += 0.05) {
    const t = tronco(a);
    if (t.falta >= mejor.falta) continue;
    [angulo, mejor] = [a, t];
  }
  if (angulo > minimo && mejor.falta <= 0) {
    let [menos, mas] = [angulo - 0.05, angulo];
    for (let i = 0; i < 12; i++) {
      const m = (menos + mas) / 2;
      if (tronco(m).falta > 0) menos = m;
      else mas = m;
    }
    mejor = tronco(mas);
  }
  const { giro, cadera, cintura, hombros } = mejor;
  const uno = V(1, 1, 1);
  const cuello = V(0, CUELLO).applyQuaternion(giro).add(cintura);

  // La cabeza mira a su punto sin girar más de lo que da el cuello.
  const ojos = cuello.clone().addScaledVector(Y, 0.13);
  const vista = (mira ? enMetros(mira) : ojos.clone().add(frente).addScaledVector(Y, -0.12)).sub(ojos);
  vista.applyQuaternion(cuerpo.clone().invert());
  const plano = Math.hypot(vista.x, vista.z);
  const cabeza = cuerpo
    .clone()
    .multiply(
      new T.Quaternion().setFromAxisAngle(Y, acotar(Math.atan2(vista.x, Math.max(vista.z, 0.05)), -1.2, 1.2)),
    )
    .multiply(
      new T.Quaternion().setFromAxisAngle(X, acotar(Math.atan2(-vista.y, plano), -0.5, 0.85)),
    );

  const brazos = LADOS.map((lado, i) => {
    const guia = V(lado * 0.25, -1, -0.6).applyQuaternion(cuerpo);
    return articular(hombros[i], metas[i], BRAZO, ANTEBRAZO, guia, 1).partes;
  });
  const piernas = LADOS.map((lado, i) => {
    const arriba = V(lado * ANCHO_CADERA).applyQuaternion(cuerpo).add(cadera);
    const rodilla = V(lado * 0.12, 0, 1).applyQuaternion(cuerpo);
    const { fin, partes } = articular(arriba, tobillos[i], MUSLO, PIERNA, rodilla, -1);
    // Si la pierna no llega, el pie se apoya en la punta.
    const talon = fin.y - tobillos[i].y;
    const pie = new T.Quaternion()
      .setFromAxisAngle(Y, Math.PI + (pies[i][3] * Math.PI) / 180)
      .multiply(new T.Quaternion().setFromAxisAngle(X, acotar(talon * 5 + pies[i][2] / 260, 0, 0.7)));
    return [...partes, new T.Matrix4().compose(fin, pie, uno)];
  });
  return [
    new T.Matrix4().compose(cadera, cuerpo, uno),
    new T.Matrix4().compose(cintura, giro, uno),
    new T.Matrix4().compose(cuello, cabeza, uno),
    ...brazos[0],
    ...brazos[1],
    ...piernas[0],
    ...piernas[1],
  ];
}

// Centro del agarre de cada mano, para comprobar el contacto con lo que toca.
export const agarres = (matrices: T.Matrix4[]) =>
  [4, 6].map((i) => V(0, -ANTEBRAZO).applyMatrix4(matrices[i]));

const PIEL = 0xd9a981;
const TALLER = {
  pantalon: 0x1b365d,
  camisa: 0x2a4f9c,
  manos: 0x334155,
  calzado: 0x131720,
  chaleco: 0xffae14,
  gorra: 0x17365c,
};
// La camisa va en blanco para darle a cada figura la suya. Lleva las mangas subidas.
export const OFICINA = { pantalon: 0x334155, camisa: 0xffffff, manga: PIEL, manos: PIEL, calzado: 0x1f2937 };
// Partes que llevan el color de la camisa.
export const CAMISA = new Set(["torso", "brazo_i", "brazo_d"]);
/** Geometría de cada parte con su color por vértice. Sin gorra lleva pelo, y sin chaleco, camisa. */
export function cuerpo(ropa: Ropa = TALLER) {
  const tono = new T.Color();
  function forma(geo: T.BufferGeometry, color: number, [x = 0, y = 0, z = 0]: number[] = [], [ex = 1, ey = 1, ez = 1]: number[] = []) {
    geo.scale(ex, ey, ez).translate(x, y, z);
    geo.deleteAttribute("uv");
    tono.setHex(color);
    const n = geo.attributes.position.count;
    geo.setAttribute(
      "color",
      new T.BufferAttribute(new Float32Array(3 * n).map((_, i) => tono.toArray()[i % 3]), 3),
    );
    return geo;
  }
  const tubo = (arriba: number, abajo: number, largo: number, color: number) =>
    forma(new T.CylinderGeometry(arriba, abajo, largo, 12), color, [0, -largo / 2]);
  const bola = (r: number, ...resto: Acabado) => forma(new T.SphereGeometry(r, 14, 10), ...resto);
  const caja = (medidas: number[], ...resto: Acabado) => forma(new T.BoxGeometry(...medidas), ...resto);
  const { pantalon, camisa, manga = camisa, manos, calzado, chaleco, gorra, pelo = 0x2d241e } = ropa;
  const busto = (radio: number, alto: number, y: number, color: number, fondo = 0.64) =>
    forma(new T.CylinderGeometry(radio, radio * 0.86, alto, 18), color, [0, y], [1, 1, fondo]);
  const partes: Record<string, T.BufferGeometry[]> = {
    pelvis: [
      bola(0.17, pantalon, [0, 0.015], [1, 0.72, 0.7]),
      forma(new T.CylinderGeometry(0.152, 0.158, 0.04, 16), 0x1f1916, [0, 0.095], [1, 1, 0.68]),
    ],
    torso: [
      busto(0.176, 0.4, 0.2, camisa),
      bola(0.178, camisa, [0, 0.4], [1.06, 0.42, 0.62]),
      forma(new T.CylinderGeometry(0.06, 0.085, 0.07, 12), camisa, [0, 0.49]),
    ],
    cabeza: [
      forma(new T.CylinderGeometry(0.052, 0.058, 0.12, 12), PIEL, [0, 0.01]),
      bola(0.118, PIEL, [0, 0.12, 0.005], [0.8, 1.06, 0.92]),
      bola(0.045, PIEL, [0, 0.045, 0.045], [1.1, 0.8, 1]),
      forma(new T.ConeGeometry(0.016, 0.04, 6).rotateX(Math.PI / 2), PIEL, [0, 0.105, 0.115]),
      ...LADOS.map((l) => bola(0.022, PIEL, [l * 0.095, 0.115, 0], [0.5, 1.2, 0.9])),
      bola(0.12, pelo, [0, 0.135, -0.018], [0.84, 0.98, 0.9]),
    ],
    brazo: [
      bola(0.064, camisa),
      tubo(0.054, 0.043, BRAZO, camisa),
      bola(0.045, camisa, [0, -BRAZO]),
    ],
    antebrazo: [
      tubo(0.043, 0.032, 0.25, manga),
      forma(new T.CylinderGeometry(0.038, 0.036, 0.05, 12), manos, [0, -0.255]),
      bola(0.05, manos, [0, -0.315, 0.004], [0.62, 1, 0.9]),
      bola(0.04, manos, [0, -0.365, 0.014], [0.55, 1.05, 0.95]),
      bola(0.018, manos, [0, -0.315, 0.05], [1, 1.9, 1]),
    ],
    muslo: [
      bola(0.085, pantalon, [0, -0.01]),
      tubo(0.084, 0.06, MUSLO, pantalon),
      bola(0.061, pantalon, [0, -MUSLO]),
    ],
    pierna: [tubo(0.058, 0.046, PIERNA - 0.02, pantalon)],
    pie: [
      forma(new T.CylinderGeometry(0.05, 0.052, 0.09, 12), calzado, [0, -0.02, -0.005]),
      forma(
        new T.CapsuleGeometry(0.046, 0.15, 4, 12).rotateX(Math.PI / 2),
        calzado,
        [0, -0.034, 0.055],
        [1.02, 0.86, 1],
      ),
      caja([0.098, 0.018, 0.25], 0x374151, [0, -0.071, 0.055]),
    ],
  };
  if (chaleco) {
    partes.torso.push(busto(0.186, 0.36, 0.21, chaleco, 0.68));
    for (const y of [0.1, 0.21]) partes.torso.push(busto(0.1872 - (0.21 - y) * 0.13, 0.035, y, 0xe8edf2, 0.688));
    // Los hombros del chaleco dejan fuera las mangas.
    partes.torso.push(bola(0.186, chaleco, [0, 0.392], [0.86, 0.46, 0.67]));
    for (const l of LADOS) partes.torso.push(caja([0.03, 0.13, 0.004], 0xe8edf2, [l * 0.095, 0.3, 0.121]));
  } else partes.torso.push(caja([0.06, 0.085, 0.006], 0xf8fafc, [0.075, 0.28, 0.108]));
  if (gorra) {
    partes.cabeza.push(
      forma(new T.SphereGeometry(0.126, 16, 8, 0, 2 * Math.PI, 0, Math.PI / 2), gorra, [0, 0.15, -0.006], [0.84, 0.88, 0.94]),
      forma(
        new T.CylinderGeometry(0.1, 0.1, 0.01, 16, 1, false, -Math.PI / 2, Math.PI),
        gorra,
        [0, 0.158, 0.075],
        [0.86, 1, 1.05],
      ),
      caja([0.17, 0.042, 0.02], 0x8fb9d6, [0, 0.125, 0.105]),
      caja([0.184, 0.01, 0.13], 0x0f172a, [0, 0.14, 0.045]),
    );
  }
  return PARTES.map((parte) => mergeGeometries(partes[parte.split("_")[0]].map((g) => g.clone())));
}
