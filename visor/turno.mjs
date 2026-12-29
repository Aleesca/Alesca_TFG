// Las marcas son segundos absolutos. Las ventanas son semiabiertas.
// Duración de cada versión del paquete: un turno de 8 h o una jornada con su logística.
const VENTANA_S = { 1: 28800, 2: 86400 };
export function exigir(ok, motivo) {
  if (!ok) throw Error(motivo);
}

export async function inflar(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}

export async function leer(bytes) {
  const datos = new Uint8Array(await inflar(bytes));
  const salto = datos.indexOf(10);
  const dec = new TextDecoder();
  const meta = JSON.parse(dec.decode(datos.subarray(0, salto)));
  exigir(meta.schemaVersion in VENTANA_S && meta.units?.join() === "s,m", "Versión o unidades incompatibles");
  const cuerpo = datos.subarray(salto + 1);
  const sha = new Uint8Array(await crypto.subtle.digest("SHA-256", cuerpo));
  exigir(
    sha.toHex() === meta.sha256 && meta.runId === meta.sha256.slice(0, 16),
    "Huella de ejecución incorrecta",
  );
  const { modelo, config, balance, piezas, eventos, logistica } = JSON.parse(dec.decode(cuerpo));
  const { inicio_s: a, fin_s: b } = config;
  const bloques = new Set(modelo.plano.elementos.map((e) => e.id));
  const puestos = new Map(modelo.unidades.map((u) => [clave(u), u]));
  exigir(
    b > a && b - a === VENTANA_S[meta.schemaVersion] && puestos.size === 116 && modelo.unidades.every((u) => bloques.has(u.bloque)),
    "Plano o turno incompleto",
  );
  const ids = new Set(piezas.map((p) => p.familia + p.pieza));
  exigir(
    ids.size === piezas.length && Object.keys(balance).toSorted().join() === "CIG,CUL,TAP",
    "Familias o piezas incorrectas",
  );
  exigir(
    [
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
    ].every((tipo) => Array.isArray(eventos[tipo])),
    "Faltan tablas del turno",
  );
  if (config.fallo)
    exigir(
      puestos.has(clave(config.fallo)) && config.fallo.inicio_s >= a && config.fallo.inicio_s < b,
      "Fallo fuera del turno",
    );
  const minutos = Array.from({ length: Math.ceil((b - a) / 60) }, () => []);
  const ciclos = new Map();
  const porPuesto = new Map();
  const misiones = [];
  for (const [tipo, tabla] of Object.entries(eventos)) {
    const campos = tabla[0];
    for (let i = 1; i < tabla.length; i++) {
      const valores = tabla[i];
      exigir(valores.length === campos.length, "Fila incompleta en " + tipo);
      const e = { tipo };
      for (let j = 0; j < campos.length; j++) e[campos[j]] = valores[j];
      exigir(
        Number.isFinite(e.inicio_s) && Number.isFinite(e.fin_s) && e.fin_s >= e.inicio_s,
        "Intervalo inválido",
      );
      if (e.recurso) exigir(puestos.has(clave(e)), "Unidad desconocida");
      if (e.operacion) {
        const op = modelo.ruta[e.operacion];
        exigir(
          op?.recurso === e.recurso && (!e.fase || op.fases[e.fase - 1]),
          "Operación o fase desconocida",
        );
      }
      if (tipo !== "misiones" || e.entrega_s > a)
        exigir(
          e.piezas.every((id) => ids.has(e.familia + id)),
          "Pieza desconocida",
        );
      if (tipo === "misiones") misiones.push(e);
      if (e.recurso && tipo !== "colas") {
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
  const hasta = (x, t) => (t === b ? x < t : x <= t);
  const indices = Object.keys(balance).map((f) => {
    const idsFamilia = piezas.filter((p) => p.familia === f);
    const ordenar = (k) => idsFamilia.map((p) => p[k]).toSorted((x, y) => x - y);
    return [f, ordenar("inicio_s"), ordenar("fin_s")];
  });
  const contar = (lista, t) => cuantos(lista, (x) => hasta(x, t));
  for (const [f, inicios, fines] of indices) {
    const v = balance[f];
    exigir(
      contar(inicios, b) - contar(fines, b) === v.final &&
        contar(fines, b) === v.buenas &&
        inicios.filter((x) => x < a).length === v.inicial &&
        v.inicial + v.entradas === v.buenas + v.final + v.rechazos,
      "Balance incoherente",
    );
  }
  return {
    meta,
    modelo,
    config,
    balance,
    ciclos,
    porPuesto,
    misiones,
    logistica,
    // Lo que hay que sumar a una marca para tener su fecha civil. Un turno suelto no la lleva.
    origen_s: config.calendario ? Date.parse(config.calendario.inicio + "Z") / 1000 - a : 0,
    // Misiones cuya carga es un bastidor con nombre y lo dibuja la logística.
    identificadas: new Set([...(logistica?.vias ?? []), ...(logistica?.vueltas ?? [])].map(([id]) => id)),
    indicadores: (t) =>
      indices.map(([f, entradas, salidas]) => {
        const n = contar(salidas, t);
        return [f, contar(entradas, t) - n, n];
      }),
    activos: (t) =>
      minutos[Math.min(minutos.length - 1, Math.floor((t - a) / 60))].filter(
        (e) => hasta(e.inicio_s, t) && !hasta(e.fin_s, t),
      ),
  };
}

function agrupar(mapa, k, e) {
  if (!mapa.has(k)) mapa.set(k, []);
  mapa.get(k).push(e);
}
export const clave = (e) => e.recurso + "/" + e.unidad;

// Número de elementos de una lista ordenada que cumplen la condición, que solo falla a partir de uno.
export function cuantos(lista, cumple) {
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
export function faseEn(historial, t) {
  const esFase = (x) => x.tipo === "fases" && x.fase;
  let i = cuantos(historial, (x) => x.inicio_s <= t) - 1;
  while (i >= 0 && !esFase(historial[i])) i--;
  if (i < 0) return null;
  const e = historial[i];
  const misma = (x) => x.ciclo === e.ciclo && x.operacion === e.operacion && x.fase === e.fase;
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
export function avanceEn(ruta, { e, hecho, total }) {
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
export function recorrido(r, fases) {
  const tramos = fases.map(({ nombre }) => {
    let a = [0, 0, 0],
      fin = 0;
    return (r.recorrido[nombre] ?? []).map(([x, y, z, avance, cx, cy]) => {
      const p = { a, b: [x, y, z], avance, centro: cx === undefined ? null : [cx, cy], inicio: fin };
      const cuerda = Math.hypot(...p.b.map((v, i) => v - a[i]));
      const largo = p.centro ? (cuerda * Math.PI) / 2 : cuerda;
      p.dura = (largo * 60) / (avance || r.rapido_mm_min);
      p.planea = avance > 0 && a[2] === r.junta_z_mm && z === r.junta_z_mm;
      p.taladra = avance > 0 && nombre.startsWith("mandrinado");
      a = p.b;
      fin += p.dura;
      return p;
    });
  });
  const junta = tramos.flat().reduce((s, p) => s + (p.planea ? p.dura : 0), 0);
  exigir(Math.abs(junta - r.avance_s) < 1e-5, "La trayectoria no concuerda con la receta");
  const indice = ({ b }) => r.ejes.findIndex(([x, y]) => x === b[0] && y === b[1]);

  // La fase dura más que sus movimientos. La herramienta espera esa reserva en el punto de cambio.
  return (n, hecho, total) => {
    const estado = { corte_s: 0, taladros: r.diametros_mm.map(() => r.ejes.map(() => 0)), pose: null };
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

function posicion({ a, b, centro }, u) {
  if (!centro) return a.map((v, i) => v + (b[i] - v) * u);
  // Media vuelta antihoraria.
  const [dx, dy] = [a[0] - centro[0], a[1] - centro[1]];
  const [c, s] = [Math.cos(Math.PI * u), Math.sin(Math.PI * u)];
  return [centro[0] + dx * c - dy * s, centro[1] + dx * s + dy * c, a[2]];
}

export function pendientes(caras, t) {
  let a = 0,
    b = caras.length / 4;
  while (a < b) {
    const i = (a + b) >>> 1;
    if (caras[4 * i + 3] > t) a = i + 1;
    else b = i;
  }
  return a;
}
