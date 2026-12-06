"""Comprueba la auditoría de docstrings sin ejecutar el código medido."""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RUTA = RAIZ / "scripts" / "infra" / "auditar_documentacion.py"
ESPECIFICACION = importlib.util.spec_from_file_location("auditar_documentacion", RUTA)
if ESPECIFICACION is None or ESPECIFICACION.loader is None:
    raise RuntimeError(f"No se pudo cargar {RUTA}")
auditoria = importlib.util.module_from_spec(ESPECIFICACION)
ESPECIFICACION.loader.exec_module(auditoria)

FRAGMENTO = '''\
"""Summarize a fragment.

The fragment is synthetic and is not one of the repository modules.
"""


def con_prosa():
    """Return no value.

    The empty body is intentional. The audit only requires this prose.
    """


def sin_prosa():
    return None


class Caja:
    """Hold one method that the audit must reject.

    The class itself has prose, so the gap is the method.
    """

    def vacio(self):
        return None
'''


def test_missing_function_docstring_is_reported():
    informe = auditoria.inspeccionar_fuente("fragmento.py", FRAGMENTO)
    assert informe["faltas"] == [
        "fragmento.py:sin_prosa",
        "fragmento.py:Caja.vacio",
    ]


def test_cli_prints_unicode_with_a_legacy_console_encoding(tmp_path):
    scripts = tmp_path / "scripts"
    infra = scripts / "infra"
    infra.mkdir(parents=True)
    auditor = infra / RUTA.name
    auditor.write_bytes(RUTA.read_bytes())
    (scripts / "fragmento.py").write_text(
        '"""Medida en µm y símbolo α."""\n', encoding="utf-8"
    )

    result = subprocess.run(
        [sys.executable, str(auditor)],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        capture_output=True,
        check=True,
    )

    assert "Medida en µm y símbolo α." in result.stdout.decode("utf-8")
