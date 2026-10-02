# Gobierno del repositorio

## Propósito y ámbito

Este documento establece las reglas operativas para trabajar en todo el
repositorio. Su objetivo es que cualquier persona o agente pueda continuar el
trabajo existente, localizar la intención funcional vigente y mantener
coherentes la implementación, las pruebas y la documentación.

Antes de actuar, se deben consultar las instrucciones aplicables y los
documentos propietarios del ámbito afectado. Para cambios de capacidades
funcionales, el punto de entrada es [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md).

## Jerarquía documental

Las instrucciones se aplican en este orden de prevalencia, sin usar la fecha de
los archivos para resolver conflictos:

1. Instrucciones externas de mayor autoridad aplicables a la tarea.
2. El `AGENTS.md` aplicable más cercano al archivo o directorio afectado.
3. Este `AGENTS.md` raíz.
4. La especificación funcional vigente propietaria de la capacidad afectada.
5. La documentación general del repositorio.

Un futuro `AGENTS.md` anidado puede concretar reglas para su ámbito. Puede
prevalecer sobre una regla raíz por ser más específico, pero no puede debilitar
ni contradecir una regla declarada aquí como **invariante global**. Si dos
instrucciones del mismo nivel resultan incompatibles, se debe detener el cambio,
hacer explícita la contradicción y solicitar una decisión; no se elegirá por la
antigüedad o novedad del archivo.

Las especificaciones expresan la intención y los requisitos funcionales. El
código, las pruebas y los artefactos describen lo que está implementado y
comprobado. Los planes propietarios conservan el trabajo pendiente y las
decisiones sobre su ejecución. Una divergencia entre intención e implementación
debe hacerse explícita; no autoriza a alterar silenciosamente una especificación
ni a presentar la implementación actual como intención funcional.

## Invariante global: continuidad e incremento

> **ANTE CUALQUIER MODIFICACIÓN, ESTÁ PROHIBIDO REINICIAR LA TAREA, RECREAR LA
> ESPECIFICACIÓN COMPLETA O SUSTITUIRLA POR OTRA PARA EVITAR ACTUALIZARLA. SE
> DEBE PARTIR DEL ESTADO REAL DEL REPOSITORIO Y AJUSTAR INCREMENTALMENTE LA SPEC
> PROPIETARIA EXISTENTE, CONSERVANDO SU TRAZABILIDAD.**

Esta regla es una invariante global y también obliga a los futuros
`AGENTS.md` anidados. Solo se crea una spec cuando aparece una capacidad
funcional genuinamente nueva y ninguna spec vigente es propietaria de ella. Una
corrección, ampliación o cambio de una capacidad ya descrita no constituye una
capacidad nueva.

## Flujo de trabajo obligatorio

1. Inspeccionar el estado de Git y los cambios existentes para no sobrescribir
   trabajo en curso.
2. Delimitar el ámbito de la tarea y consultar sus documentos propietarios y
   artefactos afectados. Buscar primero las secciones pertinentes y ampliar la
   lectura cuando existan dependencias, dudas o contradicciones. No releer
   documentos ya consultados en la misma tarea si no han cambiado.
3. Si se afecta una capacidad funcional, consultar
   [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md), localizar su única spec
   propietaria y leerla completa antes de modificarla. Las tareas editoriales o
   de gobierno documental se rigen por sus documentos propietarios.
4. Continuar desde el estado actual y efectuar el cambio mínimo coherente con
   las reglas y la intención vigentes.
5. Verificar el comportamiento con las pruebas o comprobaciones pertinentes.
6. Actualizar de forma conjunta, cuando corresponda:
   - la spec propietaria y su registro de cambios, si cambia la intención funcional;
   - las pruebas y la documentación afectadas;
   - el catálogo de specs, si cambia su metainformación;
   - el plan o registro propietario, si cambian sus pendientes, bloqueos o decisiones.
7. Revisar el diff completo y dejar explícita cualquier contradicción o trabajo
   pendiente que no pueda resolverse dentro del alcance autorizado.

Cuando una capacidad funcional no tenga spec propietaria, se debe decidir primero
si el trabajo introduce una capacidad nueva. Solo en ese caso se asignará el siguiente
identificador disponible conforme a la portada de especificaciones. Si la
capacidad ya existe pero aún no está documentada, se debe registrar la
inconsistencia y solicitar una decisión antes de crear archivos; no se asumirá
que la ausencia documental convierte la capacidad en nueva.

## Consulta y mantenimiento del contexto

Cada información se mantiene en su documento propietario y se enlaza desde los
demás. El historial de ediciones se conserva en Git. No se mantiene una
fotografía global paralela ni se reconstruye todo el historial para cada tarea;
se consultan los antecedentes relevantes cuando sean necesarios.

Las decisiones, supuestos, fuentes, criterios de aceptación y evidencia de
resultados conservan sus registros especializados. Un ajuste puramente
tipográfico o de estilo no exige entradas de seguimiento ni sincronizaciones
adicionales si no altera esa información.

## Organización y trazabilidad del trabajo

La secuencia organizativa está en
[`plans/organizacion-tfg-planta-motorizacion.md`](plans/organizacion-tfg-planta-motorizacion.md).
Los hitos se cierran por evidencia de aceptación, no por fechas ni por completar
una disciplina aislada.

- Los documentos conservados en `references/propuestas-pendientes/` son
  contexto provisional. Sus declaraciones de vigencia o autoridad no prevalecen
  sobre este repositorio. Cada decisión se registra y resuelve por separado en
  el plan propietario, bajo el criterio del usuario. Una revisión académica
  posterior puede aportar información, pero no constituye una puerta de avance.
- Las propuestas y su resolución se mantienen en `plans/`; `docs/` recoge
  únicamente decisiones metodológicas confirmadas por el usuario, con su
  evidencia. Los registros editoriales de `TFG_Memoria/docs/` conservan su
  función y sus reglas locales.
- La preparación arquitectónica y la confirmación de propuestas no inician el
  desarrollo del TFG. Este solo comienza por orden explícita del usuario.
  Antes del primer desarrollo se delimitará la capacidad del recorrido
  reproducible desde un caso versionado hasta sus KPI, si el usuario confirma
  ese comienzo, siguiendo el catálogo; hasta entonces no se crea `SPEC-001`.
- El contrato CSV/JSON sigue siendo candidato. Si el usuario confirma el
  trazador como primera capacidad, se delimitará entonces el contrato mínimo
  necesario para identificar datos, unidades, procedencia y ejecuciones.
- Un dato sin fuente se registra como supuesto o necesidad pendiente. No se
  presupone la disponibilidad de informes JATO ni de información por solicitar.
- La lógica necesaria para reproducir resultados reside en código comprobable;
  los cuadernos se reservan para exploración.
- Cada resultado debe enlazar con sus datos, configuración y ejecución. Cada
  hito debe entregar un recorrido revisable conforme a su aceptación.
- Un cambio de alcance o metodología requiere actualizar primero los documentos
  propietarios y después sus artefactos dependientes.
- La evaluación distingue cumplimiento, incumplimiento e inconclusión. La
  ausencia de una alternativa satisfactoria es una conclusión válida y no obliga
  a seleccionar la menos deficiente.
