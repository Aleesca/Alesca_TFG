# Plan de implementación: flujo ligero para las figuras de la memoria

**Estado:** plan de implementación guardado; pendiente de una orden explícita para implementarlo.

## Objetivo

Reducir el contexto y el mantenimiento que exige añadir figuras a la memoria. Una tarea sobre una figura futura debe poder resolverse consultando únicamente su bloque, el texto relacionado y las fuentes necesarias; no debe exigir leer fichas de otras figuras ni generar documentación narrativa permanente por cada una.

## Alcance y límites

- El cambio rige para las figuras que se añadan después de implementar este plan.
- No migrar, borrar ni reescribir diagramas, fichas, registros ni planes de figuras ya existentes. Se conservan como antecedentes consultables cuando sean pertinentes.
- No alterar el contenido académico, la selección visual, las fuentes, las licencias, los pies ni la composición de las figuras existentes.
- No cambiar las reglas globales de planificación, seguimiento, procedencia ni conservación de planes aprobados.
- La solución es documental; no introduce código de producto ni crea una especificación funcional.

## Diseño acordado

### Preparación por lote

- Acordar en el chat el alcance y la aceptación del lote antes de producir las figuras. El chat conserva el plan autorizado; no se crea un plan aprobado cuyo contenido después se pretenda borrar.
- Durante la preparación, usar como máximo un borrador auxiliar por capítulo/lote en `TFG_Memoria/docs/figuras_pendientes.md`. No es fuente de verdad ni plan autorizado. Al cerrar el lote, borrarlo; trasladar solo los pendientes reales a su registro propietario.
- El borrador contiene por figura lo indispensable para ejecutar: etiqueta prevista, ubicación, pregunta o mensaje, contenido, procedencia prevista y criterio de aceptación. Las convenciones comunes se enlazan, no se copian.
- Ignorar esa ruta exacta en `TFG_Memoria/.gitignore` para que el borrador transitorio no se añada al repositorio por accidente.

### Integración y registro mínimo

- Integrar los diagramas TikZ nuevos directamente en el entorno `figure` de la sección `.tex` correspondiente, con comentarios breves de inicio y fin que incluyan la etiqueta para localizar el bloque.
- Usar la etiqueta semántica `fig:...` como identificador estable. Mantener la numeración visual mediante LaTeX y sus referencias cruzadas. No exigir un identificador editorial `FIG-xxx` adicional para nuevas figuras.
- Mantener estilos compartidos en el preámbulo. No crear un `.tex`, `.md` o PDF auxiliar por figura.
- Conservar las imágenes requeridas por la compilación. Las gráficas derivadas de datos mantienen datos y fuente reproducible comunes al lote o conjunto relacionado, no una ficha individual.
- Registrar la atribución en el pie y las fuentes bibliográficas en `refs.bib`. Añadir un comentario local solo si hacen falta datos singulares para reproducir o interpretar el recurso, por ejemplo URL y licencia de una imagen, transformación aplicada o enlace a los datos/código propietarios.
- No duplicar llamadas, pies, versiones anteriores, paginación, explicaciones del diagrama ni verificaciones rutinarias en un inventario paralelo.

### Consulta, verificación y cierre

- Para redactar, leer el pasaje y sus vecinos relevantes sin cargar el bloque TikZ completo. Para editar un diagrama, localizar la etiqueta y leer su bloque y el texto que explica.
- Ampliar la consulta a fuentes, datos o registros previos cuando el contenido lo requiera; registrar solo la procedencia o limitación que sea necesaria para mantener el recurso.
- Tras integrar el lote, compilar con el procedimiento canónico de la memoria e inspeccionar cada figura en el PDF: contenido, legibilidad, ubicación, llamada, pie, atribución, etiqueta y referencias.
- Cerrar con una entrada breve por lote en un registro de ejecución estable del capítulo: mensaje de autorización, etiquetas incluidas, resultado, verificaciones y excepciones. No mantener una crónica por figura.

## Documentos que se actualizarán

- Añadir la regla propietaria en `TFG_Memoria/docs/criterios_redaccion_y_decisiones.md`.
- Ajustar `TFG_Memoria/AGENTS.md` para dirigir a esa regla y distinguir el trabajo futuro de la consulta de antecedentes existentes.
- Sincronizar las instrucciones activas de `TFG_Memoria/README.md`, `TFG_Memoria/docs/metodologia_redaccion.md`, `TFG_Memoria/Figuras/diagramas/README.md`, `TFG_Memoria/Figuras/diagramas/PLANTILLA.md` y `.agents/skills/redactar-latex-academico/SKILL.md`. Los documentos derivados enlazan el criterio propietario en vez de repetirlo.
- Buscar otras instrucciones activas que todavía exijan una ficha o una fuente TikZ por figura y actualizarlas dentro de este alcance.
- No editar `TFG_Memoria/docs/plan_figuras_diagramas.md` ni otros registros que documenten decisiones o ejecuciones históricas ya cerradas. Las reglas locales vigentes definirán el flujo para nuevas figuras sin reescribir el historial.
- Crear el seguimiento de implementación en `plans/ejecucion/flujo-ligero-figuras-memoria.md` solo cuando llegue la orden de implementar; registrar entonces el SHA-256 de este plan.

## Aceptación y verificación

- Las instrucciones activas no requieren ficha `.md` ni archivo `.tex` separado para una figura nueva.
- Una figura futura puede localizarse y editarse por etiqueta sin consultar material de otras figuras.
- El flujo conserva procedencia, licencias, atribuciones y reproducción cuando sean necesarias, y guarda cada dato una sola vez en su lugar propietario.
- El borrador auxiliar queda fuera de Git y se elimina al cerrar el lote; solo permanecen los pendientes reales en sus registros propietarios.
- La búsqueda final de reglas heredadas confirma que las referencias a fichas y diagramas separados se presentan solo como antecedentes de figuras existentes.
- El diff contiene únicamente los cambios documentales previstos, el seguimiento de ejecución y la exclusión exacta del borrador temporal. No se compilan ni modifican las figuras actuales durante esta implementación documental.

## Supuestos

- «Solo flujo futuro» significa conservar intacto todo el conjunto actual, aunque las reglas nuevas sean distintas para futuras incorporaciones.
- El acuerdo detallado del lote se conserva en el chat; el Markdown auxiliar es desechable y nunca sustituye un plan aprobado.
- Las obligaciones globales de conservar planes aprobados y mantener registros de ejecución siguen vigentes.
