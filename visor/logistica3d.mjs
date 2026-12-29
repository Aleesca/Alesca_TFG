// Almacenes, muelles y patio para Omniverse. Solo hay nodos con su modelo y su pose: la malla la carga la aplicación.
import * as T from "three";
import { carretillas } from "./carretillas.mjs";
import { clase, filas, historia } from "./logistica.mjs";
import { enCaja, enPatio } from "./patio.mjs";
import { exigir } from "./turno.mjs";
import { HORQUILLAS_M } from "./vehiculos.mjs";

const PATIO_Z = -1.3; // el patio queda por debajo de la nave
const SUBE_M = 0.12; // elevación del AGV de taller
const HOJA_M = 3.2; // recorrido vertical de la puerta de muelle
const GRADO = Math.PI / 180;

const trasladar = (x, y, z) => new T.Matrix4().makeTranslation(x, y, z);
/** Giro alrededor de un punto del modelo. */
const girar = (eje, a, [x, y, z]) =>
  trasladar(x, y, z).multiply(new T.Matrix4()["makeRotation" + eje](a)).multiply(trasladar(-x, -y, -z));

// Partes que se mueven y su punto de giro, en metros del modelo: X hacia delante y Z hacia arriba.
const PARTES = {
  Tractora: (p) => ({
    Cuerpo: null,
    RuedaI: girar("Z", p.direccion, [3.731, 1.105, 0.502]).multiply(girar("Y", p.ruedas, [3.731, 1.105, 0.502])),
    RuedaD: girar("Z", p.direccion, [3.731, -1.095, 0.506]).multiply(girar("Y", p.ruedas, [3.731, -1.095, 0.506])),
    EjeMotriz: girar("Y", p.ruedas, [0, 0, 0.506]),
  }),
  Semirremolque: (p) => ({
    Cuerpo: null,
    PuertaI: girar("Z", -265 * GRADO * p.caja, [-12.058, 1.271, 1.3]),
    PuertaD: girar("Z", 265 * GRADO * p.caja, [-12.058, -1.271, 1.3]),
    ...Object.fromEntries([-6.607, -7.923, -9.227].map((x, i) => ["Eje" + (i + 1), girar("Y", p.ruedas, [x, 0, 0.512])])),
  }),
  Retractil: ({ z, r }) => ({
    Cuerpo: null,
    Mastil: trasladar(r, 0, 0),
    Tramo2: trasladar(r, 0, Math.max(0, z - 1.2) / 2),
    Tramo3: trasladar(r, 0, Math.max(0, z - 1.2)),
    Horquillas: trasladar(r, 0, z),
  }),
  Contrapesada: ({ z }) => ({
    Cuerpo: null,
    RuedasD: null,
    RuedasT: null,
    Mastil: null,
    Tramo2: trasladar(0, 0, Math.max(0, z - 0.9)),
    Horquillas: trasladar(0, 0, z),
  }),
};
const MODELO = { retractil: "Retractil", contrapesada: "Contrapesada" };

export function logistica(grupo, geo) {
  const [largo, ancho] = geo.nave_m;
  const raiz = new T.Group();
  raiz.name = "Logística";
  grupo.add(raiz);
  const nombres = Object.keys(geo.sitios);
  const indice = new Map(nombres.map((k, i) => [k, i]));
  const nodos = new Map();
  let usados = new Set();
  const suelo = ({ x, y, z = 0, giro = 0 }) =>
    trasladar(x - largo / 2, z, ancho / 2 - y).multiply(new T.Matrix4().makeRotationY(giro * GRADO)).multiply(new T.Matrix4().makeRotationX(-Math.PI / 2));

  /** Pone un modelo con nombre en una pose. Lo que no se ponga en un instante no se ve. */
  function poner(ruta, modelo, matriz) {
    const clave = ruta.join("/");
    let nodo = nodos.get(clave);
    if (!nodo) {
      nodo = new T.Object3D();
      nodo.matrixAutoUpdate = false;
      nodo.userData = { modelo, ruta: () => ["Logística", ...ruta] };
      nodos.set(clave, nodo);
      raiz.add(nodo);
    }
    nodo.visible = true;
    nodo.matrix.copy(matriz);
    nodo.matrixWorldNeedsUpdate = true;
    usados.add(nodo);
  }
  const vehiculo = (ruta, modelo, base, pose) => {
    for (const [parte, mueve] of Object.entries(PARTES[modelo](pose)))
      poner([...ruta, parte], `${modelo}/${parte}`, mueve ? base.clone().multiply(mueve) : base);
  };

  const jornadas = new WeakMap();
  function abrir(turno) {
    const { bastidores, apertura, cambios, camiones: visitas, movimientos } = turno.logistica;
    const camiones = new Map(visitas.map((c) => [c.id, c]));
    const atraques = Object.fromEntries(
      Object.keys(geo.puertas).map((p) => {
        const [, x, y, tractora, semirremolque] = geo.rutas["salida/" + p].poses[0];
        return [p, { x, y, tractora, semirremolque }];
      }),
    );
    const equipo = carretillas({ ...geo, atraques, camiones });
    const viajes = filas(movimientos).map((m) => ({ ...m, unidad: String(m.unidad) }));
    const porUnidad = Map.groupBy(
      viajes.filter((m) => m.medio in MODELO),
      (m) => m.medio + "/" + m.unidad,
    );
    const agendas = [...porUnidad].map(([clave, lista]) => {
      const [medio, unidad] = clave.split("/");
      return { clave, medio, unidad, linea: equipo.agenda(medio, lista.toSorted((a, b) => a.toma_s - b.toma_s)) };
    });
    for (const [, sitio] of cambios.map((c) => [c[0], c[2]]))
      exigir(indice.has(sitio) || !/^(ENT|PT|LLENOS|VACIOS|PEDIDO|RETORNO)/.test(sitio), "Sitio desconocido: " + sitio);
    return { bastidores, camiones, agendas, equipo, estado: historia({ bastidores, apertura, cambios }) };
  }
  const de = (turno) => {
    if (!jornadas.has(turno)) jornadas.set(turno, abrir(turno));
    return jornadas.get(turno);
  };

  let dibujados = [];
  return {
    de,
    /** Coloca lo que se mueve y devuelve los huecos cuyo contenido ha cambiado desde la llamada anterior. */
    actualizar(turno, vehiculos, t) {
      raiz.visible = Boolean(turno.logistica);
      if (!turno.logistica) return [];
      const { bastidores, camiones, agendas, equipo, estado } = de(turno);
      const antes = usados;
      usados = new Set();
      const cuenta = new Map();
      function carga(b, piezas, lugar) {
        const c = clase(bastidores[b], piezas);
        const k = cuenta.get(c) ?? 0;
        cuenta.set(c, k + 1);
        poner(["Cargas", c, `Bastidor ${k + 1}`], "Cargas/" + c, suelo(lugar));
      }
      const poses = new Map();
      for (const { clave, medio, unidad, linea } of agendas) {
        const p = equipo.enLinea(linea, t);
        poses.set(clave, equipo.sobre(medio, p));
        vehiculo(["Carretillas", `${MODELO[medio]} ${unidad}`], MODELO[medio], suelo({ x: p.x, y: p.y, giro: p.giro }), p);
      }
      for (const v of vehiculos)
        if (v.viaje) {
          const a = v.giro * GRADO;
          const [x, y] = [v.xy[0] + HORQUILLAS_M * Math.cos(a), v.xy[1] + HORQUILLAS_M * Math.sin(a)];
          poses.set("mision/" + v.viaje.id, { x, y, z: v.alza * SUBE_M, giro: v.giro - 90 });
        }
      const puertas = Object.fromEntries(Object.keys(geo.puertas).map((p) => [p, { hoja: 0, rampa: 0, ocupada: false }]));
      const enPlaya = new Map();
      for (const c of camiones.values()) {
        const p = enPatio(c, geo.rutas, t);
        if (!p) continue;
        enPlaya.set(c.id, p);
        vehiculo(["Camiones", c.id, "Tractora"], "Tractora", suelo({ x: p.x, y: p.y, z: PATIO_Z, giro: p.tractora / GRADO }), p);
        const pivote = { ...enCaja(p, [0, 0, 0], geo.enganche_m), z: PATIO_Z };
        vehiculo(["Camiones", c.id, "Semirremolque"], "Semirremolque", suelo(pivote), p);
        if (p.atracado) puertas[c.puerta] = { ...p.muelle, ocupada: true };
      }
      for (const [puerta, { hoja, rampa, ocupada }] of Object.entries(puertas)) {
        const base = suelo({ x: 0, y: geo.puertas[puerta] });
        const parte = (nombre, mueve) => poner(["Puertas", puerta, nombre], "Puerta/" + nombre, mueve ? base.clone().multiply(mueve) : base);
        parte("Marco");
        parte("Hoja", trasladar(0, 0, HOJA_M * hoja));
        parte("Rampa");
        parte("Labio", trasladar(0.4 * (1 - rampa), 0, 0));
        parte(ocupada ? "SemaforoRojo" : "SemaforoVerde");
      }
      const ahora = estado(t);
      const huecos = new Array(nombres.length).fill("");
      ahora.sitios.forEach((sitio, b) => {
        const i = indice.get(sitio);
        if (i !== undefined) {
          huecos[i] = clase(bastidores[b], ahora.piezas[b]);
          return;
        }
        if (sitio.startsWith("CAMION/")) {
          const [, id, k] = sitio.split("/");
          const p = enPlaya.get(id);
          if (p) carga(b, ahora.piezas[b], enCaja(p, geo.caja[camiones.get(id).plazas][k], geo.enganche_m));
        } else if (poses.has(sitio)) carga(b, ahora.piezas[b], poses.get(sitio));
      });
      for (const nodo of antes) if (!usados.has(nodo)) nodo.visible = false;
      const cambian = huecos.flatMap((c, i) => (c === (dibujados[i] ?? "") ? [] : [[i, c]]));
      dibujados = huecos;
      return cambian;
    },
  };
}
