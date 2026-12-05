import json
import sys
from email.message import Message
from io import BytesIO
from pathlib import Path
from urllib.request import HTTPHandler, HTTPSHandler
from urllib.response import addinfourl

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/pdf-web/src"))
import pdf_web as consulta
from pdf_web import semantic


def test_download_checks_redirect_before_opening_destination(monkeypatch):
    seen = []

    def redirect(handler, request):
        seen.append(request.full_url)
        headers = Message()
        destination = locations.get(request.full_url)
        if destination:
            headers["Location"] = destination
        response = addinfourl(
            BytesIO(b"%PDF-"), headers, request.full_url, 302 if destination else 200
        )
        response.msg = "Found" if destination else "OK"
        return response

    start = "https://example.org/catalog.pdf"
    intermediate = "https://example.org/redirect"
    insecure = "http://example.org/document.pdf"
    locations = {start: "/redirect", intermediate: insecure}
    monkeypatch.setattr(HTTPSHandler, "https_open", redirect)
    monkeypatch.setattr(HTTPHandler, "http_open", redirect)

    with pytest.raises(ValueError, match="redirección no usa HTTPS"):
        consulta.download(start)

    assert seen == [start, intermediate]


def test_cache_and_page_search(tmp_path, monkeypatch, capsys):
    doc = pymupdf.open()
    for text in (
        "Documento de prueba con texto suficiente para evitar OCR.",
        "Modelo VF-2: recorrido de 762 mm y otros datos técnicos.",
    ):
        doc.new_page().insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    calls = []

    def download(url):
        calls.append(url)
        return url, data

    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", download)
    digest = consulta.ingest("https://example.org/catalog.pdf", "eng")
    assert consulta.ingest("https://example.org/catalog.pdf", "eng") == digest
    assert len(calls) == 1
    monkeypatch.setattr("sys.argv", ["consulta", "buscar", digest, "VF-2"])
    consulta.main()
    lines = capsys.readouterr().out.splitlines()
    assert json.loads(lines[-1])["page"] == 2
    assert (tmp_path / digest / "original.pdf").read_bytes() == data


def test_model_search_does_not_match_variant(tmp_path, monkeypatch, capsys):
    doc = pymupdf.open()
    doc.new_page().insert_text(
        (72, 72),
        "VF-2YT VF-2-EU VF-2/50 VF-2.1 are variants with different designations.",
    )
    doc.new_page().insert_text(
        (72, 72), "VF-2 has travel 762 x 406 x 508 mm and other specifications."
    )
    data = doc.tobytes()
    doc.close()
    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", lambda url: (url, data))
    digest = consulta.ingest("https://example.org/catalog.pdf", "eng")
    consulta.print_results(digest, words=["VF-2"])
    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [item["page"] for item in results if "page" in item] == [2]
    monkeypatch.setattr(
        "sys.argv",
        [
            "consulta",
            "consultar",
            "https://example.org/catalog.pdf",
            "--pregunta",
            "VF-2",
        ],
    )
    consulta.main()
    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert results[0]["sha256"] == digest
    assert [item["page"] for item in results if "page" in item] == [2]


def test_query_returns_late_code_before_generic_pages(tmp_path, monkeypatch, capsys):
    with pymupdf.open() as doc:
        for _ in range(110):
            page = doc.new_page()
            page.insert_text((72, 72), "recorrido")
            for line in range(5):
                page.insert_text((72, 90 + line * 14), "Datos generales. " * 4)
        doc.new_page().insert_text(
            (72, 72), "VF-2 has travel 762 x 406 x 508 mm and other specifications."
        )
        data = doc.tobytes()
    url = "https://example.org/catalog.pdf"
    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", lambda url: (url, data))
    monkeypatch.setattr(
        sys, "argv", ["consulta", "consultar", url, "--pregunta", "recorrido VF-2"]
    )

    consulta.main()

    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert results[1]["page"] == 111
    assert "VF-2" in results[1]["text"]
    assert "aviso" in results[-1]


def test_large_page_is_returned_truncated(tmp_path, monkeypatch, capsys):
    digest = "a" * 64
    folder = tmp_path / digest
    folder.mkdir()
    (folder / "metadata.json").write_text(json.dumps({"sources": []}), encoding="utf-8")
    (folder / "pages.json").write_text(
        json.dumps([{"page": 1, "method": "text", "text": "x" * 30000}]),
        encoding="utf-8",
    )
    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    consulta.print_results(digest, numbers=[1])
    result = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert result[1]["truncado"] is True
    assert len(result[1]["text"]) > 0


def test_static_page_resolves_pdf_and_marks_missing_ocr(tmp_path, monkeypatch):
    doc = pymupdf.open()
    doc.new_page()
    data = doc.tobytes()
    doc.close()
    monkeypatch.setattr(consulta, "CACHE", tmp_path)

    def download(url):
        if url.endswith("/ficha"):
            return (
                url,
                b'<a href="catalogo.pdf">PDF</a><a href="catalogo.pdf#page=2">Tabla</a>',
            )
        return url, data

    def unavailable(*args, **kwargs):
        raise RuntimeError("OCR no disponible")

    monkeypatch.setattr(consulta, "download", download)
    monkeypatch.setattr(pymupdf.Page, "get_textpage_ocr", unavailable)
    digest = consulta.ingest("https://example.org/ficha", "eng")
    metadata = json.loads(
        (tmp_path / digest / "metadata.json").read_text(encoding="utf-8")
    )
    pages = json.loads((tmp_path / digest / "pages.json").read_text(encoding="utf-8"))
    assert metadata["sources"][0]["pdf_url"] == "https://example.org/catalogo.pdf"
    assert pages[0]["method"].startswith("ocr unavailable")


def test_dynamic_portal_only_resolves_on_cache_miss(tmp_path, monkeypatch, capsys):
    with pymupdf.open() as doc:
        doc.new_page().insert_text(
            (72, 72), "Dimensiones del centro de mecanizado VF-2."
        )
        data = doc.tobytes()
    url = "https://example.org/ficha"
    pdf_url = "https://example.org/catalog.pdf"
    visited = []

    def resolve(page_url):
        visited.append(page_url)
        return {pdf_url}

    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "browser_pdf_links", resolve)
    monkeypatch.setattr(
        consulta,
        "download",
        lambda url: (url, data if url == pdf_url else b"<script>load()</script>"),
    )
    monkeypatch.setattr(
        sys, "argv", ["consulta", "consultar", url, "--pregunta", "VF-2"]
    )
    consulta.main()
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert rows[0]["sources"][0]["pdf_url"] == pdf_url
    assert rows[1]["page"] == 1
    consulta.main()
    assert visited == [url]


def test_refresh_updates_url_and_keeps_old_original(tmp_path, monkeypatch):
    def make_pdf(text):
        with pymupdf.open() as doc:
            doc.new_page().insert_text((72, 72), text)
            return doc.tobytes()

    old = make_pdf("Primera revision del catalogo de maquinaria industrial.")
    new = make_pdf("Segunda revision del catalogo de maquinaria industrial.")
    downloads = iter((old, new))
    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", lambda url: (url, next(downloads)))

    url = "https://example.org/catalog.pdf"
    first = consulta.ingest(url, "eng")
    current = consulta.ingest(url, "eng", reprocess=True)
    assert first != current
    assert consulta.ingest(url, "eng") == current
    assert (tmp_path / first / "original.pdf").read_bytes() == old


def test_query_refreshes_ocr_locally_and_retries_on_request(
    tmp_path, monkeypatch, capsys
):
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "VF-2")
        data = doc.tobytes()
    downloads, attempts = [], []
    url = "https://example.org/catalog.pdf"

    def download(url):
        downloads.append(url)
        return url, data

    def recognize(page, *, language, **kwargs):
        attempts.append(language)
        if len(attempts) < 3:
            raise RuntimeError("OCR no disponible")
        return page.get_textpage()

    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", download)
    monkeypatch.setattr(pymupdf.Page, "get_textpage_ocr", recognize)
    digest = consulta.ingest(url, "eng")
    args = ["consulta", "consultar", url, "--pregunta", "VF-2", "--idioma-ocr", "spa"]
    monkeypatch.setattr(sys, "argv", args)
    consulta.main()
    consulta.main()
    assert attempts == ["eng", "spa"]
    capsys.readouterr()

    monkeypatch.setattr(sys, "argv", [*args, "--reintentar-ocr"])
    consulta.main()

    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert attempts == ["eng", "spa", "spa"]
    assert downloads == [url]
    assert results[0]["sha256"] == digest
    assert results[1]["method"] == "ocr"
    monkeypatch.setattr(consulta, "EXTRACTION_VERSION", consulta.EXTRACTION_VERSION + 1)
    monkeypatch.setattr(sys, "argv", args)
    consulta.main()
    assert attempts == ["eng", "spa", "spa", "spa"]
    assert downloads == [url]


def test_semantic_queries_reuse_document_vectors_and_keep_exact_codes(
    tmp_path, monkeypatch, capsys
):
    with pymupdf.open() as doc:
        for content in (
            "Modelo VF-2 con recorrido de ejes de 762 x 406 x 508 mm.",
            "El husillo gira a diez mil revoluciones por minuto.",
        ):
            doc.new_page().insert_text((72, 72), content)
        data = doc.tobytes()
    url = "https://example.org/catalog.pdf"
    first = "velocidad de rotacion"
    second = "ritmo de giro VF-2"
    batches = []

    def vectors(cache, texts):
        batches.append(texts)
        return iter([1.0, 0.0] if "recorrido" in text else [0.0, 1.0] for text in texts)

    monkeypatch.setattr(consulta, "CACHE", tmp_path)
    monkeypatch.setattr(consulta, "download", lambda url: (url, data))
    monkeypatch.setattr(semantic, "vectors", vectors)
    args = ["consulta", "consultar", url, "--semantica", "--pregunta"]
    monkeypatch.setattr(sys, "argv", [*args, first])
    consulta.main()
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert rows[1]["page"] == 2
    assert rows[1]["match"] == "semantic"

    monkeypatch.setattr(sys, "argv", [*args, second])
    consulta.main()
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [row["page"] for row in rows[1:]] == [1, 2]
    assert [len(batch) for batch in batches] == [2, 1, 1]
    assert batches[1:] == [[first], [second]]
