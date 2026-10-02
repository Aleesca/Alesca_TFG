# Plan: organización del TFG de planta de motorización

## Resumen

- Mantener la estructura actual del repositorio; no necesita una reorganización completa.
- Conservar como fuentes originales en `references/propuestas-pendientes/` los
  cuatro documentos del paquete inicial y la declaración de intenciones
  posterior, sin atribuirles autoridad normativa.
- Mantener seis hitos dependientes de evidencia como flujo principal. Las ocho
  fases externas sirven como desglose técnico candidato.
- Revisar como propuesta de alcance la cadena completa: caso, emplazamiento,
  procesos, capacidad, layout, manutención, simulación y evaluación económica.
- Incorporar al caso base CAD representativo y trazable de preforma y pieza final
  de culata y cigüeñal; preparar por separado la conexión local Codex–Fusion MCP.
- Conservar las propuestas por bloques y resolver los detalles técnicos al llegar
  al hito que los necesite. El desarrollo técnico requiere una orden posterior
  y explícita del usuario.

## Organización documental y técnica

- `AGENTS.md` y el catálogo de specs conservan su autoridad. Las
  afirmaciones de vigencia y jerarquía que figuran en las propuestas originales
  solo describen la intención de sus autores en aquel paquete.
- `plans/` contiene la secuencia y la resolución de propuestas; `docs/`, solo
  decisiones metodológicas confirmadas por el usuario y su evidencia;
  `references/propuestas-pendientes/`, el material original;
  `specs/`, capacidades funcionales estables; `data/`, entradas y procedencia;
  `src/` y `tests/`, modelos y verificaciones; `results/`, ejecuciones
  reproducibles; `TFG_Memoria/`, la narración sustentada por evidencia.
- El TFG ha comenzado por el trabajo académico del estado del arte; esa tarea
  editorial no crea una capacidad funcional. Antes del primer desarrollo
  técnico se decidirá si el trazador reproducible desde un caso versionado
  hasta sus KPI será la primera capacidad; si se confirma, se delimitará y
  especificará antes de implementarlo.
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

El hito sigue abierto: las decisiones imprescindibles para el primer desarrollo
no están cerradas. Los hitos técnicos 2–6 aún no han comenzado.

Contrastar el alcance general de las fuentes originales con las decisiones del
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
etapas y el contrato mínimos se delimitarán entonces en la spec propietaria. Este
trazador no dependerá de los modelos CAD definitivos.

**Aceptación:** una modificación de entrada llega al resultado esperado y la ejecución determinista puede repetirse.

### 3. Caso base completo

Incorporar una primera versión coherente de los bloques de la cadena que se
confirmen para el caso base, incluidos modelos CAD representativos de preforma y
pieza final de culata y cigüeñal. Versionar en el repositorio los archivos
editables y las exportaciones necesarias, relacionando dimensiones derivadas con
su pieza, revisión, fuente o supuesto. Python consumirá parámetros derivados del
CAD; los tiempos de mecanizado tendrán fuentes técnicas o supuestos explícitos.
Simio podrá usar la geometría para visualización o contraste si hay licencia y
aporta valor. Mantener explícitas las lagunas y los supuestos, solicitando
información al usuario cuando corresponda. El método de evaluación económica se
decidirá antes de comparar resultados.

**Aceptación:** el caso es ejecutable de extremo a extremo; los modelos de ambas
piezas contienen preforma y estado final con dimensiones trazables; Python usa
los parámetros CAD acordados y cada dato o supuesto tiene procedencia y estado.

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

- Las fuentes originales conservan el estado de propuesta; sus afirmaciones
  históricas sobre el antecedente requieren contrastar el PDF original antes
  de citarse en la memoria. La declaración posterior es un semillero de ideas,
  no una confirmación en bloque.
- La cadena completa es la propuesta de alcance que debe revisar el usuario.
- Los informes JATO y la información solicitada posteriormente al usuario serán entradas posibles, no datos que se presuponen disponibles.
- Este archivo es únicamente un plan; no implica que el desarrollo haya comenzado.

## Seguimiento de implantación

Actualizado: **2026-10-01**.

La organización documental está implantada y las cinco fuentes originales se
conservan como referencia. El usuario ha confirmado el gobierno de las
propuestas, el flujo de seis hitos, una frontera de trabajo general —actualizada
el 2026-09-26 para limitar el mecanizado y control de calidad a culata y
cigüeñal y excluir el bloque motor—, un criterio para suplir la falta de datos
y un [criterio inicial de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md).
La pregunta verificable, los datos, los parámetros y el protocolo definitivo
siguen pendientes. No se ha ordenado comenzar el desarrollo ni se ha cerrado el
hito 1.

El usuario ha confirmado el 2026-10-01 que el caso no identificará fabricante,
marca ni modelo comercial, reales o inventados, y que el motor se describirá
como genérico. También ha confirmado que consultará JATO como referencia sobre
fabricantes y contexto del sector; esa consulta no seleccionará la marca o el
modelo del motor simulado. El acceso, las condiciones de uso y la pertinencia
de JATO para cuantificar la demanda del caso siguen pendientes.

| Hito | Estado | Evidencia necesaria para cerrar |
|---|---|---|
| 1. Alineación y confirmación del usuario | Preparación documental implantada; cierre pendiente | Usuario resuelve lo imprescindible para el primer desarrollo; documentos propietarios e índice sincronizados. |
| 2. Trazador mínimo completo | No iniciado; depende de 1 | Cambio de entrada reflejado en KPI y repetición determinista verificada. |
| 3. Caso base completo | No iniciado; depende de 2 | Cadena ejecutable con procedencia y estado de datos y supuestos. |
| 4. Alternativas integradas | No iniciado; depende de 3 | Comparabilidad, viabilidad geométrica y evaluación común verificadas. |
| 5. Robustez y contraste | No iniciado; depende de 4 | Evidencia que distinga cumplimiento, incumplimiento e inconclusión. |
| 6. Cierre reproducible | No iniciado; depende de 5 | Fuentes, configuración, ejecución, resultados y conclusiones trazables por otra persona. |

### Preparación y transferencia al desarrollo

1. Localizar las cinco fuentes originales y clasificar sus aportaciones por
   bloque de decisión. Este inventario ya está hecho.
2. Mantener pospuestos los detalles técnicos hasta el hito que los necesite.
3. Al recibir la orden de inicio, resolver lo imprescindible para el primer
   desarrollo, conservar el origen y motivo de cada resolución y sincronizar
   los documentos propietarios y dependientes.
4. Cerrar el hito 1 cuando esa base sea suficiente y no queden contradicciones
   entre decisiones confirmadas; entonces podrá comenzar el hito 2. El registro
   de aquí no sustituye la spec funcional ni el registro editorial.

#### Carril A: decisión operativa de CAD

La decisión de incorporar CAD al caso base queda registrada en ORG-015 y en el
[criterio inicial de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md).
El modelado académico corresponde al hito 3. La preparación del conector MCP no
cambia esta secuencia ni constituye modelado del caso.

Al llegar al hito 3, el trabajo CAD seguirá este recorrido:

1. Fijar la pieza y el estado que se va a representar, la finalidad de cada
   geometría, las dimensiones necesarias y la procedencia de cada valor. Los
   valores sin fuente se marcarán como supuestos antes de dibujarlos.
2. Construir en Fusion la preforma y la pieza final mediante parámetros y
   operaciones identificables. Revisar cada bloque de operaciones en la sesión
   local antes de seguir; no aceptar una forma solo por su apariencia.
3. Comprobar unidades, cotas principales, relaciones entre preforma y pieza
   final, cuerpos y parámetros. Guardar los archivos editables y las
   exportaciones que hagan falta, con una revisión identificable.
4. Extraer únicamente los parámetros geométricos que necesiten las rutas, la
   capacidad, la distribución o la simulación. Registrar pieza, estado, revisión,
   unidad, origen y derivación para que Python pueda leerlos sin abrir Fusion.
   Justificar los tiempos de operación por separado.
5. Relacionar cada cambio de geometría con los parámetros y resultados que
   invalida, y volver a comprobarlos antes de comparar alternativas.

`data/` alojará los modelos editables, las exportaciones necesarias y la
procedencia de los parámetros del caso; el formato exacto y la estructura
interna se fijarán cuando exista el caso. Las reglas de extracción y validación
que afecten a resultados reproducibles se incorporarán a código comprobable en
`src/` y `tests/`, no a instrucciones de una skill ni a un cuaderno.

Codex coordinará la sesión de Fusion y la revisión de cada bloque. Las skills
vigentes de documentación y especificación se usarán para sus respectivos
artefactos; no se crea una skill CAD por una única preparación. Se valorará una
skill CAD propia si la prueba y el trabajo posterior revelan una secuencia
repetida de pasos y comprobaciones que convenga reutilizar. Un agente adicional
solo tendrá sentido para una tarea independiente, como contrastar fuentes o
revisar una exportación ya cerrada; dos agentes no editarán simultáneamente el
mismo documento abierto de Fusion. Ninguna skill ni agente sustituye la spec
propietaria cuando se defina una capacidad funcional.

#### Carril B: preparación técnica de Fusion MCP

Como trabajo de preparación independiente, registrar el MCP oficial local de
Fusion en la configuración de Codex de este proyecto y probar con una pieza
temporal fuera del caso. Verificar descubrimiento de herramientas, creación y
edición paramétrica por bloques revisables, inspección y exportación. Si una
operación necesaria no está expuesta, adaptar solo esa función desde la API local
de Fusion y el ejemplo MCP oficial de Autodesk. Evaluar una skill propia solo si
el flujo se repite; no añadir agentes sin una tarea independiente que lo
justifique. No contratar servicios de API de terceros ni añadir costes de API.
Este trabajo de preparación se registra por separado en ORG-016 y no inicia los
hitos técnicos del TFG.

La configuración local del proyecto, `.codex/config.toml`, está excluida de Git
y apunta al servidor local de Fusion. El 2026-09-26 se comprobó que Fusion
escucha en `127.0.0.1:27182`,
que Codex reconoce la configuración y que un cliente MCP local descubre cuatro
herramientas: lectura, ejecución, actualización y lectura de electrónica. Una
prueba ajena al caso creó un sólido temporal, cambió su altura de 5 a 7 mm,
verificó una caja de 10 × 8 × 7 mm y un volumen de 0,56 cm³, y exportó un STEP
válido al directorio temporal del equipo. La operación de ejecución permitió
usar la API de Fusion sin ampliar el conector. Falta comprobar en una sesión
nueva que Codex exponga estas herramientas de forma nativa; la lista de esta
tarea se cargó antes de la configuración. La prueba no constituye un modelo de
culata o cigüeñal ni entra en los datos del caso.

Las ocho fases de la propuesta externa describen tareas candidatas dentro de
este flujo: su prototipo corresponde al hito 2; caso, procesos, estaciones y
primera distribución alimentan el hito 3; el diseño y la criba de alternativas
alimentan el hito 4; el contraste de modelos y la sensibilidad alimentan el
hito 5; la consolidación y entrega alimentan el hito 6. Esta correspondencia no
adopta las herramientas ni las cifras de aquella propuesta.

Este índice ayuda a localizar las decisiones cuando se necesiten. No exige
resolverlas todas ahora ni convierte el plan en una agenda de entrevistas.

| Orden | Bloque | Registro relacionado |
|---|---|---|
| 1 | Problema, alcance y exclusiones; frontera general confirmada, detalle pendiente | ORG-001, ORG-005 |
| 2 | Caso, demanda, fuentes y condiciones de uso; criterio alternativo de datos confirmado | ORG-004, ORG-013 |
| 3 | Cadena metodológica, nivel de detalle y resiliencia | ORG-006, ORG-014 |
| 4 | Herramientas y disponibilidad | ORG-007 |
| 5 | Protocolo experimental y comparación | ORG-009 |
| 6 | Indicadores y regla de decisión | ORG-008 |
| 7 | Entregables y trazabilidad | ORG-003, ORG-012 |

### Registro de propuestas y resoluciones

Los originales se conservan íntegros en
[`references/propuestas-pendientes/`](../references/propuestas-pendientes/README.md).
La fecha y versión siguientes son las declaradas por cada texto, no una
aprobación del repositorio:

| Documento | Identificación declarada | Función en esta revisión |
|---|---|---|
| [Propuesta para el tutor](../references/propuestas-pendientes/propuesta_tfg_planta_motorizacion.md) | 2026-09-21; «versión vigente» en el original | Problema, objetivos, alcance y entregables propuestos. |
| [Especificación metodológica](../references/propuestas-pendientes/especificacion_metodologica.md) | Versión 1.1; 2026-09-21 | Métodos, umbrales y contrato técnico candidatos. |
| [Plan de ejecución](../references/propuestas-pendientes/plan_ejecucion.md) | Versión 1.1; 2026-09-21 | Secuencia técnica propuesta. |
| [Nota del antecedente](../references/propuestas-pendientes/antecedente_trabajo_procesos.md) | Consulta declarada el 2026-09-21 | Mapa de contenido histórico potencialmente útil; PDF original no contrastado en este repositorio. |
| [Declaración de intenciones](../references/propuestas-pendientes/declaracion_intenciones.md) | Declaración inicial aportada el 2026-09-24 | Semillero de ideas sometido a decisión por bloques; no confirma en conjunto sus métodos ni ejemplos. |

Estados: **propuesta** (sin adoptar), **confirmada** (aceptada expresamente por
el usuario), **descartada** (rechazada con motivo) y **pospuesta** (decisión
diferida por falta de datos o por no corresponder aún). Se registra fecha,
criterio del usuario y efecto en los documentos propietarios al resolver cada
fila.

| ID | Bloque y propuesta | Origen | Decisión afectada | Estado y resolución |
|---|---|---|---|---|
| ORG-001 | Cadena completa desde caso y emplazamiento hasta evaluación económica. | Propuesta, §§ «Problema industrial propuesto»–«Metodología»; especificación, §§ 1 y 5; declaración de intenciones. | DEC-001 y DEC-002. | Parcialmente confirmada: el objetivo general es el diseño integral de una planta de motorización; la pregunta verificable, la prioridad final de cada bloque y la función económica siguen pendientes ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-002 | Primer recorrido reproducible desde caso versionado hasta KPI. | Plan externo, «Fase 1»; especificación, § 8. | Primera capacidad funcional y DEC-006. | Pendiente de decisión antes del desarrollo técnico. El usuario inició el trabajo académico del TFG con el estado del arte el 2026-10-01; ese inicio no confirma todavía el trazador como primera capacidad. Si se confirma, delimitar antes de `SPEC-001` y de implementarlo. |
| ORG-003 | Contrato de intercambio CSV/JSON con identificadores, unidades, procedencia y manifiesto. | Especificación, § 8. | DEC-003 y futura spec propietaria. | Pospuesta hasta definir el trazador, si se confirma; el esquema extenso no está adoptado (usuario, 2026-09-24). |
| ORG-004 | Usar JATO para orientar motor y demanda; solicitar otros datos si existen. | Propuesta, «Selección del caso»; especificación, § 2; declaración de intenciones. | DEC-003. | Reformulada por el usuario el 2026-10-01: se consultará JATO como referencia sobre fabricantes y contexto del sector, sin seleccionar por ello marca o modelo para el motor genérico. Acceso y condiciones de uso siguen pendientes; también la pertinencia de datos JATO para cuantificar la demanda del caso. El criterio alternativo está en ORG-013 ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md)). |
| ORG-005 | Planta hipotética para un único motor: mecanizado y controles de calidad de culata y cigüeñal; componentes comprados, montaje y ensayo final. El bloque motor queda excluido. | Propuesta, «Problema industrial propuesto» y «Alcance»; precisiones del usuario. | DEC-001 y DEC-002. | Confirmada inicialmente el 2026-09-24, delimitada el 2026-09-26 y precisada el 2026-10-01; la [frontera general](../docs/frontera-de-trabajo.md) recoge el alcance vigente: motor genérico sin marca ni modelo comercial. Sus características técnicas, operaciones, rutas y exclusiones adicionales siguen pendientes. |
| ORG-006 | Emplazamiento mediante AHP, rutas compatibles, recursos compartidos con preparaciones, SLP, buffers y manutención híbrida. | Propuesta, «Metodología», §§ 3–5; declaración de intenciones. | DEC-002 y DEC-004. | Parcialmente confirmada: AHP será un bloque previo acotado; capacidad partirá de cálculo nominal y validación mediante simulación de eventos discretos; layout e intralogística usarán alternativas viables con detalle selectivo. Criterios, rutas, métodos y alternativas exactas siguen pendientes ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-007 | Criba en Python/SimPy y contraste detallado en Simio con animación 3D. | Propuesta, «Simulación y evaluación», §§ 5 y 7; declaración de intenciones. | DEC-005 y DEC-006. | Reformulada: Python será la plataforma principal de una simulación de eventos discretos con réplicas Montecarlo y diseño de dominio híbrido; Simio y la animación quedan opcionales. Biblioteca, versiones y alcance implementado siguen pendientes ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-008 | Filtrar por servicio del 95 % de réplicas y después minimizar TCO anual relevante. | Propuesta, «Indicadores y regla de decisión», § 6; declaración de intenciones. | DEC-006. | Parcialmente confirmada: primero se exigirán demanda, continuidad, atención de mantenimiento y viabilidad física; después se compararán coste, superficie, WIP y robustez. El 95 %, el TCO y los demás umbrales no están adoptados ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-009 | Réplicas 30/100, precisión del 5 %, escenarios 80/100/120 %, contraste entre modelos y sensibilidad. | Propuesta, «Simulación y evaluación», §§ 7 y 9; declaración de intenciones. | DEC-006. | Parcialmente confirmada: distribuciones por fenómeno y evidencia, verificación determinista y extrema y revisión visual antes de experimentar. Réplicas, precisión, escenarios, semillas, tolerancias y presupuesto siguen pendientes; no se exige contraste con Simio ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-011 | Usar el trabajo de procesos de 2025 como motivación y evitar trasladar sus parámetros al caso nuevo. | Nota del antecedente, «Mapa de integración»; propuesta, «Antecedente académico». | Contexto y fuentes de la memoria. | Propuesta; contrastar primero el PDF original si se va a citar. |
| ORG-012 | Entregar caso y procedencia, rutas, alternativas, modelos, experimentos, conclusión y guía reproducible. | Propuesta, «Aportación académica y entregables»; especificación, § 10. | DEC-002, DEC-003 y cierre reproducible. | Propuesta; contenido y formato por confirmar. |
| ORG-013 | Si faltan JATO o datos industriales utilizables, construir el caso con fuentes públicas y supuestos explícitos, conservando procedencia y límites. | Propuesta, «Riesgos, procedencia y límites»; especificación, § 2; confirmación del usuario. | DEC-003. | Confirmada como [criterio inicial de datos](../docs/criterio-datos-caso.md) por el usuario el 2026-09-24; fuentes y valores concretos pendientes. |
| ORG-014 | Usar resiliencia ante averías y dimensionamiento físico de buffers como foco experimental provisional dentro del diseño integral. | Declaración de intenciones y revisión con el usuario. | DEC-001, DEC-002, DEC-004 y DEC-006. | Parcialmente confirmada: red sincronizada con detalle selectivo; fallos mediante tiempos hasta fallo y reparación; espera de mantenimiento como KPI y restricción; buffers en puntos candidatos; recuperación por ritmo y cola; calidad y reproceso configurables. Parámetros, umbrales y centralidad definitiva siguen pendientes ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-24). |
| ORG-015 | Incorporar modelos CAD de culata y cigüeñal como fuente de parámetros y geometría para el caso base. | Decisión del usuario, 2026-09-26. | DEC-002, caracterización del producto y hito 3. | Decisión operativa implantada: el recorrido de preparación, modelado por bloques, revisión, extracción y trazabilidad queda definido arriba. Los modelos del caso siguen reservados al hito 3. Python recibirá parámetros derivados; Simio queda condicionado a licencia y utilidad. Los tiempos se justificarán con fuentes o supuestos, no solo con el sólido ([criterio inicial](../docs/criterio-inicial-modelado-evaluacion.md), usuario, 2026-09-26). |
| ORG-016 | Preparar Codex para modelar en una sesión local de Fusion mediante MCP. | Decisión del usuario, 2026-09-26. | Preparación de herramientas; no cambia el contrato metodológico ni inicia el hito 3. | Configuración y servidor local activos; conexión MCP, descubrimiento, edición paramétrica, inspección y exportación temporal verificados. Pendiente únicamente de comprobar la exposición nativa de las herramientas en una sesión nueva de Codex. No se ha necesitado ampliar el conector ni crear una skill o agente; no requiere servicios ni costes adicionales de API. |

Las decisiones DEC pertenecen al
[registro autoral existente](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md).
Las confirmaciones metodológicas se reflejarán en `docs/` con evidencia, y el
[índice de la memoria](../TFG_Memoria/docs/indice_detallado_memoria.md) se
ajustará cuando cambien sus premisas. Ninguna fila en estado propuesta o
pospuesta cierra por sí misma una decisión autoral.
