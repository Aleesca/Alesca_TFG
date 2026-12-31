// Los tres recintos de apoyo de la fachada norte: laboratorio, fluidos y residuos, y utillaje y mantenimiento.
// Cotas en mm desde la esquina suroeste de cada uno, con la nave hacia -Y. Los depósitos, filtros, tuberías y muebles son
// esquemáticos: el proyecto no ha elegido esos equipos.
import { caja, modelo, tubo } from "./esquemas.mjs";
import {
  C, type Formas, alturas, armario, balanza, banco, bidon, bomba, botellas, cajonera, calderin, carro, carroHerramientas, compresor,
  conos, consignacion, contenedor, cono, cortadora, cuadro, deposito, desecador, durometro, embutidora, en, esmeriladora, estanteria, estufa, extintor,
  filtro, gavetas, ibc, lavaojos, marmol, mesa, microscopio, monitor, ordenador, pizarra, prensa, pulidora, rugosimetro, silla, tablero, taburete, taladro, tornillo,
  transpaleta, tuberia, viruta,
} from "./equipos.mjs";
import { rotulo } from "./letras.mjs";

export type Zona = "SUP-03" | "SUP-05-06" | "SUP-04";
type Nodos = Record<string, Formas>;
/** Sitio donde se trabaja: nudo del pasillo por el que se llega, posición [x, y, giro], altura de trabajo y, sentado, la de la cadera. */
export interface Lugar { nudo: string; sitio: number[]; h?: number; alto?: number }
/** Hoja corredera de una puerta. Se aparta `corre` mm al acercarse alguien a su `centro`. */
export interface Puerta { nodo: string; centro: number[]; corre: number[] }
export interface Recinto {
  nombre: string; fondo: number; ancho: number; nodos: () => Nodos;
  nudos: Record<string, number[]>; tramos: [string, string][]; lugares: Record<string, Lugar>; puertas: Puerta[];
}

const ALTO = 2700, PASO = 2150, GRUESO = 80;
const PANEL = 0xe9eceb, PERFIL = 0x4b565d;
/**
 * Mampara entre dos puntos en línea con los ejes: zócalo macizo, vidrio y dintel. Los huecos son distancias al primer
 * punto. Con `ciega`, es de panel macizo.
 */
function mampara(nodos: Nodos, [x0, y0]: number[], [x1, y1]: number[], huecos: number[][] = [], ciega = false) {
  const enX = y0 === y1,
    largo = enX ? x1 - x0 : y1 - y0,
    m = GRUESO / 2;
  const trozo = (a: number, b: number, z0: number, z1: number, g = m): [number[], number[]] =>
    enX ? [[x0 + a, y0 - g, z0], [x0 + b, y0 + g, z1]] : [[x0 - g, y0 + a, z0], [x0 + g, y0 + b, z1]];
  const opaca = (a: number, b: number, z0: number, z1: number, color: number, g?: number) => nodos.Mamparas.push(caja(...trozo(a, b, z0, z1, g), color));
  const cortes = [0, ...huecos.flat(), largo];
  for (let i = 0; i < cortes.length; i += 2) {
    const [a, b] = [cortes[i], cortes[i + 1]];
    if (b - a < 1) continue;
    if (ciega) opaca(a, b, 0, PASO, PANEL);
    else {
      opaca(a, b, 0, 950, PANEL);
      nodos["Vidrio de las mamparas"].push(caja(...trozo(a, b, 950, PASO, 6), C.blanco));
      const n = Math.max(1, Math.round((b - a) / 1200));
      for (let k = 0; k <= n; k++) {
        const c = Math.min(b - 25, Math.max(a + 25, a + (k * (b - a)) / n));
        opaca(c - 25, c + 25, 950, PASO, PERFIL, m - 5);
      }
    }
  }
  opaca(0, largo, PASO, ALTO, PANEL);
  opaca(0, largo, PASO - 30, PASO, PERFIL, m + 4);
  opaca(0, largo, 0, 90, PERFIL, m + 4);
}
/** Hoja corredera con marco, colgada por la cara que diga `sale`. */
function hoja(nodos: Nodos, nombre: string, [x0, y0]: number[], [x1, y1]: number[], sale: number, vidriada = true) {
  const enX = y0 === y1, h = PASO - 20;
  const p = (a: number, z0: number, b: number, z1: number, g: number): [number[], number[]] =>
    enX ? ([[x0 + a, y0 + sale - g, z0], [x0 + b, y0 + sale + g, z1]]) : ([[x0 + sale - g, y0 + a, z0], [x0 + sale + g, y0 + b, z1]] as [number[], number[]]);
  const largo = enX ? x1 - x0 : y1 - y0;
  nodos[nombre] = [
    ...[[0, 90], [largo - 90, largo]].map(([a, b]) => caja(...p(a, 10, b, h, 18), PERFIL)), ...[[10, vidriada ? 700 : 2000], [h - 90, h]].map(([a, b]) => caja(...p(90, a, largo - 90, b, 18), vidriada ? PERFIL : C.gris)),
    caja(...p(largo - 150, 900, largo - 120, 1300, 34), C.inox),
  ];
  if (vidriada) nodos["Vidrio de " + nombre.toLowerCase()] = [caja(...p(90, 700, largo - 90, h - 90, 5), C.blanco)];
}
/** Fondo del recinto: panel que tapa los pilares de la fachada. */
const trasdosado = (nodos: Nodos, ancho: number, alto = ALTO) => nodos.Mamparas.push(caja([0, 9500, 0], [ancho, 9560, alto], PANEL), caja([0, 9490, 0], [ancho, 9500, 100], PERFIL));
const pavimento = (x0: number, y0: number, x1: number, y1: number, color: number) => caja([x0, y0, 0], [x1, y1, 6], color);
const banda = (x0: number, y0: number, x1: number, y1: number, color: number, w = 80): Formas => [
  caja([x0, y0, 0], [x1, y0 + w, 9], color), caja([x0, y1 - w, 0], [x1, y1, 9], color), caja([x0, y0, 0], [x0 + w, y1, 9], color), caja([x1 - w, y0, 0], [x1, y1, 9], color),
];
const vacios = (): Nodos => ({ Pavimento: [], Mamparas: [], "Vidrio de las mamparas": [], Rótulos: [], Seguridad: [] });

// Laboratorio de metrología y limpieza técnica
export const CMM_MM = [3600, 4700], CABINAS_MM = { Al: [14250, 8050], Fe: [17100, 8050] };
/** Dónde se deja cada muestra, con el centro de su caja, y dónde espera antes y después. */
export const MUESTRAS_MM = {
  CMM: { CUL: [CMM_MM[0] + 430, CMM_MM[1] + 520, 990], TAP: [CMM_MM[0] + 430, CMM_MM[1] + 520, 992], CIG: [CMM_MM[0] + 480, CMM_MM[1] + 1330, 1012] },
  extraccion: { Al: [CABINAS_MM.Al[0] + 995, CABINAS_MM.Al[1] + 500, 1128], Fe: [CABINAS_MM.Fe[0] + 995, CABINAS_MM.Fe[1] + 500, 1162] },
  rugosimetro: [1500, 9020, 900], bandeja: [840, 8980, 860], estante: [10460, 3800, 1130],
};
/** Carros fijos junto a la máquina de medir. El cigüeñal se carga por detrás. */
export const CARROS_CMM_MM = { delante: [5000, 4150, -90], detras: [5000, 7100, -90] };
const ESTADOS: [string, number][] = [["PENDIENTE", C.amarillo], ["EN ENSAYO", C.celeste], ["CONFORME", C.verde], ["RETENIDA", C.rojo]];
/** Muestras en espera en las estanterías: familia y centro. */
export const EN_ESTANTE: [string, number[]][] = [
  ["CUL", [9640, 3820, 650]], ["CIG", [9640, 3820, 1130]], ["TAP", [10460, 3820, 650]], ["CUL", [12960, 700, 975]],
  ["CUL", [8640, 5000, 660]], ["TAP", [8640, 5000, 1160]], ["CIG", [8640, 6100, 660]], ["CUL", [8640, 6100, 1160]], ["TAP", [8640, 7200, 660]], ["CIG", [8640, 7200, 1160]],
];

function laboratorio(): Nodos {
  const n = vacios();
  n.Pavimento.push(
    pavimento(0, 0, 9000, 9500, 0xcfd6d8), pavimento(9000, 0, 14000, 4200, 0xc3cdd0), pavimento(9000, 4200, 14000, 9500, 0xdbe3e2), pavimento(14000, 0, 19600, 9500, 0xc9d8d6), pavimento(19600, 0, 24000, 9500, 0xd0d1cb),
    ...banda(3000, 4000, 5500, 7000, C.amarillo, 50), ...banda(14150, 5600, 16760, 9480, C.azul, 60), ...banda(16960, 5600, 19500, 9480, C.naranja, 60),
  );
  trasdosado(n, 24000);
  mampara(n, [0, 0], [24000, 0], [[11000, 12400]]);
  mampara(n, [0, 0], [0, 9500], [], true);
  mampara(n, [24000, 0], [24000, 9500], [], true);
  mampara(n, [9000, 0], [9000, 9500], [[2200, 3200]]);
  mampara(n, [14000, 0], [14000, 9500], [[2200, 3200]]);
  mampara(n, [19600, 0], [19600, 9500], [[2200, 3200]]);
  mampara(n, [9000, 4200], [14000, 4200], [[2200, 3200]]);
  // Separa la extracción de aluminio de la de acero para que no se mezclen sus partículas.
  n.Mamparas.push(caja([16840, 5600, 0], [16900, 9490, ALTO], PANEL), caja([16825, 5570, 0], [16915, 5600, ALTO], PERFIL));
  hoja(n, "Puerta del laboratorio", [11000, 0], [11700, 0], -70);
  hoja(n, "Puerta del laboratorio derecha", [11700, 0], [12400, 0], -70);
  hoja(n, "Puerta de metrología", [9000, 2200], [9000, 3200], -70);
  hoja(n, "Puerta de extracción", [14000, 2200], [14000, 3200], 70);
  hoja(n, "Puerta de metalografía", [19600, 2200], [19600, 3200], 70);
  hoja(n, "Puerta de análisis", [11200, 4200], [12200, 4200], 70);
  n.Rótulos.push(
    ...rotulo("Laboratorio de metrología y limpieza técnica", [11700, -48, 2430], 210, C.azul), ...rotulo("Metrología 20 °C", [4300, 9496, 1950], 170, C.azul), ...rotulo("Análisis", [11500, 9496, 2430], 150, C.azul),
    ...rotulo("Aluminio", [15400, 9496, 2620], 110, C.azul), ...rotulo("Acero", [18250, 9496, 2620], 110, C.naranja), ...rotulo("Metalografía y dureza", [21800, 9496, 2430], 150, C.azul),
    ...rotulo("Metrología", [9048, 2700, 2430], 130, C.azul, "E"), ...rotulo("Extracción", [13952, 2700, 2430], 130, C.azul, "O"), ...rotulo("Análisis", [11700, 4152, 2430], 130, C.azul),
    ...rotulo("Metalografía", [19552, 2700, 2430], 130, C.azul, "O"),
  );
  // Sala de metrología
  n["Banco de rugosidad"] = [...en(600, 8700, 0, banco(2200, 750, 850)), ...en(1950, 9120, 850, rugosimetro()), ...en(2450, 9250, 850, monitor(420)), caja([1235, 8900, 850], [1295, 9140, 900], C.oscuro), caja([1705, 8900, 850], [1765, 9140, 900], C.oscuro), caja([500, 8790, 850], [1180, 9170, 860], C.celeste)];
  n["Mármol de trazado"] = [...en(4700, 8550, 0, marmol(1700, 900, 850)), ...en(5100, 9050, 850, alturas()), ...[0, 1, 2].map((i) => caja([5500 + i * 190, 8900, 850], [5630 + i * 190, 9030, 900 + i * 45], C.inox)), tubo([6180, 8850, 850], [6180, 8850, 895], 70, C.inox)];
  n["Armario de patrones y calibres"] = [...en(8300, 8850, 0, armario(600, 600, 1900, C.azul)), ...en(450, 1300, 0, armario(1000, 450, 1900, C.azul), 90), ...en(450, 2400, 0, cajonera(800, 450, 1000, 7, C.azul), 90)];
  n["Atemperado de muestras"] = en(8950, 4500, 0, estanteria(3200, 620, 1900, 4, C.inox), 90);
  n["Atemperado de muestras"].push(...rotulo("Atemperado", [8325, 6100, 2000], 110, C.azul, "O"), caja([8335, 5650, 1920], [8350, 6550, 2080], C.blanco));
  n["Silla del metrólogo"] = en(2590, 4640, 0, silla(C.azul));
  n.Climatización = [
    ...tuberia([[600, 7900, 3050], [8400, 7900, 3050]], 210, C.blanco), ...[1500, 3000, 4500, 6000, 7500].flatMap((x) => [tubo([x, 7900, 3040], [x, 7900, 2820], 95, C.gris, 130), tubo([x, 7900, 3250], [x, 7900, 4600], 8, C.acero)]),
    caja([80, 5800, 1500], [120, 6120, 1720], C.oscuro), caja([120, 5830, 1540], [124, 6090, 1680], C.pantalla),
  ];
  // Recepción de muestras
  n["Estante de muestras"] = ESTADOS.flatMap(([texto, color], i) => {
    const x = 9200 + (i % 2) * 820, z = i < 2 ? 1580 : 380;
    return [caja([x + 40, 3592, z - 40], [x + 760, 3600, z + 60], color), ...rotulo(texto, [x + 400, 3588, z + 10], 60, i ? C.blanco : C.negro)];
  });
  n["Estante de muestras"].push(...en(9200, 3600, 0, estanteria(1640, 480, 1950, 4, C.inox)));
  n["Mostrador de recepción"] = [...en(12480, 400, 0, mesa(1400, 650, 900, C.madera)), ...en(13600, 830, 900, monitor(380)), caja([13180, 480, 900], [13380, 700, 1040], C.oscuro), caja([13200, 470, 960], [13360, 480, 1000], C.blanco), tubo([12640, 900, 900], [12640, 900, 1060], 18, C.negro), tubo([12640, 900, 1060], [12640, 820, 1090], 26, C.negro)];
  n["Puesto de registro"] = [...en(12480, 3350, 0, mesa(1400, 750, 740, C.madera)), ...en(13180, 3800, 740, ordenador()), ...[0, 1, 2, 3].map((i) => caja([12560 + i * 70, 3850, 740], [12615 + i * 70, 4070, 1040], [C.azul, C.verde, C.azul, C.rojo][i]))];
  n["Silla de registro"] = en(13180, 3080, 0, silla(C.azul));
  // Análisis de membranas
  n["Banco de análisis"] = [...en(9150, 8700, 0, banco(4700, 750, 900)), ...en(9150, 4650, 0, armario(600, 500, 1900, C.blanco))];
  n["Balanza Aczet CY 205A"] = [...en(9500, 8950, 900, balanza()), ...en(9420, 8880, 890, [caja([0, 0, 0], [380, 480, 12], C.granito)])];
  n["Estufa Binder FD56"] = en(10150, 8780, 900, estufa());
  n["Desecador"] = en(11000, 8950, 900, desecador());
  n["Análisis de membranas DJ-CA100"] = [...en(12250, 9120, 900, microscopio()), ...en(12950, 9150, 900, ordenador()), caja([12180, 8990, 960], [12320, 9120, 972], C.negro), tubo([12250, 9055, 972], [12250, 9055, 976], 24, C.blanco)];
  n.Taburetes = [...en(13250, 8250, 0, taburete()), ...en(22300, 8200, 0, taburete())];
  // Extracción
  n["Conductos de extracción"] = [CABINAS_MM.Al, CABINAS_MM.Fe].flatMap(([x, y]) => [...tuberia([[x + 1966, y + 939, 2480], [x + 1966, y + 939, 3500], [x + 1966, 9420, 3500], [x + 1966, 9420, 5200]], 125, C.inox)]);
  n["Disolvente y consumibles"] = [
    ...en(14500, 5300, 0, armario(1000, 500, 1250, C.amarillo), 90), ...rotulo("Disolvente", [14520, 4800 + 1000, 1020], 90, C.rojo, "E"), ...en(14500, 3600, 0, estanteria(1000, 400, 1700, 4, C.inox, (i) => gavetas(1000, 400, 4, [C.celeste, C.blanco, C.verde, C.celeste][i], 200)), 90),
    ...en(17500, 400, 0, banco(1900, 650, 900)), ...en(17700, 650, 900, [caja([0, 0, 0], [420, 300, 160], C.celeste), caja([520, 0, 0], [900, 280, 110], C.blanco)]), ...en(18900, 750, 900, monitor(380)),
  ];
  // Metalografía y dureza
  n["Cortadora INSIZE MLP-CM86"] = en(19900, 8650, 0, cortadora());
  n["Banco metalográfico"] = [...en(20980, 8700, 0, banco(2900, 750, 850)), ...en(23350, 6050, 0, armario(1000, 550, 1900, C.gris), 90)];
  n["Embutidora de probetas"] = en(21020, 8850, 850, embutidora());
  n["Pulidora de probetas"] = en(21500, 8780, 850, pulidora());
  n["Microscopio KERN OLM 170"] = [...en(22700, 9080, 850, microscopio()), ...en(23020, 9200, 850, monitor(300))];
  n["Durómetro"] = en(23420, 8850, 850, durometro());
  n["Archivo de probetas"] = en(23900, 3700, 0, estanteria(1800, 420, 1900, 5, C.inox, (i) => gavetas(1800, 420, 8, i % 2 ? C.gris : C.celeste, 150)), 90);
  n["Mesa de probetas"] = [...en(20200, 5000, 0, mesa(1500, 800, 850)), ...Array.from({ length: 10 }, (_, i) => tubo([20380 + (i % 5) * 120, 5250 + Math.floor(i / 5) * 160, 850], [20380 + (i % 5) * 120, 5250 + Math.floor(i / 5) * 160, 875], 20, C.negro))];
  n.Seguridad.push(...en(14300, 650, 0, lavaojos()), ...en(10650, 95, 0, extintor(), 180), ...en(19300, 5000, 0, extintor()), ...en(23920, 2500, 0, extintor(), -90));
  n["Carros de la máquina de medir"] = Object.values(CARROS_CMM_MM).flatMap(([x, y, giro]) => en(x, y, 0, carro(850, 600, C.inox), giro));
  // Carro de muestras, con el origen en su centro.
  n["Carro de muestras"] = carro(850, 550, C.inox, [caja([-330, -200, 0], [330, 200, 12], C.oscuro), ...[-200, 200].map((x) => caja([x - 15, -130, 12], [x + 15, 130, 45], C.negro))]);
  return n;
}

// Fluidos de corte, viruta, residuos y salas técnicas
/** Los tres circuitos no se mezclan: cada uno tiene su cubeto, su color y su esquina izquierda. */
export const CIRCUITOS = [
  { nombre: "Taladrina de aluminio", texto: "Taladrina aluminio", x: 15300, color: C.celeste, liquido: 0xbfe0e6 },
  { nombre: "Taladrina de acero", texto: "Taladrina acero", x: 24300, color: C.verde, liquido: 0xcfe3b4 },
  { nombre: "Aceite de CBN", texto: "Aceite CBN", x: 33300, color: C.naranja, liquido: 0xd99b34 },
];
export const KNOLL_MM = [6500, 6900];
/** Plazas de contenedor de cada flujo, por el centro. Se entra por el sur, así que solo se mueve la primera de cada calle. */
export const PLAZAS_MM: Record<string, number[][]> = { "W-01": [[43000, 6700]], "W-02": [[44800, 6700]], "W-03A": [[46600, 6700], [48400, 6700]] };
/** Contenedores llenos del fondo de cada calle, que esperan al gestor. */
const AL_FONDO: [string, number, number][] = [["W-01", 43000, 0.85], ["W-02", 44800, 0.7], ["W-03A", 46600, 0.95], ["W-03A", 48400, 0.8]];
/** Transpaleta aparcada, por el centro de su carga y con las horquillas hacia -X. Quien la lleva va a `TIMON_MM`. */
export const APARCADA_MM = [50300, 3000, 90], TIMON_MM = 1450;
const RESIDUOS: [string, string, string, number, number][] = [["W-01", "AlSi7MgCu0,5", "Culata", 42100, C.celeste], ["W-02", "EN AC-46000", "Tapa", 43900, C.lila], ["W-03A", "42CrMo4", "Cigüeñal", 45700, C.verde], ["W-03A", "42CrMo4", "Cigüeñal", 47500, C.verde], ["", "Lodos CBN", "Con aceite", 49300, C.naranja], ["", "Peligrosos", "", 51700, C.rojo]];

function fluidos(): Nodos {
  const colorDe = (flujo: string) => RESIDUOS.find((r) => r[0] === flujo)![4], virutaDe = (flujo: string) => viruta(flujo === "W-03A" ? C.viruta : C.aluminio);
  const n = vacios();
  const alto = 3400;
  n.Pavimento.push(pavimento(0, 0, 9000, 9500, 0xb9c0c2), pavimento(9000, 0, 15000, 9500, 0xc5c1b4), pavimento(15000, 0, 42000, 9500, 0xb4bcbb), pavimento(42000, 0, 54000, 9500, 0xa9afae));
  trasdosado(n, 54000, alto);
  mampara(n, [0, 0], [9000, 0], [[6600, 8200]]);
  mampara(n, [9000, 0], [15000, 0], [[3600, 4800]]);
  mampara(n, [0, 0], [0, 9500], [], true);
  mampara(n, [9000, 0], [9000, 9500], [], true);
  mampara(n, [15000, 0], [15000, 9500], [], true);
  n.Mamparas.push(caja([53940, 0, 0], [54000, 9500, alto], PANEL), caja([41940, 4300, 0], [42020, 9500, alto], PANEL));
  hoja(n, "Puerta de compresores", [6600, 0], [8200, 0], -70, false);
  hoja(n, "Puerta de la sala eléctrica", [12600, 0], [13800, 0], -70, false);
  n.Rótulos.push(...rotulo("Compresores", [3200, -48, 2430], 200, C.azul), ...rotulo("Sala eléctrica", [11000, -48, 2430], 180, C.rojo), ...rotulo("Fluidos de corte", [28500, 9490, 3080], 260, C.azul), ...rotulo("Residuos", [48000, 9490, 3080], 260, C.azul));
  // Sala de compresores: dos en servicio y uno de reserva.
  n.Compresores = [0, 1, 2].flatMap((i) => [...en(500 + i * 2300, 7300, 0, compresor()), ...rotulo(i < 2 ? `C${i + 1}` : "C3 reserva", [1450 + i * 2300, 7286, 1530], 90, C.blanco)]);
  n["Aire comprimido"] = [
    ...en(1200, 5000, 0, calderin(C.azul)), ...en(2700, 5000, 0, calderin(C.azul)), ...en(4000, 4600, 0, [caja([0, 0, 0], [900, 900, 1300], C.blanco), caja([60, -8, 700], [420, 0, 1000], C.oscuro), caja([500, -8, 820], [820, 0, 1050], C.pantalla)]),
    ...tuberia([[1450, 7800, 1700], [1450, 7800, 2800], [6050, 7800, 2800], [6050, 7800, 1700]], 45, C.azul), ...tuberia([[1200, 7800, 2800], [1200, 5000, 2800], [1200, 5000, 2420]], 45, C.azul), ...tuberia([[1200, 5000, 2800], [4450, 5000, 2800], [4450, 5000, 1300]], 45, C.azul),
    ...tuberia([[4450, 5000, 2800], [4450, 5000, 3900], [4450, -600, 3900]], 45, C.azul), ...tuberia([[2700, 5000, 2420], [2700, 5000, 2800]], 45, C.azul), ...[5500, 5800, 6100].flatMap((x) => [tubo([x, 5000, 900], [x, 5000, 1300], 70, C.gris), tubo([x, 5000, 1300], [x, 5000, 1380], 85, C.azul)]), ...tuberia([[4900, 5000, 1330], [6300, 5000, 1330]], 28, C.azul),
  ];
  n["Cuadros eléctricos"] = [...Array.from({ length: 6 }, (_, i) => en(9500 + i * 850, 8600, 0, cuadro(840, 2100))).flat(), ...en(9550, 2000, 0, cuadro(1400, 2000, C.verde), 0), caja([9500, 7500, 0], [14600, 8500, 14], C.negro), ...rotulo("CGBT", [12050, 8590, 2220], 130, C.rojo)];
  n["Bandejas de cables"] = [caja([9400, 8650, 2700], [14700, 8950, 2720], C.acero), caja([9400, 8650, 2720], [14700, 8665, 2790], C.acero), caja([9400, 8935, 2720], [14700, 8950, 2790], C.acero), ...[0, 1, 2, 3, 4].map((i) => tubo([9420, 8700 + i * 50, 2745], [14680, 8700 + i * 50, 2745], 18, C.negro)), ...[10000, 11500, 13000, 14500].map((x) => tubo([x, 8800, 2790], [x, 8800, 4500], 8, C.acero))];
  for (const { nombre, texto, x, color, liquido } of CIRCUITOS) {
    n.Pavimento.push(...banda(x, 2900, x + 8400, 9450, color, 100), pavimento(x + 100, 3000, x + 8300, 9400, 0xa3abab));
    n["Cubeto de " + nombre.toLowerCase()] = [
      caja([x, 2900, 0], [x + 3400, 3020, 180], C.hormigon), caja([x + 5000, 2900, 0], [x + 8400, 3020, 180], C.hormigon), caja([x, 9330, 0], [x + 8400, 9450, 180], C.hormigon), ...[x, x + 8280].map((a) => caja([a, 2900, 0], [a + 120, 9450, 180], C.hormigon)),
      caja([x + 3300, 5000, 6], [x + 5100, 5250, 14], C.oscuro),
      ...[[0, 3300], [5100, 8400]].flatMap(([a, b]) => [tubo([x + a + 40, 2960, 1060], [x + b - 40, 2960, 1060], 22, C.amarillo), tubo([x + a + 40, 2960, 620], [x + b - 40, 2960, 620], 18, C.amarillo), ...[a + 40, (a + b) / 2, b - 40].map((p) => tubo([x + p, 2960, 180], [x + p, 2960, 1060], 22, C.amarillo))]),
    ];
    // El fluido sucio pasa por el filtro de banda al depósito limpio, y una parte, por la centrífuga.
    n["Depósitos de " + nombre.toLowerCase()] = [...en(x + 400, 6900, 0, deposito(2500, 1900, 1500, C.gris, C.lodo)), ...en(x + 3300, 6900, 0, deposito(2500, 1900, 1500, color, liquido)), ...rotulo("Sucio", [x + 1650, 6862, 900], 170, C.negro), ...rotulo("Limpio", [x + 4550, 6862, 900], 170, C.blanco)];
    n["Filtro de banda de " + nombre.toLowerCase()] = [...en(x + 650, 7300, 1640, filtro())];
    n["Bombas de " + nombre.toLowerCase()] = [0, 1].flatMap((i) => [...en(x + 3900 + i * 1200, 6000, 0, bomba(color)), ...tuberia([[x + 3900 + i * 1200, 6250, 200], [x + 3900 + i * 1200, 6900, 200]], 48, color), ...tuberia([[x + 3900 + i * 1200, 5700, 200], [x + 3900 + i * 1200, 5700, 2500]], 42, color)]);
    n["Tuberías de " + nombre.toLowerCase()] = [
      ...tuberia([[x + 3900, 5700, 2500], [x + 5100, 5700, 2500], [x + 5100, 5700, 3900], [x + 5100, -600, 3900]], 60, color), ...tuberia([[x + 1600, -600, 4150], [x + 1600, 7850, 4150], [x + 1600, 7850, 2100]], 85, C.acero),
      ...tuberia([[x + 5800, 7700, 1000], [x + 6200, 7700, 1000], [x + 6200, 7900, 1000], [x + 6860, 7900, 1000]], 32, color), ...[-1, 1].map((s) => tubo([x + 5100 + s * 1, 3500 + s * 90, 3900], [x + 5100 + s * 1, 3500 + s * 200, 3900], 66, C.blanco)),
      ...[1000, 4500].flatMap((y) => [tubo([x + 1600, y, 4235], [x + 1600, y, 6500], 9, C.acero), tubo([x + 5100, y, 3960], [x + 5100, y, 6500], 9, C.acero)]),
    ];
    n["Control de " + nombre.toLowerCase()] = [...en(x + 700, 5100, 0, cuadro(700, 1900, C.gris)), tubo([x + 1050, 5300, 1900], [x + 1050, 5300, 1960], 25, C.oscuro), ...[C.verde, C.amarillo, C.rojo].map((c, i) => tubo([x + 1050, 5300, 1960 + i * 70], [x + 1050, 5300, 2025 + i * 70], 38, c)), ...en(x + 1750, 5150, 0, mesa(1100, 600, 900, C.inox)), ...[0, 1, 2, 3].map((i) => tubo([x + 1900 + i * 150, 5500, 900], [x + 1900 + i * 150, 5500, 1050], 32, [liquido, C.blanco, C.celeste, liquido][i]))];
    n["Concentrado de " + nombre.toLowerCase()] = [caja([x + 6300, 3400, 0], [x + 8150, 4700, 130], C.amarillo), ...en(x + 6400, 3550, 130, x < 30000 ? ibc(liquido) : [...bidon(C.azul), ...en(620, 0, 0, bidon(C.azul)), ...en(1200, 0, 0, bidon(C.azul))].map((g) => g.scale(0.95, 0.95, 1))), ...(x < 30000 ? en(x + 7650, 3750, 130, bidon(C.azul).map((g) => g.scale(0.8, 0.8, 0.9))) : [])];
    n.Rótulos.push(...rotulo(texto, [x + 3000, 9488, 2350], 200, color));
  }
  // La extinción cubre primero el aceite de rectificado.
  n["Extinción del aceite de CBN"] = [...en(40900, 9080, 0, botellas(3)), ...tuberia([[41200, 9200, 1640], [41200, 9200, 3000], [41200, 7900, 3000], [34000, 7900, 3000]], 26, C.rojo), ...[34600, 36200, 37800, 39400].map((x) => tubo([x, 7900, 2990], [x, 7900, 2900], 18, C.inox, 45))];
  n.Residuos = RESIDUOS.flatMap(([, texto, , x, color]) => {
    const ancho = texto === "Lodos CBN" ? 2400 : texto === "Peligrosos" ? 2100 : 1800;
    return [caja([x - 40, 5400, 0], [x + 40, 9450, 1300], C.hormigon), ...banda(x + 60, 5500, x + ancho - 60, 9400, color), caja([x + 120, 9478, 1500], [x + ancho - 120, 9490, 1980], color), ...rotulo(texto, [x + ancho / 2, 9474, 1820], Math.min(120, 1000 / texto.length), C.blanco)];
  });
  n.Residuos.push(...RESIDUOS.flatMap(([, , texto, x], i) => (texto ? rotulo(texto, [x + (i === 4 ? 1200 : 900), 9474, 1620], 70, C.blanco) : [])));
  n["Lodos de rectificado"] = [0, 1].flatMap((i) => [caja([49450, 6100 + i * 1650, 0], [51550, 7500 + i * 1650, 150], C.amarillo), ...en(50500, 6800 + i * 1650, 150, contenedor(C.naranja)), caja([49890, 6290 + i * 1650, 1000], [51110, 7310 + i * 1650, 1030], C.oscuro)]);
  n["Residuos peligrosos"] = [caja([51850, 7300, 0], [53750, 9350, 140], C.amarillo), ...en(51950, 8700, 140, bidon(C.negro)), ...en(52600, 8700, 140, bidon(C.azul)), ...en(53200, 8700, 140, bidon(C.rojo).map((g) => g.scale(0.9, 0.9, 1))), ...en(53800, 5700, 0, armario(1300, 550, 1900, C.amarillo), 90).map((g) => g.translate(0, 0, 0))];
  n["Puesto de residuos"] = [...en(41950, 700, 0, mesa(1300, 650, 900, C.inox)), ...en(42450, 1130, 900, monitor(420)), ...en(41900, 3900, 0, estanteria(1500, 400, 1900, 4, C.azul, (i) => gavetas(1500, 400, 5, [C.amarillo, C.blanco, C.azul, C.amarillo][i])), 90)];
  n["Bolardos"] = [43900, 45700, 47500, 49300, 53300].flatMap((x) => [tubo([x, 4900, 0], [x, 4900, 950], 65, C.amarillo), tubo([x, 4900, 600], [x, 4900, 720], 67, C.negro)]);
  n.Seguridad.push(...en(15400, 2600, 0, lavaojos()), ...en(32900, 2600, 0, lavaojos()), ...[23950, 32980, 41700].flatMap((x) => en(x, 2850, 0, extintor())), ...en(14920, 3500, 0, extintor(), -90), ...en(8900, 3000, 0, extintor(), -90));
  n["Transpaleta"] = transpaleta();
  for (const { nombre } of CIRCUITOS) n["Rollo de " + nombre.toLowerCase()] = [tubo([0, -470, 0], [0, 470, 0], 190, C.blanco), tubo([0, -560, 0], [0, 560, 0], 28, C.oscuro), ...[0, 1, 2].map((i) => caja([-8, -474, 60], [8, 474, 194], C.gris).rotateY((i * 2 * Math.PI) / 3))];
  for (const [flujo, plazas] of Object.entries(PLAZAS_MM)) plazas.forEach((_, i) => {
    n[`Contenedor ${flujo} ${i + 1}`] = contenedor(colorDe(flujo));
    n[`Viruta ${flujo} ${i + 1}`] = virutaDe(flujo);
  });
  n["Contenedores llenos"] = AL_FONDO.flatMap(([flujo, x, nivel]) => [...en(x, 8300, 0, contenedor(colorDe(flujo))), ...en(x, 8300, 130, virutaDe(flujo).map((g) => g.scale(1, 1, 0.7 * nivel)))]);
  return n;
}

// Utillaje, preajuste y mantenimiento
function taller(): Nodos {
  const n = vacios();
  n.Pavimento.push(pavimento(0, 0, 12000, 9500, 0xcbd3d5), pavimento(12000, 0, 20500, 9500, 0xbfc6c4), pavimento(20500, 0, 26000, 9500, 0xc6c4ba), pavimento(26000, 0, 36000, 9500, 0xb1b8b8), ...banda(29200, 300, 32800, 4200, C.amarillo));
  trasdosado(n, 36000);
  mampara(n, [0, 0], [12000, 0], [[4900, 6300]]);
  mampara(n, [12000, 0], [26000, 0], [[5600, 8200]]);
  mampara(n, [26000, 0], [36000, 0], [[3000, 7000]], true);
  mampara(n, [0, 0], [0, 9500], [], true);
  mampara(n, [36000, 0], [36000, 9500], [], true);
  mampara(n, [12000, 0], [12000, 9500], [[2200, 3400]]);
  mampara(n, [20500, 0], [20500, 9500], [[2200, 3400]]);
  mampara(n, [26000, 0], [26000, 9500], [[2200, 3400]]);
  hoja(n, "Puerta de preajuste", [4900, 0], [6300, 0], -70);
  hoja(n, "Puerta entre preajuste y utillaje", [12000, 2200], [12000, 3400], 70);
  hoja(n, "Puerta de repuestos", [20500, 2200], [20500, 3400], 70);
  hoja(n, "Puerta entre repuestos y taller", [26000, 2200], [26000, 3400], -70);
  n.Rótulos.push(...rotulo("Preajuste de herramientas", [2400, -48, 2430], 130, C.azul), ...rotulo("Utillajes y calibres", [18600, -48, 2430], 170, C.azul), ...rotulo("Mantenimiento", [31000, -48, 2430], 240, C.azul), ...rotulo("Repuestos", [23250, 9496, 2430], 170, C.azul), ...rotulo("Utillajes", [16200, 9496, 2430], 170, C.azul), ...rotulo("Preajuste", [7300, 9496, 2430], 170, C.azul), ...rotulo("Taller", [31000, 9496, 2430], 170, C.azul));
  // Preajuste
  n["Banco de montaje de herramientas"] = [...en(700, 8650, 0, banco(4000, 800, 900, C.azul, C.madera)), ...[1300, 2100].flatMap((x) => [caja([x - 90, 8900, 900], [x + 90, 9080, 960], C.oscuro), tubo([x, 8990, 960], [x, 8990, 1010], 48, C.inox)]), ...en(1300, 8990, 1010, cono(120, 20)), ...en(2650, 9150, 970, conos(5, 130)), caja([2580, 9080, 900], [3260, 9220, 970], C.negro), caja([3500, 8800, 900], [3950, 9150, 915], C.verde), ...[0, 1, 2, 3].map((i) => tubo([3560 + i * 90, 8850, 922], [3560 + i * 90, 9100, 922], 7 + i, C.inox))];
  n["Tablero de montaje"] = en(700, 9465, 1350, tablero(2600, 700));
  n["Preajustadora MCONTI LEADER plus"] = [caja([5400, 8600, 0], [7000, 9300, 780], C.blanco), caja([5380, 8580, 780], [7020, 9320, 830], C.granito), caja([5430, 8590, 100], [6970, 8600, 700], C.azul), tubo([5900, 8900, 830], [5900, 8900, 900], 95, C.oscuro, 70), ...en(7350, 9050, 780, monitor(480)), ...en(7100, 8700, 0, mesa(650, 600, 780, C.blanco)), caja([5480, 8584, 420], [5760, 8590, 620], C.blanco)];
  n["Columna de la preajustadora"] = [caja([-130, 0, 0], [130, 220, 900], C.blanco), caja([-60, -8, 40], [60, 0, 880], C.inox)];
  n["Cámara de la preajustadora"] = [caja([-60, -60, -70], [60, 0, 70], C.azul), ...[-1, 1].map((s) => caja([s * 40 - 20 + s * 85, -330, -35], [s * 40 + 20 + s * 85, -40, 35], C.oscuro)), caja([-150, -70, -20], [150, -40, 20], C.oscuro)];
  n["Herramienta en preajuste"] = [...cono(170, 26), caja([18, -8, 170], [36, 8, 194], C.inox)];
  n["Armarios de herramientas"] = [...[0, 1, 2].flatMap((i) => en(650, 1300 + i * 1100, 0, cajonera(1000, 600, 1500, 9, C.azul), 90)), ...en(650, 4900, 0, armario(1000, 550, 1900, C.gris), 90)];
  n["Estante de portaherramientas"] = en(11900, 4300, 0, estanteria(4600, 550, 1900, 4, C.azul, () => [caja([40, 180, 0], [4560, 360, 70], C.negro), ...en(170, 270, 70, conos(17, 262))]), 90);
  n["Mesa de expedición de útiles"] = [...en(8100, 900, 0, mesa(2400, 800, 900, C.inox)), ...en(8300, 1300, 970, conos(6, 150)), caja([8220, 1210, 900], [9160, 1390, 970], C.negro), ...en(10100, 1450, 900, monitor(380))];
  n["Carro de herramientas preparadas"] = carro(900, 600, C.azul, [caja([-420, -220, 0], [420, 220, 60], C.negro), ...en(-330, -110, 60, conos(6, 130)), ...en(-330, 110, 60, conos(6, 130))]);
  // Utillajes y calibres
  const util = (i: number): Formas => [caja([0, 0, 0], [900, 560, 45], C.acero), ...[120, 740].flatMap((x) => [90, 430].map((y) => tubo([x, y, 45], [x, y, 130 + ((i * 37) % 80)], 32, C.inox))), caja([330, 180, 45], [570, 380, 170], i % 2 ? C.azul : C.oscuro), ...[250, 650].map((x) => caja([x - 25, 240, 45], [x + 25, 420, 210], C.amarillo))];
  n["Estanterías de utillajes"] = [0, 1, 2].flatMap((i) => en(12300 + i * 2700, 8500, 0, estanteria(2550, 900, 2100, 4, C.naranja, (k) => [0, 1].flatMap((j) => en(180 + j * 1230, 170, 0, util(i * 3 + k + j))))));
  n["Verificación de utillajes"] = [...en(14400, 5000, 0, marmol(2000, 1100, 850)), ...en(14700, 5250, 850, util(4)), ...en(16050, 5600, 850, alturas()), ...en(16900, 5100, 0, mesa(1100, 800, 850)), ...en(17450, 5600, 850, ordenador())];
  n["Calibres"] = [...[0, 1].flatMap((i) => en(20420, 5000 + i * 1300, 0, cajonera(1200, 600, 1200, 8, C.verde), 90)), ...Array.from({ length: 8 }, (_, i) => tubo([20150, 5150 + i * 290, 1200], [20150, 5150 + i * 290, 1235 + (i % 3) * 20], 45 + (i % 3) * 14, C.inox)), ...rotulo("Calibres", [20452, 6300, 1700], 130, C.azul, "O")];
  n["Mostrador de utillajes"] = [...en(17600, 500, 0, banco(2600, 650, 1000, C.azul)), ...en(18400, 900, 1000, monitor(420)), caja([19300, 700, 1000], [19650, 1000, 1150], C.amarillo)];
  // Repuestos
  n["Estanterías de repuestos"] = [...[0, 1].flatMap((i) => en(20700 + i * 2650, 8800, 0, estanteria(2500, 600, 2100, 6, C.azul, (k) => gavetas(2500, 600, 9, [C.amarillo, C.azul, C.rojo, C.verde][(k + i) % 4], 200)))), ...en(20700, 6300, 0, estanteria(2700, 600, 2100, 6, C.azul, (k) => gavetas(2700, 600, 9, [C.verde, C.amarillo, C.azul][k % 3], 200)))];
  n["Husillo y motores de repuesto"] = [...en(24650, 5000, 0, mesa(1300, 700, 500, C.madera)), ...[24850, 25650].map((x) => caja([x, 5150, 500], [x + 120, 5550, 620], C.madera)), tubo([24750, 5350, 700], [25850, 5350, 700], 95, C.inox), tubo([24730, 5350, 700], [24810, 5350, 700], 140, C.acero), tubo([25050, 5350, 700], [25500, 5350, 700], 125, C.gris), ...en(25100, 1200, 80, bomba(C.gris)), caja([24700, 800, 0], [25600, 1650, 80], C.madera)];
  n["Mesa de repuestos"] = [...en(21000, 700, 0, mesa(1600, 700, 900)), ...en(21900, 1150, 900, ordenador())];
  // Taller
  n["Bancos del taller"] = [...en(26400, 8650, 0, banco(2600, 800, 900, C.verde, C.madera)), ...en(29300, 8650, 0, banco(2600, 800, 900, C.verde, C.madera)), ...en(27000, 8850, 900, tornillo()), ...en(29900, 8850, 900, tornillo()), ...en(27750, 8900, 900, [caja([0, 0, 0], [420, 300, 60], C.oscuro), tubo([120, 150, 60], [120, 150, 150], 60, C.inox), tubo([290, 130, 60], [290, 130, 110], 45, C.acero)])];
  n["Tableros de herramientas"] = [...en(26450, 9465, 1300, tablero(2450, 800)), ...en(29350, 9465, 1300, tablero(2450, 800))];
  n["Taladro de columna"] = en(32700, 8850, 0, taladro());
  n["Portabrocas"] = [tubo([0, 0, -90], [0, 0, 0], 24, C.oscuro, 34), tubo([0, 0, -230], [0, 0, -90], 7, C.inox)];
  n["Esmeriladora"] = en(33700, 8900, 0, esmeriladora());
  n["Prensa hidráulica"] = en(35100, 8700, 0, prensa());
  n["Banco eléctrico"] = [...en(35900, 4200, 0, banco(2400, 750, 900, C.azul), 90), ...en(35500, 4700, 900, monitor(420), -90), caja([35300, 5300, 900], [35750, 5800, 1300], C.gris), ...[0, 1, 2, 3, 4, 5].map((i) => tubo([35298, 5350 + i * 80, 1200], [35284, 5350 + i * 80, 1200], 16, [C.rojo, C.negro, C.verde][i % 3])), caja([35200, 6000, 900], [35700, 6450, 940], C.verde), ...[0, 1, 2].map((i) => caja([35280 + i * 130, 6080, 940], [35360 + i * 130, 6360, 1000], i % 2 ? C.oscuro : C.gris))];
  n["Consignación"] = [...en(35955, 2700, 1050, consignacion(), -90), ...rotulo("Bloqueo", [35950, 2200, 2000], 130, C.rojo, "O")];
  n["Plan de mantenimiento"] = [...en(26045, 3900, 900, pizarra(2700, 1250), 90), ...rotulo("Plan de mantenimiento", [26048, 5250, 2240], 95, C.azul, "E")];
  n["Mesa de coordinación"] = [...en(26900, 6900, 0, mesa(1600, 800, 740, C.madera)), ...en(27700, 7300, 740, ordenador()), ...[0, 1, 2].map((i) => caja([27020 + i * 80, 7400, 740], [27085 + i * 80, 7640, 1050], [C.azul, C.verde, C.naranja][i]))];
  n["Silla de coordinación"] = en(27700, 6620, 0, silla(C.azul));
  n.Seguridad.push(...en(28700, 95, 0, extintor(), 180), ...en(6700, 95, 0, extintor(), 180), ...en(19900, 8300, 0, extintor()), ...en(35900, 7400, 0, lavaojos().map((g) => g.scale(1, 1, 1)), 0).map((g) => g.translate(-250, 0, 0)));
  for (const i of [1, 2]) n["Carro de mantenimiento " + i] = carroHerramientas();
  return n;
}

/** Partes que se mueven o que no se dibujan en su sitio: posición y giro en reposo. */
export const SUELTAS_MM = {
  columna: [5900, 9080, 830], herramienta: [5900, 8900, 900], portabrocas: [32700, 8720, 1380], preparadas: [10700, 1900, 0],
  rollo: [560, 7750, 2050], // desde la esquina de su circuito
};
export const recintos: Record<Zona, Recinto> = {
  "SUP-03": {
    nombre: "Laboratorio de metrología", ancho: 24000, fondo: 10000, nodos: laboratorio,
    nudos: {
      puerta: [11700, -300], entrada: [11700, 900], recepcion: [11700, 2700], metro_a: [9600, 2700], metro_b: [8300, 2700], metro: [6400, 2900], metro_c: [4060, 3150], metro_o: [2300, 3400], metro_p: [1250, 3900], metro_q: [1250, 7700], metro_e: [6900, 7700], metro_n: [4080, 7700], analisis_a: [11700, 3700], analisis_b: [11700, 4900], analisis: [11700, 7400],
      extra_a: [13400, 2700], extra_b: [14700, 2700], extra: [16800, 3700], extra_al: [15600, 5400], extra_fe: [18100, 5400], micro_a: [19000, 2700], micro_b: [20200, 2700], micro: [22300, 3300], micro_n: [22300, 7300], micro_o: [20350, 7300],
    },
    tramos: [["puerta", "entrada"], ["entrada", "recepcion"], ["recepcion", "metro_a"], ["metro_a", "metro_b"], ["metro_b", "metro"], ["metro", "metro_c"], ["metro_c", "metro_o"], ["metro_o", "metro_p"], ["metro_p", "metro_q"], ["metro_q", "metro_n"], ["metro", "metro_e"], ["metro_e", "metro_n"], ["recepcion", "analisis_a"], ["analisis_a", "analisis_b"], ["analisis_b", "analisis"], ["recepcion", "extra_a"], ["extra_a", "extra_b"], ["extra_b", "extra"], ["extra", "extra_al"], ["extra", "extra_fe"], ["extra", "micro_a"], ["micro_a", "micro_b"], ["micro_b", "micro"], ["micro", "micro_n"], ["micro_n", "micro_o"]],
    lugares: {
      cmm_delante: { nudo: "metro_c", sitio: [4060, 4480, 0] }, cmm_detras: { nudo: "metro_n", sitio: [4080, 6830, 180] }, carro_delante: { nudo: "metro_c", sitio: [4140, 4150, -90] }, carro_detras: { nudo: "metro_n", sitio: [4140, 7100, -90] }, mando_cmm: { nudo: "metro_o", sitio: [2590, 4640, 0], h: 750, alto: 540 }, bandeja: { nudo: "metro_q", sitio: [900, 8330, 0] }, rugosidad: { nudo: "metro_q", sitio: [1700, 8330, 0], h: 850 }, trazado: { nudo: "metro_n", sitio: [5400, 8180, 0], h: 850 }, patrones: { nudo: "metro_o", sitio: [1150, 2800, 90] },
      atemperado: { nudo: "metro_e", sitio: [7850, 6200, -90] }, registro: { nudo: "recepcion", sitio: [13180, 3080, 0], h: 740, alto: 540 }, estante: { nudo: "recepcion", sitio: [10350, 3180, 0] }, mostrador: { nudo: "recepcion", sitio: [12960, 1430, 180] }, carro: { nudo: "entrada", sitio: [10500, 1400, 90] },
      extraccion_Al: { nudo: "extra_al", sitio: [15050, 7800, 0] }, extraccion_Fe: { nudo: "extra_fe", sitio: [17900, 7800, 0] },
      balanza: { nudo: "analisis", sitio: [9620, 8330, 0] }, estufa: { nudo: "analisis", sitio: [10480, 8250, 0] }, membranas: { nudo: "analisis", sitio: [12500, 8330, 0] },
      corte: { nudo: "micro_o", sitio: [20300, 8170, 0] }, embutido: { nudo: "micro_n", sitio: [21230, 8300, 0], h: 850 }, pulido: { nudo: "micro_n", sitio: [21700, 8270, 0], h: 850 }, microscopio: { nudo: "micro_n", sitio: [22700, 8450, 0], h: 850 }, dureza: { nudo: "micro_n", sitio: [23500, 8330, 0], h: 850 },
    },
    puertas: [
      { nodo: "Puerta del laboratorio", centro: [11700, 0], corre: [-680, 0] }, { nodo: "Puerta del laboratorio derecha", centro: [11700, 0], corre: [680, 0] }, { nodo: "Puerta de metrología", centro: [9000, 2700], corre: [0, -960] }, { nodo: "Puerta de extracción", centro: [14000, 2700], corre: [0, -960] },
      { nodo: "Puerta de metalografía", centro: [19600, 2700], corre: [0, -960] }, { nodo: "Puerta de análisis", centro: [11700, 4200], corre: [960, 0] },
    ],
  },
  "SUP-05-06": {
    nombre: "Fluidos, viruta y residuos", ancho: 54000, fondo: 10000, nodos: fluidos,
    nudos: { puerta: [47000, -300], residuos: [47000, 3200], residuos_o: [43600, 3000], paso: [40000, 1700], ...Object.fromEntries(CIRCUITOS.flatMap(({ x }, i) => [[`frente_${i}`, [x + 4200, 1700]], [`cubeto_${i}`, [x + 4200, 4100]]])), sala_a: [13200, 1700], electrica: [13200, -500], electrica_b: [13200, 1200], compresores: [7400, -500], compresores_b: [7400, 1200], compresores_c: [6800, 3600] },
    tramos: [["puerta", "residuos"], ["residuos", "residuos_o"], ["residuos_o", "paso"], ["paso", "frente_2"], ["frente_2", "frente_1"], ["frente_1", "frente_0"], ...CIRCUITOS.map((_, i): [string, string] => [`frente_${i}`, `cubeto_${i}`]), ["frente_0", "exterior"], ["exterior", "electrica"], ["electrica", "electrica_b"], ["electrica", "compresores"], ["compresores", "compresores_b"], ["compresores_b", "compresores_c"]],
    lugares: {
      ...Object.fromEntries(CIRCUITOS.flatMap(({ x }, i) => [
        [`muestra_${i}`, { nudo: `cubeto_${i}`, sitio: [x + 2300, 4720, 0] }], [`bombas_${i}`, { nudo: `cubeto_${i}`, sitio: [x + 4500, 5150, 0] }], [`lodo_${i}`, { nudo: `cubeto_${i}`, sitio: [x + KNOLL_MM[0] + 380, KNOLL_MM[1] - 1330, 0] }],
      ])),
      transpaleta: { nudo: "residuos", sitio: [APARCADA_MM[0] + TIMON_MM, APARCADA_MM[1], 90] }, pesada: { nudo: "residuos_o", sitio: [42500, 1720, 180] }, compresor: { nudo: "compresores_c", sitio: [6050, 6780, 0] }, cuadro: { nudo: "electrica_b", sitio: [12300, 8150, 0] },
    },
    puertas: [{ nodo: "Puerta de compresores", centro: [7400, 0], corre: [-1560, 0] }, { nodo: "Puerta de la sala eléctrica", centro: [13200, 0], corre: [-1160, 0] }],
  },
  "SUP-04": {
    nombre: "Utillaje y mantenimiento", ancho: 36000, fondo: 10000, nodos: taller,
    nudos: { puerta: [31000, -300], taller: [31000, 2800], taller_n: [31000, 7300], taller_e: [34000, 6200], taller_b: [34000, 2800], taller_o: [28300, 5700], repuestos_b: [26600, 2800], repuestos_a: [25400, 2800], repuestos: [23200, 3000], repuestos_n: [24000, 7500], repuestos_c: [24000, 3000], util_b: [21100, 2800], util_a: [19900, 2800], util: [16200, 3000], util_e: [18900, 4300], util_n: [18900, 7600], pre_b: [12600, 2800], pre_a: [11400, 2800], pre: [6500, 3300], pre_n: [6500, 7700], pre_o: [2700, 7700] },
    tramos: [["puerta", "taller"], ["taller", "taller_o"], ["taller_o", "taller_n"], ["taller", "taller_n"], ["taller", "taller_b"], ["taller_b", "taller_e"], ["taller_e", "taller_n"], ["taller", "repuestos_b"], ["repuestos_b", "repuestos_a"], ["repuestos", "repuestos_c"], ["repuestos_c", "repuestos_a"], ["repuestos_c", "repuestos_n"], ["repuestos", "util_b"], ["util_b", "util_a"], ["util_a", "util"], ["util_a", "util_e"], ["util_e", "util_n"], ["util", "pre_b"], ["pre_b", "pre_a"], ["pre_a", "pre"], ["pre", "pre_n"], ["pre_n", "pre_o"]],
    lugares: {
      montaje: { nudo: "pre_o", sitio: [1300, 8330, 0] }, medida: { nudo: "pre_n", sitio: [5950, 8200, 0], h: 900 }, datos: { nudo: "pre_n", sitio: [7380, 8330, 0], h: 780 }, cajones: { nudo: "pre", sitio: [1150, 2900, 90] }, portas: { nudo: "pre", sitio: [10850, 5600, -90] }, expedicion: { nudo: "pre", sitio: [8800, 2050, 180], h: 900 },
      utillaje: { nudo: "util", sitio: [15300, 4650, 0], h: 900 }, calibres: { nudo: "util_e", sitio: [19350, 6000, -90], h: 1200 }, estante_util: { nudo: "util_n", sitio: [16300, 8000, 0] }, mostrador: { nudo: "util_a", sitio: [18700, 1550, 180], h: 1000 },
      gavetas: { nudo: "repuestos_n", sitio: [24500, 8300, 0] }, pedido: { nudo: "repuestos", sitio: [21900, 1780, 180] }, coordinacion: { nudo: "taller_o", sitio: [27700, 6620, 0], h: 740, alto: 540 }, plan: { nudo: "taller_o", sitio: [26650, 5200, 90] },
      banco_1: { nudo: "taller_n", sitio: [27250, 8250, 0] }, banco_2: { nudo: "taller_n", sitio: [30150, 8250, 0] }, taladro: { nudo: "taller_n", sitio: [32700, 8250, 0], h: 1000 }, esmeril: { nudo: "taller_e", sitio: [33700, 8330, 0] }, prensa: { nudo: "taller_e", sitio: [35000, 8050, 0] }, electrico: { nudo: "taller_e", sitio: [34750, 5400, -90] }, bloqueo: { nudo: "taller_b", sitio: [35300, 2200, -90] },
      carro_1: { nudo: "taller_b", sitio: [33600, 1500, -90] }, carro_2: { nudo: "taller_b", sitio: [33600, 3700, -90] },
    },
    puertas: [
      { nodo: "Puerta de preajuste", centro: [5600, 0], corre: [1360, 0] }, { nodo: "Puerta entre preajuste y utillaje", centro: [12000, 2800], corre: [0, -1160] }, { nodo: "Puerta de repuestos", centro: [20500, 2800], corre: [0, -1160] }, { nodo: "Puerta entre repuestos y taller", centro: [26000, 2800], corre: [0, -1160] },
    ],
  },
};
// Entre la fila de circuitos y las salas cerradas se pasa por fuera, por el borde del pasillo.
recintos["SUP-05-06"].nudos.exterior = [16200, -500];

export const dibujar = (zona: Zona) => modelo(Object.fromEntries(Object.entries(recintos[zona].nodos()).filter(([, f]) => f.length)));
