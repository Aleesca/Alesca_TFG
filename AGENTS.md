# Trabajo en el repositorio

Haz el cambio mínimo necesario para resolver la petición, con las comprobaciones que correspondan, y evita ampliar el trabajo. Si encuentras una limitación cuya resolución requiera una cantidad considerable de trabajo adicional, no la abordes en ese turno: completa lo que puedas y explica la limitación y sus consecuencias al finalizar.

Conserva los antecedentes que aporten información necesaria para comprender decisiones, interpretar resultados o continuar el trabajo. Al retirar contenido duplicado o desactualizado, integra su información válida y necesaria en el documento dueño.

No inventes datos, fuentes ni resultados. Lo que se presenta es la memoria en `TFG_Memoria/`. El texto guardado que no sea la memoria tiene que seguir siendo cierto.

Los nombres de archivos son funcionales. El historial lo lleva Git. Un plan, si hace falta, va en `plans/` y se retira cuando el trabajo ya está en el archivo. No dejes bitácoras de ejecución.

Durante el trabajo, crea commits sin pedir confirmación al completar cada decisión o fase que constituya una unidad coherente y verificable. Sigue la skill `crear-commits-pequenos` y espera a que terminen las comprobaciones y operaciones que puedan afectar al contenido antes de crear el commit. Incluye solo los cambios correspondientes a esa unidad y respeta los cambios preexistentes o ajenos. No fuerces commits de trabajo incompleto ni hagas `push` salvo que se solicite. Al finalizar, informa de los commits creados como indica la skill `crear-commits-pequenos`.

Python se lanza con `scripts/uv.ps1` en PowerShell o `scripts/uv.sh` en Unix, y con `--locked`.

En el momento de realizar decisiones operativas, consulte al user si buscar fuentes que ratifiquen dichas decisiones.

Si eres GPT 6.1 Sol y recibes directamente del usuario la solicitud de buscar en la web, delega la búsqueda en un subagente con GPT 6 Luna (effort medio) para que te reporte la información de la manera más adecuada.

Al hacer consultas con Exa, especialmente en temas de normativas, organismos y catálogos de máquinas o herramientas, da prioridad a la búsqueda de fuentes de España o de Europa, ya que por naturaleza se tiende a buscar en Estados Unidos o Norteamérica (lo que no significa que las fuentes norteamericanas sean incorrectas para otras materias, pero sí que para este ámbito normativo, institucional y de catálogo técnico deben primar las europeas y españolas).

El agente principal resuelve el trabajo habitual y formula las preguntas al usuario. Delega además cuando se pida un contraste independiente o cuando una tarea separable justifique aislar contexto. Cada encargo lleva solo los archivos y hechos necesarios, un resultado concreto y una respuesta breve con referencias. No delegues un paso solo por ser auxiliar de la tarea pedida.

En el caso de que haya que analizar la geometría de la culata y el cigüeñal, activa el MCP de Fusion para realizar esa tarea.

No desarrolles la memoria como parte de otra tarea. No crees ni edites `.tex` de `TFG_Memoria/` salvo que el usuario lo pida en esa petición, o que el `.md` que se está ejecutando lo encargue de forma expresa. Una decisión, un cálculo o un dato nuevo no autorizan por sí solos a redactar el capítulo. Si toca editar esos `.tex`, activa antes la skill `redactar-latex-academico`.

## Fuentes PDF nuevas

Para fuentes PDF nuevas, usa `scripts/fuentes.ps1 anadir` (o
`bash scripts/fuentes.sh anadir`) con título, procedencia y cuaderno. El
[gestor de fuentes externas](docs/gestion-fuentes.md) archiva el original fuera
del repositorio y mantiene `data/fuentes/catalogo.json`. Usa `--sincronizar`
para enviarlo a NotebookLM. No añadas PDF nuevos en `data/` ni migres los ya
versionados como parte de una incorporación. Las revisiones se declaran con
`--sustituye`; consulta mediante el gestor para excluir las sustituidas.

## Consultas de datos

Para localizar información en JSON de fabricación y resultados de definición de piezas, puede usarse `scripts/buscar_contexto.py`; su alcance y límites están en `docs/busqueda-contexto.md`. Comprueba en los originales el contexto y las condiciones de los hallazgos.

Para un criterio o una parcela, ejecuta `scripts/consultar_json.py`: la vista habitual conserva la valoración, los pendientes y las referencias, sin abrir ni verificar evidencias externas o configuraciones. Si el encargo pide justificar o comprobar evidencias, usa `--detalle` directamente para evitar una consulta breve seguida de otra completa. Usa `leer ARCHIVO --pointer /ruta` para ampliar un fragmento concreto. El script abre el JSON padre; la conversación recibe la respuesta. `inventario` muestra recuentos y referencias no resueltas; su detalle se pide expresamente.

Usa consultas selectivas para responder preguntas concretas y amplía la lectura cuando haga falta el fundamento completo. Ejecuta un cálculo cuando el encargo requiera obtener o actualizar su resultado.

`scripts/actualizar_precios_emplazamiento.py` lee la muestra `data/emplazamiento/precios-industriales-muestra-provincial.json`. No lee ni copia el catálogo archivado `data/emplazamiento/fuentes/precio-provincial/aragon-iaf-poligonos-industriales.json`. Una oferta nueva es una fila de esa muestra, con su PDF en el cuaderno C2 del almacén externo.
