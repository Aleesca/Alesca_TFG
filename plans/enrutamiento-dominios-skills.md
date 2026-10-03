# Plan: Separación de dominios para las skills de redacción

## Resumen

Corregir el enrutamiento entre `redactar-documentacion-proyecto` y
`redactar-latex-academico` mediante exclusiones negativas en las instrucciones
raíz y locales y en las propias skills. La clasificación dependerá de la
función del entregable, no de su carpeta o extensión.

## Cambios previstos

- **Gobierno raíz:** exigir que cada tarea tenga un dominio identificado antes
  de seleccionar una skill. Prohibir que una tarea operativa invoque la skill
  académica para producir planes, especificaciones, instrucciones de agentes o
  seguimiento; y que una tarea académica invoque la skill operativa para
  redactar el contenido o los artefactos de la memoria.
- **Dominio académico:** reservar `redactar-latex-academico` para el texto
  destinado a la memoria, sus figuras, tablas, ecuaciones y bibliografía, y los
  registros de apoyo directamente asociados a fuentes, citas y criterios
  editoriales. Excluir de su ejecución la redacción de planes de trabajo,
  instrucciones y seguimiento operativo.
- **Dominio operativo:** reservar `redactar-documentacion-proyecto` para
  gobierno, especificaciones, planes, instrucciones y seguimiento. Excluir de
  su ejecución la redacción del texto académico de la memoria y sus artefactos.
- **Consulta y coordinación:** permitir consultar documentos del otro dominio
  como fuentes sin adoptar su skill para la tarea asignada. Dividir solicitudes
  mixtas en actuaciones con el dominio correspondiente y reenrutar antes de
  ejecutar una asignación incompatible.
- **Gobierno local:** actualizar `TFG_Memoria/AGENTS.md` para reconocer que
  puede haber documentos operativos en esa carpeta. Excluir instrucciones
  internas de agentes y planes de trabajo del contenido compilado, manteniendo
  la explicación académica del método y la reproducibilidad dentro de la
  memoria cuando corresponda.
- **Skills y metadatos:** ajustar las descripciones y añadir exclusiones
  recíprocas; eliminar la derivación automática basada solo en la ruta
  `TFG_Memoria/`. Alinear el prompt de interfaz de la skill académica en
  `.agents/skills/redactar-latex-academico/agents/openai.yaml`. Mantener la
  invocación automática actual.

## Verificación y aceptación

- Una especificación se enruta al dominio operativo aunque tenga formato LaTeX.
- La redacción o revisión de un capítulo, figura o tabla de la memoria se
  enruta al dominio académico.
- Las fuentes, citas y criterios editoriales ligados a la memoria se mantienen
  dentro del apoyo académico.
- Los planes, instrucciones y seguimientos se enrutan al dominio operativo
  aunque estén dentro de `TFG_Memoria/`.
- Una solicitud que combine preparación operativa y redacción académica separa
  sus actuaciones por dominio; una asignación incompatible se detecta antes
  de ejecutar.
- Las dos skills pasan `quick_validate.py`, ejecutado con PyYAML aislado
  mediante `uv`; enlaces, anclas y YAML quedan válidos y `git diff --check`
  termina sin errores.
- Las instrucciones raíz, locales, las descripciones de las skills y sus
  metadatos expresan límites coherentes.

## Límites y supuestos

- El control será normativo; no se introduce un bloqueo técnico ni se cambia la
  política de invocación automática.
- Los planes cerrados y registros históricos se conservan íntegros, sin
  migrarlos.
- No se cambian capítulos, código, APIs ni especificaciones funcionales.
- Al recibir una orden de implementación, registrar este acuerdo del chat como
  autorización y documentar los avances y verificaciones en
  `plans/ejecucion/enrutamiento-dominios-skills.md`.
