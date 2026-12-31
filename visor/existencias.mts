import type { Camion, Familia, Movimiento, Objeto, Segundos } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import type { historia } from "./logistica.mjs";
// Datos de los bastidores y de los camiones de la jornada: ficha del elegido, resumen por familia y marcas de los huecos.
import { filas } from "./logistica.mjs";
import { LINEAS } from "./nombres.mjs";
import { cuantos } from "./turno.mjs";

const HORA_S = 3600;
const PROXIMOS = 6; // camiones del panel de existencias
const CIRCUITO: Record<string, string> = { preforma: "preformas", terminado: "terminado" };
const ESTADO: Record<string, string> = { libre: "Disponible", retenido: "Retenido por calidad", no_apto: "No apto", vacio: "Vacío" };
const ZONA: Record<string, string> = {
  ENT: "Almacén de preformas",
  PT: "Almacén de terminado",
  LLENOS: "Llenos de recepción",
  VACIOS: "Vacíos de recepción",
  PEDIDO: "Pedido preparado",
  RETORNO: "Vacíos del cliente",
  CAMION: "Camión",
  TALLER: "Taller",
  FUERA: "Fuera de la planta",
  mision: "AGV",
  agv: "AGV",
  retractil: "Retráctil",
  contrapesada: "Contrapesada",
};
/** Marcas que se pueden pintar sobre los huecos, con su color. */
export const MARCAS = {
  "": { texto: "Sin marcas", clases: [] },
  cambios: { texto: "Cambios en la última hora", clases: [["cambio", "Hueco con movimiento", 0x138787]] },
  estado: {
    texto: "Estado del bastidor",
    clases: [
      ["libre", ESTADO.libre, 0x2f9e5b],
      ["retenido", ESTADO.retenido, 0xf19a18],
      ["no_apto", ESTADO.no_apto, 0xb33961],
      ["vacio", ESTADO.vacio, 0x8a979d],
    ],
  },
};
const FASE: Record<string, string> = {
  acceso: "Entrando al recinto",
  espera: "En una plaza de espera",
  maniobra: "Maniobra de atraque",
  preparacion: "Apertura de la puerta",
  espera_conductor: "Espera a un conductor",
  manipulacion: "Descarga y carga",
  cierre: "Cierre de la puerta",
  listo: "Espera para salir",
  salida: "Saliendo",
};
// Lo que falta para que un traslado o una carga salga a su hora. Las transferencias contiguas no son una falta.
const AVISO: Record<string, string> = {
  material: "Falta material",
  espacio: "Falta sitio",
  pedido: "Camión a la espera del pedido",
  aplazado: "Pedido aplazado",
};
const FLUJO: Record<string, string> = { IN: "Entrega de preformas", OUT: "Recogida de terminado" };

/** Lugar en palabras. Los huecos llevan pasillo, lado, columna y nivel. */
export function lugar(sitio: string) {
  const [zona, ...resto] = sitio.split("/");
  if (zona === "ENT" || zona === "PT")
    return `${zona === "ENT" ? "Preformas" : "Terminado"} ${resto[0]}${resto[1]}, col. ${resto[2]}, nivel ${resto[3]}`;
  const nombre = ZONA[zona] ?? ZONA[zona.split("-")[0]] ?? zona;
  if (zona === "CAMION") return `${nombre} ${resto[0]}`;
  if (zona === "TALLER") return resto[0] === "FINAL" ? "Final de línea" : `${nombre}, ${resto[0]}`;
  if (zona === "FUERA" || zona in { mision: 1, agv: 1 }) return nombre;
  const puerta = zona.includes("-") ? ` ${zona.split("-")[1]}` : "";
  return `${nombre}${puerta}, ${resto.join("-")}`;
}

/** Cálculo que solo cambia en unos `instantes`. Entre dos seguidos devuelve lo último que calculó. */
function porTramos<R>(instantes: Segundos[], calcular: (t: Segundos) => R) {
  const orden = instantes.toSorted((a, b) => a - b);
  let ultimo: { tramo: number; valor: R } | undefined;
  return (t: Segundos) => {
    const tramo = cuantos(orden, (x) => x <= t);
    if (ultimo?.tramo !== tramo) ultimo = { tramo, valor: calcular(t) };
    return ultimo.valor;
  };
}

/** Consultas de una jornada. `estado` es la historia de `logistica.mjs`. */
export function consultas({ logistica, config, origen_s, misiones = [] }: Turno, estado: ReturnType<typeof historia>, nombres: string[]) {
  if (!logistica) throw Error("Falta la logística de la jornada");
  const indice = new Map(nombres.map((s, i) => [s, i]));
  const { bastidores, camiones, sectores } = logistica;
  const familiaMision = new Map(misiones.map((m) => [String(m.id), m.familia]));
  const viajes = filas(logistica.movimientos).toSorted((a, b) => a.toma_s - b.toma_s);
  const deBastidor = Map.groupBy(viajes, (m) => m.bastidor);
  const deCamion = Map.groupBy(
    viajes.flatMap((m) =>
      [m.origen, m.destino].flatMap((s) => (s.startsWith("CAMION/") ? [{ ...m, id: s.split("/")[1] }] : [])),
    ),
    (m) => m.id,
  );
  const ordinario = (s: string) => !sectores || (s in sectores && !/-[QV]$/.test(sectores[s]));
  const capacidad = Object.groupBy(nombres.filter(ordinario), (s) => s.split("/")[0]);
  const reloj = (t: Segundos) => new Date((t + origen_s) * 1000).toISOString().slice(11, 16);
  const dentro = (t: Segundos) => t >= config.inicio_s && t < config.fin_s;

  const salida = (c: Camion) => c.fases.at(-1)!.fin_s;

  function bastidor(k: number, t: Segundos) {
    const [id, circuito, familia] = bastidores[k];
    const { sitios, piezas, estados } = estado(t);
    const suyos = deBastidor.get(k) ?? [];
    const enCurso = suyos.find((m) => m.toma_s <= t && t < m.deja_s);
    const sector = sectores?.[enCurso?.destino ?? sitios[k]];
    const proximo = suyos.find((m) => m.toma_s > t);
    const notaMision = (m: Movimiento) => {
      if (m?.medio !== "mision") return "";
      const fm = familiaMision.get(String(m.ref));
      return fm && fm !== familia ? ` (misión de ${LINEAS[fm].toLowerCase()})` : "";
    };
    return {
      nombre: "Bastidor " + id,
      equipo: `${LINEAS[familia]}, ${CIRCUITO[circuito]}`,
      estado: ESTADO[estados[k]],
      datos: [
        ["Piezas", String(piezas[k])],
        ["Lugar", lugar(sitios[k])],
        ["Asignación", !sector ? "" : sector.endsWith("-Q") ? "Separación de no aptos · " + familia :
          sector.endsWith("-V") ? "Fila de vacíos · " + familia :
          sector === "comun" ? "Reserva compartida" : "Filas de " + sector + " · cercanía y altura"],
        ["Destino", enCurso ? lugar(enCurso.destino) + notaMision(enCurso) : ""],
        ["Próximo", proximo ? `${reloj(proximo.toma_s)}, ${lugar(proximo.destino)}` : ""],
      ],
      titulo: "Movimientos",
      filas: suyos.map((m) => ({
        t: Math.max(config.inicio_s, m.toma_s),
        texto: `${ZONA[m.medio]} a ${lugar(m.destino)}${notaMision(m)}`,
        actual: m === enCurso,
      })),
      marca: [sitios[k], piezas[k], estados[k], proximo?.toma_s],
    };
  }
  function camion(id: string, t: Segundos) {
    const c = camiones.find((x) => x.id === id)!;
    const suyos = deCamion.get(id) ?? [];
    const f = c.fases.findLast((x) => x.inicio_s <= t && t < x.fin_s);
    const [baja, sube] = (["origen", "destino"] as const).map((lado) => suyos.filter((m) => m[lado].startsWith("CAMION/")));
    // Lo que se movió antes de la apertura no está en la tabla, así que se cuenta lo que falta.
    const faltan = (lista: Movimiento[]) => lista.filter((m) => m.deja_s > t).length;
    const estado = f ? FASE[f.nombre] : t >= salida(c) ? "Ha salido" : t < c.llegada_s ? "Por llegar" : "Espera fuera del recinto";
    return {
      nombre: "Camión " + id,
      equipo: `${FLUJO[c.flujo]}, ${LINEAS[c.familia].toLowerCase()}`,
      estado,
      datos: [
        ["Cita", reloj(c.cita_s)],
        ["Llegada", reloj(c.llegada_s)],
        ["Puerta", c.puerta],
        ["Descarga", `${c.trae - faltan(baja)} de ${c.trae}`],
        ["Carga", `${c.lleva - faltan(sube)} de ${c.lleva}`],
      ],
      titulo: "Visita",
      filas: c.fases.map((x) => ({
        t: Math.max(config.inicio_s, x.inicio_s),
        texto: FASE[x.nombre],
        actual: x === f,
      })),
      marca: [estado, faltan(baja), faltan(sube)],
    };
  }

  const incompatibles = logistica.avisos.filter(([, clase]) => clase in AVISO);
  /** Primera incompatibilidad de la jornada, con su familia y su cita o misión. */
  function primero(t: Segundos) {
    if (!incompatibles.length || incompatibles[0][0] > t) return "";
    const [cuando, clase, familia, ref] = incompatibles[0];
    return `${reloj(cuando)}  ${AVISO[clase]}, ${[familia && LINEAS[familia]?.toLowerCase(), ref].filter(Boolean).join(", ")}`;
  }

  const instantes = [
    ...logistica.cambios.map(([t]) => t),
    ...viajes.map((m) => m.deja_s),
    ...camiones.flatMap((c) => [c.llegada_s, ...c.fases.flatMap((f) => [f.inicio_s, f.fin_s])]),
    ...incompatibles.slice(0, 1).map(([t]) => t),
  ];
  return {
    /** Ficha del objeto elegido. `marca` cambia cuando cambian sus datos. */
    ficha: ([tipo, id]: Objeto, t: Segundos) => tipo === "camion" ? camion(id, t) : bastidor(id, t),
    /** Instante del movimiento anterior y del siguiente. En un camión, de cada fase de su visita. */
    saltos([tipo, id]: Objeto, t: Segundos) {
      const instantes = tipo === "camion" ? camiones.find((c) => c.id === id)!.fases.map((f) => f.inicio_s) : (deBastidor.get(id) ?? []).map((m) => m.toma_s);
      // Lo que ya estaba en marcha empieza con la jornada, como en la ficha.
      const utiles = instantes.map((x) => Math.max(config.inicio_s, x)).filter(dentro);
      return [utiles.findLast((x) => x < t - 0.5) ?? null, utiles.find((x) => x > t + 0.5) ?? null];
    },
    /** Bastidores por familia y huecos libres de cada almacén. Lo expedido y lo recibido cuentan desde la apertura. */
    resumen: porTramos(instantes, (t) => {
      const { sitios, piezas } = estado(t);
      const tabla = Object.fromEntries(
        Object.keys(LINEAS).map((f) => [f, { preformas: 0, terminado: 0, vacios: 0, transito: 0, recibidos: 0, expedidos: 0 }]),
      );
      const ocupados: Record<string, number> = { ENT: 0, PT: 0 };
      sitios.forEach((sitio, k) => {
        const [, circuito, familia] = bastidores[k];
        const zona = sitio.split("/")[0];
        if (zona in ocupados && ordinario(sitio)) ocupados[zona]++;
        const fila = tabla[familia];
        if (zona === "FUERA" || zona === "CAMION") return;
        if (["mision", "agv", "retractil", "contrapesada"].includes(zona)) fila.transito++;
        if (!piezas[k]) fila.vacios++;
        else if (circuito === "preforma") fila.preformas++;
        else fila.terminado++;
      });
      for (const m of viajes)
        if (m.piezas && m.deja_s <= t && m.deja_s >= config.inicio_s) {
          const familia = bastidores[m.bastidor][2];
          if (m.origen.startsWith("CAMION/")) tabla[familia].recibidos++;
          if (m.destino.startsWith("CAMION/")) tabla[familia].expedidos++;
        }
      return {
        familias: Object.entries(tabla).map(([f, v]) => [LINEAS[f as Familia], ...Object.values(v)]),
        // Los que están en el recinto y los siguientes, en orden de llegada.
        camiones: camiones
          .filter((c) => salida(c) > t && c.fases[0].inicio_s < config.fin_s)
          .toSorted((a, b) => a.fases[0].inicio_s - b.fases[0].inicio_s)
          .slice(0, PROXIMOS)
          .map((c) => [c.id, camion(c.id, t).estado, reloj(c.cita_s)]),
        aviso: primero(t),
        libres: Object.entries(ocupados).map(([z, n]) => [ZONA[z], capacidad[z]!.length - n, capacidad[z]!.length]),
      };
    }),
    /** Índice de los sitios que se marcan y su clase: los que han cambiado en la última hora o todos los ocupados con su estado de calidad. */
    marcas(modo: string, t: Segundos) {
      if (modo === "cambios") {
        const reciente = (x: Segundos) => x > t - HORA_S && x <= t;
        const tocados = viajes.flatMap((m) => [
          ...(reciente(m.toma_s) ? [m.origen] : []),
          ...(reciente(m.deja_s) ? [m.destino] : []),
        ]);
        return [...new Set(tocados)].filter((s) => indice.has(s)).map((s) => [indice.get(s), "cambio"]);
      }
      const { sitios, estados } = estado(t);
      return modo === "estado" ? sitios.flatMap((s, k) => (indice.has(s) ? [[indice.get(s), estados[k]]] : [])) : [];
    },
  };
}
