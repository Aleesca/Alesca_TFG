# Consultar datos mediante SQLite

Desde la raíz, con `scripts/uv.ps1 run --locked python scripts/buscar_contexto.py`
(o `bash scripts/uv.sh run --locked python scripts/buscar_contexto.py` en Unix):

- `--actualizar`: importar los JSON de data/ y results/ a la base local.
- `"CUL-01.1" --limite 5`: buscar fragmentos.
- `--leer RUTA --pointer PUNTERO`: recuperar un subárbol desde SQLite.
- `--solo-base`: consultar sin recorrer ni abrir fuentes; instantánea sin verificar vigencia.
- `--verificar`: releer originales y comprobar huellas.
- `--base RUTA`: elegir otra ubicación local de la base.

Usar la ruta y el JSON Pointer obtenidos en la búsqueda. El puntero vacío
representa el documento; `/` representa una clave vacía. La lectura comprueba
SHA-256. La salida completa, con metadatos, sangrado y salto final, tiene un
límite de 24576 bytes UTF-8 para lecturas y búsquedas. Si se supera, se rechaza
sin imprimir datos: concretar el puntero o reducir --limite.
Conservar unidades, condiciones y fuentes al interpretar los datos.

Python conserva bytes originales, huella, ruta lógica y fragmentos FTS5 en SQLite.
La base regenerable reside en `%LOCALAPPDATA%\alesca-tfg\contexto\<16 hex>\indice.sqlite`
(caché del usuario en Unix), fuera de Git y de la carpeta sincronizada.
La consulta normal comprueba metadatos y actualiza los documentos cuya firma
cambió. Si cambian bytes conservando la firma, solo --verificar detecta el cambio.
Después de ejecutar productores o sincronizar cambios, usar --actualizar
--verificar antes de --solo-base si se necesita cotejar todos los originales.
La huella corresponde a los bytes del archivo, no al identificador de objeto de
Git, y no certifica vigencia de dependencias ni detecta cambios accidentales
respecto a una referencia externa. La actualización es transaccional: un JSON
inválido o que cambia durante su lectura impide publicar cambios parciales.

La búsqueda devuelve como máximo 30 fragmentos. Recorta extractos a 600 caracteres
indicando el recorte. Exige palabras en un mismo fragmento, separa guiones, no
reconoce sinónimos ni indexa listas numéricas. Ausencia de resultados no demuestra
ausencia de datos. Ampliar con --leer, sin abrir el JSON en el contexto del agente.
La [consulta de emplazamiento](../specs/SPEC-003-consulta-selectiva-json.md)
conserva vistas y comprobaciones especializadas; todavía lee los originales.

Los scripts de cálculo siguen leyendo y escribiendo JSON. Esta fase no convierte
SQLite en fuente canónica ni autoriza borrar esos archivos. Retirarlos requiere
migrar productores, consumidores, validadores y referencias, y definir cómo
revisar cambios y restaurar datos sin depender de un binario sin historial legible.

## Contenedor de consulta

Preparación opcional con Docker instalado; no validada en este equipo:

```powershell
$contexto = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path (Join-Path $contexto 'scripts') | Out-Null
Copy-Item -LiteralPath scripts/buscar_contexto.py -Destination (Join-Path $contexto 'scripts')
Copy-Item -LiteralPath docker/contexto/Dockerfile -Destination $contexto
docker build -t tfg-contexto $contexto
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --mount "type=bind,source=C:\ruta-local\carpeta-base,target=/datos,readonly" tfg-contexto "CUL-01.1" --limite 5
```

Usar la carpeta real que contiene indice.sqlite y sus posibles journals.
Montar el directorio permite a SQLite ver los archivos auxiliares de una escritura
concurrente; no montar solo el archivo principal. Si necesita recuperar un journal
pendiente y el montaje de solo lectura lo impide, la consulta falla: finalizar
la recuperación desde el host y repetir. La carpeta debe ser accesible al UID
65534 del contenedor. El contexto temporal de construcción contiene solo el lector
y el Dockerfile; puede retirarse tras construir la imagen.
La imagen recibe SQLite en modo de solo lectura, sin montar el repositorio ni los JSON. Usa la
biblioteca estándar, sin dependencias Python adicionales. Los cálculos siguen
usando uv --locked. La etiqueta de Python no fija digest, por lo que no garantiza
identidad binaria entre construcciones en fechas distintas.

Docker restringe este proceso, pero no al agente con shell del host. Impedir
lecturas masivas exige un arnés con acceso solo a una interfaz acotada y sin
acceso al repositorio, SQLite o Docker. Las reglas evitan lecturas accidentales;
no son una barrera de seguridad. Véanse [seguridad de Docker](https://docs.docker.com/engine/security/)
y [bloqueos de SQLite](https://www.sqlite.org/howtocorrupt.html).
La advertencia sobre sistemas remotos no demuestra corrupción en Google Drive;
mantener la base activa local evita depender de la sincronización de auxiliares.

## Actualización programada

Con PowerShell 7, `scripts/instalar_actualizacion_indice.ps1` prepara la tarea
TFG-ActualizarIndiceFabricacion, al iniciar sesión y cada 15 minutos. Aunque
conserva el nombre histórico, ahora actualiza ambas áreas completas. Se revisa
o deshabilita en el Programador de tareas y necesita configuración por copia.
No envía datos a una IA ni sustituye comprobar dependencias.
