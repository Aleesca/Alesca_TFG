import type { Archivos } from "./recursos.mjs";
import type { Turno } from "./turno.mjs";
import type { Ocupacion } from "./datos.mjs";
interface Canal {
  postMessage(orden: string): void;
  addEventListener(tipo: "message", recibir: (e: MessageEvent<string>) => void): void;
}
declare global { interface Window { chrome?: { webview?: Canal } } }
type Elementos = Record<"barra" | "buscador" | "alertas" | "archivo" | "cuando" | "duracion", HTMLInputElement>
  & Record<"vel" | "tipo" | "centro", HTMLSelectElement>
  & Record<"escena" | "pista", HTMLCanvasElement>
  & Record<"anterior" | "siguiente" | "nuevo" | "ejecutar" | "cerrar" | "video", HTMLButtonElement>
  & { progreso: HTMLProgressElement; dialogo: HTMLDialogElement; incidencia: HTMLFieldSetElement };
import {
  PISOS,
  SIN_ZANCADA,
  VISTAS,
  apertura,
  avance,
  balance,
  ficha,
  formato,
  hex,
  hora,
  leyenda,
  nota,
  situar,
  suceso,
  velocidades,
  verPieza,
  verPlanta,
} from "./informe.mjs";
import { clave, exigir, inflar, leer } from "./turno.mjs";
import { escena } from "./escena.mjs";
import { linea } from "./linea.mjs";
import { lista } from "./lista.mjs";
import { repartir } from "./nave.mjs";
import { colores, ALERTAS, ESTADOS, LINEAS, modelo, puesto } from "./nombres.mjs";

const $ = <K extends string>(id: K) => document.getElementById(id) as K extends keyof Elementos ? Elementos[K] : HTMLElement;
const canvas = $("escena");
for (const [k, tono] of Object.entries(colores))
  document.documentElement.style.setProperty("--" + k, hex(tono));
const json = async <K extends keyof Archivos>(archivo: K): Promise<Archivos[K]> => (await fetch(archivo)).json();
async function recurso(ruta: string) {
  const respuesta = await fetch(ruta, { cache: "no-store" });
  exigir(respuesta.ok, "No se pudo leer " + ruta);
  return respuesta.arrayBuffer();
}
let turno: Turno, graficos: Awaited<ReturnType<typeof escena>>, puestos: ReturnType<typeof lista>,
  equipos: ReturnType<typeof repartir>["puestos"], bytes: ArrayBuffer, seleccion: number, t: number,
  ancla: number, instante: number, grabacion: MediaRecorder | null, ultimo: string | null;
let modo = "planta", pausa = true, velocidad: number, interior = false, cuadro: number, retirada: number;
const celda = () => modo === "pieza";
const unidad = () => turno.modelo.unidades[seleccion];
const pulsado = (id: string, activo: boolean) => $(id).setAttribute("aria-pressed", String(activo));

function avisar(texto: string) {
  $("aviso").firstElementChild!.textContent = texto;
  $("aviso").showPopover();
  clearTimeout(retirada);
  retirada = window.setTimeout(() => $("aviso").hidePopover(), 8000);
}
const fallo = (e: Error) => avisar(e.message);

function descargar(blob: Blob, archivo: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = archivo;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function seleccionar(i: number) {
  seleccion = i;
  puestos.elegida(i);
  tiempo.puesto(unidad());
  $("nombre").textContent = puesto(unidad());
  $("equipo").textContent = modelo(equipos[i].modelo);
  ultimo = null;
  if (celda()) vista("pieza");
  else if (modo === "foco" || modo in PISOS) vista("foco");
  else actualizar();
}

function mover(valor: number) {
  t = Math.max(+$("barra").min, Math.min(valor, +$("barra").max));
  ancla = performance.now();
  instante = t;
  velocidad = Number($("vel").value);
  actualizar();
}
function saltar(destino: number) {
  reproducir(false);
  mover(destino);
}
const tiempo = linea(
  {
    pista: $("pista"),
    marcas: $("marcas"),
    horas: $("horas"),
    anterior: $("anterior"),
    siguiente: $("siguiente"),
  },
  (averia) => {
    seleccionar(averia.i);
    saltar(averia.t);
  },
);

function sincronizar() {
  if (!pausa)
    t = Math.min(
      +$("barra").max,
      instante + ((performance.now() - ancla) * velocidad) / 1000,
    );
}
function reproducir(activo: boolean) {
  sincronizar();
  cancelAnimationFrame(cuadro);
  if (activo) cuadro = requestAnimationFrame(fotograma);
  pausa = !activo;
  $("play").textContent = pausa ? "Reproducir" : "Pausar";
  mover(activo && t >= +$("barra").max ? +$("barra").min : t);
}
function fotograma() {
  if (pausa) return;
  sincronizar();
  if (t >= +$("barra").max) {
    reproducir(false);
    return;
  }
  actualizar();
  cuadro = requestAnimationFrame(fotograma);
}

function muestras() {
  $("leyenda").replaceChildren(
    ...leyenda(modo, unidad()).map(({ texto, k, tono }) => {
      const s = document.createElement("span"),
        i = document.createElement("i");
      i.className = "forma";
      if (k) i.dataset.estado = k;
      else i.style.background = hex(tono);
      s.append(i, texto);
      if (k) s.append(document.createElement("output"));
      return s;
    }),
  );
}
function vista(destino: string) {
  sincronizar();
  const cambio = celda() !== (destino === "pieza");
  modo = destino;
  const oficinas = modo in PISOS;
  for (const id of [...Object.keys(VISTAS), ...Object.keys(PISOS)]) pulsado(id, modo === id);
  pulsado("oficinas", oficinas);
  $("pisos").hidden = !oficinas;
  $("interior").hidden = modo !== "foco" || !graficos.conCarcasa(seleccion);
  if (cambio || !$("vel").length) {
    const { inicial, valores } = velocidades(modo);
    $("vel").replaceChildren(...valores.map((v) => new Option(formato(v) + "×", String(v))));
    $("vel").value = String(inicial);
  }
  muestras();
  $("nota").textContent = nota(modo, unidad());
  ultimo = null;
  graficos.vista(modo, seleccion);
  mover(t);
}

function panel(e: Ocupacion | undefined) {
  const f = ficha(turno, unidad(), e, t);
  $("ahora").querySelector("i")!.dataset.estado = f.estado;
  $("ahora").querySelector("b")!.textContent = ESTADOS[f.estado];
  $("dato").replaceChildren(
    ...f.datos.flatMap(([titulo, valor]) => {
      const dt = document.createElement("dt"),
        dd = document.createElement("dd");
      dt.textContent = titulo;
      dd.textContent = valor || "–";
      dd.title = valor;
      return [dt, dd];
    }),
  );
  $("ciclo").textContent = f.ciclo;
  $("sub").textContent = f.titulo;
  $("lista").replaceChildren(
    ...f.filas.map((fila) => {
      const boton = document.createElement("button"),
        cuando = document.createElement("time"),
        texto = document.createElement("span");
      cuando.textContent = hora(fila.t);
      texto.textContent = fila.texto;
      boton.append(cuando, texto);
      boton.setAttribute("aria-current", String(fila.actual));
      boton.addEventListener("click", () => saltar(fila.t));
      return boton;
    }),
  );
  $("lista")
    .querySelector("[aria-current=true]")
    ?.scrollIntoView({ block: "nearest" });
}
function actualizar() {
  $("hora").textContent = hora(t);
  $("barra").value = String(t);
  $("barra").setAttribute("aria-valuetext", hora(t));
  tiempo.instante(t);
  const situacion = situar(turno, t),
    { ocupadas, estados } = situacion;
  puestos.estados(estados);
  const cuenta = Object.groupBy(estados, (k) => k);
  $("n_alertas").textContent = String(estados.filter((k) => ALERTAS.has(k)).length);
  for (const s of $("leyenda").querySelectorAll<HTMLElement>("[data-estado]"))
    s.parentElement!.lastElementChild!.textContent =
      String(cuenta[s.dataset.estado as keyof typeof ESTADOS]?.length ?? 0);
  const actual = ocupadas.get(clave(unidad()));
  const { hecho, resto } = avance(actual, t);
  $("progreso").value = hecho;
  $("resto").textContent = resto;
  const ahora = suceso(turno, unidad(), actual, t);
  if (ultimo !== ahora) {
    panel(actual);
    ultimo = ahora;
  }
  $("lectura").textContent = celda()
    ? verPieza(graficos, turno, unidad(), t)
    : verPlanta(graficos, turno, situacion, t, modo, seleccion, pausa || velocidad < SIN_ZANCADA, undefined, interior);
  for (const [f, en_curso, acabadas] of turno.indicadores(t))
    $("p_" + f).textContent = en_curso + " en curso, " + acabadas + " acabadas";
}

async function cargar(b: ArrayBuffer) {
  const nuevo = await leer(b);
  if (nuevo.logistica) throw Error("Una jornada con logística se abre en la aplicación de Omniverse");
  if (turno)
    exigir(
      JSON.stringify(turno.modelo) === JSON.stringify(nuevo.modelo),
      "Ese turno es de otro modelo de planta",
    );
  if (!graficos) {
    const [glb, caras, catalogo, solidos, caminos, a_pie, fichas, implantacion, { pilares }] =
      await Promise.all([
        recurso("tapa.glb"),
        recurso("junta.bin").then((x) => new Float32Array(x)),
        recurso("nave.glb.gz").then(inflar),
        recurso("piezas.bin.gz").then(inflar),
        json("pasillos.json"),
        json("a_pie.json"),
        json("maquinas.json"),
        json("implantacion.json"),
        json("logistica.json"),
      ]);
    const maquinas = Object.fromEntries(
      await Promise.all(
        Object.keys(fichas).map(async (id) => [
          id,
          await inflar(await recurso("maquinas/" + id + ".glb.gz")),
        ] as const),
      ),
    );
    equipos = repartir(nuevo.modelo.unidades, implantacion).puestos;
    graficos = await escena(
      canvas,
      nuevo.modelo,
      {
        glb,
        caras,
        catalogo,
        solidos: new Uint8Array(solidos),
        caminos,
        a_pie,
        fichas,
        implantacion,
        maquinas,
        pilares,
      },
      seleccionar,
    );
    puestos = lista(
      {
        grupos: $("grupos"),
        buscador: $("buscador"),
        alertas: $("alertas"),
        vacio: $("vacio"),
      },
      nuevo.modelo,
      seleccionar,
    );
    $("produccion").replaceChildren(
      ...Object.entries(LINEAS).map(([f, texto]) => {
        const grupo = document.createElement("div"),
          dt = document.createElement("dt"),
          dd = document.createElement("dd");
        dt.textContent = texto;
        dd.id = "p_" + f;
        grupo.append(dt, dd);
        return grupo;
      }),
    );
  }
  reproducir_en_pausa();
  turno = nuevo;
  bytes = b;
  tiempo.cargar(turno);
  const inicio = apertura(turno);
  $("barra").min = String(turno.config.inicio_s);
  $("barra").max = String(turno.config.fin_s);
  t = inicio.t;
  seleccion = inicio.i;
  $("run").textContent = inicio.titulo;
  $("codigo").lastElementChild!.textContent = turno.meta.runId.slice(0, 8);
  $("codigo").title = turno.meta.runId;
  modo = "planta";
  vista("planta");
  seleccionar(seleccion);
}
function reproducir_en_pausa() {
  cancelAnimationFrame(cuadro);
  pausa = true;
  $("play").textContent = "Reproducir";
}
async function abrir(b: Promise<ArrayBuffer>) {
  document.body.classList.add("cargando");
  try {
    await cargar(await b);
  } catch (e) {
    // Un archivo sin comprimir o cortado falla dentro del navegador, con un mensaje en inglés.
    avisar(
      e instanceof TypeError || e instanceof SyntaxError
        ? "El archivo no contiene un turno"
        : e instanceof Error ? e.message : String(e),
    );
  } finally {
    document.body.classList.remove("cargando");
  }
}

function simulador() {
  const canal = window.chrome?.webview;
  if (!canal) return;
  const controles = [$("ejecutar"), $("cerrar"), $("tipo")];
  const incidencia = () =>
    ($("incidencia").disabled = $("tipo").value === "base");
  $("centro").replaceChildren(
    ...turno.modelo.unidades
      .filter((u) => u.recurso === "centro_tapa")
      .map((u) => new Option(puesto(u), String(u.unidad))),
  );
  $("nuevo").disabled = false;
  $("nuevo").addEventListener("click", () => {
    reproducir(false);
    $("cuando").value = hora(Math.min(turno.config.fin_s - 1, t));
    $("centro").value =
      unidad().recurso === "centro_tapa" ? String(unidad().unidad) : "0";
    $("estado").textContent = "";
    $("dialogo").showModal();
  });
  $("cerrar").addEventListener("click", () => $("dialogo").close());
  $("tipo").addEventListener("change", incidencia);
  $("caso").addEventListener("submit", (e) => {
    e.preventDefault();
    $("estado").textContent = "Calculando el turno";
    const orden =
      $("tipo").value === "base"
        ? "base"
        : [
            $("centro").value,
            $("cuando").valueAsNumber / 1000,
            $("duracion").valueAsNumber,
          ].join(" ");
    for (const c of [...controles, $("incidencia")]) c.disabled = true;
    // WebView2 recibe un único mensaje local y no admite targetOrigin.
    // oxlint-disable-next-line unicorn/require-post-message-target-origin
    canal.postMessage(orden);
  });
  $("dialogo").addEventListener("cancel", (e) => {
    if ($("ejecutar").disabled) e.preventDefault();
  });
  canal.addEventListener("message", async (e) => {
    try {
      if (e.data) throw Error(e.data.slice(-350));
      await cargar(
        await recurso(
          $("tipo").value === "base" ? "turno.jsonl.gz" : "averia.jsonl.gz",
        ),
      );
      $("dialogo").close();
    } catch (error) {
      $("estado").textContent = error instanceof Error ? error.message : String(error);
    } finally {
      for (const c of controles) c.disabled = false;
      incidencia();
    }
  });
}

function grabar() {
  if (grabacion) {
    grabacion.stop();
    return;
  }
  const bloques: Blob[] = [];
  const stream = canvas.captureStream(30);
  grabacion = new MediaRecorder(stream, { mimeType: "video/webm" });
  grabacion.addEventListener("dataavailable", (e) => bloques.push(e.data));
  grabacion.addEventListener("stop", () => {
    descargar(new Blob(bloques, { type: "video/webm" }), "U45.webm");
    stream.getTracks().forEach((p) => p.stop());
    grabacion = null;
    $("detener").hidden = true;
    $("video").disabled = false;
  });
  grabacion.start();
  $("detener").hidden = false;
  $("video").disabled = true;
  reproducir(true);
}
function guardarBalance() {
  descargar(new Blob([balance(turno)], { type: "text/csv" }), "balance-turno.csv");
}

function teclado(e: KeyboardEvent) {
  if (!(e.target instanceof Element) || !turno || $("dialogo").open || e.ctrlKey || e.altKey || e.metaKey) return;
  if (e.target.matches("input:not([type=range],[type=checkbox]),select"))
    return;
  if (e.key === "/") $("buscador").select();
  else if (e.key === " " && !e.target.matches("button,summary,[type=checkbox]"))
    reproducir(pausa);
  else if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
    const paso = (celda() ? 1 : 60) * (e.shiftKey ? 10 : 1);
    sincronizar();
    mover(t + (e.key === "ArrowLeft" ? -paso : paso));
  } else return;
  e.preventDefault();
}

async function iniciar() {
  await cargar(await recurso("turno.jsonl.gz"));
  simulador();
  const pulsar = (id: string, accion: () => void) => $(id).addEventListener("click", accion);
  for (const m of [...Object.keys(VISTAS), ...Object.keys(PISOS)]) pulsar(m, () => vista(m));
  pulsar("oficinas", () => vista("baja"));
  pulsar("play", () => reproducir(pausa));
  $("barra").addEventListener("input", () => mover(+$("barra").value));
  $("vel").addEventListener("change", () => {
    sincronizar();
    mover(t);
  });
  pulsar("menu", () => $("menu").hidePopover());
  pulsar("guardar", () => descargar(new Blob([bytes]), "turno.jsonl.gz"));
  pulsar("abrir", () => $("archivo").click());
  $("archivo").addEventListener("change", async () => {
    const archivo = $("archivo").files?.[0];
    if (archivo) await abrir(archivo.arrayBuffer());
    $("archivo").value = "";
  });
  pulsar("captura", () => canvas.toBlob((b) => b && descargar(b, "U45.png")));
  pulsar("csv", guardarBalance);
  pulsar("video", grabar);
  pulsar("interior", () => {
    interior = !interior;
    pulsado("interior", interior);
    mover(t);
  });
  pulsar("detener", grabar);
  pulsar("codigo", async () => {
    await navigator.clipboard.writeText(turno.meta.runId);
    avisar("Código de ejecución copiado");
  });
  document.addEventListener("keydown", teclado);
  // Tras pulsar con el ratón, el espacio vuelve a reproducir en vez de repetir el botón.
  document.addEventListener(
    "click",
    (e) => e.detail && e.target instanceof Element && e.target.closest<HTMLElement>("button,summary")?.blur(),
  );
}
$("aviso")
  .querySelector("button")!
  .addEventListener("click", () => $("aviso").hidePopover());
iniciar()
  .catch(fallo)
  .finally(() => document.body.classList.remove("cargando"));
