# SPEC-003 — Consulta selectiva de JSON

El nombre es histórico. Los identificadores `.json` de esta especificación
se resuelven ahora en el [almacén canónico SQLite](../docs/almacen-datos.md).
Las reglas de filtros y resolución se aplican a los valores almacenados.

## Contrato del lector

`scripts/infra/consultar_json.py` consulta sin modificar fuentes los IDs de
`preseleccion.json`, sus quince criterios en `comparacion-criterios.json`,
las rúbricas de `criterios-usuario.json` y `seleccion.json`. No calcula notas.
Conserva literalmente los valores que devuelve, incluidos `null` e intervalos.

`criterio` exige el nombre exacto y consulta toda la preselección si se omite
`--inmueble`. Su vista
habitual devuelve la valoración completa, las condiciones que el registro
recoge en los campos de pendientes comunes y de parcela,
los escalares del fundamento y de la medida, y referencias a la rúbrica y
evidencias. Conserva los escalares de selección, incluidas
sus condiciones y límites. Las colecciones de evidencia quedan en sus fuentes.
La vista breve no abre las evidencias externas: conserva
archivo y selector, o el puntero conocido, con estado `no_verificada`. No les
atribuye una huella actual ni afirma que resuelvan o estén disponibles. Las
referencias sin selector siguen identificadas como `sin_selector`.
`seleccion` muestra esos escalares y el estado de aptitud de cada finalista;
los requisitos completos deben revisarse antes de declarar admisibilidad.

Una referencia comprobada lleva identificador, SHA-256 y JSON Pointer. `dato` es un
subárbol intacto; `campos` es una proyección de sus escalares e intervalos numéricos,
no el subárbol completo. No se recorta texto. Las vistas breves se rechazan
si su JSON compacto supera 24.576 bytes UTF-8, sin contar el salto final.
Para una consulta que exceda el límite, se puede indicar un solo inmueble
o pedir `--detalle`.

`criterio --detalle` abre y comprueba las evidencias y conserva el fundamento
completo, la rúbrica y las evidencias a un nivel.
Los fallos de resolución y las evidencias inaccesibles se informan en esa consulta.
`seleccion --detalle` devuelve la selección y las aptitudes completas. Para justificar una nota con
toda su evidencia, conviene pedir detalle directamente.

`inventario` muestra recuentos por estado y todas las referencias no resueltas,
incluidas las que carecen de selector. `inventario --detalle` enumera cada
relación y sus fragmentos completos.

Los selectores son claves separadas por puntos y filtros literales
`[campo=texto]`. No se equiparan `id`, `espacio_id` e `inmueble_id`. Solo se
descomponen los dos compuestos presentes: formación ` y ` empleo y las tres
claves fiscales con ` / `. Cada parte debe resolver un único valor. Se informa
ausencia, multiplicidad o sintaxis no soportada sin escoger coincidencias.
Una referencia sin selector no abre su archivo. `archivo_entidad` y
`archivo_rutas` se conservan por separado. No se siguen enlaces externos ni
se atribuye a una parcela un dato citado solo a escala territorial.

Se rechazan rutas que salgan de la raíz, también mediante enlaces simbólicos.
El lector recupera los documentos migrados desde SQLite y rechaza claves
duplicadas al analizar JSON físicos. Una fuente base inválida impide consultar.

## Comprobación

Las pruebas contrastan los 30 pares criterio/finalista de un caso sintético con
dos inmuebles y los 60 pares del caso real, sus ubicaciones, los pendientes,
condiciones, intervalos y `null`, así como la recuperación del contenido omitido
en las vistas breves. Cubren fallos de referencias y punteros, claves
duplicadas, rutas fuera del repositorio y límites de tamaño de respuesta.

## Uso

Desde la raíz, anteponer `.\scripts\uv.ps1 run --locked python` en Windows
o `bash scripts/uv.sh run --locked python` en Unix:

```text
scripts/infra/consultar_json.py descubrir
scripts/infra/consultar_json.py criterio "Precio Suelo" --inmueble <ESPACIO_ID>
scripts/infra/consultar_json.py criterio "Carga impositiva" --detalle
scripts/infra/consultar_json.py seleccion
scripts/infra/consultar_json.py inventario
```

Para leer fragmentos por puntero o consultar documentos de otros ámbitos, usa la
[consulta general de SQLite](../docs/busqueda-contexto.md) (`buscar_contexto.py --leer`).
Para comprobar `huellas_sha256` y `fuentes_sha256`, usa `gestionar_datos.py vigencia`
descrito en [el almacén de datos](../docs/almacen-datos.md).

Las ubicaciones siguen [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html).
Se usan [hashlib](https://docs.python.org/3/library/hashlib.html) para huellas y
[json](https://docs.python.org/3/library/json.html), rechazando duplicados ante
las limitaciones de interoperabilidad de [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html).
