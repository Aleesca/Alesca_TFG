import type { Modelo, Objeto, Segundos, Metros } from "./datos.mjs";
import type { Campo } from "./nave.mjs";
import type { Ejes } from "./logistica3d.mjs";
import type { Turno } from "./turno.mjs";
import type { Ventana } from "./contactos.mjs";
import { bytes, json } from "./recursos.mjs";

type Vista = { modo: keyof typeof VISTAS | keyof typeof VISTAS_RECINTO | keyof typeof VISTAS_SERVICIOS | keyof typeof PISOS; seleccion: number };
interface Entradas {
  turno: { archivo: string };
  comparar: { archivo: string };
  ejes: { centros: Ejes };
  vista: Vista;
  cuadro: Vista & {
    t: Segundos; zancada: boolean; objeto: Objeto | null; marcas: keyof typeof MARCAS;
    campo: Campo | null; interior: boolean;
  };
  tocar: { punto: [Metros, Metros, Metros]; t: Segundos };
  acercar: { objeto: Objeto };
  recorrido: { t: Segundos };
  volumenes: Ventana;
  balance: Record<never, never>;
  resultados: Record<never, never>;
  pista: { indice: number };
  tabla: Record<never, never>;
}
// Mueve la planta sin dibujarla. La aplicación de Omniverse le pide instantes por la entrada estándar, una orden JSON
// por línea, y recibe en cada respuesta la longitud de la cabecera, la cabecera JSON y los datos binarios que cita.
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { once } from "node:events";
import { gunzipSync } from "node:zlib";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { volumenes } from "./contactos.mjs";
import { espejo } from "./espejo.mjs";
import { MARCAS, consultas } from "./existencias.mjs";
import { logistica } from "./logistica3d.mjs";
import {
  PISOS,
  SIN_ZANCADA,
  VISTAS,
  VISTAS_RECINTO,
  VISTAS_SERVICIOS,
  apertura,
  avance,
  balance,
  esTapa,
  fecha,
  ficha,
  hora,
  horario,
  leyenda,
  nota,
  situar,
  suceso,
  velocidades,
  verPieza,
  verPlanta,
} from "./informe.mjs";
import { averias, pistaRecurso, recursosGantt, tramos } from "./linea.mjs";
import { camara, nave, visibilidad } from "./nave.mjs";
import { colores, ALERTAS, ESTADOS, LINEAS, lineas, modelo as nombreModelo, puesto } from "./nombres.mjs";
import { celdaPieza } from "./pieza.mjs";
import { retrocesos } from "./patio.mjs";
import { piezas } from "./proceso.mjs";
import { recorrido } from "./recorrido.mjs";
import { diferencial, mapaVentana, mismaGeometria, resultados, tabla } from "./resultados.mjs";
import { celdaTapa } from "./tapa.mjs";
import { clave, exigir, leer } from "./turno.mjs";

// Mantiene el estudio fuera del recinto y de los prototipos USD situados en el origen.
const ESTUDIO_X = 250;
async function glb(datos: Uint8Array) {
  return (await new GLTFLoader().parseAsync(new Uint8Array(datos).buffer, "")).scene;
}

async function planta(modelo: Modelo) {
  const fichas = json("maquinas.json");
  const maquinas = Object.fromEntries(
    await Promise.all(
      Object.keys(fichas).map(async (id) => [id, await glb(gunzipSync(bytes("maquinas/" + id + ".glb.gz")))] as const),
    ),
  );
  const raices = { Planta: new T.Group(), Tapa: await glb(bytes("tapa.glb")), Pieza: new T.Group() };
  const conPiezas = { ...modelo, piezas: piezas(new Uint8Array(gunzipSync(bytes("piezas.bin.gz")))) };
  const mapa = nave(
    raices.Planta,
    conPiezas,
    await glb(gunzipSync(bytes("nave.glb.gz"))),
    {
      caminos: json("pasillos.json"),
      a_pie: json("a_pie.json"),
      fichas,
      implantacion: json("implantacion.json"),
      maquinas,
    },
    (textContent) => ({ textContent, dataset: {} }),
  );
  const junta = bytes("junta.bin");
  const tapa = celdaTapa(raices.Tapa, conPiezas, fichas, new Float32Array(new Uint8Array(junta).buffer), maquinas["amarre-tapa"]);
  const pieza = celdaPieza(raices.Pieza, conPiezas, maquinas, fichas);
  raices.Tapa.position.x = raices.Pieza.position.x = ESTUDIO_X;
  const sitios = json("logistica.json");
  const almacenes = logistica(raices.Planta, sitios);
  const huecos: [number, string][] = [];
  const mostrar = (nombre: string | null) => {
    for (const [k, r] of Object.entries(raices)) r.visible = k === nombre;
  };
  return {
    mapa,
    cambios: espejo(raices),
    // Contenido nuevo de los huecos de almacén y las calles de suelo desde el cuadro anterior.
    huecos: () => huecos.splice(0),
    almacenes,
    rutas: sitios.rutas,
    sitios: Object.keys(sitios.sitios),
    graficos: {
      planta(...args: Parameters<typeof mapa.actualizar>) {
        const [suyo, , , t, , , campo] = args;
        mostrar("Planta");
        const lectura = mapa.actualizar(...args);
        huecos.push(...almacenes.actualizar(suyo, lectura.enMarcha, t, campo));
        return lectura;
      },
      tapa(...args: Parameters<typeof tapa.actualizar>) {
        mostrar("Tapa");
        return tapa.actualizar(...args);
      },
      pieza(...args: Parameters<typeof pieza.actualizar>) {
        mostrar("Pieza");
        return pieza.actualizar(...args);
      },
      vacio: () => mostrar(null),
    },
  };
}

let turno: Turno, escena: Awaited<ReturnType<typeof planta>>, jornada: ReturnType<typeof consultas> | undefined;
// Lo último que se ha enviado de cada dato de la jornada. Solo se repite lo que cambia.
let enviado: Record<string, string> = {};
function siCambia<V>(clave_: string, valor: V) {
  const texto = JSON.stringify(valor);
  if (enviado[clave_] === texto) return null;
  enviado[clave_] = texto;
  return valor;
}
const ordenes = {
  async turno({ archivo }: Entradas["turno"]) {
    const nuevo = await leer(readFileSync(archivo));
    const tecnicos = nuevo.config.tecnicos;
    exigir(!tecnicos || (tecnicos.mec === 1 && tecnicos.elec === 1 && tecnicos.poli === 2),
      "La agenda 3D requiere un mecánico, un electricista y dos polivalentes. Usa la comparación numérica.");
    if (turno) {
      exigir(mismaGeometria(turno, nuevo), "Implantación distinta de la escena abierta");
      const recursos = ({modelo:m}:Turno) => JSON.stringify([m.dotacion, m.flota, m.tapa, m.unidades.map(u => u.grupo)]);
      exigir(recursos(turno) === recursos(nuevo), "La plantilla o los recursos visuales no coinciden");
      exigir(JSON.stringify(turno.modelo.ruta) === JSON.stringify(nuevo.modelo.ruta), "Ruta incompatible con la animación");
    }
    const carga = mapaVentana(nuevo);
    escena ??= await planta(nuevo.modelo);
    // Si el archivo no vale, se queda abierto el anterior.
    const consulta = nuevo.logistica && consultas(nuevo, escena.almacenes.de(nuevo).estado, escena.sitios);
    [turno, jornada, enviado] = [nuevo, consulta, {}];
    const { unidades } = turno.modelo;
    const { inicio_s, fin_s } = turno.config;
    return {
      ejecucion: turno.meta.runId,
      nominal: turno.config.nominal_s ?? turno.config.intervalo_s,
      escenario: turno.config.escenario,
      intervalos: turno.config.intervalos_s,
      inicio_s,
      fin_s,
      ...apertura(turno),
      origen_s: turno.origen_s,
      horas: horario(turno),
      visitas: turno.logistica?.camiones.map((c) => [c.id, c.conjunto === "ems"]),
      retrocesos: retrocesos(turno.logistica?.camiones ?? [], escena.rutas).filter(({ t }) => t >= inicio_s && t < fin_s),
      jornada: Boolean(turno.logistica),
      marcas: MARCAS,
      colores,
      estados: ESTADOS,
      alertas: [...ALERTAS],
      familias: LINEAS,
      vistas: turno.logistica ? { ...VISTAS, ...VISTAS_SERVICIOS, ...VISTAS_RECINTO } : { ...VISTAS, ...VISTAS_SERVICIOS },
      recinto: turno.logistica ? Object.keys(VISTAS_RECINTO) : [],
      servicios: Object.keys(VISTAS_SERVICIOS),
      pisos: PISOS,
      sin_zancada: SIN_ZANCADA,
      puestos: unidades.map((u, j) => ({
        nombre: puesto(u),
        centro: escena.mapa.posiciones[j].centro.toArray(),
        mapa: carga[j],
        bloque: u.bloque,
        equipo: nombreModelo(escena.mapa.posiciones[j].modelo),
        carcasa: escena.mapa.conCarcasa(j),
        recurso: u.recurso,
        unidad: u.unidad,
        // En v1/v2 la recepción manual de cigüeñales incluye una fase automática auxiliar.
        elegible: turno.config.maquinas?.includes(u.recurso) ?? (u.recurso !== "recepcion_ciguenal" &&
          Object.values(turno.modelo.ruta).some((op) => op.recurso === u.recurso && op.fases.some((fase) => !fase.manual))),
      })),
      lineas: [...lineas(turno.modelo)],
      averias: averias(turno),
      rotulos: escena.mapa.rotulos.map(({ ids, p, label, ancho }) => ({ ids, p: p.toArray(), texto: label.textContent, ancho })),
    };
  },
  async comparar({archivo}: Entradas["comparar"]) {
    const a = await leer(readFileSync(archivo));
    return { a: a.meta.runId, b: turno.meta.runId, valores: diferencial(a,turno) };
  },
  ejes({ centros }: Entradas["ejes"]) {
    escena.almacenes.de(turno).ejes = centros;
    return {};
  },
  vista({ modo, seleccion }: Vista) {
    const u = turno.modelo.unidades[seleccion];
    const { posiciones, pisos } = escena.mapa;
    const c = camara(modo, posiciones[seleccion], esTapa(modo, u), turno.modelo.plano);
    if (modo === "pieza") c.objetivo[0] += ESTUDIO_X;
    pisos.forEach((g, i) => (g.visible = c.piso < 0 || i <= c.piso));
    delete enviado.evento;
    return {
      camara: c,
      leyenda: leyenda(modo, u),
      nota: nota(modo, u),
      velocidades: velocidades(modo),
      pista: tramos(turno, u),
    };
  },
  // `objeto` es el bastidor o el camión elegido.
  cuadro({ t, modo, seleccion, zancada, objeto, marcas, campo, interior }: Entradas["cuadro"]) {
    const { modelo } = turno;
    const u = modelo.unidades[seleccion];
    const situacion = situar(turno, t);
    const e = situacion.ocupadas.get(clave(u));
    const elegido = objeto && jornada?.ficha(objeto, t);
    const causa = turno.causa(u,t);
    const evento = elegido ? JSON.stringify([objeto, elegido.marca]) : seleccion + "/" + suceso(turno, u, e, t) + "/" + causa?.inicio_s;
    const { modelo: equipo } = escena.mapa.posiciones[seleccion];
    const datos = () => {
      if (elegido) return { forma: "libre", ciclo: "", ...elegido };
      const f = ficha(turno, u, e, t);
      if (causa) f.datos.push(["Motivo",causa.motivo],["Requiere",String(causa.recurso_o_nodo_requerido)],["Se libera",causa.condicion_de_liberacion]);
      return { nombre: puesto(u), equipo: nombreModelo(equipo), forma: f.estado, ...f, estado: ESTADOS[f.estado] };
    };
    const lectura =
      modo === "pieza"
        ? verPieza(escena.graficos, turno, u, t)
        : verPlanta(escena.graficos, turno, situacion, t, modo, seleccion, zancada, campo && visibilidad(campo), interior);
    const { nuevas, ids, matrices, ocultas, ...resto } = escena.cambios();
    return {
      t,
      hora: hora(t + turno.origen_s),
      fecha: fecha(turno, t),
      civil_s: turno.origen_s && t + turno.origen_s,
      lectura,
      estados: situacion.estados,
      produccion: turno.indicadores(t),
      ...avance(elegido ? null : e, t),
      ficha: siCambia("evento", evento) && datos(),
      saltos: objeto && jornada ? jornada.saltos(objeto, t) : null,
      senal: objeto ? [objeto, escena.almacenes.donde(objeto)] : null,
      resumen: jornada ? siCambia("resumen", jornada.resumen(t)) : null,
      marcas: jornada ? siCambia("marcas", jornada.marcas(marcas, t)) : null,
      ...resto,
      huecos: escena.huecos(),
      nuevas,
      ids,
      matrices,
      ocultas,
    };
  },
  /** Bastidor o camión que hay en un punto de la escena, según el cuadro de ese instante. */
  tocar: ({ punto, t }: Entradas["tocar"]) => ({ objeto: jornada ? escena.almacenes.tocado(punto, t) : null }),
  acercar({ objeto }: Entradas["acercar"]) {
    const objetivo = escena.almacenes.donde(objeto);
    return { camara: objetivo && { orto: false, dentro: true, piso: -1, objetivo, desde: escena.almacenes.cerca(objeto) } };
  },
  recorrido({ t }: Entradas["recorrido"]) {
    const { inicio_s, fin_s } = turno.config;
    return recorrido(turno.modelo.plano)((t - inicio_s) / (fin_s - inicio_s));
  },
  /** Cajas y poses de un tramo de la jornada, a paso fijo, para buscar contactos. */
  volumenes({ desde, hasta, paso }: Ventana) {
    const enMarcha = (t: Segundos) => escena.mapa.transportes(turno, situar(turno, t).viajes, t);
    return volumenes(turno, json("logistica.json"), enMarcha, { desde, hasta, paso });
  },
  balance: () => ({ csv: balance(turno) }),
  resultados: () => ({ ...resultados(turno), recursos: recursosGantt(turno), energia: turno.energia, colas_horarias: turno.resumen?.ventana.cola_horaria }),
  pista: ({ indice }: Entradas["pista"]) => ({ barras: pistaRecurso(turno, indice) }),
  tabla: () => ({ csv: tabla(turno) }),
};

// Los vectores viajan detrás de la cabecera, que guarda su tipo, su posición y su longitud.
async function responder(datos: unknown) {
  const trozos: Buffer[] = [];
  let byte = 0;
  const cabecera = Buffer.from(
    JSON.stringify(datos, (_, v) => {
      if (!(v instanceof Uint32Array || v instanceof Float32Array)) return v;
      const cita = { $: v instanceof Uint32Array ? "<u4" : "<f4", byte, n: v.length };
      trozos.push(Buffer.from(v.buffer, v.byteOffset, v.byteLength));
      byte += v.byteLength;
      return cita;
    }),
  );
  const largos = Buffer.alloc(8);
  largos.writeUInt32LE(cabecera.length, 0);
  largos.writeUInt32LE(byte, 4);
  if (!process.stdout.write(Buffer.concat([largos, cabecera, ...trozos]))) await once(process.stdout, "drain");
}

export type Peticion = { [K in keyof Entradas]: { orden: K } & Entradas[K] }[keyof Entradas];
export type Respuesta<K extends keyof Entradas> = Awaited<ReturnType<typeof ordenes[K]>> | { error: string };

const ejecutar: { [K in keyof Entradas]: (datos: Entradas[K]) => ReturnType<typeof ordenes[K]> } = ordenes;
function pedir<K extends keyof Entradas>(orden: K, datos: Entradas[K]) {
  if (!Object.hasOwn(ejecutar, orden)) throw Error("Orden desconocida");
  return ejecutar[orden](datos);
}

for await (const linea of createInterface({ input: process.stdin })) {
  const { orden, ...datos }: Peticion = JSON.parse(linea);
  let respuesta;
  try {
    respuesta = await pedir(orden, datos);
  } catch (e) {
    respuesta = { error: orden === "turno" && (e instanceof TypeError || e instanceof SyntaxError) ? "El archivo no contiene un turno" : e instanceof Error ? e.message : String(e) };
  }
  await responder(respuesta);
}
