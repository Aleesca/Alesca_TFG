import {
  avanceEn,
  clave,
  exigir,
  faseEn,
  inflar,
  leer,
} from "./turno.mjs";
import { escena } from "./escena.mjs";
import { linea } from "./linea.mjs";
import { lista } from "./lista.mjs";
import { colores, estado, repartir } from "./nave.mjs";
import { ALERTAS, ESTADOS, LINEAS, fase, modelo, puesto } from "./nombres.mjs";
import { COLOR } from "./pieza.mjs";

const $ = (id) => document.getElementById(id);
const canvas = $("escena");
// Desde esta velocidad las personas se desplazan sin mover las piernas.
const SIN_ZANCADA = 30;
const VISTAS = ["planta", "plano", "foco", "pieza"],
  PISOS = ["baja", "oficina2", "oficina3"];
const COLORES_PIEZA = [
  ["En curso", COLOR.ahora],
  ["Bruto", COLOR.bruto],
  ["Semiacabado", COLOR.semi],
  ["Acabado", COLOR.final],
];
const COLORES_TAPA = [
  ["Sobrematerial de junta", 0x138787],
  ["Sobremedida de los alojamientos", 0xf19a18],
  ["Aprietes", 0x365d9b],
];
const hex = (tono) => "#" + tono.toString(16).padStart(6, "0");
for (const [k, tono] of Object.entries(colores))
  document.documentElement.style.setProperty("--" + k, hex(tono));
const formato = (n) => n.toLocaleString("es-ES", { maximumFractionDigits: 3 });
const milimetros = (v) =>
  v.toLocaleString("es-ES", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
const hora = (t) => new Date(t * 1000).toISOString().slice(11, 19);
const duracion = (s) =>
  s < 120
    ? Math.ceil(s) + " s"
    : s < 3600
      ? Math.ceil(s / 60) + " min"
      : Math.floor(s / 3600) + " h " + Math.floor((s % 3600) / 60) + " min";
const json = async (archivo) => (await fetch(archivo)).json();
async function recurso(ruta) {
  const respuesta = await fetch(ruta, { cache: "no-store" });
  exigir(respuesta.ok, "No se pudo leer " + ruta);
  return respuesta.arrayBuffer();
}
let turno,
  graficos,
  puestos,
  equipos,
  bytes,
  seleccion,
  t,
  ancla,
  instante,
  grabacion,
  ultimo;
let modo = "planta",
  pausa = true,
  velocidad,
  cuadro,
  retirada;
const celda = () => modo === "pieza";
const unidad = () => turno.modelo.unidades[seleccion];
const pulsado = (id, activo) => $(id).setAttribute("aria-pressed", activo);

function avisar(texto) {
  $("aviso").firstElementChild.textContent = texto;
  $("aviso").showPopover();
  clearTimeout(retirada);
  retirada = setTimeout(() => $("aviso").hidePopover(), 8000);
}
const fallo = (e) => avisar(e.message);

function descargar(blob, archivo) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = archivo;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function seleccionar(i) {
  seleccion = i;
  puestos.elegida(i);
  tiempo.puesto(unidad());
  $("nombre").textContent = puesto(unidad());
  $("equipo").textContent = modelo(equipos[i].modelo);
  ultimo = null;
  if (celda()) vista("pieza");
  else if (modo === "foco" || PISOS.includes(modo)) vista("foco");
  else actualizar();
}

function mover(valor) {
  t = Math.max(+$("barra").min, Math.min(valor, +$("barra").max));
  ancla = performance.now();
  instante = t;
  velocidad = Number($("vel").value);
  actualizar();
}
function saltar(destino) {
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

function leyenda(tapa) {
  const muestra = (texto, tono, k) => {
    const s = document.createElement("span"),
      i = document.createElement("i");
    i.className = "forma";
    if (k) i.dataset.estado = k;
    else i.style.background = hex(tono);
    s.append(i, texto);
    if (k) s.append(document.createElement("output"));
    return s;
  };
  $("leyenda").replaceChildren(
    ...(celda()
      ? (tapa ? COLORES_TAPA : COLORES_PIEZA).map(([texto, tono]) =>
          muestra(texto, tono),
        )
      : Object.entries(ESTADOS).map(([k, texto]) => muestra(texto, null, k))),
  );
}
function vista(destino) {
  sincronizar();
  const cambio = celda() !== (destino === "pieza");
  modo = destino;
  const oficinas = PISOS.includes(modo);
  for (const id of [...VISTAS, ...PISOS]) pulsado(id, modo === id);
  pulsado("oficinas", oficinas);
  $("pisos").hidden = !oficinas;
  if (cambio || !$("vel").length) {
    $("vel").replaceChildren(
      ...(celda() ? [0.25, 1, 4, 10] : [1, 10, 30, 60, 120]).map(
        (v) => new Option(formato(v) + "×", v),
      ),
    );
    $("vel").value = celda() ? 1 : 60;
  }
  const tapa = celda() && unidad().recurso === "centro_tapa";
  leyenda(tapa);
  $("nota").textContent = tapa
    ? "Las trayectorias son las de la receta, contrastadas con Fusion Manufacture. La herramienta espera en el punto de cambio la reserva de tiempo de cada fase. El doble brazo, los gestos y el momento de cada apriete dentro de la fase son ilustrativos."
    : celda()
      ? "Las superficies del CAD se agrupan por operación. El orden de las pasadas, los giros y las herramientas del cigüeñal son ilustrativos. La duración es la del motor."
      : oficinas
        ? "La ocupación de las oficinas es ilustrativa."
        : "Los gestos, su reparto dentro de cada fase, el pórtico de los cigüeñales, las carreras sin fuente y la circulación por pasillos son ilustrativos. La duración de la fase es la del motor. La vista no acredita holguras, ergonomía ni colisiones.";
  ultimo = null;
  graficos.vista(modo, seleccion);
  mover(t);
}

function detalle(ahora) {
  const actual = faseEn(turno.porPuesto.get(clave(unidad())) ?? [], ahora);
  if (!actual) {
    graficos.vacio();
    return "Sin pieza todavía";
  }
  const { e, hecho, total } = actual;
  if (e.operacion === "TAP-01") {
    const { v, pose, corte_s } = graficos.tapa(
      turno.porPuesto.get(clave(unidad())),
      ahora,
      ahora < e.fin_s ? e : undefined,
    );
    const partes = [];
    if (pose) {
      partes.push(
        ["X", "Y", "Z"]
          .map((eje, i) => eje + " " + milimetros(pose.xyz[i]))
          .join("  "),
      );
      partes.push(
        pose.avance && ahora < e.fin_s
          ? formato(pose.avance) + " mm/min"
          : "Sin corte",
      );
    }
    if (corte_s) partes.push(milimetros(v) + " cm³ de junta");
    return partes.join(", ");
  }
  const { op, f, hechas } = avanceEn(turno.modelo.ruta, actual);
  const pasada = graficos.pieza(e.familia, op, f, hechas, ahora);
  return pasada && f > 0 && f < 1 ? "Superficie " + pasada.join(" de ") : "";
}

const nombre = (e) =>
  e.fase
    ? fase(turno.modelo.ruta[e.operacion].fases[e.fase - 1].nombre)
    : "Preparación o tarea auxiliar";
function piezas({ familia, piezas: ids }) {
  if (!ids?.length) return "";
  return (
    LINEAS[familia] +
    " " +
    (ids.length > 4
      ? ids[0] + " y " + (ids.length - 1) + " más"
      : ids.join(", "))
  );
}
function panel(e, ahora) {
  const k = estado(e);
  $("ahora").querySelector("i").dataset.estado = k;
  $("ahora").querySelector("b").textContent = ESTADOS[k];
  const tarea = !e
    ? ""
    : e.tipo === "incidentes"
      ? e.decision === "reanudar"
        ? "Al reparar sigue la misma pieza"
        : "Al reparar queda libre"
      : e.operacion
        ? nombre(e)
        : "";
  const datos = [
    ["Código", e?.operacion ?? unidad().bloque],
    ["Tarea", tarea],
    ["Pieza", e ? piezas(e) : ""],
    ["Operario", e?.persona == null ? "" : String(e.persona + 1)],
    ["Horario", e ? hora(e.inicio_s) + " a " + hora(e.fin_s) : ""],
  ];
  $("dato").replaceChildren(
    ...datos.flatMap(([titulo, valor]) => {
      const dt = document.createElement("dt"),
        dd = document.createElement("dd");
      dt.textContent = titulo;
      dd.textContent = valor || "–";
      dd.title = valor;
      return [dt, dd];
    }),
  );
  $("ciclo").textContent = e?.ciclo ? "Ciclo " + e.ciclo + " del motor." : "";
  const ciclo = turno.ciclos.get(e?.ciclo);
  const historial = turno.porPuesto.get(clave(unidad())) ?? [];
  $("sub").textContent = ciclo ? "Fases del ciclo" : "Próximas tareas";
  $("lista").replaceChildren(
    ...(ciclo ?? historial.filter((p) => p.inicio_s > ahora).slice(0, 20)).map(
      (f) => {
        const boton = document.createElement("button"),
          cuando = document.createElement("time"),
          texto = document.createElement("span");
        cuando.textContent = hora(f.inicio_s);
        texto.textContent = f.tipo === "fases" ? nombre(f) : ESTADOS[estado(f)];
        boton.append(cuando, texto);
        boton.setAttribute("aria-current", f === e);
        boton.addEventListener("click", () => saltar(f.inicio_s));
        return boton;
      },
    ),
  );
  $("lista")
    .querySelector("[aria-current=true]")
    ?.scrollIntoView({ block: "nearest" });
}
function actualizar() {
  $("hora").textContent = hora(t);
  $("barra").value = t;
  $("barra").setAttribute("aria-valuetext", hora(t));
  tiempo.instante(t);
  const ocupadas = new Map(),
    viajes = [];
  for (const e of turno.activos(t))
    if (e.tipo === "misiones") viajes.push(e);
    else if (e.tipo !== "colas" && e.recurso) ocupadas.set(clave(e), e);
  const estados = turno.modelo.unidades.map((u) =>
    estado(ocupadas.get(clave(u))),
  );
  puestos.estados(estados);
  const cuenta = Object.groupBy(estados, (k) => k);
  $("n_alertas").textContent = estados.filter((k) => ALERTAS.has(k)).length;
  for (const s of $("leyenda").querySelectorAll("[data-estado]"))
    s.parentElement.lastElementChild.textContent =
      cuenta[s.dataset.estado]?.length ?? 0;
  const actual = ocupadas.get(clave(unidad()));
  $("progreso").value = actual
    ? (t - actual.inicio_s) / (actual.fin_s - actual.inicio_s)
    : 0;
  $("resto").textContent = actual ? "Quedan " + duracion(actual.fin_s - t) : "";
  if (ultimo !== actual) {
    panel(actual, t);
    ultimo = actual;
  }
  if (celda()) $("lectura").textContent = detalle(t);
  else {
    const { presentes, gesto } = graficos.planta(
      turno.porPuesto,
      ocupadas,
      viajes,
      t,
      seleccion,
      pausa || velocidad < SIN_ZANCADA,
    );
    $("lectura").textContent =
      modo === "foco" && gesto
        ? gesto
        : presentes +
          " operarios trabajando, " +
          viajes.length +
          " transportes en marcha";
  }
  for (const [f, en_curso, acabadas] of turno.indicadores(t))
    $("p_" + f).textContent = en_curso + " en curso, " + acabadas + " acabadas";
}

async function cargar(b) {
  const nuevo = await leer(b);
  if (turno)
    exigir(
      JSON.stringify(turno.modelo) === JSON.stringify(nuevo.modelo),
      "Ese turno es de otro modelo de planta",
    );
  if (!graficos) {
    const [glb, caras, catalogo, solidos, caminos, a_pie, fichas, implantacion] =
      await Promise.all([
        recurso("tapa.glb"),
        recurso("junta.bin").then((x) => new Float32Array(x)),
        recurso("nave.glb.gz").then(inflar),
        recurso("piezas.bin.gz").then(inflar),
        json("pasillos.json"),
        json("a_pie.json"),
        json("maquinas.json"),
        json("implantacion.json"),
      ]);
    const maquinas = Object.fromEntries(
      await Promise.all(
        Object.keys(fichas).map(async (id) => [
          id,
          await inflar(await recurso("maquinas/" + id + ".glb.gz")),
        ]),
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
        piezas: new Uint8Array(solidos),
        caminos,
        a_pie,
        fichas,
        implantacion,
        maquinas,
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
  const { inicio_s, fin_s, fallo: averia } = turno.config;
  $("barra").min = inicio_s;
  $("barra").max = fin_s;
  t = averia?.inicio_s ?? inicio_s;
  seleccion = turno.modelo.unidades.findIndex((u) =>
    averia
      ? u.recurso === averia.recurso && u.unidad === averia.unidad
      : u.recurso === "centro_tapa",
  );
  $("run").textContent = averia
    ? "Avería en " +
      puesto(unidad()).toLowerCase() +
      " a las " +
      hora(t).slice(0, 5)
    : "Turno de referencia";
  $("codigo").lastElementChild.textContent = turno.meta.runId.slice(0, 8);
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
async function abrir(b) {
  document.body.classList.add("cargando");
  try {
    await cargar(await b);
  } catch (e) {
    // Un archivo sin comprimir o cortado falla dentro del navegador, con un mensaje en inglés.
    avisar(
      e instanceof TypeError || e instanceof SyntaxError
        ? "El archivo no contiene un turno"
        : e.message,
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
      .map((u) => new Option(puesto(u), u.unidad)),
  );
  $("nuevo").disabled = false;
  $("nuevo").addEventListener("click", () => {
    reproducir(false);
    $("cuando").value = hora(Math.min(turno.config.fin_s - 1, t));
    $("centro").value =
      unidad().recurso === "centro_tapa" ? unidad().unidad : 0;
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
      $("estado").textContent = error.message;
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
  const bloques = [];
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
function balance() {
  const filas = ["familia,inicial,entradas,buenas,rechazos,final"];
  for (const [f, v] of Object.entries(turno.balance))
    filas.push(
      [f, v.inicial, v.entradas, v.buenas, v.rechazos, v.final].join(","),
    );
  descargar(
    new Blob([filas.join("\n")], { type: "text/csv" }),
    "balance-turno.csv",
  );
}

function teclado(e) {
  if (!turno || $("dialogo").open || e.ctrlKey || e.altKey || e.metaKey) return;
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
  const pulsar = (id, accion) => $(id).addEventListener("click", accion);
  for (const m of [...VISTAS, ...PISOS]) pulsar(m, () => vista(m));
  pulsar("oficinas", () => vista("baja"));
  pulsar("play", () => reproducir(pausa));
  $("barra").addEventListener("input", (e) => mover(+e.target.value));
  $("vel").addEventListener("change", () => {
    sincronizar();
    mover(t);
  });
  pulsar("menu", () => $("menu").hidePopover());
  pulsar("guardar", () => descargar(new Blob([bytes]), "turno.jsonl.gz"));
  pulsar("abrir", () => $("archivo").click());
  $("archivo").addEventListener("change", async (e) => {
    const [archivo] = e.target.files;
    if (archivo) await abrir(archivo.arrayBuffer());
    e.target.value = "";
  });
  pulsar("captura", () => canvas.toBlob((b) => descargar(b, "U45.png")));
  pulsar("csv", balance);
  pulsar("video", grabar);
  pulsar("detener", grabar);
  pulsar("codigo", async () => {
    await navigator.clipboard.writeText(turno.meta.runId);
    avisar("Código de ejecución copiado");
  });
  document.addEventListener("keydown", teclado);
  // Tras pulsar con el ratón, el espacio vuelve a reproducir en vez de repetir el botón.
  document.addEventListener(
    "click",
    (e) => e.detail && e.target.closest?.("button,summary")?.blur(),
  );
}
$("aviso")
  .querySelector("button")
  .addEventListener("click", () => $("aviso").hidePopover());
iniciar()
  .catch(fallo)
  .finally(() => document.body.classList.remove("cargando"));
