import fs from "node:fs";
import path from "node:path";
import type { Archivo, CadKey } from "./schemas.ts";

function findRepoRoot(): string {
  if (process.env.TFG_REPO_ROOT) {
    return fs.realpathSync(process.env.TFG_REPO_ROOT);
  }
  let cursor = process.cwd();
  for (let i = 0; i < 6; i++) {
    const markerA = path.join(cursor, "docs", "definicion-tecnica-piezas.md");
    const markerB = path.join(cursor, "data", "cad", "README.md");
    if (fs.existsSync(markerA) && fs.existsSync(markerB)) {
      return fs.realpathSync(cursor);
    }
    const parent = path.dirname(cursor);
    if (parent === cursor) break;
    cursor = parent;
  }
  throw new Error(
    `No se pudo localizar la raíz del repositorio TFG desde cwd=${process.cwd()}`,
  );
}

export const REPO_ROOT = findRepoRoot();

function validarRepoBlobBase(raw: string): string {
  let parsed: URL;
  try {
    parsed = new URL(raw);
  } catch {
    throw new Error(`REPO_BLOB_BASE inválida: ${raw}`);
  }
  if (parsed.protocol !== "https:") {
    throw new Error(`REPO_BLOB_BASE debe usar HTTPS: ${raw}`);
  }
  if (parsed.hostname !== "github.com") {
    throw new Error(`REPO_BLOB_BASE solo admite origen github.com: ${raw}`);
  }
  if (parsed.username || parsed.password || parsed.search || parsed.hash) {
    throw new Error(
      `REPO_BLOB_BASE no puede incluir credenciales, query ni fragmento: ${raw}`,
    );
  }
  if (!/^\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\/blob\/[A-Za-z0-9_./-]+\/?$/.test(parsed.pathname)) {
    throw new Error(`Ruta de REPO_BLOB_BASE no autorizada: ${parsed.pathname}`);
  }
  const normalizada = parsed.href.endsWith("/") ? parsed.href : `${parsed.href}/`;
  return normalizada;
}

export const REPO_BLOB_BASE = validarRepoBlobBase(
  process.env.REPO_BLOB_BASE ??
    "https://github.com/Aleesca/Alesca_TFG/blob/main/",
);

export function urlArchivoRepo(ruta: string): string {
  const limpia = ruta.replace(/^\/+/, "");
  const segmentos = limpia.split("/").map((seg) => encodeURIComponent(seg));
  return REPO_BLOB_BASE + segmentos.join("/");
}

function escapeHtmlAttr(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

const ETIQUETAS_SVG_PERMITIDAS = new Set([
  "svg",
  "g",
  "rect",
  "circle",
  "ellipse",
  "line",
  "polyline",
  "polygon",
  "path",
  "text",
  "tspan",
  "title",
  "desc",
  "defs",
  "marker",
  "clippath",
  "lineargradient",
  "stop",
]);

const ETIQUETAS_SOCIAL_PERMITIDAS = new Set([
  "article",
  "div",
  "h3",
  "p",
  "span",
  "strong",
  "em",
  "br",
]);

const ATRIBUTOS_PERMITIDOS_FRAGMENTO = new Set([
  "viewbox",
  "role",
  "aria-label",
  "class",
  "id",
  "tabindex",
  "pointer-events",
  "x",
  "y",
  "x1",
  "y1",
  "x2",
  "y2",
  "cx",
  "cy",
  "r",
  "rx",
  "ry",
  "width",
  "height",
  "d",
  "points",
  "fill",
  "fill-opacity",
  "stroke",
  "stroke-width",
  "stroke-dasharray",
  "stroke-linecap",
  "stroke-linejoin",
  "stroke-opacity",
  "opacity",
  "transform",
  "font-family",
  "font-size",
  "font-weight",
  "text-anchor",
  "dominant-baseline",
  "dx",
  "dy",
  "markerwidth",
  "markerheight",
  "refx",
  "refy",
  "orient",
  "marker-end",
  "clip-path",
  "xmlns",
  "style",
  "offset",
  "stop-color",
  "stop-opacity",
]);

function validarFragmentoListaBlanca(
  fragmento: string,
  etiquetasPermitidas: ReadonlySet<string>,
  origen: string,
): void {
  if (/<!(?:doctype|entity)\b/i.test(fragmento)) {
    throw new Error(`Directiva XML/DTD prohibida en ${origen}`);
  }
  const tagRx = /<!--[\s\S]*?-->|<([^>]+)>/g;
  let m: RegExpExecArray | null;
  while ((m = tagRx.exec(fragmento)) !== null) {
    const raw = m[1]?.trim();
    if (!raw || raw.startsWith("/")) continue;
    const nameMatch = /^([A-Za-z0-9:-]+)/.exec(raw);
    const tag = nameMatch?.[1]?.toLowerCase() ?? "";
    if (!etiquetasPermitidas.has(tag)) {
      throw new Error(`Etiqueta no permitida <${tag}> en ${origen}`);
    }
    const attrRx = /([A-Za-z0-9_:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
    let am: RegExpExecArray | null;
    while ((am = attrRx.exec(raw)) !== null) {
      const k = am[1]!.toLowerCase();
      const v = am[2] ?? am[3] ?? "";
      if (k.startsWith("on") || !ATRIBUTOS_PERMITIDOS_FRAGMENTO.has(k)) {
        throw new Error(`Atributo no permitido '${k}' en <${tag}> de ${origen}`);
      }
      if (/(?:javascript:|data:|vbscript:|expression\s*\(|url\s*\(\s*['"]?https?:)/i.test(v)) {
        throw new Error(`Valor peligroso en atributo '${k}' de ${origen}`);
      }
    }
  }
}

let cachedImages: Record<CadKey, string> | null = null;

export function extraerImagenesCad3d(): Record<CadKey, string> {
  if (cachedImages) return cachedImages;
  const diccionarioPath = path.join(
    REPO_ROOT,
    "docs",
    "diccionario-codigos-culata-ciguenal.html",
  );
  const texto = fs.readFileSync(diccionarioPath, "utf-8");
  const keys: CadKey[] = ["hero-cad", "culata-3d", "ciguenal-3d", "tapa-3d"];
  const resultado = {} as Record<CadKey, string>;

  for (const key of keys) {
    const patron = new RegExp(
      `--img-${key}:url\\("(data:image/webp;base64,[A-Za-z0-9+/=]+)"\\)`,
    );
    const match = texto.match(patron);
    if (!match?.[1]) {
      throw new Error(
        `No se encontró el activo Base64 --img-${key} en ${diccionarioPath}`,
      );
    }
    resultado[key] = match[1];
  }

  cachedImages = resultado;
  return resultado;
}

const REEMPLAZOS_DESC_SVG: ReadonlyArray<readonly [string, string]> = [
  [
    "<desc>Transferencia SUP-01-07-OP-IN -&gt; REC-AL / ALM-ENT / Tráfico en esquina TRUNK-W-REC / TRUNK-W-HOR (5,0 m) · Espejos y prioridad de descarga sin invadir el paso directo ALM-ENT ↔ OP-IN.</desc>",
    "<desc>Transferencia desde muelles de recepción hacia recepción de aluminio y almacén de entrada / Tráfico en pasillo oeste de recepción (5,0 m) · Espejos y prioridad de descarga sin invadir el paso directo entre muelles y almacén de entrada.</desc>",
  ],
  [
    "<desc>Enlace barras/forja OP-10 &lt;-&gt; ALM-ENT / Cruce TRUNK-W-INT (5,0 m) con barrera TRUNK-SEP-FE (5,0 m) · Cruce ortogonal señalizado con prioridad de retorno hacia cabecera Oeste sin entrar en pasillos Al.</desc>",
    "<desc>Enlace de barras y forja de acero con el almacén de entrada / Cruce oeste entre el pasillo transversal y el corredor separador aluminio-acero (5,0 m) · Cruce ortogonal señalizado con prioridad de retorno hacia cabecera oeste sin entrar en pasillos de aluminio.</desc>",
  ],
  [
    "<desc>Contenedores cerrados viruta Al (CUL-01/TAP-01 -&gt; SUP-05-06) / Flujo longitudinal de acero en TRUNK-CIG (5,0 m) vía TRUNK-E-INT · Contenedores cerrados por lote con franja controlada desde TRUNK-E-INT hacia acceso Sur de SUP-05-06.</desc>",
    "<desc>Contenedores cerrados de viruta de aluminio desde mecanizado pesado de culata y desbaste de tapa hacia virutas y fluidos / Flujo longitudinal de acero en pasillo central del cigüeñal (5,0 m) · Contenedores cerrados por lote con franja controlada hacia acceso sur de virutas y fluidos.</desc>",
  ],
  [
    "<desc>Peatones PED-SUP-E / PED-SUP-N -&gt; PED-N-AL / Tráfico vehicular en extremo Este de TRUNK-AL-C (5,0 m) · Paso peatonal balizado con barrera de retención y espejo convexo (RD 486/1997).</desc>",
    "<desc>Peatones desde laboratorio y pasillo norte de soporte hacia corredor norte de aluminio / Tráfico vehicular en extremo este del pasillo central de aluminio (5,0 m) · Paso peatonal balizado con barrera de retención y espejo convexo (RD 486/1997).</desc>",
  ],
  [
    "<desc>Peatones PED-N-AL -&gt; PED-N-CIG1 / Desembocadura Este de TRUNK-SEP-FE (5,0 m) · Paso peatonal protegido con quitamiedos y señalización prioritaria en cabecera.</desc>",
    "<desc>Peatones entre zona de aluminio y tramo inicial de cigüeñal / Desembocadura este del corredor separador aluminio-acero (5,0 m) · Paso peatonal protegido con quitamiedos y señalización prioritaria en cabecera.</desc>",
  ],
  [
    "<desc>Peatones PED-N-CIG1 -&gt; PED-N-CIG2 / Cruce único de acero sobre TRUNK-CIG (5,0 m) · Paso peatonal protegido con barrera de retención y control visual; elimina CR-I-07/08 previos.</desc>",
    "<desc>Peatones entre tramos de mecanizado y acabado de cigüeñal / Cruce único sobre pasillo central de cigüeñal (5,0 m) · Paso peatonal protegido con barrera de retención y control visual que unifica los pasos previos.</desc>",
  ],
  [
    "<desc>Muelles Oeste salida OUT (Sur) y entrada IN (Norte) · Separación interior de 5,0 m (TRUNK-DIV-W) sin troncal interpuesto a almacenes; persiste riesgo de maniobra en playa exterior común.</desc>",
    "<desc>Muelles oeste de expedición (sur) y recepción (norte) · Separación interior de 5,0 m entre ambos frentes sin pasillo interpuesto a almacenes; persiste riesgo de maniobra en playa exterior común.</desc>",
  ],
  [
    "<desc>Recepción aluminio SUP-01-07-OP-IN -&gt; REC-AL / ALM-ENT / Tráfico en TRUNK-MID1 (5,0 m) · Paso balizado sobre TRUNK-MID1 respetando contacto directo ALM-ENT ↔ OP-IN al Oeste.</desc>",
    "<desc>Recepción de aluminio desde muelles hacia inspección de recepción y almacén de entrada / Tráfico en pasillo transversal oeste de aluminio (5,0 m) · Paso balizado respetando contacto directo entre almacén y entrada al oeste.</desc>",
  ],
  [
    "<desc>Retornos aluminio TAP-04 / CUL-04 hacia ALM-PT / Tráfico transversal N-S en TRUNK-MID2 (5,0 m) y salida a TRUNK-SEP-FE (y=85,0) · Regulación de intersección en eje TRUNK-MID2 manteniendo segregación Al vs Fe.</desc>",
    "<desc>Retornos de lavado y control de tapa y culata hacia almacén de producto terminado / Tráfico transversal norte-sur en pasillo este de aluminio (5,0 m) y salida al corredor separador · Regulación de intersección manteniendo segregación aluminio-acero.</desc>",
  ],
  [
    "<desc>Ida de forja/mecanizado OP-20..80 (fila Norte) / Retorno OP-90..140 y reentrada OP-100 -&gt; WIP-CIG-3 -&gt; OP-120 en TRUNK-CIG-M (6,0 m) · Flujo regulado y segregado en cuna no abrasiva sobre TRUNK-CIG-M sin invadir zona aluminio.</desc>",
    "<desc>Ida de forja y torneado/desbaste de cigüeñal (fila norte) / Retorno de rectificado, acabado y control, con paso de acabado de extremos a lavado en pasillo principal de acero (6,0 m) · Flujo regulado en cuna no abrasiva sin invadir zona aluminio.</desc>",
  ],
  [
    "<desc>Peatones salida PB vestuarios (PED-PROD-W / PED-SUP-N) / Tráfico vehicular en TRUNK-AL-C (5,0 m) · Paso peatonal balizado con barrera de retención y espejo junto a acceso Sur de CUL-01 (RD 486/1997).</desc>",
    "<desc>Peatones salida planta baja de vestuarios hacia pasillo productivo / Tráfico vehicular en pasillo central de aluminio (5,0 m) · Paso peatonal balizado con barrera de retención y espejo junto al acceso sur de fresado de culata (RD 486/1997).</desc>",
  ],
  [
    "<desc>Peatones corredor PED-E / Desembocadura Este de TRUNK-SEP-FE (5,0 m) · Paso peatonal perimetral Este protegido con quitamiedos en cabecera de TRUNK-SEP-FE.</desc>",
    "<desc>Peatones por corredor este / Desembocadura este del corredor separador aluminio-acero (5,0 m) · Paso peatonal perimetral este protegido con quitamiedos en cabecera.</desc>",
  ],
  [
    "<desc>Peatones corredor PED-E / Desembocadura Este de TRUNK-CIG-M (6,0 m) · Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera Este de TRUNK-CIG-M.</desc>",
    "<desc>Peatones por corredor este / Desembocadura este del pasillo principal de cigüeñal (6,0 m) · Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera este.</desc>",
  ],
  [
    "<desc>Peatones corredor PED-E / Desembocadura Este de TRUNK-N (5,0 m) · Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera Este de TRUNK-N.</desc>",
    "<desc>Peatones por corredor este / Desembocadura este del pasillo norte de acero (5,0 m) · Paso balizado protegido con quitamiedos y prioridad peatonal en cabecera este.</desc>",
  ],
];

const RX_RESIDUAL_SVG =
  /(?:SUP-|OP-|ALM-|REC-|TRUNK-|CUL-|TAP-|WIP-|PED-|CR-|CIG-\d|\bPB\b|\bI-50\b|\bU-50\b)/;

function normalizarCifrasTexto(texto: string): string {
  return texto
    .replace(/(?<![\d.])([1-9]\d{0,2}(?:\.\d{3})+)(?![\d.])/g, (m) => m.replaceAll(".", ""))
    .replace(/(\d),(\d)/g, "$1.$2");
}

function normalizarCifrasEnMarkup(markup: string): string {
  return markup.replace(/(<[^>]+>)|([^<]+)/g, (_match, tag: string | undefined, text: string | undefined) =>
    tag !== undefined ? tag : normalizarCifrasTexto(text ?? ""),
  );
}

function sanearSvgPlanta(svgRaw: string, nuevoAria: string, origen: string): string {
  let saneado = svgRaw
    .replace(/\s*data-id="[^"]*"/g, "")
    .replace(/\s*data-layer="[^"]*"/g, "")
    .replace(/aria-label="[^"]*"/, `aria-label="${escapeHtmlAttr(normalizarCifrasTexto(nuevoAria))}"`);

  for (const [viejo, nuevo] of REEMPLAZOS_DESC_SVG) {
    saneado = saneado.replaceAll(viejo, nuevo);
  }

  saneado = normalizarCifrasEnMarkup(saneado);

  const descMatches = saneado.match(/<desc>[\s\S]*?<\/desc>/g) ?? [];
  for (const desc of descMatches) {
    if (RX_RESIDUAL_SVG.test(desc)) {
      throw new Error(`Se detectó un código interno residual tras sanear SVG: ${desc}`);
    }
  }

  validarFragmentoListaBlanca(saneado, ETIQUETAS_SVG_PERMITIDAS, origen);
  return saneado;
}

export interface PlanosComerciales {
  svgLineal: string;
  svgU: string;
  bloqueSocialHtml: string;
}

let cachedPlanos: PlanosComerciales | null = null;

export function extraerPlanosComercialesSaneados(): PlanosComerciales {
  if (cachedPlanos) return cachedPlanos;
  const encajePath = path.join(
    REPO_ROOT,
    "data",
    "distribucion-planta",
    "resultados",
    "encaje-comercial.html",
  );
  const texto = fs.readFileSync(encajePath, "utf-8");
  const svgs = texto.match(/<svg[\s\S]*?<\/svg>/g) ?? [];
  if (svgs.length !== 2) {
    throw new Error(
      `Se esperaban exactamente 2 SVG en encaje-comercial.html; hallados ${svgs.length}`,
    );
  }

  const svgLineal = sanearSvgPlanta(
    svgs[0]!,
    "Plano a escala de la distribución lineal en I comercial compactada (204.6 × 116.2 m; 23774.52 m² en planta baja)",
    "encaje-comercial.html (SVG lineal)",
  );
  const svgU = sanearSvgPlanta(
    svgs[1]!,
    "Plano a escala de la distribución en U comercial compactada (193.0 × 125.2 m; 24163.60 m² en planta baja)",
    "encaje-comercial.html (SVG U)",
  );

  const matchSocial = /<section class="planos-sociales"[^>]*>([\s\S]*?)<\/section>/i.exec(
    texto,
  );
  if (!matchSocial?.[1]) {
    throw new Error("No se encontró el bloque cerrado .planos-sociales en encaje-comercial.html");
  }
  const interiorSocial = matchSocial[1].replace(/<h2>[\s\S]*?<\/h2>/i, "").trim();
  const bloqueSocialHtml = normalizarCifrasEnMarkup(
    `<div class="planos-sociales">${interiorSocial}</div>`,
  );
  validarFragmentoListaBlanca(
    bloqueSocialHtml,
    ETIQUETAS_SOCIAL_PERMITIDAS,
    "encaje-comercial.html (.planos-sociales)",
  );

  cachedPlanos = { svgLineal, svgU, bloqueSocialHtml };
  return cachedPlanos;
}

export function resolverRutaSeguraEnRepo(rutaRelativa: string): string {
  if (
    !rutaRelativa ||
    path.isAbsolute(rutaRelativa) ||
    rutaRelativa.split(/[\\/]/).includes("..")
  ) {
    throw new Error(`Ruta relativa no permitida: ${rutaRelativa}`);
  }
  const candidato = path.resolve(REPO_ROOT, rutaRelativa);
  if (!fs.existsSync(candidato)) {
    throw new Error(`Archivo enlazado inexistente en el repositorio: ${rutaRelativa}`);
  }
  const real = fs.realpathSync(candidato);
  const rel = path.relative(REPO_ROOT, real);
  if (rel.startsWith("..") || path.isAbsolute(rel)) {
    throw new Error(`El archivo apunta fuera de la raíz del repositorio: ${rutaRelativa}`);
  }
  return real;
}

export function validarArchivosEnDisco(archivos: readonly Archivo[]): Archivo[] {
  for (const archivo of archivos) {
    resolverRutaSeguraEnRepo(archivo.ruta);
  }
  return [...archivos];
}
