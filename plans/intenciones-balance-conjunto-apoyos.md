# Intenciones para cerrar el balance conjunto y la arquitectura de apoyos

Tras completar las rutas nominales de las tres familias, el catálogo de fases de
atención y el contraste estocástico de perfiles de personal, el paso inmediato
superior consiste en **cerrar el balance estático conjunto de puestos y la
arquitectura de apoyos compartidos** (incluido el laboratorio `SUP-03` y el
deslinde de controles finales) antes de revisar el encaje espacial de tres
familias en `I`/`U`, reevaluar la envolvente de la nave o ampliar la simulación
con distancias, transporte y leyes de fallo.

Aunque el laboratorio compartido no puede cerrarse por sí solo con los datos
actuales —y la validación física queda fuera del TFG—, posponer este bloque
obligaría a plantear el layout sobre un parque de referencia y unos servicios
todavía condicionados (`CUL-04` al `98,91 %` con `600 s` agregados, `TAP-01`
entre `E0` y `E1`, preparaciones sin criterio unificado y `SUP-03` sin equipo
ni regla de segregación).

## Qué se quiere lograr

1. **Definir la arquitectura y compatibilidad de apoyos compartidos:** fijar
   qué servicios auxiliares operan de forma común y cuáles deben mantenerse
   locales o segregados entre aluminio (culata y tapa) y acero (cigüeñal)
   —fluidos y aceite CBN, virutas y residuos, herramientas y útiles, lavado y
   limpieza interior, mantenimiento, recepción y calidad/metrología—, sin
   necesidad de elegir antes una parcela.
2. **Acotar el laboratorio compartido (`SUP-03`) y deslindar controles finales
   (`CUL-04` y `OP-140`):**
   - Establecer la frontera funcional entre control `100 %` en línea y
     auditoría en laboratorio, evitando cualquier doble contabilidad entre
     estaciones y `SUP-03`.
   - Fijar como decisiones o hipótesis de diseño trazables el tamaño de lote de
     auditoría de limpieza en `OP-120` (distinto del lavado individual y de la
     preparación sobre `1.000` piezas), los criterios de muestreo pendientes en
     `CUL-04` y `OP-110`, y la frontera respecto a ensayos metalográficos y END
     (`OP-70`/`OP-80`, `CUL-R`, `OP-10`).
   - Adoptar la regla conceptual de diseño sobre segregación de extracción
     aluminio–acero en `SUP-03` (equipos dedicados por corriente frente a uso
     compartido bajo hipótesis explícita de limpieza y blanco, cuya verificación
     física queda fuera del TFG).
   - Determinar si se formulan hipótesis académicas de tiempos, dotación de
     equipos y balance estático por equipo en `SUP-03` (más allá de las
     `1.517,3 h/año` ya cuantificadas para tapa) o si `SUP-03` permanece
     congelado como reserva condicionada con límites explícitos.
3. **Cerrar las condiciones abiertas del balance estático de las tres
   familias:** adoptar un criterio explícito sobre las hipótesis que mantienen
   abierto el parque de referencia en la
   [distribución en planta](../docs/distribucion-planta.md):
   - Tratamiento de preparaciones y periodicidades de lote entre familias
     (`20`, `200` y `1.000` piezas) y criterio de agrupación de reglajes.
   - Configuración de referencia de `TAP-01` (`E0` con `8` centros frente a
     `E1` con `6` centros) y tratamiento de recursos condicionales como `OP-95`
     y de la separación entre `recepcion` común (culata–tapa) y
     `recepcion_ciguenal`.
4. **Consolidar el programa base para el encaje espacial `I`/`U`:** actualizar
   los documentos dueños y registros afectados para dejar una lista única y
   coherente de puestos, apoyos, retenciones de calidad y reglas de segregación
   y adyacencia, distinguiendo con trazabilidad dato registrado, derivación,
   hipótesis de diseño adoptada y reserva condicionada.

## Decisiones operativas y consultas al usuario

Varias definiciones de este bloque son decisiones de diseño del caso académico
que no se deducen de los registros actuales ni deben inventarse. **Queda
constancia expresa de que, al ejecutar estas intenciones, siempre que sea
necesario formular preguntas al usuario para fijar decisiones operativas,
adoptar hipótesis de diseño o confirmar si procede buscar fuentes que las
respalden, se le consultará mediante la skill `grilling`.**

Entre las decisiones que pueden requerir contraste con el usuario al iniciar la
ejecución figuran:

- Segregación física de extracción aluminio–acero en `SUP-03` frente a equipo
  compartido bajo hipótesis de limpieza y blanco.
- Tamaño de lote de auditoría ISO 16232 de `OP-120`, frecuencias de muestreo de
  `CUL-04` y `OP-110`, y tratamiento de metalografía/END (`OP-70`/`OP-80`).
- Conservación en estación o reparto mediante hipótesis explícita de los
  bloques agregados de `CUL-04` (`600 s`) y `OP-140` (`48 s`), así como el
  alcance del dimensionamiento estático de equipos en `SUP-03`.
- Criterio de preparaciones y lotes entre familias, elección `E0`/`E1` en
  `TAP-01` y encaje de puestos condicionales (`OP-95`) y recepción.

## Límites y fuera de alcance

- Validación física de laboratorio o taller (ensayos de blanco, compatibilidad
  química real, cronometrajes o mediciones de dispersión), ajena al TFG.
- Inventar duraciones, frecuencias, porcentajes de reparto o capacidad libre en
  `SUP-03` sin hipótesis explícita aprobada, o trasladar automáticamente los
  tiempos de tapa (`300 s` CMM / `900 s` extracción) a culata y cigüeñal.
- Dibujar todavía el encaje geométrico `I`/`U` de las tres familias, fijar la
  envolvente definitiva de la nave, derivar distancias de transporte o reabrir
  el cierre de la selección de emplazamiento (bloque inmediatamente posterior).
- Ampliar la simulación dinámica con colas de `SUP-03`, relevos de turno,
  desplazamientos físicos, leyes generales de fallo (`LeyFallo`) o buffers,
  cerrar la nómina industrial, valorar costes o editar `TFG_Memoria/`.

## Resultado esperado

Un balance estático conjunto y una arquitectura de apoyos cerrados bajo
decisiones trazables —o con reservas condicionadas explícitas donde no proceda
fijar cifra—, reflejados en los documentos dueños y registros canónicos, que
desbloqueen de forma consistente el paso siguiente: **la revisión del encaje
espacial `I`/`U` de las tres familias y la comprobación de envolvente y
distancias de transporte**.

## Referencias

- [Distribución en planta](../docs/distribucion-planta.md)
- [Rutas de fabricación](../docs/rutas-fabricacion.md)
- [Dimensionado de plantilla](../docs/dimensionado-plantilla.md)
- [Criterio de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md)
- [Definición del emplazamiento](../docs/definicion-emplazamiento.md)
