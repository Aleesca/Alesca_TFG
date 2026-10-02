# Plan de refinamiento del estado del arte

Ejecución original: **2026-10-01**, completada y cerrada por instrucción del autor.
Revisión estilística complementaria: **ejecutada y verificada el 2026-10-02**.

## Propósito y punto de partida

Refinar el capítulo 2 ya redactado para que presente el conocimiento y los
enfoques de la literatura con una redacción natural, sin desarrollar las
decisiones metodológicas propias. Este plan recoge las observaciones del autor
y las sugerencias aceptadas durante la revisión. Se conserva 2.5 para explicar
el encaje del trabajo con la literatura, separándolo de las elecciones del caso.

El punto de partida de la primera ejecución fue el contenido de
[`02_estado_arte.tex`](../TFG_Memoria/sections/02_estado_arte.tex): apartados
2.1–2.4 revisados internamente, 2.5 con nota visible de borrador, tabla 2.1
(`tab:cadena-motorizacion`), siete ecuaciones y 22 referencias citadas. La
síntesis crítica y su tabla comparativa ya se retiraron por decisión anterior.

El [plan inicial de redacción](redaccion-estado-del-arte.md) conserva el registro
de preparación, búsqueda y entrega del capítulo. Este archivo independiente
organiza únicamente el refinamiento del texto existente; no reinicia la
redacción ni reemplaza los registros editoriales. El autor ha precisado que
quiere retirar las decisiones personales del texto, no el apartado 2.5,
«Posicionamiento del trabajo». En el cierre posterior el autor confirmó que
no quedaba revisión suya pendiente y se retiró la nota de borrador.

La petición inicial se limitó a preparar el plan. Después, el autor ordenó
su implementación: la memoria, la bibliografía y el PDF incorporan ya los
cambios, con evidencia de cierre registrada abajo. Este trabajo es editorial
y no introduce una capacidad funcional ni crea `SPEC-001`.

## Decisiones confirmadas

- Conservar 2.5, «Posicionamiento del trabajo», y refinarlo para explicar su
  relación con los enfoques revisados. Mantener la estructura 2.1–2.5 y la
  función bibliográfica de 2.5. La nota de borrador se retira por la
  instrucción posterior del autor, que cierra la revisión pendiente.
- Centrar el estado del arte en tecnologías, métodos, resultados ajenos y
  límites de la evidencia. Los objetivos y el alcance se presentan en
  introducción; las elecciones del caso y el protocolo, en metodología.
- Sustituir expresiones como «este TFG» y «la fuente consultada» cuando
  interrumpan la explicación, conservando la atribución bibliográfica.
- Revisar la coherencia de la tabla 2.1 con 2.2 y reformular las instrucciones
  de diseño como implicaciones para la capacidad y el flujo.
- Introducir cada sigla en su primera aparición en el cuerpo con el término
  español y, entre paréntesis, la sigla y el nombre inglés en cursiva. En las
  menciones posteriores se usará únicamente la sigla.
- Simplificar y explicar con ejemplos el comienzo de 2.3.5.
- Reformular la valoración de 2.4.1 para describir la aportación del estudio y
  el límite de su evaluación ante averías e interrupciones.
- Sustituir el respaldo actual de la ley de Little por una fuente más reciente
  y accesible, comprobando que sostiene la formulación y sus condiciones.

## Cambios previstos

### 1. Separar las decisiones propias y refinar el posicionamiento

Conservar en `02_estado_arte.tex` el apartado 2.5, su etiqueta
`subsec:posicionamiento-trabajo`. La nota de borrador, conservada durante la
primera ejecución, se retira en el cierre solicitado por el autor. Revisar su
texto para explicar de forma breve qué relación tiene el problema estudiado con los
enfoques de la literatura y qué límites de esa evidencia son relevantes. Evitar
afirmaciones de novedad o contribución demostrada sin respaldo.

Examinar 2.1–2.5 para localizar anticipaciones sobre la planta hipotética, la
herramienta elegida, el nivel de detalle, las alternativas, los parámetros,
los umbrales, la contribución esperada y los pendientes del proyecto. Para cada
pasaje, distinguir el fundamento general que debe conservarse de la elección
propia que debe salir del capítulo.

En 2.5 puede conservarse la referencia mínima al problema y al alcance que sea
necesaria para comprender ese encaje. Retirar el inventario de decisiones
confirmadas, preferencias personales, herramientas, protocolo, parámetros y
cuestiones por resolver; no repetir los objetivos ni desarrollar la metodología.
Revisar su conexión con `subsec:sistema-productivo` según la función narrativa
final, conservando las etiquetas necesarias.

Las decisiones ya confirmadas se conservarán en sus documentos propietarios.
Si falta su futura ubicación narrativa, registrarla en
[`referencias_cruzadas_pendientes.md`](../TFG_Memoria/docs/referencias_cruzadas_pendientes.md)
como tarea editorial para introducción o metodología. No copiar íntegramente
2.5 a otro capítulo ni desarrollar ahora los esqueletos de esos capítulos.

**Aceptación:** 2.5 sigue presente y explica el posicionamiento bibliográfico;
el capítulo no contiene un inventario de decisiones personales ni planificación
del caso; conserva los fundamentos técnicos y las decisiones confirmadas
siguen siendo localizables en sus documentos propietarios.

### 2. Mejorar la naturalidad y la progresión de 2.1–2.5

Revisar cada párrafo para que explique una idea concreta: proceso, método,
hallazgo o limitación. Sustituir las referencias vagas al documento por el
contenido técnico o por el autor o entidad cuando su identificación aporte
valor. Por ejemplo, el pasaje «La fuente consultada describe el ensayo en
frío…» de 2.2.4 deberá explicar directamente el ensayo y mantener su cita.

Eliminar repeticiones sobre lo que todavía no se ha seleccionado, implementado
o validado en el TFG. Conservar las condiciones de aplicación y las cautelas
que delimitan realmente un resultado ajeno, una ecuación o una inferencia.
Las limitaciones de consulta seguirán explícitas donde afecten al alcance de
una afirmación y detalladas en el plan de fuentes.

Revisar las introducciones y transiciones de 2.1, 2.2, 2.3, 2.4 y 2.5, además de
los pasajes sobre representación mediante eventos discretos, búsqueda apoyada
en simulación y gemelos digitales que anticipan elecciones de la planta
hipotética. Mantener la secuencia evolución, tecnologías, fundamentos,
enfoques contemporáneos y posicionamiento.

**Aceptación:** las atribuciones son identificables, las frases expresan
relaciones técnicas claras y las transiciones conectan la revisión con el
posicionamiento sin advertencias repetidas sobre el futuro trabajo.

### 3. Contrastar y reformular la tabla 2.1

Revisar las seis filas de `tab:cadena-motorizacion` frente a los párrafos de
2.2 y las fuentes citadas en cada fila. Comprobar correspondencia entre etapa,
transformación, recurso y efecto sobre el flujo. El diagnóstico inicial es
que la tabla coincide con los procesos descritos, pero su última columna
está formulada como instrucciones para diseñar el caso.

Cambiar «Cuestión para el diseño de planta» por «Implicaciones para la
capacidad y el flujo» y transformar verbos como «agrupar», «asignar» y
«sincronizar» en explicaciones de dependencias y efectos. Por ejemplo, el
montaje depende de la disponibilidad simultánea de componentes y subconjuntos.
Ajustar también el título y el párrafo que introduce la tabla.

Conservar la diferencia entre operaciones documentadas e interpretación de
ingeniería. Evitar presentar las culatas fundidas, los cigüeñales forjados,
los controles o los ensayos en frío y caliente como una ruta obligatoria o
universal. Evaluar si limpieza y control necesitan filas separadas para
explicar recursos distintos, sin añadir etapas no sustentadas.

**Aceptación:** cada fila tiene respaldo y concuerda con el texto; la última
columna describe efectos generales; la tabla sigue siendo una síntesis de
2.2, con su etiqueta estable y sin recuperar la tabla comparativa retirada.

### 4. Unificar el uso de siglas

Revisar la primera aparición de CNC, WIP, DES, AGV y RTLS en el cuerpo de la
memoria. Presentar el término español seguido de un paréntesis que incluya la
sigla y el nombre inglés en cursiva, por ejemplo:
«trabajo en curso (WIP, *work in process*)». La cursiva se aplicará solo al
nombre inglés. En las menciones posteriores del concepto se usará únicamente
la sigla, sin repetir el término desarrollado ni su traducción. La primera
aparición se determina para el cuerpo completo, sin reiniciar la definición
en cada apartado.

Conservar las definiciones completas en
[`00_abreviaturas.tex`](../TFG_Memoria/sections/00_abreviaturas.tex) y los
destinos `primera:CNC`, `primera:WIP`, `primera:DES`, `primera:AGV` y
`primera:RTLS` para que sus enlaces sigan funcionando. Aplicar el mismo
criterio a las siglas que aparezcan durante el refinamiento.

**Aceptación:** cada sigla se introduce una vez en el cuerpo con el término
español y el nombre inglés en cursiva entre paréntesis; las menciones
posteriores usan solo la sigla; la lista conserva sus definiciones y los
enlaces apuntan a la primera aparición correspondiente.

### 5. Explicar mejor el inicio de 2.3.5

Separar el primer párrafo actual en ideas breves. Empezar por verificación y
validación antes de enumerar las categorías de Sargent. Ilustrar la primera
con precedencias, conservación de materiales o capacidad de buffers; explicar
la segunda mediante el contraste con datos o referencias pertinentes para
el uso del modelo.

Tratar después la adecuación de los datos y el alcance de la validación que
permite la evidencia. Formular la falta de datos observados como una
limitación general de validación empírica, sin anticipar el protocolo del TFG.
Conectar estos conceptos con el análisis de salidas: réplicas, variación e
incertidumbre de los indicadores.

Conservar las distinciones entre experimentos terminantes y régimen
permanente, las condiciones de los intervalos y la diferencia entre réplicas
independientes y observaciones correlacionadas. Las ecuaciones y las citas
se ajustarán solo donde la nueva exposición lo necesite.

**Aceptación:** el lector puede distinguir qué comprueba cada actividad y
entender un ejemplo; el comienzo no acumula clasificación, definiciones y
limitaciones en un solo párrafo; no se presenta ninguna comprobación futura
como ya realizada.

### 6. Reformular la valoración de 2.4.1

Sustituir «Para este TFG, el interés reside en el procedimiento de comparación;
la ausencia de averías impide utilizarlo como prueba suficiente de resiliencia»
por una valoración centrada en el estudio de Mohanavelu y colaboradores:
comparación de configuraciones de recursos y espacio mediante simulación,
evaluada en condiciones operativas normales.

Precisar que las averías y otras interrupciones no se incorporan al modelo,
por lo que sus resultados no evalúan la recuperación ante esos eventos. No
confundir esa exclusión con la demostración de que la línea no sufre averías.
Mantener la diferencia entre mejoras simuladas y mejoras comprobadas después
de una implantación real.

La revisión se apoyará en las secciones 5.1 y 6 del
[artículo original](https://link.springer.com/article/10.1007/s00170-025-15554-3).

**Aceptación:** el párrafo identifica una aportación y su límite con lenguaje
directo, respaldo bibliográfico y sin trasladar la valoración al plan del TFG.

### 7. Actualizar el respaldo de la ley de Little

La entrada `little1961queue` corresponde al artículo de 1961
*A Proof for the Queuing Formula*, del que solo consta consultado el resumen.
Su antigüedad no invalida la relación; el cambio busca una explicación
accesible y un respaldo consultable de sus condiciones.

La candidata localizada es Mor Harchol-Balter, *Introduction to Probability
for Computing*, Cambridge University Press, indicada preliminarmente como
2024 por la web de la autora. El contraste de ejecución confirma 2023 como año
de la edición editorial y registra el PDF de autora fechado en 2024. La
[web de la autora](https://www.cs.cmu.edu/~harchol/Probability/book.html)
ofrece el PDF; el
[capítulo 27](https://www.cs.cmu.edu/~harchol/Probability/chapters/chpt27.pdf),
apartados 27.7–27.10, explica la ley, su intuición, su formulación y su
demostración. La revisión preliminar ha comprobado ese contenido; la ejecución
deberá contrastarlo con todas las afirmaciones del párrafo y sus cautelas.

Verificar los metadatos y la localización exacta del contenido empleado,
incorporar la referencia en `refs.bib` con el estilo IEEE y sustituir la cita
que respalda `eq:ley-little`. Mantener consistencia entre población, frontera,
tasa y tiempo de permanencia, y las cautelas sobre horizontes finitos.
La orientación informática del libro no se usará para atribuir parámetros o
resultados a una planta de motores.

Si la candidata no respalda algún matiz, consultar evidencia complementaria
accesible antes de cerrar ese pasaje. Revisar las entradas que queden sin citar
tras esta sustitución y la depuración de las decisiones propias. Conservar en
el plan de fuentes la trazabilidad de la referencia anterior y el motivo de
la sustitución. No
renovar indiscriminadamente referencias históricas o fundacionales por su edad.

**Aceptación:** las afirmaciones sobre la ley tienen respaldo efectivamente
consultado; la nueva entrada es verificable y citada; los límites de consulta
ya no se describen como los del resumen de 1961; no hay referencias huérfanas.

## Secuencia de ejecución y seguimiento

La ejecución seguirá este orden para evitar revisar dos veces los mismos
pasajes. Los bloques están ejecutados y verificados el 2026-10-01; la revisión
autoral queda cerrada por instrucción posterior del mismo día.

| Bloque | Trabajo | Dependencia | Estado |
|---|---|---|---|
| A | Separar decisiones propias y refinar 2.5 conservando el apartado (cambio 1). | Partir del texto y de los cambios Git existentes. | Completado |
| B | Contrastar las fuentes de la tabla, Little y 2.4.1 (cambios 3, 6 y 7). | Identificar las afirmaciones que seguirán en el capítulo. | Completado |
| C | Refinar redacción, tabla, siglas, 2.3.5 y 2.4.1 (cambios 2–6); integrar la nueva cita. | A y respaldo del bloque B. | Completado |
| D | Sincronizar registros y revisar coherencia global. | Texto y citas refinados. | Completado |
| E | Compilar, inspeccionar el PDF y presentar el bloque revisado. | D y comprobaciones editoriales. | Completado |

## Archivos afectados y sincronización

| Archivo | Actualización prevista durante la ejecución |
|---|---|
| [`sections/02_estado_arte.tex`](../TFG_Memoria/sections/02_estado_arte.tex) | Separar decisiones propias, refinar 2.5 y aplicar las reformulaciones, la revisión de la tabla y el uso de siglas y citas. |
| [`refs.bib`](../TFG_Memoria/refs.bib) | Incorporar el respaldo consultado de Little y revisar las referencias que pierdan su cita. |
| [`preamble.sty`](../TFG_Memoria/preamble.sty) | Ajustar el separador de citas múltiples al formato IEEE y unificar la sangría de primera línea, también tras títulos. |
| [`sections/00_abreviaturas.tex`](../TFG_Memoria/sections/00_abreviaturas.tex) | Comprobar definiciones y enlaces; editar únicamente si se detecta una inconsistencia. |
| [`docs/indice_detallado_memoria.md`](../TFG_Memoria/docs/indice_detallado_memoria.md) | Mantener la estructura 2.1–2.5 y comprobar la función narrativa del posicionamiento refinado. |
| [`docs/criterios_redaccion_y_decisiones.md`](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md) | Registrar la aplicación de las decisiones confirmadas y el estado real de revisión. |
| [`docs/plan_fuentes.md`](../TFG_Memoria/docs/plan_fuentes.md) | Actualizar cobertura, metadatos, localización y límites de consulta, incluido el respaldo pertinente para 2.5. |
| [`docs/citas_pendientes_redaccion.md`](../TFG_Memoria/docs/citas_pendientes_redaccion.md) | Revisar los destinos de las necesidades abiertas según el texto refinado; mantener las limitaciones de Choi y Kritzinger. |
| [`docs/plan_figuras_diagramas.md`](../TFG_Memoria/docs/plan_figuras_diagramas.md) | Actualizar intención, título, alcance y verificación de la tabla 2.1. |
| [`docs/referencias_cruzadas_pendientes.md`](../TFG_Memoria/docs/referencias_cruzadas_pendientes.md) | Comprobar las conexiones del posicionamiento y registrar las ubicaciones narrativas de decisiones propias que sigan pendientes. |
| [`ESTADO.md`](../ESTADO.md) | Reflejar cambios realmente aplicados, verificación y siguientes pasos. |
| Este plan | Actualizar el seguimiento y la evidencia de cierre. |

El plan inicial permanece como registro de la entrega anterior; el seguimiento
del refinamiento se mantiene en este archivo. No se modifican los criterios
técnicos confirmados ni se desarrollan capítulos nuevos como parte de esta
revisión. Los auxiliares y el PDF se regeneran, no se editan manualmente.

## Comprobaciones de cierre

1. Releer 2.1–2.5 como bloque: función de cada apartado, progresión,
   atribuciones, nivel de detalle, repeticiones y separación respecto a
   introducción y metodología.
2. Comprobar que 2.5 conserva su título y etiqueta, sin nota de borrador tras
   el cierre autoral, y explica
   el encaje con la literatura. Comprobar la presentación bilingüe de cada
   sigla en su primera aparición y el uso exclusivo de la sigla después.
   Revisar la ausencia de inventarios de decisiones personales y anticipaciones
   metodológicas propias. Las búsquedas de texto sirven de apoyo a la lectura,
   no sustituyen la revisión contextual.
3. Contrastar cada fila de la tabla y cada afirmación modificada con su fuente;
   revisar símbolos, hipótesis, unidades y citas alrededor de las ecuaciones.
4. Compilar desde `TFG_Memoria/` con
   `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`. Resolver
   errores, advertencias relevantes, citas o referencias sin resolver y
   desbordamientos.
5. La primera ejecución incluyó inspección del PDF y registro de paginación.
   Para la corrección posterior de sangría y cierre, el autor indica
   expresamente que no se inspeccione el PDF; se verifican las fuentes y
   los registros de compilación.
6. Revisar el diff completo y ejecutar `git diff --check`, preservando el
   trabajo previo y sin versionar auxiliares ni realizar commits no pedidos.
7. Registrar los cambios y los límites de evidencia. La revisión autoral del
   texto resultante queda cerrada por instrucción expresa posterior a la
   ejecución; no se conserva una tarea de revisión del usuario.

## Registro de decisiones

| Fecha | Decisión | Evidencia y alcance |
|---|---|---|
| 2026-10-01 | Conservar 2.5 y retirar las decisiones personales del estado del arte; aceptar las sugerencias de enfoque, naturalidad, tabla, siglas, 2.3.5, 2.4.1 y bibliografía. | Aclaración expresa del autor durante la preparación del plan: se conserva el posicionamiento; cambios en la memoria pendientes. |
| 2026-10-01 | Preparar un plan independiente en `plans/`. | Petición expresa del autor; se crea este documento y se sincronizan la fotografía operativa y los criterios, sin ejecutar el refinamiento. |
| 2026-10-01 | Introducir las siglas con el nombre inglés en cursiva entre paréntesis en su primera aparición y usar solo la sigla después. | Aclaración expresa del autor; sustituye el criterio anterior de reservar las expansiones inglesas a la lista de abreviaturas. Aplicación en la memoria completada durante la ejecución posterior. |
| 2026-10-01 | Ejecutar el plan de refinamiento. | Orden expresa del autor «implemente refinamiento-estado-del-arte.md»; cambios aplicados y comprobados, sin aprobación implícita del texto resultante. |
| 2026-10-01 | Cerrar la revisión autoral y unificar la sangría de primera línea en todos los párrafos. | El autor confirma «no hay nada pendiente de revisar por el user ejecute» y solicita uniformidad de la sangría; se retira la nota de borrador. Después indica «no inspecciones pdf»: la verificación de esta corrección se limita a fuentes y compilación. |
| 2026-10-01 | Mostrar solo el número de referencia en las citas del estado del arte. | El autor solicita sustituir citas como «[17, sec. 5.1]» por «[17]». Se retiran los cuatro localizadores de sección de las citas de Harchol-Balter y Mohanavelu; su trazabilidad permanece en el plan de fuentes. |
| 2026-10-01 | Unificar las menciones de autoría múltiple mediante el primer apellido y *et al.* en cursiva. | El autor solicita la convención habitual frente a «y colaboradores». Se contrasta el criterio IEEE y la escritura de latinismos en español; se ajustan Mohanavelu, Choi, Pekarčíková, Kritzinger y Urnauer, todos con tres o más autores en `refs.bib`. |

## Evidencia de la primera ejecución — 2026-10-01

- **A:** 2.5 conserva título, etiqueta y nota de borrador. Sus tres párrafos
  relacionan el problema con recursos y manutención, DES y buffers y límites
  de la evidencia; se retiran herramientas, parámetros, protocolo y tareas
  pendientes. Las decisiones siguen en sus documentos propietarios y sus
  ubicaciones narrativas se registran en referencias cruzadas.
- **B:** se reconsultan las fuentes de cada fila de la tabla, las secciones 5.1
  y 6 de Mohanavelu y 27.7–27.10 de Harchol-Balter (pp. 521–527). El plan de
  fuentes registra localización, límites y la diferencia entre la edición
  editorial de 2023 y el PDF de autora fechado en 2024.
- **C:** se reformulan transiciones y anticipaciones propias; la tabla pasa
  de seis a siete filas al separar limpieza y control. Se mantienen los cinco
  destinos de siglas, con WIP introducido en 2.2.4 y uso posterior exclusivo
  de las siglas. 2.3.5 distingue verificación y validación con ejemplos antes
  de explicar las categorías de Sargent y el análisis de salidas. 2.4.1
  diferencia la comparación en operación normal, la exclusión de averías y
  la implantación pendiente. Little conserva ecuación y frontera consistente,
  con exposición y demostración consultadas y cautela para observaciones finitas.
- **D:** se sincronizan índice, criterios, fuentes, citas, tabla, referencias
  narrativas y `ESTADO.md`. Se sustituye `little1961queue` por
  `harchol2023probability`, conservando la referencia anterior en el plan de
  fuentes. La URL de Sandvik se actualiza tras su redirección. La bibliografía
  contiene 22 entradas y todas están citadas; no hay referencias huérfanas.
- **E:** compilación canónica con
  `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`, desde
  `TFG_Memoria/`, sin errores ni advertencias, citas o referencias sin resolver
  ni desbordamientos. PDF resultante: **33 páginas**, con el capítulo 2 en las
  páginas arábigas **3–15**, tabla 2.1 en **7**, 2.3.5 en **11–12**, 2.4.1 en
  **12**, 2.5 en **14–15** y bibliografía en **19–21**. Se inspeccionan las
  páginas renderizadas, los índices, las ecuaciones y la bibliografía y se
  comprueban los cinco enlaces de abreviaturas. Se ajusta el separador de
  citas múltiples para mostrar `[1], [2]` conforme al criterio vigente.

Se revisa el diff completo y se ejecuta `git diff --check`. Se conserva el
trabajo previo, incluida la retirada de la síntesis crítica, y el plan inicial
no se modifica durante esta ejecución. Los auxiliares y el PDF permanecen
excluidos de Git; no se realizan commits. En aquella entrega el capítulo se
presentó para revisión; la instrucción posterior del autor cierra esa tarea.
Choi y Kritzinger mantienen sus límites de
consulta; ampliar sus valoraciones sigue pendiente de sus textos completos.

## Verificación del cierre y de la sangría — 2026-10-01

Se retira la nota de borrador de 2.5 y se sincroniza el cierre de la revisión
autoral en el plan inicial, el índice, los criterios y `ESTADO.md`. El autor
precisa que la sangría afecta únicamente a la primera línea de cada párrafo
del texto normal. Se conserva el valor de 0,5 cm de `\parindent`, se activa
`indentafter` en `titlesec` y se elimina la supresión explícita de sangría
en el párrafo de la declaración de IA. Los títulos mantienen su formato.

La compilación canónica finaliza correctamente y genera 33 páginas según
el registro de LaTeX, sin errores, advertencias, referencias sin resolver ni
desbordamientos. Se revisan las fuentes y el diff; `git diff --check` pasa.
Por instrucción expresa del autor no se inspecciona el PDF en esta corrección.
No queda una tarea de revisión del usuario asociada al refinamiento.

## Revisión estilística complementaria — 2026-10-02

### Motivo y diagnóstico

El autor señala que algunas partes del estado del arte suenan contractuales y
fragmentadas, con términos que parecen elegidos como etiquetas aisladas y
advertencias que interrumpen la explicación. Las notas de
[`Errores-redaccion_EA.md`](../Errores-redaccion_EA.md) sirven como ejemplos de
un problema que debe comprobarse en el capítulo completo.

El diagnóstico editorial que orienta esta revisión es que los criterios
vigentes explican con detalle cómo respaldar afirmaciones y delimitar la
evidencia, pero dejan implícito cómo enlazar las ideas para que la prosa avance
con naturalidad. La naturalidad aparece como una meta general y no como parte
explícita del cierre editorial. Esto puede favorecer que las cautelas se
formulen por separado y que una precisión válida termine sonando repetitiva.

### Alcance y criterio de revisión

Revisar 2.1–2.5 como una unidad, incluidas la tabla de procesos, sus pies y las
notas que forman parte de los diagramas. Se mantiene la estructura existente y
el tono académico fluido acordado con el autor.

La edición puede unir, reordenar o quitar frases y párrafos redundantes.
Conservará los hechos, relaciones técnicas, ecuaciones, citas y condiciones que
el lector necesita para interpretar correctamente cada explicación. Las
limitaciones pertinentes se integrarán junto al concepto o resultado al que
afectan. Los rótulos breves conservarán la función que cumplen en las figuras.
Las afirmaciones se contrastarán con las fuentes antes de cambiar su sentido.

### Localización de las observaciones y contenido conservado

Las notas del autor se han contrastado con los pasajes reales, incluidas las
frases incompletas o transcritas con pequeñas diferencias. Se conserva intacto
`Errores-redaccion_EA.md` como entrada autoral.

| Observación | Localización | Información conservada en la revisión |
|---|---|---|
| Alcance de la selección y número de máquinas. | Inicio de 2.1 y 2.1.1. | Revisión dirigida, sin demostración de un vacío general; capacidad ligada a operaciones, conexiones y producto. |
| Alcance de la documentación comercial. | Introducción de 2.2. | Soluciones técnicas documentadas y prestaciones ligadas a sus condiciones de aplicación. |
| Geometría interior repetida en texto y figura. | 2.2.1 y nota de FIG-002. | Dos caras del mismo componente, sin escala, con guías y trazado interno fuera de las vistas. La nota se concentra en la figura. |
| Programación, precedencias y sujeciones. | Final de 2.2.1. | Orden de operaciones, orientaciones, amarre, carga y descarga vinculados a la agrupación y ocupación del recurso. |
| Tratamientos y tiempos genéricos del cigüeñal. | 2.2.2. | Ruta dependiente de la aplicación y ciclo dependiente de operaciones, geometría y sujeción. |
| Medición y cola independiente. | 2.2.2 y tabla 2.1. | Medición durante el rectificado frente a inspección independiente, con carga y transferencias distintas. |
| Limpieza como fragmento aislado. | 2.2.3 y tabla 2.1. | Operaciones, ciclos y recursos de limpieza que condicionan la liberación de piezas. |
| Detección y tasas de defectos. | 2.2.3. | Trazabilidad y destinos de aceptación, rechazo o reparación; cuantificación ligada a registros de producción. |
| Ruta universal en la tabla. | 2.2.4 y tabla 2.1. | Siete filas de posibilidades documentadas e implicaciones de ingeniería, con citas y atribución. |
| Takt, visitas, preparaciones, arranque y vaciado. | 2.3.1. | Demanda y tiempo programado, significado de $D_i$, capacidad ideal, condiciones excluidas y diferencia respecto a unidades terminadas. |

La lectura se extendió a 2.3.2–2.5 y a los demás pies y diagramas: transporte,
Little, disponibilidad, variabilidad, verificación, validación, réplicas,
comparación de estudios y posicionamiento. Se mantienen sus condiciones y
límites; se condensan las advertencias repetidas de FIG-007 y FIG-008 y se
reformula el comentario de FIG-006 para describir su ejemplo simbólico.

### Ajustes previstos para el workflow académico

Al ejecutar la revisión, registrar el diagnóstico y el criterio común en
`TFG_Memoria/docs/criterios_redaccion_y_decisiones.md`, que será la referencia
editorial del capítulo. Actualizar la skill académica y su guía para explicar
que una exposición técnica puede mantener cautelas rigurosas y, a la vez,
desarrollar sus ideas en párrafos conectados y centrados en lo que el lector
necesita entender. Incorporar a la metodología una lectura final de continuidad
y claridad. Las instrucciones locales de `TFG_Memoria/AGENTS.md` apuntarán a
ese criterio, sin copiarlo.

El diagnóstico describe el efecto editorial observado en este capítulo; no
establece una lista general de palabras prohibidas ni una regla mecánica de
longitud. Los ejemplos antes/después se limitarán a pasajes representativos y
explicarán la relación entre claridad, evidencia y continuidad.

### Secuencia y aceptación

1. Localizar las observaciones en sus párrafos, tabla o figura y anotar qué
   información debe conservar cada pasaje.
2. Revisar el capítulo completo y contrastar las afirmaciones modificadas con
   sus fuentes, ecuaciones y registros editoriales.
3. Actualizar conjuntamente los criterios, la metodología, la skill académica
   y las instrucciones locales según el diagnóstico anterior.
4. Compilar la memoria con el procedimiento canónico, inspeccionar el PDF y
   comprobar citas, referencias, figuras, tabla, advertencias y desbordamientos.
5. Revisar el diff completo y registrar el resultado en este plan y
   `ESTADO.md`.

La revisión se considerará cerrada cuando el capítulo se lea con progresión
clara de principio a fin; los límites necesarios estén explicados junto a las
ideas a las que afectan; no queden advertencias redundantes ni fragmentos que
parezcan instrucciones sueltas; y el texto, la tabla, las figuras, las fuentes
y el PDF sean coherentes. La preparación de este bloque no modificó el
capítulo ni las instrucciones del workflow; su ejecución se registra abajo.

### Registro

| Fecha | Decisión | Evidencia y alcance |
|---|---|---|
| 2026-10-02 | Añadir una revisión estilística completa del capítulo 2 y planificar un ajuste del workflow académico que explique el problema observado. | Petición del autor y observaciones en `Errores-redaccion_EA.md`. Se mantiene cerrado el refinamiento anterior; esta revisión queda planificada y sin ejecutar. |
| 2026-10-02 | Ejecutar la revisión estilística complementaria y los ajustes del workflow. | Orden expresa del autor «implemente refinamiento-estado-del-arte.md». Capítulo, criterios, metodología, skill y guía editados; instrucciones locales enlazadas y registros sincronizados. |

### Resultado y verificación de la revisión complementaria

Se releen 2.1–2.5 como unidad y se reformulan los pasajes para explicar sus
relaciones técnicas. Las limitaciones permanecen junto a la idea o al estudio
que delimitan. La tabla conserva sus siete filas, fuentes y función de síntesis;
los diagramas mantienen geometría, conexiones y rótulos de identificación.
2.5 conserva su función bibliográfica, sin inventario de decisiones propias.
El contraste realizado está en el
[plan de fuentes](../TFG_Memoria/docs/plan_fuentes.md#contraste-de-la-revisión-estilística--2026-10-02).
Choi y Kritzinger conservan su consulta limitada a los resúmenes y sus tareas
de ampliación; no son pendientes de esta revisión estilística.

El [criterio editorial común](../TFG_Memoria/docs/criterios_redaccion_y_decisiones.md#continuidad-y-claridad-de-la-exposición)
registra el diagnóstico y dos ejemplos representativos antes/después. La
metodología incorpora la lectura final de continuidad; la skill académica y
su guía explican cómo integrar cautelas y párrafos conectados. `AGENTS.md`
local remite al criterio, sin duplicarlo. La skill pasa `quick_validate.py`,
ejecutado con PyYAML en un entorno temporal de `uv`, sin cambiar dependencias
del proyecto.

Verificación de cierre:

- Compilación canónica con `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`:
  **38 páginas**, sin errores, advertencias, desbordamientos, citas ni referencias
  sin resolver.
- Siete bloques de ecuaciones, 20 títulos y 22 etiquetas conservados respecto
  al inicio de la revisión. Las 26 entradas bibliográficas siguen citadas, sin
  claves ausentes ni entradas huérfanas. Se comprueban los cinco destinos y
  enlaces de las abreviaturas.
- Inspección del capítulo completo, nueve figuras, tabla, índices, símbolos y
  bibliografía. La primera compilación produjo 39 páginas y dejó dos líneas
  del cierre en una página nueva. Se condensó el párrafo de Kritzinger sin
  perder alcance ni contenido; la versión final cierra 2.5 en la página 20.
- Capítulo 2 en páginas arábigas **3–20**, tabla 2.1 en **9–10**, 2.3.5 en
  **15–17**, 2.4.1 en **17–18**, 2.5 en **20** y bibliografía en **24–26**.
  Las figuras 2.1–2.9 permanecen en **4, 5, 6, 8, 12, 13, 15, 16 y 19**.
- Diff completo y `git diff --check` revisados, con las notas y los cambios
  previos conservados. Auxiliares y PDF excluidos de Git; sin commits.

La ejecución editorial y su verificación quedan completadas. Se conserva el
cierre autoral de la etapa anterior con su fecha y alcance; esta comprobación
no se presenta como una nueva aprobación del texto por el usuario. No se inicia
desarrollo técnico ni se crea una spec funcional.
