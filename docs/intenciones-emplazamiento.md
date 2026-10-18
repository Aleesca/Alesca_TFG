# Intenciones para la selección del emplazamiento

> [!NOTE] ESTADO: FASE CERRADA Y EJECUTADA (2026-10-18)
> La fase de selección de emplazamiento descrita en este documento de intenciones ha quedado **completada y formalmente cerrada**.
> 
> La evaluación multicriterio y el cribado espacial han concluido con la selección definitiva de **Magaz de Pisuerga (`ESP-CYL-01`)**, adoptando la agrupación de parcelas colindantes en la Calle Quiñones 2, 4 y 6 (`M2-10 + M2-11 + M2-12 = 17.584 m²`, Opción A.2).
> Los resultados consolidados y reproducibles se encuentran en [`docs/definicion-emplazamiento.md`](definicion-emplazamiento.md), [`specs/SPEC-001-evaluacion-emplazamientos-ahp.md`](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md), [`results/emplazamiento/balance-criterios.json`](../results/emplazamiento/balance-criterios.json) y [`results/emplazamiento/envolvente-planta-preliminar.json`](../results/emplazamiento/envolvente-planta-preliminar.json). Las pautas para el croquis de encaje gráfico en Magaz se recogen en [`docs/intenciones-encaje-magaz.md`](intenciones-encaje-magaz.md). Este documento se conserva congelado exclusivamente como registro de las decisiones iniciales y trazabilidad de enlaces cruzados.

## Fase actual: definición del emplazamiento (Completada)

Estamos definiendo el emplazamiento, no redactando la memoria. El trabajo
actual comprende el predimensionado, la identificación y el contraste de
inmuebles, las capturas y la comparación que permita justificar la elección.
Estos materiales son de trabajo; su preparación no valida una redacción de
la memoria. La integración en `TFG_Memoria/` corresponde a una fase posterior.

- Priorizar la selección del emplazamiento sin esperar a completar el diseño
  de fabricación de la planta.
- Mantener el [alcance acordado para esta etapa](frontera-de-trabajo.md#alcance-del-emplazamiento-revisión-del-2026-10-13):
  procesamiento y control de culata y cigüeñal, con sus auxiliares.
- Preparar un predimensionado justificado, con rangos e hipótesis explícitas,
  suficiente para comparar ubicaciones.
- Utilizar un esquema general de procesos para identificar necesidades de
  superficie, suministros, personal y logística.
- Profundizar en una operación solo cuando su definición pueda cambiar la
  admisibilidad de un emplazamiento o la comparación entre alternativas.
- Reservar los planos completos de preformas, el sobrematerial por superficie,
  los programas CAM y los ciclos detallados para el desarrollo posterior de
  procesos, capacidad y distribución en planta.
- Comparar las ubicaciones con una base común de necesidades y con los
  [criterios y prioridades aportados por el usuario](../data/emplazamiento/mis_valoraciones.md),
  conservando la incertidumbre de los datos. La comparación no añadirá
  criterios de construcción, coste de edificación o plazo de obra. El
  predimensionado espacial sirve para comprobar la aptitud física para la
  planta, sin ampliar el alcance a un proyecto constructivo.
- Admitir parcelas sin nave existente, conforme a la aclaración del usuario.
  El proyecto de construcción de una nave queda fuera del alcance del TFG;
  en las parcelas se comprobará una envolvente espacial preliminar, sin
  desarrollar ese proyecto. Las naves existentes en compra o alquiler
  siguen siendo opciones posibles, sin exigir que una propuesta ya tenga
  edificación. No se desarrollará un estudio de costes de construcción,
  edificación o adecuación; se conservará el criterio de precio del suelo
  aportado por el usuario.
- Tratar los centros empresariales usados en la red como anclas geográficas
  hipotéticas. Su actividad no acredita que compren o suministren nuestras
  piezas. HORSE no condiciona por sí sola el calendario, la demanda o la
  elección: las políticas de la fábrica se definen como hipótesis del caso
  y se comprueba la sensibilidad a la red logística.
- Mantener pendientes los requisitos críticos sin evidencia suficiente, sin
  presentar una estimación preliminar como comprobación definitiva de encaje
  o de capacidad de suministro.
- Alojar todo el almacenamiento dentro del emplazamiento, incluida la
  reserva para las entregas durante la parada de agosto cuando corresponda.
  Esta condición, confirmada por el usuario el 2026-10-16, comprende producto,
  preformas, material en curso, no conformes y retornables. El predimensionado
  no recurrirá a un almacén externo para hacer encajar una alternativa.
- Identificar y cubrir primero los datos mínimos que faltan para decidir el
  emplazamiento; evitar ampliar el diseño de fabricación por cada laguna.
- Desarrollar después el diseño detallado y comprobar que sus necesidades se
  mantienen dentro de las condiciones previstas para la ubicación elegida.
  Revisar la elección si ese desarrollo revela una incompatibilidad relevante.

## Identificación de propuestas, calificación y elección

- Presentar al usuario las ubicaciones exactas retenidas para la comparación.
  Cada propuesta debe identificar el inmueble, municipio y provincia, junto
  con su dirección, coordenadas y referencia catastral cuando se hayan
  verificado. El nombre del parque industrial no basta para identificarla.
- Utilizar la importancia asignada por el usuario en
  [mis_valoraciones.md](../data/emplazamiento/mis_valoraciones.md) como base
  de ponderación. El agente debe asignar las notas de las alternativas a
  partir de información contrastada y reglas comunes, explicar su relación
  con esas prioridades y calcular el balance global que justifique la
  ubicación definitiva.
- La identificación de las propuestas y su calificación corresponden al
  agente; no se dejará la elección pendiente de que el usuario aporte las
  ubicaciones o las puntúe. Los datos críticos realmente desconocidos
  conservarán su incertidumbre, sin inventar notas ni presentar supuestos
  como comprobaciones.
- Para cada propuesta, obtener y guardar una captura del visor catastral
  accediendo desde la [Sede Electrónica del Catastro](https://www.sedecatastro.gob.es/)
  y otra de la vista satelital mediante la herramienta de
  [Google Earth](https://earth.google.com/web/).
- Comprobar que ambas imágenes corresponden al mismo inmueble y permiten
  reconocer su delimitación y entorno. Asociarlas a la identificación de
  la propuesta, la fuente y la fecha de consulta, conservando las
  atribuciones visibles.

## Integración posterior en la memoria

- Cuando se aborde la redacción de la memoria, presentar las dos capturas
  de cada propuesta
  en paralelo, una junto a otra: visor catastral y vista satelital de
  Google Earth, identificadas y con un pie que permita relacionarlas con
  el mismo inmueble.
- Integrar las propuestas identificadas, sus imágenes, las notas y el
  balance comparativo en el bloque de Emplazamiento, culminando con la
  justificación de la ubicación elegida.
