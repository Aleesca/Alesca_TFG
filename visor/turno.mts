import type { Cola, Ensayo, Evento, Fase, Familia, Mision, Ocupacion, Paquete, Paso, Preventivo, Puesto, Receta, Ruta, Segundos, XYZmm } from "./datos.mjs";

export type Turno = Awaited<ReturnType<typeof leer>>;
export interface Avance { e: Fase; hecho: Segundos; total: Segundos }
interface Tramo { a: XYZmm; b: XYZmm; centro: number[] | null }

// Las marcas son segundos absolutos. Las ventanas son semiabiertas.
const VENTANA_S = { turno: 28800, jornada: 86400 };
interface Causa {
  inicio_s: number; fin_s: number;
  entidad_afectada: ["puesto", string, number] | ["cola", string, number, number];
  motivo: string; recurso_o_nodo_requerido: string | (string | number | null)[];
  condicion_de_liberacion: string;
}
interface Resumen {
  ventana: {
    intervalo_s: [number, number];
    balance: Paquete["balance"];
    familias: Record<Familia, {
      little?: {wip_implicito:number; diferencia_piezas:number} | null;
      wip: { media: number; maximo: number; deriva: number };
      paso_s: { media: number; mediana: number; p90: number; p95: number; media_por_estado: Record<string,number> } | null;
    }>;
    actividad?: { cuellos: { inicio_s: number; fin_s: number; puestos: [string,number][] }[] };
    puestos_s: (Puesto & { tiempos: Record<string,number> })[];
    cola_horaria?: { unidad: string; granularidad_s: number; agregacion: string; series: { cola: string; horas: Record<string, number> }[] };
  };
}
export function exigir(ok: unknown, motivo: string): asserts ok {
  if (!ok) throw Error(motivo);
}

async function inflar(bytes: BlobPart) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}

export async function leer(bytes: BlobPart) {
  const datos = new Uint8Array(await inflar(bytes));
  const salto = datos.indexOf(10);
  const dec = new TextDecoder();
  const meta: { schemaVersion: 1 | 2 | 3; units: string[]; sha256: string; runId: string } = JSON.parse(dec.decode(datos.subarray(0, salto)));
  exigir([1, 2, 3].includes(meta.schemaVersion) && meta.units?.join() === "s,m", "Versión o unidades incompatibles");
  const cuerpo = datos.subarray(salto + 1);
  const sha = new Uint8Array(await crypto.subtle.digest("SHA-256", cuerpo));
  exigir(
    sha.toHex() === meta.sha256 && meta.runId === meta.sha256.slice(0, 16),
    "Huella de ejecución incorrecta",
  );
  const paquete: Paquete & { causas?: Causa[]; tipo_ventana?: keyof typeof VENTANA_S; resumen_motor?: Resumen; procedencia?: Record<string, string[]> } = JSON.parse(dec.decode(cuerpo));
  const { modelo, config, balance, piezas, eventos, logistica } = paquete;
  const tipo = meta.schemaVersion === 3 ? paquete.tipo_ventana : meta.schemaVersion === 1 ? "turno" : "jornada";
  exigir(tipo && VENTANA_S[tipo] && (tipo === "jornada") === Boolean(logistica), "Tipo de ventana incompatible");
  const resumen = meta.schemaVersion === 3 ? paquete.resumen_motor : undefined;
  if (meta.schemaVersion === 3) {
    exigir(resumen && paquete.procedencia && resumen.ventana.intervalo_s.join() === [config.inicio_s, config.fin_s].join()
      && JSON.stringify(resumen.ventana.balance) === JSON.stringify(balance), "Resumen de ventana incoherente");
  }
  const { inicio_s: a, fin_s: b } = config;
  const bloques = new Set(modelo.plano.elementos.map((e) => e.id));
  const puestos = new Map(modelo.unidades.map((u) => [clave(u), u]));
  exigir(
    b > a && b - a === VENTANA_S[tipo] && puestos.size === 117 && modelo.unidades.every((u) => bloques.has(u.bloque)),
    "Plano o turno incompleto",
  );
  const ids = new Set(piezas.map((p) => p.familia + p.pieza));
  exigir(
    ids.size === piezas.length && Object.keys(balance).toSorted().join() === "CIG,CUL,TAP",
    "Familias o piezas incorrectas",
  );
  exigir(
    ([
      "fases",
      "incidentes",
      "misiones",
      "bloqueos",
      "colas",
      "retenciones",
      "esperas_transporte",
      "esperas_personal",
      "esperas_destino",
      "laboratorio",
      "ensayos",
    ] as Evento["tipo"][]).every((tipo) => Array.isArray(eventos[tipo])),
    "Faltan tablas del turno",
  );
  if (config.fallo)
    exigir(
      puestos.has(clave(config.fallo)) && config.fallo.inicio_s >= a && config.fallo.inicio_s < b,
      "Fallo fuera del turno",
    );
  const causas = new Map<string,Causa[]>();
  for (const c of paquete.causas ?? []) {
    const [tipo, recurso, unidad] = c.entidad_afectada;
    if (tipo === "puesto") agrupar(causas,clave({recurso,unidad}),c);
  }
  for (const lista of causas.values()) lista.sort((x,y)=>x.inicio_s-y.inicio_s);
  const minutos = Array.from({ length: Math.ceil((b - a) / 60) }, (): Evento[] => []);
  const ciclos = new Map<number, Ocupacion[]>();
  const porPuesto = new Map<string, Ocupacion[]>();
  const misiones: Mision[] = [];
  const colas: Cola[] = [];
  const ensayos: Ensayo[] = [];
  const preventivos: Preventivo[] = [];
  for (const [tipo, tabla] of Object.entries(eventos)) {
    const campos = tabla[0];
    for (let i = 1; i < tabla.length; i++) {
      const valores = tabla[i];
      exigir(valores.length === campos.length, "Fila incompleta en " + tipo);
      const fila: Record<string, unknown> = { tipo };
      for (let j = 0; j < campos.length; j++) fila[campos[j]] = valores[j];
      const e = fila as unknown as Evento;
      exigir(
        Number.isFinite(e.inicio_s) && Number.isFinite(e.fin_s) && e.fin_s >= e.inicio_s,
        "Intervalo inválido",
      );
      if ("recurso" in e) exigir(puestos.has(clave(e)), "Unidad desconocida");
      if ("operacion" in e && e.operacion) {
        const op = modelo.ruta[e.operacion];
        exigir(
          op?.recurso === e.recurso && (!e.fase || op.fases[e.fase - 1]),
          "Operación o fase desconocida",
        );
      }
      if (e.tipo !== "misiones" || e.entrega_s > a)
        exigir(
          e.piezas.every((id) => ids.has(String(e.familia) + id)),
          "Pieza desconocida",
        );
      if (e.tipo === "misiones") misiones.push(e);
      if (e.tipo === "colas") colas.push(e);
      if (e.tipo === "ensayos") ensayos.push(e);
      if (e.tipo === "preventivos") preventivos.push(e);
      if ("recurso" in e && e.tipo !== "colas") {
        agrupar(porPuesto, clave(e), e);
        if (e.ciclo) agrupar(ciclos, e.ciclo, e);
      }
      for (
        let k = Math.max(0, Math.floor((e.inicio_s - a) / 60));
        k < minutos.length && a + 60 * k < e.fin_s;
        k++
      )
        minutos[k].push(e);
    }
  }
  for (const lista of [...porPuesto.values(), ...ciclos.values()])
    lista.sort((x, y) => x.inicio_s - y.inicio_s);
  misiones.sort((x, y) => x.inicio_s - y.inicio_s);
  ensayos.sort((x, y) => x.inicio_s - y.inicio_s);
  preventivos.sort((x, y) => x.inicio_s - y.inicio_s);
  for (const lista of porPuesto.values())
    exigir(
      lista.every((e, i) => !i || lista[i - 1].fin_s <= e.inicio_s + 1e-7),
      "Ocupaciones incompatibles",
    );
  exigir(
    porPuesto.size && eventos.fases && eventos.misiones && modelo.tapa.ejes.length === 7,
    "Faltan datos de planta",
  );
  // En el cierre se consulta el límite por la izquierda, sin restar una tolerancia.
  const hasta = (x: Segundos, t: Segundos) => (t === b ? x < t : x <= t);
  const indices = (Object.keys(balance) as Familia[]).map((f) => {
    const idsFamilia = piezas.filter((p) => p.familia === f);
    const ordenar = (k: "inicio_s" | "fin_s") => idsFamilia.map((p) => p[k]).toSorted((x, y) => x - y);
    const descartes = idsFamilia.filter(p => p.rechazo).map(p=>p.fin_s).sort((x,y)=>x-y);
    exigir(idsFamilia.every(p => p.rechazo === undefined || (typeof p.rechazo === "boolean" &&
      p.clasificacion_s !== undefined && p.inicio_s <= p.clasificacion_s && p.clasificacion_s <= p.fin_s)), "Clasificación incoherente");
    return [f, ordenar("inicio_s"), ordenar("fin_s"), descartes] as const;
  });
  const contar = (lista: number[], t: Segundos) => cuantos(lista, (x) => hasta(x, t));
  for (const [f, inicios, fines, descartes] of indices) {
    const v = balance[f];
    exigir(
      contar(inicios, b) - contar(fines, b) === v.final &&
        contar(fines, b) === v.buenas + v.rechazos && contar(descartes,b) === v.rechazos &&
        inicios.filter((x) => x < a).length === v.inicial &&
        v.inicial + v.entradas === v.buenas + v.final + v.rechazos,
      "Balance incoherente",
    );
  }
  return {
    meta,
    energia: paquete.energia_parcial,
    causa(u:Puesto,t:number) {
      const lista=causas.get(clave(u)) ?? [];
      const c=lista[cuantos(lista,x=>x.inicio_s<=t)-1];
      return c && t<c.fin_s ? c : undefined;
    },
    tipo, resumen, procedencia: paquete.procedencia,
    modelo,
    config,
    balance,
    piezas,
    colas,
    ensayos,
    preventivos,
    ciclos,
    porPuesto,
    misiones,
    logistica,
    // Lo que hay que sumar a una marca para tener su fecha civil. Un turno suelto no la lleva.
    origen_s: config.calendario ? Date.parse(config.calendario.inicio + "Z") / 1000 - a : 0,
    // Misiones cuya carga es un bastidor con nombre y lo dibuja la logística.
    identificadas: new Set([...(logistica?.vias ?? []), ...(logistica?.vueltas ?? [])].map(([id]) => id)),
    indicadores: (t: Segundos) =>
      indices.map(([f, entradas, salidas, descartes]) => {
        const n = contar(salidas, t);
        return [f, contar(entradas, t) - n, n - contar(descartes,t)] as const;
      }),
    activos: (t: Segundos) =>
      minutos[Math.min(minutos.length - 1, Math.floor((t - a) / 60))].filter(
        (e) => hasta(e.inicio_s, t) && !hasta(e.fin_s, t),
      ),
  };
}

function agrupar<K, V>(mapa: Map<K, V[]>, k: K, e: V) {
  if (!mapa.has(k)) mapa.set(k, []);
  mapa.get(k)!.push(e);
}
export const clave = (e: Puesto) => e.recurso + "/" + e.unidad;

// Número de elementos de una lista ordenada que cumplen la condición, que solo falla a partir de uno.
export function cuantos<T>(lista: readonly T[], cumple: (elemento: T) => boolean) {
  let lo = 0,
    hi = lista.length;
  while (lo < hi) {
    const m = (lo + hi) >>> 1;
    if (cumple(lista[m])) lo = m + 1;
    else hi = m;
  }
  return lo;
}

// Última fase empezada en el puesto y lo hecho de ella, aunque una avería la haya partido.
export function faseEn(historial: Ocupacion[], t: Segundos) {
  const esFase = (x: Ocupacion) => x.tipo === "fases" && x.fase;
  let i = cuantos(historial, (x) => x.inicio_s <= t) - 1;
  while (i >= 0 && !esFase(historial[i])) i--;
  if (i < 0) return null;
  const e = historial[i] as Fase;
  const misma = (x: Ocupacion) => x.ciclo === e.ciclo && x.operacion === e.operacion && x.fase === e.fase;
  let hecho = 0,
    total = 0;
  // Los tramos de una fase partida solo están separados por paradas y esperas.
  for (const paso of [-1, 1])
    for (let k = paso > 0 ? i : i - 1; historial[k]; k += paso) {
      const x = historial[k];
      if (!esFase(x)) continue;
      if (!misma(x)) break;
      total += x.fin_s - x.inicio_s;
      hecho += Math.max(0, Math.min(x.fin_s, t) - x.inicio_s);
    }
  return { e, hecho, total };
}

// Suboperación en curso, su fracción de corte y las operaciones ya hechas a la pieza.
export function avanceEn(ruta: Ruta, { e, hecho, total }: Avance) {
  const corta = ruta[e.operacion].fases.map((f) => /^(mecanizado|proceso_de_estacion)$/.test(f.nombre));
  const subs = e.operacion.split("+");
  const previas = corta.slice(0, e.fase - 1).filter(Boolean).length;
  const acabada = previas === subs.length;
  const k = acabada ? previas - 1 : previas;
  const anteriores = Object.keys(ruta).filter((op) => ruta[op].familia === e.familia);
  return {
    op: subs[k],
    f: acabada ? 1 : corta[e.fase - 1] ? hecho / total : 0,
    hechas: new Set([
      ...anteriores.slice(0, anteriores.indexOf(e.operacion)).flatMap((op) => op.split("+")),
      ...subs.slice(0, k),
    ]),
  };
}

// Movimientos de TAP-01 con su duración. El tiempo de junta solo corre a cota de corte.
export function recorrido(r: Receta, fases: Paso[]) {
  const tramos = fases.map(({ nombre }) => {
    let a: XYZmm = [0, 0, 0],
      fin = 0;
    return (r.recorrido[nombre] ?? []).map(([x, y, z, avance, cx, cy]) => {
      const b: XYZmm = [x, y, z];
      const centro = cx === undefined ? null : [cx, cy!];
      const cuerda = Math.hypot(...b.map((v, i) => v - a[i]));
      const largo = centro ? (cuerda * Math.PI) / 2 : cuerda;
      const dura = (largo * 60) / (avance || r.rapido_mm_min);
      const planea = avance > 0 && a[2] === r.junta_z_mm && z === r.junta_z_mm;
      const taladra = avance > 0 && nombre.startsWith("mandrinado");
      const p = { a, b, centro, avance, inicio: fin, dura, planea, taladra };
      a = b;
      fin += dura;
      return p;
    });
  });
  const junta = tramos.flat().reduce((s, p) => s + (p.planea ? p.dura : 0), 0);
  exigir(Math.abs(junta - r.avance_s) < 1e-5, "La trayectoria no concuerda con la receta");
  const indice = ({ b }: Tramo) => r.ejes.findIndex(([x, y]) => x === b[0] && y === b[1]);

  // La fase dura más que sus movimientos. La herramienta espera esa reserva en el punto de cambio.
  return (n: number, hecho: Segundos, total: Segundos) => {
    const estado = { corte_s: 0, taladros: r.diametros_mm.map(() => r.ejes.map(() => 0)), pose: null as { xyz: number[]; avance: number } | null };
    let broca = 0;
    tramos.slice(0, n).forEach((pasos, j) => {
      const s =
        j < n - 1 ? Infinity : hecho - total + (pasos.at(-1)?.inicio ?? 0) + (pasos.at(-1)?.dura ?? 0);
      for (const p of pasos) {
        const u = p.dura ? Math.min(1, Math.max(0, (s - p.inicio) / p.dura)) : 1;
        if (p.planea) estado.corte_s += u * p.dura;
        if (p.taladra) estado.taladros[broca][indice(p)] = u;
        if (j === n - 1 && (u > 0 || !estado.pose))
          estado.pose = { xyz: posicion(p, u), avance: u ? p.avance : 0 };
      }
      if (pasos[0] && !pasos.some((p) => p.planea)) broca++;
    });
    return estado;
  };
}

function posicion({ a, b, centro }: Tramo, u: number) {
  if (!centro) return a.map((v, i) => v + (b[i] - v) * u);
  // Media vuelta antihoraria.
  const [dx, dy] = [a[0] - centro[0], a[1] - centro[1]];
  const [c, s] = [Math.cos(Math.PI * u), Math.sin(Math.PI * u)];
  return [centro[0] + dx * c - dy * s, centro[1] + dx * s + dy * c, a[2]];
}

export function pendientes(caras: Float32Array, t: Segundos) {
  let a = 0,
    b = caras.length / 4;
  while (a < b) {
    const i = (a + b) >>> 1;
    if (caras[4 * i + 3] > t) a = i + 1;
    else b = i;
  }
  return a;
}
