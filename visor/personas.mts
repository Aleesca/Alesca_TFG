import type { Milimetros, Metros } from "./datos.mjs";
export interface Postura {
  sitio: number[]; pies: number[][]; manos: Milimetros[][]; mira?: Milimetros[];
  alto?: Milimetros; inclina?: number; ladea?: number; agarre?: Agarre[];
}
/**
 * Cómo toma algo una mano. `dedos` es hacia dónde apuntan y `palma`, hacia dónde mira, con los ejes [hacia el cuerpo,
 * frente, arriba]. `cierre` e `indice` van de 0, extendido, a 1. `toca` es el punto que se apoya en el objeto, en metros
 * desde la muñeca: lo que sale de la palma y lo que avanza hacia los dedos.
 */
export interface Agarre { dedos: number[]; palma: number[]; cierre: number; indice: number; toca: Metros[] }
// Figura articulada que en Omniverse mueve la piel de un personaje. La postura sale de dónde están los pies y las manos, sin animación grabada.
import * as T from "three";

const BRAZOS = ["brazo", "antebrazo", "mano", "indice", "yema", "dedos", "falanges"];
export const PARTES = [
  "pelvis",
  "abdomen",
  "torso",
  "cabeza",
  ...["_i", "_d"].flatMap((lado) => BRAZOS.map((parte) => parte + lado)),
  "muslo_i",
  "pierna_i",
  "pie_i",
  "muslo_d",
  "pierna_d",
  "pie_d",
];
// Medidas en metros de los dos cuerpos de la biblioteca, de `personas.usdc`. Hombro y cuello, desde las costillas.
const CUERPOS = {
  hombre: {
    cadera: [0.088, 0.895], cintura: 0.12, lumbar: 0.153, hombro: [0.21, 0.26, -0.025], cuello: [0.353, -0.012],
    brazo: 0.2858, antebrazo: 0.271, muslo: 0.3987, pierna: 0.3962, tobillo: 0.102,
  },
  mujer: {
    cadera: [0.088, 0.923], cintura: 0.121, lumbar: 0.124, hombro: [0.172, 0.212, -0.061], cuello: [0.286, -0.072],
    brazo: 0.2527, antebrazo: 0.2402, muslo: 0.4255, pierna: 0.4004, tobillo: 0.1,
  },
};
export type Cuerpo = keyof typeof CUERPOS;
export const cuerpos = Object.keys(CUERPOS) as Cuerpo[];
const MANO = 0.095,
  // Articulaciones de los dedos, desde la muñeca y desde el nudillo.
  NUDILLOS = 0.095,
  FALANGE = 0.039,
  INDICE = 0.025;
// Lo que ceden el hombro y la cadera para llegar más lejos.
const HOMBRO_CEDE = 0.05,
  CADERA_CEDE = 0.1,
  // Con la mano más cerca del hombro, el codo quedaría plegado del todo.
  CERCA = 0.4;
// Lo que la muñeca se dobla como mucho respecto al antebrazo.
const MUNECA = 0.8;
const PASO_CORTO_MM = 450;
const LADOS = [1, -1];
// Las punteras se abren un poco.
const PUNTERAS = 0.12;
// Lo que un pie apoyado se queda girado como mucho respecto al cuerpo.
const PIVOTA = 0.5;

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

// Brazo caído. Al balancearse hacia delante o hacia atrás, la mano sube.
export const suelta = (sitio: number[], lado: number, adelanta: Milimetros = 0) =>
  delCuerpo(sitio, [lado * 235, 20 + adelanta, 845 + 0.001 * adelanta ** 2]);
const agarre = (dedos: number[], palma: number[], cierre: number, indice: number, toca: Metros[]): Agarre => ({ dedos, palma, cierre, indice, toca });
export const AGARRES = {
  suelta: agarre([0.08, 0.12, -1], [1, 0.1, 0], 0.32, 0.22, [0, MANO]),
  // Pieza entre las dos manos, con los dedos por debajo.
  sostiene: agarre([0.1, 1, -0.35], [1, 0, 0.35], 0.22, 0.18, [0.016, 0.1]),
  // Barra vertical, como un tirador, un mando colgante o la culata de una pistola.
  empuna: agarre([0.1, 1, -0.1], [1, -0.1, 0], 0.82, 0.8, [0.03, 0.088]),
  dispara: agarre([0.1, 1, -0.1], [1, -0.1, 0], 0.8, 0.45, [0.03, 0.088]),
  // Barra horizontal que se toma por encima.
  agarra: agarre([0, 1, -0.25], [0, -0.25, -1], 0.78, 0.74, [0.03, 0.09]),
  // Herramienta alargada que apunta al frente.
  guia: agarre([0.55, 0.8, -0.3], [0.45, -0.3, -0.85], 0.72, 0.4, [0.028, 0.088]),
  pinza: agarre([0.25, 1, -0.3], [0.9, -0.2, -0.45], 0.5, 0.42, [0.034, 0.125]),
  // Reloj comparador, tomado por el costado.
  reloj: agarre([0.25, 1, -0.2], [0.95, -0.1, -0.3], 0.45, 0.4, [0.046, 0.082]),
  apoya: agarre([0.15, 1, -0.1], [0.1, -0.1, -1], 0.06, 0.04, [0.018, 0.1]),
  teclea: agarre([0.1, 1, -0.15], [0.1, -0.1, -1], 0.38, 0.3, [0.05, 0.15]),
  pulsa: agarre([0.05, 1, 0], [0.45, 0, -1], 0.85, 0.06, [0, 0.182]),
};
export type Mano = keyof typeof AGARRES;
/** Paso de un agarre a otro. */
export function entreAgarres(a: Agarre, b: Agarre, u: number): Agarre {
  const num = (p: number, q: number) => p + (q - p) * u;
  return {
    dedos: pasoCorto(a.dedos, b.dedos, u),
    palma: pasoCorto(a.palma, b.palma, u),
    cierre: num(a.cierre, b.cierre),
    indice: num(a.indice, b.indice),
    toca: pasoCorto(a.toca, b.toca, u),
  };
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
 * Matrices de las partes, en metros y en el orden de PARTES.
 * `sitio` es [x, y, giro]; `pies`, dos apoyos [x, y, z, giro]; `manos` y `mira`, puntos del puesto en mm.
 * `alto` baja la cadera para sentarse, `inclina` es la inclinación mínima del tronco en grados y `ladea`, la que lleva
 * hacia su izquierda. `cual` da las proporciones del cuerpo.
 */
export function esqueleto({ sitio, pies, manos, mira, alto, inclina = 0, ladea = 0, agarre = [AGARRES.suelta, AGARRES.suelta] }: Postura, cual: Cuerpo = "hombre") {
  const medidas = CUERPOS[cual],
    { brazo, antebrazo, muslo, pierna } = medidas,
    [ANCHO_CADERA, CADERA] = medidas.cadera,
    alcance = brazo + antebrazo + MANO,
    // A partir de aquí la persona se inclina en vez de estirar el brazo.
    comodo = 0.92 * alcance;
  const rumbo = Math.PI + (sitio[2] * Math.PI) / 180;
  const cuerpo = new T.Quaternion().setFromAxisAngle(Y, rumbo);
  const frente = V(0, 0, 1).applyQuaternion(cuerpo);
  const suelo = enMetros(sitio.slice(0, 2));
  // Al levantar un pie, el peso pasa al otro.
  if (!alto) suelo.add(V(0.022 * acotar((pies[1][2] - pies[0][2]) / 70, -1, 1)).applyQuaternion(cuerpo));
  const metas = manos.map(enMetros);
  const tobillos = pies.map((p) => enMetros(p).setY(p[2] / 1000 + medidas.tobillo));

  // Para alcanzar algo bajo dobla también las rodillas.
  const bajo = Math.min(...metas.map((m) => m.y));
  let altura = alto ? alto / 1000 : CADERA - acotar(0.6 * (0.78 - bajo), 0, 0.3);
  const largoPierna = (muslo + pierna) * 0.998;
  if (!alto)
    LADOS.forEach((lado, i) => {
      const c = V(lado * ANCHO_CADERA).applyQuaternion(cuerpo).add(suelo);
      const separa = Math.hypot(c.x - tobillos[i].x, c.z - tobillos[i].z);
      const tope = tobillos[i].y + Math.sqrt(largoPierna ** 2 - Math.min(separa, 0.5) ** 2);
      altura = Math.min(altura, Math.max(tope, CADERA - 0.05));
    });

  // El tronco gira hacia las manos, adelanta el hombro de la que va delante y se inclina lo justo para que lleguen las dos.
  const contrario = cuerpo.clone().invert();
  const [izq, der] = metas.map((m) => m.clone().sub(suelo).applyQuaternion(contrario));
  const vuelta = acotar(Math.atan2((izq.x + der.x) / 2, Math.abs(izq.z + der.z) / 2 + 0.35) + 0.5 * (der.z - izq.z), -0.6, 0.6);
  const roll = (-ladea * Math.PI) / 180;
  const doblar = (parte: number, angulo: number) =>
    cuerpo.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(parte * angulo, parte * vuelta, parte * roll, "YXZ")));
  const tronco = (angulo: number) => {
    const giro = doblar(1, angulo),
      medio = doblar(0.6, angulo),
      // La pelvis bascula sin mover las caderas.
      bascula = cuerpo.clone().multiply(new T.Quaternion().setFromAxisAngle(X, alto ? 0 : 0.3 * angulo));
    const cadera = suelo
      .clone()
      .setY(altura)
      .addScaledVector(frente, alto ? 0 : -0.1 * Math.sin(angulo));
    const cintura = V(0, medidas.cintura).applyQuaternion(bascula).add(cadera);
    const costillas = V(0, medidas.lumbar).applyQuaternion(medio).add(cintura);
    const hombros = LADOS.map((lado, i) => {
      const h = V(lado * medidas.hombro[0], medidas.hombro[1], medidas.hombro[2]).applyQuaternion(giro).add(costillas);
      // El hombro sube con el brazo en alto.
      h.y += 0.035 * acotar((metas[i].y - h.y + 0.1) / 0.3, 0, 1);
      // Y se adelanta unos centímetros antes de que el tronco tenga que inclinarse.
      const hacia = metas[i].clone().sub(h);
      return h.addScaledVector(hacia.normalize(), acotar(h.distanceTo(metas[i]) - comodo, 0, HOMBRO_CEDE));
    });
    const falta = Math.max(...hombros.map((h, i) => h.distanceTo(metas[i]))) - comodo;
    return { giro, medio, bascula, cadera, cintura, costillas, hombros, falta };
  };
  const minimo = (inclina * Math.PI) / 180;
  let angulo = minimo,
    mejor = tronco(minimo);
  for (let a = minimo; mejor.falta > 0 && a < 1.25; a += 0.05) {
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
  if (!alto) {
    // Lo que aún falta o sobra lo pone la cadera, sin mover los pies.
    const aqui = suelo.clone(),
      cede = V();
    for (let k = 0; k < 6; k++) {
      mejor.hombros.forEach((h, i) => {
        const hacia = metas[i].clone().sub(h),
          d = hacia.length();
        cede.addScaledVector(hacia.setY(0).normalize(), d - acotar(d, CERCA, comodo));
      });
      if (!cede.lengthSq()) break;
      suelo.copy(aqui).add(cede.clampLength(0, CADERA_CEDE));
      mejor = tronco(angulo);
    }
  }
  const { giro, medio, bascula, cadera, cintura, costillas, hombros } = mejor;
  const uno = V(1, 1, 1);
  const cuello = V(0, ...medidas.cuello).applyQuaternion(giro).add(costillas);

  // La cabeza mira a su punto sin girar más de lo que da el cuello.
  const ojos = cuello.clone().addScaledVector(Y, 0.165);
  const vista = (mira ? enMetros(mira) : ojos.clone().add(frente).addScaledVector(Y, -0.12)).sub(ojos);
  vista.applyQuaternion(contrario);
  const plano = Math.hypot(vista.x, vista.z);
  const cabeza = cuerpo
    .clone()
    .multiply(
      new T.Quaternion().setFromAxisAngle(Y, acotar(Math.atan2(vista.x, Math.max(vista.z, 0.05)), -1.2, 1.2)),
    )
    .multiply(
      new T.Quaternion().setFromAxisAngle(X, acotar(Math.atan2(-vista.y, plano), -0.5, 0.85)),
    )
    .multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), 0.8 * roll));

  const brazos = LADOS.map((lado, i) => {
    const guia = V(lado * 0.16, -1, -0.6).applyQuaternion(cuerpo);
    const { dedos, palma, cierre, indice, toca } = agarre[i];
    const alCuerpo = ([dentro, delante, arriba]: number[]) => V(-lado * dentro, arriba, delante).applyQuaternion(cuerpo).normalize();
    // La mano se orienta desde el antebrazo hacia lo que pide el agarre, sin pasar de lo que da la muñeca.
    const [codo, meta] = [V().setFromMatrixPosition(articular(hombros[i], metas[i], brazo, antebrazo + MANO, guia, 1).partes[1]), metas[i]];
    const recta = meta.clone().sub(codo).normalize();
    const desvio = new T.Quaternion().setFromUnitVectors(recta, alCuerpo(dedos));
    const angulo = 2 * Math.acos(Math.min(1, Math.abs(desvio.w)));
    const doblada = (parte: number) => {
      const hacia = recta.clone().applyQuaternion(new T.Quaternion().slerp(desvio, Math.min(1, (MUNECA * parte) / Math.max(angulo, 1e-6))));
      const y = hacia.negate();
      const x = alCuerpo(palma).multiplyScalar(-lado);
      x.addScaledVector(y, -x.dot(y)).normalize();
      const mano = new T.Matrix4().makeBasis(x, y, x.clone().cross(y));
      const muneca = meta.clone().sub(V(-lado * toca[0], -toca[1]).applyMatrix4(mano));
      return { mano, muneca, llega: hombros[i].distanceTo(muneca) < 0.999 * (brazo + antebrazo) };
    };
    let puesta = doblada(1);
    if (!puesta.llega) {
      // Con el brazo casi estirado, la mano se endereza lo justo para llegar.
      let [menos, mas] = [0, 1];
      for (let k = 0; k < 14; k++) {
        const parte = (menos + mas) / 2;
        if (doblada(parte).llega) menos = parte;
        else mas = parte;
      }
      puesta = doblada(menos);
    }
    const { mano, muneca } = puesta;
    const { fin, partes } = articular(hombros[i], muneca, brazo, antebrazo, guia, 1);
    mano.setPosition(fin);
    const dedo = (flexion: number, z: number) => {
      const base = mano.clone().multiply(new T.Matrix4().makeRotationZ(-lado * 1.35 * flexion).setPosition(0, -NUDILLOS, z));
      return [base, base.clone().multiply(new T.Matrix4().makeRotationZ(-lado * 1.5 * flexion).setPosition(0, -FALANGE, 0))];
    };
    return [...partes, mano, ...dedo(indice, INDICE), ...dedo(cierre, 0)];
  });
  const piernas = LADOS.map((lado, i) => {
    const arriba = V(lado * ANCHO_CADERA).applyQuaternion(cuerpo).add(cadera);
    // El pie pivota con el cuerpo si se queda más girado de lo que da la pierna. La rodilla mira entre los dos.
    const desvio = ((((pies[i][3] - sitio[2]) % 360) + 540) % 360) - 180;
    const rumboPie = rumbo + acotar((desvio * Math.PI) / 180, -PIVOTA, PIVOTA) + lado * PUNTERAS;
    const rodilla = V(0, 0, 1).applyAxisAngle(Y, (rumbo + rumboPie) / 2);
    const { fin, partes } = articular(arriba, tobillos[i], muslo, pierna, rodilla, -1);
    // Si la pierna no llega, el pie se apoya en la punta.
    const talon = fin.y - tobillos[i].y;
    const pie = new T.Quaternion()
      .setFromAxisAngle(Y, rumboPie)
      .multiply(new T.Quaternion().setFromAxisAngle(X, acotar(talon * 5 + Math.max(0, pies[i][2] - pies[1 - i][2]) / 260, 0, 0.7)));
    return [...partes, new T.Matrix4().compose(fin, pie, uno)];
  });
  return [
    new T.Matrix4().compose(cadera, bascula, uno),
    new T.Matrix4().compose(cintura, medio, uno),
    new T.Matrix4().compose(costillas, giro, uno),
    new T.Matrix4().compose(cuello, cabeza, uno),
    ...brazos[0],
    ...brazos[1],
    ...piernas[0],
    ...piernas[1],
  ];
}

/** Punto de cada mano que se apoya en lo que toca, para comprobar el contacto. */
export const agarres = (matrices: T.Matrix4[], agarre = [AGARRES.suelta, AGARRES.suelta]) =>
  LADOS.map((lado, i) => {
    const [sale, avanza] = agarre[i].toca;
    return V(-lado * sale, -avanza).applyMatrix4(matrices[PARTES.indexOf(i ? "mano_d" : "mano_i")]);
  });
