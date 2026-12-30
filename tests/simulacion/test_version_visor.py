"""Comprueba que la versión del visor coincide en package.json y los manifiestos de Kit."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

VISOR = Path(__file__).resolve().parents[2] / "visor"


def test_version_visor_coincide() -> None:
    esperada = json.loads((VISOR / "package.json").read_text(encoding="utf-8"))["version"]
    manifiestos = sorted(VISOR.glob("kit/*.kit")) + sorted(
        VISOR.glob("kit/exts/*/config/extension.toml")
    )
    assert len(manifiestos) == 2
    for ruta in manifiestos:
        datos = tomllib.loads(ruta.read_text(encoding="utf-8"))
        assert datos["package"]["version"] == esperada, f"Versión desincronizada en {ruta}"
