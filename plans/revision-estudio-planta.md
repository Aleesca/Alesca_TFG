# Revisión pendiente del estudio de planta U-45 de Tarancón

Determinar qué configuración permite entregar **300.000 piezas buenas de cada
familia antes del cierre anual** y cuánto cuesta sostenerla.

## Trabajo pendiente

- **Simulación.** Comprobar el espacio de la cola de CUL-02
  ([riesgo `09`](../docs/riesgos-estudio-planta.md)).
- **Costes.** Sobre la [base con 307 preformas más](../docs/costes-fabricacion.md),
  valorar el día 236, las preformas de la reserva de plazo, la transformación
  adicional, las sustituciones, el mantenimiento y las modificaciones de equipos
  y obra. Conciliar energía, consumibles y alcance de proveedor. Calcular
  €/pieza buena liberada en plazo, con los costes comunes aparte.

## Decisión que falta revisar

La [configuración mínima](../docs/criterio-modelado-evaluacion.md#configuración-mínima-y-alternativa-conservadora)
simulada es 53,906 piezas/h, 5.664 h y el mantenimiento actual. La conservadora
añade dos polivalentes por turno.

1. **Elegir entre la configuración mínima y la conservadora.** La mínima depende
   de una trayectoria anual y del reparto 70/30 de la cobertura actual.
2. **Admitir el día 236.** Con 289 o 292 personas rebasa en 2 h la jornada de
   convenio de quien tiene el máximo.
3. **Comparar coste con idéntico criterio de entrega.** La opción sin horas
   adicionales (54,0 piezas/h) solo cumple si la disponibilidad llega al 97,5 %
   o con existencias repuestas.
