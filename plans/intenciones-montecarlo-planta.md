# Intenciones para ejecutar Montecarlo sobre el caso de referencia

Quiero ejecutar una campaña Montecarlo de las rutas de culata, tapa de culata y
cigüeñal para conocer la producción y la incertidumbre del caso de referencia
de la planta, manteniendo su configuración de recursos.

El trabajo se realizará por pasos:

1. **Preparar el caso de referencia:** conectar las tres rutas y sus recursos
   compartidos con las entradas vigentes. Identificar los datos disponibles,
   las hipótesis necesarias y las limitaciones que afecten a los resultados.
2. **Definir la campaña:** fijar demanda, calendario, llegadas, horizonte, estado
   inicial y calentamiento cuando corresponda. Justificar la variabilidad y las
   averías del escenario, contabilizando disponibilidad y calidad una sola vez.
3. **Verificar el caso integrado:** comprobar conservación de piezas,
   precedencias, lotes y ocupación de recursos, y contrastar con el modelo
   determinista bajo condiciones equivalentes.
4. **Ejecutar las réplicas:** utilizar semillas controladas y determinar el
   número de réplicas según la precisión requerida para las métricas de interés.
5. **Analizar el caso de referencia:** estimar producción por familia,
   probabilidad de cumplir la demanda, esperas, trabajo en curso y utilización.
   Cuando se representen fallos, medir el retorno al ritmo y la absorción del
   atraso. Informar la incertidumbre de las estimaciones y sus límites.

El resultado esperado es una campaña reproducible del caso de referencia,
con configuración y supuestos trazables, comprobaciones y resultados que
permitan valorar su comportamiento conjunto.

Las referencias de partida son el [paquete estocástico](../scripts/simulacion_estocastica/),
las [rutas de fabricación](../docs/rutas-fabricacion.md), la
[vista de balance](../scripts/vista_balance_fabricacion.py) y el
[criterio de modelado](../docs/criterio-inicial-modelado-evaluacion.md).
