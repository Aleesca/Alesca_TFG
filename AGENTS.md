# Trabajo en el repositorio

Haz solo lo pedido.

No inventes datos, fuentes ni resultados. Lo que se presenta es la memoria en `TFG_Memoria/`. El texto guardado que no sea la memoria tiene que seguir siendo cierto.

Los nombres de archivos son funcionales. El historial lo lleva Git. Un plan, si hace falta, va en `plans/` y se retira cuando el trabajo ya está en el archivo. No dejes bitácoras de ejecución.

Python se lanza con `scripts/uv.ps1` en PowerShell o `scripts/uv.sh` en Unix, y con `--locked`.

En el momento de realizar decisiones operativas, consulte al user si buscar fuentes que ratifiquen dichas decisiones.

Si eres GPT 6.1 Sol y recibes directamente del usuario la solicitud de buscar en la web, delega la búsqueda en un subagente con GPT 6 Luna (effort medio) para que te reporte la información de la manera más adecuada.

El agente principal resuelve el trabajo habitual y formula las preguntas al usuario. Delega además cuando se pida un contraste independiente o cuando una tarea separable justifique aislar contexto. Cada encargo lleva solo los archivos y hechos necesarios, un resultado concreto y una respuesta breve con referencias. No delegues un paso solo por ser auxiliar de la tarea pedida.

En el caso de que haya que analizar la geometría de la culata y el cigüeñal, activa el MCP de Fusion para realizar esa tarea.

No desarrolles la memoria como parte de otra tarea. No crees ni edites `.tex` de `TFG_Memoria/` salvo que el usuario lo pida en esa petición, o que el `.md` que se está ejecutando lo encargue de forma expresa. Una decisión, un cálculo o un dato nuevo no autorizan por sí solos a redactar el capítulo. Si toca editar esos `.tex`, activa antes la skill `redactar-latex-academico`.

## Consultas y trazas grandes

Una búsqueda web conserva pasajes. El PDF o el HTML se guarda en `data/emplazamiento/fuentes/`. Al repositorio entra el hecho que usa un cálculo: valor, unidad, fecha, ruta, página y una cita corta. Ese hecho se escribe después de abrir la página citada.

Para un criterio o una parcela, ejecuta `scripts/consultar_json.py`: la vista habitual conserva la valoración, los pendientes y las referencias. Usa `--detalle` cuando la pregunta requiera el fundamento completo, o `leer ARCHIVO --pointer /ruta` para ampliarlo. El script abre el JSON padre; la conversación recibe la respuesta. `inventario` muestra recuentos y referencias no resueltas; su detalle se pide expresamente.

Antes de presentar un resultado derivado como actual, comprueba sus huellas con `scripts/consultar_json.py vigencia ARCHIVO`. Revisa las diferencias y sus consecuencias antes de recalcular los afectados. Que un resumen coincida con su traza no acredita que las entradas sigan iguales. No actualices una huella histórica sin ejecutar el cálculo que la registra.

Para maniobras, encajes, humedad y rutas, ejecuta el script y lee el resumen o la salida impresa. Estas trazas quedan en disco y no se abren en la conversación:

- `results/emplazamiento/diagnostico-maniobras-implantaciones-resumen.json` resume el veredicto. La geometría sigue en `diagnostico-maniobras-implantaciones.json` y en `maniobras-preliminares.json`.
- `results/emplazamiento/encajes-finalistas-resumen.json` y `encaje-magaz-resumen.json` resumen las áreas. Los polígonos siguen en los JSON completos.
- `data/emplazamiento/humedad-era5-1991-2020-resumen.json` guarda la humedad media. Las series siguen en los `.json.gz`, incluida `clima-era5-1991-2020.json.gz`.
- `data/emplazamiento/red-logistica.json` y las respuestas OSRM de `fuentes/valcorba-soria/` conservan la matriz y las rutas. Las medias ya calculadas están en `results/emplazamiento/indicadores-emplazamiento.json`, dentro de `meteorologia` y `logistica`.

`scripts/actualizar_precios_emplazamiento.py` lee la muestra `data/emplazamiento/precios-industriales-muestra-provincial.json`. No lee ni copia el catálogo archivado `data/emplazamiento/fuentes/precio-provincial/aragon-iaf-poligonos-industriales.json`. Una oferta nueva es una fila de esa muestra, con su PDF en `fuentes/precio-provincial/`. 
