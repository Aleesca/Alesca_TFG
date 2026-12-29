// Dónde está cada persona entre una tarea y la siguiente. Solo depende del instante y de los eventos del turno.
import { apoyos, delCuerpo, pasoCorto, pisar } from "./personas.mjs";
import { sitioEn } from "./poses.mjs";
import { clave, cuantos } from "./turno.mjs";

// Velocidad a pie del motor. Por encima del máximo no se dibuja a nadie corriendo.
const ANDAR_MM_S = 1200,
  MAXIMO_MM_S = 2000,
  ZANCADA_MM = 700,
  // Con menos margen no compensa apartarse del puesto.
  ESPERA_MINIMA_S = 2;
// Sitios de espera junto al puesto, al lado contrario del soporte de piezas.
const APARTE_MM = [
  [300, -350],
  [1000, -350],
  [300, -950],
  [1000, -950],
];
const distancia = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/**
 * Plantilla del turno. `instaladas` da la máquina de cada unidad y `red`, los caminos de `a_pie.json`.
 * Las cotas van en mm del plano y el giro, en grados desde su eje Y.
 */
export function plantilla(modelo, fichas, instaladas, red, historiales) {
  const { unidades } = modelo;
  const nodo = unidades.map((u) => red.maquinas.indexOf(u.maquina));
  const enPlano = (j, [x, y, giro]) => {
    const { x_m, y_m, giro_grados } = instaladas[j];
    return [...delCuerpo([x_m * 1000, y_m * 1000, giro_grados], [-x, y, 0]).slice(0, 2), giro + giro_grados];
  };
  const personas = new Map();
  unidades.forEach((u, j) => {
    for (const e of historiales.get(clave(u)) ?? [])
      if (e.tipo === "fases" && e.persona != null) {
        const k = u.grupo + "/" + e.persona;
        if (!personas.has(k)) personas.set(k, []);
        personas.get(k).push({ j, e });
      }
  });
  const gente = [...personas].map(([nombre, tareas], i) => ({
    nombre,
    aparte: APARTE_MM[i % APARTE_MM.length],
    tareas: tareas.sort((a, b) => a.e.inicio_s - b.e.inicio_s),
    huecos: new Map(),
  }));

  const sitio = ({ j, e }, t) =>
    enPlano(j, sitioEn(modelo, fichas[instaladas[j].modelo], historiales.get(clave(unidades[j])), t, e));
  const esperar = (j, [x, y]) => {
    const { operario_mm, puesto } = fichas[instaladas[j].modelo];
    const [ox, oy] = puesto.espera_mm ?? operario_mm;
    return enPlano(j, [ox + x, oy + y, 0]);
  };
  // Vueltas que da al equipo desde el acceso del puesto hasta donde trabaja.
  const rodeo = (j) => (fichas[instaladas[j].modelo].puesto.rodeo_mm ?? []).map((p) => enPlano(j, [...p, 0]));
  // La red llega al borde de la máquina. Con un pórtico delante, se entra por fuera de su cuna.
  const acceso = (j) =>
    fichas[instaladas[j].modelo].puesto.espera_mm
      ? esperar(j, [0, APARTE_MM[0][1]]).slice(0, 2)
      : red.nodos[nodo[j]].map((v) => v * 1000);
  // Esquinas del camino entre dos puestos, con sus accesos.
  function esquinas(a, b) {
    const puntos = [acceso(a)];
    for (let n = nodo[a]; (n = red.siguiente[nodo[b]][n]) !== nodo[b]; ) puntos.push(red.nodos[n].map((v) => v * 1000));
    return [...puntos, acceso(b)];
  }
  function tramo(desde_s, hasta_s, puntos) {
    const acumulado = [0];
    for (let i = 1; i < puntos.length; i++) acumulado.push(acumulado[i - 1] + distancia(puntos[i - 1], puntos[i]));
    return { desde_s, hasta_s, puntos, acumulado, largo: acumulado.at(-1) };
  }
  // Tramos andados en el hueco que sigue a la tarea `k`. Antes de la primera tarea, `k` es -1.
  function hueco(persona, k) {
    if (persona.huecos.has(k)) return persona.huecos.get(k);
    const [antes, luego] = [persona.tareas[k], persona.tareas[k + 1]];
    const tramos = [];
    const andar = (inicio_s, puntos) => {
      const x = tramo(inicio_s, 0, puntos);
      x.hasta_s = inicio_s + x.largo / ANDAR_MM_S;
      tramos.push(x);
    };
    const llegar = (fin_s, puntos, sale_s) => {
      const x = tramo(0, fin_s, puntos);
      x.desde_s = Math.max(sale_s, fin_s - x.largo / ANDAR_MM_S);
      tramos.push(x);
    };
    const de = antes && sitio(antes, antes.e.fin_s - 1e-3),
      hasta = luego && sitio(luego, luego.e.inicio_s);
    if (!antes) llegar(luego.e.inicio_s, [esperar(luego.j, persona.aparte), ...rodeo(luego.j), hasta], -Infinity);
    else if (!luego) andar(antes.e.fin_s, [de, ...rodeo(antes.j).reverse(), esperar(antes.j, persona.aparte)]);
    else {
      const mismo = antes.j === luego.j,
        aparte = esperar(antes.j, persona.aparte),
        ida = [de, ...rodeo(antes.j).reverse(), aparte],
        vuelta = [aparte, ...rodeo(antes.j), hasta],
        // El motor cobra el camino justo antes de empezar: sale al acabar o cuando la llaman.
        sale_s = mismo
          ? luego.e.inicio_s - tramo(0, 0, vuelta).largo / ANDAR_MM_S
          : Math.max(antes.e.fin_s, luego.e.solicitud_s);
      const espera = sale_s - antes.e.fin_s - tramo(0, 0, ida).largo / ANDAR_MM_S > ESPERA_MINIMA_S;
      if (espera) andar(antes.e.fin_s, ida);
      const desde = espera ? aparte : de;
      if (mismo) llegar(luego.e.inicio_s, espera ? vuelta : [de, hasta], antes.e.fin_s);
      else {
        const directo = [desde, hasta],
          entero = [
            desde,
            ...(espera ? [] : rodeo(antes.j).reverse()),
            ...esquinas(antes.j, luego.j),
            ...rodeo(luego.j),
            hasta,
          ],
          puede = tramo(0, 0, entero).largo <= MAXIMO_MM_S * (luego.e.inicio_s - sale_s);
        // Entre puestos contiguos no hace falta salir al pasillo.
        tramos.push(tramo(sale_s, luego.e.inicio_s, puede ? entero : directo));
        tramos.at(-1).destino = luego.j;
      }
    }
    const plan = { tramos, quieto: de ?? tramos[0].puntos[0] };
    persona.huecos.set(k, plan);
    return plan;
  }

  // Punto del camino a `s` mm de su origen. El cuerpo mira hacia donde va y al llegar se vuelve hacia su sitio.
  function punto({ puntos, acumulado }, s) {
    const i = Math.min(puntos.length - 1, Math.max(1, cuantos(acumulado, (v) => v < s)));
    const largo = acumulado[i] - acumulado[i - 1];
    return pasoCorto(puntos[i - 1].slice(0, 2), puntos[i].slice(0, 2), largo ? (s - acumulado[i - 1]) / largo : 1);
  }
  const giroCorto = (a, b, u) => a + (((((b - a) % 360) + 540) % 360) - 180) * u;
  function enCamino(x, s) {
    const [atras, delante] = [punto(x, Math.max(0, s - 250)), punto(x, Math.min(x.largo, s + 250))];
    const rumbo = (Math.atan2(atras[0] - delante[0], delante[1] - atras[1]) * 180) / Math.PI;
    const cerca = Math.min(400, x.largo / 2) || 1;
    const giro =
      s < cerca
        ? giroCorto(x.puntos[0][2], rumbo, s / cerca)
        : giroCorto(rumbo, x.puntos.at(-1)[2], Math.max(0, 1 - (x.largo - s) / cerca));
    return [...punto(x, s), giro];
  }
  function postura(x, t, zancada) {
    const u = Math.max(0, Math.min(1, (t - x.desde_s) / (x.hasta_s - x.desde_s)));
    const sitio = enCamino(x, u * x.largo);
    if (!zancada) return de_pie(sitio);
    const pies = apoyos(Math.max(2, Math.round(x.largo / ZANCADA_MM)), u, (f, lado) =>
      pisar(enCamino(x, f * x.largo), lado),
    );
    const g = (sitio[2] * Math.PI) / 180;
    // Cada brazo acompaña al pie contrario.
    const adelanta = pies.map((p) => (sitio[0] - p[0]) * Math.sin(g) + (p[1] - sitio[1]) * Math.cos(g));
    return {
      sitio,
      pies,
      manos: [235, -235].map((lado, i) => delCuerpo(sitio, [lado, 60 + 0.5 * adelanta[1 - i], 840])),
    };
  }
  const de_pie = (sitio) => ({
    sitio,
    pies: [1, -1].map((lado) => pisar(sitio, lado)),
    manos: [235, -235].map((lado) => delCuerpo(sitio, [lado, 70, 830])),
  });

  /**
   * Personas sin tarea en el instante t. `destino` es la unidad a la que van.
   * Si el viaje exige correr, no hay postura: la figura vuelve a verse en su destino.
   */
  return (t, zancada = true) =>
    gente.flatMap((persona) => {
      const k = cuantos(persona.tareas, ({ e }) => e.inicio_s <= t) - 1;
      if (k >= 0 && t < persona.tareas[k].e.fin_s) return [];
      const { tramos, quieto } = hueco(persona, k);
      const x = tramos.findLast((y) => y.desde_s <= t);
      const nombre = persona.nombre;
      if (!x) return [{ nombre, postura: de_pie(quieto) }];
      if (t >= x.hasta_s) return [{ nombre, postura: de_pie(x.puntos.at(-1)) }];
      const corre = x.largo > MAXIMO_MM_S * (x.hasta_s - x.desde_s) * (1 + 1e-9);
      return [{ nombre, destino: x.destino, postura: corre ? null : postura(x, t, zancada) }];
    });
}
