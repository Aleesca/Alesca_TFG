# Ejecución: enrutamiento por dominio de las skills de redacción

## Autorización y estado

- **Plan cerrado:** [enrutamiento-dominios-skills.md](../enrutamiento-dominios-skills.md).
- **Orden autorizada:** mensaje del usuario en este chat del 2026-10-03:
  «implemente enrutamiento-dominios-skills.md», referido al plan enlazado.
- **SHA-256 al inicio:** `4a54c5e210a6afd1b4125aebb4c1f27b7a8aa6b48124ec699735ddb0bfd5bb5c`.
- **Estado de ejecución:** completada el 2026-10-03.

## Incidencias y conservación del trabajo previo

Al iniciar, Git solo mostraba el plan autorizado sin seguimiento. Se conserva
íntegro y en lectura durante esta ejecución. No había otros cambios previos.

No se han identificado desvíos que requieran reabrir la planificación.

## Cambios aplicados

- [Gobierno raíz](../../AGENTS.md#enrutamiento-por-dominio): identificación del
  dominio antes de seleccionar una skill, exclusiones recíprocas, consulta de
  fuentes del otro dominio y separación de solicitudes mixtas.
- [Gobierno local](../../TFG_Memoria/AGENTS.md#dominio-de-las-tareas): documentos
  operativos dentro de la carpeta de la memoria y exclusión de planes,
  instrucciones internas y seguimiento del contenido compilado, conservando
  la explicación académica del método y la reproducibilidad.
- Skills de [documentación operativa](../../.agents/skills/redactar-documentacion-proyecto/SKILL.md#dominio-y-límites)
  y [redacción académica](../../.agents/skills/redactar-latex-academico/SKILL.md#dominio-y-limites):
  descripciones y límites por función, eliminación de la derivación automática
  por carpeta y asignación del seguimiento a una actuación operativa.
- [Metadatos académicos](../../.agents/skills/redactar-latex-academico/agents/openai.yaml):
  descripción de interfaz y prompt alineados con el dominio académico. La
  skill operativa no tiene `agents/openai.yaml`; el ajuste de interfaz se limita
  al archivo previsto en el plan. Se conserva la invocación automática.

## Verificaciones

- **Skills:** ambas pasan `quick_validate.py` de `skill-creator`, ejecutado con
  `uv run --no-project --with pyyaml python`, sin modificar las dependencias del
  proyecto.
- **Enlaces y YAML:** comprobados los destinos locales y las anclas Markdown
  de los documentos modificados y de este registro. El frontmatter de ambas
  skills y los metadatos académicos son YAML válido; los campos de interfaz
  cumplen sus restricciones y la invocación automática sigue permitida.
- **Diff:** revisado completo; `git diff --check` sin errores. Solo cambian los
  dos `AGENTS.md`, las dos skills, los metadatos académicos y este registro. No
  hay cambios staged.
- **Integridad:** el SHA-256 al cierre es
  `4a54c5e210a6afd1b4125aebb4c1f27b7a8aa6b48124ec699735ddb0bfd5bb5c`,
  idéntico al registrado al inicio. El plan conserva su contenido y continúa
  sin seguimiento, como al iniciar.
- **Alcance:** control normativo conforme al plan, sin bloqueo técnico nuevo.
  No cambian capítulos, código, APIs, especificaciones funcionales ni planes
  o registros históricos.

### Contraste de los casos de aceptación

La comprobación es documental. Se han contrastado los casos con el gobierno
raíz y local, los límites de ambas skills y los metadatos enlazados arriba.

| Caso | Resultado de la comprobación |
|---|---|
| Especificación en LaTeX. | Dominio operativo por su función, con independencia del formato. |
| Redacción o revisión de un capítulo, figura o tabla de la memoria. | Dominio académico; la skill operativa excluye esos entregables. |
| Registro de fuentes, citas o criterios editoriales ligado a la memoria. | Apoyo académico, también en Markdown. |
| Plan, instrucciones de agentes o seguimiento dentro de `TFG_Memoria/`. | Dominio operativo; se elimina la derivación automática por carpeta y la skill académica excluye esos entregables. |
| Solicitud que combina preparación operativa y redacción académica. | Actuaciones separadas con la skill de cada dominio. |
| Asignación incompatible con el dominio del entregable. | Las instrucciones exigen reenrutar antes de ejecutar. |
| Consulta de un documento del otro dominio como fuente. | Se permite sin adoptar su skill para la tarea asignada. |
| Explicación del método y la reproducibilidad en la memoria. | Permanece como contenido académico; planes, instrucciones internas y seguimiento quedan fuera del contenido compilado. |

No quedan pendientes de esta implementación.
