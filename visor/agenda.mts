import type { Ensayo, Especialidad, Familia, Metros, Milimetros, Modelo, Segundos } from "./datos.mjs";
import type { Red, Tramo, XY } from "./andar.mjs";
import type { Fichas } from "./maquinas.mjs";
import type { Ropa } from "./personajes.mjs";
import type { Lugar, Zona } from "./recintos.mjs";
import type { Turno } from "./turno.mjs";
import type { trafico } from "./vehiculos.mjs";
interface Instalada { modelo: string; x_m: Metros; y_m: Metros; giro_grados: number }
/** Sitio de la planta en mm: el de una sala, con su nudo, o el de una máquina, con su nodo de la red. */
interface Punto { clave: string; sitio: XY; llega: XY; zona?: Zona; nudo?: string; red?: number; lugar?: Lugar; lado?: number }
interface Cosa { acto: string; texto: string; e?: Ensayo; con?: Carro; lleva?: Familia; previa?: Familia; viaje?: Viaje }
/** `sale` es el sitio en el que acaba, si no es el mismo. */
interface Obligacion extends Cosa { inicio_s: Segundos; fin_s: Segundos; en: Punto; sale?: Punto }
export type Carro = "Carro de muestras" | "Carro de mantenimiento 1" | "Carro de mantenimiento 2";
/** Un rato de una persona: quieta en `en`, andando hacia él por `tramo` o volviéndose de una pose [x, y, giro] a otra. */
export interface Rato extends Cosa { desde_s: Segundos; hasta_s: Segundos; en: Punto; tramo?: Tramo; gira?: [XY, XY] }
/** Viaje de la transpaleta a por un contenedor de viruta. */
export interface Viaje { flujo: string; plaza: number; inicio_s: Segundos; fin_s: Segundos; cambio_s: Segundos; deja_s: Segundos; patas: Pata[] }
/**
 * Pata del viaje: de una pose [x, y, giro] a otra o por un camino, con el timón delante. `anda` es lo que recorre quien
 * tira, con sus esperas en `partes`. La transpaleta lo sigue por `camino`, que empieza en ella.
 */
export interface Pata {
  desde_s: Segundos; hasta_s: Segundos; de: XY; a: XY; carga?: "toma" | "deja" | "cambia";
  ruta?: { camino: Tramo; anda: Tramo; partes: Tramo[] };
  /** Quien la lleva se vuelve del giro primero al segundo sin moverla. */
  vuelve?: number[];
}
// Qué hace en cada instante el personal de los tres recintos de apoyo. Solo depende del instante y de los eventos del turno.
// El motor da los ensayos, las recogidas de muestras, las averías con su especialidad y los bloques preventivos. El resto es ilustrativo.
import { ANDAR_MM_S, andando, cortesia, de_pie, distancia, enCamino, enPuestoMm, esquinas, tramo } from "./andar.mjs";
import { apoyos, delCuerpo, pasoCorto, pisar } from "./personas.mjs";
import { suave } from "./gestos.mjs";
import { puesto } from "./nombres.mjs";
import { APARCADA_MM, PLAZAS_MM, TIMON_MM, recintos } from "./recintos.mjs";
import { clave, cuantos } from "./turno.mjs";

const PRISA_MM_S = 1700, // con retraso, sin correr
  CARRO_M = 0.9, // lo que se aparta de los vehículos quien lleva un carro
  MINIMO_S = 25, // una tarea de relleno más corta no compensa el paseo
  TRASLADO_S = 9; // lo menos que se dibuja pasando una muestra de un sitio a otro
const GIRA_GRADOS_S = 120, GIRA_MINIMO = 50;
export const CARRO_MM = 800;
const vuelta = (de: number, a: number) => ((((a - de) % 360) + 540) % 360) - 180;
const rumbo = (a: XY, b: XY) => (Math.atan2(a[0] - b[0], b[1] - a[1]) * 180) / Math.PI;

type Parte = [lugar: string, acto: string, texto: string, parte: number, acaba?: string];
type Tarea = [lugar: string, acto: string, texto: string, dura_s: Segundos];
/** Personal de cada turno en las salas, con la dotación del anejo de personal, y sus tareas entre avisos. */
export const PLANTILLA: { nombre: string; ropa: Ropa; zona: Zona; rutina: Tarea[] }[] = [
  { nombre: "Técnico de laboratorio", ropa: "laboratorio", zona: "SUP-03", rutina: [
    ["estante", "coge", "Ordena las muestras por estado", 80], ["mando_cmm", "teclea", "Revisa el informe de medida", 150], ["atemperado", "coge", "Comprueba las muestras que se atemperan", 70], ["membranas", "microscopio", "Repasa una membrana en el analizador", 120], ["balanza", "manipula", "Comprueba la balanza con su pesa patrón", 80],
  ] },
  { nombre: "Verificador de calidad", ropa: "control", zona: "SUP-03", rutina: [
    ["registro", "teclea", "Registra los resultados y libera las muestras", 210], ["mostrador", "escribe", "Atiende la recepción de muestras", 120], ["trazado", "mide", "Compara una cota con el medidor de alturas", 150], ["patrones", "coge", "Controla la fecha de calibración de los patrones", 90],
  ] },
  { nombre: "Técnico de utillaje", ropa: "mantenimiento", zona: "SUP-04", rutina: [
    ["cajones", "coge", "Escoge plaquitas y portaherramientas", 70], ["montaje", "monta", "Monta la herramienta en su cono", 170], ["medida", "manipula", "Mide la herramienta en la preajustadora", 150], ["datos", "teclea", "Graba las correcciones de la herramienta", 80], ["expedicion", "manipula", "Prepara el carro de herramientas", 90],
    ["portas", "coge", "Guarda los conos en su estante", 60], ["utillaje", "mide", "Verifica un utillaje sobre el mármol", 160], ["estante_util", "coge", "Guarda el utillaje verificado", 60], ["calibres", "coge", "Repasa los calibres", 70], ["mostrador", "teclea", "Registra la entrega de utillajes", 90],
  ] },
  { nombre: "Coordinador de mantenimiento", ropa: "mantenimiento", zona: "SUP-04", rutina: [
    ["coordinacion", "teclea", "Programa las órdenes de trabajo", 300], ["plan", "senala", "Actualiza el plan de mantenimiento", 110], ["pedido", "teclea", "Pide repuestos", 120],
  ] },
  { nombre: "Mecánico", ropa: "mantenimiento", zona: "SUP-04", rutina: [
    ["banco_1", "monta", "Rehace un cilindro en el banco", 240], ["prensa", "prensa", "Extrae un rodamiento en la prensa", 130], ["gavetas", "coge", "Busca un repuesto", 60],
  ] },
  { nombre: "Eléctrico", ropa: "mantenimiento", zona: "SUP-04", rutina: [
    ["electrico", "manipula", "Prueba una tarjeta en el banco eléctrico", 260], ["bloqueo", "consigna", "Repone candados de bloqueo", 50], ["cuadro", "tableta", "Revisa los cuadros eléctricos", 150], ["compresor", "tableta", "Anota las lecturas de los compresores", 120],
  ] },
  { nombre: "Polivalente 1", ropa: "mantenimiento", zona: "SUP-04", rutina: [
    ["banco_2", "monta", "Repara un amarre en el banco", 220], ["taladro", "taladra", "Taladra una pletina", 110], ["esmeril", "esmerila", "Desbarba la pletina", 80],
  ] },
  { nombre: "Polivalente 2", ropa: "mantenimiento", zona: "SUP-05-06", rutina: [0, 1, 2].flatMap((i): Tarea[] => [
    [`muestra_${i}`, "muestra", i < 2 ? "Mide la concentración de la taladrina" : "Toma una muestra del aceite", 130], [`bombas_${i}`, "bomba", "Revisa las bombas del circuito", 100], [`lodo_${i}`, "lodo", "Vacía el carro de lodos de la centrífuga", 90],
  ]) },
  { nombre: "Conductor de residuos", ropa: "logistica", zona: "SUP-05-06", rutina: [
    ["pesada", "escribe", "Etiqueta y registra los contenedores", 180], ["pesada", "tableta", "Consulta los avisos de viruta", 120],
  ] },
];
const NOMBRE: Record<Familia, string> = { CUL: "la culata", TAP: "la tapa", CIG: "el cigüeñal" };
// Reparto ilustrativo de cada ensayo entre sus puestos. El motor solo da lo que atiende el técnico en total.
const EXTRACCION = { Al: [300, 180], Fe: [420, 180] };

/** Lado de la máquina de medir por el que se carga cada familia. */
export const ladoCMM = (f: Familia) => (f === "CIG" ? "detras" : "delante");
/** Lo que atiende el técnico en un ensayo, por orden: lugar, gesto, texto, parte del tiempo y, si cambia, lugar en el que acaba. `previa` es la pieza que ocupa la máquina de medir. */
function partes(e: Ensayo, previa?: Familia): Parte[] {
  const pieza = NOMBRE[e.familia];
  const cmm = (f: Familia) => "cmm_" + ladoCMM(f), carro = (f: Familia) => "carro_" + ladoCMM(f);
  if (e.equipo === "CMM")
    return [
      ...(previa ? [[cmm(previa), "descarga_cmm", `Retira ${NOMBRE[previa]} de la máquina de medir`, 0.25, carro(previa)] as Parte] : []),
      [carro(e.familia), "carga_cmm", `Coloca ${pieza} en la máquina de medir`, 0.3, cmm(e.familia)], ["mando_cmm", "palanca_cmm", `Mide ${pieza} por coordenadas`, previa ? 0.45 : 0.7],
    ];
  if (e.equipo === "rugosimetro") return [["bandeja", "rugosidad", `Mide la rugosidad de ${pieza}`, 1]];
  if (e.equipo === "metalografia_y_dureza")
    return [["corte", "manipula", "Corta la probeta", 0.2], ["embutido", "manipula", "Embute la probeta", 0.2], ["pulido", "pule", "Pule la probeta", 0.25], ["microscopio", "microscopio", "Observa la metalografía", 0.2], ["dureza", "manipula", "Mide la dureza", 0.15]];
  const metal = e.equipo!.endsWith("Al") ? "Al" : "Fe",
    [enjuague, filtrado] = EXTRACCION[metal].map((s) => s / (e.libre_s - e.inicio_s)),
    resto = (1 - enjuague - filtrado) / 2;
  return [["extraccion_" + metal, "enjuaga", `Enjuaga ${pieza} en la cabina`, enjuague], ["extraccion_" + metal, "filtra", "Filtra el líquido por la membrana", filtrado], ["estufa", "estufa", "Seca la membrana en la estufa", resto], ["balanza", "manipula", "Pesa la membrana", resto]];
}

/** Agenda de cada persona de las salas. `instaladas` da la máquina de cada unidad y `red`, los caminos de `a_pie.json`. */
export function agendas(modelo: Modelo, fichas: Fichas, instaladas: Instalada[], red: Red, turno: Turno, vehiculos: ReturnType<typeof trafico>) {
  const { unidades, ruta, plano } = modelo;
  const { inicio_s, fin_s } = turno.config;
  const cediendo = cortesia(turno, vehiculos);
  const zonas = Object.fromEntries(plano.elementos.filter((e) => e.id in recintos).map((e) => [e.id, [e.x_m * 1000, e.y_m * 1000]])) as Record<Zona, XY>;
  const enZona = (zona: Zona, [x, y, ...giro]: number[]) => [zonas[zona][0] + x, zonas[zona][1] + y, ...giro];
  const pasillos = Object.fromEntries((Object.keys(recintos) as Zona[]).map((z) => [z, caminos(recintos[z].nudos, recintos[z].tramos)]));

  function lugar(zona: Zona, nombre: string): Punto {
    const l = recintos[zona].lugares[nombre],
      sitio = enZona(zona, l.sitio);
    // A una silla se llega por su izquierda.
    return { clave: zona + "/" + nombre, zona, nudo: l.nudo, lugar: l, sitio, llega: l.alto ? [...delCuerpo(sitio, [560, -60, 0]).slice(0, 2), sitio[2]] : sitio };
  }
  const buscar = (nombre: string, zona: Zona) =>
    lugar(nombre in recintos[zona].lugares ? zona : (Object.keys(recintos) as Zona[]).find((z) => nombre in recintos[z].lugares)!, nombre);
  function enMaquina(j: number): Punto {
    const { operario_mm, puesto } = fichas[instaladas[j].modelo];
    // Con pórtico, quien repara se coloca ante el mando para no meterse bajo la garra ni en la cuna.
    const enPanel = Boolean(puesto?.portico && puesto.sitios?.panel);
    const local = enPanel ? puesto!.sitios.panel : [...operario_mm.slice(0, 2), 0];
    const sitio = enPuestoMm(instaladas[j], local);
    return { clave: "unidad " + j, red: red.maquinas.indexOf(unidades[j].maquina), sitio, llega: sitio, lado: enPanel && local[0] > operario_mm[0] ? -1 : 1 };
  }
  /** Esquinas entre dos sitios. Por dentro se va de nudo en nudo y por la nave, por la red de caminos a pie. */
  function camino(a: Punto, b: Punto) {
    if (a.clave === b.clave) return [a.llega, b.llega];
    const dentro = (p: Punto, hasta: string) => pasillos[p.zona!](p.nudo!, hasta).map((n) => enZona(p.zona!, recintos[p.zona!].nudos[n]));
    const cerca = a.zona && a.zona === b.zona && a.nudo === b.nudo && distancia(a.llega, b.llega) < 4000;
    const medio = cerca ? []
      : a.zona && a.zona === b.zona ? dentro(a, b.nudo!)
        : [...(a.zona ? dentro(a, "puerta") : []), ...esquinas(red, a.zona ? red.puertas[a.zona] : a.red!, b.zona ? red.puertas[b.zona] : b.red!), ...(b.zona ? dentro(b, "puerta").reverse() : [])];
    const puntos = [a.llega, ...medio.map((p) => p.slice(0, 2))];
    const limpio = [...puntos.filter((p, i) => !i || (distancia(p, puntos[i - 1]) > 1 && distancia(p, b.llega) > 1)), b.llega];
    // Un nudo que obliga a volver sobre los pasos se ataja.
    for (let i = 1; i < limpio.length - 1; i++)
      if (Math.abs(vuelta(rumbo(limpio[i - 1], limpio[i]), rumbo(limpio[i], limpio[i + 1]))) > 100) limpio.splice(i--, 1);
    return limpio;
  }
  const largo = (a: Punto, b: Punto) => tramo(0, 0, camino(a, b)).largo;
  /** Quien sale o llega de lado se vuelve en el sitio. Da el camino y lo que se gira antes y después. */
  function ida(a: Punto, b: Punto) {
    const puntos = camino(a, b),
      n = puntos.length - 1,
      x = tramo(0, 0, puntos);
    const giros = [[puntos[0][2], rumbo(puntos[0], puntos[1])], [rumbo(puntos[n - 1], puntos[n]), puntos[n][2]]].map(([de, hasta]) => vuelta(de, hasta));
    const [antes_s, luego_s] = giros.map((g) => (x.largo > 1 && Math.abs(g) > GIRA_MINIMO ? Math.abs(g) / GIRA_GRADOS_S : 0));
    if (antes_s) puntos[0] = puntos[0].with(2, puntos[0][2] + giros[0]);
    if (luego_s) puntos[n] = puntos[n].with(2, puntos[n][2] - giros[1]);
    return { puntos, largo: x.largo, antes_s, luego_s, dura_s: x.largo / ANDAR_MM_S + antes_s + luego_s };
  }
  const tarda = (a: Punto, b: Punto) => ida(a, b).dura_s;

  /** Encadena las obligaciones y llena los huecos con la rutina, sin llegar tarde a la siguiente. */
  function agenda(obligaciones: Obligacion[], rutina: (Cosa & { en: Punto; dura_s: Segundos })[]) {
    const ratos: Rato[] = [];
    let t = inicio_s,
      aqui = rutina[0].en,
      k = 0;
    const quieto = (hasta_s: Segundos, en: Punto, { acto, texto, e, viaje, previa }: Cosa) => {
      ratos.push({ desde_s: t, hasta_s, en, acto, texto, e, viaje, previa });
      [t, aqui] = [hasta_s, en];
    };
    function ir(en: Punto, llega_s: Segundos, { texto, con, lleva }: Cosa) {
      const { puntos, largo: mm, antes_s, luego_s } = ida(aqui, en);
      if (mm < 1) return;
      const cosa = { texto, con, lleva };
      const gira = (dura_s: Segundos, de: XY, a: XY) => {
        if (dura_s) ratos.push({ ...cosa, desde_s: t, hasta_s: (t += dura_s), en, acto: "gira", gira: [de, a] });
      };
      gira(antes_s, aqui.llega, puntos[0]);
      const v = Math.min(PRISA_MM_S, Math.max(ANDAR_MM_S, mm / Math.max(1e-3, llega_s - luego_s - t)));
      const x = tramo(t, t + mm / v, puntos);
      // Dentro de una sala no entran vehículos.
      for (const y of aqui.zona && aqui.zona === en.zona ? [x] : cediendo(x, con ? CARRO_M : undefined)) {
        if (y.desde_s > t) ratos.push({ ...cosa, desde_s: t, hasta_s: y.desde_s, en, acto: "gira", texto: "Deja pasar a un vehículo", gira: [y.puntos[0], y.puntos[0]] });
        ratos.push({ ...cosa, desde_s: y.desde_s, hasta_s: (t = y.hasta_s), en, tramo: y, acto: "anda" });
      }
      gira(luego_s, puntos.at(-1)!, en.llega);
      aqui = en;
    }
    function llenar(hasta: Segundos, luego?: Punto) {
      const regreso_s = (de: Punto) => (luego ? tarda(de, luego) : 0);
      for (;;) {
        // La primera tarea que cabe, por orden de rutina.
        const cabe = rutina.findIndex((_, i) => {
          const { en } = rutina[(k + i) % rutina.length];
          return t + tarda(aqui, en) + MINIMO_S + regreso_s(en) <= hasta;
        });
        if (cabe < 0) break;
        const r = rutina[(k + cabe) % rutina.length];
        k += cabe + 1;
        ir(r.en, Infinity, r);
        const limite = hasta - regreso_s(r.en);
        quieto(limite - t - r.dura_s < MINIMO_S ? limite : t + r.dura_s, r.en, r);
      }
      const sale_s = Math.max(t, hasta - regreso_s(aqui));
      if (sale_s <= t) return;
      if (aqui.lugar && ratos.at(-1) && !ratos.at(-1)!.e && !ratos.at(-1)!.viaje) {
        ratos.at(-1)!.hasta_s = sale_s;
        t = sale_s;
      } else quieto(sale_s, aqui, { acto: "tableta", texto: "Anota el resultado" });
    }
    for (const o of obligaciones) {
      if (o.fin_s <= t || o.inicio_s >= fin_s) continue;
      llenar(o.inicio_s, o.en);
      ir(o.en, o.inicio_s, o);
      // Quien llega con retraso conserva un rato para la tarea.
      quieto(Math.max(o.fin_s, t + Math.min(TRASLADO_S, o.fin_s - o.inicio_s)), o.en, o);
      aqui = o.sale ?? o.en;
    }
    if (t < fin_s) llenar(fin_s);
    return ratos;
  }

  function delTecnico() {
    const lista: Obligacion[] = [];
    // Las muestras se recogen en la última máquina de la familia.
    const ultima = Object.fromEntries((["CUL", "TAP", "CIG"] as Familia[]).map((f) => {
      const suyas = Object.values(ruta).filter((r) => r.familia === f).map((r) => r.recurso);
      const cerca = unidades.flatMap((u, j) => (u.recurso === suyas.at(-1) ? [enMaquina(j)] : []));
      return [f, cerca.sort((a, b) => largo(lugar("SUP-03", "carro"), a) - largo(lugar("SUP-03", "carro"), b))[0]];
    }));
    let previa: Familia | undefined;
    for (const e of turno.ensayos) {
      const { inicio_s: a, libre_s: b } = e;
      if (!e.equipo) {
        const carro = lugar("SUP-03", "carro"), con = "Carro de muestras" as const;
        lista.push(
          { inicio_s: a, fin_s: a + 14, en: carro, sale: lugar("SUP-03", "estante"), acto: "deja_muestra", texto: "Deja en el estante la muestra anterior", e },
          { inicio_s: (a + b) / 2 - 16, fin_s: (a + b) / 2 + 16, en: ultima[e.familia], acto: "toma_muestra", texto: `Recoge ${NOMBRE[e.familia]} para el laboratorio`, e, con },
          { inicio_s: b - 6, fin_s: b, en: carro, acto: "escribe", texto: "Registra la muestra", e, con },
        );
        continue;
      }
      let t = a;
      if (e.equipo.startsWith("extraccion")) lista.push({ inicio_s: a, fin_s: a + 10, en: lugar("SUP-03", "estante"), acto: "toma_estante", texto: `Toma ${NOMBRE[e.familia]} del estante`, e });
      partes(e, previa).forEach(([donde, acto, texto, parte, acaba], i) => {
        const inicio = i || t > a ? t : lista.at(-1)?.e === e ? a + 10 : a;
        t += parte * (b - a);
        lista.push({ inicio_s: inicio, fin_s: t, en: lugar("SUP-03", donde), sale: acaba ? lugar("SUP-03", acaba) : undefined, acto, texto, e, lleva: acto === "enjuaga" ? e.familia : undefined, previa: acto === "descarga_cmm" ? previa : undefined });
      });
      if (e.equipo === "CMM") previa = e.familia;
    }
    return lista;
  }

  /** Averías, paradas preventivas de máquina y bloques preventivos generales asignados según la especialidad del motor. */
  function mantenimiento() {
    const equipo = ["Mecánico", "Eléctrico", "Polivalente 1", "Polivalente 2"];
    const porEspecialidad: Record<Especialidad, string[]> = {
      mec: ["Mecánico"],
      elec: ["Eléctrico"],
      poli: ["Polivalente 1", "Polivalente 2"],
    };
    const listas = Object.fromEntries(equipo.map((n) => [n, [] as Obligacion[]]));
    const carros: Record<string, Carro> = { Mecánico: "Carro de mantenimiento 1", "Polivalente 1": "Carro de mantenimiento 2" };
    const libre = (n: string, a: Segundos, b: Segundos, margen = 60) =>
      listas[n].every((o) => o.fin_s + margen <= a || o.inicio_s - margen >= b);
    const incidentes = [...turno.porPuesto.values()].flat().flatMap((e) => (e.tipo === "incidentes" ? [e] : []));
    for (const e of incidentes.sort((a, b) => a.reparacion_s - b.reparacion_s)) {
      if (e.tecnico === null) continue;
      const candidatos = e.tecnico ? porEspecialidad[e.tecnico] : ["Mecánico", "Eléctrico", "Polivalente 1"];
      const quien = candidatos.find((n) => libre(n, e.reparacion_s, e.fin_s));
      if (!quien) continue;
      const j = unidades.findIndex((u) => clave(u) === clave(e)),
        en = enMaquina(j),
        con = carros[quien],
        donde = puesto(unidades[j]).toLowerCase(),
        casa = lugar("SUP-04", con ? "carro_" + con.at(-1) : "bloqueo");
      const ida_s = tarda(casa, en);
      listas[quien].push({ inicio_s: e.reparacion_s - ida_s - 12, fin_s: e.reparacion_s - ida_s, en: casa, acto: "tableta", texto: e.preventiva ? "Prepara el preventivo" : "Recibe el aviso de avería" });
      for (let t = e.reparacion_s, i = 0; t < e.fin_s; i++) {
        const hasta = Math.min(e.fin_s, t + (i % 2 ? 70 : 420));
        const accion = e.preventiva ? (i % 2 ? "Consulta el plan de " : "Preventivo en ") : (i % 2 ? "Consulta el esquema de " : "Repara ");
        listas[quien].push({ inicio_s: t, fin_s: hasta, en, acto: i % 2 ? "tableta" : "repara", texto: accion + donde, con: i ? undefined : con });
        t = hasta;
      }
      if (con) listas[quien].push({ inicio_s: e.fin_s + ida_s, fin_s: e.fin_s + ida_s + 10, en: casa, acto: "tableta", texto: "Cierra la orden de trabajo", con });
    }
    const puestoPrev: Record<string, [Zona, string, string]> = {
      Mecánico: ["SUP-04", "banco_1", "monta"],
      Eléctrico: ["SUP-05-06", "cuadro", "tableta"],
      "Polivalente 1": ["SUP-04", "banco_2", "monta"],
      "Polivalente 2": ["SUP-05-06", "bombas_0", "bomba"],
    };
    for (const p of turno.preventivos) {
      const candidatos = porEspecialidad[p.tecnico];
      const quien = candidatos.find((n) => libre(n, p.inicio_s, p.fin_s, 0));
      if (!quien) continue;
      const [zona, sitio, acto] = puestoPrev[quien];
      listas[quien].push({ inicio_s: p.inicio_s, fin_s: p.fin_s, en: lugar(zona, sitio), acto, texto: "Mantenimiento preventivo" });
    }
    return listas;
  }

  /** Viajes de la viruta con la frecuencia media de cada flujo, repartidos por igual en el tiempo. */
  function deViruta() {
    const zona = "SUP-05-06" as const;
    const avisos = Object.entries(red.viruta).flatMap(([flujo, { viajes_dia, camino: puntos }], f) => {
      const cada_s = 86400 / viajes_dia;
      const primero = Math.ceil(inicio_s / cada_s - 0.31 * (f + 1));
      return Array.from({ length: Math.ceil((fin_s - inicio_s) / cada_s) + 1 }, (_, i) => ({ flujo, puntos, i: primero + i, t: (primero + i + 0.31 * (f + 1)) * cada_s }));
    });
    const viajes: Viaje[] = [];
    for (const { flujo, puntos, i, t } of avisos.sort((a, b) => a.t - b.t)) {
      const plaza = i % PLAZAS_MM[flujo].length;
      const x = transporte(flujo, plaza, puntos, Math.max(t, inicio_s + 60, (viajes.at(-1)?.fin_s ?? -Infinity) + 90));
      if (x.fin_s < fin_s - 30) viajes.push(x);
    }
    const en = lugar(zona, "transpaleta");
    return viajes.map((viaje): Obligacion => ({ inicio_s: viaje.inicio_s, fin_s: viaje.fin_s, en, acto: "transpaleta", texto: "Lleva un contenedor de viruta", viaje }));
  }
  function transporte(flujo: string, plaza: number, puntos: Metros[][], inicio: Segundos): Viaje {
    const zona = "SUP-05-06" as const;
    const [px, py] = enZona(zona, PLAZAS_MM[flujo][plaza]),
      casa = enZona(zona, APARCADA_MM),
      calle = casa[1],
      frente = [px, calle, 0],
      cruce = [px, calle, 90];
    const patas: Pata[] = [];
    let t = inicio;
    const mueve = (de: XY, a: XY) => {
      const dura = Math.max(distancia(de, a) / 650, Math.abs(a[2] - de[2]) / 32) + 0.8;
      patas.push({ desde_s: t, hasta_s: (t += dura), de, a });
    };
    const para = (donde: XY, dura: Segundos, carga: Pata["carga"]) => patas.push({ desde_s: t, hasta_s: (t += dura), de: donde, a: donde, carga });
    // El primer tramo de `puntos` va de la transpaleta a quien tira.
    const sigue = (puntos_: XY[]) => {
      const camino = tramo(0, 0, puntos_.map((p) => p.slice(0, 2)));
      const [de, a] = [TIMON_MM, camino.largo].map((s) => remolque(camino, s));
      const pasos = puntos_.slice(1).map((p) => p.slice(0, 2)),
        [sale, llega] = [rumbo(pasos[0], pasos[1]), rumbo(pasos.at(-2)!, pasos.at(-1)!)];
      // Deja de mirar a las horquillas para tirar del timón y, al llegar, vuelve a mirarlas.
      const vuelve = (donde: XY, giros: number[]) => {
        patas.push({ desde_s: t, hasta_s: (t += Math.abs(vuelta(giros[0], giros[1])) / GIRA_GRADOS_S), de: donde, a: donde, vuelve: giros });
      };
      vuelve(de, [de[2], sale]);
      const anda = tramo(t, t + (camino.largo - TIMON_MM) / 1050, pasos.map((p, i, l) => (!i ? [...p, sale] : i === l.length - 1 ? [...p, llega] : p)));
      patas.push({ desde_s: t, hasta_s: (t = anda.hasta_s), de, a, ruta: { camino, anda, partes: cediendo(anda, CARRO_M) } });
      vuelve(a, [llega, a[2]]);
      return a;
    };
    const puerta = enZona(zona, recintos[zona].nudos.puerta);
    const nave = [puerta.slice(0, 2), [puerta[0], puntos[0][1] * 1000], ...puntos.map((p) => p.map((v) => v * 1000))].filter((p, i, l) => !i || distancia(p, l[i - 1]) > 1);
    mueve(casa, cruce);
    mueve(cruce, frente);
    mueve(frente, [px, py, 0]);
    para([px, py, 0], 4, "toma");
    mueve([px, py, 0], frente);
    const fuera = sigue([[px, calle], [px, calle - TIMON_MM], [puerta[0], calle - 2000], ...nave]);
    const cambio_s = t + 22;
    para(fuera, 40, "cambia");
    const media = [fuera[0], fuera[1], fuera[2] + 180];
    mueve(fuera, media);
    const timon = delCuerpo(media, [0, -TIMON_MM, 0]).slice(0, 2);
    const cruzado = sigue([media.slice(0, 2), timon, ...nave.toReversed().filter((p) => distancia(p, media) > 2 * TIMON_MM), [puerta[0], calle - 1300], [px - 700, calle - 1300], [px, calle], [px + TIMON_MM, calle]]);
    // El rumbo de llegada difiere del de la calle en menos de un grado.
    mueve([...cruzado.slice(0, 2), 90 + ((((cruzado[2] - 90) % 360) + 540) % 360) - 180], cruce);
    mueve(cruce, frente);
    mueve(frente, [px, py, 0]);
    const deja_s = t;
    para([px, py, 0], 4, "deja");
    mueve([px, py, 0], frente);
    mueve(frente, cruce);
    mueve(cruce, casa);
    return { flujo, plaza, inicio_s: inicio, fin_s: t, cambio_s, deja_s, patas };
  }

  const averiadas = mantenimiento();
  const obligaciones: Record<string, Obligacion[]> = { "Técnico de laboratorio": delTecnico(), "Conductor de residuos": deViruta(), ...averiadas };
  return PLANTILLA.map(({ nombre, zona, rutina }) => ({
    nombre,
    ratos: agenda(
      (obligaciones[nombre] ?? []).toSorted((a, b) => a.inicio_s - b.inicio_s),
      rutina.map(([donde, acto, texto, dura_s]) => ({ en: buscar(donde, zona), acto, texto, dura_s })),
    ),
  }));
}
export type Agenda = ReturnType<typeof agendas>[number];
export const ratoEn = ({ ratos }: Agenda, t: Segundos) => ratos[Math.max(0, cuantos(ratos, (r) => r.desde_s <= t) - 1)];

/** Camino más corto entre dos nudos de una sala. */
function caminos(nudos: Record<string, number[]>, tramos: [string, string][]) {
  const vecinos = Map.groupBy([...tramos, ...tramos.map(([a, b]) => [b, a])], ([a]) => a);
  const hechos = new Map<string, string[]>();
  return (a: string, b: string) => {
    const k = a + ">" + b;
    if (hechos.has(k)) return hechos.get(k)!;
    const lejos = new Map([[a, 0]]), previo = new Map<string, string>(), pendientes = new Set([a]);
    while (pendientes.size) {
      const n = [...pendientes].reduce((p, q) => (lejos.get(q)! < lejos.get(p)! ? q : p));
      pendientes.delete(n);
      for (const [, v] of vecinos.get(n) ?? []) {
        const d = lejos.get(n)! + distancia(nudos[n], nudos[v]);
        if (d < (lejos.get(v) ?? Infinity)) {
          lejos.set(v, d);
          previo.set(v, n);
          pendientes.add(v);
        }
      }
    }
    if (!lejos.has(b)) throw Error(`No hay paso de ${a} a ${b}`);
    const camino = [b];
    while (camino[0] !== a) camino.unshift(previo.get(camino[0])!);
    hechos.set(k, camino);
    return camino;
  };
}

// Pose de la transpaleta remolcada: quien tira va `s` mm por el camino y ella lo sigue con el timón hacia él.
function remolque(x: Tramo, s: Milimetros) {
  const [delante, detras] = [s, s - TIMON_MM].map((v) => enCamino(x, v));
  return [detras[0], detras[1], rumbo(delante, detras)];
}
/** Transpaleta en un instante del viaje y postura de quien la lleva. `alza` es lo que suben las horquillas, de 0 a 1. */
export function conduce({ patas }: Viaje, t: Segundos, zancada: boolean) {
  const i = Math.max(0, cuantos(patas, (p) => p.desde_s <= t) - 1),
    p = patas[i],
    u = Math.min(1, Math.max(0, (t - p.desde_s) / (p.hasta_s - p.desde_s)));
  const [toma, deja] = ["toma", "deja"].map((c) => patas.findIndex((q) => q.carga === c));
  const alza = i === toma ? u : i === deja ? 1 - u : Number(i > toma && i < deja);
  if (p.vuelve) {
    const [giro, hasta] = p.vuelve,
      sitio = [...delCuerpo(p.de, [0, -TIMON_MM, 0]).slice(0, 2), giro + vuelta(giro, hasta) * suave(u)];
    return { pose: p.de, alza, persona: de_pie(sitio) };
  }
  if (p.ruta) {
    const { camino, anda, partes: trozos } = p.ruta;
    const k = Math.max(0, cuantos(trozos, (y) => y.desde_s <= t) - 1),
      { desde_s, hasta_s, largo } = trozos[k];
    const hecho = trozos.slice(0, k).reduce((mm, y) => mm + y.largo, 0) + largo * Math.min(1, (t - desde_s) / (hasta_s - desde_s));
    const persona = zancada && t < hasta_s ? andando({ ...anda, desde_s: 0, hasta_s: 1 }, hecho / anda.largo, true) : de_pie(enCamino(anda, hecho));
    return { pose: remolque(camino, hecho + TIMON_MM), alza, persona };
  }
  // Al maniobrar mira a las horquillas y rodea la carga con el timón.
  const alTimon = (v: number) => {
    const q = pasoCorto(p.de, p.a, suave(v));
    return [...delCuerpo(q, [0, -TIMON_MM, 0]).slice(0, 2), q[2]];
  };
  const arco = distancia(p.de, p.a) + (Math.abs(p.a[2] - p.de[2]) * Math.PI * TIMON_MM) / 180;
  const persona = de_pie(alTimon(u));
  if (zancada && arco > 50) persona.pies = apoyos(Math.max(2, Math.round(arco / 500)), u, (f, lado) => pisar(alTimon(f), lado));
  return { pose: pasoCorto(p.de, p.a, suave(u)), alza, persona };
}
