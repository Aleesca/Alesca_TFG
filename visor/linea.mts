import type { Segundos, Unidad } from "./datos.mjs";
import type { Turno } from "./turno.mjs";
type Averia = { i: number; t: Segundos };
interface Controles { pista: HTMLCanvasElement; marcas: HTMLElement; horas: HTMLElement; anterior: HTMLButtonElement; siguiente: HTMLButtonElement }
import { colores, estado } from "./nombres.mjs";
import { puesto } from "./nombres.mjs";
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

export function linea({ pista, marcas, horas, anterior, siguiente }: Controles, ir: (a: Averia) => void) {
  let turno: Turno, paradas: Averia[], dibujada: Unidad, instante: Segundos;
  const parte = (t: Segundos) =>
    (t - turno.config.inicio_s) / (turno.config.fin_s - turno.config.inicio_s);
  function dibujar() {
    if (!dibujada) return;
    const w = (pista.width = pista.clientWidth * devicePixelRatio),
      h = (pista.height = pista.clientHeight * devicePixelRatio),
      c = pista.getContext("2d")!;
    for (const { k, a, b, alto } of tramos(turno, dibujada)) {
      c.fillStyle = "#" + colores[k].toString(16).padStart(6, "0");
      c.fillRect(a * w, h * (1 - alto), Math.max(1, (b - a) * w), h * alto);
    }
  }
  new ResizeObserver(dibujar).observe(pista);
  const saltar = (a: Averia | undefined) => a && ir(a);
  const previa = () => paradas.findLast((a) => a.t < instante - 0.5),
    proxima = () => paradas.find((a) => a.t > instante + 0.5);
  anterior.addEventListener("click", () => saltar(previa()));
  siguiente.addEventListener("click", () => saltar(proxima()));
  return {
    cargar(nuevo: Turno) {
      turno = nuevo;
      paradas = averias(turno);
      marcas.replaceChildren(
        ...paradas.map((a) => {
          const b = document.createElement("button");
          b.style.left = 100 * parte(a.t) + "%";
          b.title = "Avería en " + puesto(turno.modelo.unidades[a.i]);
          b.ariaLabel = b.title;
          b.addEventListener("click", () => ir(a));
          return b;
        }),
      );
      const { inicio_s, fin_s } = turno.config;
      horas.replaceChildren(
        ...Array.from({ length: (fin_s - inicio_s) / 3600 + 1 }, (_, k) => {
          const s = document.createElement("span");
          s.textContent = inicio_s / 3600 + k + " h";
          return s;
        }),
      );
    },
    puesto(u: Unidad) {
      dibujada = u;
      dibujar();
    },
    instante(t: Segundos) {
      instante = t;
      anterior.disabled = !previa();
      siguiente.disabled = !proxima();
    },
  };
}
