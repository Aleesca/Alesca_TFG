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

Antes de editar, identifica qué documento es propietario de la información y
consulta las instrucciones aplicables. Aplica la
[separación de planificación e implementación](../../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación):
los planes se revisan durante la planificación; la orden de implementar cierra
el plan presentado y permite empezar sin otra confirmación. Puede ser un archivo
o un mensaje del chat y no exige crear un documento para cada retoque.

Durante la ejecución, no cambies ninguna parte del plan cerrado, incluidas
casillas, estados y enlaces. Mantén orden autorizada, estado, incidencias y
verificaciones en `plans/ejecucion/<nombre-del-plan>.md`; registra el SHA-256
inicial y compruébalo al cerrar si es un archivo, o identifica el mensaje
autorizado si el plan está en chat. Enlaza las evidencias desde sus registros
propietarios.

Si un hallazgo exige cambiar alcance, estrategia, secuencia, dependencias,
entregables o aceptación, registra su descripción e impacto, conserva el trabajo
y detén toda la implementación. No adaptes el plan, la spec ni otros requisitos
al resultado. Solo una instrucción explícita del usuario reabre la planificación;
se revisa incrementalmente el mismo documento y se necesita una nueva orden para
implementar.

Después revisa coherencia, enlaces y referencias afectadas. Actualiza los
pendientes y decisiones acordados solo en sus registros propietarios que no
sean planes cerrados. Los retoques de estilo que no alteren decisiones,
requisitos o evidencia quedan en Git, además del seguimiento de ejecución
cuando corresponda.
