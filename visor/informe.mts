import type { Metros, Milimetros, Mision, Ocupacion, Segundos, Unidad } from "./datos.mjs";
import type { Avance, Turno } from "./turno.mjs";

/** Lo que hace una persona de los recintos de apoyo y dónde está, en mm del plano. */
interface Tarea { nombre: string; texto: string; sitio: Milimetros[] }
interface Graficos<C> {
  planta(turno: Turno, ocupadas: Map<string, Ocupacion>, viajes: Mision[], t: Segundos, seleccion: number,
    zancada: boolean, campo: C, interior: boolean): { presentes: number; gesto: string; tareas: Tarea[] };
  vacio(): void;
  tapa(historial: Ocupacion[], t: Segundos, actual?: Ocupacion): {
    v: number; pose: { xyz: number[]; avance: number } | null; corte_s: Segundos;
  };
  pieza(actual: Avance): { op: string; corta: number[] | null; trabaja: boolean };
}
// Lo que cuenta la interfaz en cada instante, sin dibujarlo.
import { colores, estado } from "./nombres.mjs";
import { ESTADOS, LINEAS, fase, puesto } from "./nombres.mjs";
import { COLOR } from "./nombres.mjs";
import { clave, cuantos, faseEn } from "./turno.mjs";

export const VISTAS = { planta: "Planta", plano: "Cenital", foco: "Puesto", pieza: "Pieza" };
// Vistas de almacenes, muelles y patio, con una jornada abierta.
export const VISTAS_RECINTO = { recepcion: "Recepción", expedicion: "Expedición", pasillo: "Pasillo", patio: "Patio", aparcamiento: "Aparcamiento", entrada: "Entrada", porteria: "Portería" };
/** Vistas de los recintos de apoyo de la fachada norte, con el tramo de nave en metros que abarca cada una. */
export const VISTAS_SERVICIOS = { metrologia: "Metrología", limpieza: "Limpieza técnica", fluidos: "Fluidos", residuos: "Residuos", utillaje: "Utillaje", taller: "Mantenimiento" };
const TRAMO_M: Record<keyof typeof VISTAS_SERVICIOS, [Metros, Metros]> = { metrologia: [55, 69], limpieza: [64, 79], fluidos: [80, 121.9], residuos: [121.9, 134], utillaje: [139, 159], taller: [159, 175] };
export const PISOS = { baja: "Baja", oficina2: "Segunda", oficina3: "Tercera" };
// Desde esta velocidad las personas se desplazan sin mover las piernas.
export const SIN_ZANCADA = 30;
export const velocidades = (modo: string) =>
  modo === "pieza"
    ? { inicial: 1, valores: [0.25, 1, 4, 10] }
    : modo in VISTAS_RECINTO || modo in VISTAS_SERVICIOS
      ? { inicial: 10, valores: [1, 4, 10, 30, 60, 120] }
      : { inicial: 60, valores: [1, 10, 30, 60, 120] };
import { resaltarCorte } from "./nombres.mjs";
const COLORES_PIEZA: [string, number][] = [
  [resaltarCorte ? "En curso" : "Corte reciente", resaltarCorte ? COLOR.ahora : 0xe2e6e9],
  ["Bruto", COLOR.bruto],
  ["Semiacabado", COLOR.semi],
  ["Acabado", COLOR.final],
];
const COLORES_TAPA: [string, number][] = [
  ["Sobrematerial de junta", 0x138787],
  ["Piel de fundición", COLOR.bruto],
  ["Aprietes", 0x365d9b],
];
export const formato = (n: number) => n.toLocaleString("es-ES", { maximumFractionDigits: 3 });
const milimetros = (v: number) => v.toLocaleString("es-ES", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const hora = (t: Segundos) => new Date(t * 1000).toISOString().slice(11, 19);
const formatoFecha = (partes: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat("es-ES", { timeZone: "UTC", ...partes });
const DIA_SEMANA = formatoFecha({ weekday: "long", day: "numeric", month: "long" }),
  DIA_MES = formatoFecha({ day: "numeric", month: "long" }),
  DIA_CORTO = formatoFecha({ day: "numeric", month: "short" });
const enFecha = (t: Segundos, formato_: Intl.DateTimeFormat) => formato_.format(t * 1000);
/** Día civil de un instante. Un turno suelto no lo tiene. */
export const fecha = (turno: Turno, t: Segundos) => (turno.origen_s ? enFecha(t + turno.origen_s, DIA_SEMANA) : "");
/** Rótulos de la barra de tiempo, repartidos por igual. A medianoche va el día que empieza. */
export function horario({ config: { inicio_s, fin_s }, origen_s }: Turno) {
  const paso = fin_s - inicio_s > 43200 ? 7200 : 3600;
  return Array.from({ length: (fin_s - inicio_s) / paso + 1 }, (_, k) => {
    const t = inicio_s + k * paso + origen_s;
    return origen_s && t % 86400 === 0 ? enFecha(t, DIA_CORTO) : new Date(t * 1000).getUTCHours() + " h";
  });
}
export const duracion = (s: Segundos) =>
  s < 120
    ? Math.ceil(s) + " s"
    : s < 3600
      ? Math.ceil(s / 60) + " min"
      : Math.floor(s / 3600) + " h " + Math.floor((s % 3600) / 60) + " min";

export const esTapa = (modo: string, u: Unidad) => modo === "pieza" && u.recurso === "centro_tapa";
// Muestras de color de la vista. Las de estado llevan su clave y las de pieza, su tono.
export function leyenda(modo: string, u: Unidad): { texto: string; k?: string; tono: number }[] {
  if (modo !== "pieza") return Object.entries(ESTADOS).map(([k, texto]) => ({ texto, k, tono: colores[k as keyof typeof colores] }));
  return (esTapa(modo, u) ? COLORES_TAPA : COLORES_PIEZA).map(([texto, tono]) => ({ texto, tono }));
}
export function nota(modo: string, u: Unidad) {
  if (esTapa(modo, u))
    return "Las trayectorias son las de la receta, contrastadas con Fusion Manufacture. La herramienta espera en el punto de cambio la reserva de tiempo de cada fase. El doble brazo, los gestos y el momento de cada apriete dentro de la fase son ilustrativos.";
  if (modo === "pieza")
    return "Las superficies del CAD se agrupan por operación. La máquina del puesto trabaja la misma superficie a la vez. El orden de las pasadas, los giros y las herramientas del cigüeñal son ilustrativos. La duración es la del motor.";
  if (modo in VISTAS_SERVICIOS)
    return "El motor da los ensayos del laboratorio, la recogida de muestras, las averías y su duración. El resto de las tareas, quién repara y la hora de cada viaje de viruta son ilustrativos. La distribución interior y los equipos sin modelo son esquemáticos. Las salas se dibujan sin techo.";
  if (modo in PISOS) return "La ocupación de las oficinas es ilustrativa.";
  return "Los gestos son una propuesta de método sin cronometrar en taller. Los equipos de carga están en la distribución en planta, pero su forma es esquemática. Las carreras sin fuente son ilustrativas. La duración de la fase es la del motor. La vista no acredita holguras, ergonomía ni colisiones.";
}
/** Título del turno e instante y puesto con los que se abre. */
export function apertura({ config, modelo, origen_s }: Turno) {
  const averia = config.fallo;
  const i = modelo.unidades.findIndex((u) =>
    averia ? u.recurso === averia.recurso && u.unidad === averia.unidad : u.recurso === "centro_tapa",
  );
  const t = averia?.inicio_s ?? config.inicio_s;
  const titulo = averia
    ? "Avería en " + puesto(modelo.unidades[i]).toLowerCase() + " a las " + hora(t + origen_s).slice(0, 5)
    : config.calendario
      ? "Jornada del " + enFecha(Date.parse(config.calendario.dia_productivo) / 1000, DIA_MES)
      : "Turno de referencia";
  return { i, t, titulo };
}

/** Qué ocupa cada puesto y qué transportes hay en marcha. */
export function situar(turno: Turno, t: Segundos) {
  const ocupadas = new Map<string, Ocupacion>(),
    viajes: Mision[] = [];
  for (const e of turno.activos(t))
    if (e.tipo === "misiones") viajes.push(e);
    else if (e.tipo !== "colas" && "recurso" in e) ocupadas.set(clave(e), e);
  return { ocupadas, viajes, estados: turno.modelo.unidades.map((u) => estado(ocupadas.get(clave(u)))) };
}

const INTERVENCIONES = {
  recarga: "Recarga de herramienta preajustada",
  sustitucion: "Sustitución manual de herramienta",
  verificacion: "Verificación de primera pieza",
};
const tareaDe = (turno: Turno, e: Ocupacion) => {
  if (e.fase) return fase(turno.modelo.ruta[e.operacion!].fases[e.fase - 1].nombre);
  if ((e.tipo === "fases" || e.tipo === "esperas_personal") && e.intervencion) {
    const base = INTERVENCIONES[e.intervencion];
    return e.con_ajuste ? base + " y ajuste" : base;
  }
  return "Preparación o tarea auxiliar";
};
function piezas({ familia, piezas: ids }: Ocupacion) {
  if (!familia || !ids?.length) return "";
  return LINEAS[familia] + " " + (ids.length > 4 ? ids[0] + " y " + (ids.length - 1) + " más" : ids.join(", "));
}
function siguientes(turno: Turno, u: Unidad, t: Segundos, limite: number) {
  const historial = turno.porPuesto.get(clave(u)) ?? [];
  const i = cuantos(historial, (p) => p.inicio_s <= t);
  return historial.slice(i, i + limite);
}
/** Cambia cuando cambian los datos de `ficha`: con el evento en curso o, si el puesto está libre, con el siguiente. */
export function suceso(turno: Turno, u: Unidad, e: Ocupacion | undefined, t: Segundos) {
  const { tipo, id, inicio_s } = e ?? siguientes(turno, u, t, 1)[0] ?? {};
  return [e ? "ahora" : "libre", tipo, id ?? inicio_s].join("/");
}
/** Datos del puesto con el evento `e` en curso y sus próximas tareas. */
export function ficha(turno: Turno, u: Unidad, e: Ocupacion | undefined, t: Segundos) {
  const tarea = !e
    ? ""
    : e.tipo === "incidentes"
      ? e.decision === "reanudar"
        ? "Al reparar sigue la misma pieza"
        : "Al reparar queda libre"
      : e.operacion
        ? tareaDe(turno, e)
        : "";
  const ciclo = e?.ciclo == null ? undefined : turno.ciclos.get(e.ciclo);
  const lista = ciclo ?? siguientes(turno, u, t, 20);
  return {
    estado: estado(e),
    datos: [
      ["Código", e?.operacion ?? u.bloque],
      ["Tarea", tarea],
      ["Pieza", e ? piezas(e) : ""],
      ["Operario", e?.persona == null ? "" : String(e.persona + 1)],
      ["Horario", e ? hora(e.inicio_s + turno.origen_s) + " a " + hora(e.fin_s + turno.origen_s) : ""],
    ],
    ciclo: e?.ciclo ? "Ciclo " + e.ciclo + " del motor." : "",
    titulo: ciclo ? "Fases del ciclo" : "Próximas tareas",
    filas: lista.map((f) => ({
      t: f.inicio_s,
      texto: f.tipo === "fases" ? tareaDe(turno, f) : ESTADOS[estado(f)],
      actual: f === e,
    })),
  };
}
export const avance = (e: Ocupacion | null | undefined, t: Segundos) =>
  e
    ? { hecho: (t - e.inicio_s) / (e.fin_s - e.inicio_s), resto: "Quedan " + duracion(e.fin_s - t) }
    : { hecho: 0, resto: "" };

/** Dibuja la planta con `graficos` y devuelve su lectura. */
export function verPlanta<C>(graficos: Graficos<C>, turno: Turno, { ocupadas, viajes }: ReturnType<typeof situar>, t: Segundos, modo: string, seleccion: number, zancada: boolean, campo: C, interior: boolean) {
  const { presentes, gesto, tareas } = graficos.planta(turno, ocupadas, viajes, t, seleccion, zancada, campo, interior && modo === "foco");
  if (modo in TRAMO_M) {
    const [desde, hasta] = TRAMO_M[modo as keyof typeof TRAMO_M];
    const suyas = tareas.filter(({ sitio: [x, y] }) => x > desde * 1000 && x < hasta * 1000 && y > 113000);
    return suyas.map(({ nombre, texto }) => `${nombre}: ${texto.toLowerCase()}`).join(" · ") || "Sin nadie en la sala";
  }
  return modo === "foco" && gesto
    ? gesto
    : presentes + " operarios trabajando, " + viajes.length + " transportes en marcha";
}
/** Dibuja la pieza del puesto con `graficos` y devuelve su lectura. */
export function verPieza(graficos: Graficos<never>, turno: Turno, u: Unidad, t: Segundos) {
  const historial = turno.porPuesto.get(clave(u)) ?? [];
  const actual = faseEn(historial, t);
  if (!actual) {
    graficos.vacio();
    return "Sin pieza todavía";
  }
  const { e } = actual;
  const encurso = t < e.fin_s;
  if (e.operacion === "TAP-01") {
    const { v, pose, corte_s } = graficos.tapa(historial, t, encurso ? e : undefined);
    const partes = [fase(turno.modelo.ruta[e.operacion].fases[e.fase - 1].nombre)];
    if (pose)
      partes.push(
        ["X", "Y", "Z"].map((eje, i) => eje + " " + milimetros(pose.xyz[i])).join("  "),
        pose.avance && encurso ? formato(pose.avance) + " mm/min" : "Sin corte",
      );
    if (corte_s) partes.push(milimetros(v) + " cm³ de junta");
    return partes.join(", ");
  }
  const { op, corta, trabaja } = graficos.pieza(actual);
  const procesos: Record<string, string> = {
    "CUL-01.1": "Planeado de la base", "CUL-01.2": "Fresado de cierres", "CUL-01.3": "Fresado lateral",
    "CUL-01.4": "Interpolación de caras parciales", "CUL-01.5G": "Guías", "CUL-01.5C": "Perfilado de cajas",
    "OP-15": "Centrado por masas", "OP-20": "Torneado de pistas",
    "OP-30": "Semiacabado de apoyos", "OP-40": "Mecanizado de muñequillas",
    "OP-50": "Semiacabado", "OP-60": "Taladrado de galerías", "OP-70": "Temple por inducción",
    "OP-90": "Rectificado CBN", "OP-100": "Acabado de extremos", "OP-110": "Taladrado de brida",
  };
  if (!trabaja) return fase(turno.modelo.ruta[e.operacion].fases[e.fase - 1].nombre);
  const [desde, hasta, total] = corta ?? [];
  const cual = !corta ? "Posicionado" : (hasta > desde ? `Superficies ${desde} a ${hasta}` : `Superficie ${desde}`) + ` de ${total}`;
  return [op, procesos[op], cual].filter(Boolean).join(" · ");
}

export const balance = (turno: Turno) =>
  [
    "familia,inicial,entradas,buenas,rechazos,final",
    ...Object.entries(turno.balance).map(([f, v]) =>
      [f, v.inicial, v.entradas, v.buenas, v.rechazos, v.final].join(","),
    ),
  ].join("\n");
