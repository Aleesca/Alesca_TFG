# Intenciones para cerrar la coherencia de la simulación anual

Tras integrar la corrección de los supuestos anuales (`#60`), la auditoría del
motor, de los registros en SQLite y de la documentación activa ha identificado
defectos de contabilización, registros heredados sin regenerar, desajustes entre
el texto y los resultados nuevos y huecos de sensibilidad relevantes para defender
el TFG. Este archivo fija qué quiero cerrar antes de trasladar resultados a
`TFG_Memoria/`.

El desglose técnico paso a paso está en
[corregir-coherencia-simulacion-anual.md](corregir-coherencia-simulacion-anual.md).
Las decisiones sobre intralogística AGV/AMR y sobre el modelado del mantenimiento
preventivo tienen sus propios archivos de intenciones:
[intenciones-intralogistica-agv-motor.md](intenciones-intralogistica-agv-motor.md)
y
[intenciones-mantenimiento-preventivo-modelo.md](intenciones-mantenimiento-preventivo-modelo.md).

## Base y límites

- Parto de `main` tras `#60` y de los documentos dueños en
  [criterio de modelado](../docs/criterio-modelado-evaluacion.md),
  [rendimiento](../docs/rendimiento-produccion.md),
  [plantilla](../docs/dimensionado-plantilla.md),
  [distribución en planta](../docs/distribucion-planta.md) y
  [costes](../docs/costes-fabricacion.md).
- No quiero editar `TFG_Memoria/` todavía.
- Ninguna simulación pesada (en especial las campañas de 59 o 299 semillas) se
  ejecuta sin mi visto bueno previo y coordinada con el cierre de
  intralogística AGV/AMR para no repetir campañas dos veces.
- No quiero inventar datos de planta, tarifas ni resultados.

## Qué quiero conseguir

### 1. Corregir las métricas y la trazabilidad de resultados

1. Que la disponibilidad correctiva y la efectiva separen de verdad todo el
   preventivo fijado de máquina (`3.773,5 h/año`), incluyendo las paradas
   aplazadas que hoy se imputan erróneamente como avería correctiva.
2. Que las campañas anuales guarden huella de configuración/código y los campos
   completos de disponibilidad y de bastidores en `ALM-ENT` contados por familia,
   sin mezclar en el mismo registro filas antiguas y filas reprocesadas.
3. Limpiar la deuda menor en los scripts de plantilla y reposición (claves
   heredadas `mttr_45m`, series duplicadas, comprobaciones con el límite antiguo
   de `673` huecos o de `300` piezas en `plazo-ausencias.json`).

### 2. Cerrar la reserva de `ALM-ENT` con la semilla de mayor cola

1. Actualizar los niveles de existencias adicionales de preformas a la salida
   vigente del balance dinámico (`329 / 331 / 335` bastidores en lugar de los
   `327 / 325 / 339` desfasados, cuya tapa quedaba por debajo del nuevo mínimo).
2. Incorporar formalmente la semilla de mayor cola simultánea (`20263055`) al
   balance de traslado de vacíos y a las comprobaciones de salvaguardas de
   retráctiles, para que no exista un contraejemplo de rotura de stock.

### 3. Alinear la documentación con los datos vigentes

1. Corregir en [criterio de modelado](../docs/criterio-modelado-evaluacion.md)
   las afirmaciones que los datos nuevos ya no respaldan: la premisa sobre
   averías de `48 h` en `OP-20` y `TAP-03` a mitad de año, los plazos de doble
   avería de `OP-20`, la lectura de `A996_largas`, la defensa de `cov4` (por
   reducción de espera y contención de daño, no por plazo ni por dominancia en
   todos los límites de respuesta) y la lectura de las `119,4 h` de recuperación
   en `parada-semanal.json`.
2. Aclarar expresamente el origen del umbral de `8 h` netas (criterio operativo
   interno de un turno sobre las `16,1 h` semanales fijado para la base, no un
   estándar industrial), el carácter aproximado y prudente de absorber la primera
   pieza tras avería mecánica en el suelo de reparación, la dependencia de la
   operación desatendida de `OP-80` y la justificación de los `325` bastidores de
   `ALM-PT` apoyada en la medida directa de los 59 años y en la parada conjunta
   de agosto.
3. Enlazar las claves de SQLite en [distribución en planta](../docs/distribucion-planta.md)
   y en los documentos afectados en lugar de arrastrar cifras desactualizadas.

### 4. Reconciliar registros antiguos y cubrir los huecos de sensibilidad

1. Regenerar en orden los registros activos que siguen calculados con leyes de
   avería anteriores (`ensayo-ausencias`, `personal-ciguenal`, ensayos de
   saturación, `piloto-integrado`, `contraste-disponibilidad-estocastica` y su
   campaña larga, `comparativa-refuerzo-mantenimiento-v300000` y la cadena de
   costes) para eliminar cualquier mezcla de escenarios de `45 min` y `4 h`.
2. Cubrir tres huecos concretos de evidencia:
   - barrido de sensibilidad intermedio con averías de `4 h` entre `98,0 %` y
     `99,6 %` (al menos `99,0 %` y `98,5 %`), para saber dónde cae realmente la
     planta cuando el `MTTR` es largo;
   - balance dinámico de `ALM-ENT` con la cola pico de `A996_largas` (`210`
     bastidores);
   - contraste emparejado CRN (`4+2` frente a `4+3`) con `15–30` parejas en vez
     de `3`, para tener potencia estadística real.
3. Relanzar una sola vez al final las campañas de `59` semillas (`cov4` y `cov3`)
   y sus ensayos dependientes cuando queden integrados también los cambios de
   intralogística AGV/AMR. Valorar entonces si además compensa correr `299`
   semillas en el Bloque A base (`~12 min` en C++) para alinear la cota Monte
   Carlo con el presupuesto del `1 %` de plazo dentro del modelo, manteniendo
   siempre claro que `59` semillas ya acreditan `95 % / 95 %` dentro del modelo
   y que más semillas no eliminan el error de especificación.

## Fuera de alcance

Rediseñar el parque de 79 máquinas, modificar la demanda `V300000`, validar
físicamente en planta y redactar capítulos en `TFG_Memoria/`.

## Cierre

Este archivo y su plan técnico se retirarán cuando las correcciones, los
registros regenerados en SQLite y las actualizaciones en los documentos dueños
queden verificados e integrados.
