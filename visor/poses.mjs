// Pose de cada parte móvil en un instante, sin gráficos. Cotas en mm con Z hacia arriba, como en Fusion.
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
export function situacion(ruta, historial, t, actual) {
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
  return {
    operacion: fase?.e.operacion,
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
        ? [...IDENTIDAD.slice(0, 12), ...desplaza_mm.map((v) => v * u), 1]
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

function piezas(ficha, s) {
  return (ficha.piezas ?? []).map((p) => [
    p.nodo,
    s.presente &&
      compatible(p, [s.operacion]) &&
      (!p.desde || s.pasada(p.desde, p.en)) &&
      (!p.hasta || !s.pasada(p.hasta, p.en)),
  ]);
}

// Modelos del puesto con la pose de sus nodos móviles. Una pose nula oculta el nodo o el modelo.
export function poses(fichas, modelo, operaciones, s) {
  const ficha = fichas[modelo];
  const pose = (nodo) =>
    mover(
      (ficha.movimientos ?? []).filter((m) => m.nodos.includes(nodo)),
      s,
    );
  const nodos = {};
  for (const nodo of (ficha.movimientos ?? []).flatMap((m) => m.nodos))
    if (nodo !== "amarre") nodos[nodo] ??= pose(nodo);
  for (const d of ficha.dotacion ?? [])
    if (!compatible(d, operaciones)) nodos[d.nodo] = null;
  for (const [nodo, visible] of piezas(ficha, s))
    nodos[nodo] = visible ? (nodos[nodo] ?? IDENTIDAD) : null;
  return [
    { modelo, base: IDENTIDAD, nodos },
    ...amarres(ficha, operaciones).map((a) => {
      const montado =
        (!a.desde || s.pasada(a.desde)) &&
        (!a.hasta || !s.pasada(a.hasta)) &&
        (!a.con_pieza || s.presente);
      return {
        modelo: a.modelo,
        base: montado ? producto(pose("amarre"), situar(a.lugar)) : null,
        nodos: Object.fromEntries(
          piezas(fichas[a.modelo], s).map(([nodo, visible]) => [
            nodo,
            visible ? IDENTIDAD : null,
          ]),
        ),
      };
    }),
  ];
}
