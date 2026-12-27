"""Measure one named solid in a STEP file without changing the file.

Import the file with XCAF, select a product by its exact label, and
report axis-aligned bounds and volume in millimetres. Mass stays empty
because density is not read from the file. A shape that passes the
geometric checks does not establish datums, tolerances, or functional
fitness.
"""

import argparse
import importlib.metadata
import json
from pathlib import Path

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.collections import Sequence_TCollection_AsciiString, Sequence_TDF_Label
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

import almacen_datos as datos


def nombre_etiqueta(etiqueta):
    """Read the XCAF name stored on a label.

    Args:
        etiqueta: TDF label that may carry a TDataStd_Name attribute.

    Returns:
        The extended-string name, or an empty string when the attribute is
        absent. An empty name does not identify a product for medir.
    """
    atributo = TDataStd_Name()
    if etiqueta.FindAttribute(TDataStd_Name.GetID_s(), atributo):
        return atributo.Get().ToExtString()
    return ""


def medir(entrada, producto):
    """Measure the one solid whose XCAF name equals producto.

    Read the STEP file, record the length-unit names it declares, and set
    the reader length unit to 1 before the transfer. The reported unit is
    the millimetre. The product name must match exactly one label, that
    label must not be an assembly, and the shape must contain exactly one
    solid. Bounds come from an optimal axis-aligned box without
    triangulation. Volume is reported in cubic millimetres only when both
    BRep checks pass; otherwise the reported volume is null and the
    diagnostic volume is kept. A solid that passes those checks without a
    positive volume is rejected. Mass is always null. This function does
    not write the STEP file. Bounds follow the imported axes, not a
    manufacturing orientation.

    Args:
        entrada: Path of the STEP file.
        producto: Exact XCAF product name to select.

    Returns:
        Mapping of the selected name, imported names, source units, validity
        flags, bounds, envelope, volumes, a null mass, the method sentence,
        and the measurement limit.

    Raises:
        ValueError: The file or the geometry cannot be imported, the name
            does not select exactly one body, the label is an assembly or has
            no shape, the shape is not exactly one solid, or a solid that
            passes both BRep checks has no positive volume.
    """
    lector = STEPCAFControl_Reader()
    documento = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    if lector.ReadFile(str(entrada)) != IFSelect_RetDone:
        raise ValueError("No se pudo leer el STEP")
    longitudes, angulos, solidos = (Sequence_TCollection_AsciiString() for _ in range(3))
    lector.Reader().FileUnits(longitudes, angulos, solidos)
    unidades_fuente = [longitudes.Value(i).ToCString() for i in range(1, longitudes.Length() + 1)]
    lector.ChangeReader().SetSystemLengthUnit(1.0)
    if not lector.Transfer(documento):
        raise ValueError("No se pudo importar la geometría")
    herramienta = XCAFDoc_DocumentTool.ShapeTool_s(documento.Main())
    etiquetas = Sequence_TDF_Label()
    herramienta.GetShapes(etiquetas)
    nombres = [nombre_etiqueta(etiquetas.Value(i)) for i in range(1, etiquetas.Length() + 1)]
    elegidas = [
        etiquetas.Value(i)
        for i in range(1, etiquetas.Length() + 1)
        if nombre_etiqueta(etiquetas.Value(i)) == producto
    ]
    if len(elegidas) != 1:
        raise ValueError(
            f"El nombre debe identificar un único cuerpo: {producto}; disponibles: {nombres}"
        )
    etiqueta = elegidas[0]
    if herramienta.IsAssembly_s(etiqueta):
        raise ValueError("Se ha seleccionado un ensamblaje; se requiere un cuerpo")
    geometria = XCAFDoc_ShapeTool.GetShape_s(etiqueta)
    if geometria.IsNull():
        raise ValueError("Cuerpo sin geometría")
    explorador = TopExp_Explorer(geometria, TopAbs_SOLID)
    cantidad = 0
    while explorador.More():
        cantidad += 1
        explorador.Next()
    if cantidad != 1:
        raise ValueError("El producto seleccionado no contiene exactamente un sólido")
    valida_estandar = BRepCheck_Analyzer(geometria).IsValid()
    valida_exacta = BRepCheck_Analyzer(geometria, True, False, True).IsValid()
    valida = valida_estandar and valida_exacta
    caja = Bnd_Box()
    BRepBndLib.AddOptimal_s(geometria, caja, False, False)
    minimo, maximo = caja.CornerMin(), caja.CornerMax()
    extremos = {
        "minimo": [minimo.X(), minimo.Y(), minimo.Z()],
        "maximo": [maximo.X(), maximo.Y(), maximo.Z()],
    }
    propiedades = GProp_GProps()
    BRepGProp.VolumeProperties_s(geometria, propiedades, True, True, False)
    volumen = propiedades.Mass()
    if valida and volumen <= 0:
        raise ValueError("Sólido válido sin volumen positivo")
    return {
        "producto_seleccionado": producto,
        "productos_importados": nombres,
        "unidades_fuente": unidades_fuente,
        "unidad_medicion": "mm",
        "numero_solidos_seleccionados": cantidad,
        "validez_brep": valida,
        "validez_brep_estandar": valida_estandar,
        "validez_brep_exacta": valida_exacta,
        "extremos_ejes_del_producto_mm": extremos,
        "envolvente_ejes_del_producto_mm": [
            alto - bajo for alto, bajo in zip(extremos["maximo"], extremos["minimo"])
        ],
        "volumen_mm3": volumen if valida else None,
        "volumen_diagnostico_mm3": volumen,
        "masa_kg": None,
        "metodo": "XCAF por nombre; normalización a mm; BRepBndLib.AddOptimal sin triangulación; BRepGProp.VolumeProperties de sólido cerrado sin triangulación; BRepCheck_Analyzer estándar y con GeomControls/IsExact activados.",
        "limite": "Envolvente alineada a los ejes de la definición importada, no orientación óptima ni bruto de fabricación. Una importación válida no verifica datums, tolerancias ni aptitud funcional. La masa requiere material/densidad aprobados; un BREP inválido no aporta volumen válido para masa.",
    }


def main():
    """Write one measurement JSON and print a short summary.

    The command takes a STEP path, a required --producto name, and a
    required --salida path. An existing output file is left in place. The
    input digest is checked again after the measurement, and a changed file
    aborts before the write. Trazabilidad stores the input and code digests,
    the uv.lock digest read from the working directory, and the installed
    cadquery-ocp-novtk version. The help text is this module's docstring.

    Raises:
        SystemExit: The command line omits a required argument.
        FileExistsError: The output path already exists.
        ValueError: The STEP file or the product name is rejected.
        RuntimeError: The STEP bytes change while they are being read.
        FileNotFoundError: uv.lock is not in the working directory.
        OSError: The STEP file or the output path cannot be read or written.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--producto", required=True)
    parser.add_argument("--salida", required=True, type=Path)
    argumentos = parser.parse_args()
    if datos.exists(argumentos.salida):
        raise FileExistsError("La salida existente se conserva; elija otra ruta")
    huella = datos.digest(argumentos.entrada)
    resultado = medir(argumentos.entrada, argumentos.producto)
    if datos.digest(argumentos.entrada) != huella:
        raise RuntimeError("STEP alterado durante la lectura")
    resultado["trazabilidad"] = {
        "entrada": argumentos.entrada.as_posix(),
        "sha256_entrada": huella,
        "sha256_codigo": datos.digest(Path(__file__)),
        "sha256_uv_lock": datos.digest(Path("uv.lock")),
        "lector": importlib.metadata.version("cadquery-ocp-novtk"),
    }
    argumentos.salida.parent.mkdir(parents=True, exist_ok=True)
    datos.save(
        argumentos.salida, resultado, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(
        json.dumps(
            {
                clave: resultado[clave]
                for clave in (
                    "producto_seleccionado",
                    "validez_brep_estandar",
                    "validez_brep_exacta",
                    "envolvente_ejes_del_producto_mm",
                    "volumen_mm3",
                    "masa_kg",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
