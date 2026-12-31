import type { Familia, Ocupacion, Modelo, Puesto } from "./datos.mjs";
// Textos de la interfaz. Los códigos del motor solo aparecen como referencia junto al nombre real.
export const ESTADOS = {
  incidentes: "Parada",
  bloqueos: "Bloqueo",
  esperas_personal: "Espera de personal",
  fases: "Automático",
  manual: "Manual",
  libre: "Libre",
};
export const ALERTAS = new Set(["incidentes", "bloqueos", "esperas_personal"]);
export const LINEAS = { CUL: "Culata", TAP: "Tapa", CIG: "Cigüeñal" };

const PUESTOS: Record<string, string> = {
  recepcion: "Recepción aluminio",
  "CUL-01-BRUTO": "Base de culata",
  "CUL-01-A": "Cierres y laterales",
  "CUL-01-CIERRES": "Guías y asientos",
  banco_culata: "Rebabado de culata",
  lavadora_culata: "Lavado de culata",
  metrologia_culata: "Control de culata",
  centro_tapa: "Mecanizado de tapa",
  banco_tapa: "Rebabado de tapa",
  lavadora_tapa: "Lavado de tapa",
  control_tapa: "Control de tapa",
  recepcion_ciguenal: "Recepción cigüeñal",
  centradora_OP15: "Centrado por masas",
  torno_pistas_OP20: "Torneado de pistas",
  turn_mill_OP30_40_50: "Fresado de apoyos",
  centro_taladrado_OP60_110: "Taladrado",
  celda_induccion_OP70: "Temple por inducción",
  horno_revenido_OP80: "Revenido",
  rectificadora_cbn_OP90: "Rectificado",
  torno_extremos_OP100: "Torneado de extremos",
  desbarbado_lavado_OP120: "Lavado de cigüeñal",
  equilibradora_OP130: "Equilibrado",
  control_final_OP140: "Control de cigüeñal",
};
const MODELOS: Record<string, string> = {
  "schenck-400-tbtz": "Schenck 400 TBTZ, envolvente de estudio",
  "haas-st-30l": "Haas ST-30L, CAD del fabricante",
  "widma-oh900": "WIDMA Flex OH-900, referencia geométrica",
  "lagun-l2000": "Lagun L2000, reconstrucción",
  "mecwash-mwx600": "MecWash MWX600, reconstrucción",
  "komatsu-gpm320": "Komatsu NTC GPM320, reconstrucción",
  "nabertherm-w2200": "Nabertherm W 2200/60 A, reconstrucción",
  "inductoheat-crankpro": "Inductoheat CrankPro, reconstrucción",
  "junker-jucrank-3s": "JUNKER JUCRANK 3S, reconstrucción",
  "noyen-compact-800": "NOYEN Compact 800, reconstrucción",
  "cemb-zbk200-ta": "CEMB ZBK200-TA, reconstrucción",
  "lpw-powerjet-1400": "LPW PowerJet 1400 T2, reconstrucción",
  "vetter-ps-250": "Vetter PRAKTIKUS PS, reconstrucción",
  "banco-recepcion": "Banco de recepción, diseño propio",
  "banco-rebabado": "Banco de rebabado, diseño propio",
  "banco-control-final": "Banco de control, diseño propio",
  "banco-ciguenal": "Banco de cigüeñales, diseño propio",
};
export const modelo = (id: string) => MODELOS[id];
export const grupo = (recurso: string) => PUESTOS[recurso];
export const puesto = (u: Puesto) => grupo(u.recurso) + " " + (u.unidad + 1);

// Los nombres de fase del motor no llevan tildes y separan palabras y decimales con guiones bajos.
export function fase(nombre: string) {
  const texto = nombre
    .replace(/(\d)[_.](?=\d)/g, "$1,")
    .replaceAll("_", " ")
    .replace("ATC a", "cambio a")
    .replace(/cion\b/g, "ción")
    .replace("diametros", "diámetros");
  return texto[0].toUpperCase() + texto.slice(1);
}

// Grupos de la lista, con los puestos en el orden de la ruta. La recepción sirve a dos familias.
export function lineas({ unidades, ruta }: Modelo) {
  const recursos = new Map<string, Set<Familia>>();
  for (const { recurso, familia } of Object.values(ruta))
    recursos.set(recurso, (recursos.get(recurso) ?? new Set()).add(familia));
  const grupos = new Map<string, number[]>();
  for (const [recurso, familias] of recursos) {
    const linea =
      familias.size > 1 ? "Común a culata y tapa" : LINEAS[[...familias][0]];
    if (!grupos.has(linea)) grupos.set(linea, []);
    unidades.forEach(
      (u, i) => u.recurso === recurso && grupos.get(linea)!.push(i),
    );
  }
  return grupos;
}

export const colores = {
  libre: 0x8191a0,
  fases: 0x008578,
  manual: 0x2274c9,
  esperas_personal: 0xf2ae35,
  bloqueos: 0xed673b,
  incidentes: 0xb33961,
};
export const estado = (e?: Ocupacion): keyof typeof ESTADOS =>
  !e ? "libre" : e.tipo === "fases" && e.persona != null ? "manual" : e.tipo;

export const resaltarCorte = process.env.PLANTASIM_CORTE_VERDE === "1";
export const COLOR = {
  bruto: 0x8b8a86,
  semi: 0xaeb6bc,
  final: 0xdde4e8,
  ahora: 0x12a594,
  caliente: 0xff6a1c,
};
