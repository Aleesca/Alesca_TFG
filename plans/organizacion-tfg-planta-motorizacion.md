# Plan: organización del TFG de planta de motorización

## Resumen

- Mantener la estructura actual del repositorio; no necesita una reorganización completa.
- Conservar los cuatro documentos externos como propuestas originales en
  `references/propuestas-pendientes/`, sin atribuirles autoridad normativa.
- Mantener seis hitos dependientes de evidencia como flujo principal. Las ocho
  fases externas sirven como desglose técnico candidato; sus dieciocho semanas
  no son un calendario comprometido.
- Revisar como propuesta de alcance la cadena completa: caso, emplazamiento,
  procesos, capacidad, layout, manutención, simulación y evaluación económica.
- Conservar las propuestas por bloques y resolver los detalles técnicos al llegar
  al hito que los necesite. El desarrollo técnico requiere una orden posterior
  y explícita del usuario.

## Organización documental y técnica

- `AGENTS.md`, `ESTADO.md` y el catálogo de specs conservan su autoridad. Las
  afirmaciones de vigencia y jerarquía que figuran en las propuestas originales
  solo describen la intención de sus autores en aquel paquete.
- `plans/` contiene la secuencia y la resolución de propuestas; `docs/`, solo
  decisiones metodológicas confirmadas por el usuario y su evidencia;
  `references/propuestas-pendientes/`, el material original;
  `specs/`, capacidades funcionales estables; `data/`, entradas y procedencia;
  `src/` y `tests/`, modelos y verificaciones; `results/`, ejecuciones
  reproducibles; `TFG_Memoria/`, la narración sustentada por evidencia.
- No se creará `SPEC-001` durante la preparación. Antes del primer desarrollo
  se delimitará la primera capacidad como el recorrido reproducible desde un
  caso versionado hasta sus KPI, si el usuario confirma ese comienzo.
- Las specs posteriores se crearán por capacidades diferenciadas, nunca por fase, herramienta o carpeta.
- El contrato CSV/JSON propuesto seguirá siendo candidato. Si se confirma el
  trazador, se delimitará su contrato mínimo en la spec propietaria.
- Los cuadernos serán exploratorios; la lógica necesaria para reproducir resultados deberá residir en código comprobable.

## Lectura del contexto incorporado

La propuesta parte de un trabajo previo sobre dos piezas mecanizadas y plantea
ahora estudiar una planta hipotética de motores con mecanizado, montaje y ensayo.
La nota del antecedente destaca un problema de aquel ejercicio: compartir
máquinas parecía atractivo hasta considerar los cambios de herramienta y
utillaje. Esta lectura ayuda a formular preguntas sobre flexibilidad y
capacidad, pero la descripción histórica necesita contraste con el PDF original
antes de convertirse en una afirmación de la memoria.

El paquete encadena decisiones que se afectan mutuamente: producto y demanda
condicionan rutas y recursos; estos condicionan espacio, buffers y transporte;
el sistema completo determina los indicadores de simulación y la comparación
económica. Por eso el flujo vigente pide recorridos revisables de extremo a
extremo y permite volver a decisiones anteriores si una alternativa falla al
comprobar su geometría o comportamiento dinámico.

La propuesta también distingue capacidad calculada en condiciones nominales de
cumplimiento observado bajo variabilidad. Sus dos modelos de simulación, las
reglas estadísticas y el coste total anual relevante son opciones para estudiar
esa diferencia. Su utilidad y su carga de trabajo se decidirán con el usuario
al revisar el protocolo; ninguna cifra o herramienta del paquete está fijada
por esta lectura.

## Fases futuras

### 1. Alineación y confirmación del usuario

Contrastar el alcance general de los cuatro documentos con las decisiones del
repositorio. Registrar lo confirmado y posponer los métodos, herramientas,
umbrales y detalles que correspondan a hitos posteriores. Al abordar cada hito,
resolver solo las decisiones que condicionen su ejecución y actualizar sus
documentos propietarios.

**Aceptación:** el usuario ha resuelto las decisiones imprescindibles para el
primer desarrollo; las demás tienen un momento de revisión identificado y no
quedan contradicciones silenciosas entre las decisiones confirmadas y el
repositorio. El trabajo técnico comienza solo tras una orden explícita del
usuario.

### 2. Trazador mínimo completo

Si el usuario confirma este comienzo, construir un caso sintético diminuto que
recorra desde datos versionados y su procedencia hasta un KPI comprobable. Las
etapas y el contrato mínimos se delimitarán entonces en la spec propietaria.

**Aceptación:** una modificación de entrada llega al resultado esperado y la ejecución determinista puede repetirse.

### 3. Caso base completo

Incorporar una primera versión coherente de los bloques de la cadena que se
confirmen para el caso base. Mantener explícitas las lagunas y los supuestos,
solicitando información al usuario cuando corresponda. El método de evaluación
económica se decidirá antes de comparar resultados.

**Aceptación:** el caso es ejecutable de extremo a extremo y cada dato o supuesto tiene procedencia y estado.

### 4. Alternativas integradas

Comparar conjuntamente alternativas de recursos, capacidad, distribución, buffers y transporte sobre el mismo caso base, evitando optimizar cada disciplina de forma aislada.

**Aceptación:** todas las alternativas son técnicamente comparables, geométricamente viables y evaluadas bajo reglas comunes.

### 5. Robustez y contraste

Añadir incertidumbre, sensibilidad, análisis económico y las verificaciones acordadas para sostener o limitar las conclusiones.

**Aceptación:** se distingue entre cumplimiento, incumplimiento e inconclusión, sin atribuir certeza superior a la evidencia disponible.

### 6. Cierre reproducible

Consolidar configuración final, resultados, limitaciones, decisiones, memoria y guía de reproducción.

**Aceptación:** otra persona puede relacionar fuentes, configuración, ejecución, resultados y conclusiones sin reconstruir decisiones implícitas.

## Comprobaciones organizativas

- Una propuesta externa no confirmada por el usuario no puede cerrar una
  decisión del repositorio.
- Cada fase debe entregar un recorrido revisable, no solo documentos o componentes aislados.
- Un dato sin fuente se registra como supuesto o necesidad pendiente; nunca se completa silenciosamente.
- Todo resultado debe enlazar con la configuración, datos y ejecución que lo produjeron.
- Si una fase modifica alcance o metodología, se actualizan primero los documentos propietarios y después los artefactos dependientes.
- La ausencia de una alternativa satisfactoria será una conclusión válida; no justificará elegir automáticamente la menos deficiente.

## Supuestos

- Los cuatro documentos conservan el estado de propuesta; sus afirmaciones
  históricas sobre el antecedente requieren contrastar el PDF original antes
  de citarse en la memoria.
- La cadena completa es la propuesta de alcance que debe revisar el usuario.
- No existe por ahora un plazo fijo; el avance se gobierna por hitos de aceptación.
- Los informes JATO y la información solicitada posteriormente al usuario serán entradas posibles, no datos que se presuponen disponibles.
- Este archivo es únicamente un plan; no implica que el desarrollo haya comenzado.

## Seguimiento de implantación

Actualizado: **2026-09-24**.

La organización documental está implantada y los cuatro documentos originales
se conservan como referencia. El usuario ha confirmado el gobierno de las
propuestas, el flujo de seis hitos y una frontera de trabajo general. Los demás
bloques metodológicos se revisarán cuando correspondan; ya hay un criterio
confirmado para suplir la falta de datos. No se ha ordenado comenzar el
desarrollo ni se ha cerrado el hito 1.

| Hito | Estado | Evidencia necesaria para cerrar |
|---|---|---|
| 1. Alineación y confirmación del usuario | Preparación documental implantada; cierre pendiente | Usuario resuelve lo imprescindible para el primer desarrollo; documentos propietarios e índice sincronizados. |
| 2. Trazador mínimo completo | No iniciado; depende de 1 | Cambio de entrada reflejado en KPI y repetición determinista verificada. |
| 3. Caso base completo | No iniciado; depende de 2 | Cadena ejecutable con procedencia y estado de datos y supuestos. |
| 4. Alternativas integradas | No iniciado; depende de 3 | Comparabilidad, viabilidad geométrica y evaluación común verificadas. |
| 5. Robustez y contraste | No iniciado; depende de 4 | Evidencia que distinga cumplimiento, incumplimiento e inconclusión. |
| 6. Cierre reproducible | No iniciado; depende de 5 | Fuentes, configuración, ejecución, resultados y conclusiones trazables por otra persona. |

### Preparación y transferencia al desarrollo

1. Localizar las cuatro propuestas originales y clasificar sus aportaciones
   por bloque de decisión. Este inventario ya está hecho.
2. Mantener pospuestos los detalles técnicos hasta el hito que los necesite.
3. Al recibir la orden de inicio, resolver lo imprescindible para el primer
   desarrollo, conservar el origen y motivo de cada resolución y sincronizar
   los documentos propietarios y dependientes.
4. Cerrar el hito 1 cuando esa base sea suficiente y no queden contradicciones
   entre decisiones confirmadas; entonces podrá comenzar el hito 2. El registro
   de aquí no sustituye la spec funcional ni el registro editorial.

Las ocho fases de la propuesta externa describen tareas candidatas dentro de
este flujo: su prototipo corresponde al hito 2; caso, procesos, estaciones y
primera distribución alimentan el hito 3; el diseño y la criba de alternativas
alimentan el hito 4; el contraste de modelos y la sensibilidad alimentan el
hito 5; la consolidación y entrega alimentan el hito 6. Esta correspondencia no
adopta las herramientas, las cifras ni las semanas de aquella propuesta.

Este índice ayuda a localizar las decisiones cuando se necesiten. No exige
resolverlas todas ahora ni convierte el plan en una agenda de entrevistas.

| Orden | Bloque | Registro relacionado |
|---|---|---|
| 1 | Problema, alcance y exclusiones; frontera general confirmada, detalle pendiente | ORG-001, ORG-005 |
| 2 | Caso, demanda, fuentes y condiciones de uso; criterio alternativo de datos confirmado | ORG-004, ORG-013 |
| 3 | Cadena metodológica y nivel de detalle | ORG-006 |
| 4 | Herramientas y disponibilidad | ORG-007 |
| 5 | Protocolo experimental y comparación | ORG-009 |
| 6 | Indicadores y regla de decisión | ORG-008 |
| 7 | Entregables y trazabilidad | ORG-003, ORG-012 |
| 8 | Calendario, si se necesitara | ORG-010 |

### Registro de propuestas y resoluciones

Los originales se conservan íntegros en
[`references/propuestas-pendientes/`](../references/propuestas-pendientes/README.md).
La fecha y versión siguientes son las declaradas por cada texto, no una
aprobación del repositorio:

| Documento | Identificación declarada | Función en esta revisión |
|---|---|---|
| [Propuesta para el tutor](../references/propuestas-pendientes/propuesta_tfg_planta_motorizacion.md) | 2026-09-21; «versión vigente» en el original | Problema, objetivos, alcance y entregables propuestos. |
| [Especificación metodológica](../references/propuestas-pendientes/especificacion_metodologica.md) | Versión 1.1; 2026-09-21 | Métodos, umbrales y contrato técnico candidatos. |
| [Plan de ejecución](../references/propuestas-pendientes/plan_ejecucion.md) | Versión 1.1; 2026-09-21 | Secuencia técnica y calendario propuestos. |
| [Nota del antecedente](../references/propuestas-pendientes/antecedente_trabajo_procesos.md) | Consulta declarada el 2026-09-21 | Mapa de contenido histórico potencialmente útil; PDF original no contrastado en este repositorio. |

Estados: **propuesta** (sin adoptar), **confirmada** (aceptada expresamente por
el usuario), **descartada** (rechazada con motivo) y **pospuesta** (decisión
diferida por falta de datos o por no corresponder aún). Se registra fecha,
criterio del usuario y efecto en los documentos propietarios al resolver cada
fila.

| ID | Bloque y propuesta | Origen | Decisión afectada | Estado y resolución |
|---|---|---|---|---|
| ORG-001 | Cadena completa desde caso y emplazamiento hasta evaluación económica. | Propuesta, §§ «Problema industrial propuesto»–«Metodología»; especificación, §§ 1 y 5. | DEC-001 y DEC-002. | Propuesta; concretar frontera y prioridad con el usuario. |
| ORG-002 | Primer recorrido reproducible desde caso versionado hasta KPI. | Plan externo, «Fase 1»; especificación, § 8. | Primera capacidad funcional y DEC-006. | Pospuesta hasta la orden de inicio; delimitar antes de `SPEC-001` y del desarrollo (usuario, 2026-09-24). |
| ORG-003 | Contrato de intercambio CSV/JSON con identificadores, unidades, procedencia y manifiesto. | Especificación, § 8. | DEC-003 y futura spec propietaria. | Pospuesta hasta definir el trazador, si se confirma; el esquema extenso no está adoptado (usuario, 2026-09-24). |
| ORG-004 | Usar JATO para orientar motor y demanda; solicitar otros datos si existen. | Propuesta, «Selección del caso»; especificación, § 2. | DEC-003. | Pospuesta hasta definir el caso; acceso y condiciones por verificar. El criterio alternativo está en ORG-013 (usuario, 2026-09-24). |
| ORG-005 | Planta hipotética para un único motor: mecanizado y controles de calidad de bloque, culata y cigüeñal, componentes comprados, montaje y ensayo final. | Propuesta, «Problema industrial propuesto» y «Alcance»; especificación, § 1; precisión del usuario. | DEC-001 y DEC-002. | Confirmada como [frontera general](../docs/frontera-de-trabajo.md) por el usuario el 2026-09-24; motor, operaciones y exclusiones detalladas pendientes. |
| ORG-006 | Emplazamiento mediante AHP, rutas compatibles, recursos compartidos con preparaciones, SLP, buffers y manutención híbrida. | Propuesta, «Metodología»; especificación, §§ 3–5. | DEC-002 y DEC-004. | Pospuesta hasta los hitos de caso base y alternativas; revisar cada método según necesidad y evidencia (usuario, 2026-09-24). |
| ORG-007 | Criba en Python/SimPy y contraste detallado en Simio con animación 3D. | Propuesta, «Simulación y evaluación»; especificación, §§ 5 y 7. | DEC-005 y DEC-006. | Pospuesta hasta definir los modelos; herramientas y disponibilidad sin confirmar (usuario, 2026-09-24). |
| ORG-008 | Filtrar por servicio del 95 % de réplicas y después minimizar TCO anual relevante. | Propuesta, «Indicadores y regla de decisión»; especificación, § 6. | DEC-006. | Pospuesta hasta fijar la evaluación; objetivo, umbral y costes sin confirmar (usuario, 2026-09-24). |
| ORG-009 | Réplicas 30/100, precisión del 5 %, escenarios 80/100/120 %, contraste entre modelos y sensibilidad. | Propuesta, «Simulación y evaluación»; especificación, §§ 7 y 9. | DEC-006. | Pospuesta hasta fijar el protocolo experimental y su presupuesto (usuario, 2026-09-24). |
| ORG-010 | Horizonte de dieciocho semanas. | Plan externo, «Organización y dependencias». | Calendario. | Pospuesta; no se ha fijado plazo (usuario, 2026-09-24). |
| ORG-011 | Usar el trabajo de procesos de 2025 como motivación y evitar trasladar sus parámetros al caso nuevo. | Nota del antecedente, «Mapa de integración»; propuesta, «Antecedente académico». | Contexto y fuentes de la memoria. | Propuesta; contrastar primero el PDF original si se va a citar. |
| ORG-012 | Entregar caso y procedencia, rutas, alternativas, modelos, experimentos, conclusión y guía reproducible. | Propuesta, «Aportación académica y entregables»; especificación, § 10. | DEC-002, DEC-003 y cierre reproducible. | Propuesta; contenido y formato por confirmar. |
| ORG-013 | Si faltan JATO o datos industriales utilizables, construir el caso con fuentes públicas y supuestos explícitos, conservando procedencia y límites. | Propuesta, «Riesgos, procedencia y límites»; especificación, § 2; confirmación del usuario. | DEC-003. | Confirmada como [criterio inicial de datos](../docs/criterio-datos-caso.md) por el usuario el 2026-09-24; fuentes y valores concretos pendientes. |

Las decisiones DEC pertenecen al
[registro autoral existente](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md).
Las confirmaciones metodológicas se reflejarán en `docs/` con evidencia, y el
[índice de la memoria](../TFG_Memoria/docs/indice_detallado_memoria.md) se
ajustará cuando cambien sus premisas. Ninguna fila en estado propuesta o
pospuesta cierra por sí misma una decisión autoral.
