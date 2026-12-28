// Las marcas son segundos absolutos. Las ventanas son semiabiertas.
export function exigir(ok, motivo) {
  if (!ok) throw Error(motivo);
}

export async function leer(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  const datos = new Uint8Array(await new Response(stream).arrayBuffer());
  const salto = datos.indexOf(10);
  const dec = new TextDecoder();
  const meta = JSON.parse(dec.decode(datos.subarray(0, salto)));
  exigir(meta.schemaVersion === 1 && meta.units?.join() === "s,m", "Versión o unidades incompatibles");
  const cuerpo = datos.subarray(salto + 1);
  const sha = new Uint8Array(await crypto.subtle.digest("SHA-256", cuerpo));
  exigir(
    sha.toHex() === meta.sha256 && meta.runId === meta.sha256.slice(0, 16),
    "Huella de ejecución incorrecta",
  );
  const { modelo, config, balance, piezas, eventos } = JSON.parse(dec.decode(cuerpo));
  const { inicio_s: a, fin_s: b } = config;
  const bloques = new Set(modelo.plano.elementos.map((e) => e.id));
  const puestos = new Map(modelo.unidades.map((u) => [clave(u), u]));
  exigir(
    b > a && b - a === 28800 && puestos.size === 116 && modelo.unidades.every((u) => bloques.has(u.bloque)),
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
  function contar(lista, t) {
    let lo = 0,
      hi = lista.length;
    while (lo < hi) {
      const m = (lo + hi) >>> 1;
      if (hasta(lista[m], t)) lo = m + 1;
      else hi = m;
    }
    return lo;
  }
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

const recta = ([a, b]) => ({
  l: Math.hypot(a[0] - b[0], a[1] - b[1]),
  xy: (u) => a.map((v, i) => v + (b[i] - v) * u),
});
export function recorrido(r) {
  const [a, b] = r.angulos.map((v) => (v * Math.PI) / 180);
  const arco = {
    l: r.radio * Math.abs(b - a),
    xy: (u) => [Math.cos, Math.sin].map((f, i) => r.centro[i] + r.radio * f(a + (b - a) * u)),
  };
  const pasos = [...r.rectas.map(recta), arco, recta(r.residual)];
  let fin = 0;
  for (const p of pasos) {
    p.inicio = fin;
    fin += (p.l * 60) / r.fresa.vf_mm_min;
    p.fin = fin;
  }
  exigir(Math.abs(fin - r.avance_s) < 1e-5, "La trayectoria no concuerda con la receta");
  return {
    pasos,
    fin,
    pose(t) {
      const p = pasos.find((tramo) => t < tramo.fin) ?? pasos.at(-1);
      return { i: pasos.indexOf(p), xy: p.xy((Math.min(t, fin) - p.inicio) / (p.fin - p.inicio)) };
    },
  };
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
