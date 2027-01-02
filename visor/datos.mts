// Los números del paquete se aceptan directamente. Las medidas ya tipadas no se pueden intercambiar.
type Medida<U extends string> = number & { readonly unidad?: U };
export type Segundos = Medida<"s">;
export type Metros = Medida<"m">;
export type Milimetros = Medida<"mm">;
export type PuntoM = [x: Metros, y: Metros];
export type XYZmm = [x: Milimetros, y: Milimetros, z: Milimetros];
export type Familia = "CUL" | "TAP" | "CIG";
export type Especialidad = "mec" | "elec" | "poli";
export type Intervencion = "recarga" | "sustitucion" | "verificacion";
export interface Intervalo { inicio_s: Segundos; fin_s: Segundos }
export interface Puesto { recurso: string; unidad: number }
export interface Unidad extends Puesto { bloque: string; maquina: number; grupo: string }
interface Lote extends Intervalo { familia: Familia; piezas: number[] }
interface Trabajo extends Puesto, Lote {
  id: number;
  ciclo: number;
  operacion: string;
  fase: number;
  solicitud_s: Segundos;
  persona: number | null;
  visitas: number[];
  intervencion?: Intervencion | null;
  con_ajuste?: boolean | null;
}
export type Fase = Trabajo & { tipo: "fases" };
export type Ocupacion = Fase | (Trabajo & { tipo: "esperas_personal" }) |
  (Puesto & Intervalo & {
    tipo: "incidentes";
    id: number;
    familia: Familia | null;
    piezas: number[];
    ciclo: number | null;
    operacion: string | null;
    fase?: never;
    persona?: never;
    parada: boolean;
    preventiva?: boolean;
    tecnico?: Especialidad | null;
    aviso_s: Segundos;
    reparacion_s: Segundos;
    retencion_s: Segundos;
    decision: string;
  }) | (Puesto & Lote & {
    tipo: "bloqueos"; id: number; ciclo: number;
    operacion?: never; fase?: never; persona?: never;
  });
export interface Mision extends Lote {
  tipo: "misiones";
  id: number;
  tramo: [Familia, number, number];
  flota: string;
  origen: string;
  destino: string;
  vehiculo: number | null;
  recogida_s: Segundos;
  entrega_s: Segundos;
  listo_s: Segundos;
  retorno_s: Segundos;
  deposito_s: Segundos;
}
export type Cola = Lote & Puesto & { tipo: "colas"; id: number; ciclo: number };
export type Evento = Ocupacion | Mision | Cola | (Lote & (
  | { tipo: "retenciones"; paso: number }
  | { tipo: "esperas_transporte"; origen: string }
  | { tipo: "esperas_destino"; destino: string }
  | { tipo: "laboratorio" }
)) | Ensayo | Preventivo;
/** Ensayo o, sin equipo, recogida de muestras. El técnico lo atiende hasta `libre_s` y el equipo sigue solo. */
export type Ensayo = Lote & { tipo: "ensayos"; equipo: string | null; libre_s: Segundos };
/** Bloque de mantenimiento preventivo que ocupa a una especialidad sin detener una máquina concreta. */
export type Preventivo = Intervalo & { tipo: "preventivos"; tecnico: Especialidad; familia?: null; piezas: number[] };
export type Tabla = [string[], ...unknown[][]];
export interface Paso { nombre: string; manual: boolean; s: Segundos }
export type Ruta = Record<string, { recurso: string; familia: Familia; fases: Paso[] }>;
export interface Receta {
  recorrido: Record<string, [Milimetros, Milimetros, Milimetros, number, Milimetros?, Milimetros?][]>;
  rapido_mm_min: number;
  junta_z_mm: Milimetros;
  diametros_mm: Milimetros[];
  ejes: PuntoMm[];
  avance_s: Segundos;
  carrera_mm: Milimetros;
  volumen_step_cm3: number;
  fresa: { ap_mm: Milimetros; n_rpm: number; dc_mm: number; dcx_mm: number; plaquitas: number };
}
type PuntoMm = [Milimetros, Milimetros];
export interface Modelo {
  unidades: Unidad[];
  ruta: Ruta;
  tapa: Receta;
  plano: { largo_m: Metros; ancho_m: Metros; elementos: {
    id: string; x_m: Metros; y_m: Metros; ancho_m: Metros; alto_m: Metros; categoria: string; corriente: string
  }[] };
  dotacion: Record<string, number>;
  flota: Record<string, number>;
  plazas: Record<string, number>;
}
export type Bastidor = [id: string, circuito: string, familia: Familia];
export type Cambio = [Segundos, number, string, number, string];
export interface Camion {
  id: string; flujo: string; puerta: string; plazas: number; conjunto: string; familia: Familia;
  trae: number; lleva: number; cita_s: Segundos; llegada_s: Segundos; admision_s: Segundos;
  fases: (Intervalo & { nombre: string; ruta: string | null })[];
}
export type Objeto = ["camion", string] | ["bastidor", number];
export interface Movimiento {
  bastidor: number; toma_s: Segundos; deja_s: Segundos; origen: string; destino: string;
  medio: string; unidad: string; piezas: number; ref: string;
}
export interface Logistica {
  sectores?: Record<string, string>;
  bastidores: Bastidor[];
  apertura: [string, number, string][];
  cambios: Cambio[];
  movimientos: Tabla;
  vias: [number, PuntoM[]][];
  vueltas: [number, Segundos, Segundos, string, PuntoM[]][];
  camiones: Camion[];
  avisos: [Segundos, string, Familia | null, string][];
}
export interface Paquete {
  modelo: Modelo;
  energia_parcial?: {
    criterio: string;
    bandas: Record<"inferior"|"superior", { kwh:number; kwh_por_conforme: number|null }>;
  };
  config: Intervalo & {
    maquinas?: string[];
    nominal_s?: number;
    intervalo_s?: number;
    intervalos_s?: Record<Familia, number>;
    escenario?: string;
    tecnicos?: Record<string,number>;
    cambios?: Record<string,unknown>;
    fallo: (Puesto & { inicio_s: Segundos }) | null;
    calendario?: { inicio: string; dia_productivo: string };
  };
  piezas: (Intervalo & { pieza: number; familia: Familia; clasificacion_s?: number; rechazo?: boolean })[];
  eventos: Record<Evento["tipo"], Tabla>;
  balance: Record<Familia, { inicial: number; entradas: number; buenas: number; rechazos: number; final: number }>;
  logistica?: Logistica;
}
