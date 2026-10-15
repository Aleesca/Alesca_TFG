"""Comprueba la auditoría de docstrings sin ejecutar el código medido."""

import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RUTA = RAIZ / "scripts" / "auditar_documentacion.py"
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


def test_repository_audit_reports_no_gaps():
    informe = auditoria.auditar([RAIZ / "src", RAIZ / "scripts"], RAIZ)
    assert informe["faltas"] == []
    for ruta in (
        "src/emplazamiento_ahp.py",
        "scripts/calcular_calendario_emplazamiento.py",
        "scripts/medir_cad_emplazamiento.py",
        "scripts/auditar_documentacion.py",
    ):
        assert ruta in informe["texto"]


def test_missing_function_docstring_is_reported():
    informe = auditoria.inspeccionar_fuente("fragmento.py", FRAGMENTO)
    assert informe["faltas"] == [
        "fragmento.py:sin_prosa",
        "fragmento.py:Caja.vacio",
    ]
