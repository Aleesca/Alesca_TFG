import json
import sys
from email.message import Message
from io import BytesIO
from pathlib import Path
from urllib.request import HTTPHandler, HTTPSHandler
from urllib.response import addinfourl

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/pdf-web/src"))
import pdf_web as consulta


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
