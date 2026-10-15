# Gobierno local de `TFG_Memoria`

## Propósito y prevalencia

Esta carpeta contiene la memoria LaTeX del TFG sobre diseño y optimización de
capacidad y distribución en planta mediante simulación de eventos discretos.
También puede alojar documentos operativos, como planes e instrucciones de
agentes, cuya ubicación no los convierte en contenido académico.
Estas reglas especializan el [`AGENTS.md`](../AGENTS.md) raíz y no pueden
debilitar sus invariantes, en particular la continuidad del trabajo, la
actualización incremental de las especificaciones propietarias y la
[separación de planificación e implementación](../AGENTS.md#invariante-global-separación-de-planificación-e-implementación).

## Dominio de las tareas

Aplicar el [enrutamiento por dominio](../AGENTS.md#enrutamiento-por-dominio)
antes de seleccionar una skill; la función del entregable prevalece sobre su
carpeta y formato.

- La redacción, revisión, reestructuración o integración del texto académico de
  la memoria, sus figuras, tablas, ecuaciones y bibliografía, y los registros
  de apoyo ligados a fuentes, citas y criterios editoriales, corresponden a
  `redactar-latex-academico`. Esta skill no redacta planes de trabajo,
  especificaciones, instrucciones de agentes ni seguimiento operativo.
- Los documentos de gobierno, especificaciones, planes, instrucciones y
  seguimiento operativo corresponden a `redactar-documentacion-proyecto`,
  también dentro de esta carpeta. Esta skill no redacta el texto académico,
  sus artefactos ni los registros de apoyo académico.

La consulta de documentos del otro dominio como fuentes no implica adoptar su
skill. Las solicitudes mixtas se dividen en actuaciones por dominio y las
asignaciones incompatibles se reenrutan antes de ejecutar.

Los planes de trabajo, las instrucciones internas de agentes y el seguimiento
operativo quedan fuera del contenido compilado. La memoria incorpora, cuando
corresponda, la explicación académica del método y la reproducibilidad,
contrastada con la evidencia disponible.

## Fuentes de verdad

- [`../specs/SPEC-001-evaluacion-emplazamientos-ahp.md`](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md):
  cálculo vigente de emplazamientos.
- `../src/`, `../tests/`, `../data/`, `../notebooks/` y `../results/`:
  implementación y evidencia técnica disponible.
- [`docs/indice_detallado_memoria.md`](docs/indice_detallado_memoria.md):
  arquitectura argumental prevista.
- [`docs/metodologia_redaccion.md`](docs/metodologia_redaccion.md): ciclo de
  escritura y revisión.
- [`docs/criterios_redaccion_y_decisiones.md`](docs/criterios_redaccion_y_decisiones.md):
  criterios editoriales y decisiones pendientes.
- Los demás archivos de `docs/`: requisitos, fuentes, citas, figuras y
  referencias cruzadas pendientes.
- No se amplían registros de ejecución. El texto guardado tiene que seguir
  siendo cierto.

`main.tex` determina qué módulos se compilan y en qué orden. Los auxiliares de
LaTeX y el PDF generado no son fuentes de verdad.

## Reglas esenciales

- No inventar datos, resultados, referencias, requisitos, decisiones ni
  capacidades. Distinguir hechos verificados, propuestas y tareas pendientes.
- No presentar como resultado lo que solo sea diseño, expectativa o
  planificación.
- Mantener la trazabilidad entre objetivos, datos, modelo, escenarios, métricas,
  resultados, discusión y conclusiones.
- Conservar la clase documental, las macros y la estructura modular existentes,
  salvo que una necesidad académica o reglamentaria justifique un cambio
  coherente con el acuerdo.
- Trabajar normalmente por subsección y revisar la coherencia global al cerrar
  una sección o un bloque.
- Aplicar el [criterio editorial de continuidad y claridad](docs/criterios_redaccion_y_decisiones.md#continuidad-y-claridad-de-la-exposición)
  al redactar y en la lectura final del bloque.
- No retirar una marca `PENDIENTE` hasta resolverla o trasladarla al registro
  especializado correspondiente.
- No activar bibliografía, símbolos ni anejos vacíos. Solo se incorporan al PDF
  cuando contienen material real y revisado.
- No versionar auxiliares generados por la compilación.
- No hacer commits salvo petición explícita del usuario.

## Planificación y ejecución editorial

La orden de implementar cierra el acuerdo del chat, o de un plan intermedio si
se escribió uno, y autoriza empezar sin otra confirmación. No exige crear un
archivo de plan para cada retoque. No se amplían registros de ejecución. El
texto guardado tiene que seguir siendo cierto.

Una necesidad académica, reglamentaria o documental que exija cambiar alcance,
estrategia, secuencia, dependencias, entregables o aceptación se comunica y
detiene la implementación, conservando lo realizado. Solo una instrucción
explícita del usuario cambia ese acuerdo.

## Documentación que consultar

Consultar las secciones pertinentes para la tarea y ampliar la lectura cuando
sus dependencias lo requieran. No cargar todos los registros editoriales por
defecto.

- Para redactar o revisar contenido académico: índice detallado, metodología
  de redacción y criterios editoriales, incluidos los
  [criterios editoriales y convenio de incisos](docs/criterios_redaccion_y_decisiones.md#continuidad-y-claridad-de-la-exposición)
  y la
  [voz gramatical y persona](docs/criterios_redaccion_y_decisiones.md#voz-gramatical-y-persona-de-la-memoria).
  Consultar la [matriz de tono](../.agents/skills/redactar-latex-academico/SKILL.md#1-matriz-de-tono-y-registro)
  de la skill y los [patrones y ejemplos](../.agents/skills/redactar-latex-academico/references/guia-redaccion.md#patrones-de-redaccion-del-corpus)
  de su guía, considerando el carácter descriptivo del corpus. Los bloques de
  las directrices se mantienen en esos destinos propietarios.
- Para una afirmación externa: `plan_fuentes.md` y
  `citas_pendientes_redaccion.md`; no añadir una cita sin verificar la fuente.
- Para crear o revisar citas y entradas de `refs.bib`: aplicar el estilo IEEE y
  consultar los
  [patrones operativos](../.agents/skills/redactar-latex-academico/references/patrones-referencias-ieee.md).
- Para cambiar formato o preliminares: `requisitos_reglamento.md` y la fuente
  normativa oficial aplicable.
- Para nuevas figuras: aplicar el
  [flujo ligero propietario](docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras)
  y consultar el bloque por su etiqueta, el pasaje relacionado y las fuentes
  necesarias. Para redactar el pasaje no cargar el bloque TikZ completo.
  `plan_figuras_diagramas.md` y las fichas existentes son antecedentes;
  consultarlos solo cuando sean pertinentes para una figura ya existente.
- Para atribuir figuras o tablas: consultar la
  [convención de atribución](docs/criterios_redaccion_y_decisiones.md#atribución-de-figuras-y-tablas).
- Para referencias internas todavía inestables:
  `referencias_cruzadas_pendientes.md`.
- Para explicar implementación, datos o resultados: contrastar directamente con
  el artefacto del repositorio y con su spec propietaria, si existe.

## Sincronización obligatoria

Los cambios de alcance narrativo se acuerdan con el usuario. Durante la
implementación se actualizan los registros editoriales afectados por las
fuentes, figuras, referencias o evidencias previstas en el acuerdo. Un retoque
de estilo sin efecto en criterios, fuentes, alcance o evidencia no exige otro
registro.

## Verificación

La compilación canónica se ejecuta desde esta carpeta:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Después de modificar contenido o maquetación se revisarán el registro de
compilación, las referencias y el PDF renderizado. El cierre exige además
revisar el diff completo para detectar cambios no solicitados.
