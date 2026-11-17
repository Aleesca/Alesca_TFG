# Intenciones para iterar capacidad, distribución y costes

Quiero comparar alternativas de capacidad y distribución en planta para culata,
tapa de culata y cigüeñal, ajustando equipos, atención del personal, almacenamiento
intermedio y recorridos. Después compararé la inversión y el coste de las
alternativas viables.

El trabajo se realizará por etapas que puedan abordarse por separado:

1. **Fijar la referencia de comparación:** demanda, calendario, rutas, recursos,
   criterios de cumplimiento y supuestos comunes, aprovechando el balance y los
   resultados de simulación disponibles.
2. **Definir alternativas I/U:** situar puestos, apoyos, buffers y accesos;
   comprobar superficies, manutención, segregación de flujos y recorridos.
3. **Ajustar capacidad y atención:** revisar máquinas paralelas, tareas manuales,
   recursos compartidos y almacenamiento intermedio según las limitaciones de
   cada alternativa. Justificar la atención simultánea y los solapes de trabajo.
4. **Evaluar e iterar las alternativas:** trasladar distancias, tiempos de
   transporte y capacidades al modelo; comparar producción, esperas, trabajo en
   curso, utilización y recuperación tras fallos bajo condiciones equivalentes.
5. **Comparar inversión y costes:** estimar equipos, utillaje, manutención,
   personal, operación y mantenimiento con fuentes o hipótesis identificadas.
   Calcular el coste por pieza buena y asignar los gastos compartidos por uso.
6. **Elegir una configuración de estudio:** justificar el compromiso entre
   cumplimiento de demanda, continuidad, superficie y coste, comprobando la
   sensibilidad de la elección a las hipótesis relevantes.

El resultado esperado es una comparación trazable de alternativas, sus esquemas
de distribución y una configuración justificada con sus necesidades de recursos,
inversión y costes por familia.

Las referencias de partida son la [distribución en planta](../docs/distribucion-planta.md),
las [rutas de fabricación](../docs/rutas-fabricacion.md), la
[vista de balance](../scripts/vista_balance_fabricacion.py) y el
[criterio de evaluación](../docs/criterio-inicial-modelado-evaluacion.md).
