# Demanda y servicio de manutención U-45

El servicio se atiende con tres conductores residuales por turno y cuatro de
retráctil, uno en entrada y tres en producto terminado: siete titulares activos
por turno. Se mantienen cuatro
retráctiles activas y una reserva física común; esta reserva no es una persona
adicional ni cubre pausas o ausencias. El transporte horizontal automático (`18` AGV/AMR físicos: `14` activos + `4`
en reserva física `N+1`) es común. En el **cierre
presupuestario de P08**, la referencia adoptada son las retráctiles de almacén
tripuladas (`4` activas + `1` reserva física, relevo compartido) junto a
los tres conductores residuales por turno. Las
cinco retráctiles autónomas quedan como alternativa sin cotización por no
haberse consultado a fabricantes.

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

El DES residual, con pausas y bolsa de consumibles e incidencias, contrasta dos y
tres conductores sobre los mismos escenarios de muelle. Con el intercambio `1:1`
completo y `S-01/S-02` en la salida, dos se saturan en el estrés combinado y tres
quedan en el `68,5 %` de uso, por debajo del `80 %` fijado como criterio. Por eso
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

- **Dotación mínima.** Tanto con llegadas gaussianas como con Poisson, con
  tiempos de referencia (factor 1) y con factor 1,25 es **2+2**: 2+1 deja
  producto terminado en el 90,15 % (gaussiana) / 89,98 % (Poisson). Con factor
  1,50 hacen falta **3+2** (entrada supera el 96 % con dos). Un pool de tres
  conductores entre zonas, con 120 s de traslado, no cumple (99,0 % / 94,79 %);
  con cuatro cumple (83,55 % / 80,34 %), por el coste de los traslados. En las
  configuraciones saturadas la ocupación ofrecida supera el 100 % (p. ej., 1+1
  con factor 1,5: 192,98 % en entrada y 135,03 % en producto terminado, con
  18.463 y 4.671 misiones pendientes al cierre).
- **Sensibilidad de espera.** Con 2+2 y factor 1, la espera p95 pasa de
  0,0 s (entrada y producto terminado) con llegadas gaussianas a **149,86 s y
  98,29 s** con llegadas Poisson; en 2+1, producto terminado sube de 104,44 s
  a 2.383,20 s.
- **Efecto de pausas y averías (gaussiana).** Con 2+2 y factor 1, la ocupación
  pasa de 62,55 % y 43,78 % (entrada y producto terminado) sin pausas ni
  averías a 64,35 % y 44,99 %, con una capacidad perdida del 2,75 % y unas
  90 averías en 720 h, 77 de ellas cubiertas por la reserva física. Sin
  relevistas la capacidad perdida sube al 13,58 % y la espera p95 de entrada,
  a 299,62 s.
- **Reserva y buffer.** Sin reserva física, la espera máxima de entrada llega
  a 6.363,31 s con cola de 64 misiones, frente a 2.643,40 s y 30 en el caso
  completo; el 0,299 % de las misiones de entrada desborda el buffer P&D. Con
  prioridad o sin ella, el p95 es el mismo.

El resultado no valida buffers físicos ni rotura de stock: no hay inventario ni
plazos de reposición, y el factor humano sigue siendo hipotético. Las bajas
por ausencia no se simulan aquí (las cubre la reserva del cuadrante). Los ciclos proceden del modelo
automático y no de mediciones.

La `referencia_automatica` usa las mismas llegadas y ciclos con 2+2 y añade
recarga y microparadas técnicas; su espera p95 es 458,12 s en entrada y 199,67 s
en producto terminado. Las diferencias de disponibilidad impiden atribuir el
contraste solo al tiempo humano. La reserva no interviene en nominal. La
medición física de ciclos humanos, maniobras y capacidad real con carga queda
fuera del alcance digital del TFG (al no existir planta ni consulta a
proveedores). Véanse [costes de manutención](costes-manutencion.md) e
[intralogística automatizada](intralogistica-automatizada.md).

**Reasignación con traslado de vacíos de terminado a `ALM-PT`.** Si se ejecuta
el [traslado de los `603` vacíos de terminado a `ALM-PT`](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)
([`evaluar_traslado_vacios_alm_pt_u45.py`](../scripts/simulacion/evaluar_traslado_vacios_alm_pt_u45.py),
`traslado-vacios-alm-pt-u45.json#/retractiles`), los `150.000` ciclos/año de
retornables pasan de `ALM-ENT` a `ALM-PT` (`0,65 / 1,75` puestos equivalentes):
- **`2+2`** supera el `85 %` en `ALM-PT` (`90,3 %` en factor `1,0`, saturado en
  `1,25`) y **`pool 4`** queda descartado (`92,3 %` gaussiana / `86,3 %` Poisson
  en `1,0`).
- **`1+3`** (`1` en `ALM-ENT` + `3` en `ALM-PT`, conservando `4` retráctiles
  activas, `1` reserva y `4` conductores/turno) cumple `<= 85 %` en factor `1,0`
  (`66,9 / 60,1 %`) y `1,25` (`83,7 / 75,2 %`) tanto en gaussiana como en
  Poisson, con relevo, reserva y **respaldo cruzado excepcional**
  `ALM-PT → ALM-ENT` (`120 s` de traslado) únicamente ante doble avería
  simultánea. Con esa regla
  ([`comprobar_salvaguardas_retractiles_u45.py`](../scripts/simulacion/comprobar_salvaguardas_retractiles_u45.py),
  `salvaguardas-retractiles-u45.json`) la espera máxima en `ALM-ENT` baja de
  `2,3–3,1 h` a `0,08–1,24 h`, con `2–3` cesiones por cada `720 h` y `ALM-PT` por
  debajo del `76 %`. El efecto de esa espera en las líneas no se ha simulado.
  Tras un corte de suministro, con factor `1,25`, una retráctil de `ALM-PT` apoya a
  `ALM-ENT` dos horas por turno
  ([recuperación](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).
- **Vacíos de preforma (`151.734` ciclos/año, solución adoptada):** se sacan de
  `ALM-ENT 5N` a un **carril de retorno cubierto en suelo en `OP-IN`** (intercambio
  `1:1` por contrapesada de muelle, retorno por AGV a cabecera Este de `OP-IN` y
  desbordamiento excepcional a los huecos liberados de `ALM-ENT` en
  cortes de `24–48 h`), descartando `2+3`. La carga `1:1` de vacíos en los
  muelles la absorbe el **3.º conductor residual**
  ([distribución en planta](distribucion-planta.md#efecto-del-abastecimiento-de-culata-en-planta)).
