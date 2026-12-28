import { leer, clave, recorrido, exigir } from "./turno.mjs";
import { escena } from "./escena.mjs";
import { colores, estado } from "./nave.mjs";

const $ = (id) => document.getElementById(id);
const canvas = document.querySelector("canvas");
const nombres = {
  libre: "Libre",
  manual: "Manual",
  fases: "Automático",
  esperas_personal: "Espera de personal",
  incidentes: "Parada",
  bloqueos: "Bloqueo",
};
const formato = (n) => n.toLocaleString("es-ES", { maximumFractionDigits: 3 });
const hora = (t) => new Date(t * 1000).toISOString().slice(11, 23);
async function recurso(ruta) {
  const respuesta = await fetch(ruta, { cache: "no-store" });
  exigir(respuesta.ok, "No se pudo leer " + ruta);
  return respuesta.arrayBuffer();
}
let turno, graficos, ruta, bytes, seleccion, t, ancla, instante, grabacion, ultimo;
let modo = "planta",
  pausa = true,
  guardado,
  velocidad,
  cuadro;
const ensayo = () => modo === "demo";
const celda = () => ensayo() || modo === "tapa";
const unidad = () => turno.modelo.unidades[seleccion];
const fallo = (e) => ($("mensaje").textContent = e.message);
const nombre = (e) =>
  e.fase
    ? turno.modelo.ruta[e.operacion].fases[e.fase - 1].nombre.replaceAll("_", " ")
    : "Preparación / auxiliar";

function descargar(blob, archivo) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = archivo;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function seleccionar(i) {
  seleccion = i;
  $("puesto").selectedIndex = i;
  ultimo = null;
  if (celda() && unidad().recurso !== "centro_tapa") vista("planta");
  else if (modo === "foco" || $("oficinas").value) vista("foco");
  else actualizar();
}

function mover(valor) {
  t = Math.max(+$("barra").min, Math.min(valor, +$("barra").max));
  ancla = performance.now();
  instante = t;
  velocidad = Number($("vel").value);
  actualizar();
}

function sincronizar() {
  if (!pausa) t = Math.min(+$("barra").max, instante + ((performance.now() - ancla) * velocidad) / 1000);
}
function reproducir(activo) {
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

function vista(destino) {
  sincronizar();
  const anterior = ensayo(),
    cambio = celda() !== ["demo", "tapa"].includes(destino);
  if (destino === "demo" && !anterior) {
    guardado = { t, modo, vel: $("vel").value };
    reproducir(false);
  }
  modo = destino;
  if (anterior && !ensayo()) {
    pausa = true;
    t = guardado.t;
    $("play").textContent = "Reproducir";
  }
  if (celda() && unidad().recurso !== "centro_tapa")
    seleccion = turno.modelo.unidades.findIndex((u) => u.recurso === "centro_tapa");
  $("puesto").selectedIndex = seleccion;
  $("puesto").disabled = ensayo();
  for (const id of ["planta", "plano", "foco", "tapa", "demo"]) $(id).classList.toggle("activo", modo === id);
  $("oficinas").value = ["baja", "oficina2", "oficina3"].includes(modo) ? modo : "";
  $("demo").textContent = ensayo() ? "Volver al turno" : "Ensayar planeado R80";
  $("demo").hidden = unidad().recurso !== "centro_tapa";
  $("barra").min = ensayo() ? 0 : turno.config.inicio_s;
  $("barra").max = ensayo() ? ruta.fin : turno.config.fin_s;
  $("limite").textContent = ensayo() ? "s de avance · turno en pausa" : "de 08:00 a 16:00 · tiempo simulado";
  if (cambio || !$("vel").length || anterior || ensayo()) {
    $("vel").replaceChildren(
      ...(celda() ? [0.25, 1, 4, 10] : [1, 10, 30, 60, 120]).map((v) => new Option(v + "×", v)),
    );
    $("vel").value = anterior && destino === guardado.modo ? guardado.vel : celda() ? 1 : 60;
  }
  $("leyenda").replaceChildren();
  if ($("oficinas").value)
    $("leyenda").textContent =
      modo === "baja"
        ? "SUP-08 · Vestuarios, aseos, recepción, comedor y cocina"
        : "SUP-08 · Puestos de trabajo y sala de reuniones · Ocupación ilustrativa";
  else if (celda())
    $("leyenda").textContent = ensayo()
      ? "Turquesa · sobrematerial de junta   /   Dorado · plaquitas de la fresa"
      : "Tapa terminada · siete ejes de mandrinado en naranja · sin trayectoria atribuida a E1";
  else
    for (const [k, v] of Object.entries(nombres)) {
      const s = document.createElement("span"),
        i = document.createElement("i");
      i.style.background = "#" + colores[k].toString(16).padStart(6, "0");
      s.append(i, v);
      $("leyenda").append(s);
    }
  $("nota").textContent = ensayo()
    ? "Estudio de Blender. Solo avance, sin enlaces ni rápidos. La fresa cambia de posición entre tramos. Sin verificación CAM."
    : celda()
      ? "Los tiempos corresponden a E1. R80 se reproduce aparte porque faltan enlaces y tiempos de amarre conciliados."
      : "Usa Ver puesto para acercarte. Los operarios aparecen durante su intervención. Los gestos y la circulación por pasillos son ilustrativos.";
  $("personal").hidden = celda();
  $("pista").hidden = ensayo();
  $("titulo").textContent = ensayo() ? "Planeado · estudio R80" : "Producción acumulada";
  ultimo = null;
  graficos.vista(modo, seleccion);
  mover(ensayo() ? 0 : t);
}

function lista(filas, actual, texto) {
  $("lista").replaceChildren(
    ...filas.map((f) => {
      const boton = document.createElement("button");
      boton.textContent = texto(f);
      boton.classList.toggle("activo", actual === f);
      boton.addEventListener("click", () => {
        reproducir(false);
        mover(f.inicio_s ?? f.inicio);
      });
      return boton;
    }),
  );
}
function detalle() {
  const { i, xy } = ruta.pose(t);
  const v = graficos.detalle(t, { xy });
  const r = turno.modelo.tapa;
  $("etiqueta").textContent = "R80 · ensayo independiente";
  $("op").textContent = "Tramo " + (i + 1) + " de 7";
  $("kpi").textContent = formato(v) + " cm³ retirados · " + formato(v * r.densidad) + " g";
  $("dato").textContent = [
    r.fresa.fresa,
    formato(r.fresa.vf_mm_min) + " mm/min",
    formato(r.fresa.n_rpm) + " rpm",
    "X " + formato(xy[0]) + " · Y " + formato(xy[1]) + " mm",
  ].join("\n");
  if (ultimo !== i) {
    ultimo = i;
    $("sub").textContent = "Avance acumulado";
    lista(
      ruta.pasos,
      ruta.pasos[i],
      (p) =>
        hora(p.inicio).slice(6) +
        " s  ·  " +
        (p === ruta.pasos[5] ? "Arco R80" : p === ruta.pasos[6] ? "Residual" : "Recta") +
        " · " +
        formato(p.l) +
        " mm",
    );
  }
}

function panel(e, ahora) {
  const u = unidad(),
    k = clave(u);
  $("demo").hidden = u.recurso !== "centro_tapa";
  $("etiqueta").textContent = $("oficinas").value
    ? $("oficinas").selectedOptions[0].text
    : u.bloque + " · U" + u.unidad + "  /  " + nombres[estado(e)];
  $("op").textContent = e?.operacion ?? nombres[estado(e)];
  const historial = turno.porPuesto.get(k) ?? [];
  const siguientes = historial.filter((p) => p.inicio_s > ahora);
  const ciclo = turno.ciclos.get(e?.ciclo);
  const filas = ciclo ?? siguientes.slice(0, 8);
  const dato = [nombres[estado(e)]];
  if (e) {
    if (e.operacion && e.fase != null) dato.push(nombre(e));
    if (e.piezas.length) dato.push(e.familia + " · " + e.piezas.join(", "));
    if (e.visitas) dato.push("Visita " + [...new Set(e.visitas)].join(", ") + " · ciclo " + e.ciclo);
    if (e.persona != null) dato.push(u.grupo + " · persona " + e.persona);
    if (e.decision) dato.push("Al terminar · " + e.decision);
    dato.push(hora(e.inicio_s) + " – " + hora(e.fin_s));
  }
  $("dato").textContent = dato.join("\n");
  $("sub").textContent = ciclo ? "Fases del ciclo" : "Próximos eventos";
  lista(
    filas,
    e,
    (f) => hora(f.inicio_s).slice(0, 8) + " · " + (f.tipo === "fases" ? nombre(f) : nombres[estado(f)]),
  );
}
function actividad(e) {
  const tramo = ensayo() ? ruta.pasos[ultimo] : e;
  const a = ensayo() ? tramo.inicio : tramo?.inicio_s,
    b = ensayo() ? tramo.fin : tramo?.fin_s;
  $("progreso").value = tramo ? (t - a) / (b - a) : 0;
  $("resto").textContent = tramo ? formato(Math.max(0, b - t)) + " s restantes" : "Sin tarea asignada";
}
const color = (e) => "#" + colores[estado(e)].toString(16).padStart(6, "0");
function pista() {
  const { inicio_s: a, fin_s: b } = turno.config;
  const posicion = (segundos) => ((segundos - a) / (b - a)) * 100 + "%";
  let cursor = a;
  const tramos = [];
  for (const e of turno.porPuesto.get(clave(unidad())) ?? []) {
    if (e.inicio_s > cursor) tramos.push(color(null) + " " + posicion(cursor) + " " + posicion(e.inicio_s));
    tramos.push(color(e) + " " + posicion(e.inicio_s) + " " + posicion(e.fin_s));
    cursor = e.fin_s;
  }
  if (cursor < b) tramos.push(color(null) + " " + posicion(cursor) + " 100%");
  $("pista").style.background =
    tramos.length > 1 ? "linear-gradient(90deg," + tramos.join(",") + ")" : tramos[0].split(" ")[0];
}
function actualizar() {
  $("hora").textContent = ensayo() ? t.toFixed(3) + " s" : hora(t);
  $("barra").value = t;
  if (ensayo()) {
    detalle();
    actividad();
    return;
  }
  const ahora = t;
  const activas = turno.activos(ahora),
    ocupadas = new Map(),
    viajes = [];
  let cola = 0;
  for (const e of activas) {
    if (e.tipo === "misiones") viajes.push(e);
    else if (e.tipo === "colas") cola++;
    else if (e.recurso) ocupadas.set(clave(e), e);
  }
  const actual = ocupadas.get(clave(unidad()));
  if (ultimo === null) pista();
  actividad(actual);
  if (ultimo !== actual) {
    if (celda()) graficos.detalle(0, null);
    panel(actual, ahora);
    ultimo = actual;
  }
  if (!celda()) {
    const personas = graficos.planta(ocupadas, viajes, ahora, seleccion);
    $("personal").textContent = personas + " operarios en intervención";
  }
  const datos = turno.indicadores(ahora);
  const texto = datos.flat().join() + ":" + cola + ":" + viajes.length;
  if ($("kpi").dataset.valor !== texto || !$("kpi").firstElementChild) {
    const tabla = document.createElement("table");
    for (const fila of [["Línea", "En curso", "Salidas"], ...datos]) {
      const tr = tabla.insertRow();
      for (const valor of fila) tr.insertCell().textContent = valor;
    }
    $("kpi").replaceChildren(tabla, cola + " en cola · " + viajes.length + " misiones");
    $("kpi").dataset.valor = texto;
  }
}

async function cargar(b) {
  const nuevo = await leer(b);
  if (turno)
    exigir(
      JSON.stringify(turno.modelo) === JSON.stringify(nuevo.modelo),
      "El modelo no coincide con esta escena",
    );
  const camino = recorrido(nuevo.modelo.tapa);
  if (!graficos) {
    const [glb, caras, nave, vias] = await Promise.all(
      ["tapa.glb", "junta.bin", "nave.glb.gz", "pasillos.json"].map(recurso),
    );
    const catalogo = await new Response(
      new Blob([nave]).stream().pipeThrough(new DecompressionStream("gzip")),
    ).arrayBuffer();
    graficos = await escena(
      canvas,
      nuevo.modelo,
      glb,
      new Float32Array(caras),
      catalogo,
      JSON.parse(new TextDecoder().decode(vias)),
      seleccionar,
    );
  }
  turno = nuevo;
  bytes = b;
  ruta = camino;
  t = turno.config.inicio_s;
  seleccion = turno.modelo.unidades.findIndex((u) => u.recurso === "centro_tapa");
  $("puesto").replaceChildren(...turno.modelo.unidades.map((u) => new Option(u.bloque + " · U" + u.unidad)));
  const incidente = turno.config.fallo;
  if (incidente) {
    seleccion = turno.modelo.unidades.findIndex(
      (u) => u.recurso === incidente.recurso && u.unidad === incidente.unidad,
    );
    t = incidente.inicio_s;
  }
  $("run").textContent =
    (incidente ? "Avería TAP-01 · " + hora(t).slice(0, 8) : "Referencia") + "  /  " + turno.meta.runId;
  $("mensaje").textContent = "";
  modo = "planta";
  pausa = true;
  $("play").textContent = "Reproducir";
  vista("planta");
}

function simulador() {
  const canal = window.chrome.webview;
  $("centro").replaceChildren(
    ...turno.modelo.unidades
      .filter((u) => u.recurso === "centro_tapa")
      .map((u) => new Option(u.bloque + " · U" + u.unidad, u.unidad)),
  );
  $("nuevo").disabled = false;
  $("nuevo").addEventListener("click", () => {
    reproducir(false);
    $("cuando").value = hora(Math.min(turno.config.fin_s - 1, ensayo() ? guardado.t : t)).slice(0, 8);
    $("centro").value = unidad().recurso === "centro_tapa" ? unidad().unidad : 0;
    $("estado").textContent = "";
    $("dialogo").showModal();
  });
  $("cerrar").addEventListener("click", () => $("dialogo").close());
  $("tipo").addEventListener("change", () => ($("incidencia").hidden = $("tipo").value === "base"));
  $("caso").addEventListener("submit", (e) => {
    e.preventDefault();
    $("estado").textContent = "Calculando y comprobando los recorridos…";
    $("ejecutar").disabled = $("cerrar").disabled = $("tipo").disabled = $("incidencia").disabled = true;
    const orden =
      $("tipo").value === "base"
        ? "base"
        : [$("centro").value, $("cuando").valueAsNumber / 1000, $("duracion").valueAsNumber].join(" ");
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
      await cargar(await recurso($("tipo").value === "base" ? "turno.jsonl.gz" : "averia.jsonl.gz"));
      $("dialogo").close();
    } catch (error) {
      $("estado").textContent = error.message;
    } finally {
      $("ejecutar").disabled = $("cerrar").disabled = $("tipo").disabled = $("incidencia").disabled = false;
    }
  });
}

async function iniciar() {
  await cargar(await recurso("turno.jsonl.gz"));
  simulador();
  $("oficinas").addEventListener("change", (e) => vista(e.target.value));
  for (const m of ["planta", "plano", "foco", "tapa"]) $(m).addEventListener("click", () => vista(m));
  $("demo").addEventListener("click", () => vista(ensayo() ? guardado.modo : "demo"));
  $("puesto").addEventListener("change", (e) => seleccionar(e.target.selectedIndex));
  $("play").addEventListener("click", () => reproducir(pausa));
  $("pista").addEventListener("click", (e) =>
    mover(
      turno.config.inicio_s +
        (e.offsetX / $("pista").clientWidth) * (turno.config.fin_s - turno.config.inicio_s),
    ),
  );
  $("barra").addEventListener("input", (e) => mover(+e.target.value));
  $("vel").addEventListener("change", () => {
    sincronizar();
    mover(t);
  });
  $("guardar").addEventListener("click", () => descargar(new Blob([bytes]), "turno.jsonl.gz"));
  $("abrir").addEventListener("click", () => $("archivo").click());
  $("archivo").addEventListener("change", async (e) => {
    try {
      await cargar(await e.target.files[0].arrayBuffer());
    } catch (err) {
      fallo(err);
    }
    e.target.value = "";
  });
  $("captura").addEventListener("click", () => canvas.toBlob((b) => descargar(b, "U45.png")));
  $("csv").addEventListener("click", () => {
    const filas = ["familia,inicial,entradas,buenas,rechazos,final"];
    for (const [f, v] of Object.entries(turno.balance))
      filas.push([f, v.inicial, v.entradas, v.buenas, v.rechazos, v.final].join(","));
    descargar(new Blob([filas.join("\n")], { type: "text/csv" }), "balance-turno.csv");
  });
  $("video").addEventListener("click", () => {
    if (grabacion) {
      grabacion.stop();
      return;
    }
    const bloques = [];
    const stream = canvas.captureStream(30);
    grabacion = new MediaRecorder(stream, { mimeType: "video/webm" });
    grabacion.addEventListener("dataavailable", (e) => bloques.push(e.data));
    grabacion.addEventListener("stop", () => {
      descargar(new Blob(bloques, { type: "video/webm" }), "U45.webm");
      stream.getTracks().forEach((p) => p.stop());
      grabacion = null;
      $("video").textContent = "Grabar";
    });
    grabacion.start();
    $("video").textContent = "Detener";
    reproducir(true);
  });
}
iniciar().catch(fallo);
