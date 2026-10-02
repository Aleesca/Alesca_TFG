# Plan: separar planificación e implementación

## Estado

**Pendiente de implementación.** Este documento registra la propuesta acordada;
prepararlo no autoriza a modificar las instrucciones ni otros artefactos.

## Resumen

Establecer una regla global para que la planificación quede cerrada antes de
implementar. Una vez autorizado, el plan de la tarea permanece íntegramente en
lectura durante la ejecución. Si un hallazgo exige cambiarlo, se detiene toda la
implementación hasta que el usuario reabra la fase deliberativa y autorice una
nueva ejecución.

La separación se representa mediante fases explícitas y puede ocurrir en el
mismo chat. El usuario eligió una protección normativa, sin añadir un mecanismo
técnico de bloqueo.

## Alcance y decisiones acordadas

- La regla se aplica a todo el repositorio y a las skills que dirigen tareas de
  desarrollo, documentación y redacción académica.
- La orden del usuario de implementar cierra y autoriza el plan presentado; no
  hace falta pedir una segunda confirmación.
- Durante la implementación no se modifica el plan cerrado, incluidas sus
  casillas, estados, enlaces, anotaciones y decisiones. Se permiten las
  elecciones locales necesarias para ejecutar lo acordado, siempre que no
  cambien su alcance, estrategia, secuencia, dependencias, entregables o
  criterios de aceptación.
- Si un hallazgo requiere alguno de esos cambios, registrar su descripción e
  impacto, conservar el trabajo ya realizado y detener toda la ejecución. No
  actualizar el plan, la spec ni otros requisitos para acomodar el resultado.
- La reanudación requiere una instrucción explícita del usuario para volver a
  planificar. Se revisará incrementalmente el mismo documento propietario,
  preservando la trazabilidad, y se requerirá una nueva orden para implementar.
- El plan podrá existir como documento del repositorio o como mensaje acordado
  en el chat. No se exige crear un documento de planificación para cada retoque.
- El seguimiento de una implementación irá en
  `plans/ejecucion/<nombre-del-plan>.md`, con referencia al plan y a la orden
  autorizada, estado, incidencias y verificaciones. Las evidencias se enlazarán
  desde sus registros propietarios, sin duplicarlas.
- Para un plan guardado en archivo, la comprobación de cierre comparará su
  SHA-256 con el registrado al iniciar la ejecución. Para un plan acordado en
  chat, el seguimiento identificará el mensaje autorizado.
- Se conservan los planes históricos y el trabajo en curso. La nueva invariante
  global prevalecerá sobre instrucciones anteriores que permitan mutar el plan
  durante la implementación; no se migrarán documentos históricos.

## Cambios previstos

- En `AGENTS.md`, declarar la invariante global, definir el cierre, la
  reanudación y el tratamiento de desvíos, y ajustar el flujo obligatorio para
  mantener el registro de ejecución fuera del plan.
- Alinear las instrucciones de las skills de desarrollo, documentación y
  redacción académica para que no introduzcan decisiones o editen planes
  cerrados durante la ejecución.
- Actualizar el catálogo de specs, los README y la metodología de redacción
  donde describan el flujo afectado. Mantener coherentes las instrucciones
  locales de `TFG_Memoria`.
- No crear `SPEC-001`, cambiar capítulos de la memoria ni modificar la
  organización funcional del TFG.

## Secuencia de implementación

1. Releer el estado de Git y conservar cambios previos ajenos a este plan.
2. Actualizar incrementalmente las instrucciones raíz y las referencias
   operativas afectadas.
3. Alinear las skills y descripciones del flujo, resolviendo explícitamente
   cualquier instrucción que hoy pida actualizar el plan al ejecutar o cerrar.
4. Revisar el diff, los enlaces y la coherencia entre las reglas raíz, el
   catálogo y las instrucciones especializadas.
5. Validar las skills modificadas y comprobar que la regla protege un plan
   autorizado, detiene la ejecución ante un desvío y permite reabrir la
   deliberación solo por instrucción del usuario.

## Aceptación

- Una orden de implementación cierra el plan presentado y permite empezar sin
  confirmación redundante.
- Una ejecución normal puede registrar su estado y evidencias sin alterar el
  contenido del plan cerrado.
- Un hallazgo que requiere cambiar estrategia o alcance detiene toda la
  implementación y no provoca una replanificación autónoma.
- Solo una instrucción explícita del usuario reabre la planificación; tras
  modificar el plan se necesita una nueva orden de implementación.
- Las instrucciones vigentes del repositorio no se contradicen sobre quién
  puede modificar un plan y en qué fase.
- Se revisa el diff completo y los cambios preexistentes del usuario quedan
  preservados.
