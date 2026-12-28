"""La comparación con el almacén avisa de cualquier cambio salvo la última cifra de un decimal."""

import pytest

from comprobar_resultados import diferencias

GUARDADO = {"plazo_h": 5630.25, "casos": [{"id": "A", "piezas": 12}, {"id": "B", "piezas": 0}]}


def test_acepta_solo_la_ultima_cifra_de_un_decimal():
    assert not list(diferencias(GUARDADO, GUARDADO | {"plazo_h": 5630.250000000001}))
    assert list(diferencias(GUARDADO, GUARDADO | {"plazo_h": 5630.2501}))


@pytest.mark.parametrize(
    ("nuevo", "ruta"),
    [
        ({"casos": GUARDADO["casos"]}, "/plazo_h"),
        (GUARDADO | {"extra": None}, "/extra"),
        (GUARDADO | {"casos": GUARDADO["casos"][:1]}, "/casos"),
        (
            GUARDADO | {"casos": [{"id": "A", "piezas": 12.0}, GUARDADO["casos"][1]]},
            "/casos/0/piezas",
        ),
        (
            GUARDADO | {"casos": [GUARDADO["casos"][0], {"id": "B", "piezas": False}]},
            "/casos/1/piezas",
        ),
    ],
)
def test_senala_la_ruta_de_lo_que_cambia(nuevo, ruta):
    (cambio,) = diferencias(GUARDADO, nuevo)
    assert cambio.startswith(f"{ruta}:")
