# Consultar datos mediante SQLite

Los documentos de los ámbitos de data/ están en el [almacén canónico](almacen-datos.md).
Sus identificadores conservan la extensión .json para resolver las referencias
históricas; no corresponden a archivos que deban abrirse ni generarse.

Desde la raíz, en PowerShell:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/recuento-puestos.json --pointer /puestos/0
.\scripts\uv.ps1 run --locked python scripts/gestionar_datos.py verificar
```

En Unix usar `bash scripts/uv.sh run --locked python` y los mismos argumentos.

La búsqueda consulta valores escalares, punteros e identificadores en tablas
SQLite. Exige todas las palabras en un mismo valor y su ubicación; no reconoce
sinónimos ni agrupa los escalares hermanos como el antiguo índice FTS5.
Devuelve hasta 30 resultados, con extractos de 600 caracteres y aviso de recorte.
También permite encontrar números. Ausencia de resultados no demuestra ausencia
de información. Ampliar con --leer usando el puntero del registro padre para
consultar condiciones, unidades y fuentes juntas.

La lectura recupera filas del subárbol, no un documento JSON padre desde disco.
La salida completa de búsquedas y lecturas tiene un máximo de 24576 bytes UTF-8,
incluidos metadatos, sangrado y salto final. Si se supera, no imprime datos:
concretar el puntero o reducir --limite. El puntero vacío representa el documento;
`/` representa una clave vacía. SHA-256 identifica los bytes históricos o la
representación de intercambio reconstruible, no un objeto de Git ni vigencia
técnica de dependencias. `gestionar_datos.py verificar` contrasta valores y huellas.

Ya no hay caché que actualizar desde JSON. --solo-base se acepta por compatibilidad.
--actualizar y --verificar comprueban integridad de la base canónica, sin releer
originales. La base local se restaura automáticamente desde la copia portable
cuando esta cambia. Una escritura del productor pasa a estar disponible tras
publicarse su transacción y copia cerrada.

Las [vistas de emplazamiento](../specs/SPEC-003-consulta-selectiva-json.md)
conservan sus filtros y comprobaciones mediante consultar_json.py; también usan
SQLite. Sus nombres históricos y sus contadores de bytes de representación se
conservan para interpretar las evaluaciones previas, no para medir E/S física.

## Contenedor opcional

Docker no está instalado en el equipo de migración: esta receta sigue sin prueba
de ejecución. Preparar un contexto pequeño, sin enviar el repositorio a Docker:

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

La tarea histórica TFG-ActualizarIndiceFabricacion, si está instalada, ahora
solo comprueba la base; ya no es necesaria para mantener resultados al día.
Se puede deshabilitar en el Programador de tareas. Se conservan los ejecutables
de la tarea mientras siga instalada. No se ha modificado ninguna tarea del sistema.
