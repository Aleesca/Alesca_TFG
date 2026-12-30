"""Lee del plano de I-12 los contornos del patio y de la parcela en coordenadas de la nave."""

import argparse
import json
import tempfile
from pathlib import Path

import ezdxf
from shapely.geometry import LineString

from _comun import ROOT
from extraer_implantacion import CONSOLA, exportar_dxf

PLANO = ROOT / "data/emplazamiento/resultados/tarancon-implantacion-maniobras.dwg"
DESTINO = ROOT / "visor/patio.json"
NAVE = "TFG-NAVE-U45"
CAPAS = {
    "parcela": "PARCELA",
    "patio": "PATIO",
    "pci": "VIAL_PCI",
    "esperas": "ESPERAS",
    "aparcamiento": "APARCAMIENTO",
    "ampliacion": "AMPLIACION",
    "vial": "VIAL_ACCESO",
    "entronque": "ENTRONQUE",
}


# Barridos del articulado en los muelles IN-1 (R1), IN-2 (R2), OUT-1 (E1) y OUT-2 (E2), y en las esperas.
BARRIDOS = {
    "acceso": ("RUTA_ACCESO", 0),
    "retroceso/OUT-1": ("RETROCESO_E1", 0),
    "retroceso/OUT-2": ("RETROCESO_E2", 0),
    "retroceso/IN-1": ("RETROCESO_R1", 0),
    "retroceso/IN-2": ("RETROCESO_R2", 0),
    "salida/OUT-1": ("SALIDA_E1", 0),
    "salida/OUT-2": ("SALIDA_E2", 0),
    "salida/IN-1": ("SALIDA_R1", 0),
    "salida/IN-2": ("SALIDA_R2", 0),
    **{f"entrada/{k + 1}": ("ESPERA_ENTRADA", k) for k in range(4)},
    **{f"fuera/{k + 1}": ("ESPERA_SALIDA", k) for k in range(4)},
}
CORREDORES = dict(zip(("OUT-1", "OUT-2", "IN-1", "IN-2"), range(4), strict=True))


def eje(contorno):
    """Línea media de un corredor, del muelle a la calle, cada metro."""
    orden = sorted(range(len(contorno)), key=lambda k: contorno[k][1])
    # Los extremos son los dos vértices de más al norte y los dos de más al sur.
    norte, sur = orden[-2:], orden[:2]
    lados = []
    for sentido in (1, -1):
        salida = next(k for k in norte if (k + sentido) % len(contorno) not in norte)
        lado = [contorno[salida]]
        k = salida
        while k not in sur:
            k = (k + sentido) % len(contorno)
            lado.append(contorno[k])
        lados.append(LineString(lado))
    n = round(lados[0].length)
    pares = [
        [lado.interpolate(k / n, normalized=True).coords[0] for lado in lados] for k in range(n + 1)
    ]
    return [[round((a + b) / 2, 3) for a, b in zip(*par, strict=True)] for par in pares]


def leer(dxf):
    """Contornos cerrados de cada capa, con los arcos partidos en tramos de 2 cm de flecha."""
    espacio = ezdxf.readfile(dxf).modelspace()
    (nave,) = espacio.query(f'INSERT[name=="{NAVE}"]')
    ox, oy, _ = nave.dxf.insert

    def cerradas(capa):
        return [
            [[round(x - ox, 3), round(y - oy, 3)] for x, y in e.get_points("xy")]
            for e in espacio.query(f'LWPOLYLINE[layer=="{capa}"]')
            if e.closed
        ]

    resultado = {
        "barridos": {n: cerradas(capa)[k] for n, (capa, k) in BARRIDOS.items()},
        "corredores": {n: eje(cerradas("RUTA_SALIDA")[k]) for n, k in CORREDORES.items()},
    }
    for nombre, capa in CAPAS.items():
        contornos = [
            [
                [round(p.x - ox, 3), round(p.y - oy, 3)]
                for p in ezdxf.path.make_path(e).flattening(0.02)
            ]
            for e in espacio.query(f'LWPOLYLINE[layer=="{capa}"]')
        ]
        if not contornos:
            raise ValueError(f"El plano no tiene contornos en {capa}")
        resultado[nombre] = contornos
    return resultado


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--consola", type=Path, default=CONSOLA)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as carpeta:
        contornos = leer(exportar_dxf(args.consola, Path(carpeta).resolve(), PLANO))
    DESTINO.write_text(json.dumps(contornos, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in contornos.items()})
