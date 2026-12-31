import type { Camion, Metros, Movimiento, Segundos } from "./datos.mjs";
import type { enPatio } from "./patio.mjs";
type XY = Metros[];
interface Almacen { x_m: Metros; y_m: Metros; ancho_m: Metros; alto_m: Metros; pasillo_m: Metros; pares: number; columnas: number; niveles: number }
export interface Recinto {
  sitios: Record<string, number[]>; almacenes: Record<string, Almacen>; caja: Record<number, number[][]>;
  enganche_m: Metros; patio_z_m: Metros; nave_m: Metros[]; puertas: Record<string, Metros>;
  cierre: { barreras: Record<string, number[]>; pluma_m: number; isleta: number[]; garita: number[] };
  pilares: { centros: Record<string, XY>; seccion_m: XY }; rutas: Parameters<typeof enPatio>[1];
}
interface Datos extends Recinto {
  atraques: Record<string, Parameters<typeof enCaja>[0]>; camiones: Map<string, Camion>;
}
export interface Lugar { x: Metros; y: Metros; z: Metros; giro: number }
interface Acceso { acceso: XY; dentro: XY; almacen?: string; nave?: string; espera?: XY; giro: number }
export interface Frente extends Acceso, Lugar { mira: number; alcance: Metros }
export interface Pose extends Lugar { r: Metros; desfase?: number; suelto?: Lugar | null }
type Linea = (Pose & { t: Segundos })[];
interface Plan { lista: (Pose & { dura: Segundos })[]; pose: Pose; dura: Segundos }
export interface Unidad { clave: string; medio: string; unidad: string; movimientos: Movimiento[] }
// Agenda de las carretillas de almacén y muelle. La jornada fija cuándo toman y dejan cada bastidor. El camino, los
// giros y la elevación son ilustrativos y se ajustan a ese intervalo. Metros de nave y grados desde el eje X.
import { enCaja } from "./patio.mjs";
import { cuantos } from "./turno.mjs";

// Marcha, giro, elevación y alcance del mástil, y centro de la carga con el mástil recogido.
const EQUIPO: Record<string, { anda: number; gira: number; sube: number; alcanza: number; carga: number }> = {
  retractil: { anda: 2.4, gira: 70, sube: 0.45, alcanza: 0.35, carga: 0.95 },
  contrapesada: { anda: 2.2, gira: 70, sube: 0.35, alcanza: 0.35, carga: 1.585 },
};
const ALCANCE_M = 0.65; // carrera del mástil de la retráctil
const VIAJE_M = 0.15; // altura de la carga al andar
const HOLGURA_M = 0.1; // lo que se levanta sobre su apoyo
const SEPARA_M = 1.3; // retroceso de la contrapesada antes de girar con la carga
const DENTRO_PUERTA_M = 2.75; // gira entre la puerta y la primera calle de suelo
const PASO_M = EQUIPO.contrapesada.carga + 1.4; // del centro de un bastidor a quien pasa por delante con otro
const RETIRO_M = 5; // la retráctil espera apartada del hueco, que puede ser de entrega
const MARGEN_PASO_M = 2.6; // separación mínima entre centros al ceder el paso en pasillos

// Rampas de un cuarto de tramo para limitar la velocidad punta al ajustar la maniobra a la cita.
const suave = (u: number) => (u < 0.25 ? 2 * u * u : u > 0.75 ? 0.75 - 2 * (1 - u) ** 2 : u - 0.125) / 0.75;
const corto = (a: number, b: number) => ((((b - a) % 360) + 540) % 360) - 180;
const corto180 = (a: number) => ((((a % 180) + 270) % 180) - 90);

/** `atraques` da la pose del camión en cada puerta y `camiones`, la puerta, el flujo y las plazas de cada uno. */
export function carretillas({ sitios, almacenes, caja, enganche_m, atraques, camiones }: Datos) {
  const ejePasillo = (a: Almacen, k: number) => a.y_m + a.pasillo_m / 2 + (k - 1) * (a.pasillo_m + 2.6);
  const ys = (zona: string) => Object.entries(sitios).flatMap(([k, s]) => (k.startsWith(zona) ? [s[1]] : []));
  const xs = (zona: string) => Object.entries(sitios).flatMap(([k, s]) => (k.startsWith(zona) ? [s[0]] : []));
  // Ejes por los que la contrapesada va de una zona a otra: el pasillo central de OP-IN y el de OP-OUT.
  const eje: Record<string, number> = {
    IN: Math.max(...ys("LLENOS/")) + PASO_M,
    OUT: Math.min(...ys("PEDIDO-")) - PASO_M,
  };
  const borde = { vacios: Math.min(...xs("VACIOS/")) };

  /** Sitio de un bastidor quieto: un hueco, una calle de suelo o la caja de un camión atracado. */
  function lugar(nombre: string) {
    const [zona, id, k] = nombre.split("/");
    if (zona === "CAMION") {
      const { puerta, plazas } = camiones.get(id)!;
      return enCaja(atraques[puerta], caja[plazas][Number(k)], enganche_m);
    }
    const [x, y, z, giro] = sitios[nombre];
    return { x, y, z, giro };
  }
  // Por dónde se llega a un sitio, hacia dónde miran las horquillas y dónde queda la carretilla con la carga puesta.
  function frente(medio: string, nombre: string): Frente {
    const l = lugar(nombre);
    const [zona, k, lado] = nombre.split("/");
    if (medio === "retractil") {
      const a = almacenes[zona];
      const y = ejePasillo(a, Number(k)),
        sentido = lado === "N" ? 1 : -1;
      const entra = Math.abs(l.y - y) - EQUIPO.retractil.carga - ALCANCE_M;
      return { ...l, almacen: zona, acceso: [l.x, y], espera: [l.x + (l.x < a.x_m + a.ancho_m / 2 ? RETIRO_M : -RETIRO_M), y], mira: 90 * sentido, dentro: [l.x, y + sentido * entra], alcance: ALCANCE_M };
    }
    const c = EQUIPO.contrapesada.carga;
    const a = (mira: number, acceso: XY) => {
      const r = (mira * Math.PI) / 180;
      return { ...l, acceso, mira, dentro: [l.x - c * Math.cos(r), l.y - c * Math.sin(r)], alcance: 0 };
    };
    if (zona === "CAMION") return { ...a(180, [DENTRO_PUERTA_M, l.y]), nave: camiones.get(k)!.flujo };
    if (zona === "LLENOS") return { ...a(-90, [l.x, eje.IN]), nave: "IN" };
    if (zona === "VACIOS") return { ...a(0, [borde.vacios - PASO_M, l.y]), nave: "IN" };
    if (zona.startsWith("PEDIDO") || zona.startsWith("RETORNO")) return { ...a(90, [l.x, eje.OUT]), nave: "OUT" };
    return { ...a(-90, [l.x, l.y + c + SEPARA_M]), espera: [l.x, eje.OUT], nave: "OUT" };
  }
  function entre(medio: string, a: Acceso, b: Acceso, alt = 0) {
    if (medio === "retractil") {
      if (a.acceso[1] === b.acceso[1]) return [b.acceso];
      const { x_m, ancho_m, pasillo_m } = almacenes[b.almacen!];
      const extremos = [x_m + pasillo_m / 2, x_m + ancho_m - pasillo_m / 2];
      const orden = extremos.toSorted((p, q) => Math.abs(p - a.acceso[0]) + Math.abs(p - b.acceso[0]) - Math.abs(q - a.acceso[0]) - Math.abs(q - b.acceso[0]));
      const x = orden[alt % orden.length];
      return [[x, a.acceso[1]], [x, b.acceso[1]], b.acceso];
    }
    const y = eje[b.nave!];
    if (a.nave && b.nave && a.nave !== b.nave)
      return [[a.acceso[0], eje[a.nave!]], [DENTRO_PUERTA_M, eje[a.nave!]], [DENTRO_PUERTA_M, y], [b.acceso[0], y], b.acceso];
    return [[a.acceso[0], y], [b.acceso[0], y], b.acceso];
  }

  /** Plaza de estacionamiento propia de cada carretilla, fuera de las calles, las transferencias y los pasillos de AGV. */
  function estacionamiento(medio: string, unidad: string | null) {
    if (!unidad) return null;
    if (medio === "retractil") {
      const [almacen, num] = String(unidad).split("-");
      const a = almacenes[almacen];
      if (!a) return null;
      const pasillos = almacen === "ENT" ? [5] : [1, 3, 8];
      const k = pasillos[(Number(num) - 1) % pasillos.length];
      const y = ejePasillo(a, k);
      const x = a.x_m + 8 + Math.floor((Number(num) - 1) / pasillos.length) * 4;
      return { almacen, acceso: [x, y], dentro: [x, y], giro: 0 };
    }
    const k = Math.max(0, Number(unidad) - 1);
    const x = 42.5 + k * 2.5;
    return { nave: "OUT", acceso: [x, eje.OUT], dentro: [x, 65.0], giro: 90 };
  }

  // Cada paso lleva la pose de llegada y lo que tarda sin prisa.
  function pasos(medio: string, desde: Pose) {
    const v = EQUIPO[medio];
    const lista: Plan["lista"] = [];
    let p = desde;
    const paso = (cambio: Partial<Pose>, dura: Segundos) => dura > 1e-6 && lista.push({ ...(p = { ...p, ...cambio }), dura });
    const yo = {
      girar(giro: number) {
        const d = corto(p.giro, giro);
        paso({ giro: p.giro + d }, Math.abs(d) / v.gira);
        return yo;
      },
      andar(puntos: XY[]) {
        for (const [x, y] of puntos) {
          const d = Math.hypot(x - p.x, y - p.y);
          if (d < 1e-3) continue;
          let giro = (Math.atan2(y - p.y, x - p.x) * 180) / Math.PI;
          // Marcha atrás si así gira menos.
          if (Math.abs(corto(p.giro, giro)) > 90.1) giro += 180;
          yo.girar(giro);
          paso({ x, y }, d / v.anda + 1);
        }
        return yo;
      },
      elevar(z: Metros) {
        paso({ z }, Math.abs(z - p.z) / v.sube);
        return yo;
      },
      alcanzar(r: Metros) {
        paso({ r }, Math.abs(r - p.r) / v.alcanza);
        return yo;
      },
      carga(desfase: number, suelto: Lugar | null = null) {
        p = { ...p, desfase, suelto };
        return yo;
      },
      fin: () => ({ lista, pose: p, dura: lista.reduce((s, x) => s + x.dura, 0) }),
    };
    return yo;
  }
  type Ruta = ReturnType<typeof pasos>;
  const salir = (q: Ruta, f: Acceso) => q.alcanzar(0).andar([f.acceso]);
  const alto = (f: Frente) => Math.max(f.z + HOLGURA_M, VIAJE_M);

  /** Cuenta cuántas muestras interpoladas de `plan` desde `pose0` en `t0` con escala `escala` se acercan demasiado a `otras`. */
  function choques(plan: Plan, pose0: Pose, t0: Segundos, escala: number, otras: Linea[]) {
    if (!otras.length) return 0;
    let n = 0,
      t = t0,
      prev = pose0;
    for (const seg of plan.lista) {
      const dt = seg.dura * escala;
      const pasos = Math.max(1, Math.ceil(dt / 2));
      for (let i = 1; i <= pasos; i++) {
        const u = suave(i / pasos);
        const x = prev.x + (seg.x - prev.x) * u,
          y = prev.y + (seg.y - prev.y) * u;
        const ti = t + (dt * i) / pasos;
        for (const otra of otras) {
          const o = enLinea(otra, ti);
          if (Math.hypot(x - o.x, y - o.y) < MARGEN_PASO_M) {
            n++;
            break;
          }
        }
      }
      t += dt;
      prev = seg;
    }
    return n;
  }

  /** Poses con su hora para todos los movimientos de una carretilla. */
  function agenda(medio: string, movimientos: Pick<Movimiento, "origen" | "destino" | "toma_s" | "deja_s">[], unidad: string | null = null, otras: Linea[] = []) {
    const [{ origen }] = movimientos;
    const plaza = estacionamiento(medio, unidad);
    const indiceUnidad = Math.max(0, Number(String(unidad ?? "1").split("-").at(-1)!) - 1);
    const esperaCorta = (f: Acceso) => {
      if (medio === "retractil") {
        const a = almacenes[f.almacen!];
        const paso = RETIRO_M + indiceUnidad * 3.5;
        const dir = (f as Frente).x < a.x_m + a.ancho_m / 2 ? 1 : -1;
        return [(f as Frente).x + dir * paso, f.acceso[1]];
      }
      if (!f.espera) return null;
      return [f.espera[0] + (indiceUnidad - 1) * 3.5, f.espera[1]];
    };
    const inicio = plaza ? null : frente(medio, origen);
    let anterior: Acceso = plaza ?? inicio!;
    let pose: Pose = plaza
      ? { x: plaza!.dentro[0], y: plaza!.dentro[1], giro: plaza!.giro, z: 0, r: 0 }
      : { x: anterior.acceso[0], y: anterior.acceso[1], giro: inicio!.mira, z: 0, r: 0 };
    let libre_s = -Infinity;
    const irAPlaza = (p: Pose, f: Acceso) =>
      salir(pasos(medio, p), f)
        .elevar(0)
        .andar([...entre(medio, f, plaza!), plaza!.dentro])
        .girar(plaza!.giro)
        .fin();
    const apartar = (p: Pose, f: Acceso, espera = esperaCorta(f)) => salir(pasos(medio, p), f).elevar(0).andar(espera ? [espera] : []).fin();
    const elegirVia = (construir: (alt: number) => Plan, pose0: Pose, t0: Segundos, duraMax: Segundos, cabe = false) => {
      const p0 = construir(0);
      if (medio !== "retractil" || !otras.length) return p0;
      const e0 = cabe ? 1 : duraMax / p0.dura;
      const c0 = choques(p0, pose0, cabe ? t0 - p0.dura : t0, e0, otras);
      if (c0 === 0) return p0;
      const p1 = construir(1);
      if (cabe && p1.dura > duraMax) return p0;
      const e1 = cabe ? 1 : duraMax / p1.dura;
      return choques(p1, pose0, cabe ? t0 - p1.dura : t0, e1, otras) < c0 ? p1 : p0;
    };
    const linea: Linea = [];
    function poner({ lista, pose: final, dura }: Plan, a: Segundos, b: Segundos, cabe: boolean, tInicio: Segundos | null = null) {
      // Con tiempo de sobra espera antes de moverse. Si no llega, abrevia.
      const escala = cabe ? 1 : (b - a) / dura;
      let t = cabe ? (tInicio ?? b - dura) : a;
      if (cabe && t > linea.at(-1)!.t) linea.push({ ...linea.at(-1)!, t });
      for (const { dura: d, ...x } of lista) linea.push({ ...x, t: (t += d * escala) });
      pose = final;
    }
    for (const m of movimientos) {
      const [de, a] = [frente(medio, m.origen), frente(medio, m.destino)];
      const acercar = (p: Ruta) => p.girar(de.mira).elevar(de.z).andar([de.dentro]).alcanzar(de.alcance).fin();
      if (libre_s === -Infinity) {
        const plan = plaza
          ? acercar(pasos(medio, pose).andar([plaza!.acceso, ...entre(medio, plaza!, de)]))
          : acercar(pasos(medio, pose));
        linea.push({ t: m.toma_s - Math.max(60, plan.dura + 1), ...pose });
        poner(plan, m.toma_s - plan.dura, m.toma_s, true);
      } else {
        // Sale del sitio en cuanto suelta la carga y, si le da tiempo, vuelve a su plaza propia o espera apartada.
        const desdePlaza = (fuera: Plan, alt = 0) => acercar(pasos(medio, fuera.pose).andar([plaza!.acceso, ...entre(medio, plaza!, de, alt)]));
        const desdeSitio = (fuera: Plan, alt = 0) => acercar(pasos(medio, fuera.pose).andar(entre(medio, anterior, de, alt)));
        const opciones: [Plan, typeof desdeSitio][] = [
          ...(plaza ? [[irAPlaza(pose, anterior), desdePlaza] as [Plan, typeof desdePlaza]] : []),
          [apartar(pose, anterior), desdeSitio],
          [apartar(pose, anterior, null), desdeSitio],
        ];
        const esperaLibre = (fuera: Plan, resto: Plan) => {
          if (!otras.length) return true;
          const t0 = libre_s + fuera.dura,
            t1 = m.toma_s - resto.dura;
          if (t1 <= t0 + 0.1) return true;
          for (let ti = t0; ti < t1 + 5; ti += 5) {
            const tc = Math.min(ti, t1);
            for (const otra of otras) {
              const o = enLinea(otra, tc);
              if (o.espera_s > 0 && Math.hypot(fuera.pose.x - o.x, fuera.pose.y - o.y) < MARGEN_PASO_M) return false;
            }
          }
          return true;
        };
        const elegida = opciones.find(([fuera, desde]) => {
          const resto = desde(fuera);
          return fuera.dura + resto.dura <= m.toma_s - libre_s && esperaLibre(fuera, resto);
        });
        if (elegida) {
          const [fuera, desde] = elegida;
          const resto = elegirVia((alt) => desde(fuera, alt), fuera.pose, m.toma_s, m.toma_s - libre_s - fuera.dura, true);
          poner(fuera, libre_s, libre_s + fuera.dura, true, libre_s);
          poner(resto, libre_s + fuera.dura, m.toma_s, true);
        } else {
          const directo = (alt: number) => acercar(salir(pasos(medio, pose), anterior).elevar(0).andar(entre(medio, anterior, de, alt)));
          poner(elegirVia(directo, pose, libre_s, m.toma_s - libre_s), libre_s, m.toma_s, false);
        }
      }
      linea.push({ ...linea.at(-1)!, t: m.toma_s });
      const dOrig = Math.round(corto180(de.giro - de.mira) / 90) * 90;
      const dDest = Math.round(corto180(a.giro - a.mira) / 90) * 90;
      const cambiaCara = medio === "contrapesada" && Math.abs(corto180(dOrig - dDest)) > 1;
      const armarCarga = (alt: number) => {
        const lleva = pasos(medio, { ...pose, desfase: dOrig, suelto: null }).elevar(alto(de));
        salir(lleva, de).elevar(VIAJE_M);
        if (cambiaCara) {
          // Bastidor de 4 entradas (remolque de 26 plazas): se apoya en la banda norte libre y se retoma por la cara perpendicular.
          const c = EQUIPO.contrapesada.carga;
          const pSuelo = a.nave === "IN" ? [10.0, 83.4] : [10.0, eje.OUT];
          const [r0, r1] = de.mira === 180 ? [0, -90] : [-90, 180];
          const enCara = (ang: number, dist: number) => [pSuelo[0] - dist * Math.cos((ang * Math.PI) / 180), pSuelo[1] - dist * Math.sin((ang * Math.PI) / 180)];
          const apoyo = { x: pSuelo[0], y: pSuelo[1], z: 0, giro: r0 + dOrig };
          lleva
            .andar([[de.acceso[0], eje[de.nave!]], [enCara(r0, c)[0], eje[de.nave!]], enCara(r0, c)])
            .girar(r0)
            .elevar(0)
            .carga(dOrig, apoyo)
            .andar([enCara(r0, c + SEPARA_M), [enCara(r1, c + SEPARA_M)[0], enCara(r0, c + SEPARA_M)[1]], enCara(r1, c + SEPARA_M)])
            .girar(r1)
            .andar([enCara(r1, c)])
            .carga(dDest, null)
            .elevar(VIAJE_M)
            .andar([[a.acceso[0], eje[a.nave!]], a.acceso])
            .girar(a.mira)
            .andar([a.dentro]);
          return lleva.elevar(a.z).fin();
        }
        lleva.andar(entre(medio, de, a, alt)).girar(a.mira);
        // La retráctil sube la carga en el centro del pasillo, antes de acercarla a la estantería.
        if (medio === "retractil") lleva.elevar(alto(a)).andar([a.dentro]).alcanzar(a.alcance);
        else lleva.andar([a.dentro]);
        return lleva.elevar(a.z).fin();
      };
      const llevaPlan = elegirVia(armarCarga, pose, m.toma_s, m.deja_s - m.toma_s);
      poner(llevaPlan, m.toma_s, m.deja_s, false);
      linea.at(-1)!.t = m.deja_s;
      libre_s = m.deja_s;
      anterior = a;
    }
    const fuera = plaza ? irAPlaza(pose, anterior) : apartar(pose, anterior);
    poner(fuera, libre_s, libre_s + fuera.dura, true, libre_s);
    return linea;
  }

  /** Construye las agendas coordinadas de todas las carretillas para ceder el paso en pasillos compartidos. */
  function agendas(unidades: Unidad[]) {
    const ordenadas = unidades.toSorted((a, b) => (a.medio === b.medio ? a.unidad.localeCompare(b.unidad) : a.medio === "retractil" ? -1 : 1));
    const hechas: Linea[] = [];
    return ordenadas.map((u) => {
      const linea = agenda(u.medio, u.movimientos, u.unidad, hechas);
      hechas.push(linea);
      return { clave: u.clave, medio: u.medio, unidad: u.unidad, linea };
    });
  }
  /** Pose entre dos marcas de la agenda. `espera_s` es lo que dura la parada, infinita antes y después de la jornada. */
  function enLinea(linea: Linea, t: Segundos) {
    const i = cuantos(linea, (p) => p.t <= t);
    const [a, b] = [linea[Math.max(0, i - 1)], linea[Math.min(linea.length - 1, i)]];
    const u = b.t > a.t && t > a.t ? suave(Math.min(1, (t - a.t) / (b.t - a.t))) : 0;
    const ejes = ["x", "y", "giro", "z", "r"] as const;
    const quieta = ejes.every((k) => a[k] === b[k]);
    const valor = (k: typeof ejes[number]) => a[k] + (b[k] - a[k]) * u;
    return {
      x: valor("x"), y: valor("y"), giro: valor("giro"), z: valor("z"), r: valor("r"),
      desfase: b.desfase ?? a.desfase ?? -90,
      suelto: b.suelto ?? null,
      espera_s: a === b ? Infinity : quieta ? b.t - a.t : 0,
    };
  }
  /** Bastidor sobre las horquillas de una carretilla. `giro` es el suyo respecto a ellas. */
  function sobre(medio: string, p: Pose) {
    if (p.suelto) return p.suelto;
    const r = (p.giro * Math.PI) / 180,
      d = EQUIPO[medio].carga + p.r;
    return { x: p.x + d * Math.cos(r), y: p.y + d * Math.sin(r), z: p.z, giro: p.giro + (p.desfase ?? -90) };
  }
  return { agenda, agendas, enLinea, sobre, lugar, frente };
}
