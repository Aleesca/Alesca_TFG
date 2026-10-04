# Ejecución: separación de planificación e implementación

## Autorización y estado

- **Plan cerrado:** [separacion-planificacion-implementacion.md](../separacion-planificacion-implementacion.md).
- **Orden autorizada:** mensaje del usuario en este chat del 2026-10-02:
  «implemente separacion-planificacion-implementacion.md», referido al plan
  enlazado arriba.
- **SHA-256 al inicio:** `efa89cde4380a20e54bf464e9831deaf5bdeedfbf7f8ca78276d0b18946db049`.
- **Estado de ejecución:** completada el 2026-10-02.

El estado «Pendiente de implementación» del plan corresponde a su preparación.
La orden anterior autoriza esta ejecución; el archivo del plan permanece en
lectura, incluido ese estado.

## Incidencias y conservación del trabajo previo

Al iniciar, Git mostraba la eliminación de `Errores-redaccion_EA.md` y los
archivos sin seguimiento `plans/integracion-directrices-redaccion.md` y el plan
autorizado. Se conservan esos cambios previos. Esta ejecución no inicia el
desarrollo funcional del TFG ni modifica capítulos de la memoria.

No se han identificado desvíos que requieran reabrir la planificación.

El primer intento de validar las skills con `quick_validate.py` falló porque
los runtimes de Python consultados carecían de `PyYAML`. La validación se
completó con `uv run --no-project --with pyyaml` en un entorno aislado, sin
modificar las dependencias del proyecto.

## Cambios aplicados

- [Gobierno raíz](../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación):
  invariante global y flujo obligatorio con seguimiento fuera del plan.
- [Catálogo de specs](../../specs/ESPECIFICACION.md#planificación-e-implementación)
  y [README raíz](../../README.md#organización-del-trabajo): descripción del flujo
  y ubicación del registro de ejecución.
- Skills de [desarrollo](../../.agents/skills/spec-driven-development/SKILL.md),
  [curación](../../.agents/skills/curar-repositorio/SKILL.md),
  [documentación](../../.agents/skills/redactar-documentacion-proyecto/SKILL.md),
  [redacción académica](../../.agents/skills/redactar-latex-academico/SKILL.md)
  y [entrevista de planificación](../../.agents/skills/grilling/SKILL.md):
  alineación de la deliberación, la ejecución y el cierre.
- [Instrucciones locales](../../TFG_Memoria/AGENTS.md#planificación-y-ejecución-editorial),
  [README de la memoria](../../TFG_Memoria/README.md#unidad-y-ciclo-de-redacción)
  y [metodología de redacción](../../TFG_Memoria/docs/metodologia_redaccion.md#fases-de-planificación-e-implementación):
  fases editoriales y tratamiento de registros que actúen como plan cerrado.

## Verificaciones

- **Diff:** revisado completo; `git diff --check` sin errores. No hay cambios
  staged ni modificaciones de planes históricos. Se conserva la eliminación
  previa de `Errores-redaccion_EA.md` y los dos archivos previamente sin
  seguimiento.
- **Enlaces:** comprobados los destinos locales y las anclas Markdown de los
  documentos modificados y de este registro.
- **Skills:** las cinco modificadas pasan `quick_validate.py` de
  `skill-creator`, ejecutado con `uv run --no-project --with pyyaml python`.
- **Integridad:** el SHA-256 al cierre es
  `efa89cde4380a20e54bf464e9831deaf5bdeedfbf7f8ca78276d0b18946db049`,
  idéntico al registrado al inicio. El plan conserva también su estado original.
- **Alcance:** no se crea `SPEC-001`, no cambian capítulos ni la organización
  funcional del TFG. Las instrucciones anteriores de planes históricos quedan
  subordinadas a la nueva invariante, sin migrarlas.

### Contraste de los casos de aceptación

La comprobación es documental, conforme a la protección normativa acordada.
Los casos se contrastaron con la
[invariante raíz](../../AGENTS.md#invariante-global-separación-de-planificación-e-implementación)
y los flujos especializados enlazados arriba.

| Caso | Resultado de la comprobación |
|---|---|
| El usuario ordena implementar el plan presentado. | La orden lo cierra y permite empezar sin confirmación redundante; esta ejecución registra esa autorización. |
| La ejecución avanza mediante elecciones locales dentro del acuerdo. | El seguimiento admite estados y verificaciones fuera del plan; su integridad se confirma con el SHA-256 de esta ejecución. |
| Un hallazgo exige otra estrategia, dependencia, alcance, entregable o criterio de aceptación. | Las instrucciones exigen registrar descripción e impacto, conservar el trabajo y detener toda la ejecución sin adaptar plan, spec ni requisitos. |
| Se propone continuar tras un desvío sin reabrir la planificación. | Las instrucciones no autorizan replanificar ni continuar otras partes de la implementación. |
| El usuario ordena explícitamente volver a planificar. | Se revisa incrementalmente el mismo documento; esa orden no permite ejecutar el plan revisado. |
| El usuario ordena implementar el plan revisado. | Se inicia una nueva ejecución autorizada y se conserva el seguimiento anterior. |

No quedan pendientes de esta implementación.

## Ajuste del seguimiento de releases — 2026-10-04

- **Orden autorizada:** mensaje del usuario en este chat del 2026-10-04 que
  solicita implementar una indicación afirmativa para registrar las releases
  en GitHub y confirmar su publicación en el chat.
- **Acuerdo cerrado en chat:** ajustar la indicación en el gobierno raíz y
  alinear su resumen en README. Este ajuste se registra como una nueva
  ejecución de gobierno en este seguimiento existente.
- **Estado:** completada el 2026-10-04.
- **Conservación:** las eliminaciones previas de `Errores_redaccion_EA.md` y
  `actualizacion-prerelease-workflow-tfg.md` se conservan. El plan histórico
  mantiene el SHA-256
  `efa89cde4380a20e54bf464e9831deaf5bdeedfbf7f8ca78276d0b18946db049`
  comprobado al inicio de este ajuste.
- **Cambios:** indicación en el
  [gobierno raíz](../../AGENTS.md#registro-de-ejecución-y-cierre), adaptación
  de sus pasos de seguimiento y resumen enlazado en el
  [README](../../README.md#organización-del-trabajo).
- **Verificación:** el texto añadido utiliza formulaciones afirmativas;
  `git diff --check` pasa y los enlaces locales son válidos. El plan histórico
  conserva al cierre el SHA-256 comprobado al inicio. El historial previo de
  este seguimiento permanece íntegro.
