import { colores, estado } from "./nave.mjs";
import { puesto } from "./nombres.mjs";
import { clave } from "./turno.mjs";

// La altura también distingue el estado: las alertas ocupan la pista entera.
const ALTURA = { libre: 0.12, fases: 0.45, manual: 0.7 };

export function averias({ porPuesto, config, modelo }) {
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

export function linea({ pista, marcas, horas, anterior, siguiente }, ir) {
  let turno, paradas, dibujada, instante;
  const parte = (t) =>
    (t - turno.config.inicio_s) / (turno.config.fin_s - turno.config.inicio_s);
  function dibujar() {
    if (!dibujada) return;
    const w = (pista.width = pista.clientWidth * devicePixelRatio),
      h = (pista.height = pista.clientHeight * devicePixelRatio),
      c = pista.getContext("2d");
    const barra = (tipo, a, b) => {
      const alto = h * (ALTURA[tipo] ?? 1);
      c.fillStyle = "#" + colores[tipo].toString(16).padStart(6, "0");
      c.fillRect(a * w, h - alto, Math.max(1, (b - a) * w), alto);
    };
    barra("libre", 0, 1);
    const historial = turno.porPuesto.get(clave(dibujada)) ?? [];
    // Las alertas se pintan encima para que una breve no quede tapada por la fase siguiente.
    for (const alerta of [false, true])
      for (const e of historial)
        if (!(estado(e) in ALTURA) === alerta)
          barra(
            estado(e),
            Math.max(0, parte(e.inicio_s)),
            Math.min(1, parte(e.fin_s)),
          );
  }
  new ResizeObserver(dibujar).observe(pista);
  const saltar = (a) => a && ir(a);
  const previa = () => paradas.findLast((a) => a.t < instante - 0.5),
    proxima = () => paradas.find((a) => a.t > instante + 0.5);
  anterior.addEventListener("click", () => saltar(previa()));
  siguiente.addEventListener("click", () => saltar(proxima()));
  return {
    cargar(nuevo) {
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
    puesto(u) {
      dibujada = u;
      dibujar();
    },
    instante(t) {
      instante = t;
      anterior.disabled = !previa();
      siguiente.disabled = !proxima();
    },
  };
}
