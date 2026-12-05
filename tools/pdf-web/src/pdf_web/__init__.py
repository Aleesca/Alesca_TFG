"""Descarga y consulta local de PDF públicos, sin incorporarlos al catálogo."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

import pymupdf
from filelock import FileLock

CACHE = Path(os.environ.get("PDF_WEB_CACHE", Path.home() / ".cache" / "pdf-web"))
MAX_BYTES = 100 * 1024 * 1024
EXTRACTION_VERSION = 2
DASHES = str.maketrans("‐‑‒–—−", "------")


def atomic_write(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(data)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            self.urls.extend(v for k, v in attrs if k.lower() == "href" and v)


def pdf_links(base, hrefs):
    return {
        url
        for href in hrefs
        if (url := urldefrag(urljoin(base, href)).url)
        and urlparse(url).scheme == "https"
        and urlparse(url).path.lower().endswith(".pdf")
    }


def browser_pdf_links(url):
    from playwright.sync_api import Error, TimeoutError, sync_playwright

    responses = set()

    def observe(response):
        if (
            200 <= response.status < 300
            and urlparse(response.url).scheme == "https"
            and response.headers.get("content-type", "").split(";")[0].strip().lower()
            == "application/pdf"
        ):
            responses.add(urldefrag(response.url).url)

    try:
        with sync_playwright() as playwright, playwright.chromium.launch() as browser:
            context = browser.new_context(service_workers="block")
            context.route("http://**/*", lambda route: route.abort())
            page = context.new_page()
            page.on("response", observe)
            try:
                page.goto(url, wait_until="networkidle", timeout=12_000)
            except TimeoutError:
                pass
            links = page.locator(
                "a[href], iframe[src], embed[src], object[data]"
            ).evaluate_all(
                "(elements) => elements.map(el => el.href || el.src || el.data)"
            )
            return responses | pdf_links(page.url, links)
    except Error as exc:
        raise ValueError(f"No se pudo resolver el PDF con Chromium: {exc}") from exc


class HTTPSRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlparse(newurl).scheme != "https":
            raise ValueError("La redirección no usa HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url):
    if urlparse(url).scheme != "https":
        raise ValueError("Solo se admiten URL HTTPS")
    opener = build_opener(HTTPSRedirectHandler())
    with opener.open(
        Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45
    ) as r:
        final = r.geturl()
        if urlparse(final).scheme != "https":
            raise ValueError("La redirección no usa HTTPS")
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("El archivo supera 100 MB")
    return final, data


def ingest(url, language, reprocess=False, *, retry_ocr=False):
    urls = CACHE / "urls"
    urls.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()
    pointer = urls / key
    with FileLock(str(pointer) + ".lock"):
        digest = pointer.read_text(encoding="utf-8") if pointer.exists() else ""
        if reprocess or not digest or not (CACHE / digest / "original.pdf").is_file():
            digest = _ingest(url, reprocess)
        folder = CACHE / digest
        with FileLock(str(folder / ".lock")):
            ensure_extraction(folder, language, force=reprocess or retry_ocr)
        if not pointer.exists() or pointer.read_text(encoding="utf-8") != digest:
            atomic_write(pointer, digest.encode())
        return digest


def _ingest(url, reprocess):
    legacy = []
    for metadata_file in CACHE.glob("*/metadata.json") if not reprocess else ():
        try:
            metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
        except OSError, ValueError:
            continue
        if (metadata_file.parent / "original.pdf").is_file():
            legacy.extend(
                (s["downloaded_at"], metadata["sha256"])
                for s in metadata["sources"]
                if s["url"] == url
            )
    if legacy:
        return max(legacy)[1]
    final, data = download(url)
    source = final
    if not data.startswith(b"%PDF-"):
        parser = Links()
        parser.feed(data.decode("utf-8", errors="replace"))
        links = pdf_links(final, parser.urls)
        if not links:
            links = browser_pdf_links(final)
        if len(links) != 1:
            raise ValueError(
                f"La página contiene {len(links)} enlaces PDF; indique el enlace directo"
            )
        source, data = download(next(iter(links)))
        if not data.startswith(b"%PDF-"):
            raise ValueError("El enlace no devuelve un PDF")
    digest = hashlib.sha256(data).hexdigest()
    folder = CACHE / digest
    folder.mkdir(parents=True, exist_ok=True)
    with FileLock(str(folder / ".lock")):
        save_document(folder, data, url, source)
    return digest


def save_document(folder, data, url, source):
    digest = folder.name
    original = folder / "original.pdf"
    if not original.exists():
        atomic_write(original, data)
    metadata_file = folder / "metadata.json"
    metadata = (
        json.loads(metadata_file.read_text(encoding="utf-8"))
        if metadata_file.exists()
        else {"sha256": digest, "sources": []}
    )
    record = {
        "url": url,
        "pdf_url": source,
        "downloaded_at": datetime.now(UTC).isoformat(),
    }
    if not any(s["url"] == url and s["pdf_url"] == source for s in metadata["sources"]):
        metadata["sources"].append(record)
    atomic_write(
        metadata_file,
        json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8"),
    )


def ensure_extraction(folder, language, *, force):
    original = folder / "original.pdf"
    metadata_file = folder / "metadata.json"
    metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
    pages_file = folder / "pages.json"
    if (
        force
        or not pages_file.exists()
        or metadata.get("extraction_version") != EXTRACTION_VERSION
        or metadata.get("ocr_language") != language
    ):
        pages = []
        with pymupdf.open(original) as doc:
            for page in doc:
                content = page.get_text()
                method = "text"
                sparse = len(re.sub(r"\s", "", content)) < 40
                mixed = len(re.sub(r"\s", "", content)) < 200 and bool(
                    page.get_images()
                )
                if sparse or mixed:
                    try:
                        local_data = (
                            Path(os.environ.get("LOCALAPPDATA", ""))
                            / "CodexTools"
                            / "tessdata"
                        )
                        tessdata = os.environ.get("TESSDATA_PREFIX") or (
                            str(local_data) if local_data.is_dir() else None
                        )
                        recognized = page.get_text(
                            textpage=page.get_textpage_ocr(
                                language=language,
                                full=sparse,
                                dpi=300,
                                tessdata=tessdata,
                            )
                        )
                        if sparse and content.strip():
                            content = content + "\n" + recognized
                        else:
                            content = recognized
                        method = "ocr"
                    except (RuntimeError, ValueError) as exc:
                        method = f"ocr unavailable: {exc}"
                pages.append(
                    {"page": page.number + 1, "method": method, "text": content}
                )
        atomic_write(pages_file, json.dumps(pages, ensure_ascii=False).encode("utf-8"))
        metadata["extraction_version"] = EXTRACTION_VERSION
        metadata["ocr_language"] = language
        atomic_write(
            metadata_file,
            json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8"),
        )


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Ejemplo: consulta-pdf-web consultar https://ejemplo.org/ficha.pdf --pregunta 'superficie industrial' --semantica. Las fichas dinámicas pueden requerir el Chromium de Playwright. Comprueba los datos y las figuras en el original.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser(
        "anadir", help="descargar un PDF o resolver una ficha estática"
    )
    add.add_argument("url")
    add.add_argument("--idioma-ocr", default="spa+eng")
    add.add_argument(
        "--reprocesar", action="store_true", help="descargar y extraer de nuevo"
    )
    search = sub.add_parser("buscar", help="buscar un término literal por página")
    search.add_argument("id")
    search.add_argument("termino")
    query = sub.add_parser(
        "consultar", help="descargar enlaces y localizar términos de una pregunta"
    )
    query.add_argument("urls", nargs="+")
    query.add_argument(
        "--pregunta",
        required=True,
        help="pregunta; se buscan literalmente sus palabras significativas",
    )
    query.add_argument("--idioma-ocr", default="spa+eng")
    query.add_argument(
        "--semantica",
        action="store_true",
        help="combinar la búsqueda literal con un modelo local (se descarga la primera vez)",
    )
    query.add_argument(
        "--reintentar-ocr",
        action="store_true",
        help="repetir el OCR usando el PDF local",
    )
    page = sub.add_parser("paginas", help="leer páginas y localizar el original")
    page.add_argument("id")
    page.add_argument("numeros", nargs="+", type=int)
    args = parser.parse_args()
    if args.command == "consultar":
        words = [
            w.strip(".-/")
            for w in re.findall(r"[\w./-]+", args.pregunta.translate(DASHES))
            if len(w.strip(".-/")) >= 3
            and w.casefold()
            not in {
                "para",
                "cuál",
                "cual",
                "este",
                "esta",
                "modelo",
                "sobre",
                "tiene",
                "qué",
                "que",
                "del",
                "los",
                "las",
                "con",
            }
        ]
        if not args.pregunta.strip() or (not words and not args.semantica):
            raise ValueError("La pregunta necesita al menos un término de búsqueda")
        failures = 0
        for url in args.urls:
            try:
                digest = ingest(url, args.idioma_ocr, retry_ocr=args.reintentar_ocr)
                print_results(
                    digest, words=words, query=args.pregunta if args.semantica else None
                )
            except (OSError, ValueError, RuntimeError) as exc:
                failures += 1
                print(json.dumps({"url": url, "error": str(exc)}, ensure_ascii=False))
        if failures:
            raise SystemExit(1)
        return
    if args.command == "anadir":
        digest = ingest(args.url, args.idioma_ocr, args.reprocesar)
        print(digest)
        pages = json.loads((CACHE / digest / "pages.json").read_text(encoding="utf-8"))
        incomplete = [
            p["page"] for p in pages if p["method"].startswith("ocr unavailable")
        ]
        if incomplete:
            print(
                f"OCR no disponible en páginas {incomplete}; instala Tesseract y usa --reprocesar",
                file=sys.stderr,
            )
        return
    print_results(
        args.id,
        words=[args.termino] if args.command == "buscar" else None,
        numbers=args.numeros if args.command == "paginas" else None,
    )


def search_pages(pages, words):
    patterns = [
        (
            re.compile(
                r"(?<![\w/-])" + re.escape(word.translate(DASHES)) + r"(?![\w/-]|\.\w)",
                re.IGNORECASE,
            ),
            any(char.isdigit() for char in word),
        )
        for word in words
    ]
    specific, general = [], []
    for item in pages:
        original = item["text"]
        normalized = original.translate(DASHES)
        matches = [
            (is_specific, match)
            for pattern, is_specific in patterns
            if (match := pattern.search(normalized))
        ]
        if matches:
            is_specific, match = min(
                matches, key=lambda pair: (not pair[0], pair[1].start())
            )
            results = specific if is_specific else general
            results.append(
                {
                    **item,
                    "text": original[max(0, match.start() - 200) : match.end() + 200],
                }
            )
    return specific, general


def print_results(identifier, words=None, numbers=None, query=None):
    if not re.fullmatch(r"[0-9a-f]{64}", identifier):
        raise ValueError("El ID debe ser la huella SHA-256 completa")
    folder = CACHE / identifier
    pages = json.loads((folder / "pages.json").read_text(encoding="utf-8"))
    if numbers is not None and any(n < 1 or n > len(pages) for n in numbers):
        raise ValueError(f"Las páginas deben estar entre 1 y {len(pages)}")
    metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    print(
        json.dumps(
            {
                "sha256": identifier,
                "sources": metadata["sources"],
                "original": str(folder / "original.pdf"),
            },
            ensure_ascii=False,
        )
    )
    incomplete = [p["page"] for p in pages if p["method"].startswith("ocr unavailable")]
    if incomplete:
        print(json.dumps({"paginas_sin_ocr": incomplete}))
    remaining = 20_000
    if words is None:
        results = (item for item in pages if item["page"] in numbers)
    else:
        specific, general = search_pages(pages, words)
        semantic = []
        if query is not None:
            from pdf_web.semantic import semantic_pages

            semantic = semantic_pages(folder, pages, query)
        results = specific + semantic + general
    seen = set()
    for item in results:
        if item["page"] in seen:
            continue
        seen.add(item["page"])
        encoded = json.dumps(item, ensure_ascii=False)
        size = len(encoded.encode("utf-8"))
        if size > remaining:
            if numbers is not None and remaining > 1000:
                item["text"] = (
                    item["text"]
                    .encode("utf-8")[: remaining // 2]
                    .decode("utf-8", errors="ignore")
                )
                item["truncado"] = True
                print(json.dumps(item, ensure_ascii=False))
            print(
                json.dumps(
                    {
                        "aviso": "Salida limitada; solicite menos páginas o un término más preciso"
                    },
                    ensure_ascii=False,
                )
            )
            break
        print(encoded)
        remaining -= size


def cli():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    cli()
