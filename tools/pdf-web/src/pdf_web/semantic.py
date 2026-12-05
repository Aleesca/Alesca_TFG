"""Índice semántico local de los fragmentos de un PDF."""

import hashlib
import json
from functools import lru_cache
from math import hypot, sumprod

from filelock import FileLock

from pdf_web import atomic_write

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
INDEX_VERSION = 1


@lru_cache(maxsize=1)
def encoder(cache):
    from fastembed import TextEmbedding

    return TextEmbedding(MODEL, cache_dir=str(cache / "models"), threads=2)


def vectors(cache, texts):
    for vector in encoder(cache).embed(texts):
        norm = hypot(*vector) or 1.0
        yield [float(value) / norm for value in vector]


def indexed_passages(folder, pages):
    path = folder / "semantic.json"
    signature = {
        "version": INDEX_VERSION,
        "model": MODEL,
        "text": hashlib.sha256(
            json.dumps(pages, ensure_ascii=False).encode()
        ).hexdigest(),
    }
    with FileLock(str(folder / ".semantic.lock")):
        if path.exists():
            saved = json.loads(path.read_text(encoding="utf-8"))
            if saved["signature"] == signature:
                return saved["passages"]
        passages = []
        for page in pages:
            words = page["text"].split()
            for start in range(0, len(words), 55):
                passages.append(
                    {
                        "page": page["page"],
                        "method": page["method"],
                        "text": " ".join(words[start : start + 70]),
                    }
                )
                if start + 70 >= len(words):
                    break
        if passages:
            embeddings = vectors(folder.parent, [part["text"] for part in passages])
            for part, embedding in zip(passages, embeddings, strict=True):
                part["vector"] = embedding
        atomic_write(
            path,
            json.dumps(
                {"signature": signature, "passages": passages}, ensure_ascii=False
            ).encode(),
        )
    return passages


def semantic_pages(folder, pages, query):
    passages = indexed_passages(folder, pages)
    if not passages:
        return []
    query_vector = next(vectors(folder.parent, [query]))
    ranked = sorted(
        passages, key=lambda part: sumprod(part["vector"], query_vector), reverse=True
    )
    results = {}
    for part in ranked:
        results.setdefault(
            part["page"],
            {
                "page": part["page"],
                "method": part["method"],
                "text": part["text"],
                "match": "semantic",
            },
        )
        if len(results) == 5:
            break
    return list(results.values())
