# Consultar datos mediante SQLite

Los documentos estructurados de `data/` están en el
[almacén canónico](almacen-datos.md). Se consultan mediante sus identificadores
`.json`.

Desde la raíz, en PowerShell:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/recuento-puestos.json --pointer /puestos/0
```

En Unix usar `bash scripts/uv.sh run --locked python` y los mismos argumentos.

La búsqueda consulta valores escalares, punteros e identificadores en tablas
SQLite. Exige todas las palabras en un mismo valor y su ubicación; no reconoce
sinónimos ni agrupa los escalares hermanos como el antiguo índice FTS5.
Devuelve hasta 10 resultados por defecto. `--limite` admite de 1 a 30. Los
extractos se limitan a 600 caracteres y se indica el recorte.
También permite encontrar números. Ausencia de resultados no demuestra ausencia
de información. Ampliar con --leer usando el puntero del registro padre para
consultar condiciones, unidades y fuentes juntas.

La lectura recupera filas del subárbol, no un documento JSON padre desde disco.
La salida completa de búsquedas y lecturas tiene un máximo de 24576 bytes UTF-8,
incluidos metadatos, sangrado y salto final. Si se supera, no imprime datos:
concretar el puntero o reducir --limite. El puntero vacío representa el documento;
`/` representa una clave vacía. SHA-256 identifica los bytes históricos o la
representación de intercambio reconstruible, no un objeto de Git ni vigencia
técnica de dependencias. La [verificación del almacén](almacen-datos.md#consulta-y-administración)
contrasta valores y huellas.

`--actualizar` ejecuta por sí solo la comprobación de integridad SQLite.
`--verificar` añade esa comprobación a una búsqueda o lectura. `--solo-base`
se conserva por compatibilidad.

Las [vistas de emplazamiento](../specs/SPEC-003-consulta-selectiva-json.md)
conservan sus filtros y comprobaciones mediante consultar_json.py; también usan
SQLite. Sus nombres históricos y sus contadores de bytes de representación se
conservan para interpretar las evaluaciones previas, no para medir E/S física.

## Contenedor opcional

La receta queda pendiente de una prueba de ejecución. Desde la raíz, prepara
un contexto con el Dockerfile y los dos scripts que usa la imagen.

```powershell
$contexto = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path (Join-Path $contexto 'scripts') | Out-Null
Copy-Item -LiteralPath scripts/buscar_contexto.py,scripts/almacen_datos.py -Destination (Join-Path $contexto 'scripts')
Copy-Item -LiteralPath docker/contexto/Dockerfile -Destination $contexto
docker build -t tfg-contexto $contexto
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --mount "type=bind,source=C:\ruta-local\carpeta-base,target=/datos,readonly" tfg-contexto "CUL-01.1" --limite 5
```

Usar la carpeta real que contiene datos.sqlite y sus posibles journals, accesible
al UID 65534. Montar la carpeta permite ver auxiliares de una escritura concurrente;
si hace falta recuperar un journal, hacerlo desde el host y repetir. El contexto
temporal puede retirarse tras construir. La imagen usa biblioteca estándar y
python:3.14-slim, sin digest fijado. No garantiza identidad binaria entre fechas.
--base abre la base montada en solo lectura sin restaurar ni publicar copias.

Docker limita ese proceso, no al agente con shell del host. Impedir lecturas
masivas por cualquier herramienta requiere restringir el arnés a consultas
acotadas, sin acceso directo al repositorio, SQLite o Docker. Las reglas del
agente no constituyen una barrera de permisos. Véanse [seguridad de Docker](https://docs.docker.com/engine/security/)
y [bloqueos de SQLite](https://www.sqlite.org/howtocorrupt.html).

Si está instalada la tarea histórica `TFG-ActualizarIndiceFabricacion`, sus
lanzadores solo comprueban la integridad SQLite. El almacén publica los resultados
independientemente de esa tarea.
