---
name: redactar-documentacion-proyecto
description: Redact or revise repository Markdown documentation, plans, status reports and specifications. Use outside the academic LaTeX manuscript, which has its own specialized skill.
---

# Redactar documentación del proyecto

Adapta cada texto a su propósito, destinatario y función dentro del repositorio.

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
- Distingue con claridad hechos verificados, decisiones vigentes, propuestas,
  supuestos y cuestiones pendientes cuando esa diferencia sea relevante.
- Enlaza el documento propietario en vez de desarrollar la misma información en
  varios lugares.
- No inventes datos, fuentes, aprobaciones, resultados ni decisiones.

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

Para redactar o revisar contenido dentro de `TFG_Memoria/`, aplica la skill
`redactar-latex-academico` y las instrucciones locales de esa carpeta.
