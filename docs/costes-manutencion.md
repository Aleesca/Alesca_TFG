# Relevos de manutención y comparación económica parcial

El [cálculo reproducible](../scripts/plantilla/costes_manutencion.py) imprime
las claves `casos` y `economia`. Parte del dimensionado de
[relevistas](../scripts/plantilla/dimensionar_relevistas.py), el
[cuadrante](../scripts/plantilla/cuadrante_anual.py) y las tarifas de
[manutención](../scripts/fabricacion/calcular_costes_estanterias_manutencion.py).
Se ejecuta con `scripts/uv.ps1 run --locked python scripts/plantilla/costes_manutencion.py`.

Para dimensionar los relevistas se consideran por separado muelles y auxiliares, y almacén. En el
contraste tripulado hay cuatro puestos simultáneos de almacén: dos en ENT y
dos en PT, con una quinta retráctil física de reserva. Son una hipótesis basada
en el parque activo de la [intralogística](intralogistica-automatizada.md), no
una simulación de conductores tripulados. El relevista de almacén no cubre
muelles. Se comparte entre ENT y PT: el trayecto entre centroides cabe en el
tiempo reservado, tanto en el contraste aislado como en la secuencia efectiva de
relevos. Un único relevista para los cuatro titulares no cabe, porque cada relevista
cubre como máximo tres; hacen falta dos por turno con o sin compartir, y
compartirlos ahorra nómina. Medición en
`data/fabricacion/resultados/relevistas-pausa.json#/relevo_almacenes`. No se
simula el tráfico real de conductores ni la colisión con otros recorridos.

En `casos`, cada grupo contiene titulares, relevistas, secuencias, nóminas con
y sin reserva y comprobación del cuadrante adicional. La reserva de ausencias
es estadística y no garantiza bajas simultáneas. La acreditación de
competencias, los tiempos reales de recorrido y la concesión nominativa de
vacaciones quedan fuera del alcance digital del TFG. El contraste de [muelles y auxiliares](../scripts/plantilla/contrastar_conductores_residuales.py)
no simula recorridos, equipos ni almacén tripulado; no demuestra igual servicio
entre alternativas.

En `economia` se separan el CAPEX común, las licencias y amortización comunes,
los diferenciales y la nómina de los grupos comparados. Las dos alternativas
llevan los mismos conductores residuales, con una contrapesada por conductor y
sin reserva física.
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

## Alcance cerrado y umbral para futura cotización

La inversión común, con las contrapesadas de muelle, está en
`economia/*/capex_comun_eur`. La opción adoptada añade las cinco retráctiles
tripuladas y constituye la **referencia presupuestaria del coste industrial de planta**, con
limpieza externa
([costes de fabricación](costes-fabricacion.md#coste-industrial-de-planta-para-v300000)).
Las cinco retráctiles autónomas (`ALM_5N_RETRACTIL`) quedan como alternativa
sin cotización por no haberse consultado a fabricantes; en una futura petición
de oferta se sustituiría el importe tripulado por el precio conjunto de las
cinco autónomas, presupuestando la integración aparte. Las licencias de las cinco
unidades solo se mantienen en automático.

Con los [relevos por competencia](dimensionado-plantilla.md#relevistas-de-pausa),
la anualidad parcial tripulada con el relevo compartido está en
`economia/almacen_tripulado/anualidad_parcial_referencia_eur`.
Frente a ella, el umbral de sobrecoste inicial conjunto de las cinco autónomas
se conserva como criterio de
viabilidad futura: en caso de solicitarse ofertas reales a fabricantes, habría
que descontar las adaptaciones e integración específicas y evaluar aparte
mantenimiento, energía, soporte y licencias diferenciales.

Las [interfaces y maniobras](intralogistica-automatizada.md#responsabilidad-de-cada-traslado)
y la validación física del [servicio](servicio-manutencion.md) quedan fuera del
alcance digital del TFG. El precio de la retráctil tripulada no acredita el
ahorro de automatizar.
