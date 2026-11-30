# Trabajo en el repositorio

El user o usuario es el que está realizando el TFG, el alumno, el que dictamina lo que se quiere hacer.

Las comprobaciones de este proyecto se realizan mediante documentación, cálculos y herramientas digitales. La validación física en el laboratorio o en la planta de motorización corresponde a una fase ajena al alcance del trabajo. 

Haz el cambio mínimo necesario para resolver la petición, con las comprobaciones que correspondan, y evita ampliar el trabajo. Si encuentras una limitación cuya resolución requiera una cantidad considerable de trabajo adicional, no la abordes en ese turno: completa lo que puedas y explica la limitación y sus consecuencias al finalizar.

Cuando un escenario queda superado y su registro es consultable, suele bastar con retirarlo de la documentación activa en el mismo cambio. Una referencia breve puede ayudar a comprender decisiones, interpretar resultados o continuar el trabajo. Si al retirar contenido duplicado o desactualizado se encuentra información que sigue siendo necesaria, conviene integrarla en el documento dueño.

En código se prefiere la solución más sencilla que cubra los usos actuales, con una sola implementación cuando se aplica la misma regla. Si un caso límite poco probable añade complejidad, ayuda dejar claro qué requisito cubre o qué fallo concreto evita. Las pruebas unitarias aportan valor cuando verifican un comportamiento relevante o detectan una regresión concreta. Si una prueba repite una comprobación equivalente o fija un detalle de implementación sin valor propio, suele convenir retirarla al revisar ese código.

No inventes datos, fuentes ni resultados. Lo que se presenta es la memoria en `TFG_Memoria/`. El texto guardado que no sea la memoria tiene que seguir siendo cierto.

Los nombres de archivos son funcionales. El historial lo lleva Git. Un plan, si hace falta, va en `plans/` y se retira cuando el trabajo ya está en el archivo. No dejes bitácoras de ejecución.

Durante el trabajo, crea commits sin pedir confirmación al completar cada decisión o fase que constituya una unidad coherente y verificable. Sigue siempre la skill `crear-commits-pequenos` (asunto Conventional Commits en inglés y cuerpo breve obligatorio en inglés indicando alcance y límites; nunca en español ni sin descripción) y espera a que terminen las comprobaciones y operaciones que puedan afectar al contenido antes de crear el commit. Incluye solo los cambios correspondientes a esa unidad y respeta los cambios preexistentes o ajenos. No fuerces commits de trabajo incompleto. Haz `push` solo por petición del usuario, incluida la autorización permanente para las PR que se describe a continuación. Al finalizar, informa de los commits creados como indica la skill `crear-commits-pequenos`.

## Worktree y PR automáticos

- Abre o reutiliza un worktree antes de editar si el encargo abarca varias decisiones verificables o requiere revisar cambios sustanciales en conjunto. Parte de `origin/main` actualizado salvo que el encargo indique otra base. En T3 Code, mueve el hilo con `t3_worktree_handoff` y pasa el encargo y el cierre con PR en `continuationPrompt`. Si la herramienta no está disponible, usa `git worktree add` y trabaja desde el nuevo directorio. Si el alcance crece, traslada solo los cambios de la tarea y comprueba el diff antes de seguir. Un cambio puntual y verificable puede quedarse en el checkout actual.
- En ese flujo, cuando el resultado esté completo y verificado, revisa el diff con la base, publica solo la rama de la tarea y abre o reutiliza su PR sin pedir confirmación. En T3 Code, usa `pull_request_create`. Usa un título y un cuerpo aptos para el mensaje del squash según la skill de commits, con las comprobaciones y los límites. Devuelve el enlace al usuario, que decide cuándo integrar la PR.
- Agrupa en una PR los commits que convenga revisar y revertir juntos. Usa ramas y PR separadas para resultados que convenga conservar por separado y dejen estados intermedios coherentes. Después de un squash, parte de la base actualizada para el siguiente resultado. Conserva una rama o etiqueta si hace falta recuperar los commits intermedios. Las instrucciones explícitas del encargo sobre rama, publicación o integración tienen prioridad.

Python se lanza con `scripts/uv.ps1` en PowerShell o `scripts/uv.sh` en Unix, y con `--locked`.

En el momento de realizar decisiones operativas, consulte al user si buscar fuentes que ratifiquen dichas decisiones.

Cada encargo lleva solo los archivos y hechos necesarios, un resultado concreto y una respuesta breve con referencias. No delegues un paso solo por ser auxiliar de la tarea pedida.

En las ejecuciones con subagentes, la búsqueda web que los subagentes principales indican con el plugin de Exa toma como agente web a Codex `gpt-6-luna` con razonamiento medium.

En el caso de que haya que analizar la geometría de la culata y el cigüeñal, activa el MCP de Fusion para realizar esa tarea.

No desarrolles la memoria como parte de otra tarea. No crees ni edites `.tex` de `TFG_Memoria/` salvo que el usuario lo pida en esa petición, o que el `.md` que se está ejecutando lo encargue de forma expresa. Una decisión, un cálculo o un dato nuevo no autorizan por sí solos a redactar el capítulo. 






