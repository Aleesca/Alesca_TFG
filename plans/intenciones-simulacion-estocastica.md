# Intenciones para incorporar variabilidad, averías, buffers y transporte

Quiero ampliar la simulación de eventos discretos de culata, tapa de culata y
cigüeñal para estudiar cómo afectan la variabilidad, las averías, los buffers y
el transporte a la producción y a la recuperación del sistema tras un fallo.

El trabajo se realizará por etapas que puedan abordarse por separado:

1. **Definir las entradas de los escenarios:** distribuciones y parámetros por
   tipo de operación, tiempos hasta fallo y de reparación, capacidades de buffers
   y recursos y tiempos de transporte. Justificar su procedencia y distinguir
   datos, cálculos e hipótesis; si faltan datos transferibles, plantear escenarios
   explícitos de sensibilidad.
2. **Incorporar variabilidad de tiempos:** separar la incertidumbre del tiempo
   nominal de la variación entre ciclos y conservar las pruebas del modelo
   determinista como referencia de verificación.
3. **Representar averías y reparación:** definir qué ocurre con la pieza y el
   recurso al fallar, cómo se reanuda el trabajo y cómo se atiende el mantenimiento.
   Contabilizar la disponibilidad una sola vez en cada escenario.
4. **Representar buffers y transporte:** establecer posiciones de espera,
   capacidades, reglas de transferencia y medios de manutención coherentes con
   las alternativas de distribución. Comprobar bloqueos, falta de material y
   competencia por los recursos compartidos.
5. **Preparar los experimentos Montecarlo:** definir horizonte, estado inicial,
   calentamiento cuando corresponda, semillas, réplicas y precisión requerida.
   Comparar primero cada efecto y después su combinación bajo condiciones
   comunes, verificando conservación de piezas, precedencias y capacidad.
6. **Evaluar los resultados:** producción anual, probabilidad de cumplir la
   demanda, esperas, trabajo en curso, utilización y recuperación tras fallos.
   Distinguir el retorno al ritmo de producción de la absorción del atraso e
   informar la incertidumbre de las estimaciones.

El resultado esperado es un modelo ampliado y reproducible, escenarios trazables
y una comparación que identifique qué factores y configuraciones condicionan
la producción y la continuidad del sistema.

Las referencias de partida son el
[modelo determinista](../scripts/simulacion_determinista/simulacion_determinista.py),
sus [pruebas](../tests/test_simulacion_determinista.py), el
[criterio de modelado y variabilidad](../docs/criterio-inicial-modelado-evaluacion.md)
y la [distribución en planta](../docs/distribucion-planta.md).
