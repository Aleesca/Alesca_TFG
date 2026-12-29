"""Lee del plano de implantación la posición, el giro y los contornos de cada máquina."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import ezdxf
from ezdxf import bbox

import distribucion_elegida
from _comun import ROOT

PLANO = ROOT / "data/maquinaria-3d/planta-maquinaria.dwg"
DESTINO = ROOT / "visor/implantacion.json"
CONSOLA = Path("C:/Program Files/Autodesk/AutoCAD 2027/accoreconsole.exe")
# Los demás bloques se llaman como el archivo del modelo.
VARIANTES = {
    "banco-recepcion-ciguenal": "banco-ciguenal",
    "banco-control-ciguenal": "banco-ciguenal",
}
# Capas con el contorno de la máquina y de sus periféricos.
CONTORNOS = {"MAQUINA-CONTORNO", "PERIFERICOS-CONTORNO"}
# El plano no dibuja las plumas de cambio de fresa. Van en el pasillo entre cada par de
# fresadoras, con el brazo recogido hacia el sur y 0,66 m al norte de su línea media,
# como pide docs/distribucion-planta.md para no invadir el troncal.
PLUMAS = [
    {
        "bloque": "OP-30-50",
        "modelo": "vetter-ps-250",
        "x_m": x_m,
        "y_m": 106.5,
        "giro_grados": 270,
        "contornos_m": [],
    }
    for x_m in (88.9, 108.5)
]


def exportar_dxf(consola, carpeta, plano=PLANO):
    """La consola de AutoCAD solo encuentra los archivos por su ruta absoluta de Windows."""
    dxf, orden = carpeta / "planta.dxf", carpeta / "exportar.scr"
    orden.write_text(f"_.FILEDIA\n0\n_.DXFOUT\n{dxf}\n16\n_.QUIT\n_Y\n", encoding="utf-8")
    subprocess.run(
        [consola, "/i", plano, "/s", orden, "/l", "en-US"],
        check=True,
        timeout=100,
        stdout=subprocess.DEVNULL,
    )
    return dxf


def contornos(insercion):
    """Rectángulos ``[x0, y0, x1, y1]`` que ocupa la máquina en la planta."""
    cajas = [bbox.extents([e]) for e in insercion.virtual_entities() if e.dxf.layer in CONTORNOS]
    return [[round(v, 3) for v in (*c.extmin.vec2, *c.extmax.vec2)] for c in cajas]


def maquinas(dxf, zonas):
    """Una fila por bloque insertado. El orden dentro de cada zona es el del plano."""
    dibujo = ezdxf.readfile(dxf)
    filas = []
    for insercion in dibujo.modelspace().query("INSERT"):
        escala = (insercion.dxf.xscale, insercion.dxf.yscale)
        if escala != (1, 1):
            raise ValueError(f"{insercion.dxf.name} no está a escala 1: {escala}")
        centro = bbox.extents([insercion]).center
        dentro = [
            z["id"]
            for z in zonas
            if 0 <= centro.x - z["x_m"] <= z["ancho_m"] and 0 <= centro.y - z["y_m"] <= z["alto_m"]
        ]
        if len(dentro) != 1:
            raise ValueError(f"{insercion.dxf.name} en {centro}: zonas {dentro}")
        nombre = insercion.dxf.name.lower()
        filas.append(
            {
                "bloque": dentro[0],
                "modelo": VARIANTES.get(nombre, nombre),
                "x_m": round(insercion.dxf.insert.x, 4),
                "y_m": round(insercion.dxf.insert.y, 4),
                "giro_grados": round(insercion.dxf.rotation, 3) % 360,
                "contornos_m": contornos(insercion),
            }
        )
    return filas


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--consola", type=Path, default=CONSOLA)
    args = cli.parse_args()
    zonas = [
        z
        for z in distribucion_elegida.cargar()["layout"]["elementos"]
        if z["categoria"] in {"prod", "reserve"}
    ]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as carpeta:
        filas = maquinas(exportar_dxf(args.consola, Path(carpeta).resolve()), zonas) + PLUMAS
    texto = ",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in filas)
    DESTINO.write_text(f"[\n{texto}\n]\n", encoding="utf-8", newline="\n")
    print(len(filas), "máquinas")


if __name__ == "__main__":
    main()
