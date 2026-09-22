# Plan: organización del TFG de planta de motorización

## Resumen

- Mantener la estructura actual del repositorio; no necesita una reorganización completa.
- Tratar los cuatro documentos externos como contexto no aprobado, sin copiarlos ni convertirlos todavía en fuente normativa.
- Sustituir las ocho fases por disciplinas y el calendario rígido por seis hitos dependientes de evidencia.
- Mantener como alcance futuro la cadena completa: caso, emplazamiento, procesos, capacidad, layout, manutención, simulación y evaluación económica.
- No recopilar datos, programar modelos, redactar la memoria ni iniciar experimentos durante esta reorganización.

## Organización documental y técnica

- `AGENTS.md`, `ESTADO.md` y el catálogo de specs conservan su autoridad. Los documentos externos no cerrarán decisiones pendientes hasta ser revisados por los tutores.
- `plans/` contendrá la secuencia de trabajo; `docs/`, únicamente decisiones metodológicas aprobadas; `specs/`, capacidades funcionales estables; `data/`, entradas y procedencia; `src/` y `tests/`, modelos y verificaciones; `results/`, ejecuciones reproducibles; `TFG_Memoria/`, la narración sustentada por evidencia.
- No se creará `SPEC-001` durante la fase de aprobación. Antes del primer desarrollo se definirá como primera capacidad el recorrido reproducible desde un caso versionado hasta sus KPI, si los tutores confirman ese comienzo.
- Las specs posteriores se crearán por capacidades diferenciadas, nunca por fase, herramienta o carpeta.
- El contrato CSV/JSON propuesto seguirá siendo candidato. El trazador fijará un subconjunto mínimo con identificadores estables, unidades, procedencia, versión y manifiesto de ejecución.
- Los cuadernos serán exploratorios; la lógica necesaria para reproducir resultados deberá residir en código comprobable.

## Fases futuras

### 1. Alineación y aprobación

Contrastar alcance, objetivos, exclusiones y metodología de los cuatro documentos con las decisiones pendientes del repositorio. Registrar cada propuesta como aprobada, revisable, rechazada o pendiente y actualizar incrementalmente el estado, el índice de la memoria y las decisiones autorales.

**Aceptación:** existe una base aprobada y no quedan contradicciones silenciosas entre el paquete externo y el repositorio.

### 2. Trazador mínimo completo

Construir en el futuro un caso sintético diminuto que atraviese procedencia, datos, proceso, capacidad, layout, buffer, simulación, KPI y prueba.

**Aceptación:** una modificación de entrada llega al resultado esperado y la ejecución determinista puede repetirse.

### 3. Caso base completo

Incorporar una primera versión coherente de toda la cadena: selección del caso y emplazamiento, producto, demanda, procesos, capacidad, layout, manutención, simulación y TCO. Mantener explícitas las lagunas y los supuestos, solicitando información al usuario cuando corresponda.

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

- Una decisión externa no aprobada no puede cerrar una decisión del repositorio.
- Cada fase debe entregar un recorrido revisable, no solo documentos o componentes aislados.
- Un dato sin fuente se registra como supuesto o necesidad pendiente; nunca se completa silenciosamente.
- Todo resultado debe enlazar con la configuración, datos y ejecución que lo produjeron.
- Si una fase modifica alcance o metodología, se actualizan primero los documentos propietarios y después los artefactos dependientes.
- La ausencia de una alternativa satisfactoria será una conclusión válida; no justificará elegir automáticamente la menos deficiente.

## Supuestos

- Los tutores todavía no han revisado los cuatro documentos.
- El alcance propuesto conserva la cadena completa.
- No existe por ahora un plazo fijo; el avance se gobierna por hitos de aceptación.
- Los informes JATO y la información solicitada posteriormente al usuario serán entradas posibles, no datos que se presuponen disponibles.
- Este archivo es únicamente un plan; no implica que el desarrollo haya comenzado.

## Seguimiento de implantación

Actualizado: **2026-09-22**.

La reorganización documental está implantada en `README.md`, `AGENTS.md` y
`ESTADO.md`. Se conserva la estructura existente. Esta implantación no supone
aprobación académica ni inicio del desarrollo de las seis fases futuras.

| Hito | Estado | Evidencia necesaria para cerrar |
|---|---|---|
| 1. Alineación y aprobación | Pendiente de revisión con tutores | Base aprobada y contradicciones resueltas; decisiones e índice sincronizados. |
| 2. Trazador mínimo completo | No iniciado; depende de 1 | Cambio de entrada reflejado en KPI y repetición determinista verificada. |
| 3. Caso base completo | No iniciado; depende de 2 | Cadena ejecutable con procedencia y estado de datos y supuestos. |
| 4. Alternativas integradas | No iniciado; depende de 3 | Comparabilidad, viabilidad geométrica y evaluación común verificadas. |
| 5. Robustez y contraste | No iniciado; depende de 4 | Evidencia que distinga cumplimiento, incumplimiento e inconclusión. |
| 6. Cierre reproducible | No iniciado; depende de 5 | Fuentes, configuración, ejecución, resultados y conclusiones trazables por otra persona. |

### Registro para la revisión de propuestas

Los cuatro documentos no están identificados en este plan ni se ha verificado
su contenido. Antes de cerrar el hito 1 se registrarán su título, versión y
localización, sin copiarlos ni convertirlos en fuentes normativas. Por cada
propuesta concreta se añadirá una fila con documento y sección de origen,
decisión afectada, estado, resolución, responsable y evidencia fechada.

Estados de revisión: **pendiente** (sin decisión), **revisable** (requiere ajustes),
**aprobada** (aceptación acreditada) y **rechazada** (desestimación acreditada).
Las siguientes filas son propuestas del propio plan, no atribuciones verificadas
al contenido de los documentos externos.

| ID | Propuesta del plan | Decisión afectada | Estado | Resolución y evidencia |
|---|---|---|---|---|
| ORG-001 | Mantener la cadena completa, desde caso y emplazamiento hasta TCO. | DEC-002: objetivos y exclusiones. | Pendiente | Revisión con autor y tutores pendiente. |
| ORG-002 | Comenzar con el recorrido de caso versionado a KPI. | Primera capacidad funcional y DEC-006. | Pendiente | Confirmar antes de crear SPEC-001. |
| ORG-003 | Delimitar el contrato mínimo; CSV/JSON candidato. | DEC-003 y futura spec del trazador. | Pendiente | No existe contrato aprobado. |
| ORG-004 | Considerar informes JATO e información solicitada al usuario. | DEC-003: datos y condiciones de uso. | Pendiente | Disponibilidad, procedencia y condiciones por verificar. |

Las decisiones DEC pertenecen al
[registro autoral existente](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md).
Al aprobar una propuesta se actualizarán sus documentos propietarios de forma
incremental y se enlazará la evidencia de aprobación. Solo las decisiones
metodológicas aprobadas pasarán a `docs/`. El
[índice de la memoria](../TFG_Memoria/docs/indice_detallado_memoria.md) mantiene su
arquitectura provisional hasta esa revisión. Ninguna fila pendiente cierra una
decisión autoral.
