import type { Modelo } from "./datos.mjs";
interface Controles { grupos: HTMLElement; buscador: HTMLInputElement; alertas: HTMLInputElement; vacio: HTMLElement }
type Estado = keyof typeof ESTADOS;
interface Fila { fila: HTMLButtonElement; forma: HTMLElement; dato: HTMLElement; bloque: string; texto: string; estado?: Estado }
import { ALERTAS, ESTADOS, lineas, puesto } from "./nombres.mjs";

const normal = (s: string) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

// Puestos agrupados por línea. Solo se toca una fila cuando cambia su estado.
export function lista({ grupos, buscador, alertas, vacio }: Controles, modelo: Modelo, elegir: (i: number) => void) {
  const filas: Fila[] = [];
  const secciones = [...lineas(modelo)].map(([linea, indices]) => {
    const seccion = document.createElement("section"),
      titulo = document.createElement("h2");
    titulo.textContent = linea;
    seccion.append(titulo);
    for (const i of indices) {
      const u = modelo.unidades[i],
        fila = document.createElement("button");
      const [forma, nombre, dato] = ["i", "span", "small"].map((e) =>
        document.createElement(e),
      );
      forma.className = "forma";
      nombre.textContent = puesto(u);
      fila.className = "fila";
      fila.append(forma, nombre, dato);
      fila.addEventListener("click", () => elegir(i));
      seccion.append(fila);
      filas[i] = {
        fila,
        forma,
        dato,
        bloque: u.bloque,
        texto: normal(puesto(u) + " " + u.bloque),
      };
    }
    return { seccion, filas: indices.map((i) => filas[i]) };
  });
  grupos.replaceChildren(...secciones.map((s) => s.seccion));

  function filtrar() {
    const palabras = normal(buscador.value).split(/\s+/);
    let visibles = 0;
    for (const s of secciones) {
      let n = 0;
      for (const f of s.filas) {
        f.fila.hidden =
          !palabras.every((p) => f.texto.includes(p)) ||
          (alertas.checked && !ALERTAS.has(f.estado ?? ""));
        if (!f.fila.hidden) n++;
      }
      s.seccion.hidden = !n;
      visibles += n;
    }
    vacio.hidden = visibles > 0;
    vacio.textContent =
      alertas.checked && !buscador.value
        ? "Sin alertas a esta hora"
        : "Ningún puesto coincide";
  }
  buscador.addEventListener("input", filtrar);
  alertas.addEventListener("change", filtrar);
  buscador.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      buscador.value = "";
      filtrar();
      buscador.blur();
    }
    if (e.key === "Enter") {
      const primera = secciones.flatMap((s) => s.filas).find((f) => !f.fila.hidden);
      if (primera) elegir(filas.indexOf(primera));
    }
  });
  return {
    estados(nuevos: Estado[]) {
      let cambio = false;
      nuevos.forEach((estado, i) => {
        const f = filas[i];
        if (f.estado === estado) return;
        cambio = true;
        f.estado = f.forma.dataset.estado = estado;
        const alerta = ALERTAS.has(estado);
        f.dato.textContent = alerta ? ESTADOS[estado].split(" ")[0] : f.bloque;
        f.dato.classList.toggle("insignia", alerta);
        f.fila.title = ESTADOS[estado];
      });
      if (cambio && alertas.checked) filtrar();
    },
    elegida(i: number) {
      filas.forEach(({ fila }, j) =>
        fila.setAttribute("aria-current", String(i === j)),
      );
      filas[i].fila.scrollIntoView({ block: "nearest" });
    },
  };
}
