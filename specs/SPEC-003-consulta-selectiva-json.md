# SPEC-003 — Consulta selectiva de JSON

## Contrato del piloto

`scripts/consultar_json.py` consulta, sin modificar fuentes, los cuatro IDs
de `preseleccion.json`, sus quince criterios en `comparacion-criterios.json`,
las rúbricas de `criterios-usuario.json` y `seleccion.json`. No calcula notas.
Conserva `null`, intervalos, estados y texto literalmente como valores JSON.

La consulta `criterio` exige nombre exacto y admite un finalista o los cuatro.
Devuelve valoración, fundamento disponible, rúbrica, pendientes del criterio y
de la parcela, y estado de elección. La aptitud de los finalistas se consulta
con `seleccion`, una vez, que devuelve estado y aptitud. En la ficha de Magaz
incluye además el array `configuraciones`, que distingue base auxiliar,
principal y variante. Es un campo de la consulta, no un contrato de encaje.

Cada fragmento incluye archivo, SHA-256 y ubicación JSON Pointer, sin repetir
los escalares de sus ancestros. Las evidencias se recuperan a un nivel; no se
siguen enlaces externos ni se atribuyen a la parcela documentos citados solo
a escala territorial. El registro de fundamento se conserva completo. Se puede
ampliar con `leer ARCHIVO --pointer /ruta` dentro de los archivos del catálogo.

Los selectores admitidos son claves separadas por puntos y filtros literales
`[campo=texto]`, sin equivalencias entre `id`, `espacio_id` e `inmueble_id`.
Solo las composiciones presentes en el piloto (formación ` y ` empleo y las
tres claves fiscales separadas por ` / `) se descomponen explícitamente.
No se ejecuta texto. Cada parte debe resolver exactamente un valor. Una parte
ausente, varias coincidencias o sintaxis no soportada se informa sin escoger
una coincidencia. Referencias sin selector conservan archivo y estado
`sin_selector` y no abren el archivo; la ampliación queda en `leer`. Los
campos `archivo_entidad` y `archivo_rutas` se registran por separado; no se
inventa un selector de entidad.

Cada comando abre solo los archivos que resuelve. `inventario` abre las
referencias que tienen selector. El catálogo con estructura e identidades se
construye únicamente con `--catalogo`: se compara por SHA-256 y versión, y se
regenera al cambiar. Un archivo ausente o inválido se registra; una fuente
base inválida impide consultar. Se rechazan claves JSON duplicadas y rutas
que salgan de la raíz. No se usa SQLite: este volumen no requiere consultas
SQL ni un servicio permanente.

## Aceptación y evaluación

- Los 60 pares finalista/criterio devuelven la nota exacta y su ubicación;
  la ausencia de fundamento se indica, nunca se completa.
- Las pruebas cubren referencias rotas, filtros múltiples, compuestos, claves
  duplicadas, `null`, escape de punteros, límites de ruta y cambio de fuente.
- `inventario` enumera cada relación con origen y resultado de resolución.
- `evaluar` compara cuatro tareas (dos criterios individuales, uno con
  referencia sin selector, comparación de cuatro y estado de elección).
  Cada tarea parte sin archivos cargados. Mide los bytes leídos del disco y
  los bytes UTF-8 de la respuesta compacta, y los confronta con el tamaño
  del cierre completo (bases más archivos citados). No copia en la respuesta
  los archivos sin selector. No llama bytes «tokens» ni estima dinero. El
  resultado es reproducible, no una bitácora.
- La continuidad sigue limitada al emplazamiento. Extender a otros dominios
  requiere ampliar contrato y pruebas.

## Uso

Desde la raíz, con `.\scripts\uv.ps1 run --locked python` en Windows o
`bash scripts/uv.sh run --locked python` en Unix:

```text
scripts/consultar_json.py descubrir
scripts/consultar_json.py criterio "Precio Suelo" --inmueble ESP-CYL-01
scripts/consultar_json.py criterio "Carga impositiva"
scripts/consultar_json.py seleccion
scripts/consultar_json.py inventario
scripts/consultar_json.py leer data/emplazamiento/precios-suelo.json --pointer /inmuebles/0
scripts/consultar_json.py evaluar
scripts/consultar_json.py evaluar --guardar
```

`--catalogo` es una opción global anterior al subcomando; su ruta debe estar
dentro de `.cache/consulta-json/` para evitar sobrescribir fuentes.
`evaluar --guardar` regenera [la evaluación](../results/consulta-json/evaluacion.json)
con los bytes leídos, el tamaño del cierre y el SHA-256 de sus archivos. Una
tarea es más barata que abrir el cierre completo cuando sus bytes leídos son
menores. No mide tiempo humano, latencia ni llamadas reales de un agente.

## Fundamento técnico

Las ubicaciones siguen [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html).
Las huellas usan [hashlib](https://docs.python.org/3/library/hashlib.html)
sobre bytes originales: detectan cambios, no prueban vigencia o corrección.
El lector usa [json](https://docs.python.org/3/library/json.html) y rechaza
duplicados conforme a las limitaciones de interoperabilidad de
[RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html). La gramática de los
selectores es una decisión de este piloto.
