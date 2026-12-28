# Intenciones para decidir el personal con los tiempos a pie corregidos

El motor ya cobra las [distancias reales](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo). Con ellas
quiero saber si la planta aguanta con la gente que tiene y, si no, cómo repartirla. Misma rama y misma PR,
`fix/simulacion-tiempos-a-pie`.

## Fase 1 · Decidir el personal

La culata ya está repartida en [cuatro cuadrillas](../docs/dimensionado-plantilla.md#recorridos-y-salida-al-aseo). Falta ver
si aguanta el año entero.

- **`OP-30–50`.** Una persona sola lleva cuatro máquinas. Con descargar y cargar en la misma visita puede bastar. Si no, hay que
  reforzarla o reorganizarla.
- Añadir personal o mover máquinas queda como último recurso.

Se me enseña el resultado y decido yo. Si la planta aguanta, se mantienen el personal y las reglas.

## Fase 2 · Repetir los resultados y cerrar

[`comprobar_resultados.py`](../scripts/infra/comprobar_resultados.py) falla en la CI si un resultado guardado no corresponde a
la planta actual. [`ensayar_ausencias.py`](../scripts/simulacion/ensayar_ausencias.py) va antes que las
campañas, porque su tabla decide las cesiones entre zonas. Hay que volver a guardar los productores que usan el motor y repetir cuatro grupos de campañas
anuales: fiabilidad del plazo, averías por tipo, respuesta a averías y prueba conjunta. La PR no se puede cerrar sin eso.

Se hace una sola vez, con el motor y el personal ya decididos. Se me avisa antes con la lista y lo que tardan, y se lanzan
solo con mi visto bueno, en los ocho núcleos de rendimiento.

Al cerrar se revisan las afirmaciones de `docs/` que dependen de estos resultados: qué familia limita el plazo, bajas que tolera
culata, máquinas de reserva, holgura con averías largas y colas de culata en `ALM-ENT`.

**Está bien si** la producción y el personal se explican por las distancias y por lo que yo haya aprobado, la documentación
afectada recoge las decisiones sin cifras de resultados y la CI pasa.

## Límites

- Fuera: la velocidad de 1,2 m/s, la duración de las tareas, el plano, el parque de máquinas y el viaje medio de los
  mantenedores.
- `push`, PR y fusión necesitan mi visto bueno. No se toca `TFG_Memoria/`.
