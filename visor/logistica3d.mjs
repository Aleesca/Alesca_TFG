// Almacenes, muelles y patio para Omniverse. Solo hay nodos con su modelo y su pose: la malla la carga la aplicación.
import * as T from "three";
import { carretillas } from "./carretillas.mjs";
import { clase, filas, historia } from "./logistica.mjs";
import { enCaja, enPatio, modulos } from "./patio.mjs";
import { PARTES as HUESOS, cuerpo, esqueleto } from "./personas.mjs";
import { exigir } from "./turno.mjs";
import { HORQUILLAS_M } from "./vehiculos.mjs";

const SUBE_M = 0.12; // elevación del AGV de taller
const ALTO_BASTIDOR_M = 1.45;
const HOJA_M = 3.2; // recorrido vertical de la puerta de muelle
const GRADO = Math.PI / 180;
const CUADROS = 4; // los que la aplicación puede llevar de retraso
const ESPERA_A_BORDO_S = 120; // en las paradas más largas se dibuja la carretilla sin conductor

const trasladar = (x, y, z) => new T.Matrix4().makeTranslation(x, y, z);
/** Giro alrededor de un punto del modelo. */
const girar = (eje, a, [x, y, z]) =>
  trasladar(x, y, z).multiply(new T.Matrix4()["makeRotation" + eje](a)).multiply(trasladar(-x, -y, -z));

// Partes que se mueven y su punto de giro, en metros del modelo: X hacia delante y Z hacia arriba.
const PARTES = {
  Tractora: (p, centros) => {
    const partes = { Cuerpo: null };
    for (const [nombre, centro] of Object.entries(centros)) {
      const rueda = girar("Y", p.ruedas, centro);
      partes[nombre] = nombre === "EjeMotriz" ? rueda : girar("Z", p.direccion, centro).multiply(rueda);
    }
    return partes;
  },
  Semirremolque: () => ({ Cuerpo: null }),
  Link: () => ({ Cuerpo: null }),
  Dolly: () => ({ Cuerpo: null }),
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
export const MODELO = { retractil: "Retractil", contrapesada: "Contrapesada" };
// Postura de quien conduce, en milímetros del modelo. En la retráctil va sentado de lado, con la palanca del mástil a la derecha.
export const AL_MANDO = {
  contrapesada: {
    sitio: [-300, 0, -90],
    alto: 1200,
    pies: [[110, 110, 580, -90], [110, -110, 580, -90]],
    manos: [[250, 120, 1300], [250, -120, 1300]],
    mira: [4000, 0, 1000],
  },
  retractil: {
    sitio: [-575, 330, 180],
    alto: 780,
    pies: [[-465, -120, 300, 180], [-685, -120, 300, 180]],
    manos: [[-250, -120, 1120], [-700, -60, 950]],
    mira: [1500, -1800, 900],
  },
};
const PONER_EN_PIE = new T.Matrix4().makeRotationX(Math.PI / 2);

export function logistica(grupo, geo) {
  const [largo, ancho] = geo.nave_m;
  const PATIO_Z = geo.patio_z_m;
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
  const posturas = Object.fromEntries(
    Object.entries(AL_MANDO).map(([medio, p]) => [medio, esqueleto(p).map((h) => h.premultiply(PONER_EN_PIE))]),
  );
  const tela = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
  const formas = cuerpo();
  const conductores = new Map();
  /** Sienta a alguien en la carretilla mientras trabaja. En una espera larga queda vacía. */
  function conducir(clave, medio, base, aBordo) {
    if (!conductores.has(clave)) {
      const mallas = formas.map((geometria, k) => {
        const malla = new T.Mesh(geometria, tela);
        malla.matrixAutoUpdate = false;
        malla.userData.ruta = () => ["Logística", "Conductores", clave.replace("/", " "), HUESOS[k], "Malla 1"];
        raiz.add(malla);
        return malla;
      });
      conductores.set(clave, mallas);
    }
    conductores.get(clave).forEach((malla, k) => {
      malla.visible = aBordo;
      malla.matrix.multiplyMatrices(base, posturas[medio][k]);
      malla.matrixWorldNeedsUpdate = true;
    });
  }
  const vehiculo = (ruta, modelo, base, pose, centros = {}) => {
    for (const [parte, mueve] of Object.entries(PARTES[modelo](pose, centros)))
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
    const agendas = equipo.agendas(
      [...porUnidad].map(([clave, lista]) => {
        const [medio, unidad] = clave.split("/");
        return { clave, medio, unidad, movimientos: lista.toSorted((a, b) => a.toma_s - b.toma_s) };
      }),
    );
    for (const sitio of [...apertura.map((a) => a[0]), ...cambios.map((c) => c[2])])
      exigir(indice.has(sitio) || !/^(ENT|PT|LLENOS|VACIOS|PEDIDO|RETORNO)/.test(sitio), "Sitio desconocido: " + sitio);
    return { bastidores, camiones, agendas, equipo, estado: historia({ bastidores, apertura, cambios }) };
  }
  const de = (turno) => {
    if (!jornadas.has(turno)) jornadas.set(turno, abrir(turno));
    return jornadas.get(turno);
  };

  let dibujados = [];
  // Dónde quedó cada bastidor y cada camión en el último cuadro, en metros de nave. Los anteriores se guardan
  // porque la aplicación puede preguntar por el que aún tiene en pantalla.
  let sitioDe = new Map(),
    camionEn = new Map(),
    recientes = [];
  const alMundo = ({ x, y, z = 0 }) => [x - largo / 2, z, ancho / 2 - y];
  /** Coordenadas de un punto en los ejes de otro sitio. */
  const enEjes = ({ x, y, giro = 0 }, p) => {
    const [c, s] = [Math.cos(giro * GRADO), Math.sin(giro * GRADO)];
    return [(p.x - x) * c + (p.y - y) * s, (p.y - y) * c - (p.x - x) * s];
  };
  const centro = (p) => ({ ...enCaja(p, [-5.5, 0, 0], geo.enganche_m), z: PATIO_Z + 4.2 });
  return {
    de,
    /** Sitio de cada bastidor en el último cuadro, en metros de nave. */
    bastidores: () => sitioDe,
    /** Punto de la escena sobre un bastidor o un camión. Nada si no está en el recinto. */
    donde([tipo, id]) {
      if (tipo === "camion") return camionEn.has(id) ? alMundo(centro(camionEn.get(id))) : null;
      const l = sitioDe.get(id);
      return l ? alMundo({ ...l, z: (l.z ?? 0) + ALTO_BASTIDOR_M }) : null;
    },
    /** Desde dónde se mira de cerca, respecto a ese punto. En una estantería, desde su pasillo. */
    cerca([tipo, id]) {
      if (tipo === "camion") return [16, 7, 14];
      const { pasillo } = sitioDe.get(id) ?? {};
      return pasillo ? [2.6, 0.9, 3.4 * pasillo] : [4.5, 2.2, 3];
    },
    /** Bastidor o camión al que pertenece un punto de la escena en el cuadro del instante `t`. */
    tocado([x, z, y], t) {
      const [, sitioDe, camionEn] = recientes.findLast((c) => c[0] === t) ?? recientes.at(-1);
      const p = { x: x + largo / 2, y: ancho / 2 - y };
      for (const [b, l] of sitioDe) {
        const [u, v] = enEjes(l, p).map(Math.abs);
        const alto = z - (l.z ?? 0);
        if (u < 0.53 && v < 0.63 && alto > -0.02 && alto < ALTO_BASTIDOR_M + 0.1) return ["bastidor", b];
      }
      for (const [id, c] of camionEn) {
        const [u, v] = enEjes(enCaja(c, [0, 0, 0], geo.enganche_m), p);
        const [w, k] = enEjes({ x: c.x, y: c.y, giro: c.tractora / GRADO }, p);
        if ((u > -12.4 && u < 1.6 && Math.abs(v) < 1.4) || (w > -1.5 && w < 5.6 && Math.abs(k) < 1.5)) return ["camion", id];
      }
      return null;
    },
    /** Coloca lo que se mueve y devuelve los huecos cuyo contenido ha cambiado desde la llamada anterior. */
    actualizar(turno, vehiculos, t, campo) {
      raiz.visible = Boolean(turno.logistica);
      if (!turno.logistica) return [];
      const { bastidores, camiones, agendas, equipo, estado, ejes } = de(turno);
      const antes = usados;
      usados = new Set();
      const cuenta = new Map();
      function carga(b, piezas, lugar, visible = true) {
        sitioDe.set(b, lugar);
        if (!visible) return;
        const c = clase(bastidores[b], piezas);
        const k = cuenta.get(c) ?? 0;
        cuenta.set(c, k + 1);
        poner(["Cargas", c, `Bastidor ${k + 1}`], "Cargas/" + c, suelo(lugar));
      }
      for (const mallas of conductores.values()) for (const m of mallas) m.visible = false;
      const poses = new Map();
      for (const { clave, medio, unidad, linea } of agendas) {
        const p = equipo.enLinea(linea, t);
        poses.set(clave, equipo.sobre(medio, p));
        const base = suelo({ x: p.x, y: p.y, giro: p.giro });
        vehiculo(["Carretillas", `${MODELO[medio]} ${unidad}`], MODELO[medio], base, p);
        conducir(clave, medio, base, p.espera_s < ESPERA_A_BORDO_S);
      }
      for (const v of vehiculos)
        if (v.viaje) {
          const a = v.giro * GRADO;
          const [x, y] = [v.xy[0] + HORQUILLAS_M * Math.cos(a), v.xy[1] + HORQUILLAS_M * Math.sin(a)];
          poses.set((v.vuelta ? "agv/" : "mision/") + v.viaje.id, { x, y, z: v.alza * SUBE_M, giro: v.giro - 90 });
        }
      const puertas = Object.fromEntries(Object.keys(geo.puertas).map((p) => [p, { hoja: 0, rampa: 0, ocupada: false }]));
      sitioDe = new Map();
      camionEn = new Map();
      recientes = [...recientes.slice(1 - CUADROS), [t, sitioDe, camionEn]];
      const visibles = new Set();
      const interior = campo?.fachada && campo.ojo.x > -largo / 2 && campo.ojo.x < largo / 2 && Math.abs(campo.ojo.z) < ancho / 2;
      for (const c of camiones.values()) {
        const p = enPatio(c, geo.rutas, t);
        if (!p) continue;
        camionEn.set(c.id, p);
        if (p.atracado) puertas[c.puerta] = { ...p.muelle, ocupada: true };
        if (interior) {
          // Desde la nave solo hay línea de visión por la puerta abierta del muelle.
          const boca = new T.Vector3(-largo / 2, 1.5, ancho / 2 - geo.puertas[c.puerta]);
          if (!p.atracado || !p.muelle.hoja || !campo.ve(boca, 2.5)) continue;
        }
        const partes = modulos(p, geo.enganche_m);
        const enCampo = ({ x, y }, radio) => campo.ve(new T.Vector3(x - largo / 2, PATIO_Z + 2, ancho / 2 - y), radio);
        if (campo && !enCampo(p, 6) && !partes.some((m) => enCampo(m, 13))) continue;
        visibles.add(c.id);
        vehiculo(["Camiones", c.id, "Tractora"], "Tractora", suelo({ x: p.x, y: p.y, z: PATIO_Z, giro: p.tractora / GRADO }), p, ejes?.[c.id]?.Tractora);
        for (const m of partes) {
          const baseMod = m.puertas
            ? { ...enCaja(p, [0, 0, 0], geo.enganche_m), z: PATIO_Z }
            : { x: m.x, y: m.y, z: PATIO_Z, giro: m.rumbo / GRADO };
          const ruta = ["Camiones", c.id, m.nombre];
          const base = suelo(baseMod);
          vehiculo(ruta, m.modelo, base, p);
          for (const [parte, centro] of Object.entries(ejes?.[c.id]?.[m.modelo] ?? {})) {
            const angulo = (parte === "PuertaI" ? -265 : 265) * GRADO * (m.puertas ? p.caja : 0);
            const giro = parte.startsWith("Puerta") ? girar("Z", angulo, centro) : girar("Y", p.ruedas, centro);
            poner([...ruta, parte], m.modelo + "/" + parte, base.clone().multiply(giro));
          }
        }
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
          const [x, y, z, giro] = geo.sitios[sitio];
          const [zona, , lado] = sitio.split("/");
          sitioDe.set(b, { x, y, z, giro, pasillo: zona in geo.almacenes && (lado === "N" ? 1 : -1) });
          return;
        }
        if (sitio.startsWith("CAMION/")) {
          const [, id, k] = sitio.split("/");
          const p = camionEn.get(id);
          if (p) carga(b, ahora.piezas[b], { ...enCaja(p, geo.caja[camiones.get(id).plazas][k], geo.enganche_m), viaja: !p.atracado }, visibles.has(id));
        } else if (poses.has(sitio)) carga(b, ahora.piezas[b], poses.get(sitio));
      });
      for (const nodo of antes) if (!usados.has(nodo)) nodo.visible = false;
      const cambian = huecos.flatMap((c, i) => (c === (dibujados[i] ?? "") ? [] : [[i, c]]));
      dibujados = huecos;
      return cambian;
    },
  };
}
