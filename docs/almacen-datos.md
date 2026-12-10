# Almacén canónico de datos

Los datos que antes ocupaban archivos `.json` en `data/` y `results/` viven en
SQLite. Sus rutas antiguas son identificadores lógicos: no son archivos que
deban abrirse ni volver a generarse.

El material físico se agrupa por ámbito dentro de `data/`. Cada ámbito tiene
su subcarpeta `resultados/` cuando corresponde; por ejemplo,
`data/emplazamiento/resultados/` y `data/fabricacion/resultados/`. Las claves
históricas `data/` y `results/` siguen aceptándose en el almacén para conservar
huellas y referencias; también se aceptan las rutas actuales por ámbito.

## Ubicación y recuperación

La base activa se calcula con el directorio del usuario y una identidad de la
raíz del repositorio. Cada copia utiliza una base propia fuera de Google Drive.
`gestionar_datos.py estado` muestra la ubicación efectiva.

`data/almacen/datos.sqlite.gz` es una copia SQLite cerrada, comprimida y
versionada en Git. No contiene journals ni conexiones activas. Al faltar la
base local o cambiar la copia portable (por ejemplo tras un checkout), Python
la restaura y comprueba su integridad. La copia portable es la autoridad para
recuperación y sincronización; no editar la base local con SQL externo.

Cada cambio guardado publica una copia portable completa.
Un bloqueo local entre procesos cubre restauración, lectura, escritura y
publicación. Si una escritura no llega a publicarse, el acceso siguiente
restaura la copia cerrada anterior. No trabajar simultáneamente sobre la misma
copia portable desde dos equipos: Drive no coordina transacciones y puede
crear versiones en conflicto. Una copia cerrada puede sincronizarse; una base
activa no se comparte entre equipos.

Git conserva versiones completas de la copia comprimida, sin diff por líneas.
Para revisar datos se usan consultas acotadas sobre la versión correspondiente;
para recuperar un estado se restaura su copia con Git. Un binario comprimido
no sustituye una política de copias externas de seguridad a largo plazo.

## Modelo y escritura

`scripts/infra/almacen_datos.py` es la única persistencia de los documentos migrados:

- `documents`: identificador lógico, SHA-256 y metadatos de representación.
- `nodes`: documento, puntero, padre, clave, orden, tipo y valor escalar.
  Las colecciones se representan con relaciones; las lecturas recuperan estas
  filas y no deserializan un BLOB completo.
- `documents.original`: bytes importados conservados como evidencia para
  mantener las huellas históricas exactas. No es la fuente para leer valores.
  Una escritura nueva reemplaza esos bytes por valores tipados y metadatos de
  representación; su huella puede reconstruirse para verificar dependencias.

Este esquema preserva las estructuras existentes sin inventar relaciones de
dominio. No es todavía un conjunto de tablas específicas de piezas, máquinas
y operaciones. Un esquema de dominio puede añadirse para consultas concretas
sin reintroducir los JSON como intermediarios.

Los productores usan `load(ruta)` y `save(ruta, resultado, ...)`. Los resultados
se calculan en memoria y se escriben en tablas en una transacción; no se crea
el archivo `.json`. La serialización en memoria se conserva para normalizar
tipos admitidos y reproducir huellas de intercambio, no como almacenamiento
canónico. Las rutas externas y archivos distintos de los documentos migrados
siguen usando el sistema de archivos: PDF, CAD, CSV, figuras y logs.
Los JSON comprimidos de proveedores, como las series meteorológicas, se
conservan como entradas originales externas al conjunto migrado.

Al guardar en una ruta de resultados, `save` conserva la publicación si la
única diferencia es el valor de huellas declaradas de documentos SQLite. Se
conservan también sus huellas históricas y los bytes de la copia portable. Los
valores publicados, el orden, la lista de fuentes y las huellas de archivos
externos se comparan como parte de la publicación. Usar
`actualizar_procedencia=True` cuando el productor publica un nuevo registro de
evidencia y la nueva procedencia es parte del entregable.

Los productores que reutilizan cálculos preparan una `clave_calculo` con sus
entradas efectivas, código y entorno. `cargar_calculo` consulta esa clave en
la tabla `calculos`, que se crea al registrar el primer cálculo. La clave y el
resultado se guardan en la misma transacción. Si el cálculo se repite por un
cambio de entrada o de modelo y produce el mismo contenido, se actualiza la
clave y se conserva la huella del documento publicado. Las copias anteriores
son compatibles y adquieren la referencia cuando el productor calcula y publica.

`digest`, `exists`, `size`, `glob_paths` y `unlink` resuelven también los
identificadores lógicos. No usar `Path.read_text`, `Path.exists`, `glob` ni
`open` sobre ellos. No parcheamos `pathlib` ni interceptamos globalmente Python.
Lanzar Python mediante `scripts/uv.ps1 run --locked` o `scripts/uv.sh run --locked`;
ambos añaden los módulos del proyecto al entorno del proceso.

## Consulta y administración

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py estado
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py vigencia --solo-datos
```

La verificación contrasta integridad SQLite, relaciones declaradas, valores y
huellas de todos los documentos. No certifica vigencia técnica de fuentes ni
equivalencia de resultados con una nueva ejecución del cálculo. Una huella de
archivo no es el identificador de objeto Git. Cambiar un script puede hacer que
las huellas de resultados históricos señalen revisión; no se actualizan para
fingir que esos resultados se han recalculado.
Los scripts que entran en las huellas de los contrastes de plantilla se
extraen con saltos LF según [.gitattributes](../.gitattributes). Así se
pueden comprobar las mismas huellas al cambiar de sistema operativo.

`gestionar_datos.py vigencia` (opcionalmente con un documento concreto y
`--solo-datos` o `--detalle`) inspecciona tanto `huellas_sha256` como
`fuentes_sha256` en los documentos almacenados, ignora de forma segura los que
no son objetos JSON, localiza los PDF movidos a `00_TFG_Fuentes` mediante
`fuentes_externas.ruta_fuente()` antes de marcarlos ausentes y clasifica cada
discrepancia en `datos`, `codigo` (`.py`) o `ruta_ausente` dentro de
`resumen_causas`. Devuelve código `0` si todo coincide, `1` si hay
discrepancias o faltan huellas en un documento concreto y `2` ante error de
consulta.

La salida identifica su alcance como `procedencia`. El [criterio de recálculo](recalculo-resultados.md)
documenta cuándo una discrepancia justifica volver a ejecutar un productor.

La publicación de datos la realizan los productores directamente al escribir en
el almacén; `scripts/infra/buscar_contexto.py --actualizar` únicamente comprueba
la integridad del almacén SQLite.

El exportador de mallas ejecutado en IronPython escribe temporalmente cuatro
salidas JSON físicas. Tras finalizar por completo la exportación, ejecutar
`scripts/uv.ps1 run --locked python scripts/infra/gestionar_datos.py importar-exportacion`.
El comando exige las cuatro salidas y el estado correcto de ambos informes,
valida e incorpora los datos y retira cada archivo solo
si sus bytes siguen siendo los importados. No ejecutar ambos procesos a la vez.
Si una salida física difiere de la base, la lectura falla para evitar usar una
versión antigua inadvertidamente. La exportación CAD/Mechanical no se ha
ejecutado para probar esta adaptación de rutas.

`gestionar_datos.py inventario` enumera estáticamente los accesos de los módulos
bajo `scripts/`, `src/` y `tests/`.
`retirar` es una operación de migración: verifica todos los originales presentes
antes de retirar ninguno. Un original con huella diferente impide la retirada.
No usarla para eliminar datos nuevos sin importarlos y revisarlos primero.

La [guía de consulta](busqueda-contexto.md) define los límites de respuesta.
La gestión de PDF sigue en [gestion-fuentes.md](gestion-fuentes.md); su catálogo
también se conserva en SQLite. El hook comprueba el catálogo de la copia staged
en Git, independientemente de la base local de trabajo.
