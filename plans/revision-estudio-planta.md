# Revisión pendiente del estudio de planta U-45 de Tarancón

Determinar qué configuración permite entregar **300.000 piezas buenas de cada
familia antes del cierre anual** y cuánto cuesta sostenerla.

## Trabajo pendiente

- **Simulación.** Comprobar el espacio de la cola de CUL-02
  ([riesgo `09`](../docs/riesgos-estudio-planta.md)). Medir la ocupación manual
  y las marchas con la cadencia y la plantilla del cierre (riesgo `26`).
- **Costes.** Sobre la [base con 307 preformas más](../docs/costes-fabricacion.md),
  valorar las preformas de la reserva de plazo, la transformación
  adicional, las sustituciones, el mantenimiento y las modificaciones de equipos
  y obra. Conciliar energía, consumibles y alcance de proveedor. Calcular
  €/pieza buena liberada en plazo, con los costes comunes aparte.

## Decisión que falta revisar

En las 5.640 h, sin horas añadidas, el
[corte anual](../docs/criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos)
solo cumple en todos los casos simulados con 54,1 piezas/h y un polivalente más
por turno (`cov4`). Trasladar el preventivo a los días sin producción
(`cov3_vent`) cumple con averías 70/30 pero no con el 100 % mecánico.

1. **Elegir el refuerzo de mantenimiento** y comparar su coste con idéntico
   criterio de entrega.
