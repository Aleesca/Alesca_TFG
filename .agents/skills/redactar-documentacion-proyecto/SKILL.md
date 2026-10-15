---
name: redactar-documentacion-proyecto
description: >-
  Redactar y revisar documentación operativa del repositorio, incluidos gobierno,
  especificaciones, planes, instrucciones y seguimiento, con independencia de
  su carpeta o formato, también en TFG_Memoria o LaTeX. Excluir el texto
  académico de la memoria, sus artefactos y el apoyo ligado a fuentes, citas y
  criterios editoriales.
---

# Redactar documentación del proyecto

Adapta cada texto a su propósito, destinatario y función dentro del repositorio.

## Dominio y límites

Identifica el dominio por la función del entregable antes de aplicar esta skill,
conforme al [enrutamiento raíz](../../../AGENTS.md#enrutamiento-por-dominio).
Úsala para gobierno, especificaciones, planes de trabajo, instrucciones de
agentes, seguimiento y documentación operativa, aunque el documento esté en
`TFG_Memoria/` o use LaTeX.

No uses esta skill para redactar o revisar el texto académico de la memoria,
sus figuras, tablas, ecuaciones o bibliografía, ni los registros de apoyo
directamente asociados a fuentes, citas y criterios editoriales de la memoria.
Esas actuaciones corresponden a `redactar-latex-academico`.

Puedes consultar documentos académicos como fuentes sin adoptar la skill
académica para una tarea operativa. Divide las solicitudes mixtas en actuaciones
por dominio y reenruta cualquier asignación incompatible antes de ejecutarla.
Para documentos en `TFG_Memoria/`, consulta sus instrucciones locales sin
derivar a la skill académica por la ubicación del archivo.

## Criterios de redacción

- Escribe en español claro, preciso y natural, salvo que el documento establezca
  otro idioma.
- Ajusta el registro, la extensión y el nivel técnico a la función real del
  documento.
- Usa terminología técnica cuando aporte precisión y explícala cuando sea
  necesaria para comprender el contenido.
- Mantén una estructura proporcional al propósito; no impongas el mismo esquema
  a planes, especificaciones, instrucciones y documentos de consulta.
- Conserva la terminología y la voz ya establecidas en el contexto afectado.
- Prefiere verbos que nombren la acción frente a cadenas de sustantivos como
  «realizar la elaboración del registro». Identifica al responsable cuando
  resulte necesario para entender o ejecutar la instrucción.
- Revisa valoraciones genéricas, transiciones intercambiables, contrastes
  retóricos y etiquetas que repiten el contenido. Sustituye o retira una fórmula
  si no explica una decisión, una acción o una relación útil en ese contexto;
  no conviertas su detección en una lista de palabras prohibidas.
- Distingue con claridad hechos verificados, decisiones vigentes, propuestas,
  supuestos y cuestiones pendientes cuando esa diferencia sea relevante.
- Enlaza el documento propietario en vez de desarrollar la misma información en
  varios lugares.
- No inventes datos, fuentes, aprobaciones, resultados ni decisiones.

Antes de entregar, relee el bloque para comprobar su propósito y progresión,
además de revisar cada frase. Compara la versión revisada con el original:
conserva obligaciones, prohibiciones, permisos, responsables, estados, condiciones
y referencias. Una simplificación no puede convertir una propuesta en decisión
vigente ni debilitar un requisito. Mantén los términos técnicos precisos y evita
que la compresión obligue al lector a reconstruir instrucciones incompletas.

Antes de editar, identifica el documento propietario de la información y
consulta las directrices de [AGENTS.md](../../../AGENTS.md).
El acuerdo del trabajo se gestiona directamente en el chat, recurriendo a un
único archivo transitorio `TASK.md` en la raíz si la extensión de la tarea lo
aconseja.

Durante la ejecución, la redacción se ciñe estrictamente al alcance y a los
documentos acordados. Las dudas de alcance o cambios relevantes se comunican
en el chat para acordar su ajuste.

Al concluir, revisa la coherencia de los documentos editados y sus referencias.
El archivo temporal `TASK.md` se retira al entregar la tarea, manteniendo Git
como el único registro histórico de cambios.
