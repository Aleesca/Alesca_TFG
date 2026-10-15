# Metodología incremental de redacción

## Objetivo

La memoria se desarrollará por unidades revisables, manteniendo una línea
argumental única y la trazabilidad con el proyecto. El orden de escritura puede
diferir del orden de lectura, pero `main.tex` siempre representa el PDF final.

## Fases de planificación e implementación

Esta metodología aplica la separación de planificación e implementación del
[`AGENTS.md`](../../AGENTS.md) raíz.
La planificación resuelve propósito, alcance, estructura, fuentes, recursos
visuales y criterios de revisión. La orden del usuario de implementar cierra
el acuerdo y permite empezar sin una segunda confirmación. El acuerdo puede
ser un mensaje en el chat o un plan intermedio; no se exige crear un
documento para cada retoque.

No se amplían registros de ejecución. El texto guardado tiene que seguir
siendo cierto. Si un hallazgo exige cambiar alcance, estrategia, secuencia,
dependencias, entregables o aceptación, se comunica, se conserva el trabajo y
se detiene la implementación. Solo una instrucción explícita del usuario
cambia ese acuerdo.

## Unidad normal de trabajo

La unidad normal es una subsección. Durante la planificación se concretarán los
siguientes puntos en la ficha o acuerdo existente, sin exigir un archivo nuevo
para cada retoque:

1. propósito narrativo y relación con los objetivos;
2. preguntas concretas que debe responder;
3. decisiones y voz del autor que deben reflejarse;
4. código, datos, pruebas o resultados que sirven de evidencia;
5. afirmaciones externas que requieren bibliografía;
6. ecuaciones, tablas, figuras o pseudocódigo previstos;
7. conexión con las subsecciones anterior y posterior.

## Ciclo de una subsección

Los pasos 1–4 preparan la redacción durante la planificación; los pasos 5–7 se
ejecutan tras su autorización. Consultar fuentes o ajustar la expresión durante
la ejecución es una elección local solo si mantiene el acuerdo cerrado.

1. **Recoger criterio autoral.** Identificar decisiones, motivos, alternativas y
   límites expresados por el usuario; las observaciones externas se incorporan
   cuando este las adopte. Elegir la persona según la función del apartado
   conforme al [criterio de voz gramatical](criterios_redaccion_y_decisiones.md#voz-gramatical-y-persona-de-la-memoria).
2. **Contrastar el repositorio.** Revisar specs, implementación, pruebas, datos y
   resultados aplicables.
3. **Cubrir fuentes.** Consultar el plan de fuentes y registrar las afirmaciones
   que todavía carezcan de respaldo.
4. **Diseñar el apoyo visual.** Para nuevas figuras, acordar el lote en chat
   conforme al [flujo ligero propietario](criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras).
   Ese criterio regula integración, procedencia, consulta y cierre; los
   registros de figuras anteriores se consultan solo cuando sean pertinentes.
5. **Redactar.** Desarrollar las ideas en párrafos conectados, distinguiendo
   antecedentes, decisiones propias, método, evidencia e interpretación.
   Integrar las condiciones y limitaciones donde explican el alcance de cada
   afirmación, conforme al [criterio de continuidad y claridad](criterios_redaccion_y_decisiones.md#continuidad-y-claridad-de-la-exposición).
   Aplicar la [matriz de tono de la skill](../../.agents/skills/redactar-latex-academico/SKILL.md#1-matriz-de-tono-y-registro)
   y consultar los [patrones y ejemplos de la guía](../../.agents/skills/redactar-latex-academico/references/guia-redaccion.md#patrones-de-redaccion-del-corpus)
   para desarrollar las relaciones técnicas y las transiciones.
6. **Cerrar localmente.** Revisar terminología, unidades, citas, referencias,
   transiciones y coherencia con los apartados vecinos.
   Aplicar la [revisión editorial contextual de la guía](../../.agents/skills/redactar-latex-academico/references/guia-redaccion.md#revisión-editorial-contextual)
   al pasaje y al bloque: comprobar su función y progresión, reformular las
   fórmulas que no aportan información y contrastar la versión revisada con el
   original para conservar contenido, alcance y citas.
7. **Compilar e inspeccionar.** Resolver errores y revisar visualmente el PDF.

La actualización de fuentes, citas o referencias prevista por el acuerdo se
realiza en sus registros propietarios. Para nuevas figuras se aplica el flujo
ligero.

## Cierre de sección y bloque

Al cerrar una sección se releerá completa para eliminar repeticiones y
contradicciones, comprobar que cada subsección cumple una función distinta y
resolver o registrar referencias cruzadas. Al cerrar un bloque se comprobará
además su relación con los objetivos y con los bloques anterior y posterior.

Esta lectura incluirá una revisión de continuidad y claridad: comprobar qué
idea desarrolla cada párrafo, cómo enlaza con el siguiente y si los términos
y las cautelas ayudan a entender la explicación. Cuando aparezcan fragmentos
aislados o precisiones repetidas, unirlos, reordenarlos o condensarlos sin perder
hechos, condiciones de aplicación ni respaldo. Revisar también las llamadas,
la tabla, los pies y las notas de figuras para que cada elemento cumpla su
función sin duplicar innecesariamente la prosa.

En esa lectura se revisarán también el tono, la persona y el ritmo conforme
a los [destinos propietarios de las directrices](criterios_redaccion_y_decisiones.md#destinos-de-las-directrices-integradas).

## Referencias cruzadas

Si el destino todavía no tiene etiqueta estable, la relación se registrará en
`referencias_cruzadas_pendientes.md`. No se usarán referencias textuales frágiles
como «más adelante» cuando pueda existir una etiqueta LaTeX.

## Orden inicial recomendado

1. fijar problema, objetivos, alcance e índice;
2. caracterizar el sistema productivo y las fuentes de datos;
3. documentar el modelo y sus comprobaciones;
4. congelar el diseño experimental y las métricas;
5. completar el estado del arte según las necesidades reales de fundamento;
6. redactar resultados, discusión y conclusiones tras estabilizar la evidencia.
