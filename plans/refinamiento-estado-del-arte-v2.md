# Refinamiento del estado del arte V2

**Estado:** implementado (primera y segunda etapa completadas; pautas sincronizadas)  
**Fecha:** 2026-10-02

## Propósito

Volver a revisar el capítulo 2 a partir de las observaciones actualizadas por el
autor en [`Errores-redaccion_EA.md`](../Errores-redaccion_EA.md). La revisión
anterior ya incorporó criterios generales de continuidad, pero los pasajes
señalados muestran que una prosa puede conectar frases en la superficie y aun
así dejar sin explicar cómo se relacionan las ideas.

V2 centrará la exposición en el contenido técnico: desarrollar una idea antes
de pasar a la siguiente, explicar sus relaciones y presentar directamente lo
que aporta cada antecedente. El lector previsto tiene formación en ingeniería,
pero no conocimientos previos de simulación. Se dará prioridad a que entienda
el razonamiento, con rigor y respaldo bibliográfico, aunque eso requiera más
espacio. No se impondrán ejemplos, una longitud uniforme ni reglas mecánicas de
puntuación.

El plan continúa el trabajo registrado en el
[refinamiento anterior](refinamiento-estado-del-arte.md). Sus decisiones,
ejecuciones y cierres se conservan con su alcance original. La secuencia del
capítulo 2.1–2.5 y el posicionamiento bibliográfico se mantienen como base de
esta revisión.

## Primera etapa: 2.3.3

Reescribir completo «Buffers, variabilidad y disponibilidad» en
[`02_estado_arte.tex`](../TFG_Memoria/sections/02_estado_arte.tex), y presentar
esa propuesta al autor antes de continuar. El apartado debe conservar los
fundamentos, ecuaciones, citas y relación con la figura que sigan siendo
pertinentes, explicándolos como una exposición continua:

- Cómo el buffer conecta etapas, qué sucede cuando se llena o se vacía y cómo
  esas condiciones afectan a las estaciones vecinas.
- Qué representan WIP, tasa de flujo y permanencia en la ley de Little, por qué
  deben referirse a la misma población y frontera, y qué condiciones limitan su
  interpretación.
- Qué significa calcular disponibilidad a partir de periodos de funcionamiento
  e indisponibilidad y por qué un mismo valor agregado puede ocultar patrones
  distintos de paradas.
- Qué incluye el tiempo de indisponibilidad $R$: la espera hasta recibir
  atención y la reparación. Explicar cómo la dotación de mantenimiento y el
  orden de atención afectan a esa espera y a la recuperación del flujo.
- Cómo la variación de procesos, suministro y calidad se refleja en colas y
  acumulaciones, y por qué recuperar el ritmo no implica haber eliminado el
  atraso acumulado.

La nueva redacción no se considerará completa por unir o acortar oraciones.
Cada afirmación deberá contribuir a la idea del párrafo o preparar la
siguiente. Las cautelas se mantendrán donde ayuden a comprender las condiciones
de una ecuación, un método o una conclusión.

**Punto de revisión:** el autor valorará la reescritura completa de 2.3.3. Sus
comentarios fijarán el criterio narrativo para la segunda etapa.

## Segunda etapa: revisión de 2.1–2.5

Tras incorporar la valoración de 2.3.3, revisar el capítulo completo y atender
los pasajes indicados en las notas:

| Apartado | Criterio para la revisión |
|---|---|
| **2.1 y figura 2.1** | Introducir la evolución de la fabricación en vez de explicar la selección de fuentes o justificar que no se hizo una revisión sistemática. Describir la fotografía por lo que muestra y por la evidencia histórica que aporta, retirando la explicación de que documenta el motor antes de instalarlo en un vehículo. |
| **Final de 2.1.2** | Desarrollar cómo las conexiones entre recursos condicionan el comportamiento de la planta y enlazar esa idea con los procesos presentados en 2.2. |
| **Introducción de 2.2 y 2.2.2** | Presentar la cadena de procesos y sus relaciones directamente. Explicar cómo el estado de suministro del cigüeñal condiciona el mecanizado posterior y en qué consisten esas transformaciones, evitando formulaciones abstractas. |
| **2.3.2** | Completar la explicación del cociente distancia/velocidad y conectarlo con el tiempo total de transferencia. Explicar cómo la reducción de recorridos debe considerarse junto al espacio de equipos, almacenamientos y accesos. |
| **2.3.3** | Ejecutar la reescritura completa descrita en la primera etapa. Quitar el cierre genérico sobre usar datos y reglas para representar variabilidad; conservar y relacionar el contenido concreto que las fuentes respaldan. |
| **2.3.4** | Explicar cómo el evento siguiente hace avanzar el reloj y cómo ese evento actualiza el sistema. Desarrollar las diferencias entre estadísticas de cola y de entidad en el punto en que se introducen, y conectar las trazas con las comprobaciones que permiten hacer. |
| **2.3.5** | Explicar qué comprueban verificación y validación, cómo difieren y qué evidencia aporta cada una. Presentar las categorías de Sargent como parte de la explicación y enlazar con el análisis de salidas sin dejar definiciones o cautelas aisladas. |
| **Introducción de 2.4, estudios y 2.5** | Introducir qué problema abordan los enfoques y qué hicieron sus autores. Retirar formulaciones centradas en avisar que se consultó solo un resumen; mantener en el texto los límites que afecten a la interpretación, y en los registros editoriales el detalle de consulta y las ampliaciones pendientes. Conservar la aportación real de cada estudio y el alcance del posicionamiento. |

Las atribuciones bibliográficas permanecerán junto a las afirmaciones que
respaldan. No se añadirán resultados ni alcances que las fuentes disponibles no
permitan sostener. Si una limitación afecta a lo que un estudio demuestra,
explicarla junto a esa aportación; no confundirla con el registro administrativo
de dónde o en qué formato se consultó el documento.

## Ajustes de las pautas editoriales

Actualizar de forma incremental los criterios de redacción y las instrucciones
académicas existentes. El ajuste deberá ayudar a detectar el problema
observado en la relectura contextual:

- Cada párrafo debe tener una idea central reconocible y desarrollarla antes
  de introducir otra.
- La relación entre afirmaciones debe quedar explicada, no depender de que el
  lector la complete por su cuenta.
- Los términos abstractos deben conectarse con el mecanismo o efecto que
  representan en el pasaje.
- Las introducciones deben presentar el tema y su progresión narrativa; los
  registros documentales conservan el protocolo de selección y las condiciones
  de consulta de las fuentes.
- La revisión final debe comprobar la progresión del apartado y del capítulo,
  además de la corrección de cada frase considerada por separado.

Las instrucciones locales remitirán al criterio propietario en vez de
duplicarlo. Las pautas orientarán el juicio editorial; no impondrán conectores,
longitudes, tipos de frase ni preferencias fijas de puntuación.

## Sincronización y verificación

Durante la implementación, actualizar según corresponda la memoria, los
criterios editoriales, la metodología, la skill académica y su guía, los
registros de fuentes y citas, y el seguimiento de este plan. El plan inicial y
el refinamiento anterior conservarán su historial; solo se corregirán sus
referencias operativas si quedan desactualizadas. Este trabajo editorial no
introduce una capacidad funcional.

La aceptación requiere que:

1. El autor valore primero 2.3.3 y los cambios acordados se apliquen al resto
   de la revisión.
2. Las observaciones del markdown tengan una intervención localizable en la
   nueva redacción, tabla o pie correspondiente.
3. Un lector con formación en ingeniería y sin conocimientos de simulación
   pueda seguir las relaciones explicadas, incluido el significado de
   ecuaciones y condiciones sin atribuirles alcance excesivo.
4. La relectura de 2.1–2.5 mantenga una progresión comprensible y el rigor de
   las fuentes, sin afirmaciones o resultados inventados.
5. La memoria compile por el procedimiento canónico, sin referencias rotas ni
   avisos editoriales sin resolver, y se inspeccione el PDF final.
6. La validación de la skill modificada y la revisión del diff completo
   confirmen que los ajustes se limitan al alcance acordado.

## Registro de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-10-02 | Se prepara V2 con reescritura escalonada de 2.3.3 y revisión posterior de 2.1–2.5 y las pautas editoriales. | Las observaciones actualizadas del autor indican que el texto sigue saltando entre ideas sin explicar suficientemente sus relaciones. La implementación queda pendiente. |
| 2026-10-02 | Se implementa la primera etapa: reescritura completa de 2.3.3 en `02_estado_arte.tex` y verificación de compilación sin advertencias. | Presentar la propuesta de redacción al autor para su valoración y fijar el criterio narrativo antes de la segunda etapa. |
| 2026-10-02 | Se implementa la segunda etapa: revisión de 2.1, 2.2, 2.3.2, 2.3.4, 2.3.5, 2.4 y 2.5 conforme al estilo acordado; actualización incremental de las pautas editoriales en la memoria y en la skill; verificación de compilación limpia (PDF de 42 páginas, 0 avisos). | Ejecutar el refinamiento completo a partir de la aprobación autoral del criterio narrativo de 2.3.3 y atender todos los pasajes señalados en `Errores-redaccion_EA.md`. |
