# Demanda y servicio de manutención U-45

El contraste de servicio mantiene como referencia dos conductores residuales por
turno con almacén automático y contempla un tercero si la respuesta auxiliar
exigida lo requiere. Para almacén con retráctiles tripuladas se toman
provisionalmente dos conductores en entrada y dos en producto terminado, además
de los dos residuales: seis titulares activos por turno. Se mantienen cuatro
retráctiles activas y una reserva física común; esta reserva no es una persona
adicional ni cubre pausas o ausencias. El transporte horizontal automático es
común. La comparación no decide todavía la alternativa ni su coste.

El cálculo reproducible es [servicio_manutencion_u45.py](../scripts/plantilla/servicio_manutencion_u45.py).
Lee las claves `desglose_cargas_y_flujos_u45/almacenes_5n` y
`parametros_base` del resultado de
[dimensionar_intralogistica_u45.py](../scripts/simulacion/dimensionar_intralogistica_u45.py)
y `escenarios/S4_estres_combinado` de
[contrastar_conductores_residuales.py](../scripts/plantilla/contrastar_conductores_residuales.py).
Los datos originales incluyen ciclos de entrada, salida y retornables; no se
vuelven a sumar los recorridos horizontales ni S-01/S-02 a esos ciclos.

Con los tiempos de ciclo existentes, el cociente entre horas anuales y apertura
da 1,25 puestos equivalentes en entrada y 0,88 en producto terminado. Dos
personas en total no cubren ni la carga media agregada. Tres compartidas tendrían
una ocupación media teórica del 71 %, pero esa media no demuestra respuesta
simultánea en ambas zonas. Con dos en entrada y una en producto terminado, esta
última alcanza el 87,7 % antes de pausas; supera el umbral orientativo de
planificación del 85 % empleado en el cálculo. Dos por zona respetan ese umbral
con los tiempos de referencia; el DES de colas tripuladas, más abajo, acredita
que 2+2 es el mínimo con pausas, averías y relevos.

Los ciclos proceden del modelo automático, no de mediciones humanas. El script
repite la carga con factores 1,25 y 1,50 sobre el ciclo completo para explorar
tiempos humanos mayores; no son velocidades ni tiempos medidos. Con factor 1,50
entrada supera el umbral incluso con dos conductores. Pausas, variación de
maniobras, transferencia y desplazamiento entre zonas precisan medición y un
modelo de turnos antes de validar el servicio. El umbral es una hipótesis de
planificación, no una disponibilidad humana observada.

El DES residual, con pausas y bolsa de consumibles e incidencias, contrasta dos
y tres conductores sobre los mismos escenarios de muelle. En el estrés combinado,
dos presentan ocupación del 72,54 %, espera elegible de camión p95 de 16,45 min
y auxiliar p95 de 42,97 min; con tres son 49,75 %, 16,31 min y 4,53 min,
respectivamente (`escenarios/S4_estres_combinado/con_bolsa_1500_h`); ambos
mantienen cero desviaciones externas en ese ensayo. El tercer conductor reduce
la espera. Se conserva el [criterio de respuesta de taller](dimensionado-plantilla.md#dos-frente-a-tres-conductores) si se exige un p95 auxiliar inferior a diez minutos o se supera el 80 % de utilización.
Las cargas extra de cuarentena son sensibilidades, no frecuencias observadas.
El DES residual comparte conductores entre muelles y auxiliares y descuenta
pausas, a diferencia del cálculo de relevo P02. No representa recorridos, cruces ni medios físicos; sus resultados son
aplicables a la parte residual común, no certifican el servicio del almacén
tripulado añadido.

El [DES de colas tripuladas](../scripts/plantilla/colas_almacen_u45.py)
(`data/fabricacion/resultados/colas-manutencion-u45.json`) reutiliza las
llegadas por zona y semilla con 720 h y tres réplicas, y añade lo que antes
faltaba: pausas 10+20+10 con el relevo compartido de
[costes de manutención](costes-manutencion.md) (ventanas de la secuencia de
[relevistas](dimensionado-plantilla.md#relevistas-de-pausa), sin inicio de
misión durante la entrega), averías de las retráctiles (disponibilidad 98 %,
reparación media 1.500 s, una reserva física común con 120 s de activación),
prioridad de retirada a taller en entrada y de expedición S-01 en producto
terminado, y un buffer de 4 posiciones P&D por almacén que desborda a una
cola exterior. El criterio es la ocupación sobre la capacidad restante, con
ventanas de pausa y bloqueos por avería descontados, no superior al 85 % por
zona (`busqueda/<factor>/minima_que_cumple`).

- **Dotación mínima.** Con tiempos de referencia (factor 1) y con factor 1,25 es
  **2+2**: 2+1 deja producto terminado en el 90,05 %. Con factor 1,50 hacen
  falta **3+2** (entrada pasa del 96,6 % con dos). Un pool de tres conductores
  entre zonas, con 120 s de traslado, no cumple (99 %); con cuatro cumple (83,5 %), por
  el coste de los traslados.
- **Efecto de pausas y averías.** Con 2+2 y factor 1, la ocupación pasa de
  62,55 % y 43,75 % (entrada y producto terminado) sin pausas ni averías a
  64,31 % y 44,99 %, con una capacidad perdida del 2,74 % y unas 90 averías en
  720 h, 78 de ellas cubiertas por la reserva física. Sin relevistas la
  capacidad perdida sube al 13,58 % y la espera p95 de entrada, a 299 s.
- **Reserva y buffer.** Sin reserva física, la espera máxima de entrada llega
  a 6.363 s con cola de 64 misiones, frente a 2.643 s y 30 en el caso completo;
  el 0,28 % de las misiones de entrada desborda el buffer P&D. Con prioridad o
  sin ella, el p95 es el mismo.

El resultado no valida buffers físicos ni rotura de stock: no hay inventario ni
plazos de reposición, y el factor humano sigue siendo hipotético. Las bajas
por ausencia no se simulan aquí (las cubre la reserva del cuadrante). Los ciclos proceden del modelo
automático y no de mediciones.

La `referencia_automatica` usa las mismas llegadas y ciclos con 2+2 y añade
recarga y microparadas técnicas; su espera p95 es 458,12 s en entrada y 199,67 s
en producto terminado. Las diferencias de disponibilidad impiden atribuir el
contraste solo al tiempo humano. La reserva no interviene en nominal. Quedan
pendientes el alcance y la capacidad con carga y maniobra. Véanse [costes de manutención](costes-manutencion.md)
e [intralogística automatizada](intralogistica-automatizada.md).
