// Gestos de cada tarea manual. Los segundos son ilustrativos y caben siempre en la fase del motor.
// Una acción fija cambia lo que nombra y deja lo demás como estaba. La que no tiene `s` ocupa el tiempo
// que sobra. Si la fase dura menos que las acciones fijas, se comprimen todas a la vez.

const acotar = (u) => Math.max(0, Math.min(1, u));
const suave = (u) => u * u * (3 - 2 * u);

export const UTILES = ["Pistola de soplado", "Comparador"];
const SUELTA = { izq: "reposo", der: "reposo" };
const ABRIR = [
  { haz: "Abre las puertas", s: 0.9, en: "boca", izq: "tirador_i", der: "tirador_d", mira: "pieza" },
  { s: 1, mueve: { puerta_i: 0.62, puerta_d: 0.62, acceso: 1 } },
  { s: 0.6, ...SUELTA, mueve: { puerta_i: 1, puerta_d: 1 } },
];
const CERRAR = [
  { haz: "Cierra las puertas", s: 0.7, en: "hoja_i", izq: "tirador_i", mira: "pieza" },
  { s: 1.1, mueve: { puerta_i: 0 } },
  { s: 0.7, en: "hoja_d", izq: "reposo", der: "tirador_d" },
  { s: 1.1, mueve: { puerta_d: 0 } },
];
const MARCHA = [
  { haz: "Va al panel", s: 2, en: "panel", izq: "reposo", der: "marcha", mira: "pantalla" },
  { haz: "Da marcha", s: 1, der: "reposo", mueve: { acceso: 0 } },
];
const soplar = (s) => [
  { haz: "Sopla el útil", s: 0.7, en: "boca", der: "soplado", util: "Pistola de soplado", mira: "soplado" },
  { s: s - 1.2, repite: { mm: [170, 0, 0], s: 1.2 } },
  { s: 0.5, der: "reposo" },
];

const PLANTILLAS = {
  tapa_carga: [
    ...ABRIR,
    ...soplar(2.5),
    { haz: "Toma la tapa", s: 2, en: "soporte", izq: "pieza_i", der: "pieza_d", mira: "pieza", util: null },
    { haz: "Acerca la tapa", s: 0.8, pieza: "brazos" },
    { s: 2.2, en: "boca", pieza: "umbral" },
    { haz: "Deja la tapa en los apoyos", s: 1.6, pieza: "sobre" },
    { s: 1.4, pieza: "asiento" },
    { haz: "Retira las manos", s: 1.5, ...SUELTA },
    { haz: "Amarra la tapa", s: 1.5, izq: "apriete", der: "valvula", mira: "valvula" },
    { s: 2.5, mueve: { JA: 1 } },
    { s: 1.5, mira: "pieza" },
    { s: 1.5, ...SUELTA },
    { haz: "Mira el asiento", inclina: 18 },
  ],
  tapa_verificacion: [
    { haz: "Comprueba las referencias", s: 1.2, en: "boca", der: "referencia", mira: "referencia", inclina: 0, util: "Comparador" },
    { mira: "referencia" },
    { haz: "Retira las manos", s: 2, ...SUELTA, mira: "pieza" },
    ...CERRAR.map((a, i) => (i ? a : { ...a, util: null })),
    ...MARCHA,
  ],
  tapa_relevo_JI1: [
    ...ABRIR,
    ...soplar(4),
    { haz: "Cierra el apriete de planeado", s: 1.5, der: "valvula", mira: "pieza", util: null },
    { s: 2, mueve: { JI1: 1 } },
    { haz: "Retira los aprietes de mandrinado", s: 2, mueve: { JA: 0 } },
    { s: 1, der: "reposo" },
    { haz: "Comprueba el apriete", inclina: 18 },
    { ...CERRAR[0], inclina: 0 },
    ...CERRAR.slice(1),
    ...MARCHA,
  ],
  tapa_relevo_JI2: [
    ...ABRIR,
    ...soplar(4),
    { haz: "Cierra el segundo apriete", s: 1.5, der: "valvula", mira: "pieza", util: null },
    { s: 2, mueve: { JI2: 1 } },
    { haz: "Retira el primer apriete", s: 2, mueve: { JI1: 0 } },
    { s: 1, der: "reposo" },
    { haz: "Comprueba el apriete", inclina: 18 },
    { ...CERRAR[0], inclina: 0 },
    ...CERRAR.slice(1),
    ...MARCHA,
  ],
  tapa_descarga: [
    ...ABRIR,
    ...soplar(3),
    { haz: "Suelta la tapa", s: 1.5, izq: "apriete", der: "valvula", mira: "pieza", util: null },
    { s: 1.5, mueve: { JI2: 0 } },
    { haz: "Toma la tapa", s: 1.5, izq: "pieza_i", der: "pieza_d" },
    { haz: "Retira la tapa", s: 1.2, pieza: "sobre" },
    { s: 1.3, pieza: "umbral" },
    { haz: "Lleva la tapa al bastidor", s: 2.2, en: "salida", pieza: "brazos" },
    { s: 1.5, pieza: "salida" },
    { s: 0.8, ...SUELTA },
    { haz: "Mira la pieza", mira: "pieza" },
    { haz: "Vuelve a la máquina", s: 1.2, en: "hoja_i" },
    ...CERRAR,
    ...MARCHA,
  ],
};
// Sitios de la pieza que la llevan en las manos. Sin nadie en el puesto vuelve a su último apoyo.
const EN_MANOS = new Set(["brazos", "umbral", "sobre"]);

const REPOSO = {
  ...SUELTA,
  en: null,
  mira: null,
  pieza: null,
  inclina: 0,
  util: null,
  mandos: { puerta_i: 0, puerta_d: 0, acceso: 1 },
};
const siguiente = (estado, { haz = estado.haz, mueve, repite = null, s, ...cambios }) => {
  const nuevo = {
    ...estado,
    ...cambios,
    haz,
    repite,
    s,
    mandos: { ...estado.mandos, ...mueve },
  };
  nuevo.apoyo = EN_MANOS.has(nuevo.pieza) ? estado.apoyo : nuevo.pieza;
  return nuevo;
};

/**
 * Lo que hace el puesto en un instante de la fase `n`. Devuelve el estado de partida `a`, el de llegada `b` y la
 * parte hecha `u` entre los dos. Todo lo que se toca se mueve con la misma `u`, así que la mano no se separa.
 * En una fase automática no hay nadie: vale el estado en que quedó la última tarea.
 */
export function gesto(tareas, fases, n, hecho, total) {
  const acciones = (j) => PLANTILLAS[tareas[fases[j].nombre]];
  let estado = siguiente(REPOSO, { pieza: acciones(0) ? "entrada" : "asiento" });
  const auto = (e) => ({ ...e, mandos: { ...e.mandos, acceso: 0 } });
  for (let j = 0; j < n - 1; j++) {
    for (const x of acciones(j) ?? []) estado = siguiente(estado, x);
    if (!acciones(j)) estado = { ...auto(estado), en: null };
  }
  const suyas = acciones(n - 1);
  if (!suyas) {
    const e = auto(estado);
    return { a: e, b: e, u: 1 };
  }
  // Tras una fase automática, la persona llega directamente al sitio de su primera acción.
  estado = { ...estado, en: estado.en ?? suyas[0].en };
  const fijo = suyas.reduce((s, x) => s + (x.s ?? 0), 0);
  const escala = Math.min(1, total / fijo);
  let inicio = 0;
  for (const [i, x] of suyas.entries()) {
    const b = siguiente(estado, x);
    const dura = x.s === undefined ? Math.max(0, total - fijo) : x.s * escala;
    if (hecho < inicio + dura || i === suyas.length - 1) {
      const pasado = Math.min(dura, hecho - inicio);
      const u = dura ? pasado / dura : 1;
      const { mm, s } = x.repite ?? {};
      const onda = mm && Math.sin(2 * Math.PI * u * Math.max(1, Math.round(dura / s)));
      // La acción que llena la fase se coloca pronto y luego espera.
      const w = x.s === undefined ? acotar(pasado / 0.8) : u;
      return { a: estado, b, u: suave(w), vaiven: mm?.map((v) => v * onda) };
    }
    inicio += dura;
    estado = b;
  }
}
