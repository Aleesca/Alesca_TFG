# Revisión pendiente del estudio de planta U-45 de Tarancón

Determinar qué configuración permite entregar **300.000 piezas buenas de cada
familia antes del cierre anual** y cuánto cuesta sostenerla. La
[configuración mínima](../docs/criterio-modelado-evaluacion.md#configuración-mínima-y-alternativa-conservadora)
simulada es 53,906 piezas/h, 5.664 h y el mantenimiento actual. La conservadora
añade dos polivalentes por turno. Falta revisar la decisión y valorarla. El
[registro de riesgos](../docs/riesgos-estudio-planta.md) detalla las condiciones
de cada comprobación.

## Qué queda de los objetivos

Los objetivos 1 (turnos y relevos) y 4 (plantilla, polivalencia, conciliación de mantenimiento y opción parametrizada de conductores) quedan cerrados en [dimensionado de plantilla](../docs/dimensionado-plantilla.md#cuadrante-anual-por-rol) y en [riesgos](../docs/riesgos-estudio-planta.md) (`07`, `13`, `14`, `15`, `20`). El objetivo 6 (capacidad anual) queda cerrado en el [cierre de capacidad](../docs/criterio-modelado-evaluacion.md#cierre-de-capacidad-de-u-45-com-para-v300000). Quedan pendientes los siguientes:

| Objetivo | Punto de partida | Trabajo pendiente |
|---|---|---|
| 5. Simulación | El [corte anual](../docs/criterio-modelado-evaluacion.md#corte-anual-con-cupos-exactos) integra agosto, cargas parciales, los seis enlaces de culata, retenciones, laboratorio y mantenimiento. | Comprobar el espacio de la cola de CUL-02 (riesgo `09`). Mantener como sensibilidades las frecuencias sin evidencia. |
| 7. Costes | La [base con 307 preformas más](../docs/costes-fabricacion.md) asciende a 111.358.223,53 €/año. | Valorar el día 236, las preformas de la reserva de plazo, la transformación adicional, las sustituciones, el mantenimiento y las modificaciones de equipos y obra. Conciliar energía, consumibles y alcance de proveedor. Separar costes comunes y calcular €/pieza buena liberada en plazo. |

## Decisión que falta revisar

1. **Elegir entre la configuración mínima y la conservadora.** La mínima depende
   de una trayectoria anual y del reparto 70/30 de la cobertura actual.
2. **Admitir el día 236.** Con 289 o 292 personas rebasa en 2 h la jornada de
   convenio de quien tiene el máximo.
3. **Comparar coste con idéntico criterio de entrega.** La opción sin horas
   adicionales (54,0 piezas/h) solo cumple si la disponibilidad llega al 97,5 %
   o con existencias repuestas. Documentar como pendientes los datos de
   implantación de los riesgos 33–37 que exceden el alcance digital.
