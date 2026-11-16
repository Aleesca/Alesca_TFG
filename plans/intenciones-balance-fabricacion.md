# Lagunas de cálculo del balance

La vista común y el balance condicionado ya están en las
[rutas](../docs/rutas-fabricacion.md#consulta-común-de-tiempos) y en la
[distribución](../docs/distribucion-planta.md#recuento-nominal-de-puestos).
Aquí solo queda lo que impide un cálculo. No se inventan cifras. Si una
laguna exige una decisión nueva, se pregunta al alumno antes de buscar fuentes.

## Carga manual de culata

Falta `operario_s` y el solape. Los `720 s` de control de `CUL-01` y los
`600 s` de `CUL-04` no separan presencia de operario y ciclo automático.

Impide la carga manual de culata y la dotación conjunta.

Separar, en cada control, la parte con operario y la frecuencia de ensayo
de `CUL-R` y `CUL-04`. Hasta entonces el manual de culata sigue en `ND`.

## Atención de cigüeñal

Los `429 s/entrada` ya son la suma de `operario_s`. Falta el reparto
interno y cualquier intervalo de atención simultánea. En `OP-80` la carga
y descarga son `15 s/pieza` y el operario `10 s/pieza`.

Impide convertir esa suma en operarios o en concurrencia.

Repartir `operario_s` de `OP-10`, `OP-120` y `OP-140` entre carga, control
en línea y ensayo por lote. No usar el total como plantilla.

## Preparaciones y lavado

El lote de 20 y los grupos de culata son hipótesis. `OP-30`, `OP-40` y
`OP-50` suman tres reglajes de `600 s` en un solo amarre. Los lotes de
culata (`20`), tapa (`1.000`) y cigüeñal (`200` o `1.000`) no son el mismo
criterio. El lavado de tapa es de 4 piezas; el de culata, de una; `OP-120`
tiene `piezas_simultaneas` 1.

Impide dar por verificada una sola ocupación de preparación y validar el
balance.

Por recurso, anotar el cambio de referencia real y si el amarre del
turn-mill lleva uno o tres reglajes. El reparto actual sigue condicionado.

## Laboratorio compartido

La tapa aporta `1.264,4 h/año` de CMM y `252,9 h/año` de extracción.
`capacidad_libre_acreditada` es falso. `CUL-04` y `OP-140` no separan
equipo ni frecuencia. Los `30 s` de la brida están dentro de los `96 s`
de `OP-140` y no están asignados a proceso ni a auxiliares.

Impide la carga conjunta y el margen de CMM y de extracción.

Fijar tiempo y frecuencia de CMM y de ISO 16232 en `CUL-04`, `OP-140` y
`OP-120`. Sumar solo cargas compatibles y no volver a contar la auditoría
de tapa.

## Precedencia

Las filas no tienen campo de precedencia. La secuencia está en los
diagramas de ruta.

No hay cifra que calcular. El orden de la vista no es la ruta.
