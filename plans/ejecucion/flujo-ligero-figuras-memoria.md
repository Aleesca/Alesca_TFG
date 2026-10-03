# Ejecución: flujo ligero para las figuras de la memoria

## Ejecución autorizada el 2026-10-03

- **Plan cerrado:** [flujo-ligero-figuras-memoria.md](../flujo-ligero-figuras-memoria.md).
- **Orden autorizada:** mensaje del usuario en este chat: «implemente
  [flujo-ligero-figuras-memoria.md](../flujo-ligero-figuras-memoria.md)».
- **SHA-256 inicial del plan:**
  `0375b7350f726893cb8381b6208ba4c64a329d1a0d0b738d12285c90e0afd611`.
- **Estado:** completada conforme al plan.

### Estado inicial e incidencias

Git contiene cambios previos en la skill académica, su guía, las instrucciones
locales, los criterios editoriales, el capítulo 2 y `FIG-008.tex`, además de
archivos sin seguimiento de la revisión V3 y del plan autorizado. Se conserva
ese trabajo; las ediciones de esta ejecución se comparan con el contenido
presente al comenzar, no solo con `HEAD`.

El alcance es documental. No se modifica ni compila ninguna figura actual,
no se migran fichas y no se editan los planes ni los registros históricos de
figuras. No hay incidencias que exijan reabrir la planificación.

### Cambios y verificaciones

La regla vigente queda en el
[criterio propietario](../../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras).
Las instrucciones locales, el README de la memoria, la metodología, el README
de diagramas, la plantilla histórica y la skill académica remiten a ella.
`TFG_Memoria/.gitignore` excluye únicamente la ruta del borrador auxiliar
acordada. No se creó un borrador ni una ficha nueva.

- Búsqueda de reglas heredadas en las instrucciones activas: las referencias
  a fichas e identificadores `FIG-xxx` se limitan al formato histórico o
  explicitan que no se requieren para nuevas figuras. Las menciones en
  registros históricos se conservan.
- Enlaces relativos y anclas añadidos: 11 comprobados, todos válidos.
- `git check-ignore --no-index`: confirma la exclusión exacta del borrador;
  tres rutas vecinas comprobadas no quedan excluidas.
- Revisión del diff contra el estado inicial: únicamente los siete documentos
  previstos, `.gitignore` y este seguimiento; el trabajo previo se conserva.
  Comparación de huellas: manuscrito, fuentes, imágenes, fichas, registros
  históricos y planes sin cambios de esta ejecución.
- `git diff --check` sobre los archivos editados: correcto. La comprobación
  global detecta dos espacios finales preexistentes en
  `.agents/skills/redactar-latex-academico/references/guia-redaccion.md:21` y
  `TFG_Memoria/sections/02_estado_arte.tex:33`; se conservan por ser ajenos al
  alcance documental autorizado.
- Compilación e inspección del PDF: no realizadas, conforme a la aceptación
  del plan para esta implementación documental.
- **SHA-256 final del plan:**
  `0375b7350f726893cb8381b6208ba4c64a329d1a0d0b738d12285c90e0afd611`.
  Coincide con el inicial; el plan cerrado permanece íntegro.

No quedan tareas pendientes dentro de esta ejecución ni excepciones al plan.
