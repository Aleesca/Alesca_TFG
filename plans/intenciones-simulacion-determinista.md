# Intenciones para construir y verificar la simulación determinista

Quiero construir una simulación de eventos discretos en Python para las rutas
de culata, tapa de culata y cigüeñal, utilizando tiempos fijos y llegadas
controladas. Partiré de las entradas consolidadas y del balance estático vigente.

El trabajo se realizará por etapas que puedan abordarse por separado:

1. **Definir el caso de referencia:** calendario, llegadas, estado inicial,
   horizonte, recursos, precedencias, lotes y preparaciones. Conservar las
   hipótesis y los pendientes documentados en el balance.
2. **Construir estaciones aisladas:** comprobar una máquina, máquinas paralelas
   y procesos por lotes con resultados calculables de antemano.
3. **Conectar las rutas:** representar primero cada familia y después los
   recursos compartidos, respetando la ocupación de máquinas, la formación de
   lotes y las condiciones de transferencia.
4. **Verificar el funcionamiento:** conservación de piezas, precedencias,
   capacidad de recursos y buffers, colas y estados de ocupación. Probar casos
   simples y extremos, incluida una parada programada, y comprobar que una misma
   configuración produce siempre el mismo resultado.
5. **Contrastar con el balance estático:** comparar cargas y producción bajo
   supuestos equivalentes y explicar las diferencias por arranque, lotes,
   preparaciones o contención de recursos.

El resultado esperado es un modelo reproducible, su configuración y pruebas de
verificación, con producción por familia, trabajo en curso, tiempos de espera y
utilización de recursos.

Las referencias de partida son la [vista de entradas](../scripts/vista_entradas_fabricacion.py),
la [vista de balance](../scripts/vista_balance_fabricacion.py), las
[rutas de fabricación](../docs/rutas-fabricacion.md) y el
[criterio de modelado](../docs/criterio-inicial-modelado-evaluacion.md).
