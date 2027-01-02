import type { Segundos, Unidad } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
import { estado } from "./nombres.mjs";
import { clave } from "./turno.mjs";

// La altura también distingue el estado: las alertas ocupan la pista entera.
const ALTURA: Record<string, number> = { libre: 0.12, fases: 0.45, manual: 0.7 };

export function averias({ porPuesto, config, modelo }: Turno) {
  return modelo.unidades
    .flatMap((u, i) =>
      (porPuesto.get(clave(u)) ?? [])
        .filter(
          (e) =>
            e.tipo === "incidentes" &&
            e.inicio_s >= config.inicio_s &&
            e.inicio_s < config.fin_s,
        )
        .map((e) => ({ i, t: e.inicio_s })),
    )
    .toSorted((a, b) => a.t - b.t);
}

/** Barras de la pista de un puesto, con el inicio y el fin como fracción del turno y la altura de su estado. */
export function tramos({ porPuesto, config: { inicio_s, fin_s } }: Turno, u: Unidad) {
  const parte = (t: Segundos) => Math.min(1, Math.max(0, (t - inicio_s) / (fin_s - inicio_s)));
  const barras = (porPuesto.get(clave(u)) ?? []).map((e) => {
    const k = estado(e);
    return { k, t: Math.max(inicio_s, e.inicio_s), a: parte(e.inicio_s), b: parte(e.fin_s), alto: ALTURA[k] ?? 1 };
  });
  // Las alertas se pintan encima para que una breve no quede tapada por la fase siguiente.
  return [
    { k: "libre" as const, t: inicio_s, a: 0, b: 1, alto: ALTURA.libre },
    ...barras.filter(({ k }) => k in ALTURA),
    ...barras.filter(({ k }) => !(k in ALTURA)),
  ];
}

// Solo se envía la pista elegida. Los ensayos no identifican un puesto de mecanizado.
export function recursosGantt(turno: Turno) {
  const personas = new Map<string, { grupo: string; persona: number }>();
  for (const u of turno.modelo.unidades)
    for (const e of turno.porPuesto.get(clave(u)) ?? [])
      if (e.persona != null) personas.set(`${u.grupo}/${e.persona}`, { grupo: u.grupo, persona: e.persona });
  return [
    ...(turno.resumen?.ventana.actividad ? [{ nombre: "Cuello cambiante", actividad: true }] : []),
    ...[...personas.values()]
      .sort((a, b) => a.grupo.localeCompare(b.grupo) || a.persona - b.persona)
      .map(({ grupo, persona }) => ({ nombre: `${grupo} · persona ${persona + 1}`, grupo, persona })),
    ...[...new Set(turno.ensayos.map((e) => e.equipo))].map((equipo) => ({ nombre: equipo ?? "Recogida de muestras", equipo })),
  ];
}

export function pistaRecurso(turno: Turno, indice: number) {
  const recurso = recursosGantt(turno)[indice];
  const { inicio_s, fin_s } = turno.config;
  const parte = (t: number) => Math.max(0, Math.min(1, (t - inicio_s) / (fin_s - inicio_s)));
  const barra = (x: number, y: number, i: number | null) => ({
    t: Math.max(inicio_s, x), a: parte(x), b: parte(y), i, alto: 1, k: i == null ? "fases" : "manual",
  });
  if ("actividad" in recurso)
    return turno.resumen!.ventana.actividad!.cuellos.map((e) => {
      const [r, u] = e.puestos[0];
      const i = turno.modelo.unidades.findIndex((p) => p.recurso === r && p.unidad === u);
      return { ...barra(e.inicio_s, e.fin_s, i), k: e.puestos.length > 1 ? "esperas_personal" : "bloqueos" };
    });
  if ("equipo" in recurso)
    return turno.ensayos.filter((e) => e.equipo === recurso.equipo).map((e) => barra(e.inicio_s, e.fin_s, null));
  return turno.modelo.unidades
    .flatMap((u, i) =>
      u.grupo === recurso.grupo
        ? (turno.porPuesto.get(clave(u)) ?? [])
            .filter((e) => e.persona === recurso.persona)
            .map((e) => barra(e.inicio_s, e.fin_s, i))
        : [],
    )
    .sort((a, b) => a.t - b.t);
}
