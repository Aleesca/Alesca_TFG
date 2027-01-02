// Balance de la jornada entera: producción de cada familia y reparto del tiempo de cada puesto.
import type { Intervalo, Segundos } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import { duracion } from "./informe.mjs";
import { ESTADOS, LINEAS, estado, grupo, lineas, puesto } from "./nombres.mjs";
import { clave } from "./turno.mjs";

type Estado = keyof typeof ESTADOS;
type Reparto = Record<Estado, number>;
const ORDEN: Estado[] = ["fases", "manual", "esperas_personal", "bloqueos", "incidentes", "libre"];

const media = (partes: Reparto[]) =>
  Object.fromEntries(ORDEN.map((k) => [k, partes.reduce((s, p) => s + p[k], 0) / partes.length])) as Reparto;
const trabajando = (r: Reparto) => r.fases + r.manual;

export function resultados({ resumen, config: { inicio_s, fin_s }, modelo, porPuesto, colas, piezas, balance }: Turno) {
  const largo: Segundos = fin_s - inicio_s;
  const dentro = (e: Intervalo) => Math.max(0, Math.min(fin_s, e.fin_s) - Math.max(inicio_s, e.inicio_s)) / largo;
  const detalle = new Map(resumen?.ventana.puestos_s.map((p) => [clave(p), p.tiempos]));
  const primeros = modelo.unidades.map((u, i) => {
    const saltos: Partial<Record<Estado, {i:number; t:number}>> = {};
    for (const e of porPuesto.get(clave(u)) ?? [])
      saltos[estado(e)] ??= {i, t: Math.max(inicio_s, e.inicio_s)};
    return saltos;
  });
  const sumar = (indices: number[]) => {
    if (!resumen) return null;
    const tiempos: Record<string,number> = {};
    for (const i of indices)
      for (const [k,v] of Object.entries(detalle.get(clave(modelo.unidades[i]))!))
        tiempos[k] = (tiempos[k] ?? 0) + v;
    return tiempos;
  };
  const repartos = modelo.unidades.map((u) => {
    const r: Reparto = { fases: 0, manual: 0, esperas_personal: 0, bloqueos: 0, incidentes: 0, libre: 1 };
    for (const e of porPuesto.get(clave(u)) ?? []) {
      r[estado(e)] += dentro(e);
      r.libre -= dentro(e);
    }
    r.libre = Math.max(0, r.libre);
    return r;
  });
  const cola = new Map<string, number>();
  for (const e of colas) cola.set(e.recurso, (cola.get(e.recurso) ?? 0) + e.piezas.length * dentro(e));

  const grupos = [...lineas(modelo)].flatMap(([linea, indices]) =>
    [...Map.groupBy(indices, (i) => modelo.unidades[i].recurso)].map(([recurso, suyos]) => {
      const reparto = media(suyos.map((i) => repartos[i]));
      return {
        linea,
        recurso,
        nombre: grupo(recurso),
        reparto,
        tiempos: sumar(suyos),
        trabajando: trabajando(reparto),
        cola: cola.get(recurso) ?? 0,
        cuello: false,
        puestos: suyos.map((i) => ({
          i,
          nombre: puesto(modelo.unidades[i]),
          reparto: repartos[i],
          saltos: primeros[i],
          tiempos: sumar([i]),
          trabajando: trabajando(repartos[i]),
        })),
      };
    }),
  );
  const familias = (Object.keys(LINEAS) as (keyof typeof LINEAS)[]).map((f) => {
    const ruta = new Set(Object.values(modelo.ruta).filter((o) => o.familia === f).map((o) => o.recurso));
    // El más ocupado es solo un candidato: la espera de personal y el bloqueo no cuentan como trabajo.
    grupos.filter((g) => ruta.has(g.recurso)).reduce((a, b) => (b.trabajando > a.trabajando ? b : a)).cuello = true;
    const acabadas = piezas.filter((p) => p.familia === f && p.fin_s >= inicio_s && p.fin_s < fin_s);
    const paso = acabadas.reduce((s, p) => s + p.fin_s - p.inicio_s, 0) / acabadas.length;
    const indicadores = resumen?.ventana.familias[f];
    const pasoS = indicadores?.paso_s;
    const { inicial, buenas, rechazos, final } = balance[f];
    return {
      nombre: LINEAS[f],
      acabadas: buenas,
      tiempos: sumar(modelo.unidades.flatMap((u,i) => ruta.has(u.recurso) ? [i] : [])),
      paso: pasoS?.media_por_estado,
      datos: [
        ["Rechazos", String(rechazos)],
        ["En curso", `de ${inicial} a ${final}`],
        ["Paso medio", acabadas.length ? duracion(paso) : "–"],
        ["Deriva WIP", indicadores ? String(indicadores.wip.deriva) : "–"],
        ["WIP Little", indicadores?.little ? indicadores.little.wip_implicito.toFixed(2) : "–"],
        ["Mediana", pasoS ? duracion(pasoS.mediana) : "–"],
        ["P90 / P95", pasoS ? [pasoS.p90, pasoS.p95].map(duracion).join(" / ") : "–"],
        ["WIP med./máx.", indicadores ? indicadores.wip.media.toFixed(2) + " / " + indicadores.wip.maximo : "–"],
      ],
    };
  });
  return { orden: ORDEN, familias, grupos };
}

export function tabla(turno: Turno) {
  const { grupos } = resultados(turno);
  return [
    ["linea", "puesto", ...ORDEN.map((k) => ESTADOS[k].toLowerCase().replaceAll(" ", "_") + "_pct")],
    ...grupos.flatMap((g) =>
      g.puestos.map((p) => [g.linea, p.nombre, ...ORDEN.map((k) => (100 * p.reparto[k]).toFixed(2))]),
    ),
  ]
    .map((fila) => fila.join(","))
    .join("\n");
}

export function mapaVentana(turno: Turno) {
  const minutos = (turno.config.fin_s-turno.config.inicio_s)/60;
  return resultados(turno).grupos.flatMap((g) => g.puestos).sort((a,b) => a.i-b.i)
    .map((p) => [100*p.trabajando, minutos*p.reparto.bloqueos, minutos*p.reparto.esperas_personal]);
}

export function mismaGeometria(a: Turno, b: Turno) {
  const geometria = ({modelo}: Turno) => JSON.stringify([modelo.plano,
    modelo.unidades.map(({recurso,unidad,bloque,maquina}) => [recurso,unidad,bloque,maquina])]);
  return geometria(a) === geometria(b);
}

export function diferencial(a: Turno, b: Turno) {
  if (!mismaGeometria(a,b) || a.config.inicio_s !== b.config.inicio_s || a.config.fin_s !== b.config.fin_s)
    throw Error("El mapa necesita la misma implantación y los mismos cortes");
  const base = mapaVentana(a);
  return mapaVentana(b).map((fila,i) => fila.map((x,j) => x-base[i][j]));
}
