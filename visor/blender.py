"""Blender en segundo plano. Extrae geometrías y contactos del estudio sin modificar la escena."""

from pathlib import Path

import bpy
import numpy as np

salida = Path(__file__).resolve().parents[1] / "build/plantasim/recursos"
salida.mkdir(parents=True, exist_ok=True)
escena = bpy.context.scene
escena.frame_set(0)
fresa = next(o for o in escena.objects if o.name.startswith("Fresa"))
tapa = escena.objects["Tapa de culata"]
junta = next(o.data for o in escena.objects if o.name.startswith("Junta"))

centros = np.empty((len(junta.polygons), 3), dtype="<f4")
junta.polygons.foreach_get("center", centros.ravel())
tiempos = np.array([e.value for e in junta.attributes["t_corte"].data])
if not np.isfinite(tiempos).all():
    raise ValueError("Junta sin cubrir")
# Orden inverso para que retirar material y deshacer el corte solo cambien el número de instancias.
caras = np.column_stack((centros, tiempos)).astype("<f4")
caras[np.argsort(-tiempos)].tofile(salida / "junta.bin")
bpy.ops.object.select_all(action="DESELECT")
for objeto in (tapa, fresa, *fresa.children):
    objeto.select_set(True)
fresa.name = "Fresa"
bpy.ops.export_scene.gltf(
    filepath=str(salida / "tapa.glb"),
    use_selection=True,
    export_animations=False,
    export_apply=True,
    export_format="GLB",
)
print(len(caras), "celdas", fresa.location[:], tiempos.min(), tiempos.max())
