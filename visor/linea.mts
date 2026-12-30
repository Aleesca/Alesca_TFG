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
    return { k, a: parte(e.inicio_s), b: parte(e.fin_s), alto: ALTURA[k] ?? 1 };
  });
  // Las alertas se pintan encima para que una breve no quede tapada por la fase siguiente.
  return [
    { k: "libre" as const, a: 0, b: 1, alto: ALTURA.libre },
    ...barras.filter(({ k }) => k in ALTURA),
    ...barras.filter(({ k }) => !(k in ALTURA)),
  ];
}
