import type { Milimetros } from "./datos.mjs";

type Punto = { nodo?: string; xyz: Milimetros[] };
export type Puntos = Record<string, Punto>;
export type Sitios = Record<string, number[]>;
type Apoyos = Record<string, number[] | number[][]>;
export interface Portico {
  cenital: boolean; cuna?: boolean; columna?: string; salida_mm?: Milimetros[];
  dedos?: string; y_mm: Milimetros; alto_mm: Milimetros;
}
export interface Pieza {
  nodo: string; centro_mm: Milimetros[]; medio_mm: Milimetros[]; step_grados: number[];
  giro_grados?: number; agarre_mm?: Milimetros[]; volcada?: boolean; operaciones?: string[];
  sitios?: Sitios; sitios_pieza?: Apoyos;
}
export interface Util {
  mando: string; punta_mm: Milimetros[]; hacia: number[]; radio_mm?: Milimetros;
  ancho_mm?: Milimetros; estorba_mm?: Milimetros[]; alcance_mm?: Milimetros[];
}
export interface Movimiento {
  nodos: string[]; mando: string; entre?: number[]; desplaza_mm?: Milimetros[];
  eje: number[]; centro_mm: Milimetros[]; vueltas?: number; giro_grados: number;
  estira?: { desde_mm: Milimetros; veces: number };
}
export interface Lugar { giro_grados: number; desplaza_mm: Milimetros[] }
export interface Amarre {
  modelo: string; operaciones?: string[]; marco?: number; con_pieza?: boolean; lugar: Lugar;
}
export interface Anexo {
  modelo: string; operaciones?: string[]; lugar?: Lugar; techo_mm: Milimetros;
  lugares: Sitios; nodos?: Record<string, string>; suelo_mm?: number[][];
}
export interface Ficha {
  operario_mm: Milimetros[]; husillo_mm: Milimetros[]; cero_mm: Milimetros[]; acceso_mm: Milimetros;
  puesto: {
    brazos_mm: Milimetros[]; sitios: Sitios; sitios_pieza: Apoyos; puntos: Puntos; mira_mm: Milimetros[];
    llega?: string; espera_mm?: Milimetros[]; portico: Portico; colgada_mm?: Milimetros; carretilla_mm?: Milimetros[][];
  };
  puntos?: Puntos; piezas: Pieza[]; utiles: Util[]; movimientos: Movimiento[];
  tareas: Record<string, Record<string, string>>;
  amarres: Amarre[]; anexos?: Anexo[]; indexado_reposo?: number;
  cuelga?: { fijos: string[]; nodos: string[]; puntos: Puntos };
  dotacion?: { nodo: string; operaciones: string[] }[];
  utillaje?: { nodos: string[]; operaciones: string[] }[];
  carcasa?: string[]; ocultar?: string[]; desde?: number[];
}
export type Fichas = Record<string, Ficha>;
