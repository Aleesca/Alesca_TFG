import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const WEB_DIR = fs.realpathSync(path.resolve(import.meta.dirname, ".."));
const DIST_DIR = fs.realpathSync(path.join(WEB_DIR, "dist"));
const REPO_ROOT = fs.realpathSync(process.env.TFG_REPO_ROOT ?? path.resolve(WEB_DIR, ".."));
const MAX_SVG_BYTES = 2 * 1024 * 1024;

const RUTAS_ESPERADAS = [
  "index.html",
  "completo/index.html",
  "01-programa-y-estrategia-produccion/index.html",
  "02-culata-procesos-amarres-herramientas/index.html",
  "03-tapa-culata-procesos-amarres-herramientas/index.html",
  "04-ciguenal-procesos-amarres-herramientas/index.html",
  "05-simulacion-capacidad-personal-manutencion/index.html",
  "06-equipos-comerciales-y-distribucion-planta/index.html",
  "07-impacto-emplazamiento-y-hoja-de-ruta/index.html",
] as const;

const PATRONES_PROHIBIDOS: readonly RegExp[] = [
  /\bCUL-(?:0[1-4]|R|A|E-0[12]|BRUTO|CIERRES|[1-6])\b/g,
  /\bTAP-(?:0[1-4]|R|[1-6])\b/g,
  /\bOP-(?:10|20|30|40|50|60|70|80|90|95|100|110|120|130|140|IN|OUT)\b/g,
  /\bSUP-0[1-8](?:-\d+)?\b/g,
  /\bALM-(?:ENT|PT)\b/g,
  /\bWIP-(?:CUL|TAP|CIG)[A-Z0-9-]*\b/g,
  /\bESP-(?:CUL|ARA|GAL|OUT|IN)[A-Z0-9-]*\b/g,
  /\bBASE-MAN-CUL\b/g,
  /\bREC-AL(?:-[12])?\b/g,
  /\bQ-(?:REC|CUL|TAP|CIG)[A-Z0-9-]*\b/g,
  /\bREJ(?:-TAP)?\b/g,
  /\bTRUNK-[A-Z0-9-]+\b/g,
  /\bBR-(?:AL|CIG|CORE|U|FE)[A-Z0-9-]*\b/g,
  /\bPED-(?:E|N|PROD|SUP)[A-Z0-9-]*\b/g,
  /\bCR-[IU](?:-COM)?-\d+\b/g,
  /\b[IU]-50(?:-COM)?\b/g,
  /\b(?:3N\/2N|4N\/2N|4N\/3N|5N\/3N|5N\/5N)\b/g,
  /\bPF-CUL-[A-Z0-9]+\b/g,
  /\bUTIL-CUL-0[12]\b/g,
  /\bUT-CUL-[A-Z0-9]+\b/g,
  /\bSUM-PF-01\b/g,
  /\bMAN-CUL\b/g,
  /\b(?:JA[123]|JI[12]|CP[12]|XB[12]?)\b/g,
  /\bPC-(?:CIG|TAP)-\d+\b/g,
  /\bF\d{3}\b/g,
  /\bCIG-[1-6](?:-[1-4])?\b/g,
  /\bV300000\b/g,
  /\b(?:E0|E1|R0|S1|S2|S3)\b/g,
  /\bH-(?:RES|MANT|TRANS)-01\b/g,
  /\b(?:dedicado_96|polivalente_89|MotorPersonal|MotorEstocastico|MotorManutencion|rng_ciclos|sobre_recurso|preempt-resume)\b/g,
  /\b(?:LI-1\.7|ALI-30|P-08)\b/g,
  /\bA-0[1-7]\b/g,
  /\b[GLCTSW]-\d{2}[AB]?\b/g,
  /\b(?:PB|P2\+P3|P2|P3)\b/g,
  /\b(?:revision_estabilizada|revision_JA2|ciclo_preliminar_no_liberado|lista_para_simular|IF-MONTAJE)\b/g,
];

const ATRIBUTOS_TECNICOS_SIN_TEXTO = new Set([
  "href",
  "src",
  "style",
  "d",
  "points",
  "viewbox",
  "class",
  "transform",
  "xmlns",
  "fill",
  "stroke",
  "clip-path",
  "marker-end",
  "data-repo-path",
]);

function decodificarEntidades(texto: string): string {
  return texto
    .replaceAll("&amp;", "&")
    .replaceAll("&lt;", "<")
    .replaceAll("&gt;", ">")
    .replaceAll("&quot;", '"')
    .replaceAll("&#39;", "'")
    .replaceAll("&#x27;", "'")
    .replaceAll("&nbsp;", " ");
}

interface ParsedHtml {
  links: Array<{ href: string; repoPath?: string }>;
  ids: Set<string>;
  duplicateIds: string[];
  atributos: string[];
  textosVisibles: string[];
}

function parseHtmlVisible(contenido: string): ParsedHtml {
  const links: Array<{ href: string; repoPath?: string }> = [];
  const ids = new Set<string>();
  const duplicateIds: string[] = [];
  const atributos: string[] = [];
  const textosVisibles: string[] = [];

  const ignorarPila: string[] = [];
  const tagOrTextRx = /<!--[\s\S]*?-->|<([^>]+)>|([^<]+)/g;

  let m: RegExpExecArray | null;
  while ((m = tagOrTextRx.exec(contenido)) !== null) {
    const tagRaw = m[1];
    const textoRaw = m[2];

    if (textoRaw !== undefined) {
      if (ignorarPila.length === 0) {
        const limpio = decodificarEntidades(textoRaw).trim();
        if (limpio) textosVisibles.push(limpio);
      }
      continue;
    }

    if (!tagRaw) continue;
    const trimmed = tagRaw.trim();
    if (!trimmed || trimmed.startsWith("!")) continue;

    if (trimmed.startsWith("/")) {
      const endName = trimmed.slice(1).trim().toLowerCase();
      if (ignorarPila.length > 0 && ignorarPila[ignorarPila.length - 1] === endName) {
        ignorarPila.pop();
      }
      continue;
    }

    const selfClosing = trimmed.endsWith("/");
    const nameMatch = /^([A-Za-z0-9:-]+)/.exec(trimmed);
    const tagName = nameMatch?.[1]?.toLowerCase() ?? "";
    if (!tagName) continue;

    let esIgnorado = tagName === "style" || tagName === "script";
    let hrefVal: string | undefined;
    let repoPathVal: string | undefined;

    const attrRx = /([A-Za-z0-9_:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
    let am: RegExpExecArray | null;
    while ((am = attrRx.exec(trimmed)) !== null) {
      const k = am[1]!.toLowerCase();
      const v = decodificarEntidades(am[2] ?? am[3] ?? "");
      if (k === "class" && v.split(/\s+/).includes("ruta-archivo")) {
        esIgnorado = true;
      }
      if (k === "id" && v) {
        if (ids.has(v)) duplicateIds.push(v);
        ids.add(v);
      }
      if (tagName === "a" && k === "href" && v) {
        hrefVal = v;
      }
      if (tagName === "a" && k === "data-repo-path" && v) {
        repoPathVal = v;
      }
      if (!ATRIBUTOS_TECNICOS_SIN_TEXTO.has(k) && v && k !== "id") {
        atributos.push(`${k}=${v}`);
      }
    }

    if (hrefVal) {
      links.push({ href: hrefVal, repoPath: repoPathVal });
    }

    if (esIgnorado && !selfClosing) {
      ignorarPila.push(tagName);
    }
  }

  return { links, ids, duplicateIds, atributos, textosVisibles };
}

function validarSvgsXml(contenido: string, nombre: string, errores: string[]): number {
  const svgs = contenido.match(/<svg\b[\s\S]*?<\/svg>/g) ?? [];
  for (let i = 0; i < svgs.length; i++) {
    const svg = svgs[i]!;
    if (Buffer.byteLength(svg, "utf-8") > MAX_SVG_BYTES) {
      errores.push(`[${nombre}] SVG #${i + 1} excede el tamaño máximo permitido (${MAX_SVG_BYTES} bytes)`);
      continue;
    }
    if (/<!(?:doctype|entity)\b/i.test(svg)) {
      errores.push(`[${nombre}] SVG #${i + 1} contiene declaración DTD/ENTITY no permitida`);
      continue;
    }
    try {
      execFileSync("/usr/bin/xmllint", ["--noout", "--nonet", "--nocatalogs", "-"], {
        input: svg,
        timeout: 5000,
        maxBuffer: 1024 * 1024,
        stdio: ["pipe", "pipe", "pipe"],
      });
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      errores.push(`[${nombre}] SVG #${i + 1} no supera validación XML (xmllint): ${msg}`);
    }
  }
  return svgs.length;
}

function listarArchivosRecursivo(dir: string): string[] {
  const salida: string[] = [];
  if (!fs.existsSync(dir)) return salida;
  for (const entrada of fs.readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, entrada.name);
    if (entrada.isDirectory()) {
      if (entrada.name === "__pycache__") continue;
      salida.push(...listarArchivosRecursivo(abs));
    } else if (entrada.isFile()) {
      salida.push(abs);
    }
  }
  return salida;
}

function estaDentroDeRaiz(raizReal: string, rutaCandidata: string): boolean {
  if (!fs.existsSync(rutaCandidata)) return false;
  const real = fs.realpathSync(rutaCandidata);
  const rel = path.relative(raizReal, real);
  return !rel.startsWith("..") && !path.isAbsolute(rel);
}

function existeRutaInternaEnDist(href: string): boolean {
  const limpio = (href.split("#")[0] ?? "").replace(/^\/+/, "").replace(/\/+$/, "");
  if (limpio.split("/").includes("..")) return false;
  if (!limpio) return estaDentroDeRaiz(DIST_DIR, path.join(DIST_DIR, "index.html"));
  return (
    estaDentroDeRaiz(DIST_DIR, path.join(DIST_DIR, limpio, "index.html")) ||
    estaDentroDeRaiz(DIST_DIR, path.join(DIST_DIR, limpio))
  );
}

function auditar(): number {
  const errores: string[] = [];
  const scriptsEnlazados = new Set<string>();
  const cadEnlazados = new Set<string>();
  let svgsValidados = 0;

  for (const relRuta of RUTAS_ESPERADAS) {
    const rutaHtml = path.join(DIST_DIR, relRuta);
    if (!estaDentroDeRaiz(DIST_DIR, rutaHtml)) {
      errores.push(`Falta la página compilada o apunta fuera de dist/: ${relRuta}`);
      continue;
    }

    const contenido = fs.readFileSync(rutaHtml, "utf-8");
    if (contenido.length < 1000) {
      errores.push(`[${relRuta}] Archivo sospechosamente pequeño (${contenido.length} bytes)`);
    }

    if (/(?:https?:\/\/(?:cdn\.|unpkg\.com|cdn\.jsdelivr\.net))/i.test(contenido)) {
      errores.push(`[${relRuta}] Contiene dependencia CDN externa`);
    }

    svgsValidados += validarSvgsXml(contenido, relRuta, errores);

    const parsed = parseHtmlVisible(contenido);

    for (const dupId of parsed.duplicateIds) {
      if (!dupId.startsWith("zr")) {
        errores.push(`[${relRuta}] Atributo id duplicado en el mismo documento: #${dupId}`);
      }
    }

    for (const { href, repoPath } of parsed.links) {
      if (href.startsWith("#")) {
        const ancla = href.slice(1);
        if (ancla && !parsed.ids.has(ancla)) {
          errores.push(`[${relRuta}] Ancla interna inexistente: ${href}`);
        }
        continue;
      }

      if (href.startsWith("/")) {
        if (!existeRutaInternaEnDist(href)) {
          errores.push(`[${relRuta}] Ruta interna inexistente en dist/: ${href}`);
        }
        continue;
      }

      if (repoPath) {
        if (path.isAbsolute(repoPath) || repoPath.split(/[\\/]/).includes("..")) {
          errores.push(`[${relRuta}] Ruta de repositorio no permitida: ${repoPath}`);
          continue;
        }
        const abs = path.resolve(REPO_ROOT, repoPath);
        if (!estaDentroDeRaiz(REPO_ROOT, abs)) {
          errores.push(`[${relRuta}] Archivo de repositorio inexistente o fuera de raíz: ${repoPath}`);
          continue;
        }
        if ((repoPath.startsWith("scripts/") || repoPath.startsWith("src/")) && repoPath.endsWith(".py")) {
          scriptsEnlazados.add(repoPath);
        }
        if (repoPath.startsWith("data/cad/")) {
          cadEnlazados.add(repoPath);
        }
      }
    }

    const muestras = [...parsed.textosVisibles, ...parsed.atributos];
    for (const bloque of muestras) {
      if (bloque.includes("`")) {
        errores.push(`[${relRuta}] Comilla invertida Markdown residual en: ...${bloque.slice(0, 80)}...`);
      }
      for (const rx of PATRONES_PROHIBIDOS) {
        rx.lastIndex = 0;
        let match: RegExpExecArray | null;
        while ((match = rx.exec(bloque)) !== null) {
          const inicio = Math.max(0, match.index - 25);
          const fin = Math.min(bloque.length, match.index + match[0].length + 25);
          const ctx = bloque.slice(inicio, fin).replaceAll("\n", " ");
          errores.push(`[${relRuta}] Código interno detectado '${match[0]}' en: ...${ctx}...`);
        }
      }
    }
  }

  const todosPy = new Set<string>();
  for (const carpeta of ["scripts", "src"]) {
    for (const abs of listarArchivosRecursivo(path.join(REPO_ROOT, carpeta))) {
      if (abs.endsWith(".py")) {
        todosPy.add(path.relative(REPO_ROOT, abs).replaceAll(path.sep, "/"));
      }
    }
  }
  const utilesExcluidos = new Set([
    "scripts/auditar_documentacion.py",
    "scripts/fuentes_externas.py",
  ]);
  const esperadosPy = new Set(
    [...todosPy].filter((p) => !utilesExcluidos.has(p)),
  );
  const cubiertosPy = [...esperadosPy].filter((p) => scriptsEnlazados.has(p));
  const faltantesPy = [...esperadosPy].filter((p) => !scriptsEnlazados.has(p)).sort();
  if (faltantesPy.length > 0) {
    errores.push(
      `Scripts .py no referenciados en ningún paquete (${faltantesPy.length}): ${faltantesPy.join(", ")}`,
    );
  }

  const cadClave = new Set<string>(["data/cad/CAD - Piezas/Tapa Culata.step"]);
  for (const abs of listarArchivosRecursivo(path.join(REPO_ROOT, "data/cad"))) {
    const rel = path.relative(REPO_ROOT, abs).replaceAll(path.sep, "/");
    if (!rel.split("/").includes("CAD - Piezas")) {
      cadClave.add(rel);
    }
  }
  const cubiertosCad = [...cadClave].filter((p) => cadEnlazados.has(p));
  const faltantesCad = [...cadClave].filter((p) => !cadEnlazados.has(p)).sort();
  if (faltantesCad.length > 0) {
    errores.push(
      `Archivos CAD clave no enlazados (${faltantesCad.length}): ${faltantesCad.join(", ")}`,
    );
  }

  console.log(`Rutas compiladas auditadas: ${RUTAS_ESPERADAS.length}`);
  console.log(`SVG validados XML (xmllint): ${svgsValidados}`);
  console.log(`Scripts .py cubiertos: ${cubiertosPy.length}/${esperadosPy.size}`);
  console.log(`Archivos CAD clave cubiertos: ${cubiertosCad.length}/${cadClave.size}`);

  if (errores.length > 0) {
    console.error(`\nERRORES DETECTADOS (${errores.length}):`);
    for (const e of errores) {
      console.error(`  - ${e}`);
    }
    return 1;
  }

  console.log(
    "\nAUDITORÍA OK: 9 rutas válidas (incluyendo /completo), XML válido en todos los SVG, sin IDs duplicados, cobertura completa y cero códigos internos.",
  );
  return 0;
}

process.exitCode = auditar();
