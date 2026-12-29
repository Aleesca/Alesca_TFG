// Agenda de las carretillas de almacén y muelle. La jornada fija cuándo toman y dejan cada bastidor. El camino, los
// giros y la elevación son ilustrativos y se ajustan a ese intervalo. Metros de nave y grados desde el eje X.
import { enCaja } from "./patio.mjs";
import { cuantos } from "./turno.mjs";

// Marcha, giro, elevación y alcance del mástil, y centro de la carga con el mástil recogido.
const EQUIPO = {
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

const suave = (u) => u * u * (3 - 2 * u);
const corto = (a, b) => ((((b - a) % 360) + 540) % 360) - 180;
const corto180 = (a) => ((((a % 180) + 270) % 180) - 90);

/** `atraques` da la pose del camión en cada puerta y `camiones`, la puerta, el flujo y las plazas de cada uno. */
export function carretillas({ sitios, almacenes, caja, enganche_m, atraques, camiones }) {
  const ejePasillo = (a, k) => a.y_m + a.pasillo_m / 2 + (k - 1) * (a.pasillo_m + 2.6);
  const ys = (zona) => Object.entries(sitios).flatMap(([k, s]) => (k.startsWith(zona) ? [s[1]] : []));
  const xs = (zona) => Object.entries(sitios).flatMap(([k, s]) => (k.startsWith(zona) ? [s[0]] : []));
  // Ejes por los que la contrapesada va de una zona a otra: el pasillo central de OP-IN y el de OP-OUT.
  const eje = {
    IN: Math.max(...ys("LLENOS/")) + PASO_M,
    OUT: (Math.max(...ys("PEDIDO-1/")) + Math.min(...ys("PEDIDO-2/"))) / 2,
  };
  const borde = { vacios: Math.min(...xs("VACIOS/")), pedido: Math.min(...xs("PEDIDO-")), retorno: Math.max(...xs("RETORNO-")) };

  /** Sitio de un bastidor quieto: un hueco, una calle de suelo o la caja de un camión atracado. */
  function lugar(nombre) {
    const [zona, id, k] = nombre.split("/");
    if (zona === "CAMION") {
      const { puerta, plazas } = camiones.get(id);
      return enCaja(atraques[puerta], caja[plazas][k], enganche_m);
    }
    const [x, y, z, giro] = sitios[nombre];
    return { x, y, z, giro };
  }
  // Por dónde se llega a un sitio, hacia dónde miran las horquillas y dónde queda la carretilla con la carga puesta.
  function frente(medio, nombre) {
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
    const a = (mira, acceso) => {
      const r = (mira * Math.PI) / 180;
      return { ...l, acceso, mira, dentro: [l.x - c * Math.cos(r), l.y - c * Math.sin(r)], alcance: 0 };
    };
    if (zona === "CAMION") return { ...a(180, [DENTRO_PUERTA_M, l.y]), nave: camiones.get(k).flujo };
    if (zona === "LLENOS") return { ...a(-90, [l.x, eje.IN]), nave: "IN" };
    if (zona === "VACIOS") return { ...a(0, [borde.vacios - PASO_M, l.y]), nave: "IN" };
    if (zona.startsWith("PEDIDO")) return { ...a(0, [borde.pedido - PASO_M, l.y]), nave: "OUT" };
    if (zona.startsWith("RETORNO")) return { ...a(180, [borde.retorno + PASO_M, l.y]), nave: "OUT" };
    return { ...a(-90, [l.x, l.y + c + SEPARA_M]), espera: [l.x, eje.OUT], nave: "OUT" };
  }
  function entre(medio, a, b, alt = 0) {
    if (medio === "retractil") {
      if (a.acceso[1] === b.acceso[1]) return [b.acceso];
      const { x_m, ancho_m, pasillo_m } = almacenes[b.almacen];
      const extremos = [x_m + pasillo_m / 2, x_m + ancho_m - pasillo_m / 2];
      const orden = extremos.toSorted((p, q) => Math.abs(p - a.acceso[0]) + Math.abs(p - b.acceso[0]) - Math.abs(q - a.acceso[0]) - Math.abs(q - b.acceso[0]));
      const x = orden[alt % orden.length];
      return [[x, a.acceso[1]], [x, b.acceso[1]], b.acceso];
    }
    const y = eje[b.nave];
    if (a.nave && b.nave && a.nave !== b.nave)
      return [[a.acceso[0], eje[a.nave]], [DENTRO_PUERTA_M, eje[a.nave]], [DENTRO_PUERTA_M, y], [b.acceso[0], y], b.acceso];
    return [[a.acceso[0], y], [b.acceso[0], y], b.acceso];
  }

  /** Plaza de estacionamiento propia de cada carretilla, fuera de las calles, las transferencias y los pasillos de AGV. */
  function estacionamiento(medio, unidad) {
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
    const x = 40.5 + k * 3.5;
    return { nave: "OUT", acceso: [x, eje.OUT], dentro: [x, 61.8], giro: 90 };
  }

  // Cada paso lleva la pose de llegada y lo que tarda sin prisa.
  function pasos(medio, desde) {
    const v = EQUIPO[medio];
    const lista = [];
    let p = desde;
    const paso = (cambio, dura) => dura > 1e-6 && lista.push({ ...(p = { ...p, ...cambio }), dura });
    const yo = {
      girar(giro) {
        const d = corto(p.giro, giro);
        paso({ giro: p.giro + d }, Math.abs(d) / v.gira);
        return yo;
      },
      andar(puntos) {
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
      elevar(z) {
        paso({ z }, Math.abs(z - p.z) / v.sube);
        return yo;
      },
      alcanzar(r) {
        paso({ r }, Math.abs(r - p.r) / v.alcanza);
        return yo;
      },
      carga(desfase, suelto = null) {
        p = { ...p, desfase, suelto };
        return yo;
      },
      fin: () => ({ lista, pose: p, dura: lista.reduce((s, x) => s + x.dura, 0) }),
    };
    return yo;
  }
  const salir = (q, f) => q.alcanzar(0).andar([f.acceso]);
  const alto = (f) => Math.max(f.z + HOLGURA_M, VIAJE_M);

  /** Cuenta cuántas muestras de `plan` ejecutado desde `t0` con escala `escala` se acercan demasiado a `otras`. */
  function choques(plan, t0, escala, otras) {
    if (!otras.length) return 0;
    let n = 0;
    let t = t0;
    for (const seg of plan.lista) {
      const dt = seg.dura * escala;
      const pasos = Math.max(1, Math.ceil(dt / 2));
      for (let i = 1; i <= pasos; i++) {
        const ti = t + (dt * i) / pasos;
        for (const otra of otras) {
          const o = enLinea(otra, ti);
          if (Math.hypot(seg.x - o.x, seg.y - o.y) < MARGEN_PASO_M) {
            n++;
            break;
          }
        }
      }
      t += dt;
    }
    return n;
  }

  /** Poses con su hora para todos los movimientos de una carretilla. */
  function agenda(medio, movimientos, unidad = null, otras = []) {
    const [{ origen }] = movimientos;
    const plaza = estacionamiento(medio, unidad);
    const indiceUnidad = Math.max(0, Number(String(unidad ?? "1").split("-").at(-1)) - 1);
    const esperaCorta = (f) => {
      if (medio === "retractil") {
        const a = almacenes[f.almacen];
        const paso = RETIRO_M + indiceUnidad * 3.5;
        const dir = f.x < a.x_m + a.ancho_m / 2 ? 1 : -1;
        return [f.x + dir * paso, f.acceso[1]];
      }
      if (!f.espera) return null;
      return [f.espera[0] + (indiceUnidad - 1) * 3.5, f.espera[1]];
    };
    let anterior = plaza ?? frente(medio, origen);
    let pose = plaza
      ? { x: plaza.dentro[0], y: plaza.dentro[1], giro: plaza.giro, z: 0, r: 0 }
      : { x: anterior.acceso[0], y: anterior.acceso[1], giro: anterior.mira, z: 0, r: 0 };
    let libre_s = -Infinity;
    const irAPlaza = (p, f) =>
      salir(pasos(medio, p), f)
        .elevar(0)
        .andar([...entre(medio, f, plaza), plaza.dentro])
        .girar(plaza.giro)
        .fin();
    const apartar = (p, f, espera = esperaCorta(f)) => salir(pasos(medio, p), f).elevar(0).andar(espera ? [espera] : []).fin();
    const linea = [{ t: movimientos[0].toma_s - 60, ...pose }];
    function poner({ lista, pose: final, dura }, a, b, cabe, tInicio = null) {
      // Con tiempo de sobra espera antes de moverse. Si no llega, abrevia.
      const escala = cabe ? 1 : (b - a) / dura;
      let t = cabe ? (tInicio ?? b - dura) : a;
      if (cabe && t > linea.at(-1).t) linea.push({ ...linea.at(-1), t });
      for (const { dura: d, ...x } of lista) linea.push({ ...x, t: (t += d * escala) });
      pose = final;
    }
    for (const m of movimientos) {
      const [de, a] = [frente(medio, m.origen), frente(medio, m.destino)];
      const acercar = (p) => p.girar(de.mira).elevar(de.z).andar([de.dentro]).alcanzar(de.alcance).fin();
      if (libre_s === -Infinity) {
        const plan = plaza
          ? acercar(pasos(medio, pose).andar([plaza.acceso, ...entre(medio, plaza, de)]))
          : acercar(pasos(medio, pose));
        poner(plan, m.toma_s - plan.dura, m.toma_s, true);
      } else {
        // Sale del sitio en cuanto suelta la carga y, si le da tiempo, vuelve a su plaza propia o espera apartada.
        const desdePlaza = (fuera, alt = 0) => acercar(pasos(medio, fuera.pose).andar([plaza.acceso, ...entre(medio, plaza, de, alt)]));
        const desdeSitio = (fuera, alt = 0) => acercar(pasos(medio, fuera.pose).andar(entre(medio, anterior, de, alt)));
        const opciones = [
          ...(plaza ? [[irAPlaza(pose, anterior), desdePlaza]] : []),
          [apartar(pose, anterior), desdeSitio],
          [apartar(pose, anterior, null), desdeSitio],
        ];
        const esperaLibre = (fuera, resto) => {
          if (!otras.length) return true;
          const t0 = libre_s + fuera.dura,
            t1 = m.toma_s - resto.dura;
          if (t1 <= t0 + 0.1) return true;
          for (const ti of [t0, (t0 + t1) / 2, t1])
            for (const otra of otras) {
              const o = enLinea(otra, ti);
              if (o.espera_s > 0 && Math.hypot(fuera.pose.x - o.x, fuera.pose.y - o.y) < MARGEN_PASO_M) return false;
            }
          return true;
        };
        const elegida = opciones.find(([fuera, desde]) => {
          const resto = desde(fuera);
          return fuera.dura + resto.dura <= m.toma_s - libre_s && esperaLibre(fuera, resto);
        });
        if (elegida) {
          const [fuera, desde] = elegida;
          let resto = desde(fuera, 0);
          if (medio === "retractil" && otras.length && choques(resto, m.toma_s - resto.dura, 1, otras) > 0) {
            const altResto = desde(fuera, 1);
            if (
              fuera.dura + altResto.dura <= m.toma_s - libre_s &&
              choques(altResto, m.toma_s - altResto.dura, 1, otras) < choques(resto, m.toma_s - resto.dura, 1, otras)
            )
              resto = altResto;
          }
          poner(fuera, libre_s, libre_s + fuera.dura, true, libre_s);
          poner(resto, libre_s + fuera.dura, m.toma_s, true);
        } else {
          const directo = (alt) => acercar(salir(pasos(medio, pose), anterior).elevar(0).andar(entre(medio, anterior, de, alt)));
          let plan = directo(0);
          if (medio === "retractil" && otras.length && choques(plan, libre_s, (m.toma_s - libre_s) / plan.dura, otras) > 0) {
            const altPlan = directo(1);
            if (choques(altPlan, libre_s, (m.toma_s - libre_s) / altPlan.dura, otras) < choques(plan, libre_s, (m.toma_s - libre_s) / plan.dura, otras))
              plan = altPlan;
          }
          poner(plan, libre_s, m.toma_s, false);
        }
      }
      linea.push({ ...linea.at(-1), t: m.toma_s });
      const dOrig = corto180(de.giro - de.mira);
      const dDest = corto180(a.giro - a.mira);
      const cambiaCara = medio === "contrapesada" && Math.abs(corto180(dOrig - dDest)) > 1;
      const armarCarga = (alt) => {
        const lleva = pasos(medio, { ...pose, desfase: dOrig, suelto: null }).elevar(alto(de));
        salir(lleva, de).elevar(VIAJE_M);
        if (cambiaCara) {
          // Bastidor de 4 entradas (remolque de 26 plazas): se apoya en el pasillo y se retoma por la cara perpendicular.
          const c = EQUIPO.contrapesada.carga;
          const pSuelo = [DENTRO_PUERTA_M + 3.0, eje[a.nave]];
          const r0 = de.mira === 180 ? 0 : 90;
          const r1 = r0 + corto180(dOrig - dDest);
          const enCara = (ang, dist) => [pSuelo[0] - dist * Math.cos((ang * Math.PI) / 180), pSuelo[1] - dist * Math.sin((ang * Math.PI) / 180)];
          const apoyo = { x: pSuelo[0], y: pSuelo[1], z: 0, giro: r0 + dOrig };
          lleva
            .andar([[de.acceso[0], eje[de.nave]], enCara(r0, c)])
            .girar(r0)
            .elevar(0)
            .carga(dOrig, apoyo)
            .andar([enCara(r0, c + SEPARA_M), enCara(r1, c + SEPARA_M)])
            .girar(r1)
            .andar([enCara(r1, c)])
            .carga(dDest, null)
            .elevar(VIAJE_M)
            .andar([[a.acceso[0], eje[a.nave]], a.acceso])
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
      let llevaPlan = armarCarga(0);
      const disp = m.deja_s - m.toma_s;
      if (medio === "retractil" && otras.length && choques(llevaPlan, m.toma_s, disp / llevaPlan.dura, otras) > 0) {
        const altPlan = armarCarga(1);
        if (choques(altPlan, m.toma_s, disp / altPlan.dura, otras) < choques(llevaPlan, m.toma_s, disp / llevaPlan.dura, otras))
          llevaPlan = altPlan;
      }
      poner(llevaPlan, m.toma_s, m.deja_s, false);
      linea.at(-1).t = m.deja_s;
      libre_s = m.deja_s;
      anterior = a;
    }
    const fuera = plaza ? irAPlaza(pose, anterior) : apartar(pose, anterior);
    poner(fuera, libre_s, libre_s + fuera.dura, true, libre_s);
    return linea;
  }

  /** Construye las agendas coordinadas de todas las carretillas para ceder el paso en pasillos compartidos. */
  function agendas(unidades) {
    const ordenadas = unidades.toSorted((a, b) => (a.medio === b.medio ? a.unidad.localeCompare(b.unidad) : a.medio === "retractil" ? -1 : 1));
    const hechas = [];
    return ordenadas.map((u) => {
      const linea = agenda(u.medio, u.movimientos, u.unidad, hechas);
      hechas.push(linea);
      return { clave: u.clave, medio: u.medio, unidad: u.unidad, linea };
    });
  }
  /** Pose entre dos marcas de la agenda. `espera_s` es lo que dura la parada, infinita antes y después de la jornada. */
  function enLinea(linea, t) {
    const i = cuantos(linea, (p) => p.t <= t);
    const [a, b] = [linea[Math.max(0, i - 1)], linea[Math.min(linea.length - 1, i)]];
    const u = b.t > a.t && t > a.t ? suave(Math.min(1, (t - a.t) / (b.t - a.t))) : 0;
    const ejes = ["x", "y", "giro", "z", "r"];
    const quieta = ejes.every((k) => a[k] === b[k]);
    return {
      ...Object.fromEntries(ejes.map((k) => [k, a[k] + (b[k] - a[k]) * u])),
      desfase: b.desfase ?? a.desfase ?? -90,
      suelto: b.suelto ?? null,
      espera_s: a === b ? Infinity : quieta ? b.t - a.t : 0,
    };
  }
  /** Bastidor sobre las horquillas de una carretilla. `giro` es el suyo respecto a ellas. */
  function sobre(medio, p) {
    if (p.suelto) return p.suelto;
    const r = (p.giro * Math.PI) / 180,
      d = EQUIPO[medio].carga + p.r;
    return { x: p.x + d * Math.cos(r), y: p.y + d * Math.sin(r), z: p.z, giro: p.giro + (p.desfase ?? -90) };
  }
  return { agenda, agendas, enLinea, sobre, lugar, frente };
}
