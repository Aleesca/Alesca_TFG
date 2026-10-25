---
name: spec-driven-development
description: Úsala cuando el usuario pida crear o revisar una especificación técnica del repositorio. No para búsquedas, actualizaciones de datos, cálculos o redacción ordinaria.
---

Mantén el contrato técnico solicitado en `specs/`. El catálogo es `specs/ESPECIFICACION.md`. Conserva el comportamiento observable y los criterios de aceptación que necesiten ese contrato; un ajuste entra en la especificación dueña. Una tarea del TFG no necesita una especificación por defecto.

Si falta intención o alcance necesario para ese contrato, acláralo en el chat. Ejecuta desde el estado real del repositorio y dentro de lo acordado.

Una búsqueda o una cifra citada no abre una especificación ni exige una prueba nueva. Su procedencia y sus límites siguen las reglas de `AGENTS.md`.

Prueba las fórmulas, los criterios de aceptación y la propagación de cambios relevantes. Para una cita, comprueba el documento y la interpretación del pasaje. No conviertas una cifra esperada en la única prueba de que el cálculo es correcto.

Al cerrar el cambio técnico, comprueba su aceptación y los derivados afectados. Una edición de estilo no reabre el cálculo.

Antes de cerrar un cambio que afecte a la memoria, comprueba que sus cifras, unidades, estados y conclusiones correspondan a los resultados que presenta y conserven sus límites. Actualiza los pasajes afectados y corrige cualquier incoherencia: que las pruebas pasen no sustituye esa revisión.

No repitas la misma explicación en varios documentos ni deduzcas una elección que `seleccion.json` no declare.

Un plan intermedio se tira o se condensa cuando ya no informa el trabajo vivo.
