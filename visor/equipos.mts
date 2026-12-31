import type { BufferGeometry } from "three";
import { caja, tubo } from "./esquemas.mjs";
// Mobiliario y equipos sin CAD de los recintos de apoyo. Son formas esquemáticas: solo la envolvente de los que cita el
// inventario se acerca a la real. Cotas en mm con el origen en la esquina delantera izquierda y el frente hacia -Y.
export type Formas = BufferGeometry[];
export const C = {
  acero: 0x8d979e, inox: 0xc4cacd, oscuro: 0x2a3036, negro: 0x15191d, blanco: 0xeceeec, gris: 0xaab2b6, azul: 0x2f5f8f, celeste: 0x5aa0c8,
  verde: 0x3f8a5c, amarillo: 0xf2b632, rojo: 0xb8322d, naranja: 0xd9772b, madera: 0xb98d5a, pantalla: 0x9fd0e6, aluminio: 0xb9c0c4,
  viruta: 0x6f7377, lodo: 0x4c4338, granito: 0x3b4045, hormigon: 0xb3b6b3, lila: 0x7d6aa5,
};

/** Lleva unas formas a un sitio de la sala, giradas `giro` grados sobre su origen. */
export const en = (x: number, y: number, z: number, formas: Formas, giro = 0) =>
  formas.map((g) => g.rotateZ((giro * Math.PI) / 180).translate(x, y, z));
/** Repite unas formas `n` veces con el paso dado. */
export const fila = (n: number, paso: number[], hacer: (i: number) => Formas) =>
  Array.from({ length: n }, (_, i) => hacer(i).map((g) => g.translate(paso[0] * i, paso[1] * i, (paso[2] ?? 0) * i))).flat();
/** Tubería por una lista de puntos, con un codo en cada esquina. */
export const tuberia = (puntos: number[][], radio: number, color: number): Formas =>
  puntos.slice(1).flatMap((b, i) => {
    const a = puntos[i];
    const u = b.map((v, k) => (v - a[k]) / Math.hypot(...b.map((w, j) => w - a[j])));
    // Se alarga un radio para tapar el hueco de la esquina.
    return [tubo(a.map((v, k) => v - u[k] * radio), b.map((v, k) => v + u[k] * radio), radio, color)];
  });

export const mesa = (l: number, f: number, h: number, tablero = C.gris, patas = C.oscuro): Formas => [
  caja([0, 0, h - 40], [l, f, h], tablero),
  ...[60, l - 60].flatMap((x) => [60, f - 60].map((y) => caja([x - 25, y - 25, 0], [x + 25, y + 25, h - 40], patas))),
  caja([60, f - 70, h - 180], [l - 60, f - 50, h - 60], patas),
];
/** Banco cerrado con cajoneras y zócalo, como los de laboratorio. */
export const banco = (l: number, f: number, h: number, frente = C.blanco, tablero = C.gris): Formas => {
  const n = Math.max(1, Math.round(l / 600)), w = l / n;
  return [
    caja([0, 60, 0], [l, f, 100], C.oscuro),
    caja([0, 20, 100], [l, f, h - 40], frente),
    caja([-10, 0, h - 40], [l + 10, f, h], tablero),
    ...Array.from({ length: n }, (_, i) => [
      caja([i * w + 8, 10, 110], [(i + 1) * w - 8, 20, h - 220], frente),
      caja([i * w + 8, 10, h - 210], [(i + 1) * w - 8, 20, h - 55], frente),
      caja([i * w + w / 2 - 70, 0, h - 140], [i * w + w / 2 + 70, 10, h - 126], C.acero),
      caja([(i + 1) * w - 50, 0, h - 420], [(i + 1) * w - 36, 10, h - 280], C.acero),
    ]).flat(),
  ];
};
export const armario = (l: number, f: number, h: number, color: number): Formas => [
  caja([0, 15, 60], [l, f, h], color),
  caja([20, 40, 0], [l - 20, f, 60], C.oscuro),
  caja([5, 0, 70], [l / 2 - 4, 15, h - 10], color),
  caja([l / 2 + 4, 0, 70], [l - 5, 15, h - 10], color),
  ...[-45, 30].map((d) => caja([l / 2 + d, -22, h / 2 - 90], [l / 2 + d + 15, 0, h / 2 + 90], C.oscuro)),
];
export const cajonera = (l: number, f: number, h: number, cajones: number, color: number): Formas => [
  caja([0, 15, 80], [l, f, h], color),
  caja([20, 40, 0], [l - 20, f, 80], C.oscuro),
  ...Array.from({ length: cajones }, (_, i) => {
    const alto = (h - 100) / cajones, z = 90 + i * alto;
    return [caja([12, 0, z], [l - 12, 15, z + alto - 10], C.gris), caja([40, -14, z + alto - 38], [l - 40, 0, z + alto - 24], C.oscuro)];
  }).flat(),
];
/** Estantería de `niveles` baldas. `llenar` da lo que hay en cada balda, desde su esquina. */
export const estanteria = (l: number, f: number, h: number, niveles: number, color: number, llenar: (nivel: number) => Formas = () => []): Formas => [
  ...[0, l - 50].flatMap((x) => [0, f - 50].map((y) => caja([x, y, 0], [x + 50, y + 50, h], color))),
  ...Array.from({ length: niveles }, (_, i) => {
    const z = 120 + (i * (h - 200)) / Math.max(1, niveles - 1);
    return [caja([0, 0, z - 40], [l, f, z], C.gris), ...en(0, 0, z, llenar(i))];
  }).flat(),
];
export const gavetas = (l: number, f: number, n: number, color: number, alto = 170): Formas =>
  Array.from({ length: n }, (_, i) => {
    const w = l / n;
    return [
      caja([i * w + 10, 20, 0], [(i + 1) * w - 10, f - 20, alto], color),
      caja([i * w + 25, 14, alto - 80], [(i + 1) * w - 25, 20, alto - 30], C.blanco),
      caja([i * w + 22, 60, alto], [(i + 1) * w - 22, f - 40, alto + 12], i % 3 ? C.acero : C.oscuro),
    ];
  }).flat();
export const monitor = (ancho = 520): Formas => [
  caja([-110, -70, 0], [110, 90, 15], C.oscuro),
  tubo([0, 20, 15], [0, 20, 200], 20, C.oscuro),
  caja([-ancho / 2, 0, 170], [ancho / 2, 30, 500], C.negro),
  caja([-ancho / 2 + 14, -3, 184], [ancho / 2 - 14, 0, 486], C.pantalla),
  ...[0, 1, 2, 3].map((i) => caja([-ancho / 2 + 40, -5, 430 - 55 * i], [-ancho / 2 + 130 + ((i * 97) % 190), -3, 445 - 55 * i], i === 2 ? C.naranja : C.verde)),
];
/** Pantalla, teclado y ratón centrados en el origen, con la persona hacia -Y. */
export const ordenador = (): Formas => [
  ...monitor(),
  caja([-220, -290, 0], [220, -150, 22], C.oscuro),
  caja([270, -270, 0], [330, -170, 28], C.oscuro),
];
export const silla = (color = C.oscuro): Formas => [
  ...[0, 72, 144, 216, 288].map((a) => {
    const [c, s] = [Math.cos((a * Math.PI) / 180), Math.sin((a * Math.PI) / 180)];
    return tubo([0, 0, 70], [280 * c, 280 * s, 45], 18, C.oscuro);
  }),
  tubo([0, 0, 70], [0, 0, 410], 28, C.acero),
  caja([-230, -220, 410], [230, 220, 470], color),
  caja([-210, -250, 560], [210, -205, 930], color),
  caja([-30, -262, 440], [30, -235, 620], C.oscuro),
];
export const taburete = (h = 620): Formas => [
  tubo([0, 0, 0], [0, 0, 30], 240, C.oscuro), tubo([0, 0, 30], [0, 0, h - 50], 28, C.acero), tubo([0, 0, h - 50], [0, 0, h], 180, C.azul),
];
export const extintor = (): Formas => [
  tubo([0, -90, 550], [0, -90, 1010], 75, C.rojo), tubo([0, -90, 1010], [0, -90, 1070], 30, C.oscuro),
  tubo([60, -90, 1040], [95, -120, 720], 10, C.negro), caja([-150, -6, 1250], [150, 0, 1550], C.rojo), caja([-60, -9, 1310], [60, -6, 1490], C.blanco),
];
export const lavaojos = (): Formas => [
  tubo([0, 0, 0], [0, 0, 20], 150, C.verde), tubo([0, 0, 20], [0, 0, 2250], 24, C.verde), tubo([0, 0, 900], [0, -230, 930], 20, C.verde),
  tubo([0, -230, 900], [0, -230, 950], 150, C.amarillo, 170), tubo([0, 0, 2230], [0, -420, 2230], 20, C.verde), tubo([0, -420, 2150], [0, -420, 2230], 130, C.amarillo, 60),
];
export const bidon = (color: number): Formas => [
  tubo([290, 290, 0], [290, 290, 880], 285, color), ...[15, 290, 580, 865].map((z) => tubo([290, 290, z - 12], [290, 290, z + 12], 292, color)),
  tubo([400, 290, 880], [400, 290, 900], 32, C.oscuro),
];
export const ibc = (liquido: number): Formas => [
  caja([0, 0, 0], [1200, 1000, 60], C.oscuro), ...[0, 540, 1080].map((x) => caja([x, 0, 60], [x + 120, 1000, 150], C.oscuro)),
  caja([30, 30, 150], [1170, 970, 790], liquido), caja([30, 30, 790], [1170, 970, 1120], C.blanco), tubo([600, 500, 1120], [600, 500, 1160], 110, C.rojo),
  ...Array.from({ length: 7 }, (_, i) => [0, 988].map((y) => caja([i * 198, y, 150], [i * 198 + 12, y + 12, 1130], C.acero))).flat(),
  ...[330, 560, 790, 1020].flatMap((z) => [caja([0, 0, z], [1200, 12, z + 12], C.acero), caja([0, 988, z], [1200, 1000, z + 12], C.acero), caja([0, 0, z], [12, 1000, z + 12], C.acero), caja([1188, 0, z], [1200, 1000, z + 12], C.acero)]),
  tubo([600, -50, 190], [600, 30, 190], 40, C.rojo),
];
/** Contenedor de viruta de 1.200 × 1.000 mm, centrado y con patines para la transpaleta. */
export const contenedor = (color: number): Formas => [
  ...[-560, 380].map((x) => caja([x, -480, 0], [x + 180, 480, 110], C.oscuro)),
  caja([-600, -500, 110], [600, 500, 130], color),
  ...[-500, 480].map((y) => caja([-600, y, 130], [600, y + 20, 830], color)),
  ...[-600, 580].map((x) => caja([x, -500, 130], [x + 20, 500, 830], color)),
  ...[-520, 500].map((y) => caja([-620, y, 800], [620, y + 20, 850], C.oscuro)),
  ...[-620, 600].map((x) => caja([x, -520, 800], [x + 20, 520, 850], C.oscuro)),
  ...[-400, 0, 400].flatMap((x) => [-512, 500].map((y) => caja([x - 25, y, 130], [x + 25, y + 12, 800], color))),
  caja([-190, -516, 420], [190, -512, 640], C.blanco),
];
/** Viruta de un metro de alto, que se aplasta hasta el nivel del contenedor. Su base está en el origen. */
export const viruta = (color: number): Formas => {
  const formas = [caja([-575, -475, 0], [575, 475, 860], color)];
  for (let i = 0; i < 90; i++) {
    const [x, y] = [((i * 211) % 1040) - 520, ((i * 137) % 860) - 430];
    const g = tubo([-70, 0, 0], [70, 0, 0], 13 + (i % 4) * 5, i % 3 ? color : C.inox, 5);
    formas.push(g.rotateY(((i % 7) - 3) * 0.2).rotateZ(i * 1.7).translate(x, y, 860 + (110 * (1 - Math.hypot(x / 575, y / 475) / 1.4))));
  }
  return formas;
};
/** Transpaleta eléctrica de conductor a pie. El origen está en el centro de la carga y el timón, hacia -Y. */
export const transpaleta = (): Formas => [
  ...[-260, 110].map((x) => caja([x, -560, 60], [x + 150, 520, 105], C.amarillo)),
  caja([-350, -900, 60], [350, -580, 760], C.amarillo), caja([-300, -905, 480], [300, -900, 640], C.oscuro),
  tubo([0, -740, 0], [0, -740, 60], 110, C.negro), ...[-185, 185].map((x) => tubo([x - 45, 430, 45], [x + 45, 430, 45], 42, C.negro)),
  tubo([0, -830, 700], [0, -1190, 1080], 22, C.oscuro), tubo([-140, -1200, 1090], [140, -1200, 1090], 20, C.negro), caja([-60, -1220, 1060], [60, -1150, 1130], C.rojo),
];
/** Carro de dos bandejas con ruedas, centrado, con el asa hacia -Y. */
export const carro = (l: number, f: number, color: number, encima: Formas = []): Formas => [
  ...[-1, 1].flatMap((i) => [-1, 1].map((j) => tubo([(i * l) / 2 - i * 60 - 15, (j * f) / 2 - j * 60, 60], [(i * l) / 2 - i * 60 + 15, (j * f) / 2 - j * 60, 60], 60, C.negro))),
  ...[-1, 1].flatMap((i) => [-1, 1].map((j) => tubo([(i * l) / 2 - i * 30, (j * f) / 2 - j * 30, 110], [(i * l) / 2 - i * 30, (j * f) / 2 - j * 30, 860], 15, C.acero))),
  caja([-l / 2, -f / 2, 250], [l / 2, f / 2, 280], color), caja([-l / 2, -f / 2, 830], [l / 2, f / 2, 860], color),
  tubo([-l / 2 + 40, -f / 2 - 90, 960], [l / 2 - 40, -f / 2 - 90, 960], 15, C.oscuro),
  ...[-1, 1].map((i) => tubo([(i * l) / 2 - i * 40, -f / 2, 850], [(i * l) / 2 - i * 40, -f / 2 - 90, 960], 13, C.oscuro)),
  ...en(0, 0, 860, encima),
];
export const carroHerramientas = (): Formas => [
  ...[-1, 1].flatMap((i) => [-1, 1].map((j) => tubo([i * 300 - 18, j * 160, 60], [i * 300 + 18, j * 160, 60], 60, C.negro))),
  caja([-370, -230, 125], [370, 230, 930], C.rojo),
  ...Array.from({ length: 6 }, (_, i) => [caja([-350, -244, 145 + i * 128], [350, -230, 262 + i * 128], C.oscuro), caja([-300, -258, 235 + i * 128], [300, -244, 248 + i * 128], C.inox)]).flat(),
  caja([-380, -240, 930], [380, 240, 955], C.negro),
  ...[-250, -120, 20, 150, 260].map((x, i) => tubo([x, -90, 968], [x + 30, 110, 968], 12 + 3 * (i % 3), i % 2 ? C.inox : C.amarillo, 9)),
];

// Laboratorio
export const marmol = (l: number, f: number, h: number): Formas => [
  caja([0, 0, h - 150], [l, f, h], C.granito), ...[80, l - 220].map((x) => caja([x, 80, 0], [x + 140, f - 80, h - 150], C.oscuro)),
];
export const rugosimetro = (): Formas => [
  // Unidad de avance en su columna y consola de lectura.
  caja([-90, -90, 0], [90, 90, 30], C.granito), tubo([0, 50, 30], [0, 50, 330], 14, C.inox), caja([-30, -40, 150], [30, 75, 200], C.azul),
  tubo([-30, 0, 175], [-150, 0, 168], 7, C.inox, 4), caja([150, -60, 0], [310, 80, 65], C.oscuro), caja([165, -45, 65], [270, 40, 68], C.pantalla),
];
export const alturas = (): Formas => [
  caja([-130, -90, 0], [130, 90, 70], C.oscuro), caja([-30, 20, 70], [30, 70, 720], C.inox), caja([-55, -40, 330], [55, 80, 450], C.blanco),
  caja([-45, -43, 380], [45, -40, 435], C.pantalla), tubo([0, -40, 345], [0, -170, 345], 7, C.inox, 4),
];
export const estufa = (): Formas => [
  caja([0, 30, 40], [634, 610, 864], C.blanco), caja([20, 0, 70], [614, 30, 700], C.inox), caja([20, 0, 715], [614, 30, 850], C.oscuro),
  caja([90, -4, 750], [300, 0, 820], C.verde), caja([560, -35, 280], [585, 0, 520], C.oscuro), ...[60, 560].map((x) => caja([x, 80, 0], [x + 30, 560, 40], C.oscuro)),
];
export const balanza = (): Formas => [
  caja([0, 0, 0], [220, 330, 80], C.gris), caja([30, -3, 25], [190, 0, 65], C.verde), tubo([110, 200, 80], [110, 200, 90], 45, C.inox),
  ...[8, 204].flatMap((x) => [90, 314].map((y) => caja([x, y, 80], [x + 8, y + 8, 320], C.acero))), caja([5, 85, 320], [215, 325, 332], C.acero),
];
export const desecador = (): Formas => [
  tubo([150, 150, 0], [150, 150, 40], 110, C.celeste, 145), tubo([150, 150, 40], [150, 150, 170], 145, C.celeste), tubo([150, 150, 170], [150, 150, 182], 160, C.blanco),
  tubo([150, 150, 182], [150, 150, 270], 145, C.celeste, 40), tubo([150, 150, 270], [150, 150, 310], 20, C.blanco),
  ...[90, 150, 210].map((x) => tubo([x, 150, 171], [x, 150, 176], 24, C.blanco)),
];
/** Microscopio con platina motorizada, para membranas o probetas. */
export const microscopio = (): Formas => [
  caja([-130, -160, 0], [130, 200, 60], C.blanco), caja([-55, 110, 60], [55, 200, 430], C.blanco), caja([-60, -120, 330], [60, 200, 430], C.blanco),
  tubo([0, -60, 250], [0, -60, 330], 45, C.oscuro, 55), ...[-22, 22].map((x) => tubo([x, -60, 185], [x * 0.6, -60, 250], 13, C.inox)),
  tubo([-35, -90, 430], [-35, -190, 500], 20, C.negro), tubo([35, -90, 430], [35, -190, 500], 20, C.negro), tubo([0, 40, 430], [0, 40, 540], 32, C.oscuro),
  ...[-150, 130].map((x) => tubo([x, 90, 110], [x + 20, 90, 110], 32, C.oscuro)),
];
export const cortadora = (): Formas => [
  caja([0, 30, 0], [800, 750, 820], C.gris), caja([0, 60, 820], [800, 750, 1380], C.blanco), caja([80, 25, 880], [720, 60, 1300], C.oscuro),
  caja([110, 20, 920], [690, 25, 1260], C.celeste), caja([350, -10, 895], [450, 20, 915], C.acero), caja([810, 120, 900], [960, 420, 1250], C.oscuro),
  tubo([885, 115, 1180], [885, 120, 1180], 25, C.verde), tubo([885, 100, 1090], [885, 120, 1090], 32, C.rojo), caja([830, 114, 960], [940, 120, 1030], C.pantalla),
];
export const embutidora = (): Formas => [
  caja([0, 0, 0], [420, 520, 380], C.blanco), tubo([210, 230, 380], [210, 230, 520], 85, C.inox), tubo([210, 230, 520], [210, 230, 600], 60, C.negro, 35),
  caja([60, -4, 230], [360, 0, 340], C.pantalla), tubo([360, -20, 110], [360, 0, 110], 24, C.rojo),
];
export const pulidora = (): Formas => [
  caja([0, 0, 0], [760, 640, 300], C.blanco), ...[200, 560].flatMap((x) => [tubo([x, 330, 300], [x, 330, 345], 170, C.oscuro), tubo([x, 330, 345], [x, 330, 352], 125, x < 300 ? C.rojo : C.azul)]),
  caja([330, 520, 300], [430, 620, 680], C.gris), caja([150, 330, 600], [610, 560, 700], C.gris), ...[200, 560].map((x) => tubo([x, 430, 400], [x, 430, 600], 30, C.inox)),
  caja([260, -4, 90], [500, 0, 210], C.pantalla),
];
export const durometro = (): Formas => [
  caja([0, 0, 0], [280, 520, 160], C.verde), caja([60, 330, 160], [220, 520, 820], C.verde), caja([50, 0, 620], [230, 520, 860], C.verde),
  tubo([140, 130, 540], [140, 130, 620], 28, C.inox), tubo([140, 130, 160], [140, 130, 390], 30, C.inox), tubo([140, 130, 390], [140, 130, 405], 60, C.oscuro),
  caja([75, -5, 700], [205, 0, 810], C.pantalla),
];

// Fluidos y salas técnicas
/** Depósito con ventana de nivel, tapa registrable y patas. */
export const deposito = (l: number, f: number, h: number, color: number, liquido: number): Formas => [
  caja([0, 0, 140], [l, f, h], color), caja([-25, -25, h], [l + 25, f + 25, h + 40], C.gris),
  ...[40, l - 140].flatMap((x) => [40, f - 140].map((y) => caja([x, y, 0], [x + 100, y + 100, 140], C.oscuro))),
  ...Array.from({ length: Math.floor(l / 650) }, (_, i) => caja([300 + i * 650, -30, 140], [350 + i * 650, 0, h], color)),
  caja([90, -18, 300], [170, 0, h - 150], C.blanco), caja([105, -22, 310], [155, -18, h - 420], liquido),
  caja([l / 2 - 250, f / 2 - 250, h + 40], [l / 2 + 250, f / 2 + 250, h + 60], C.oscuro), tubo([l / 2 - 60, f / 2, h + 90], [l / 2 + 60, f / 2, h + 90], 12, C.acero),
];
/** Grupo de bomba vertical con motor aleteado sobre su bancada. */
export const bomba = (color: number): Formas => [
  caja([-190, -240, 0], [190, 240, 90], C.oscuro), tubo([0, 0, 90], [0, 0, 330], 120, color), tubo([0, 0, 330], [0, 0, 380], 150, color),
  tubo([0, 0, 380], [0, 0, 760], 115, C.gris), ...Array.from({ length: 12 }, (_, i) => caja([-140, -4, 400], [140, 4, 740], C.gris).rotateZ((i * Math.PI) / 12)),
  tubo([0, 0, 760], [0, 0, 840], 125, C.oscuro, 105), tubo([0, -240, 200], [0, -110, 200], 48, C.acero), tubo([0, -250, 200], [0, -235, 200], 85, C.acero), caja([110, -60, 520], [190, 60, 640], C.oscuro),
];
/** Filtro de banda de papel. El rollo gira aparte. */
export const filtro = (): Formas => [
  caja([0, 0, 0], [1900, 1100, 60], C.acero), ...[0, 1040].map((y) => caja([0, y, 60], [1900, y + 60, 420], C.azul)),
  caja([60, 60, 200], [1840, 1040, 215], C.blanco), caja([1840, 60, 60], [1880, 1040, 200], C.azul), caja([350, 120, 215], [1450, 980, 224], C.lodo),
  caja([700, 0, 420], [1100, 1100, 470], C.azul), caja([780, 150, 300], [1020, 950, 420], C.azul), caja([1880, 120, -700], [2350, 980, -680], C.oscuro),
];
export const cuadro = (l: number, h: number, color = C.gris): Formas => [
  caja([0, 20, 100], [l, 420, h], color), caja([0, 40, 0], [l, 420, 100], C.oscuro), caja([15, 0, 115], [l - 15, 20, h - 15], color),
  caja([l * 0.25, -5, h - 480], [l * 0.75, 0, h - 250], C.pantalla), ...[C.verde, C.amarillo, C.rojo].map((c, i) => tubo([l * (0.3 + 0.2 * i), -14, h - 600], [l * (0.3 + 0.2 * i), 0, h - 600], 18, c)),
  caja([l - 70, -20, h * 0.42], [l - 50, 0, h * 0.42 + 160], C.oscuro),
];
export const compresor = (): Formas => [
  caja([0, 0, 0], [1900, 1100, 120], C.oscuro), caja([0, 0, 120], [1900, 1100, 1650], C.celeste), caja([0, -8, 120], [1900, 0, 340], C.oscuro),
  ...Array.from({ length: 9 }, (_, i) => caja([80, -12, 420 + i * 50], [640, 0, 445 + i * 50], C.oscuro)), caja([1150, -12, 1080], [1650, 0, 1420], C.negro),
  caja([1200, -16, 1210], [1440, -12, 1380], C.pantalla), tubo([1550, -30, 1300], [1550, -12, 1300], 34, C.rojo), caja([400, 200, 1650], [1300, 900, 1720], C.oscuro),
];
export const calderin = (color: number): Formas => [
  ...[0, 120, 240].map((a) => caja([330, -40, 0], [410, 40, 420], color).rotateZ((a * Math.PI) / 180)), tubo([0, 0, 260], [0, 0, 420], 260, color, 450),
  tubo([0, 0, 420], [0, 0, 2150], 450, color), tubo([0, 0, 2150], [0, 0, 2330], 450, color, 230), tubo([0, 0, 2330], [0, 0, 2420], 40, C.acero),
  tubo([0, -520, 1500], [0, -440, 1500], 70, C.blanco), caja([-150, -456, 900], [150, -448, 1150], C.blanco),
];
export const botellas = (n: number): Formas => [
  ...Array.from({ length: n }, (_, i) => [tubo([130 + i * 260, 140, 0], [130 + i * 260, 140, 1350], 115, C.rojo), tubo([130 + i * 260, 140, 1350], [130 + i * 260, 140, 1480], 115, C.rojo, 40), tubo([130 + i * 260, 140, 1480], [130 + i * 260, 140, 1600], 24, C.inox)]).flat(),
  tubo([0, 140, 1640], [n * 260, 140, 1640], 26, C.rojo), ...[500, 1150].map((z) => caja([0, 260, z], [n * 260, 285, z + 50], C.oscuro)),
];

// Utillaje y mantenimiento
/** Cono BBT40 con su mango, de pie sobre la nariz. */
export const cono = (largo: number, radio: number, punta = C.amarillo): Formas => [
  tubo([0, 0, -68], [0, 0, 0], 12, C.inox, 22), tubo([0, 0, 0], [0, 0, 26], 32, C.inox), tubo([0, 0, 26], [0, 0, 26 + largo * 0.5], Math.max(14, radio * 0.8), C.oscuro),
  tubo([0, 0, 26 + largo * 0.5], [0, 0, 26 + largo], radio * 0.7, C.inox), tubo([0, 0, 14 + largo], [0, 0, 26 + largo], radio, punta),
];
export const conos = (n: number, paso: number): Formas => Array.from({ length: n }, (_, i) => en(i * paso, 0, 0, cono(90 + ((i * 53) % 120), 10 + ((i * 17) % 28), i % 3 ? C.amarillo : C.inox))).flat();
/** Torno de banco. */
export const tornillo = (): Formas => [
  tubo([0, 0, 0], [0, 0, 30], 110, C.azul), caja([-70, -120, 30], [70, 130, 110], C.azul), caja([-85, 40, 110], [85, 110, 190], C.azul), caja([-85, -120, 90], [85, -50, 190], C.azul),
  caja([-80, 26, 150], [80, 40, 188], C.inox), caja([-80, -50, 150], [80, -36, 188], C.inox), tubo([0, -270, 80], [0, -110, 80], 16, C.inox), tubo([-110, -262, 80], [110, -262, 80], 9, C.inox),
];
export const taladro = (): Formas => [
  caja([-220, -280, 0], [220, 280, 80], C.verde), tubo([0, 170, 80], [0, 170, 1880], 55, C.inox), caja([-190, -240, 880], [190, 180, 930], C.verde),
  caja([-140, -260, 1480], [140, 320, 1820], C.verde), tubo([0, -130, 1380], [0, -130, 1480], 48, C.inox), caja([-120, 160, 1820], [120, 330, 1960], C.gris),
  ...[0, 120, 240].map((a) => tubo([140, -100, 1600], [185, -100 + 190 * Math.cos((a * Math.PI) / 180), 1600 + 190 * Math.sin((a * Math.PI) / 180)], 9, C.negro)),
];
export const esmeriladora = (): Formas => [
  caja([-150, -120, 0], [150, 120, 850], C.oscuro), tubo([-160, 0, 960], [160, 0, 960], 85, C.gris), caja([-60, -60, 850], [60, 60, 900], C.gris),
  ...[-1, 1].flatMap((l) => [tubo([l * 165, 0, 960], [l * 205, 0, 960], 110, C.hormigon), caja([l * 185 - 32, 20, 900], [l * 185 + 32, 130, 1080], C.verde), caja([l * 185 - 35, -140, 1010], [l * 185 + 35, -135, 1090], C.celeste)]),
];
export const prensa = (): Formas => [
  ...[-420, 340].map((x) => caja([x, -60, 0], [x + 80, 60, 1850], C.naranja)), ...[-440, 340].map((x) => caja([x, -350, 0], [x + 100, 350, 80], C.naranja)),
  caja([-420, -70, 1700], [420, 70, 1850], C.naranja), caja([-360, -90, 760], [360, 90, 880], C.naranja), tubo([0, 0, 1300], [0, 0, 1700], 75, C.inox), tubo([0, 0, 1180], [0, 0, 1300], 45, C.inox),
  caja([430, -110, 900], [620, 90, 1200], C.gris), tubo([525, -140, 1320], [525, -110, 1320], 75, C.blanco), caja([505, -110, 1200], [545, -90, 1290], C.oscuro),
];
/** Tablero de herramientas en la pared, con sus siluetas. */
export const tablero = (l: number, h: number): Formas => [
  caja([0, 0, 0], [l, 25, h], C.azul),
  ...Array.from({ length: Math.floor(l / 110) }, (_, i) => {
    const x = 70 + i * 110, largo = 130 + ((i * 61) % 190);
    return [tubo([x, -16, h - 90], [x, -16, h - 90 - largo], 9 + (i % 3) * 3, i % 4 ? C.inox : C.rojo, 9), caja([x - 26, -20, h - 105], [x + 26, -8, h - 80], C.oscuro),
      tubo([x, -16, h / 2 - 60], [x, -16, h / 2 - 60 - largo * 0.7], 12, i % 3 ? C.oscuro : C.amarillo, 7)];
  }).flat(),
];
/** Tablero de bloqueo y consignación: candados, tarjetas y pinzas. */
export const consignacion = (): Formas => [
  caja([0, 0, 0], [1000, 25, 800], C.amarillo), caja([40, -5, 690], [960, 0, 760], C.rojo),
  ...Array.from({ length: 16 }, (_, i) => {
    const [x, z] = [110 + (i % 8) * 110, 520 - Math.floor(i / 8) * 190];
    return [caja([x - 28, -34, z - 40], [x + 28, 0, z + 14], [C.rojo, C.azul, C.verde, C.naranja][i % 4]), tubo([x - 16, -17, z + 14], [x - 16, -17, z + 50], 5, C.inox), tubo([x + 16, -17, z + 14], [x + 16, -17, z + 50], 5, C.inox), caja([x - 16, -20, z + 46], [x + 16, -14, z + 54], C.inox)];
  }).flat(),
  ...[0, 1, 2, 3, 4].map((i) => caja([90 + i * 175, -6, 50], [210 + i * 175, 0, 230], C.blanco)),
];
/** Pizarra con el plan de mantenimiento: una rejilla de semanas con sus tarjetas. */
export const pizarra = (l: number, h: number): Formas => [
  caja([0, 0, 0], [l, 25, h], C.blanco), caja([0, -6, -20], [l, 40, 0], C.acero), caja([0, -4, h - 90], [l, 0, h], C.azul),
  ...Array.from({ length: Math.floor(l / 190) }, (_, i) => caja([i * 190 + 180, -3, 40], [i * 190 + 184, 0, h - 90], C.gris)),
  ...Array.from({ length: 26 }, (_, i) => {
    const [x, z] = [30 + ((i * 5) % Math.floor(l / 190)) * 190, 60 + ((i * 3) % 7) * ((h - 200) / 7)];
    return caja([x, -7, z], [x + 125, -3, z + 70], [C.verde, C.verde, C.amarillo, C.celeste, C.verde, C.rojo][i % 6]);
  }),
];
