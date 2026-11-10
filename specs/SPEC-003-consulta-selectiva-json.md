# SPEC-003 — Consulta selectiva de JSON

El nombre es histórico. Los identificadores `.json` de esta especificación
se resuelven ahora en el [almacén canónico SQLite](../docs/almacen-datos.md).
Los contadores de bytes conservados corresponden a representaciones lógicas,
no a lecturas físicas de archivos ni páginas SQLite. Las reglas de filtros,
resolución y vigencia siguen aplicándose a los valores almacenados.

## Contrato del lector

`scripts/consultar_json.py` consulta sin modificar fuentes los cuatro IDs de
`preseleccion.json`, sus quince criterios en `comparacion-criterios.json`,
las rúbricas de `criterios-usuario.json` y `seleccion.json`. No calcula notas.
Conserva literalmente los valores que devuelve, incluidos `null` e intervalos.

`criterio` exige el nombre exacto y admite un finalista o los cuatro. Su vista
habitual devuelve la valoración completa, los pendientes comunes y de parcela,
los escalares del fundamento y de la medida, y referencias a la rúbrica,
configuraciones y evidencias. Conserva los escalares de selección, incluidas
sus condiciones y límites. Las colecciones de evidencia quedan en sus fuentes.
La vista breve no abre las evidencias externas ni las configuraciones: conserva
archivo y selector, o el puntero conocido, con estado `no_verificada`. No les
atribuye una huella actual ni afirma que resuelvan o estén disponibles. Las
referencias sin selector siguen identificadas como `sin_selector`.
`seleccion` muestra esos escalares y el estado de aptitud de cada finalista;
los requisitos completos deben revisarse antes de declarar admisibilidad.

Una referencia comprobada lleva archivo, SHA-256 y JSON Pointer. `dato` es un
subárbol intacto; `campos` es una proyección de sus escalares e intervalos numéricos,
no el subárbol completo. No se recorta texto. Las vistas breves se rechazan
si su JSON compacto supera 24.576 bytes UTF-8, sin contar el salto final.
El límite permite comparar los cuatro finalistas actuales conservando sus
condiciones; no es una estimación de tokens. Se puede concretar la consulta
o pedir `--detalle` para ampliar.

`criterio --detalle` abre y comprueba las evidencias y conserva el fundamento
completo, la rúbrica, las configuraciones de Magaz y las evidencias a un nivel.
Los fallos de resolución y archivos inaccesibles se informan en esa consulta.
`seleccion --detalle` devuelve la selección y las aptitudes completas. Para justificar una nota con
toda su evidencia, conviene pedir detalle directamente. `leer ARCHIVO
--pointer /ruta` recupera un subárbol exacto del catálogo: exige un puntero
no vacío y nunca vuelca el documento padre por omisión.

`inventario` muestra recuentos por estado y todas las referencias no resueltas,
incluidas las que carecen de selector. `inventario --detalle` enumera cada
relación y sus fragmentos completos. El catálogo persistido es optativo y se
regenera solo con `--catalogo`, mediante comparación de versión y huellas.

Los selectores son claves separadas por puntos y filtros literales
`[campo=texto]`. No se equiparan `id`, `espacio_id` e `inmueble_id`. Solo se
descomponen los dos compuestos presentes: formación ` y ` empleo y las tres
claves fiscales con ` / `. Cada parte debe resolver un único valor. Se informa
ausencia, multiplicidad o sintaxis no soportada sin escoger coincidencias.
Una referencia sin selector no abre su archivo. `archivo_entidad` y
`archivo_rutas` se conservan por separado. No se siguen enlaces externos ni
se atribuye a una parcela un dato citado solo a escala territorial.

Se rechazan claves duplicadas y rutas que salgan de la raíz, también mediante
enlaces simbólicos. Una fuente base inválida impide consultar; una evidencia
inaccesible se informa. El script lee los JSON en proceso: esos bytes de disco
no entran por ello en la conversación. Se mantiene JSON, sin servicio de base
de datos ni nuevo sistema de recuperación.

## Correspondencia de resultados con sus dependencias

`vigencia ARCHIVO` compara las `huellas_sha256` declaradas por un objeto JSON
con los archivos actuales y sigue las dependencias JSON que también declaran
huellas. No cambia los resultados ni sus huellas históricas. La salida breve
identifica rutas y estados; `--detalle` añade las huellas registrada y actual.

`coinciden` significa únicamente que coinciden las huellas declaradas. Una
diferencia directa o transitiva, un ciclo o una dependencia inaccesible produce
`requiere_revision`. Si faltan huellas se devuelve `sin_huellas`. El alcance
del comando es la comparación de las huellas declaradas. Su uso es opcional,
según la necesidad concreta de comparar dependencias.

El comando termina con código 0 si coinciden, 1 si requieren revisión o faltan
huellas, y 2 ante error de consulta. Las vistas breves mantienen el mismo
límite de tamaño; el detalle se solicita expresamente.

## Comprobación y comparación

Las pruebas contrastan los 60 pares criterio/finalista y sus ubicaciones,
los pendientes, condiciones, intervalos y `null`, así como la recuperación
del contenido omitido. Cubren fallos de referencias y punteros, claves
duplicadas, rutas, cambios de fuente y discrepancias transitivas de huellas.

`evaluar` compara con las mismas fuentes cuatro tareas de consulta entre la
interfaz completa conservada (`antes`) y la breve (`despues`). Añade una
justificación que comienza breve y luego pide detalle: suma ambas respuestas
y ambas lecturas, con una instancia nueva por consulta. Esto permite detectar
cuándo una ampliación cuesta más que pedir detalle desde el principio.

La comparación registra bytes de disco, suma de bytes de respuestas, número
de consultas, coincidencia de valoraciones y estado, y huellas de fuentes y
código. Es un ensayo de recuperación determinista; no una sesión de agentes
ni una validación de la interpretación de las fuentes. Los tokens, el contexto
total de modelos y subagentes, las llamadas y las correcciones de agentes
quedan `null` porque el ensayo no tiene esa telemetría. No estima dinero ni
afirma un ahorro de tokens. Esa comparación requiere métricas reales de todas
las llamadas de las sesiones contrastadas, con calidad equivalente.
La vista breve de criterio evita ahora las lecturas de evidencias y
configuraciones; la completa sigue comprobándolas. Su igualdad de valoraciones
y estado de selección no significa igualdad de verificación de evidencias.

## Uso

Desde la raíz, anteponer `.\scripts\uv.ps1 run --locked python` en Windows
o `bash scripts/uv.sh run --locked python` en Unix:

```text
scripts/consultar_json.py descubrir
scripts/consultar_json.py criterio "Precio Suelo" --inmueble ESP-CYL-01
scripts/consultar_json.py criterio "Carga impositiva" --detalle
scripts/consultar_json.py seleccion
scripts/consultar_json.py inventario
scripts/consultar_json.py leer Data/emplazamiento/precios-suelo.json --pointer /inmuebles/0
scripts/consultar_json.py vigencia Data/definicion-piezas/resultados/caracteristicas.json
scripts/consultar_json.py evaluar --guardar
```

`--catalogo` precede al subcomando y solo escribe en `.cache/consulta-json/`.
`evaluar --guardar` regenera la comparación (`Data/consulta-json/resultados/evaluacion.json`).
Es una salida reproducible, no una bitácora. El lector sigue limitado al
emplazamiento; otros dominios no se incorporan automáticamente.

Las ubicaciones siguen [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html).
Se usan [hashlib](https://docs.python.org/3/library/hashlib.html) para huellas y
[json](https://docs.python.org/3/library/json.html), rechazando duplicados ante
las limitaciones de interoperabilidad de [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html).
