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

El `digest` de un JSON lógico es el SHA-256 de sus bytes, registrado en
`documents.sha256`. Una escritura con el mismo valor JSON canónico completo
conserva el documento guardado y no republica la copia. Una escritura con un
valor distinto publica una copia portable completa.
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
  filas y no deserializan un BLOB completo. La tabla es `WITHOUT ROWID`: se
  guarda ordenada por documento y puntero, sin índices adicionales.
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

`digest`, `exists`, `size` y `unlink` resuelven también los
identificadores lógicos. No usar `Path.read_text`, `Path.exists`, `glob` ni
`open` sobre ellos. No parcheamos `pathlib` ni interceptamos globalmente Python.
Lanzar Python mediante `scripts/uv.ps1 run --locked` o `scripts/uv.sh run --locked`;
ambos añaden los módulos del proyecto al entorno del proceso.

## Consulta y administración

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py estado
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
```

La verificación contrasta integridad SQLite, relaciones declaradas, valores y
huellas de todos los documentos. No certifica vigencia técnica de fuentes ni
equivalencia de resultados con una nueva ejecución del cálculo.

La publicación de datos la realizan los productores directamente al escribir en
el almacén; `scripts/infra/buscar_contexto.py --actualizar` únicamente comprueba
la integridad del almacén SQLite.

`gestionar_datos.py inventario` enumera estáticamente los accesos de los módulos
bajo `scripts/`, `src/` y `tests/`.
`retirar` es una operación de migración: verifica todos los originales presentes
antes de retirar ninguno. Un original con huella diferente impide la retirada.
No usarla para eliminar datos nuevos sin importarlos y revisarlos primero.

La [guía de consulta](busqueda-contexto.md) define los límites de respuesta.
La gestión de PDF sigue en [gestion-fuentes.md](gestion-fuentes.md); su catálogo
también se conserva en SQLite. El hook comprueba el catálogo de la copia staged
en Git, independientemente de la base local de trabajo.

## Regeneración y caché local del motor DES

[`scripts/infra/regenerar.py`](../scripts/infra/regenerar.py) construye el grafo
de dependencias reales a partir de las lecturas y escrituras registradas en el
almacén (`regenerar.json`) y ejecuta en paralelo las tareas independientes sin
superar el presupuesto global de 8 núcleos de rendimiento (`PRESUPUESTO_CPU = 8`,
propagado a los subprocesos mediante `TFG_PROCESOS_MAX` y acotado por
[`scripts/simulacion/paralelo.py`](../scripts/simulacion/paralelo.py)). En
arranque en frío sin histórico previo respeta el orden declarado en `TAREAS`, y
serializa automáticamente los cálculos que escriben un mismo documento o forman
dependencias mutuas.

[`src/simulador/motor.py`](../src/simulador/motor.py) ofrece además ejecución
por lotes nativos en C++ (`simular_lote`, con `std::thread` acotado a los
núcleos de rendimiento) y una caché local opcional en `build/cache-des/` (fuera
de Git) para réplicas largas. Cada entrada se indexa por el SHA-256 exacto de
las fuentes y opciones de compilación del núcleo C++, el payload binario completo
del caso y la estructura y estado inicial de todos los generadores `NumPy`, de
modo que cualquier cambio en código, parámetros, política, semilla o modo de
salida invalida la entrada de forma automática. La caché puede desactivarse con
`TFG_CACHE_DES=0` o `usar_cache=False`, redirigirse con `TFG_CACHE_DES_DIR` y
acotarse en tamaño con `TFG_CACHE_DES_MAX_GB` (4 GiB por defecto).
