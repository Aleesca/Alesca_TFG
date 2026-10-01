# Plan operativo de redacción del estado del arte

## Propósito y criterio de trabajo

Este plan organiza la preparación, búsqueda bibliográfica, redacción y revisión
del capítulo 2 de la memoria. Conserva la arquitectura y las funciones
narrativas acordadas en el [índice detallado](../TFG_Memoria/docs/indice_detallado_memoria.md)
y aplica el ciclo de la [metodología de redacción](../TFG_Memoria/docs/metodologia_redaccion.md).
No sustituye esos documentos. El usuario ha confirmado que el TFG comienza con
el trabajo académico del estado del arte y ha ordenado ejecutar este plan.
Este trabajo editorial no inicia por sí
mismo los hitos técnicos ni crea una capacidad funcional.

La prioridad es desarrollar los apartados 2.1–2.4 con profundidad técnica
proporcionada y presentarlos juntos al autor para su revisión. Los apartados
2.5 y 2.6 también se redactarán con fuentes verificadas y con una nota visible
en el PDF: «Borrador sujeto a revisión futura por el autor». Su revisión futura
no depende de completar los resultados del TFG; su formulación podrá cambiar
cuando el autor revise el conjunto del trabajo.

## Flujo de preparación

1. **Preparar cada apartado.** Registrar las preguntas que debe responder, el
   contenido previsto, las necesidades bibliográficas y sus conexiones con los
   apartados anterior y posterior.
2. **Localizar y contrastar fuentes.** Consultar artículos y fuentes técnicas
   de automoción mediante recursos pertinentes, incluidos arXiv, Elsevier e
   IEEE Xplore. Distinguir los preprints de las versiones revisadas o
   publicadas. Consultar el documento completo cuando esté disponible y
   comprobar que respalda la afirmación concreta que se utilizará.
3. **Redactar por apartado.** Aplicar el ciclo común: recoger criterio autoral,
   contrastar el repositorio, cubrir fuentes, diseñar recursos visuales cuando
   aporten valor, redactar y cerrar localmente.
4. **Actualizar registros.** Incorporar las referencias verificadas en
   `TFG_Memoria/refs.bib`; registrar en
   [citas pendientes](../TFG_Memoria/docs/citas_pendientes_redaccion.md) las
   afirmaciones aún sin respaldo y en el [plan de fuentes](../TFG_Memoria/docs/plan_fuentes.md)
   las necesidades bibliográficas todavía abiertas. Actualizar los registros
   de figuras y referencias cruzadas solo cuando el texto los requiera.
5. **Revisar el conjunto.** Al completar 2.1–2.4, releerlos como bloque para
   comprobar progresión, coherencia, transiciones, terminología y repeticiones;
   después presentarlos juntos al autor e integrar sus correcciones.
6. **Compilar y comprobar.** Al incorporar texto, citas o notas visibles,
   compilar la memoria con el procedimiento canónico e inspeccionar el PDF, las
   citas, las referencias y los avisos relevantes.

Si una fuente no está disponible o no sostiene la afirmación prevista, se
registrará esa limitación y se buscará evidencia alternativa. No se completarán
afirmaciones con bibliografía no consultada ni se declararán vacíos de
investigación que la revisión no permita sostener.

## Seguimiento por apartado

Los estados posibles son **pendiente**, **en preparación**, **redactado**,
**revisado internamente** y **revisado con el usuario**. Para 2.5 y 2.6 se
mantendrá además la condición editorial **borrador sujeto a revisión futura**.
Las tareas de búsqueda y redacción se iniciaron el 2026-10-01 por orden del usuario.

### Preparación de los apartados

Las seis unidades parten de la frontera confirmada y de los registros
editoriales, sin datos ni resultados experimentales propios disponibles.

| Apartado | Preguntas y contenido que se contrastarán | Evidencia prevista y criterio de cobertura | Apoyo y transición |
|---|---|---|---|
| 2.1 | ¿Qué cambiaron la producción en serie, la especialización y la automatización en el flujo de motores? | Fuentes históricas institucionales y estudios industriales; conservar únicamente hitos y relaciones documentados. | Relato selectivo hacia la cadena actual; sin cronología decorativa. |
| 2.2 | ¿Qué transformaciones y controles requieren culata, cigüeñal, montaje y ensayo? | Documentación primaria de procesos y estudios; describir posibilidades sin adoptar tiempos o equipos del caso. | Tabla de entradas, recursos y consecuencias de flujo hacia 2.3. |
| 2.3 | ¿Qué distingue capacidad nominal de rendimiento dinámico y cómo se comprueba el modelo? | Fundamentos de colas y simulación, verificación, validación y análisis de salidas. | Ecuaciones con supuestos explícitos; puente hacia los estudios de 2.4. |
| 2.4 | ¿Qué permiten decidir los enfoques y qué evidencia limita su transferencia? | Artículos consultados; comparar problema, decisiones, datos, validación, ventajas, límites y madurez. | Comparación argumentada que alimenta la matriz de 2.5. |
| 2.5 | ¿Qué necesidades cubren los trabajos consultados y cuáles dependen de datos propios? | Síntesis de 2.1–2.4; sin atribuir exhaustividad o vacíos universales. | Matriz comparativa y nota visible de borrador. |
| 2.6 | ¿Cómo encaja la frontera confirmada con los métodos revisados? | Decisiones autorales versionadas y literatura; distinguir confirmaciones, foco provisional y preguntas abiertas. | Posicionamiento hacia metodología, con nota visible de borrador. |

La necesidad previa de cada búsqueda y su resolución se registran en el
[plan de fuentes](../TFG_Memoria/docs/plan_fuentes.md).

| Apartado | Tareas y dependencias | Entregable | Criterio de aceptación | Estado actual |
|---|---|---|---|---|
| **2.1 Origen y evolución de la fabricación de motores** | Seleccionar hitos productivos pertinentes y documentar con fuentes sus causas, cambios en procesos y recursos, efectos sobre capacidad o distribución y límites persistentes. No requiere fijar una historia general del automóvil. | Relato histórico selectivo que explique el contexto productivo actual. | Hitos, fechas y relaciones causales cuentan con fuentes verificadas; el detalle sirve a la cuestión de planta estudiada. | Revisado internamente; revisión con el usuario pendiente |
| **2.2 Tecnologías actuales de fabricación y montaje de motores** | Revisar la cadena pertinente a la frontera acordada: piezas en bruto cuando corresponda, mecanizado y calidad de culata y cigüeñal, componentes comprados, montaje y ensayo final. Explicar recursos, tecnologías y consecuencias potenciales para capacidad y flujo. | Descripción técnica estructurada de la cadena y las tecnologías pertinentes. | Las prácticas descritas tienen respaldo; la selección de equipos, rutas y parámetros propios del caso permanece en metodología. | Revisado internamente; revisión con el usuario pendiente |
| **2.3 Diseño y evaluación de la planta de motorización** | Fundamentar demanda y capacidad nominal, cuellos de botella, layout, distancias, intralogística, buffers, variabilidad, averías, mantenimiento y simulación de eventos discretos; incluir verificación, validación y análisis de salidas. | Marco técnico de los conceptos y métodos necesarios para comprender las decisiones del TFG. | Cada concepto o ecuación apoya una decisión, supuesto, comprobación o indicador pertinente; se distingue el cálculo nominal de la evaluación dinámica. | Revisado internamente; revisión con el usuario pendiente |
| **2.4 Enfoques actuales para el diseño y simulación de plantas** | Comparar estudios pertinentes según problema y escala, decisiones, datos, validación, ventajas, límites y madurez. Incorporar líneas contemporáneas adicionales solo cuando la revisión sustente su pertinencia. | Comparación argumentada de los enfoques aplicables al problema. | La comparación usa criterios coherentes y evidencia consultada; distingue práctica consolidada de propuesta emergente. | Revisado internamente; revisión con el usuario pendiente |
| **2.5 Síntesis crítica de la literatura** | Integrar los apartados anteriores; comparar dimensiones pertinentes con una matriz si facilita la lectura; determinar qué necesidades cubre la literatura y bajo qué condiciones, sin extrapolar vacíos. | Síntesis argumentada y trazable a los trabajos revisados. | Cada valoración se apoya en la revisión; el texto se identifica en el PDF como borrador sujeto a revisión futura. | Redactado y revisado internamente; borrador sujeto a revisión futura |
| **2.6 Posicionamiento del trabajo** | Derivar de la síntesis el alcance del TFG, su enfoque y límites; distinguir decisiones confirmadas, orientaciones provisionales y cuestiones abiertas. No atribuir resultados o aportaciones demostradas antes de obtenerlos. | Texto articulado que posiciona el TFG frente a la literatura revisada. | El posicionamiento concuerda con el alcance confirmado y la evidencia bibliográfica; el PDF indica que es un borrador sujeto a revisión futura. | Redactado y revisado internamente; borrador sujeto a revisión futura |

Los seis apartados están redactados a 2026-10-01. 2.1–2.4 han pasado la revisión
interna como bloque y se presentan juntos al autor; no se consideran revisados
con el usuario hasta recibir e integrar sus observaciones. 2.5–2.6 conservan
su nota visible de borrador, con cuestiones abiertas en el registro editorial.
La consulta y los límites de cada fuente constan en el plan de fuentes.

## Integración editorial

- La arquitectura, los títulos y las etiquetas LaTeX siguen siendo los del
  índice detallado y de `sections/02_estado_arte.tex`.
- El [plan de fuentes](../TFG_Memoria/docs/plan_fuentes.md) conserva las
  necesidades por tema; este plan coordina su resolución con las tareas de
  redacción sin reemplazarlo.
- El [registro de criterios editoriales](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md)
  recoge la revisión conjunta de 2.1–2.4 y el carácter revisable de 2.5–2.6.
- Las citas aplican el estilo IEEE establecido y solo se activará la bibliografía
  cuando existan entradas reales, consultadas y citadas en el texto.
- La fotografía operativa y los próximos pasos se sincronizan en
  [`ESTADO.md`](../ESTADO.md) cuando cambie el estado de este trabajo.

## Relación con las especificaciones funcionales

El comienzo del TFG con la redacción académica no requiere una spec funcional:
el capítulo no introduce una capacidad observable de software. Antes del primer
desarrollo técnico queda pendiente decidir si el trazador reproducible desde un
caso versionado hasta sus KPI será la primera capacidad. Si el usuario confirma
ese alcance, se delimitará y especificará conforme al
[catálogo](../specs/ESPECIFICACION.md) antes de implementar código. No se crea
`SPEC-001` como parte de este plan editorial.

## Criterios de cierre

- Cada apartado cumple su función narrativa y diferencia conocimiento externo,
  decisiones propias, inferencias y cuestiones pendientes.
- Toda afirmación bibliográfica relevante tiene una fuente consultada que la
  respalda o permanece identificada como pendiente de evidencia.
- Los apartados 2.1–2.4 se revisan internamente como conjunto y se presentan al
  autor en un único bloque para su revisión.
- Los apartados 2.5–2.6 contienen texto articulado, una indicación visible de
  borrador en el PDF y sus cuestiones abiertas registradas.
- La memoria compila y el PDF se inspecciona después de incorporar el contenido.

## Verificación de la entrega inicial

El 2026-10-01 se compiló desde `TFG_Memoria/` con
`latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`. La compilación
finalizó correctamente y los registros de LaTeX y BibTeX no presentan
advertencias, citas o referencias sin resolver ni desbordamientos. Las 22
entradas bibliográficas están citadas; no se usa `\nocite{*}`.

Se inspeccionó visualmente el PDF de 34 páginas, incluidos índices, glosarios,
ecuaciones, tablas y bibliografía. El capítulo 2 ocupa las páginas arábigas
3–16; 2.1–2.4 se presentan en 3–13, y los borradores 2.5–2.6 en 14–16. Se
comprobaron las dos notas visibles de borrador y la legibilidad de ambas tablas.
El diff se revisó y `git diff --check` no detectó errores de formato. El PDF y
los auxiliares permanecen excluidos de Git; las fuentes editables y los
registros son la entrega versionable. La revisión conjunta con el autor sigue
pendiente.

## Registro de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-10-01 | Creación del plan operativo para redactar y revisar el estado del arte. | Organizar los seis apartados ya definidos, priorizar 2.1–2.4 y conservar 2.5–2.6 como borradores sujetos a revisión futura. |
| 2026-10-01 | Se registra el inicio académico del TFG con el trabajo del estado del arte y la decisión funcional pendiente antes del desarrollo técnico. | Precisar la relación entre la redacción de la memoria y la futura decisión sobre `SPEC-001`. |
| 2026-10-01 | Ejecución de la preparación, búsqueda dirigida y redacción de 2.1–2.6; revisión interna de 2.1–2.4 y presentación conjunta al autor. Bibliografía, tablas, ecuaciones y glosarios incorporados; 2.5–2.6 mantienen nota de borrador. | Cumplir la orden de implementar el plan, conservando trazabilidad de las fuentes y sin dar por realizada la revisión del usuario ni iniciar desarrollo técnico. |
