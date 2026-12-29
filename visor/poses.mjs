// Pose de cada parte móvil en un instante, sin gráficos. Cotas en mm con Z hacia arriba, como en Fusion.
import { BRAZO, cicloTapa, dobleBrazo } from "./ejes.mjs";
import { delCuerpo, pasoCorto, pasos } from "./personas.mjs";
import { UTILES, gesto } from "./tareas.mjs";
import { faseEn } from "./turno.mjs";

const CARGA = /^carga/,
  DESCARGA = /descarga/,
  ATENCION = /^(relevo_bridas|desbarbado)/,
  CORTE = /^(mandrinado|planeado|mecanizado|proceso_de_estacion)/,
  LAVADO = /^(asperjado|lavado|aclarado)/;
const IDENTIDAD = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const limitar = (u) => Math.max(0, Math.min(1, u));
// Sube y baja en el 15 % inicial y final de la fase, para que empiece y acabe en reposo.
const rampa = (f) => limitar(Math.min(f, 1 - f) / 0.15);

// Mandos del puesto en el instante t. La fase detenida por una avería conserva su avance.
export function situacion(modelo, ficha, historial, t, actual) {
  const { ruta } = modelo;
  const fase = faseEn(historial, t);
  const { recurso, fases } = fase ? ruta[fase.e.operacion] : {};
  const n = fase ? fase.e.fase - 1 : -1,
    f = fase ? limitar(fase.hecho / fase.total) : 0,
    nombre = fases?.[n].nombre ?? "";
  const si = (patron, valor) => (patron.test(nombre) ? valor : 0);
  const apertura_carga = si(CARGA, rampa(f)),
    apertura_descarga = si(DESCARGA, rampa(f)),
    apertura = apertura_carga || apertura_descarga || si(ATENCION, rampa(f));
  let presente = Boolean(fase);
  if (CARGA.test(nombre)) presente = f >= 0.5;
  else if (DESCARGA.test(nombre)) presente = f < 0.5;
  else if (fase) {
    const descarga = Object.values(ruta).some(
      (op) =>
        op.recurso === recurso && op.fases.some((x) => DESCARGA.test(x.nombre)),
    );
    // Sin descarga propia, la pieza sale del puesto al acabar la última fase o el bloqueo.
    presente = descarga
      ? !fases.slice(0, n).some((x) => DESCARGA.test(x.nombre))
      : f < 1 || n < fases.length - 1 || actual?.tipo === "bloqueos";
  }
  const s = {
    t,
    cierre_i: 1 - apertura,
    cierre_d: 1 - apertura,
    JA_suelto: 1,
    operacion: fase?.e.operacion,
    atendido: actual?.tipo === "fases" && actual.persona != null,
    presente,
    // Un relevo dentro del ciclo ocurre en la fracción «en» de la fase nombrada.
    pasada(hito, en = 0.5) {
      const k = fases?.findIndex((x) => x.nombre === hito) ?? -1;
      return presente && k >= 0 && (n > k || (n === k && f >= en));
    },
    apertura,
    apertura_carga,
    apertura_descarga,
    cierre: 1 - apertura,
    acercamiento: si(CORTE, rampa(f)),
    vaiven: si(CORTE, Math.sin(2 * Math.PI * f)),
    giro: si(CORTE, f),
    lavado: si(LAVADO, f),
  };
  const tareas = ficha.tareas?.[s.operacion];
  if (!tareas) return s;
  const g = gesto(tareas, fases, n + 1, fase.hecho, fase.total);
  const acabado = f === 1 && n === fases.length - 1 && actual?.tipo !== "bloqueos";
  const mandos = {};
  for (const [k, v] of Object.entries(g.b.mandos))
    mandos[k] = pasoCorto([g.a.mandos[k] ?? 0], [v], g.u)[0];
  Object.assign(s, mandos, {
    cierre_i: 1 - mandos.puerta_i,
    cierre_d: 1 - mandos.puerta_d,
    JA_suelto: 1 - (mandos.JA ?? 0), gesto: g, presente: !acabado && g.b.pieza !== null });
  if (s.operacion === "TAP-01") {
    s.ciclo = cicloTapa(modelo, n + 1, fase.hecho, fase.total);
    s.acceso = Math.max(s.acceso, s.ciclo.regreso);
  }
  return s;
}

// Matriz por columnas del movimiento acumulado.
function mover(movimientos, s) {
  let m = IDENTIDAD;
  for (const {
    mando,
    entre,
    desplaza_mm,
    eje,
    centro_mm,
    vueltas,
    giro_grados,
  } of movimientos) {
    const u = entre
      ? limitar((s[mando] - entre[0]) / (entre[1] - entre[0]))
      : s[mando];
    if (!u) continue;
    m = producto(
      desplaza_mm
        ? desplazar(desplaza_mm.map((v) => v * u))
        : girar(
            eje,
            centro_mm,
            (vueltas ? vueltas * 2 * Math.PI : (giro_grados * Math.PI) / 180) *
              u,
          ),
      m,
    );
  }
  return m;
}
const desplazar = (d) => [...IDENTIDAD.slice(0, 12), ...d, 1];
// Inversa de un giro con desplazamiento.
function inversa(m) {
  const r = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, 0, 0, 0, 1];
  return producto(r, desplazar([-m[12], -m[13], -m[14]]));
}
export const aplicar = (m, [x, y, z]) =>
  [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
function producto(a, b) {
  return b.map((_, i) => {
    let v = 0;
    for (let k = 0; k < 4; k++)
      v += a[(i % 4) + 4 * k] * b[4 * Math.floor(i / 4) + k];
    return v;
  });
}
function girar([x, y, z], c, angulo) {
  const cos = Math.cos(angulo),
    sen = Math.sin(angulo),
    k = 1 - cos;
  const r = [
    [k * x * x + cos, k * x * y + sen * z, k * x * z - sen * y],
    [k * x * y - sen * z, k * y * y + cos, k * y * z + sen * x],
    [k * x * z + sen * y, k * y * z - sen * x, k * z * z + cos],
  ];
  const t = c.map(
    (v, i) => v - r[0][i] * c[0] - r[1][i] * c[1] - r[2][i] * c[2],
  );
  return [...r[0], 0, ...r[1], 0, ...r[2], 0, ...t, 1];
}

// Posición de un útil cuyo origen no es el de la máquina.
const situar = (lugar) =>
  lugar
    ? [
        ...girar(
          [0, 0, 1],
          [0, 0, 0],
          (lugar.giro_grados * Math.PI) / 180,
        ).slice(0, 12),
        ...lugar.desplaza_mm,
        1,
      ]
    : IDENTIDAD;

const compatible = (x, operaciones) =>
  !x.operaciones || x.operaciones.some((op) => operaciones.includes(op));
export const amarres = (ficha, operaciones) =>
  (ficha.amarres ?? []).filter((a) => compatible(a, operaciones));
// Equipo esquemático del puesto, dibujado sin CAD.
export const anexos = (ficha, operaciones) =>
  (ficha.anexos ?? []).filter((a) => compatible(a, operaciones));

function piezas(ficha, s) {
  return (ficha.piezas ?? []).map((p) => [
    p,
    s.presente &&
      compatible(p, [s.operacion]) &&
      (!p.desde || s.pasada(p.desde, p.en)) &&
      (!p.hasta || !s.pasada(p.hasta, p.en)),
  ]);
}

const EJE_Z = [0, 0, 1];
const colocada = ([x, y, z, giro], centro) =>
  producto(
    desplazar([x, y, z]),
    producto(girar(EJE_Z, [0, 0, 0], (giro * Math.PI) / 180), desplazar(centro.map((v) => -v))),
  );

// Pose de la pieza entre los dos sitios de su gesto. En los brazos va con el cuerpo.
function llevar({ puesto }, s, centro, base) {
  const { a, b, u } = s.gesto;
  const en = b.en ? pasoCorto(puesto.sitios[a.en], puesto.sitios[b.en], u) : [0, 0, 0];
  const lugar = (e) => {
    const nombre = s.atendido ? e.pieza : e.apoyo;
    if (nombre === "asiento") return [...aplicar(base, centro), 0];
    if (nombre === "sobre") return [...aplicar(base, centro.with(2, centro[2] + 130)), 0];
    if (nombre === "brazos") return [...delCuerpo(en, puesto.brazos_mm), en[2]];
    return puesto.sitios_pieza[nombre];
  };
  return colocada(pasoCorto(lugar(a), lugar(b), u), centro);
}

const LARGO_UTIL_MM = 190;
// La mesa lleva cada punto de la receta bajo el husillo y el cabezal baja la punta a su cota.
function ejesTapa(fichas, ficha, { acceso, ciclo }) {
  const [x, y, z] = ciclo.pose?.xyz ?? [0, 0, 0];
  const [hx, hy, hz] = ficha.husillo_mm,
    [cx, cy, cz] = fichas["amarre-tapa"].cero_mm;
  const trabajo = 1 - acceso;
  return {
    mesa_x: trabajo * (hx - cx - x),
    mesa_y: trabajo * (hy - cy + y) + acceso * ficha.acceso_mm,
    cabezal_z: trabajo * ciclo.altura * (cz - z + LARGO_UTIL_MM - hz),
  };
}

// Herramientas y doble brazo de la Lagun durante el ciclo de la tapa.
const LIBRE = { altura: 1, herramienta: { sale: "mandrinado", entra: "mandrinado", cambio: 1 } };
function cambiador({ altura, herramienta: { sale, entra, cambio } } = LIBRE, cabezal) {
  const { giro, vuelta, baja } = dobleBrazo(cambio);
  const cambiando = cambio > 0 && cambio < 1;
  const eje = (grados) =>
    producto(desplazar([0, 0, -baja]), girar(EJE_Z, BRAZO.centro, (grados * Math.PI) / 180));
  const nodos = {
    "Doble brazo": altura < 1 ? eje(giro) : null,
    mandrinado: null,
    fresa: null,
    "mandrinado de repuesto": null,
  };
  if (cambiando) nodos[entra === sale ? "mandrinado de repuesto" : entra] = eje(vuelta + 180);
  nodos[cambio >= 1 ? entra : sale] = cambiando ? eje(vuelta) : cabezal;
  return nodos;
}

/** Postura de quien atiende el puesto, con las manos en lo que toca. */
function postura(ficha, puntos, s, poseDe) {
  const [x, y] = ficha.operario_mm;
  if (!s.gesto) {
    // Sin secuencia propia, trabaja delante de la máquina.
    const sitio = [x, y, 0],
      vaiven = 40 * Math.sin(3 * s.t);
    const manos = [1, -1].map((l) => delCuerpo(sitio, [150 * l, 380 + l * vaiven, 1080]));
    return { sitio, pies: pasos(sitio, sitio, 0), manos, mira: delCuerpo(sitio, [0, 600, 1000]) };
  }
  const { a, b, u, vaiven } = s.gesto;
  const { sitios } = ficha.puesto;
  const [en, hacia] = [sitios[a.en], sitios[b.en]];
  const sitio = pasoCorto(en, hacia, u);
  const punto = (nombre, lado) => {
    if (nombre === "reposo") return delCuerpo(sitio, [lado === "i" ? 235 : -235, 70, 830]);
    const { nodo, xyz } = puntos[nombre] ?? puntos[nombre + "_" + lado];
    return nodo ? aplicar(poseDe(nodo), xyz) : xyz;
  };
  const entre = (de, a_, lado) => pasoCorto(punto(de, lado), punto(a_, lado), u);
  const manos = [entre(a.izq, b.izq, "i"), entre(a.der, b.der, "d")];
  if (vaiven) manos[1] = manos[1].map((v, i) => v + vaiven[i]);
  const lejos = () => delCuerpo(sitio, [0, 1200, 1150]);
  const ver = (n) => (n ? punto(n === "pieza" ? "pieza_centro" : n) : lejos());
  return {
    sitio,
    pies: pasos(en, hacia, u),
    manos,
    mira: pasoCorto(ver(a.mira), ver(b.mira), u),
    inclina: pasoCorto([a.inclina], [b.inclina], u)[0],
    util: b.util && { nodo: b.util, pose: colocada([...manos[1], sitio[2]], [0, 0, 0]) },
  };
}

/**
 * Partes del puesto con la pose de sus nodos móviles y postura de quien lo atiende. Una pose nula oculta el nodo o el
 * modelo. La de cada nodo es relativa a la base de su modelo.
 */
export function puesto(fichas, modelo, operaciones, s) {
  const ficha = fichas[modelo];
  const mandos = s.ciclo ? { ...s, ...ejesTapa(fichas, ficha, s) } : s;
  const pose = (nodo) =>
    mover(
      (ficha.movimientos ?? []).filter((m) => m.nodos.includes(nodo)),
      mandos,
    );
  const nodos = {};
  for (const nodo of (ficha.movimientos ?? []).flatMap((m) => m.nodos))
    if (nodo !== "amarre") nodos[nodo] ??= pose(nodo);
  for (const d of ficha.dotacion ?? [])
    if (!compatible(d, operaciones)) nodos[d.nodo] = null;
  for (const [{ nodo }, visible] of piezas(ficha, s))
    nodos[nodo] = visible ? (nodos[nodo] ?? IDENTIDAD) : null;
  const partes = [{ modelo, base: IDENTIDAD, nodos }];
  const puntos = { ...ficha.puesto?.puntos };
  const agarrada = {};
  for (const a of amarres(ficha, operaciones)) {
    const montado =
      (!a.desde || s.pasada(a.desde)) &&
      (!a.hasta || !s.pasada(a.hasta)) &&
      (!a.con_pieza || s.presente);
    const base = producto(pose("amarre"), situar(a.lugar));
    const suya = fichas[a.modelo];
    const propios = Object.fromEntries(
      (suya.movimientos ?? []).flatMap((m) => m.nodos).map((n) => [
        n,
        mover(suya.movimientos.filter((m) => m.nodos.includes(n)), mandos),
      ]),
    );
    for (const [{ nodo, centro_mm }, visible] of piezas(suya, s)) {
      propios[nodo] = visible ? IDENTIDAD : null;
      if (!visible || !s.gesto || !montado) continue;
      agarrada.pieza = llevar(ficha, s, centro_mm, base);
      propios[nodo] = producto(inversa(base), agarrada.pieza);
      puntos.pieza_centro = { nodo: "pieza", xyz: centro_mm };
    }
    if (montado) Object.assign(puntos, suya.puntos);
    agarrada.amarre = base;
    partes.push({ modelo: a.modelo, base: montado ? base : null, nodos: propios });
  }
  puntos.pieza_centro ??= { xyz: ficha.puesto?.puntos.pieza_centro?.xyz ?? [0, 0, 0] };
  const persona = s.atendido ? postura(ficha, puntos, s, (n) => agarrada[n] ?? nodos[n]) : null;
  for (const { modelo: id, lugar } of anexos(ficha, operaciones)) {
    let suyos = {};
    if (id === "cambio-lagun") suyos = cambiador(s.ciclo, desplazar([0, 0, mandos.cabezal_z ?? 0]));
    if (id === "utiles-de-mano")
      for (const nodo of UTILES)
        suyos[nodo] = persona?.util?.nodo === nodo ? persona.util.pose : null;
    partes.push({ modelo: id, base: situar(lugar), nodos: suyos });
  }
  return { partes, persona };
}
