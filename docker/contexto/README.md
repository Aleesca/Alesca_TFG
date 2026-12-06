# Consultar SQLite desde Docker

La receta queda pendiente de una prueba de ejecución. Desde la raíz del
repositorio, en PowerShell, prepara un contexto con los dos scripts que usa
la imagen.

```powershell
$contexto = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path (Join-Path $contexto 'scripts') | Out-Null
Copy-Item -LiteralPath scripts/infra/buscar_contexto.py,scripts/infra/almacen_datos.py -Destination (Join-Path $contexto 'scripts')
Copy-Item -LiteralPath docker/contexto/Dockerfile -Destination $contexto
docker build -t tfg-contexto $contexto
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --mount "type=bind,source=C:\ruta-local\carpeta-base,target=/datos,readonly" tfg-contexto "CUL-01.1" --limite 5
```

Monta la carpeta que contiene `datos.sqlite` y sus posibles archivos auxiliares,
con acceso para el UID 65534. Si SQLite requiere recuperar un journal, hazlo
desde el host y repite. El [Dockerfile](Dockerfile) usa `python:3.14-slim` sin
digest fijado. Su opción `--base` abre la base montada en solo lectura y evita
que la consulta restaure o publique copias.

Las restricciones de lectura y red se aplican al proceso del contenedor. Para
limitar las consultas de un agente, el arnés debe restringir también el acceso
al host y a cualquier otra interfaz que lea la base.
[Seguridad de Docker](https://docs.docker.com/engine/security/) y
[bloqueos de SQLite](https://www.sqlite.org/howtocorrupt.html).
