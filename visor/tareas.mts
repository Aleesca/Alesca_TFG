import type { Intervencion, Milimetros, Paso, Segundos } from "./datos.mjs";
type Mandos = Record<string, number | undefined>;
interface Postura {
  haz?: string; en: string | null; mira: string | null; izq: string; der: string;
  util: string | null; pinza: string; pluma: string; inclina: number; ladea: number; cual: number;
  mandos: Mandos; piezas: (string | null)[]; apoyos: (string | null)[];
  repite?: { mm: Milimetros[]; s: Segundos } | null;
}
interface Accion extends Partial<Postura> { s?: Segundos; mueve?: Mandos; pieza?: string; ciclo?: Accion[] }
interface FichaTareas { tareas: Record<string, Record<string, string>>; puesto: { llega?: string } }
interface Gesto { a: Postura; b: Postura; inicio: Segundos; dura: Segundos; espera?: boolean }

// Gestos de cada tarea. El método y los segundos son una propuesta sin cronometrar que cabe en la fase del motor.
// Una acción cambia lo que nombra y deja lo demás como estaba. Las que no tienen `s` ocupan por igual el tiempo que
// sobra, quietas o repitiendo su `ciclo`. Si la fase dura menos que las acciones fijas, se comprimen todas a la vez.

const acotar = (u: number) => Math.max(0, Math.min(1, u));
const suave = (u: number) => u * u * (3 - 2 * u);

export const UTILES = ["Pistola de soplado", "Comparador", "Lima neumática", "Sonda"];
const SUELTA = { izq: "reposo", der: "reposo" };
const PIEZA = { izq: "pieza_i", der: "pieza_d", mira: "pieza", util: null };

// Centro de mecanizado con dos puertas manuales.
const ABRIR = [
  { haz: "Abre las puertas", s: 1.2, en: "boca", izq: "tirador_i", der: "tirador_d", mira: "pieza" },
  { s: 1, mueve: { puerta_i: 0.62, puerta_d: 0.62, acceso: 1 } },
  { s: 0.6, ...SUELTA, mueve: { puerta_i: 1, puerta_d: 1 } },
];
const CERRAR = [
  { haz: "Cierra las puertas", s: 0.7, en: "hoja_i", izq: "tirador_i", der: "reposo", mira: "pieza", util: null, inclina: 0 },
  { s: 1.1, mueve: { puerta_i: 0 } },
  { s: 0.7, en: "hoja_d", izq: "reposo", der: "tirador_d" },
  { s: 1.1, mueve: { puerta_d: 0 } },
];
const MARCHA = [
  { haz: "Va al panel", s: 2, en: "panel", izq: "reposo", der: "marcha", mira: "pantalla", util: null, inclina: 0 },
  { haz: "Da marcha", s: 1, der: "reposo", mueve: { acceso: 0 } },
];
const soplar = (s: Segundos, haz = "Sopla el útil") => [
  { haz, s: 0.8, der: "soplado", util: "Pistola de soplado", mira: "soplado" },
  { s: s - 1.4, repite: { mm: [170, 0, 0], s: 1.2 } },
  { s: 0.6, der: "reposo", util: null },
];
const cargar = (la: string) => [
  { haz: `Toma ${la}`, s: 2, en: "soporte", ...PIEZA },
  { haz: `Acerca ${la}`, s: 0.8, pieza: "brazos" },
  { s: 2.2, en: "boca", pieza: "umbral" },
  { haz: `Deja ${la} en los apoyos`, s: 1.6, pieza: "sobre" },
  { s: 1.4, pieza: "asiento" },
  { haz: "Retira las manos", s: 1.5, ...SUELTA },
];
const descargar = (la: string) => [
  { haz: `Toma ${la}`, s: 1.5, ...PIEZA },
  { haz: `Retira ${la}`, s: 1.2, pieza: "sobre" },
  { s: 1.3, pieza: "umbral" },
  { haz: `Lleva ${la} al soporte`, s: 2.2, en: "salida", pieza: "brazos" },
  { s: 1.5, pieza: "salida" },
  { s: 0.8, ...SUELTA },
  { haz: "Mira la pieza" },
  { haz: "Vuelve a la máquina", s: 1.2, en: "hoja_i" },
  ...CERRAR,
  ...MARCHA,
];
// Pulsa la válvula del útil y cambia los aprietes que diga `mueve`.
const apretar = (haz: string, mueve?: Mandos) => [
  { haz, s: 1.5, der: "valvula", mira: "valvula", util: null },
  { s: 2, mueve },
];
const relevoTapa = (nuevo: string, primero: string, segundo: string) => [
  ...ABRIR,
  ...soplar(4),
  ...apretar(primero, { [nuevo]: 1 }),
  { haz: segundo, s: 2, mueve: { [nuevo === "JI1" ? "JA" : "JI1"]: 0 } },
  { s: 1, der: "reposo", mira: "pieza" },
  { haz: "Comprueba el apriete", inclina: 18 },
  ...CERRAR,
  ...MARCHA,
];

// Una mano sujeta la pieza y la otra lleva el comparador. Se ladea para ver la esfera de frente, lee y apunta el valor.
const medir = (apunta: { vuelve?: Accion; pasos: Accion[] }) => ({
  ciclo: [1, 2, 3].flatMap((k) => [
    { haz: "Coloca el comparador", s: 1.3, der: `medida_${k}`, util: "Comparador", mira: `medida_${k}`, inclina: 14, ...apunta.vuelve },
    { haz: "Lee la medida", s: 4.5, inclina: 20, ladea: 9 },
    ...apunta.pasos,
  ]),
});
const EN_MAQUINA = { pasos: [{ s: 0.8, der: "reposo", inclina: 0, ladea: 0 }] };
const EN_BANCO = {
  vuelve: { en: "banco", izq: "sujeta" },
  pasos: [
    { haz: "Va a la pantalla", s: 1.6, en: "pantalla", der: "teclado_d", izq: "teclado_i", util: null, mira: "pantalla", inclina: 0, ladea: 0 },
    { haz: "Registra la medida", s: 3.4, repite: { mm: [14, 0, 9], s: 0.45 } },
  ],
};

// Banco sin utillaje: la pieza llega al apoyo libre del banco y vuelve a él.
const TRAER = [
  { haz: "Toma la pieza", s: 1.6, en: "soporte", ...PIEZA },
  { haz: "Cambia la pieza de apoyo", s: 1, pieza: "brazos" },
  { s: 2, en: "banco" },
  { haz: "Deja la pieza en el apoyo", s: 1.4, pieza: "asiento" },
  { s: 0.8, ...SUELTA },
];
const RETIRAR = [
  { haz: "Toma la pieza", s: 1.6, en: "banco", ...PIEZA, inclina: 0 },
  { haz: "Lleva la pieza al apoyo de salida", s: 1, pieza: "brazos" },
  { s: 2.2, en: "salida" },
  { s: 1.4, pieza: "salida" },
  { s: 0.8, ...SUELTA },
];
const MIRAR = {
  ciclo: [
    { haz: "Mira la pieza", s: 1, en: "banco", izq: "borde_1", der: "borde_4", util: null, mira: "borde_1", inclina: 20 },
    { s: 3, mira: "borde_4" },
    { s: 3, mira: "borde_2" },
  ],
};
// Movimiento corto y repetido sobre cada zona.
const limar = (zona: string, n: number, s: Segundos, mm: Milimetros[], haz: string) => ({
  ciclo: Array.from({ length: n }, (_, k) => [
    { haz, s: 0.6, en: "banco", izq: "sujeta", der: `${zona}_${k + 1}`, util: "Lima neumática", mira: `${zona}_${k + 1}`, inclina: 14 },
    { s: s - 0.6, repite: { mm, s: 0.5 } },
  ]).flat(),
});
const REBABAR = limar("borde", 4, 4.6, [70, 0, 0], "Repasa la arista");
const CAMBIAR_UTIL = [
  { haz: "Deja el útil", s: 1.5, der: "bandeja", mira: "bandeja", inclina: 0 },
  { haz: "Toma otro útil", util: null },
  { s: 1, der: "reposo", util: "Lima neumática" },
];

// El pórtico levanta la forja. La persona solo la guía.
const GUIAR = [
  { haz: "Guía la forja hasta la cuna", s: 1.6, en: "cuna", ...PIEZA },
  { s: 1.4, pieza: "cuna", pinza: "pieza" },
];
const ENTREGAR = [
  { haz: "Acompaña la salida de la pieza", s: 1.4, pieza: "colgada_s" },
  { s: 0.5, ...SUELTA },
];
// El pórtico mete la forja sin nadie en el puesto. `sube` y `cruza` son los segundos de cada tramo, y `amarra`, los que
// tardan en abrirse o cerrarse las garras y los `apoyos`, que son la luneta y los brazos de medición. Los apoyos se cierran
// cuando la pinza ya ha salido.
const entrar = (sube: Segundos, cruza: Segundos, amarra = 0) => [
  { s: Math.max(0.6, amarra), en: null, mueve: { puerta: 1, garras: 1, apoyos: 1 }, pinza: "cuna" },
  { s: sube, pieza: "sobre_cuna", pinza: "pieza" },
  { s: cruza, pieza: "sobre_asiento" },
  { s: sube, pieza: "asiento" },
  { s: amarra, mueve: { garras: 0 } },
  { s: sube, pinza: "sobre_asiento" },
  { s: cruza, pinza: "sobre_cuna" },
  { s: Math.max(0.6, amarra), pinza: "colgada", mueve: { puerta: 0, apoyos: 0 } },
  {},
];
// Con carga por arriba el recorrido vertical es mayor. La pinza se queda en alto sobre la cuna durante el proceso.
const CENITAL = { sube: 1.28, cruza: 1.18 };
const ENTRAR_CENITAL = [
  ...entrar(CENITAL.sube, CENITAL.cruza).slice(0, 6),
  { s: CENITAL.cruza, pinza: "sobre_cuna", mueve: { puerta: 0 } },
  {},
];
const extraer = (sube: Segundos, cruza: Segundos, amarra = 0) => [
  { haz: "Espera la pieza", s: Math.max(0.5, amarra), ...SUELTA, en: "cuna_s", mira: "pieza", pinza: "sobre_cuna_s", mueve: { puerta_s: 1, apoyos: 1 } },
  { s: cruza, pinza: "sobre_asiento_s" },
  { s: sube, pinza: "asiento_s" },
  { s: amarra, mueve: { garras: 1 } },
  { s: sube, pieza: "sobre_asiento_s", pinza: "pieza" },
  { s: cruza, pieza: "sobre_cuna_s" },
  { s: sube, pieza: "cuna_s", mueve: { puerta_s: 0, garras: 0, apoyos: 0 } },
  { haz: "Comprueba la pieza", izq: "pieza_i", der: "pieza_d" },
  ...ENTREGAR,
];
const EXTRAER_CENITAL = [
  { haz: "Espera la pieza", s: CENITAL.cruza, ...SUELTA, en: "cuna_s", mira: "pieza", pinza: "sobre_asiento_s", mueve: { puerta_s: 1 } },
  ...extraer(CENITAL.sube, CENITAL.cruza).slice(2, 6),
  { s: CENITAL.sube, pieza: "cuna_s", izq: "pieza_i", der: "pieza_d", mueve: { puerta_s: 0 } },
  { haz: "Comprueba la pieza" },
  { ...ENTREGAR[0], s: 0.9 },
  { s: 0.4, ...SUELTA },
];
// Lo que tardan el útil, el contrapunto y la mordaza en llegar a su sitio al empezar el proceso, y en salir al acabar.
export const ENTRADA_S = 2;
const CERRAR_BOBINAS = [{ haz: "", s: 1.5, en: null, mueve: { bobinas: 1 }, pinza: "sobre_cuna" }];
// Las dos puertas se solapan al abrirse, así que solo una deja libre su hueco cada vez.
const CAMBIAR_ESTACION = [
  { s: 1.5, mueve: { bobinas: 0, puerta: 1 } },
  { s: 1.6, pinza: "sobre_asiento" },
  { s: 0.4, pinza: "asiento" },
  { s: 0.4, pieza: "sobre_asiento", pinza: "pieza" },
  { s: 1.6, pieza: "sobre_cuna" },
  { s: 1.6, pieza: "sobre_cuna_s", mueve: { puerta: 0, puerta_s: 1 } },
  { s: 1.6, pieza: "sobre_asiento_s" },
  { s: 0.4, pieza: "asiento_s" },
  { s: 0.4, pinza: "sobre_asiento_s" },
  { s: 1.6, pinza: "sobre_cuna_s" },
  { s: 1.5, mueve: { bobinas_s: 1, puerta_s: 0 } },
];
const ABRIR_BOBINAS = [{ s: 1.5, mueve: { bobinas_s: 0 } }];
const suma = (acciones: Accion[]) => acciones.reduce((t, x) => t + (x.s ?? 0), 0);
/** Segundos de la célula de inducción sin calentar. */
export const INDUCCION = { antes_s: suma(CERRAR_BOBINAS), entre_s: suma(CAMBIAR_ESTACION), despues_s: suma(ABRIR_BOBINAS) };
// Forja en la mesa del banco con el polipasto.
const BAJAR = [
  { haz: "Guía la forja al banco con el polipasto", s: 1.2, en: "banco", izq: "pieza_i", der: "botonera", mira: "pieza", util: null },
  { s: 5, pieza: "asiento", mueve: { gancho: 1 } },
  { haz: "Suelta las eslingas", s: 1, izq: "eslinga_i", der: "eslinga_d" },
  { s: 2, repite: { mm: [0, 0, 20], s: 1 } },
  { s: 1, ...SUELTA },
  { s: 2.5, der: "botonera", mueve: { gancho: 0 } },
  { s: 0.8, der: "reposo" },
];
const SUBIR = [
  { haz: "Baja el polipasto", s: 1, en: "banco", izq: "reposo", der: "botonera", mira: "pieza", util: null, inclina: 0 },
  { s: 2.5, mueve: { gancho: 1 } },
  { haz: "Pasa las eslingas", s: 1, izq: "eslinga_i", der: "eslinga_d" },
  { s: 2, repite: { mm: [0, 0, 20], s: 1 } },
  { haz: "Retira la pieza con el polipasto", s: 1, izq: "pieza_i", der: "botonera" },
  { s: 4, pieza: "colgada", mueve: { gancho: 0 } },
  { s: 0.6, ...SUELTA },
];

// La cesta sale y entra por los rodillos con los dos pulsadores de la mesa.
const SACAR_CESTA = [
  { haz: "Saca la cesta con la botonera", s: 1.2, en: "botonera", izq: "reposo", der: "cesta_sale", mira: "cesta", util: null, inclina: 0 },
  { s: 1, mueve: { puerta: 1 } },
  { s: 2.6, mueve: { cesta: 1 } },
  { s: 0.4, der: "reposo" },
];
const METER_CESTA = [
  { haz: "Mete la cesta con la botonera", s: 1.4, ...SUELTA, en: "botonera", mira: "cesta", inclina: 0 },
  { s: 0.5, der: "cesta_entra" },
  { s: 2.6, mueve: { cesta: 0 } },
  { s: 1, mueve: { puerta: 0 } },
];

const TAPAS = [0, 1, 2, 3];
const ABATIBLES = [1, 2, 3, 4, 5, 6, 7];

const PLANTILLAS: Record<string, Accion[]> = {
  tapa_carga: [
    ...ABRIR,
    ...soplar(2.5),
    ...cargar("la tapa"),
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
    ...CERRAR,
    ...MARCHA,
  ],
  tapa_relevo_JI1: relevoTapa("JI1", "Cierra el apriete de planeado", "Retira los aprietes de mandrinado"),
  tapa_relevo_JI2: relevoTapa("JI2", "Cierra el segundo apriete", "Retira el primer apriete"),
  tapa_descarga: [
    ...ABRIR,
    ...soplar(3),
    { haz: "Suelta la tapa", s: 1.5, izq: "apriete", der: "valvula", mira: "pieza" },
    { s: 1.5, mueve: { JI2: 0 } },
    ...descargar("la tapa"),
  ],

  culata_carga: [
    ...ABRIR,
    ...soplar(4),
    ...cargar("la culata"),
    ...apretar("Amarra la culata"),
    { s: 1, der: "reposo", mira: "pieza" },
    { haz: "Mira el asiento", inclina: 18 },
    ...CERRAR,
    ...MARCHA,
  ],
  culata_control: [...ABRIR, ...soplar(4, "Sopla la culata"), medir(EN_MAQUINA), ...CERRAR, ...MARCHA],
  culata_descarga: [
    ...ABRIR,
    ...soplar(4, "Sopla la culata"),
    ...apretar("Suelta la culata"),
    ...descargar("la culata"),
  ],
  culata_relevo: [
    ...ABRIR,
    ...soplar(3.5, "Sopla la culata"),
    { haz: "Acerca el marco con la pluma", s: 1.5, en: "marco", mira: "marco", pluma: "alto" },
    { s: 5, pluma: "puerta" },
    { haz: "Guía el marco a los pasadores", s: 1.5, izq: "marco_i", der: "marco_d" },
    { s: 5, pluma: "sobre" },
    { s: 5, pluma: "puesto" },
    ...[1, 2, 3, 4].flatMap((k) => [
      { haz: "Atornilla las cuatro esquinas", s: 1, en: k < 3 ? "marco_i" : "marco_d", izq: "reposo", der: `esquina_${k}`, mira: `esquina_${k}` },
      { s: 4, repite: { mm: [18, 0, 18], s: 0.8 } },
    ]),
    { haz: "Acopla la toma hidráulica", s: 1.5, en: "marco_d", der: "toma", mira: "toma" },
    { s: 3.5, repite: { mm: [0, 25, 0], s: 1.2 } },
    { haz: "Da presión y la confirma", s: 5, der: "valvula", mira: "pieza" },
    ...ABATIBLES.flatMap((k) => [
      { haz: "Abate las sujeciones bajas", s: 1, en: k < 5 ? "marco_i" : "marco_d", der: `abatible_${k}`, mira: `abatible_${k}`, mueve: k === 5 ? { marco: 1 } : {} },
      { s: 24 / ABATIBLES.length - 1, repite: { mm: [0, 0, 20], s: 0.8 } },
    ]),
    { haz: "Retira la pluma", s: 1, en: "marco", ...SUELTA, mira: "marco", pluma: "sobre" },
    { s: 3.4, pluma: "peana" },
    { haz: "Comprueba el apriete", inclina: 18 },
    ...CERRAR,
    ...MARCHA,
  ],
  // El marco sale con la pluma antes de tomar la culata.
  culata_descarga_marco: [
    ...ABRIR,
    ...soplar(3, "Sopla la culata"),
    { haz: "Acerca la pluma al marco", s: 3, en: "marco", mira: "marco", pluma: "sobre" },
    { haz: "Engancha y suelta el marco", s: 1.2, izq: "marco_i", der: "marco_d", pluma: "puesto" },
    { s: 0.6, mueve: { marco: 0 } },
    { s: 1.5, pluma: "sobre" },
    { haz: "Retira el marco con la pluma", s: 2.5, pluma: "puerta" },
    { s: 0.8, ...SUELTA },
    { s: 3, pluma: "alto", en: "boca" },
    ...descargar("la culata").map((x) => (x.en === "salida" ? { ...x, pluma: "peana" } : x)),
  ],

  banco_traer: [...TRAER, { haz: "Coloca la pieza", izq: "borde_1", der: "borde_4", inclina: 14 }],
  banco_control: [medir(EN_BANCO)],
  banco_control_y_retirar: [medir(EN_BANCO), ...RETIRAR],
  banco_mirar: [MIRAR],
  banco_mirar_y_retirar: [MIRAR, ...RETIRAR],
  banco_rebabar: [REBABAR],
  banco_bocas: [limar("boca", 7, 2.5, [0, 0, 14], "Avellana la boca")],
  banco_cambiar_util: CAMBIAR_UTIL,
  banco_soplar: [...soplar(8, "Limpia la pieza")],
  banco_proteger: [
    { haz: "Marca la pieza", s: 1.2, en: "banco", izq: "sujeta", der: "medida_2", util: null, mira: "medida_2", inclina: 14 },
    { s: 6, repite: { mm: [40, 0, 0], s: 1.4 } },
    { haz: "Protege la pieza", ciclo: [{ s: 1, izq: "borde_1", der: "borde_4", mira: "pieza" }, { s: 2, repite: { mm: [0, 60, 0], s: 1.5 } }] },
    ...RETIRAR,
  ],

  forja_recepcion: [
    ...BAJAR,
    {
      ciclo: [
        ...[1, 2, 3].flatMap((k) => [
          { haz: "Busca grietas con la sonda", s: 1.2, en: "banco", izq: "sujeta", der: `medida_${k}`, util: "Sonda", mira: `medida_${k}`, inclina: 12 },
          { s: 5, repite: { mm: [70, 0, 0], s: 2.4 } },
        ]),
        ...EN_BANCO.pasos,
      ],
    },
    ...SUBIR,
  ],
  centradora_carga: [
    { haz: "Supervisa la carga", en: "panel", mira: "centro", pieza: "asiento", mueve: { centrada: 1 } },
    ...MARCHA,
  ],
  centradora_descarga: [
    { haz: "Comprueba el centrado", en: "panel", mira: "pantalla", s: 2 },
    { haz: "Supervisa la descarga", mira: "centro", pieza: "colgada", mueve: { centrada: 0 } },
  ],
  ciguenal_brida: [...BAJAR, MIRAR],
  ciguenal_control: [medir(EN_BANCO)],
  ciguenal_retirar: SUBIR,

  portico_carga: [
    ...GUIAR,
    { haz: "Comprueba el tope", pinza: "colgada" },
    { haz: "Se retira al panel", s: 1.5, ...SUELTA, en: "panel", mira: "pantalla" },
    { haz: "Valida el ciclo", s: 0.8, der: "marcha" },
    { s: 0.7, der: "reposo" },
  ],
  portico_entra: entrar(0.4, 1.6),
  portico_descarga: extraer(0.4, 1.55),
  // Con garras que se abren y cabezales que retroceden para dejar pasar la pieza.
  portico_entra_amarre: entrar(0.4, 1.6, 0.8),
  portico_descarga_amarre: extraer(0.4, 1.55, 0.8),
  // La equilibradora se carga por arriba, con el capó abierto.
  portico_entra_cenital: ENTRAR_CENITAL,
  portico_descarga_cenital: EXTRAER_CENITAL,
  // El contrapunto entra y sale mientras la torreta se acerca y se retira.
  torno_proceso: [{ haz: "", s: ENTRADA_S, en: null, mueve: { contrapunto: 1 } }, {}, { s: ENTRADA_S, mueve: { contrapunto: 0 } }],
  // La mordaza no aprieta mientras los rodillos dejan girar la pieza.
  equilibrado: [{ haz: "", s: ENTRADA_S, en: null, mueve: { suelta: 1 } }, {}, { s: ENTRADA_S, mueve: { suelta: 0 } }],
  // Las muñequillas se templan en la primera estación y los apoyos, en la segunda. El pórtico cambia la pieza de una a otra.
  induccion: [...CERRAR_BOBINAS, {}, ...CAMBIAR_ESTACION, {}, ...ABRIR_BOBINAS],

  // La cuna del lote espera en la propia mesa de la lavadora.
  ciguenal_rebabar: [
    { haz: "Entra al lado de carga", s: 0, en: "fuera", ...SUELTA },
    { s: 1.9, en: "cuna" },
    { ...GUIAR[0], haz: "Guía la pieza hasta la cuna" },
    { s: 1.9, pieza: "asiento", pinza: "pieza" },
    { s: 1, ...SUELTA, pinza: "colgada" },
    REBABAR,
    ...soplar(5, "Limpia la pieza"),
    { haz: "Va al panel", s: 1.6, en: "paso", izq: "reposo", mira: "pantalla", inclina: 0 },
    { s: 1.4, en: "panel" },
    { haz: "Da marcha", s: 0.8, der: "marcha" },
    { s: 0.7, der: "reposo" },
    { haz: "Sale del puesto", s: 1.2, en: "paso", mira: null },
    { s: 2.6, en: "fuera" },
  ],
  ciguenal_lavar: [
    { s: 5, en: null, mueve: { rodillos: 1 } },
    { s: 1.5, mueve: { eleva: 1, puerta: 1 } },
    { s: 3, mueve: { entra: 1 } },
    { s: 1.5, mueve: { puerta: 0 } },
    {},
    { s: 1.5, mueve: { puerta: 1 } },
    { s: 3, mueve: { entra: 0 } },
    { s: 1.5, mueve: { eleva: 0, puerta: 0 } },
    { s: 5, mueve: { rodillos: 0 } },
    { s: 0.8, pinza: "asiento" },
    { s: 1.2, pieza: "colgada", pinza: "pieza" },
  ],

  lavadora_carga: [
    ...SACAR_CESTA,
    { haz: "Toma la culata", s: 1.7, en: "soporte", ...PIEZA },
    { haz: "Lleva la culata a la cesta", s: 1, pieza: "brazos" },
    { s: 1.6, en: "cesta" },
    { haz: "Deja la culata en la cuna", s: 1.7, izq: "canto_i", der: "canto_d", pieza: "sobre" },
    { s: 1.1, pieza: "asiento" },
    { haz: "Comprueba la cuna" },
    ...METER_CESTA,
    { haz: "Va al panel", s: 1.4, ...SUELTA, en: "panel", mira: "pantalla" },
    { haz: "Da marcha", s: 0.6, der: "marcha" },
    { s: 0.5, der: "reposo" },
  ],
  lavadora_descarga: [
    ...SACAR_CESTA,
    { haz: "Comprueba la limpieza", s: 1.4, en: "cesta", izq: "canto_i", der: "canto_d", mira: "pieza" },
    { inclina: 20 },
    { haz: "Toma la culata", s: 1.2, pieza: "sobre", inclina: 0 },
    { s: 1.7, izq: "pieza_i", der: "pieza_d", pieza: "brazos" },
    { haz: "Lleva la culata a la mesa", s: 2, en: "salida" },
    { s: 1.3, pieza: "salida" },
    { s: 0.7, ...SUELTA },
    ...METER_CESTA,
    { s: 0.4, der: "reposo" },
  ],
  tapas_carga: [
    { haz: "Saca la cesta", s: 1, en: "cesta", ...SUELTA, mira: "cesta", mueve: { puerta: 1 } },
    { s: 1.8, mueve: { cesta: 1 } },
    ...TAPAS.flatMap((cual) => [
      { haz: `Toma la tapa ${cual + 1} de 4`, s: 1.6, cual, en: "soporte", ...PIEZA },
      { s: 0.9, pieza: "brazos" },
      { haz: `Deja la tapa ${cual + 1} de 4 en la cesta`, s: 1.5, en: "cesta" },
      { s: 1.1, pieza: "sobre" },
      { s: 0.8, pieza: "asiento" },
    ]),
    { haz: "Mete la cesta", s: 1.2, ...SUELTA, mira: "cesta" },
    { s: 1.8, mueve: { cesta: 0 } },
    { haz: "Va al panel", s: 0.9, en: "paso", mira: "pantalla", mueve: { puerta: 0 } },
    { s: 1.4, en: "panel" },
    { haz: "Da marcha", s: 0.8, der: "marcha" },
    { der: "reposo" },
  ],
  tapas_descarga: [
    { haz: "Saca la cesta", s: 1, en: "cesta", ...SUELTA, mira: "cesta", mueve: { puerta: 1 } },
    { s: 1.8, mueve: { cesta: 1 } },
    ...TAPAS.toReversed().flatMap((cual) => [
      { haz: `Toma la tapa ${cual + 1} de 4`, s: 1.5, cual, en: "cesta", ...PIEZA },
      { s: 0.8, pieza: "sobre" },
      { s: 0.9, pieza: "brazos" },
      { haz: `Deja la tapa ${cual + 1} de 4 en el soporte`, s: 1.5, en: "soporte" },
      { s: 1.2, pieza: "entrada" },
    ]),
    { haz: "Mete la cesta", s: 1.4, ...SUELTA, en: "cesta", mira: "cesta" },
    { s: 1.8, mueve: { cesta: 0 } },
    { s: 1, mueve: { puerta: 0 } },
    {},
  ],

  // La carretilla deja la cesta antes de esta tarea y la retira después de la descarga. Entre las dos, el carro queda fuera.
  horno_carga: [
    { haz: "Espera a que se aparte la carretilla", s: 0, en: "aparte", ...SUELTA, mira: "pieza", mueve: { puerta: 1, carro: 1 } },
    { s: 8 },
    { haz: "Comprueba el asiento de la cesta", s: 3, en: "junto" },
    { inclina: 20 },
    { haz: "Mete el carro", s: 4, en: "carro_1", izq: "carro_i", der: "carro_d", mira: "carro", inclina: 0 },
    { s: 8, en: "carro_0", mueve: { carro: 0 } },
    { s: 0.8, ...SUELTA },
    { haz: "Cierra el horno", s: 3, en: "vuelta", ...SUELTA, mira: "puerta_horno" },
    { s: 2, en: "puerta_3", der: "puerta_horno" },
    { s: 2.5, en: "puerta_2", mueve: { puerta: 0.67 } },
    { s: 2.5, en: "puerta_1", mueve: { puerta: 0.34 } },
    { s: 2.5, en: "puerta_0", mueve: { puerta: 0 } },
    { haz: "Programa el ciclo", s: 4, en: "panel", der: "marcha", mira: "pantalla" },
    { s: 12, repite: { mm: [20, 0, 12], s: 0.9 } },
    { s: 1, der: "reposo" },
  ],
  horno_descarga: [
    { haz: "Comprueba el fin de ciclo", s: 4, en: "panel", mira: "pantalla" },
    { haz: "Abre el horno", s: 3, en: "puerta_0", der: "puerta_horno", mira: "puerta_horno" },
    { s: 2.5, en: "puerta_1", mueve: { puerta: 0.34 } },
    { s: 2.5, en: "puerta_2", mueve: { puerta: 0.67 } },
    { s: 2.5, en: "puerta_3", mueve: { puerta: 1 } },
    { s: 0.6, ...SUELTA },
    { haz: "Saca el carro", s: 2, en: "vuelta", ...SUELTA, mira: "carro" },
    { s: 2.2, en: "carro_0" },
    { s: 1, izq: "carro_i", der: "carro_d" },
    { s: 7, en: "carro_1", mueve: { carro: 1 } },
    { haz: "Espera apartado a la carretilla", s: 4, en: "aparte", ...SUELTA, mira: "carro" },
    {},
  ],
};
// Sitios de la pieza que la llevan en las manos. Sin nadie en el puesto vuelve a su último apoyo.
const EN_MANOS = new Set(["brazos", "umbral", "sobre"]);

const reposo = (llega: string | null) => ({
  ...SUELTA,
  en: null,
  mira: null,
  piezas: TAPAS.map(() => llega),
  apoyos: TAPAS.map(() => llega),
  cual: 0,
  pinza: "colgada",
  pluma: "peana",
  inclina: 0,
  ladea: 0,
  util: null,
  mandos: { acceso: 1 },
});
function siguiente(estado: Postura, { haz = estado.haz, mueve, pieza, repite = null, ...cambios }: Accion) {
  const nuevo = { ...estado, ...cambios, haz, repite, mandos: { ...estado.mandos, ...mueve } };
  if (pieza !== undefined) {
    nuevo.piezas = estado.piezas.with(nuevo.cual, pieza);
    if (!EN_MANOS.has(pieza)) nuevo.apoyos = estado.apoyos.with(nuevo.cual, pieza);
  }
  return nuevo;
}

// Acciones de la fase con su duración. El tiempo que sobra lo llenan por igual las acciones sin `s`.
function repartir(acciones: Accion[], total: Segundos): { x: Accion; dura: Segundos; espera?: boolean }[] {
  const fijo = suma(acciones),
    resto = Math.max(0, total - fijo) / (acciones.filter((x) => x.s === undefined).length || 1),
    escala = Math.min(1, total / fijo);
  return acciones.flatMap(({ s, ciclo, ...x }) => {
    if (s !== undefined) return [{ x, dura: s * escala }];
    if (!ciclo) return [{ x, dura: resto, espera: true }];
    const n = resto && Math.max(1, Math.round(resto / suma(ciclo)));
    return Array.from({ length: n }, () => ciclo)
      .flat()
      .map(({ s: suyos, ...y }) => ({ x: { ...x, ...y }, dura: (suyos! * resto) / (n * suma(ciclo)) }));
  });
}

const guardadas = new WeakMap<FichaTareas, Map<string, Gesto[]>>();
// Pasos de la fase `n` con su estado de partida y de llegada.
function secuencia(ficha: FichaTareas, op: string, fases: Paso[], n: number, total: Segundos): Gesto[] {
  if (!guardadas.has(ficha)) guardadas.set(ficha, new Map());
  const mapa = guardadas.get(ficha)!,
    k = [op, n, total].join();
  if (mapa.has(k)) return mapa.get(k)!;
  const acciones = PLANTILLAS[ficha.tareas[op][fases[n - 1].nombre]];
  const cargada = ficha.tareas[op][fases[0].nombre];
  let estado: Postura =
    n > 1
      ? secuencia(ficha, op, fases, n - 1, fases[n - 2].s).at(-1)!.b
      : reposo(cargada ? (ficha.puesto.llega ?? null) : "asiento");
  const pasos = [];
  if (acciones) {
    // Tras una fase automática, la persona llega directamente al sitio de su primera acción.
    estado = { ...estado, en: estado.en ?? acciones[0].en ?? null };
    let inicio = 0;
    for (const { x, dura, espera } of repartir(acciones, total)) {
      const b = siguiente(estado, x);
      pasos.push({ a: estado, b, inicio, dura, espera });
      inicio += dura;
      estado = b;
    }
  } else {
    const e = { ...estado, en: null, haz: "", mandos: { ...estado.mandos, acceso: 0 } };
    pasos.push({ a: e, b: e, inicio: 0, dura: total });
  }
  mapa.set(k, pasos);
  return pasos;
}

const PREPARA = { ...siguiente(reposo(null), { haz: "Prepara la máquina", en: "panel", der: "marcha", mira: "pantalla" }), mandos: {} };
const GESTOS_INTERVENCION: Record<Intervencion, string> = {
  recarga: "Recarga herramientas",
  sustitucion: "Sustituye herramienta",
  verificacion: "Verifica la primera pieza",
};
/** Gesto de la preparación entre dos ciclos, que no es una fase de la ruta. El operario acude al panel y se queda. */
export const preparacion = (
  hecho: Segundos,
  intervencion?: Intervencion | null,
  conAjuste?: boolean | null,
) => {
  const texto = intervencion
    ? GESTOS_INTERVENCION[intervencion] + (conAjuste ? " y ajusta" : "")
    : PREPARA.haz;
  const postura = texto === PREPARA.haz ? PREPARA : { ...PREPARA, haz: texto };
  return { a: postura, b: postura, u: suave(acotar(hecho / 1.5)), empieza: true };
};

/**
 * Lo que hace el puesto en un instante de la fase `n`. Devuelve el estado de partida `a`, el de llegada `b` y la
 * parte hecha `u` entre los dos. Todo lo que se toca se mueve con la misma `u`, así que la mano no se separa.
 */
export function gesto(ficha: FichaTareas, op: string, fases: Paso[], n: number, hecho: Segundos, total: Segundos) {
  const pasos = secuencia(ficha, op, fases, n, total);
  const { a, b, inicio, dura, espera } = pasos.findLast((p) => p.inicio <= hecho && p.dura) ?? pasos.at(-1)!;
  const pasado = Math.min(dura, hecho - inicio);
  const u = dura ? pasado / dura : 1;
  const { mm, s } = b.repite ?? {};
  const onda = mm && Math.sin(2 * Math.PI * u * Math.max(1, Math.round(dura / s!)));
  // La acción que llena la fase se coloca pronto y luego espera.
  return {
    a,
    b,
    u: suave(espera ? acotar(pasado / 0.8) : u),
    vaiven: mm?.map((v) => v * onda!),
    empieza: inicio === 0,
  };
}
