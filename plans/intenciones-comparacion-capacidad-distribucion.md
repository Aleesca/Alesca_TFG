# Intenciones para comparar capacidad y distribución I/U

Quiero utilizar el caso de referencia y su simulación Montecarlo para comparar
cambios de capacidad y alternativas de distribución I/U para culata, tapa de
culata y cigüeñal, y valorar los costes de las configuraciones viables.

El trabajo se realizará por pasos:

1. **Fijar la comparación:** el marco de la ventana, las métricas que estima y
   el límite de su precisión están en el
   [criterio](../docs/criterio-inicial-modelado-evaluacion.md). Siguen abiertos
   los umbrales, la regla de decisión y las alternativas exactas de capacidad
   y de layout.
2. **Definir las alternativas I/U:** la comparación funcional está en la
   [distribución en planta](../docs/distribucion-planta.md). Sigue bloqueada la
   situación de puestos, apoyos y buffers y, con ella, cualquier tiempo o
   necesidad cuantificada de transporte.
3. **Plantear cambios de capacidad:** ajustar máquinas paralelas, atención del
   personal, medios de transporte y almacenamiento intermedio según las
   limitaciones observadas, identificando datos e hipótesis de cada propuesta.
4. **Simular las alternativas:** verificar los cambios y ejecutar réplicas bajo
   condiciones comparables con la referencia. Comparar producción, esperas,
   trabajo en curso, utilización y recuperación tras fallos, informando la
   incertidumbre y la sensibilidad a los supuestos relevantes.
5. **Comparar costes de las alternativas viables:** estimar inversión y costes
   de operación con fuentes o hipótesis trazables, asignar gastos compartidos
   por uso y calcular el coste por pieza buena sobre una base temporal coherente.
6. **Justificar una configuración de estudio:** explicar el compromiso entre
   producción, continuidad, superficie, personal y coste a partir de la
   comparación realizada.

El resultado esperado es una comparación reproducible con esquemas I/U,
configuraciones de recursos, resultados de simulación y valoración económica
que sustenten la elección.

Las referencias de partida son la [campaña de referencia](../scripts/simulacion_estocastica/campana.py),
la [distribución en planta](../docs/distribucion-planta.md), las
[rutas de fabricación](../docs/rutas-fabricacion.md) y el
[criterio de evaluación](../docs/criterio-inicial-modelado-evaluacion.md).
