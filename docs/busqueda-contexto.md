# Buscar datos de fabricación

Desde la raíz, en PowerShell:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "amarre culata" --verificar
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --actualizar
```

En Unix, usar `bash scripts/uv.sh run --locked python` con los mismos argumentos.
El índice busca JSON en `data/fabricacion/` y `results/definicion-piezas/`,
incluidos subdirectorios. No busca Markdown, PDF, CAD, JSON comprimidos ni otras
áreas. Para emplazamiento se conserva el [lector selectivo](../specs/SPEC-003-consulta-selectiva-json.md).

El resultado muestra archivo, JSON Pointer, huella y extracto. El extracto se
trunca a 600 caracteres: abrir el original y leer unidades, condiciones y
fuentes antes de usarlo. La búsqueda exige palabras en un mismo fragmento,
separa guiones y no reconoce sinónimos; cambiar términos si no encuentra nada.
Las listas numéricas no se indexan. Ausencia de resultados no prueba ausencia de datos.

La consulta habitual comprueba metadatos y actualiza una caché local regenerable,
sin modificar fuentes. `--verificar` relee contenido y huellas, útil tras una
restauración o sincronización; no demuestra vigencia respecto a dependencias.
Un archivo inválido o que cambia durante la lectura hace fallar la actualización.

Para preparar el índice periódicamente en Windows, con PowerShell 7:

```powershell
.\scripts\instalar_actualizacion_indice.ps1
```

La tarea `TFG-ActualizarIndiceFabricacion` actualiza al iniciar sesión y cada
15 minutos mientras esté abierta. Se puede revisar o deshabilitar en el
Programador de tareas. Cada copia necesita su configuración. No genera
consultas, no envía datos a una IA y no sustituye comprobar el original.
Los detalles de caché y actualización pertenecen al
[script de búsqueda](../scripts/buscar_contexto.py) y al
[instalador](../scripts/instalar_actualizacion_indice.ps1).
