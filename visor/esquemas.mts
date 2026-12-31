// Equipo sin CAD, dibujado con formas simples. Cotas en mm con Z hacia arriba, como en Fusion.
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { BRAZO } from "./ejes.mjs";
import { FRESAS } from "./poses.mjs";

const opaco = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.1 });
const vidrio = new T.MeshStandardMaterial({ color: 0xd6e8ee, roughness: 0.08, transparent: true, opacity: 0.16 });
const ACERO = 0x59636c,
  OSCURO = 0x252b31,
  AZUL = 0x2f5f8f,
  AMARILLO = 0xf2b632;

function forma(geo: T.BufferGeometry, color: number) {
  const n = geo.attributes.position.count,
    rgb = new T.Color(color).toArray();
  geo.deleteAttribute("uv");
  geo.setAttribute("color", new T.BufferAttribute(Float32Array.from({ length: 3 * n }, (_, i) => rgb[i % 3]), 3));
  return geo;
}
// Caja entre dos esquinas y cilindro entre dos puntos.
export const caja = (a: number[], b: number[], color: number) =>
  forma(
    new T.BoxGeometry(...b.map((v, i) => v - a[i])).translate(...a.map((v, i) => (v + b[i]) / 2) as T.Vector3Tuple),
    color,
  );
export function tubo(a: number[], b: number[], radio: number, color: number, punta = radio) {
  const [p, q] = [a, b].map((v) => new T.Vector3(...v));
  const eje = q.clone().sub(p);
  const giro = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), eje.clone().normalize());
  return forma(
    new T.CylinderGeometry(punta, radio, eje.length(), 20)
      .applyQuaternion(giro)
      .translate(...p.add(q).multiplyScalar(0.5).toArray()),
    color,
  );
}

// Un nodo por parte móvil, con la misma estructura que los GLB de máquina. Los que empiezan por «Vidrio» son transparentes.
export function modelo(nodos: Record<string, T.BufferGeometry[]>) {
  const escena = new T.Group(),
    raiz = new T.Group();
  raiz.name = "maquina";
  raiz.rotation.x = -Math.PI / 2;
  raiz.scale.setScalar(0.001);
  for (const [nombre, formas] of Object.entries(nodos)) {
    const malla = new T.Mesh(mergeGeometries(formas), nombre.startsWith("Vidrio") ? vidrio : opaco);
    malla.userData.name = nombre;
    raiz.add(malla);
  }
  escena.add(raiz);
  escena.updateMatrixWorld(true);
  return escena;
}

const [HX, HY] = [BRAZO.centro[0] + BRAZO.radio, BRAZO.centro[1]];
const NARIZ = 1940;
const cono = [
  tubo([HX, HY, NARIZ], [HX, HY, NARIZ - 34], 32, ACERO),
  tubo([HX, HY, NARIZ - 34], [HX, HY, NARIZ - 90], 24, ACERO),
];
const mandrinado = () =>
  [...cono, tubo([HX, HY, NARIZ - 90], [HX, HY, NARIZ - 160], 15, ACERO), tubo([HX, HY, NARIZ - 160], [HX, HY, NARIZ - 190], 5, AMARILLO)].map((g) => g.clone());
// Fresa de la culata con su diámetro y la punta a la misma cota que las demás.
const fresa = ({ fresa: d }: { fresa: number }) => {
  const largo = Math.min(70, 25 + d);
  return [
    ...cono.map((g) => g.clone()),
    tubo([HX, HY, NARIZ - 90], [HX, HY, NARIZ - 190 + largo], Math.max(9, Math.min(24, 0.4 * d)), ACERO),
    tubo([HX, HY, NARIZ - 190 + largo], [HX, HY, NARIZ - 190], d / 2, AMARILLO),
  ];
};
const [BX, BY] = BRAZO.centro,
  BZ = NARIZ - 17;

const patas = (x0: number, x1: number, y0: number, y1: number, alto: number) =>
  [x0, x1].flatMap((x) => [y0, y1].map((y) => caja([x - 25, y - 25, 0], [x + 25, y + 25, alto], AZUL)));

// Peana de la pluma ligera, a 1050 mm de la columna y 190 grados.
const [PX, PY] = [-1034, -182];
const columna = (x: number) => caja([x - 70, -70, 0], [x + 70, 70, 3440], AMARILLO);
// El pie se estira hasta la altura de la pieza de cada máquina.
const pie = (x: number) => [
  ...[-240, 240].map((d) => caja([x + d - 30, -30, 0], [x + d + 30, 30, 1000], AZUL)),
  caja([x - 300, -160, 0], [x + 300, 160, 14], AZUL),
];
const enUves = (x: number) => [
  caja([x - 300, -40, -124], [x + 300, 40, -100], AZUL),
  ...[-180, 180].flatMap((d) => [-1, 1].map((l) => caja([x + d - 15, l * 70 - 14, -100], [x + d + 15, l * 70 + 14, -20], OSCURO))),
];

// Dos pares de dedos a `x` del centro de la pieza y a `y` de su eje, con un travesaño cada par.
const dedos = (x: number, y: number, medio: number) =>
  [-x, x].flatMap((d) => [
    ...[-y, y].map((l) => caja([d - medio, l - 8, -50], [d + medio, l + 8, 240], OSCURO)),
    caja([d - medio, -y, 215], [d + medio, y, 240], OSCURO),
  ]);

export const esquemas = {
  "soporte-piezas": () =>
    modelo({
      Mesa: [
        ...patas(980, 1420, -1500, -320, 800),
        caja([955, -1525, 800], [1445, -295, 830], AZUL),
        caja([955, -1525, 250], [1445, -295, 270], AZUL),
        // Dos cunas: la de entrada, cerca de la máquina, y la de salida.
        ...[-640, -1180].flatMap((y) =>
          [-190, 190].map((d) => caja([1050, y + d - 20, 830], [1350, y + d + 20, 852], OSCURO)),
        ),
      ],
    }),
  "cambio-lagun": () =>
    modelo({
      "Doble brazo": [
        caja([BX - BRAZO.radio + 30, BY - 38, BZ - 16], [BX + BRAZO.radio - 30, BY + 38, BZ + 16], ACERO),
        tubo([BX, BY, BZ - 30], [BX, BY, BZ + 190], 45, OSCURO),
        ...[-1, 1].flatMap((l) =>
          [-1, 1].map((k) =>
            caja([BX + l * BRAZO.radio - 45, BY + k * 44 - 12, BZ - 14], [BX + l * BRAZO.radio + 45, BY + k * 44 + 12, BZ + 14], ACERO),
          ),
        ),
      ],
      mandrinado: mandrinado(),
      "mandrinado de repuesto": mandrinado(),
      ...Object.fromEntries(FRESAS.map((u) => [u.nombre, fresa(u)])),
      [FRESAS[0].nombre + " de repuesto"]: fresa(FRESAS[0]),
      fresa: [
        ...cono.map((g) => g.clone()),
        tubo([HX, HY, NARIZ - 90], [HX, HY, NARIZ - 140], 24, ACERO, 50),
        tubo([HX, HY, NARIZ - 140], [HX, HY, NARIZ - 184], 57, OSCURO),
        ...Array.from({ length: 10 }, (_, i) => {
          const a = (i * Math.PI) / 5;
          const p = [HX + 55 * Math.cos(a), HY + 55 * Math.sin(a), NARIZ - 184];
          return caja([p[0] - 6, p[1] - 6, p[2] - 6], [p[0] + 6, p[1] + 6, p[2] + 8], AMARILLO);
        }),
      ],
    }),
  // Barra en la estación de la torreta que mira al husillo, con la plaquita a 150 mm de su cara.
  "portaherramientas-torno": () => {
    const en = (r: number) => [3145, 559 + 0.5733 * r, 1027 + 0.8193 * r];
    return modelo({
      "Portaherramientas en la torreta": [
        tubo(en(257), en(197), 30, ACERO),
        tubo(en(197), en(118), 14, OSCURO),
        tubo(en(118), en(107), 9, AMARILLO, 2),
      ],
    });
  },
  // Origen en el eje de la columna. El brazo, el polipasto y el gancho se dibujan hacia +X.
  "pluma-ligera": () =>
    modelo({
      Columna: [tubo([0, 0, 0], [0, 0, 25], 265, OSCURO), tubo([0, 0, 25], [0, 0, 2420], 90, AMARILLO)],
      // A donde el gancho deja el marco superior de la culata.
      Peana: [
        ...[-300, 300].flatMap((x) => [-110, 110].map((y) => caja([PX + x - 20, PY + y - 20, 0], [PX + x + 20, PY + y + 20, 760], AZUL))),
        caja([PX - 360, PY - 150, 760], [PX + 360, PY + 150, 780], AZUL),
      ],
      Brazo: [caja([0, -45, 2300], [2900, 45, 2390], AMARILLO), tubo([0, 0, 2280], [0, 0, 2410], 110, OSCURO)],
      Polipasto: [caja([-90, -70, 2110], [90, 70, 2300], OSCURO)],
      Cable: [tubo([0, 0, 0], [0, 0, 1000], 6, ACERO)],
      Gancho: [tubo([0, 0, -20], [0, 0, 50], 28, AMARILLO), ...[-1, 1].flatMap((x) => [-1, 1].map((y) => tubo([0, 0, 0], [230 * x, 80 * y, -96], 5, ACERO)))],
    }),
  // Origen en el suelo bajo la cuna, con la forja a lo largo de X y la máquina hacia +Y.
  "cargador-portico": () =>
    modelo({
      "Columna izquierda": [columna(-950)],
      "Columna derecha": [columna(950)],
      // Detrás de la viga, para que la pieza pase por delante de una cuna a la otra.
      "Columna retirada": [columna(950).translate(0, 300, 0), caja([880, 210, 3300], [1020, 230, 3440], AMARILLO)],
      // La viga va al lado del mástil, que corre por ella en un carro.
      Viga: [caja([-1020, 70, 3300], [1020, 210, 3440], AMARILLO)],
      Carro: [
        caja([-110, 56, 3260], [110, 70, 3480], OSCURO),
        ...[-1, 1].map((l) => caja([l * 66 - 10, -55, 3300], [l * 66 + 10, 56, 3440], OSCURO)),
      ],
      // Con carga por arriba el mástil cruza hacia la máquina, así que la viga principal queda al otro lado.
      "Viga cenital": [
        caja([-1020, -210, 3300], [1020, -70, 3440], AMARILLO),
        caja([70, -210, 3440], [210, 1500, 3560], AMARILLO),
      ],
      "Carro cenital": [
        caja([56, -110, 3400], [70, 110, 3600], OSCURO),
        ...[-1, 1].map((l) => caja([-55, l * 66 - 10, 3440], [56, l * 66 + 10, 3560], OSCURO)),
      ],
      Prolongación: [caja([1020, 70, 3300], [2970, 210, 3440], AMARILLO), columna(2900)],
      "Pie de la cuna": pie(0),
      "Apoyos de la cuna": enUves(0),
      "Pie de la cuna de salida": pie(2000),
      "Apoyos de la cuna de salida": enUves(2000),
      Mástil: [caja([-55, -55, 250], [55, 55, 2850], ACERO)],
      "Brazo telescópico": [caja([-45, 0, 265], [45, 1000, 325], AZUL)],
      Pinza: [caja([-280, -45, 235], [280, 45, 265], AZUL)],
      Dedos: dedos(230, 92, 18),
      // Caben entre los inductores de las dos estaciones de temple.
      "Dedos estrechos": dedos(265, 76, 8),
    }),
  // Origen en el centro de la mano y frente hacia +Y.
  "utiles-de-mano": () =>
    modelo({
      "Pistola de soplado": [
        tubo([0, -10, -70], [0, 0, 60], 16, AZUL),
        caja([-15, -25, 45], [15, 85, 78], AZUL),
        tubo([0, 85, 62], [0, 230, 20], 6, ACERO, 4),
        tubo([0, -10, -70], [0, -60, -190], 7, OSCURO),
      ],
      Comparador: [
        tubo([0, 20, 40], [0, 55, 40], 34, 0xe8edf2),
        tubo([0, 14, 40], [0, 22, 40], 37, OSCURO),
        tubo([0, 38, 8], [0, 38, -36], 5, ACERO),
        tubo([0, 38, -36], [0, 38, -44], 3, 0xb33961),
      ],
      "Lima neumática": [
        tubo([0, -60, 0], [0, 70, 0], 17, AZUL),
        tubo([0, 70, 0], [0, 200, -8], 5, ACERO, 4),
        tubo([0, -60, 0], [0, -150, -110], 7, OSCURO),
      ],
      Sonda: [
        tubo([0, 0, -44], [0, 0, 40], 12, OSCURO),
        tubo([0, 0, 40], [0, -120, 0], 4, OSCURO),
      ],
    }),
};
