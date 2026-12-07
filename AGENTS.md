# Trabajo en el repositorio

El user o usuario es el que está realizando el TFG, el alumno, el que dictamina lo que se quiere hacer.

Las comprobaciones de este proyecto se realizan mediante documentación, cálculos y herramientas digitales. La validación física en el laboratorio o en la planta de motorización corresponde a una fase ajena al alcance del trabajo. 

Haz el cambio mínimo necesario para resolver la petición, con las comprobaciones que correspondan, y evita ampliar el trabajo. Si encuentras una limitación cuya resolución requiera una cantidad considerable de trabajo adicional, no la abordes en ese turno: completa lo que puedas y explica la limitación y sus consecuencias al finalizar.

Cuando un escenario queda superado y su registro es consultable, suele bastar con retirarlo de la documentación activa en el mismo cambio. Una referencia breve puede ayudar a comprender decisiones, interpretar resultados o continuar el trabajo. Si al retirar contenido duplicado o desactualizado se encuentra información que sigue siendo necesaria, conviene integrarla en el documento dueño.

En código se prefiere la solución más sencilla que cubra los usos actuales, con una sola implementación cuando se aplica la misma regla. Si un caso límite poco probable añade complejidad, ayuda dejar claro qué requisito cubre o qué fallo concreto evita. Las pruebas unitarias aportan valor cuando verifican un comportamiento relevante o detectan una regresión concreta. Si una prueba repite una comprobación equivalente o fija un detalle de implementación sin valor propio, retírala al revisar ese código.

En los scripts de cálculo, reutiliza las entrada que ya existen y define cada supuesto nuevo una sola vez. Si el script muestra una cifra, tómala de una entrada o del resultado correspondiente. Cuando añadas una prueba de cálculo, evite test espejo que repitan la fórmula.

No inventes datos, fuentes ni resultados. Lo que se presenta es la memoria en `TFG_Memoria/`. El texto guardado que no sea la memoria tiene que seguir siendo cierto.

Un plan, si hace falta, va en `plans/` y se retira cuando el trabajo ya está en el archivo. No dejes bitácoras de ejecución.

Durante el trabajo, crea commits sin pedir confirmación al completar cada decisión o fase que constituya una unidad coherente y verificable. Sigue siempre la skill `crear-commits-pequenos`  y espera a que terminen las comprobaciones y operaciones que puedan afectar al contenido antes de crear el commit. Incluye solo los cambios correspondientes a esa unidad y respeta los cambios preexistentes o ajenos. No fuerces commits de trabajo incompleto. Haz `push` solo con autorización del usuario. Al finalizar, informa de los commits creados como indica la skill `crear-commits-pequenos`.

Actúa con autonomía y resuelve los problemas por tu cuenta. No delegues trabajo que puedas resolver tú mismo. Pregunta únicamente cuando sea imprescindible para continuar.

## Ramas, worktrees y PR

- Agrupa en una PR los commits de una funcionalidad completa o de una línea de desarrollo del TFG cuyo resultado se pueda revisar e integrar por sí solo. Incorpora los retoques y las optimizaciones a la rama del mismo entregable y a su PR si sigue abierta.
- Cuando el trabajo sea secuencial, conserva el directorio y cambia de rama cuando corresponda. Abre o reutiliza un worktree cuando necesites mantener disponible otro directorio de trabajo en paralelo. Para una rama independiente, parte de `origin/main` actualizado. Si el trabajo depende de commits aún sin integrar, parte de la rama que los contiene. En T3 Code, usa `t3_worktree_handoff` si necesitas trasladar el hilo a un worktree nuevo y pasa el encargo en `continuationPrompt`. Si la herramienta no está disponible, usa `git worktree add` y trabaja desde el nuevo directorio.
- La autorización del usuario para publicar se da por entregable y puede darse al iniciar el trabajo. Cubre abrir su PR cuando el resultado esté completo y verificado y actualizarla mientras siga abierta. Hasta tener esa autorización, conserva los commits en local. Antes de publicar, revisa el diff con la base y publica solo la rama del entregable. En T3 Code, usa `pull_request_create` para abrir la PR. Usa un título y un cuerpo aptos para el squash según la skill de commits, con las comprobaciones y los límites. Devuelve el enlace al usuario, que decide cuándo integrar.
- Conserva una rama o etiqueta si hace falta recuperar commits intermedios. Las instrucciones explícitas del encargo sobre rama, publicación o integración tienen prioridad.

Python se lanza con `scripts/uv.ps1` en PowerShell o `scripts/uv.sh` en Unix, y con `--locked`.

En el momento de realizar decisiones operativas, consulte al user si buscar fuentes que ratifiquen dichas decisiones.

Cada encargo lleva solo los archivos y hechos necesarios, un resultado concreto y una respuesta breve con referencias. No delegues un paso solo por ser auxiliar de la tarea pedida.

En las ejecuciones con subagentes, la búsqueda web que los subagentes principales indican con el plugin de Exa toma como agente web a Codex `gpt-6-luna` con razonamiento medium.

No desarrolles la memoria como parte de otra tarea. No crees ni edites `.tex` de `TFG_Memoria/` salvo que el usuario lo pida en esa petición, o que el `.md` que se está ejecutando lo encargue de forma expresa. Una decisión, un cálculo o un dato nuevo no autorizan por sí solos a redactar el capítulo. 






