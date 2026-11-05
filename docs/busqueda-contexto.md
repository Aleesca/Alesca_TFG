# Búsqueda local de fabricación y piezas

El piloto descubre JSON presentes bajo `data/fabricacion/` y
`results/definicion-piezas/`, incluidos subdirectorios. No busca en PDF, Markdown,
JSON comprimido, CAD ni en otras áreas. Usa SQLite FTS5 incluido en el Python
del proyecto; no modifica las fuentes ni requiere un servidor o instalación
independiente.

Desde la raíz, en PowerShell:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "amarre culata"
```

En Unix, sustituir el comienzo por `bash scripts/uv.sh run --locked python`.
La salida JSON incluye ruta, JSON Pointer, SHA-256 y extracto. El extracto es
una ayuda para descubrir, no una respuesta técnica completa: hay que abrir la
ubicación original y ampliar al contexto necesario, incluidas condiciones,
unidades, limitaciones y fuentes. Los campos de un objeto que contienen otras
colecciones se indexan por separado; la raíz puede tener un puntero vacío.
Los extractos se cortan a 600 caracteres y lo indican.

La búsqueda es textual, no interpreta preguntas. Todas las palabras solicitadas
deben aparecer en la ruta, el puntero o los escalares de un mismo fragmento;
el orden de resultados no certifica relevancia técnica. Guiones y puntuación
separan términos en FTS5, y las palabras de una expresión con guiones se buscan
consecutivamente. No hay búsqueda por sinónimos ni garantía de encontrar todas
las menciones. Las listas de números no se indexan. Reducir o cambiar términos
puede ser necesario; una búsqueda sin resultados no demuestra ausencia de datos.

En Windows, la tarea programada `TFG-ActualizarIndiceFabricacion` ejecuta
`scripts/actualizar_indice_contexto.vbs` al iniciar sesión y cada 15 minutos
durante diez años desde su instalación, solo mientras el usuario tiene la sesión
abierta. El lanzador inicia PowerShell oculto y devuelve el resultado de la
actualización al Programador de tareas. Actualiza el índice mediante Python,
sin llamar a un modelo ni generar consultas. Si el equipo está apagado
o la unidad del proyecto no está disponible, la actualización se hará en una
ejecución posterior. Se puede revisar el último resultado en el Programador de
tareas de Windows. En otra copia o equipo hay que configurar su propia tarea.
Para instalarla desde PowerShell 7, ejecutar
`.\scripts\instalar_actualizacion_indice.ps1`; el instalador no sustituye una
tarea del mismo nombre. Se puede deshabilitar desde el Programador de tareas.

El índice es una caché regenerable fuera del repositorio, en Windows bajo
`%LOCALAPPDATA%/alesca-tfg/contexto/` y en otros sistemas bajo `~/.cache/alesca-tfg/contexto/`.
Cada copia del repositorio tiene una subcarpeta distinta. La caché anterior en
`.cache/contexto-fabricacion/` ya no se usa. Cada actualización y cada consulta
vuelve a examinar los JSON y compara sus SHA-256; actualiza
los nuevos o modificados y retira los eliminados en una transacción. Si una
fuente no se puede leer o tiene JSON inválido o claves duplicadas, la consulta
falla en lugar de devolver resultados como si el índice estuviera actualizado.
La tarea también falla y el siguiente intento volverá a comprobar los archivos.
Se puede borrar la caché local y la siguiente actualización la reconstruirá.
No borra ni modifica las fuentes, y la huella no demuestra la vigencia de un
resultado respecto a sus dependencias.

Para actualizar sin buscar, se puede ejecutar manualmente:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --actualizar
```

La actualización automática prepara el índice; las búsquedas siguen siendo
explícitas y no se envían extractos a la IA al actualizarlo. La consulta vuelve
a verificar las fuentes para evitar depender únicamente de la ejecución
periódica.

La recuperación se limita a descubrimiento; no reemplaza el lector de
emplazamiento ni su comprobación `vigencia`. Para cambiar este alcance, probar
primero con preguntas reales y comprobar hallazgos y omisiones. La documentación
de [FTS5](https://www.sqlite.org/fts5.html) describe su búsqueda textual y la de
[sqlite3 de Python](https://docs.python.org/3/library/sqlite3.html) su biblioteca
SQLite incorporada.
