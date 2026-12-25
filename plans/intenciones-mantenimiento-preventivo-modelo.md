# Intenciones sobre el modelado del mantenimiento preventivo

En la revisión del modelo anual se señaló que, con tiempos entre averías
exponenciales, el mantenimiento preventivo consume tiempo de máquina y técnicos
sin reducir la tasa de fallos. Tras estudiar la literatura (Weibull, NHPP,
Kijima I/II, ARA/ARI, Markov y CBM) y contrastar su encaje en el council con los
datos reales del repositorio, quiero cerrar esta cuestión con criterio de
ingeniería industrial y sin sobreparametrizar un diseño greenfield.

El detalle técnico de los ajustes documentales y de la especificación opcional de
referencia está en
[criterio-mantenimiento-preventivo-modelo.md](criterio-mantenimiento-preventivo-modelo.md).

## Decisión que quiero fijar

1. **Conservar la ley exponencial operativa como modelo base del TFG** (sin
   implementar Weibull ni Kijima II en el motor C++ para este entregable).
2. **Aclarar de forma precisa qué significa el modelo actual en la documentación
   dueña** ([criterio de modelado](../docs/criterio-modelado-evaluacion.md) y
   [dimensionado de plantilla](../docs/dimensionado-plantilla.md)):
   - `A_T = 99,6 %` representa la disponibilidad correctiva intrínseca **bajo la
     ejecución del plan de mantenimiento preventivo previsto** (exigido por IATF
     16949), no de una planta sin mantenimiento.
   - El ensayo `sin_preventivo_*` (`paradas_preventivo=False`) **no suprime el
     mantenimiento preventivo ni sus `4.253,5 h` de técnico**; únicamente mide el
     efecto de no inmovilizar las máquinas durante el turno productivo (es decir,
     comparar preventivo en turno frente a preventivo fuera de turno conservando
     contenido y frecuencia).
   - No existen datos de planta ni valores transferibles de $\beta$ y $q_{PM}$ en
     máquinas CNC automotrices (incluso en la propia fuente de reparaciones del
     TFG, Mahajan et al., 8 de 14 máquinas tienen $\beta < 1$), y más de la mitad
     del preventivo de máquinas (`4.344 h`) sucede fuera de turno sin eventos
     discretos en el motor.
3. **Priorizar la corrección del bug real de clasificación del preventivo**
   (recogido en [intenciones-coherencia-simulacion-anual.md](intenciones-coherencia-simulacion-anual.md))
   antes que cualquier ampliación de leyes de desgaste.
4. **Dejar documentada como ampliación futura opcional** (sin ejecutarla ahora)
   una cota analítica de paso 0 y el diseño mínimo defendible con Weibull
   ($\beta \ge 1$) + edad virtual + Kijima II / ARA$_\infty$, por si en una fase
   posterior se decidiera estudiar políticas o periodicidades de mantenimiento
   con datos empíricos.

## Fuera de alcance

Implementar modelos de envejecimiento Weibull/Kijima, ARI, cadenas de Markov o
CBM en el motor C++ en esta fase, optimizar intervalos de preventivo sobre
parámetros inventados o editar `TFG_Memoria/`.

## Cierre

Este archivo y su documento compañero se retirarán cuando queden incorporadas las
aclaraciones documentales en `docs/criterio-modelado-evaluacion.md` y
`docs/dimensionado-plantilla.md` y se corrija la clasificación del preventivo
aplazado.
