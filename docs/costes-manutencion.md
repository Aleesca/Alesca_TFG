# P05 · Relevos y comparación económica parcial

El [cálculo reproducible](../scripts/plantilla/costes_manutencion_u45.py) imprime
las claves `casos` y `economia`. Parte del dimensionado de
[relevistas](../scripts/plantilla/dimensionar_relevistas_u45.py), el
[cuadrante](../scripts/plantilla/cuadrante_anual_u45.py) y las tarifas de
[manutención](../scripts/fabricacion/calcular_costes_estanterias_manutencion.py).
Se ejecuta con `scripts/uv.ps1 run --locked python scripts/plantilla/costes_manutencion_u45.py`.

Para P02 se consideran por separado muelles y auxiliares, y almacén. En el
contraste tripulado hay cuatro puestos simultáneos de almacén: dos en ENT y
dos en PT, con una quinta retráctil física de reserva. Son una hipótesis basada
en el parque activo de la [intralogística](intralogistica-automatizada.md), no
una simulación de conductores tripulados. El relevista de almacén no cubre
muelles. Se comparte entre ENT y PT: el trayecto entre centroides es de 85,0 m
(70,8 s; 152,8 s con esquinas en el peor caso) y cabe en los 300 s reservados
en el contraste aislado (`relevistas-pausa-u45.json#/relevo_almacenes`, con
`primero = 0`; frente a 360 s reservados en la secuencia efectiva de P05 con
`primero = 1`). Un único relevista para los cuatro titulares no cabe (416 min frente
a 344 min de franja, con capacidad de tres titulares); hacen falta dos por turno
con o sin compartir, y la nómina pasa de 8 a 7. Medición en
`data/fabricacion/resultados/relevistas-pausa-u45.json#/relevo_almacenes`. No se
simula el tráfico real de conductores ni la colisión con otros recorridos.

En `casos`, cada grupo contiene titulares, relevistas, secuencias, nóminas con
y sin reserva y comprobación del cuadrante adicional. La reserva de ausencias
es estadística y no garantiza bajas simultáneas. Las competencias, los tiempos
de recorrido y la concesión nominativa de vacaciones siguen pendientes de
acreditación. El contraste de [muelles y auxiliares](../scripts/plantilla/contrastar_conductores_residuales.py)
no simula recorridos, equipos ni almacén tripulado; no demuestra igual servicio
entre alternativas.

En `economia` se separan el CAPEX común, las licencias y amortización comunes,
los diferenciales y la nómina de los grupos comparados. El tercer conductor
supone una tercera contrapesada física adicional, sin reserva física adicional.
La referencia de cinco retráctiles usa el precio **tripulado** existente para
ambas alternativas como base algebraica, no como precio de autónomas. La
anualidad es parcial: amortización lineal al 10 %, licencias y nómina, sin
financiación ni costes de operación o integración no valorados. El umbral de
`economia/*/umbral_sobrecoste_5_autonomas_eur` es el sobrecoste inicial conjunto
máximo frente a esa referencia para igualar la anualidad parcial de la opción
tripulada con relevo compartido de almacén, manteniendo constantes las demás
partidas; no es una cotización ni incorpora diferencias de mantenimiento,
implantación, disponibilidad o vida útil. Una cifra negativa indicaría que ni
siquiera la referencia tripulada alcanzaría el equilibrio bajo esos supuestos.

## Qué importe debe contrastarse en P06

La inversión común es de 1.840.868,33 € en `economia/*/capex_comun_eur`.
Incluye dos contrapesadas. La opción tripulada añade 171.140 € por las
cinco retráctiles. Para las opciones automáticas se sustituye ese importe
por el precio conjunto de las cinco autónomas y se añaden 20.400 € si se
incorpora la tercera contrapesada. La inversión de integración se presupuesta
aparte. Las licencias de las cinco unidades solo se mantienen en automático.

Con los [relevos por competencia](dimensionado-plantilla.md#relevistas-de-pausa),
la anualidad parcial tripulada es de 1.193.629,51 € con el relevo compartido
(`economia/tripulado_*/anualidad_parcial_referencia_eur`). Frente a ella, el límite de sobrecoste inicial conjunto de las cinco autónomas es
6.009.874 € con dos conductores residuales y 4.816.246 € con tres. Los
límites suponen que la automatización no introduce otros gastos diferenciales.
P06 debe descontar de ese margen las adaptaciones e integración específicas
y considerar por separado las diferencias anuales de soporte, energía,
mantenimiento y licencias. No procede aplicar la amortización de vehículos
a todo el contrato.

Antes de elegir, P06 debe verificar las [interfaces y maniobras](intralogistica-automatizada.md#responsabilidad-de-cada-traslado)
y acreditar que se mantiene el [servicio](servicio-manutencion.md). El precio
de la retráctil tripulada no acredita el ahorro de automatizar.
