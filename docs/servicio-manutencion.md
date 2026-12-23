# Demanda y servicio de manutención U-45

El servicio se atiende con tres conductores residuales por turno y cuatro de
retráctil, uno en entrada y tres en producto terminado. Se mantienen cuatro
retráctiles activas y una reserva física común; esta reserva no es una persona
adicional ni cubre pausas o ausencias. El transporte horizontal automático es
común. En el **cierre presupuestario de P08**, la referencia adoptada son las
retráctiles de almacén tripuladas (`4` activas + `1` reserva física, relevo
compartido) junto a los tres conductores residuales por turno. Las cinco
retráctiles autónomas quedan como alternativa sin cotización por no haberse
consultado a fabricantes.

El cálculo reproducible es [servicio_manutencion_u45.py](../scripts/plantilla/servicio_manutencion_u45.py).
Lee las claves `desglose_cargas_y_flujos_u45/almacenes_5n` y
`parametros_base` del resultado de
[dimensionar_intralogistica_u45.py](../scripts/simulacion/dimensionar_intralogistica_u45.py)
y `escenarios/S4_estres_combinado` de
[contrastar_conductores_residuales.py](../scripts/plantilla/contrastar_conductores_residuales.py).
Los datos originales incluyen ciclos de entrada, salida y retornables; no se
vuelven a sumar los recorridos horizontales ni S-01/S-02 a esos ciclos.

El cociente entre horas anuales de ciclo y apertura descartó dos personas en
total, porque no cubrían ni la carga media agregada. Tres compartidas tampoco
bastaban como argumento, porque una ocupación media no demuestra respuesta
simultánea en ambas zonas. El umbral orientativo de planificación empleado en el
cálculo es el `85 %` de ocupación.

Los ciclos proceden del modelo automático, no de mediciones humanas. El script
repite la carga con factores 1,25 y 1,50 sobre el ciclo completo para explorar
tiempos humanos mayores; no son velocidades ni tiempos medidos. Pausas,
variación de maniobras, transferencia y desplazamiento entre zonas precisan
medición y un modelo de turnos antes de validar el servicio. El umbral es una
hipótesis de planificación, no una disponibilidad humana observada.

El DES residual, con pausas y bolsa de consumibles e incidencias, contrasta dos y
tres conductores sobre los mismos escenarios de muelle. Con el intercambio `1:1`
completo y `S-01/S-02` en la salida, dos se saturaban en el estrés combinado y
tres quedaban por debajo del `80 %` de uso fijado como criterio. Por eso
se [adoptan tres](dimensionado-plantilla.md#dos-frente-a-tres-conductores)
(`conductores-residuales-u45.json#/decision`).
Las cargas extra de cuarentena son sensibilidades, no frecuencias observadas.
El DES residual comparte conductores entre muelles y auxiliares y descuenta
pausas, a diferencia del cálculo de relevo P02. No representa recorridos, cruces ni medios físicos; sus resultados son
aplicables a la parte residual común, no certifican el servicio del almacén
tripulado añadido.

El [DES de colas tripuladas](../scripts/plantilla/colas_almacen_u45.py)
(`data/fabricacion/resultados/colas-manutencion-u45.json`) usa **semillas
independientes por zona** (`semilla + k`) con 720 h y tres réplicas, y añade
lo que antes faltaba: pausas 10+20+10 con el relevo compartido de
[costes de manutención](costes-manutencion.md) (ventanas de la secuencia de
[relevistas](dimensionado-plantilla.md#relevistas-de-pausa), sin inicio de
misión durante la entrega), averías de las retráctiles (disponibilidad 98 %,
reparación media 1.500 s, una reserva física común con 120 s de activación,
**asignada cronológicamente al ocurrir la avería**), prioridad de retirada a
taller en entrada y de expedición S-01 en producto terminado, y un buffer de
4 posiciones P&D por almacén que desborda a una cola exterior. El horizonte se
trunca a las 720 h registrando `llegadas_medias`, `terminadas_medias`,
`pendientes_medias` y `trabajo_pendiente_h`, y las pérdidas por ventana y
avería se imputan **por puesto y zona**. El criterio exige ocupación efectiva
y ofrecida sobre la capacidad restante no superior al 85 % por zona
(`busqueda/<factor>/minima_que_cumple`).

La base ensaya llegadas **gaussianas truncadas (`CV = 0,15`)** y la
sensibilidad `sensibilidad_poisson` repite la búsqueda con llegadas
**exponenciales/Poisson** (`hipotesis/distribucion_llegadas_*`).

Antes de trasladar los vacíos a `ALM-PT`, este DES daba `2+2` (entrada y
producto terminado) como dotación mínima; la sustituye el reparto `1+3` descrito
más abajo. La reserva física y los relevistas reducían la capacidad perdida y
las esperas, y la prioridad de despacho no cambiaba la espera p95. Las
ocupaciones, esperas y colas están en el registro.

El resultado no valida buffers físicos ni rotura de stock: no hay inventario ni
plazos de reposición, y el factor humano sigue siendo hipotético. Las bajas
por ausencia no se simulan aquí (las cubre la reserva del cuadrante). Los ciclos proceden del modelo
automático y no de mediciones.

La `referencia_automatica` usa las mismas llegadas y ciclos con 2+2 y añade
recarga y microparadas técnicas. Las diferencias de disponibilidad impiden
atribuir el contraste solo al tiempo humano. La reserva no interviene en
nominal. La medición física de ciclos humanos, maniobras y capacidad real con
carga queda fuera del alcance digital del TFG (al no existir planta ni consulta
a proveedores). Véanse [costes de manutención](costes-manutencion.md) e
[intralogística automatizada](intralogistica-automatizada.md).

**Reasignación con traslado de vacíos de terminado a `ALM-PT`.** Con el
[traslado de los vacíos de terminado a `ALM-PT`](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
([`evaluar_traslado_vacios_alm_pt_u45.py`](../scripts/simulacion/evaluar_traslado_vacios_alm_pt_u45.py),
`traslado-vacios-alm-pt-u45.json#/retractiles`), los ciclos de retornables pasan
de `ALM-ENT` a `ALM-PT`:
- **`2+2`** superaba el `85 %` en `ALM-PT` y **`pool 4`** quedó descartado.
- **`1+3`** (`1` en `ALM-ENT` + `3` en `ALM-PT`, conservando `4` retráctiles
  activas, `1` reserva y `4` conductores/turno) cumplía `<= 85 %` con factores
  `1,0` y `1,25`, tanto en gaussiana como en Poisson, con relevo, reserva y
  **respaldo cruzado excepcional** `ALM-PT → ALM-ENT` (`120 s` de traslado)
  únicamente ante doble avería simultánea. Esa regla acortaba la espera máxima
  en `ALM-ENT`
  ([`comprobar_salvaguardas_retractiles_u45.py`](../scripts/simulacion/comprobar_salvaguardas_retractiles_u45.py),
  `salvaguardas-retractiles-u45.json`). El efecto de esa espera en las líneas no
  se ha simulado. Tras un corte de suministro, con factor `1,25`, una retráctil
  de `ALM-PT` apoya a `ALM-ENT` dos horas por turno
  ([recuperación](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).
- **Vacíos de preforma (solución adoptada):** se sacan de `ALM-ENT 5N` a un
  **carril de retorno cubierto en suelo en `OP-IN`** (intercambio `1:1` por
  contrapesada de muelle, retorno por AGV a cabecera Este de `OP-IN` y
  desbordamiento excepcional a los huecos liberados de `ALM-ENT` en cortes de
  `24–48 h`), descartando `2+3`. La carga `1:1` de vacíos en los muelles la
  absorbe el **3.º conductor residual**
  ([distribución en planta](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).
