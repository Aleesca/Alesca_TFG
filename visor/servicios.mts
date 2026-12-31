import type { Familia, Metros, Milimetros, Segundos } from "./datos.mjs";
import type { Agenda, Carro, Rato } from "./agenda.mjs";
import type { Red } from "./andar.mjs";
import type { Fichas } from "./maquinas.mjs";
import type { Planta } from "./proceso.mjs";
import type { Zona } from "./recintos.mjs";
import type { Turno } from "./turno.mjs";
import type { trafico } from "./vehiculos.mjs";
interface Campo { ve(centro: T.Vector3, radio: number): boolean; detalle(donde: { centro: T.Vector3; tam: T.Vector3 }): boolean }
interface Entorno {
  modelo: Planta; fichas: Fichas; maquinas: Record<string, T.Object3D>; a_pie: Red;
  puestos: { modelo: string; x_m: Metros; y_m: Metros; giro_grados: number }[]; origen(x: Metros, y: Metros): T.Vector3;
}
/** Muestra en su sitio: familia y centro [x, y, z, giro], en mm del plano. */
type Muestra = [Familia, number[]];
// Los tres recintos de apoyo en marcha: su personal, los equipos que se mueven y las muestras y contenedores que pasan por ellos.
import * as T from "three";
import { CARRO_MM, PLANTILLA, agendas, conduce, ladoCMM, ratoEn } from "./agenda.mjs";
import { andando, de_pie, distancia, giroCorto } from "./andar.mjs";
import { caja, modelo as esquema, tubo } from "./esquemas.mjs";
import { GESTOS, type Pose, lleva, posar, suave, traslado } from "./gestos.mjs";
import { type Mallas, QUIETA, colocar, enPuesto, lote, nombrar, serie } from "./lotes.mjs";
import { COLOR } from "./nombres.mjs";
import { figura, personaje } from "./personajes.mjs";
import { AGARRES, agarres, delCuerpo, entreAgarres, esqueleto, pasoCorto, pasos } from "./personas.mjs";
import { entrada } from "./pieza.mjs";
import { posesDe } from "./poses.mjs";
import { CABINAS_MM, CARROS_CMM_MM, CIRCUITOS, CMM_MM, EN_ESTANTE, KNOLL_MM, MUESTRAS_MM, PLAZAS_MM, SUELTAS_MM, dibujar, recintos } from "./recintos.mjs";
import { cuantos } from "./turno.mjs";

const MEDIO_MM: Record<Familia, Milimetros> = { CUL: 285, TAP: 285, CIG: 330 };
const RECOGIDA_S = 2700; // tras volver lleno, el contenedor se vacía en este tiempo
const VACIO = 0.05,
  LLENO = 0.95;
const utiles = () =>
  esquema({
    "Llave fija": [caja([-7, -90, -4], [7, 90, 4], 0x8d979e), caja([-17, 85, -5], [-6, 118, 5], 0x8d979e), caja([6, 85, -5], [17, 118, 5], 0x8d979e), tubo([0, -92, -5], [0, -92, 5], 17, 0x8d979e)],
    Tableta: [caja([-190, -10, -10], [10, 135, 2], 0x252b31), caja([-178, 2, 2], [-2, 123, 4], 0x9fd0e6)],
    Refractómetro: [tubo([0, -70, 0], [0, 60, 0], 14, 0x252b31), tubo([0, 60, 0], [0, 95, 0], 18, 0xf2b632, 12), caja([-12, 40, 12], [12, 88, 18], 0x7fb6d6)],
  });
const pose = ([x, y, z = 0, giro = 0]: number[]) => new T.Matrix4().makeRotationZ((giro * Math.PI) / 180).setPosition(x, y, z).toArray();
const UNO = new T.Matrix4();
const ZONAS = Object.keys(recintos) as Zona[];

export function servicios(grupo: T.Object3D, { modelo, fichas, maquinas, a_pie, puestos, origen }: Entorno) {
  const enPlano = new T.Matrix4().setPosition(origen(0, 0));
  const suelo = enPuesto(enPlano, QUIETA);
  const salas = Object.fromEntries(ZONAS.map((zona) => {
    const { x_m, y_m } = modelo.plano.elementos.find((e) => e.id === zona)!,
      { nombre, ancho, fondo } = recintos[zona];
    const l = lote(grupo, dibujar(zona), 1),
      piso = enPuesto(new T.Matrix4().setPosition(origen(x_m, y_m)), QUIETA);
    l.duenos[0] = ["Servicios técnicos", nombre];
    for (const mallas of l.nodos.values()) colocar(mallas, 0, piso, QUIETA, l.paso);
    return [zona, {
      ...l, piso,
      mm: ([x, y, ...resto]: number[]) => [x_m * 1000 + x, y_m * 1000 + y, ...resto],
      /** Coloca un nodo en unas cotas de la sala. */
      pon: (nodo: string, matriz: number[] | null) => colocar(l.nodos.get(nodo)!, 0, piso, matriz, l.paso),
      donde: { centro: origen(x_m + ancho / 2000, y_m + fondo / 2000).setY(1.3), tam: new T.Vector3(ancho / 1000, 2.6, fondo / 1000) },
    }];
  })) as Record<Zona, ReturnType<typeof lote> & { piso: T.Matrix4; mm(p: number[]): number[]; pon(nodo: string, m: number[] | null): void; donde: { centro: T.Vector3; tam: T.Vector3 } }>;
  const [labo, taller, humedo] = [salas["SUP-03"], salas["SUP-04"], salas["SUP-05-06"]];

  // Equipos con CAD: uno o varios iguales en sitios fijos de una sala.
  function equipos(id: string, sala: typeof labo, sitios: [string, number[]][]) {
    const l = lote(grupo, maquinas[id], sitios.length);
    const suelos = sitios.map(([, p]) => sala.piso.clone().multiply(new T.Matrix4().fromArray(pose(p))));
    sitios.forEach(([nombre], i) => {
      l.duenos[i] = [...sala.duenos[0], nombre];
      for (const mallas of l.nodos.values()) colocar(mallas, i, suelos[i], QUIETA, l.paso);
    });
    return (i: number, poses: Record<string, number[] | null>) => {
      for (const [nodo, m] of Object.entries(poses)) colocar(l.nodos.get(nodo)!, i, suelos[i], m, l.paso);
    };
  }
  const cmm = equipos("zeiss-contura-7106", labo, [["ZEISS CONTURA 7/10/6", CMM_MM]]);
  const cabinas = equipos("pall-pccl", labo, [["Pall PCCL de aluminio", CABINAS_MM.Al], ["Pall PCCL de acero", CABINAS_MM.Fe]]);
  const centrifugas = equipos("knoll-ca-100", humedo, CIRCUITOS.map(({ nombre, x }) => ["KNOLL CA 100 de " + nombre.toLowerCase(), [x + KNOLL_MM[0], KNOLL_MM[1]]]));

  // Muestras: las fijas de las estanterías y, detrás, las que se mueven.
  const EN_MARCHA = 9;
  const metal = new T.MeshStandardMaterial({ color: COLOR.final, roughness: 0.42, metalness: 0.55 });
  const muestras = Object.fromEntries((["CUL", "TAP", "CIG"] as Familia[]).map((familia) => {
    const fijas = EN_ESTANTE.flatMap(([f, p]) => (f === familia ? [labo.mm(p)] : []));
    const solido = modelo.piezas[familia];
    const mallas = serie(grupo, [{ geometry: entrada(solido, solido.vertices), material: metal }], fijas.length + EN_MARCHA);
    nombrar(mallas, (i) => ["Servicios técnicos", "Muestras", `${familia} ${i + 1}`]);
    fijas.forEach((p, i) => colocar(mallas, i, suelo, pose(p), UNO));
    return [familia, { mallas, fijas: fijas.length }];
  })) as Record<Familia, { mallas: Mallas; fijas: number }>;

  const gente = PLANTILLA.map(({ nombre, ropa }, i) => {
    const suyo = personaje(ropa, i);
    return { ...suyo, poner: figura(grupo, suyo, ["Personal", nombre]) };
  });
  const util = lote(grupo, utiles(), PLANTILLA.length);
  util.duenos.push(...PLANTILLA.map(({ nombre }) => ["Personal", nombre + " · útil"]));
  const llevado: (string | undefined)[] = [];

  const deTurno = new WeakMap<Turno, ReturnType<typeof preparar>>();
  function preparar(turno: Turno, vehiculos: ReturnType<typeof trafico>) {
    const lista = agendas(modelo, fichas, puestos, a_pie, turno, vehiculos);
    const de = (nombre: string) => lista.find((a) => a.nombre === nombre)!;
    const ratos = de("Técnico de laboratorio").ratos;
    const con = (...actos: string[]) => ratos.filter((r) => actos.includes(r.acto));
    return {
      lista, de,
      // La mesa queda libre al retirar la pieza anterior.
      medidas: con("carga_cmm").map((r) => ({ ...r, libre_s: ratos.find((x) => x.acto === "descarga_cmm" && x.e === r.e)?.hasta_s ?? r.desde_s })),
      lados: Object.fromEntries((["delante", "detras"] as const).map((lado) => [lado, con("carga_cmm", "descarga_cmm").filter((r) => ladoCMM(r.previa ?? r.e!.familia) === lado)])),
      rugosidades: con("rugosidad"),
      enjuagues: Object.fromEntries((["Al", "Fe"] as const).map((m) => [m, con("enjuaga").filter((r) => r.e!.equipo!.endsWith(m))])),
      estante: con("deja_muestra", "toma_estante"),
      recogidas: con("toma_muestra", "deja_muestra"),
      viajes: de("Conductor de residuos").ratos.flatMap((r) => r.viaje ?? []),
    };
  }
  type Plan = ReturnType<typeof preparar>;

  const parte = (r: Rato, t: Segundos) => Math.min(1, Math.max(0, (t - r.desde_s) / (r.hasta_s - r.desde_s)));
  /** Último y siguiente de una lista de ratos. Entre los dos, a medio camino, se renueva lo que hay a mano. */
  function alrededor(ratos: Rato[], t: Segundos) {
    const i = cuantos(ratos, (r) => r.desde_s <= t) - 1,
      [r, luego] = [ratos[i] as Rato | undefined, ratos[i + 1] as Rato | undefined];
    return { r, luego, nuevo: Boolean(luego && (!r || (t > r.hasta_s && t > (r.hasta_s + luego.desde_s) / 2))) };
  }

  // Pasos de una muestra de un sitio a otro, en mm del plano. Los usan la persona y la pieza.
  const { CMM, bandeja, estante, extraccion, rugosimetro } = MUESTRAS_MM;
  const apoyo = (f: Familia, [x, y, z]: number[]) => labo.mm([x, y, z + { CUL: 40, TAP: 42, CIG: 80 }[f]]);
  const enCarroCMM = (f: Familia, nueva: boolean) => {
    const [x, y, giro] = CARROS_CMM_MM[ladoCMM(f)];
    return [...apoyo(f, [x + (nueva ? -145 : 145), y, 860]), giro];
  };
  const enCMM = (f: Familia) => [...labo.mm(CMM[f]), ladoCMM(f) === "detras" ? 180 : 0];
  function movida(r: Rato, t: Segundos): (Pose & { pieza: number[]; familia: Familia }) | null {
    const u = parte(r, t),
      { sitio } = r.en;
    const con = (familia: Familia, x: Pose & { pieza: number[] }) => ({ ...x, familia });
    if (r.acto === "carga_cmm") {
      const f = r.e!.familia;
      return con(f, traslado(u, sitio, enCarroCMM(f, true), en("cmm_" + ladoCMM(f)), enCMM(f), MEDIO_MM[f]));
    }
    if (r.acto === "descarga_cmm") {
      const f = r.previa!;
      return con(f, traslado(u, sitio, enCMM(f), en("carro_" + ladoCMM(f)), enCarroCMM(f, false), MEDIO_MM[f]));
    }
    if (r.acto === "rugosidad") {
      const f = r.e!.familia,
        [a, b] = [bandeja, rugosimetro].map((p) => apoyo(f, p)),
        ante = en("rugosidad");
      if (u < 0.3) return con(f, traslado(u / 0.3, sitio, a, ante, b, MEDIO_MM[f]));
      if (u > 0.72) return con(f, traslado((u - 0.72) / 0.28, ante, b, sitio, a, MEDIO_MM[f]));
      return con(f, { ...posar(ante, GESTOS.manipula(t, 850), suave(Math.min(u - 0.3, 0.72 - u) / 0.05)), pieza: b });
    }
    const f = r.e!.familia,
      hueco = apoyo(f, estante);
    if (r.acto === "deja_muestra") return con(f, traslado(u, sitio, enCarro(f, delante(sitio)), en("estante"), hueco, MEDIO_MM[f]));
    // Acaba con la pieza en brazos.
    if (r.acto === "toma_estante") return con(f, traslado(0.5 * u, sitio, hueco, sitio, hueco, MEDIO_MM[f]));
    if (r.acto === "toma_muestra") {
      const [x, y] = delCuerpo(sitio, [0, 620, 0]);
      const anteCarro = [...delCuerpo(sitio, [150, -50, 0]).slice(0, 2), sitio[2] + 80];
      const deja = con(f, traslado(Math.min(1, u / 0.8), sitio, [x, y, 1000], anteCarro, enCarro(f, juntoA(sitio)), MEDIO_MM[f]));
      if (u <= 0.8) return deja;
      const v = (u - 0.8) / 0.2, aqui = pasoCorto(anteCarro, sitio, suave(v));
      return { ...deja, ...de_pie(aqui), pies: pasos(anteCarro, sitio, suave(v)), mira: undefined };
    }
    return null;
  }
  const en = (nombre: string) => labo.mm(recintos["SUP-03"].lugares[nombre].sitio);

  // Carros con ruedas. En reposo quedan en su plaza o, junto a una máquina, al lado de quien trabaja.
  const enCarro = (f: Familia, [x, y, giro]: number[]) => [x, y, 872 + { CUL: 40, TAP: 42, CIG: 80 }[f], giro];
  const delante = (sitio: number[]) => [...delCuerpo(sitio, [0, CARRO_MM, 0]).slice(0, 2), sitio[2]];
  const juntoA = (sitio: number[], lado = 1) => [...delCuerpo(sitio, [lado * 900, -300, 0]).slice(0, 2), sitio[2] + lado * 90];
  const enReposo = ({ en }: Rato) => (en.zona ? delante(en.sitio) : juntoA(en.sitio, en.lado));
  const CASAS: [Carro, string, number[]][] = [
    ["Carro de muestras", "Técnico de laboratorio", en("carro")],
    ["Carro de mantenimiento 1", "Mecánico", taller.mm(recintos["SUP-04"].lugares.carro_1.sitio)],
    ["Carro de mantenimiento 2", "Polivalente 1", taller.mm(recintos["SUP-04"].lugares.carro_2.sitio)],
  ];
  /** Cuánto lleva cogido el carro quien anda con él: sale de su reposo y vuelve a él en segundo y medio. */
  function empuje({ ratos }: Agenda, i: number, t: Segundos) {
    const { con } = ratos[i];
    let [a, b] = [i, i];
    while (ratos[a - 1]?.con === con) a--;
    while (ratos[b + 1]?.con === con) b++;
    return { a, k: suave(Math.min(t - ratos[a].desde_s, ratos[b].hasta_s - t) / 1.5), final: (t - ratos[a].desde_s) > (ratos[b].hasta_s - t), b };
  }
  function carro(agenda: Agenda, nombre: Carro, casa: number[], t: Segundos, sitio: number[]) {
    const { ratos } = agenda;
    let i = Math.max(0, cuantos(ratos, (r) => r.desde_s <= t) - 1);
    if (ratos[i].con === nombre) {
      const { a, b, k, final } = empuje(agenda, i, t);
      let antes = a - 1;
      while (antes >= 0 && ratos[antes].con !== nombre) antes--;
      const reposo = final ? enReposo(ratos[b]) : antes < 0 ? delante(casa) : enReposo(ratos[antes]);
      const [q, r] = [reposo, delante(sitio)];
      // Gira por el lado corto.
      return pasoCorto([q[0], q[1], giroCorto(r[2], q[2], 1)], r, k);
    }
    while (i >= 0 && ratos[i].con !== nombre) i--;
    return i < 0 ? delante(casa) : enReposo(ratos[i]);
  }

  /** Postura de una persona en un instante, con lo que lleva en la mano. */
  function postura(agenda: Agenda, r: Rato, t: Segundos, zancada: boolean): Partial<Pose> & Omit<Pose, "agarre"> & { util?: [string, number] } {
    if (r.viaje) {
      const { persona, pose: suya } = conduce(r.viaje, t, zancada);
      const timon = delCuerpo(suya, [0, -1200, 1095]);
      const vuelto = Math.max(0, Math.cos(((persona.sitio[2] - suya[2]) * Math.PI) / 180));
      const lado = delCuerpo(suya, [110, -1200, 1095]), otro = delCuerpo(suya, [-110, -1200, 1095]);
      // Al tirar basta la mano derecha. Al maniobrar van las dos.
      return { ...persona, manos: [pasoCorto(persona.manos[0], lado, vuelto), pasoCorto(timon, otro, vuelto)], agarre: [entreAgarres(AGARRES.suelta, AGARRES.agarra, vuelto), AGARRES.agarra] };
    }
    if (r.tramo || r.gira) {
      const anda = r.tramo ? andando(r.tramo, t, zancada) : volverse(r, t);
      if (r.lleva) return lleva(anda, MEDIO_MM[r.lleva]);
      if (!r.con) return anda;
      const { k } = empuje(agenda, Math.max(0, cuantos(agenda.ratos, (x) => x.desde_s <= t) - 1), t);
      return { ...anda, manos: [1, -1].map((l, i) => pasoCorto(anda.manos[i], delCuerpo(anda.sitio, [l * 170, 400, 960]), k)), agarre: [1, 2].map(() => entreAgarres(AGARRES.suelta, AGARRES.agarra, k)) };
    }
    if (!(r.acto in GESTOS)) return movida(r, t)!;
    const { alto, h = 900 } = r.en.lugar ?? {};
    const desde = t - r.desde_s;
    if (r.lleva || (r.acto === "enjuaga" && desde < 9)) {
      const f = r.e!.familia, m = metalDe(r), b = apoyo(f, extraccion[m]).with(2, apoyo(f, extraccion[m])[2] - { CUL: 40, TAP: 42, CIG: 80 }[f]);
      return traslado(0.5 + desde / 18, r.en.sitio, b, r.en.sitio, b, MEDIO_MM[f]);
    }
    const k = suave(Math.min(desde, r.hasta_s - t) / (alto ? 1.8 : 1.2));
    const g = GESTOS[r.acto](t, h);
    return { ...posar(r.en.sitio, g, k, alto, alto ? r.en.llega : undefined), util: k > 0.6 ? g.util : undefined };
  }
  const metalDe = (r: Rato) => (r.e!.equipo!.endsWith("Al") ? "Al" : "Fe");

  function volverse(r: Rato, t: Segundos) {
    const [de, a] = r.gira!, u = parte(r, t);
    // Por el lado corto.
    const hasta = a.with(2, giroCorto(de[2], a[2], 1));
    return { ...de_pie(pasoCorto(de, hasta, suave(u))), pies: pasos(de, hasta, suave(u)) };
  }

  /** Muestras que no están fijas en una estantería. */
  function enMarcha(plan: Plan, t: Segundos, sitioTecnico: number[]): Muestra[] {
    const lista: Muestra[] = [];
    const tecnico = plan.de("Técnico de laboratorio"),
      ahora = ratoEn(tecnico, t);
    const mueve = !(ahora.acto in GESTOS) && !ahora.tramo && !ahora.gira ? movida(ahora, t) : null;
    if (mueve) lista.push([mueve.familia, mueve.pieza]);
    if (ahora.lleva) lista.push([ahora.lleva, lleva(de_pie(sitioTecnico), 0).pieza]);
    // Mesa de la máquina de medir: la última cargada, hasta que se retira.
    const carga = plan.medidas[cuantos(plan.medidas, (r) => r.hasta_s <= t) - 1];
    if (carga && !(plan.lados.delante.concat(plan.lados.detras).some((r) => r.acto === "descarga_cmm" && r.desde_s <= t && r.desde_s >= carga.hasta_s)))
      lista.push([carga.e!.familia, enCMM(carga.e!.familia)]);
    // Carros fijos: la que espera y la retirada.
    for (const ratos of Object.values(plan.lados)) {
      const { r, luego, nuevo } = alrededor(ratos, t);
      const siguiente = ratos.find((x) => x.acto === "carga_cmm" && x.desde_s > t);
      if (r?.acto === "descarga_cmm" && t >= r.hasta_s && !nuevo) lista.push([r.previa!, enCarroCMM(r.previa!, false)]);
      if (siguiente && (nuevo || luego !== siguiente || r?.acto === "descarga_cmm")) lista.push([siguiente.e!.familia, enCarroCMM(siguiente.e!.familia, true)]);
    }
    const suelta = (ratos: Rato[], donde: number[]) => {
      const { r, luego, nuevo } = alrededor(ratos, t);
      const cual = nuevo ? luego : r && t >= r.hasta_s ? r : undefined;
      if (cual) lista.push([cual.e!.familia, apoyo(cual.e!.familia, donde)]);
    };
    suelta(plan.rugosidades, bandeja);
    for (const m of ["Al", "Fe"] as const) {
      const { r, nuevo } = alrededor(plan.enjuagues[m], t);
      if (!r || nuevo) continue;
      const f = r.e!.familia, sitio = extraccion[m];
      const x = r === ahora && t - r.desde_s < 9 ? traslado(0.5 + (t - r.desde_s) / 18, r.en.sitio, labo.mm(sitio), r.en.sitio, labo.mm(sitio), 0).pieza : labo.mm(sitio);
      lista.push([f, x]);
    }
    // La muestra recogida viaja en el carro hasta que se deja en el estante.
    const { r: recogida } = alrededor(plan.recogidas, t);
    if (recogida?.acto === "toma_muestra" && t >= recogida.hasta_s)
      lista.push([recogida.e!.familia, enCarro(recogida.e!.familia, carro(tecnico, "Carro de muestras", en("carro"), t, sitioTecnico))]);
    {
      const { r, luego, nuevo } = alrededor(plan.estante, t);
      const cual = nuevo ? (luego!.acto === "toma_estante" ? luego : undefined) : r?.acto === "deja_muestra" && t >= r.hasta_s ? r : undefined;
      if (cual) lista.push([cual.e!.familia, apoyo(cual.e!.familia, estante)]);
    }
    return lista;
  }

  // La máquina de medir palpa puntos de la pieza cargada hasta que acaba el ensayo.
  const PALPA_S = 3.4,
    PUNTA = [486, 720, 1088]; // punta del palpador en el CAD
  function palpado(plan: Plan, t: Segundos) {
    const indice = cuantos(plan.medidas, (x) => x.libre_s <= t) - 1;
    // El puente deja libre el lado por el que se carga y se retira cada pieza.
    const aparca = (f: Familia) => ({ puente_y: ladoCMM(f) === "detras" ? -560 : 640, carro_x: 0, pinola_z: 180 });
    const r = plan.medidas[indice];
    if (!r) return aparca("CUL");
    const { familia, fin_s } = r.e!;
    const reposo = aparca(familia), previo = plan.medidas[indice - 1] ? aparca(plan.medidas[indice - 1].e!.familia) : reposo;
    if (t < r.hasta_s) return { ...reposo, puente_y: previo.puente_y + (reposo.puente_y - previo.puente_y) * suave((t - r.libre_s) / 5) };
    const desde = r.hasta_s + 4,
      n = Math.floor((fin_s - desde) / PALPA_S);
    const centro = CMM[familia], alto = { CUL: 40, TAP: 42, CIG: 70 }[familia];
    const punto = (i: number) => {
      if (i < 0 || i >= n) return reposo;
      const [x, y] = [((i * 211) % 440) - 220, ((i * 97) % 180) - 90].map((v, k) => (familia === "CIG" && k ? v * 0.35 : v));
      return { puente_y: centro[1] - CMM_MM[1] + y - PUNTA[1], carro_x: centro[0] - CMM_MM[0] + x - PUNTA[0], pinola_z: centro[2] + alto - PUNTA[2] };
    };
    const x = (t - desde) / PALPA_S,
      i = Math.floor(x),
      u = x - i,
      [a, b] = [punto(i - 1), punto(i)];
    const k = suave((u - 0.15) / 0.5),
      sube = 60 * (suave(u / 0.15) - suave((u - 0.65) / 0.2));
    const entre = (c: "puente_y" | "carro_x" | "pinola_z") => a[c] + (b[c] - a[c]) * k;
    return { puente_y: entre("puente_y"), carro_x: entre("carro_x"), pinola_z: entre("pinola_z") + sube };
  }

  function moverLaboratorio(plan: Plan, t: Segundos) {
    cmm(0, posesDe(fichas["zeiss-contura-7106"], palpado(plan, t)));
    (["Al", "Fe"] as const).forEach((m, i) => {
      const r = ratoEn(plan.de("Técnico de laboratorio"), t);
      const abre = r.acto === "enjuaga" && metalDe(r) === m ? suave(Math.min(t - r.desde_s + 2, r.hasta_s - t) / 2) : 0;
      cabinas(i, { "Frente transparente": pose([0, 0, 380 * abre]) });
    });
  }
  function moverTaller(plan: Plan, t: Segundos) {
    const { columna, herramienta, portabrocas, preparadas } = SUELTAS_MM;
    const [mide, taladra] = ["Técnico de utillaje", "Polivalente 1"].map((n) => ratoEn(plan.de(n), t));
    const k = (r: Rato, acto: string, lugar: string) => (r.acto === acto && r.en.clave.endsWith("/" + lugar) ? suave(Math.min(t - r.desde_s, r.hasta_s - t) / 3) : 0);
    taller.pon("Columna de la preajustadora", pose(columna));
    taller.pon("Cámara de la preajustadora", pose([columna[0], columna[1], 1330 - k(mide, "manipula", "medida") * (150 + 90 * Math.sin(t / 7))]));
    taller.pon("Herramienta en preajuste", pose([...herramienta, k(mide, "manipula", "medida") * 40 * Math.sin(t / 5)]));
    taller.pon("Portabrocas", pose([portabrocas[0], portabrocas[1], portabrocas[2] - k(taladra, "taladra", "taladro") * 110 * (0.5 - 0.5 * Math.cos((t * Math.PI) / 3))]));
    taller.pon("Carro de herramientas preparadas", pose([preparadas[0], preparadas[1], 0, 90]));
  }
  function moverFluidos(plan: Plan, t: Segundos) {
    const ronda = ratoEn(plan.de("Polivalente 2"), t);
    CIRCUITOS.forEach(({ nombre, x }, i) => {
      const s = ronda.acto === "lodo" && ronda.en.clave.endsWith("/lodo_" + i) ? Math.min(t - ronda.desde_s, ronda.hasta_s - t) : 0;
      centrifugas(i, posesDe(fichas["knoll-ca-100"], { puerta: suave((s - 1) / 4), carro: suave((s - 5) / 4) }));
      const [a, b, c] = SUELTAS_MM.rollo;
      // La banda avanza a pasos cuando se colmata.
      const vueltas = Math.floor(t / 40 + i / 3) + suave(((t / 40 + i / 3) % 1) * 8);
      humedo.pon("Rollo de " + nombre.toLowerCase(), new T.Matrix4().makeRotationY(vueltas * 0.5).setPosition(x + a, b, c).toArray());
    });
    const viaje = ratoEn(plan.de("Conductor de residuos"), t).viaje;
    const { pose: suya, alza } = viaje ? conduce(viaje, t, false) : { pose: humedo.mm(recintos["SUP-05-06"].lugares.transpaleta.sitio), alza: 0 };
    const libre = viaje ? suya : [...delCuerpo(suya, [0, 1450, 0]).slice(0, 2), suya[2]];
    const enSala = ([x, y, giro]: number[], z: number) => pose([x - humedo.mm([0, 0])[0], y - humedo.mm([0, 0])[1], z, giro]);
    humedo.pon("Transpaleta", enSala(libre, 0));
    for (const [flujo, plazas] of Object.entries(PLAZAS_MM)) plazas.forEach((p, i) => {
      const suyos = plan.viajes.filter((v) => v.flujo === flujo && v.plaza === i);
      const lleno = suyos.some((v, k) => v.cambio_s <= t && t < Math.min(v.fin_s + RECOGIDA_S, suyos[k + 1]?.inicio_s ?? Infinity));
      const va = viaje && viaje.flujo === flujo && viaje.plaza === i && alza > 0;
      const z = va ? 80 * alza : 0;
      const m = va ? enSala(suya, z) : pose(p);
      humedo.pon(`Contenedor ${flujo} ${i + 1}`, m);
      const nivel = 0.7 * (lleno ? LLENO : VACIO);
      humedo.pon(`Viruta ${flujo} ${i + 1}`, new T.Matrix4().fromArray(m).multiply(new T.Matrix4().makeTranslation(0, 0, 130)).multiply(new T.Matrix4().makeScale(1, 1, nivel)).toArray());
    });
  }

  return {
    salas: Object.fromEntries(ZONAS.map((z) => [z, salas[z].donde])),
    preparar: (turno: Turno, vehiculos: ReturnType<typeof trafico>) => deTurno.get(turno) ?? deTurno.set(turno, preparar(turno, vehiculos)).get(turno)!,
    postura,
    enMarcha,
    /** Coloca las salas en el instante t y dice qué hace cada persona. */
    actualizar(turno: Turno, t: Segundos, zancada: boolean, campo: Campo | null | undefined, vehiculos: ReturnType<typeof trafico>) {
      const plan = this.preparar(turno, vehiculos);
      const sitios: number[][] = [];
      const tareas = plan.lista.map((agenda, i) => {
        const { nombre } = agenda;
        const r = ratoEn(agenda, t);
        const { util: enMano, ...suya } = postura(agenda, r, t, zancada);
        const huesos = esqueleto(suya, gente[i].cuerpo);
        const [nodo, mano] = enMano ?? [];
        if (nodo || llevado[i]) {
          const punto = nodo && agarres(huesos, suya.agarre)[mano!];
          for (const [n, mallas] of util.nodos)
            colocar(mallas, i, suelo, punto && n === nodo ? pose([punto.x * 1000, -punto.z * 1000, punto.y * 1000, suya.sitio[2]]) : null, util.paso);
        }
        llevado[i] = nodo;
        gente[i].poner(huesos.map((m) => m.premultiply(enPlano)), campo);
        sitios.push(suya.sitio);
        return { nombre, texto: r.texto, zona: r.en.zona ?? PLANTILLA[i].zona, sitio: suya.sitio };
      });
      const sitioDe = (nombre: string) => sitios[plan.lista.findIndex((a) => a.nombre === nombre)];
      for (const [nombre, quien, casa] of CASAS) {
        const [x, y, giro] = carro(plan.de(quien), nombre, casa, t, sitioDe(quien));
        const sala = nombre === "Carro de muestras" ? labo : taller,
          [ox, oy] = sala.mm([0, 0]);
        sala.pon(nombre, pose([x - ox, y - oy, 0, giro]));
      }
      const se_ve = (z: Zona) => !campo || campo.detalle(salas[z].donde);
      for (const zona of ZONAS)
        for (const { nodo, centro, corre } of recintos[zona].puertas) {
          const aqui = salas[zona].mm(centro);
          const abre = suave((2300 - Math.min(...sitios.map((s) => distancia(s, aqui)))) / 1000);
          const m = pose(corre.map((v) => v * abre));
          salas[zona].pon(nodo, m);
          const vidrio = "Vidrio de " + nodo.toLowerCase();
          if (salas[zona].nodos.has(vidrio)) salas[zona].pon(vidrio, m);
        }
      if (se_ve("SUP-03")) {
        moverLaboratorio(plan, t);
        const suyas = enMarcha(plan, t, sitioDe("Técnico de laboratorio"));
        for (const [familia, { mallas, fijas }] of Object.entries(muestras)) {
          const esta = suyas.filter(([f]) => f === familia);
          for (let i = 0; i < EN_MARCHA; i++) colocar(mallas, fijas + i, suelo, esta[i] ? pose(esta[i][1]) : null, UNO);
        }
      }
      if (se_ve("SUP-04")) moverTaller(plan, t);
      moverFluidos(plan, t);
      return tareas;
    },
  };
}
