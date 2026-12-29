// Pose de cada parte móvil en un instante, sin gráficos. Cotas en mm con Z hacia arriba, como en Fusion.
import { BRAZO, cicloCulata, cicloTapa, dobleBrazo, ejes } from "./ejes.mjs";
import { delCuerpo, pasoCorto, pasos } from "./personas.mjs";
import { UTILES, gesto, preparacion } from "./tareas.mjs";
import { cuantos, faseEn } from "./turno.mjs";

const IDENTIDAD = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const limitar = (u) => Math.max(0, Math.min(1, u));

// La operación que sigue en la misma máquina trabaja la pieza ya montada.
function continua(ruta, op) {
  const operaciones = Object.keys(ruta);
  return ruta[operaciones[operaciones.indexOf(op) + 1]]?.recurso === ruta[op].recurso;
}

// Quien sigue sin pausa en el puesto parte de donde acabó su tarea anterior.
function enlazada(s, modelo, ficha, historial, actual) {
  if (!s.atendido || !s.gesto.empieza) return s;
  const previa = historial[cuantos(historial, (e) => e.inicio_s < actual.inicio_s) - 1];
  if (previa?.persona !== actual.persona || actual.inicio_s - previa.fin_s >= 1e-6) return s;
  const desde = sitioEn(modelo, ficha, historial, previa.fin_s - 1e-3, previa);
  return { ...s, desde, gesto: { ...s.gesto, a: { ...s.gesto.a, en: "desde" } } };
}

// Mandos del puesto en el instante t. La fase detenida por una avería conserva su avance.
export function situacion(modelo, ficha, historial, t, actual) {
  const prepara = actual?.tipo === "fases" && !actual.fase;
  const fase = !prepara && faseEn(historial, t);
  const s = { t, atendido: actual?.tipo === "fases" && actual.persona != null, presente: false, cierre: 1, apertura: 0, elevacion: 0 };
  if (!fase) {
    Object.assign(s, { cierre_i: 1, cierre_d: 1, JA_suelto: 1, carro_dentro: 1, A_cero: 1 });
    // El horno que espera su primera cesta del turno la recibe abierto y con el carro fuera.
    if (ficha.puesto?.carretilla_mm && historial.find((e) => e.tipo === "fases")?.fase === 1)
      Object.assign(s, { cierre: 0, carro_dentro: 0 });
    return prepara ? enlazada({ ...s, gesto: preparacion(t - actual.inicio_s) }, modelo, ficha, historial, actual) : s;
  }
  const { hecho, total } = fase,
    { operacion, fase: n } = fase.e,
    { fases } = modelo.ruta[operacion];
  const g = gesto(ficha, operacion, fases, n, hecho, total);
  const mando = (k) => pasoCorto([g.a.mandos[k] ?? 0], [g.b.mandos[k] ?? 0], g.u)[0];
  const acabado =
    hecho >= total && n === fases.length && actual?.tipo !== "bloqueos" && !continua(modelo.ruta, operacion);
  Object.assign(s, ejes(fases[n - 1].nombre, hecho, total));
  for (const k of Object.keys(g.b.mandos)) s[k] = mando(k);
  s.apertura = Math.max(mando("puerta"), mando("puerta_s"));
  Object.assign(s, {
    operacion,
    gesto: g,
    cierre: 1 - s.apertura,
    cierre_i: 1 - mando("puerta_i"),
    cierre_d: 1 - mando("puerta_d"),
    JA_suelto: 1 - mando("JA"),
    carro_dentro: 1 - mando("carro"),
    presente: !acabado && g.b.piezas[0] !== null,
  });
  if (ficha.husillo_mm) {
    s.ciclo =
      operacion === "TAP-01" ? cicloTapa(modelo, n, hecho, total) : cicloCulata(fases, n, hecho, total);
    s.acceso = Math.max(s.acceso, s.ciclo.regreso);
  }
  s.A_cero = 1 - (s.ciclo?.indexado ?? 0);
  return enlazada(s, modelo, ficha, historial, actual);
}

// En un banco de dos familias, la persona se pone delante de su pieza. Un banco no tiene panel y se prepara desde la pantalla.
const sitiosDe = (ficha, s) => {
  const { sitios } = ficha.puesto ?? {};
  return { panel: sitios?.pantalla, ...sitios, ...piezas(ficha, s)[0]?.sitios, desde: s.desde };
};
// Dónde está de pie quien atiende el puesto.
export function sitioEn(modelo, ficha, historial, t, actual) {
  const s = situacion(modelo, ficha, historial, t, actual);
  const sitios = sitiosDe(ficha, s),
    { a, b, u } = s.gesto;
  return pasoCorto(sitios[a.en], sitios[b.en], u);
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
    estira,
  } of movimientos) {
    const u = entre
      ? limitar((s[mando] - entre[0]) / (entre[1] - entre[0]))
      : s[mando];
    if (!u) continue;
    m = producto(
      desplaza_mm
        ? desplazar(desplaza_mm.map((v) => v * u))
        : estira
          ? estirar(2, estira.desde_mm, 1 + (estira.veces - 1) * u)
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
// Alarga un tramo de cadena o un brazo telescópico a lo largo de un eje, desde una cota fija.
const estirar = (eje, desde, k) =>
  IDENTIDAD.map((v, i) => (i === 5 * eje ? k : i === 12 + eje ? desde * (1 - k) : v));
// Inversa de un giro con desplazamiento.
function inversa(m) {
  const r = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, 0, 0, 0, 1];
  return producto(r, desplazar([-m[12], -m[13], -m[14]]));
}
export const aplicar = (m, [x, y, z]) =>
  [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
// Las dos son movimientos: su última fila es siempre 0, 0, 0, 1.
function producto(a, b) {
  const r = [];
  for (let j = 0; j < 16; j += 4) {
    const [x, y, z, w] = [b[j], b[j + 1], b[j + 2], b[j + 3]];
    for (let i = 0; i < 3; i++) r.push(a[i] * x + a[4 + i] * y + a[8 + i] * z + a[12 + i] * w);
    r.push(w);
  }
  return r;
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

const EJE_Z = [0, 0, 1];
const giroZ = (grados) => girar(EJE_Z, [0, 0, 0], (grados * Math.PI) / 180);
// Lleva el centro de la pieza a un lugar. `giro` es hacia dónde queda su lado largo.
const colocada = ([x, y, z, giro], { centro_mm, giro_grados = 0 }) =>
  producto(desplazar([x, y, z]), producto(giroZ(giro - giro_grados), desplazar(centro_mm.map((v) => -v))));

const piezas = (ficha, s) =>
  (ficha.piezas ?? []).filter((p) => compatible(p, [s.operacion]));

// Puntos de la pieza que toca la persona, según sus medidas.
function puntosPieza({ centro_mm, medio_mm, giro_grados = 0, agarre_mm }, nodo, tumbada) {
  // La culata girada en el divisor vuelve a tener arriba su otra cara.
  const [a, b, c] = tumbada ? [medio_mm[0], medio_mm[2], medio_mm[1]] : medio_mm;
  const [ga, gb, gc] = agarre_mm ?? [a + 12, 0.8 * b, 0];
  const giro = tumbada ? girar([1, 0, 0], [0, 0, 0], Math.PI / 2) : giroZ(giro_grados);
  const xyz = (p) => aplicar(producto(desplazar(centro_mm), giro), p);
  const lista = (nombre, n, p) =>
    Array.from({ length: n }, (_, k) => [`${nombre}_${k + 1}`, p(n > 1 ? (2 * k) / (n - 1) - 1 : 0)]);
  return Object.fromEntries(
    [
      ["pieza", [0, 0, 0]],
      ["pieza_i", [-ga, -gb, gc]],
      ["pieza_d", [ga, -gb, gc]],
      // Agarre por los lados, cerca de un extremo.
      ["canto_i", [-0.64 * a, b, 0]],
      ["canto_d", [-0.64 * a, -b, 0]],
      ["soplado", [0, -0.5 * b, c + 170]],
      ["sujeta", [-0.75 * a, -b, c]],
      ...lista("medida", 3, (x) => [0.4 * a * x + 40, -0.5 * b, c + 44]),
      ...lista("borde", 4, (x) => [0.8 * a * x, -b, c + 10]),
      ...lista("boca", 7, (x) => [0.7 * a * x, (x > 0 ? -0.5 : -0.75) * b, c + 60]),
    ].map(([nombre, p]) => [nombre, { nodo, xyz: xyz(p) }]),
  );
}

const ALTO_SOBRE_MM = 130;
/** Centro de la pieza en cada lugar con nombre. `asiento` es la pose de su sitio en la máquina. */
function lugares({ puesto }, pieza, i, asiento, en) {
  const centro = aplicar(asiento, pieza.centro_mm),
    { giro_grados = 0, medio_mm } = pieza,
    { portico } = puesto;
  const [x, y, z] = centro;
  // El pórtico no sigue a la pieza cuando la máquina la mueve.
  const [px, py, pz] = portico ? pieza.centro_mm : centro;
  const fijos = {
    asiento: [x, y, z],
    sobre: [x, y, z + ALTO_SOBRE_MM],
    ...(portico && {
      cuna: [px, portico.y_mm, pz],
      sobre_cuna: [px, portico.y_mm, pz + portico.alto_mm],
      sobre_asiento: [px, py, pz + portico.alto_mm],
      colgada: [px, portico.cuna === false ? py : portico.y_mm, pz + 420],
    }),
    ...(puesto.colgada_mm && { colgada: [x, y, z + puesto.colgada_mm] }),
  };
  return (nombre) => {
    if (nombre === "brazos") return [...delCuerpo(en, puesto.brazos_mm), en[2]];
    const sale = nombre.endsWith("_s");
    const lugar = fijos[sale ? nombre.slice(0, -2) : nombre];
    if (lugar) return [...lugar.map((v, i) => v + (sale ? (portico.salida_mm?.[i] ?? 0) : 0)), giro_grados];
    const sitio = pieza.sitios_pieza?.[nombre] ?? puesto.sitios_pieza[nombre];
    const [sx, sy, sz, giro] = sitio[i]?.length ? sitio[i] : sitio;
    return [sx, sy, sz + medio_mm[2], giro];
  };
}

const LARGO_UTIL_MM = 190;
// La mesa lleva cada punto de la receta bajo el husillo y el cabezal baja la punta a su cota.
function ejesLagun(ficha, [cx, cy, cz], { acceso, ciclo }) {
  const [x, y, z] = ciclo.pose?.xyz ?? [0, 0, 0];
  const [hx, hy, hz] = ficha.husillo_mm;
  const trabajo = 1 - acceso;
  return {
    mesa_x: trabajo * (hx - cx - x),
    mesa_y: trabajo * (hy - cy + y) + acceso * ficha.acceso_mm,
    cabezal_z: trabajo * ciclo.altura * (cz - z + LARGO_UTIL_MM - hz),
  };
}

// Herramientas y doble brazo de la Lagun.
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

// Pórtico esquemático: el mástil sube y baja, y el brazo telescópico entra en la máquina con la pinza.
function cargador({ cenital, cuna, columna = "izquierda", salida_mm }, base, pinza, z) {
  const [x, y, alto] = aplicar(inversa(base), pinza);
  const enMastil = [x, cenital ? y : 0, alto];
  const si = (visible, pose = IDENTIDAD) => (visible ? pose : null);
  const pie = estirar(2, 0, (z - 120) / 1000),
    apoyos = desplazar([0, 0, z]);
  return {
    "Columna izquierda": si(columna === "izquierda"),
    "Columna derecha": si(columna === "derecha"),
    "Viga transversal": si(cenital),
    Prolongación: si(salida_mm),
    "Pie de la cuna": si(cuna !== false, pie),
    "Apoyos de la cuna": si(cuna !== false, apoyos),
    "Pie de la cuna de salida": si(salida_mm, pie),
    "Apoyos de la cuna de salida": si(salida_mm, apoyos),
    Mástil: desplazar(enMastil),
    "Brazo telescópico": cenital || y < 1 ? null : producto(desplazar([x, 0, alto]), estirar(1, 0, y / 1000)),
    Pinza: desplazar([x, y, alto]),
  };
}

// Gancho de la pluma en un lugar dado por giro, radio y altura.
function pluma([giro, radio, alto], techo) {
  const brazo = giroZ(giro);
  const en = (z) => producto(brazo, desplazar([radio, 0, z]));
  return {
    Brazo: brazo,
    Polipasto: en(0),
    Cable: producto(en(alto), estirar(2, 0, (techo - alto) / 1000)),
    Gancho: en(alto),
  };
}
const enGancho = ([giro, radio, alto]) => aplicar(giroZ(giro), [radio, 0, alto]);

/** Postura de quien atiende el puesto, con las manos en lo que toca. */
function postura(sitios, puntos, s, poseDe) {
  const { a, b, u, vaiven } = s.gesto;
  const [en, hacia] = [sitios[a.en], sitios[b.en]];
  const sitio = pasoCorto(en, hacia, u);
  const punto = ({ cual }, nombre, lado) => {
    if (nombre === "reposo") return delCuerpo(sitio, [lado === "i" ? 235 : -235, 70, 830]);
    const { nodo, xyz } = puntos[nombre] ?? puntos.piezas[cual]?.[nombre] ?? puntos.centro;
    return nodo ? aplicar(poseDe(nodo), xyz) : xyz;
  };
  const manos = [
    pasoCorto(punto(a, a.izq, "i"), punto(b, b.izq, "i"), u),
    pasoCorto(punto(a, a.der, "d"), punto(b, b.der, "d"), u),
  ];
  if (vaiven) manos[1] = manos[1].map((v, i) => v + vaiven[i]);
  const ver = (e) => (e.mira ? punto(e, e.mira) : delCuerpo(sitio, [0, 1200, 1150]));
  return {
    sitio,
    pies: pasos(en, hacia, u),
    manos,
    mira: pasoCorto(ver(a), ver(b), u),
    inclina: pasoCorto([a.inclina], [b.inclina], u)[0],
    util: b.util && { nodo: b.util, pose: producto(desplazar(manos[1]), giroZ(sitio[2])) },
  };
}

/**
 * Partes del puesto con la pose de sus nodos móviles y postura de quien lo atiende. Una pose nula oculta el nodo o el
 * modelo. La de cada nodo es relativa a la base de su modelo.
 */
export function puesto(fichas, modelo, operaciones, s) {
  const ficha = fichas[modelo];
  const { gesto: g } = s;
  const marco = Math.round(s.marco ?? 0);
  const montado = (a) => (a.marco === undefined || a.marco === marco) && (!a.con_pieza || s.presente);
  const montados = amarres(ficha, operaciones);
  const cero = s.ciclo && fichas[montados.find(montado).modelo].cero_mm;
  const mandos = cero ? { ...s, ...ejesLagun(ficha, cero, s) } : s;
  const movida = (suya, nodo) => mover((suya.movimientos ?? []).filter((m) => m.nodos.includes(nodo)), mandos);
  const poses = (suya) =>
    Object.fromEntries(
      (suya.movimientos ?? []).flatMap((m) => m.nodos.filter((n) => n !== "amarre").map((n) => [n, movida(suya, n)])),
    );
  const { puntos: propios_ } = ficha.puesto ?? {};
  // Un banco no tiene mando de marcha y se prepara con el teclado.
  const puntos = { piezas: [], centro: { xyz: ficha.puesto?.mira_mm }, marcha: propios_?.teclado_d, ...propios_ },
    // Pose de lo que tocan las manos y no es un nodo de la máquina.
    sueltos = {};
  const sitios = sitiosDe(ficha, s);
  let pinza = null;
  // Coloca las piezas de un modelo situado en `base`.
  function poner(suya, nodos, base) {
    for (const { nodo } of suya.piezas ?? []) nodos[nodo] = null;
    if (!s.presente) return;
    const { a, b, u } = g;
    const en = b.en ? pasoCorto(sitios[a.en], sitios[b.en], u) : null;
    piezas(suya, s).forEach((p, i) => {
      const asiento = producto(base, movida(suya, p.nodo));
      const lugar = lugares(ficha, p, i, asiento, en);
      // Si una avería corta el gesto, lo que iba en las manos espera en su último apoyo. Lo del pórtico sigue colgado.
      const enManos = a.piezas[i] !== a.apoyos[i] && u < 1;
      const [de, hasta] = s.atendido ? [a.piezas[i], b.piezas[i]] : [a.apoyos[i], (enManos ? a : b).apoyos[i]];
      const pose =
        de === "asiento" && hasta === "asiento" ? asiento : colocada(pasoCorto(lugar(de ?? hasta), lugar(hasta), u), p);
      nodos[p.nodo] = producto(inversa(base), pose);
      sueltos["pieza " + i] = pose;
      if (i === b.cual) sueltos.pieza = pose;
      puntos.piezas[i] = puntosPieza(p, "pieza " + i, p.volcada && s.A_cero === 1);
      if (i !== b.cual) return;
      const agarra = (e, pieza) => lugar(e.pinza === "pieza" ? pieza : e.pinza);
      if (ficha.puesto.portico) pinza = pasoCorto(agarra(a, de), agarra(b, hasta), u).slice(0, 3);
    });
  }
  const nodos = poses(ficha);
  for (const d of ficha.dotacion ?? [])
    if (!compatible(d, operaciones)) nodos[d.nodo] = null;
  poner(ficha, nodos, IDENTIDAD);
  const partes = [{ modelo, base: IDENTIDAD, nodos }];

  const jib = anexos(ficha, operaciones).find((a) => a.modelo === "pluma-ligera");
  const gancho = jib && (g ? pasoCorto(jib.lugares[g.a.pluma], jib.lugares[g.b.pluma], g.u) : jib.lugares.peana);
  for (const a of montados) {
    const suya = fichas[a.modelo],
      puesta = montado(a),
      base = producto(movida(ficha, "amarre"), situar(a.lugar)),
      propios = poses(suya);
    if (puesta) {
      poner(suya, propios, base);
      Object.assign(puntos, suya.puntos);
      sueltos.amarre = base;
    } else if (suya.cuelga) {
      // El marco superior va colgado de la pluma, o espera en su peana, hasta que queda puesto.
      const [x, y, z] = enGancho(gancho).map((v, i) => v - enGancho(jib.lugares.puesto)[i]);
      sueltos.marco = desplazar([x, y + ficha.acceso_mm, z]);
      for (const nodo of [...Object.keys(propios), ...suya.cuelga.fijos])
        propios[nodo] = suya.cuelga.nodos.includes(nodo)
          ? producto(inversa(base), producto(sueltos.marco, propios[nodo]))
          : null;
    }
    if (suya.cuelga) {
      sueltos.marco ??= base;
      Object.assign(puntos, suya.cuelga.puntos);
    }
    partes.push({ modelo: a.modelo, base: puesta || suya.cuelga ? base : null, nodos: propios });
  }
  const persona = s.atendido && g.b.en ? postura(sitios, puntos, s, (n) => sueltos[n] ?? nodos[n]) : null;
  for (const { modelo: id, lugar } of anexos(ficha, operaciones)) {
    const base = situar(lugar);
    let suyos = {};
    if (id === "cambio-lagun") suyos = cambiador(s.ciclo, desplazar([0, 0, mandos.cabezal_z ?? 0]));
    if (id === "pluma-ligera") suyos = pluma(gancho, jib.techo_mm);
    if (id === "cargador-portico") {
      const [p] = ficha.piezas;
      pinza ??= lugares(ficha, p, 0, IDENTIDAD)("colgada").slice(0, 3);
      suyos = cargador(ficha.puesto.portico, base, pinza, p.centro_mm[2]);
    }
    if (id === "utiles-de-mano")
      for (const nodo of UTILES)
        suyos[nodo] = persona?.util?.nodo === nodo ? persona.util.pose : null;
    partes.push({ modelo: id, base, nodos: suyos });
  }
  return { partes, persona };
}
