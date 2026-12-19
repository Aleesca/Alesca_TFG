# P05 · Retráctiles y conductores de manutención

Quiero comprobar si bastan dos conductores por turno para el trabajo que
realmente les corresponde. El [diseño de intralogística](../docs/intralogistica-automatizada.md)
supone retráctiles autónomas en los almacenes de cinco niveles. El
[presupuesto](../docs/costes-fabricacion.md) usa el precio de cinco retráctiles
tripuladas como referencia. Quiero resolver esa diferencia antes de aceptar
el ahorro de personal atribuido a la automatización.

Comparar tres alternativas con la misma demanda y nivel de servicio.

- Almacén automatizado y dos conductores para las tareas residuales.
- Almacén automatizado y refuerzo de la manutención tripulada, empezando por
  el [contraste de dos y tres conductores](../scripts/plantilla/contrastar_conductores_residuales.py).
- Retráctiles tripuladas en almacén y transporte horizontal automatizado.
  Calcular los conductores necesarios para esta combinación según los viajes
  y su simultaneidad.

Con los puestos tripulados de cada alternativa, repetir el
[dimensionado de relevistas](../scripts/plantilla/dimensionar_relevistas_u45.py)
y actualizar la [cobertura de manutención](../docs/dimensionado-plantilla.md#relevistas-de-pausa)
por competencia y turno. Separar conductores titulares, sustitutos de pausa
y reserva por ausencias.

Para cada flujo quiero identificar origen, destino, carga, vehículo, quién
conduce y quién realiza la transferencia. Incluir muelles, entrada y expedición,
abastecimiento, retornables, residuos, consumibles, cuarentenas e incidencias.
Distinguir vehículos activos, reservas físicas y personas habilitadas presentes.
Comprobar el alcance en altura, la capacidad residual con la carga real y la
maniobra en los pasillos previstos.

Quiero comparar ocupación, esperas de camiones y servicios auxiliares, riesgo
de desabastecimiento, dotación por turno, inversión y coste anual. Trasladar
las necesidades de relevo a P02 y contrastar la viabilidad y el coste de
automatizar con P06 antes de elegir la alternativa.
