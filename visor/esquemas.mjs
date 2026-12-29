// Equipo sin CAD, dibujado con formas simples. Cotas en mm con Z hacia arriba, como en Fusion.
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { BRAZO } from "./ejes.mjs";

const opaco = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.1 });
const ACERO = 0x59636c,
  OSCURO = 0x252b31,
  AZUL = 0x2f5f8f,
  AMARILLO = 0xf2b632;

function forma(geo, color) {
  const n = geo.attributes.position.count,
    rgb = new T.Color(color).toArray();
  geo.deleteAttribute("uv");
  geo.setAttribute("color", new T.BufferAttribute(Float32Array.from({ length: 3 * n }, (_, i) => rgb[i % 3]), 3));
  return geo;
}
// Caja entre dos esquinas y cilindro entre dos puntos.
const caja = (a, b, color) =>
  forma(
    new T.BoxGeometry(...b.map((v, i) => v - a[i])).translate(...a.map((v, i) => (v + b[i]) / 2)),
    color,
  );
function tubo(a, b, radio, color, punta = radio) {
  const [p, q] = [a, b].map((v) => new T.Vector3(...v));
  const eje = q.clone().sub(p);
  const giro = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), eje.clone().normalize());
  return forma(
    new T.CylinderGeometry(punta, radio, eje.length(), 20)
      .applyQuaternion(giro)
      .translate(...p.add(q).multiplyScalar(0.5)),
    color,
  );
}

// Un nodo por parte móvil, con la misma estructura que los GLB de máquina.
function modelo(nodos) {
  const escena = new T.Group(),
    raiz = new T.Group();
  raiz.name = "maquina";
  raiz.rotation.x = -Math.PI / 2;
  raiz.scale.setScalar(0.001);
  for (const [nombre, formas] of Object.entries(nodos)) {
    const malla = new T.Mesh(mergeGeometries(formas), opaco);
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
const [BX, BY] = BRAZO.centro,
  BZ = NARIZ - 17;

const patas = (x0, x1, y0, y1, alto) =>
  [x0, x1].flatMap((x) => [y0, y1].map((y) => caja([x - 25, y - 25, 0], [x + 25, y + 25, alto], AZUL)));

export const esquemas = {
  "soporte-tapa": () =>
    modelo({
      Mesa: [
        ...patas(960, 1440, -1500, -320, 800),
        caja([935, -1525, 800], [1465, -295, 830], AZUL),
        caja([935, -1525, 250], [1465, -295, 270], AZUL),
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
    }),
};
