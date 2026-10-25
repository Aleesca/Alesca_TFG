---
name: spec-driven-development
description: Úsala cuando el usuario pida definir o cambiar qué debe hacer una parte del TFG.
---

Elige el siguiente artefacto. Si falta intención o alcance, acláralo en el chat antes de escribir. Si la petición cambia comportamiento técnico, actualiza la spec dueña en `specs/`. Crea una spec nueva solo para una capacidad técnica nueva; un ajuste entra en la spec que ya existe.

Definir es dejar en esa spec el comportamiento observable y los criterios de aceptación, corta y vigente, ligada a lo que hay en el repo. El catálogo es `specs/ESPECIFICACION.md`; la nota es `SPEC-NNN-*.md`. Ejecutar parte del estado real del repositorio y se ciñe a lo acordado.

Una búsqueda o una cifra citada no abre una spec. Antes de calcular quedan la unidad, la fecha, la ruta en `fuentes/`, la página y qué no acredita. Si falta uno, el pasaje no entra al repositorio.

La comprobación alarga la prueba que ya existe y se escribe para fallar con el dato anterior. Una regla de aceptación que cambia se edita en la spec dueña. La lectura de trazas grandes sigue en `AGENTS.md`.

Se cierra cuando la frase de `TFG_Memoria/` y la prueba coinciden. La elección sigue abierta mientras `seleccion.json` no la cierre.

Al cerrar, contrasta la spec, la implementación con sus pruebas y los resultados o pasajes de memoria que dependan de esa decisión. No repitas la misma explicación en varios documentos.

Un plan intermedio se tira o se condensa cuando ya no informa el trabajo vivo.
