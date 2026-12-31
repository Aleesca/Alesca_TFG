# Contraste anual pendiente del motor DES

Mantener bloqueadas las campañas completas hasta cerrar la revisión de la solución de
reglaje por intervención y autorizar el recálculo anual. Las hipótesis y los contrastes
cortos están en el [criterio de modelado](../docs/criterio-modelado-evaluacion.md) y en el
[productor de sensibilidades](../scripts/simulacion/sensibilidades_motor_des.py).

Pendiente de revalidación anual cuando se levante el bloqueo:

- Ejecutar `--anual` en `scripts/simulacion/sensibilidades_motor_des.py` para contrastar a
  semillas iguales la nueva base por intervención (`referencia` y `sin_verificar_reglaje`)
  frente a los casos históricos `20`/`1.000` (`culata_20`, `culata_1000` y variantes sin
  verificación).
- Revalidar el plazo anual, las colas, el WIP, las caminatas, la utilización, las
  sensibilidades de desgaste y el respaldo de `CUL-03` a `TAP-03` con las reglas revisadas.
- Comprobar qué banco limita el flujo, incluido `TAP-01`, y si la elección de reparto se
  sostiene.
- Recalcular los estudios cuyas `huella_planta` hayan cambiado, comprobar los resultados
  guardados en SQLite e incorporar la decisión al criterio antes de retirar este plan.
