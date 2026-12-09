# Intenciones para el dimensionado de muelles y la intralogística automatizada en `U-45`

Antes de abordar la valoración económica del **Bloque 4.3 — Estanterías y
manutención interna** de [costes de fabricación](../docs/costes-fabricacion.md),
quiero corregir dos decisiones operativas que la condicionan y cuya formulación
actual resulta insuficiente o sobredimensionada: el número de muelles y el
modelo de manutención interna. **La ejecución y valoración económica del Bloque
4.3 quedan expresamente fuera de esta unidad.**

El escenario `V300000` y el layout interior cerrado de `U-45` recogidos en
[distribución en planta](../docs/distribucion-planta.md) son premisas fijas que
no se reabren. En cambio, la dotación de muelles, la tecnología de manutención
y su plantilla asociada sí se revisan con criterio técnico profesional y apoyo
en fuentes públicas cuando convenga ratificar una decisión.

Criterios que deben guiar este trabajo:

- **Dimensionado profesional de muelles bajo incertidumbre:** el cribado
  determinista actual no basta para defender el número de muelles de una planta
  a tres turnos. Quiero un estudio de simulación de eventos discretos
  estocástico, riguroso dentro del alcance del TFG y coherente con el
  [criterio de modelado y evaluación](../docs/criterio-modelado-evaluacion.md),
  que refleje la variabilidad real de llegadas y servicio, las restricciones de
  playa y espera y la resiliencia ante incidencias o averías. Si el número de
  muelles justificado cambia respecto a la base vigente, esa decisión debe
  quedar propagada con coherencia a los documentos y costes de emplazamiento y
  nave (`4.1`) que dependan de ella.
- **Automatización intralogística compatible con `U-45`:** mantener una flota
  íntegramente tripulada sobredimensiona la plantilla y el coste recurrente en
  una planta de automoción actual. Quiero incorporar sistemas de conducción
  autónoma (AGV/AMR) en los flujos repetitivos de almacén `5N` y suministro a
  línea que encajen sin alterar el layout `U-45`, reservando la operación
  tripulada únicamente para tareas donde la automatización no resulta adecuada
  (carga y descarga de tráileres en muelle, residuos segregados, consumibles e
  incidencias).
- **Filosofía de flota y reserva física alineada con la bibliografía:** la flota
  se dimensiona como parque único compartido entre los tres turnos (sin
  multiplicar por turno), separando funciones de muelle y almacén cuando el
  criterio técnico lo aconseje. La reserva física (`standby`) recomendada por la
  bibliografía para operación continua a tres turnos debe formar parte del caso
  base, corrigiendo el criterio previo de omitirla.
- **Coherencia con plantilla y costes laborales (sin doble conteo):** cualquier
  reducción de conductores derivada de la automatización debe reconciliarse de
  forma explícita con el
  [dimensionado de plantilla](../docs/dimensionado-plantilla.md) y el Bloque 2
  de costes laborales, dejando trazable el contraste frente al escenario
  tripulado anterior.
- **Marco previo preservado para el futuro Bloque 4.3:** sin ejecutarlo todavía,
  se mantienen como criterio acordado la compra amortizable con tecnología
  Li-ion (carga de oportunidad sin sala ATEX, dejando plomo-ácido y *renting*
  financiero sin mantenimiento como sensibilidades y excluyendo *full-service*
  por frontera con `4.4`), la valoración de estanterías `5N` por hueco
  instalado según práctica industrial habitual, y una separación limpia entre
  activos logísticos (`4.3`) y utillajes o sistemas propios de proceso (`4.2b`).
