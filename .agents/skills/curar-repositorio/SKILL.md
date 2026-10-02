---
name: curar-repositorio
description: Diagnose and improve the information architecture of this repository. Use when asked to review or reorganize duplicated, fragmented, obsolete or difficult-to-find documentation.
---

# Curar la organización del repositorio

Revisa la arquitectura de información conservando el significado, la autoridad
documental y la trazabilidad vigentes.

## Diagnóstico

Examina solo el ámbito necesario e identifica problemas relevantes, como:

- información o secciones duplicadas;
- documentos demasiado extensos o excesivamente fragmentados;
- contenido obsoleto o cuya vigencia no puede determinarse;
- redacción que oculta el propósito o el estado de una decisión;
- nombres, ubicación o referencias que dificultan encontrar y relacionar la
  información.

Contrasta las instrucciones aplicables y los documentos propietarios afectados;
consulta el catálogo de specs si el ámbito incluye capacidades funcionales.
Busca primero las secciones pertinentes y amplía la lectura según sus
dependencias. La ausencia de una spec no convierte por sí sola una capacidad
existente en una capacidad nueva.

## Propuesta y ejecución

Explica qué problema merece intervención, qué relación documental afecta y qué
acción propones: mantener, reescribir, fusionar, dividir, mover, renombrar,
marcar como obsoleto o retirar.

Si el usuario pide un diagnóstico, presenta la propuesta sin modificar archivos.
Si pide realizar la reorganización, el propio encargo autoriza su ejecución y
cierra el plan presentado, sin una segunda aprobación. Aplica la
[invariante de separación](../../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación):
el plan, en archivo o chat, permanece íntegramente en lectura. Registra la orden,
el SHA-256 inicial del archivo o el mensaje autorizado y el seguimiento en
`plans/ejecucion/<nombre-del-plan>.md`.

Ante una contradicción entre fuentes de igual autoridad o un hallazgo que exija
cambiar alcance, estrategia, secuencia, dependencias, entregables o aceptación,
registra la descripción y el impacto, conserva el trabajo y detén toda la
implementación. No ajustes el plan, la spec ni otros requisitos. Solo una
instrucción explícita del usuario reabre la planificación; su revisión
incremental requiere después una nueva orden para implementar.

Al ejecutar:

- conserva la información que siga siendo válida;
- actualiza enlaces y referencias cuando cambien rutas o títulos;
- ajusta incrementalmente los documentos propietarios previstos por el acuerdo
  que no sean planes cerrados, en vez de sustituirlos para evitar mantenerlos;
- revisa el diff completo y conserva los pendientes y decisiones vigentes en
  sus registros propietarios que no sean planes cerrados, sin crear un resumen
  global paralelo;
- registra avances, incidencias y cierre fuera del plan, enlaza las evidencias
  propietarias y compara el SHA-256 del archivo con el inicial al cerrar.

## Cierre cuando se invoca también `conventional-commits`

Tras revisar la coherencia documental y el estado de Git, decide si los cambios
realizados merecen commit y explica brevemente por qué. Si procede, entrega los
comandos exactos para añadir solo las rutas pertinentes y crear el commit con
un asunto y un cuerpo explicativo en inglés conforme a `conventional-commits`.
La descripción debe quedar dentro del mensaje de commit, por ejemplo con
`git commit -m "<asunto>" -m "<descripción>"`; no basta con ponerla fuera de los
comandos. Separa unidades independientes cuando resulte más claro. Presentar
comandos no autoriza a ejecutarlos.
