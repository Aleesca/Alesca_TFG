# Intenciones pendientes de comprobar en U-45

Tras cerrar P01–P08 y adoptar la cobertura continua con pausas de 10+20+10
minutos, quedan cálculos o simulaciones que los documentos dan por no
comprobados. 

Orden propuesto: primero A, porque hoy incumple el criterio de cobertura;
después B, para que las cifras de base no arrastren el calendario de oleadas;
C y D antes de fijar obra; E solo si se decide buscar tarifas. Al incorporar
cada bloque a su documento, retirarlo de aquí. Retirar el archivo al vaciarlo.

## A · Cobertura de pausas con bajas

1. **Huecos de relevista.** En todos los grupos hay turnos en los que falta
   un relevista y nadie puede cubrirlo; en culata y lavado, más de la cuarta
   parte ([baja de un relevista](../docs/dimensionado-plantilla.md#relevistas-de-pausa),
   `bajas_relevistas` de [dimensionar_relevistas_u45.py](../scripts/plantilla/dimensionar_relevistas_u45.py)).
   Quiero saber quién más puede cubrir sin retrasar pausas. Comparar una
   reserva propia de relevistas por grupo, habilitaciones cruzadas limitadas
   entre grupos contiguos y el coste de cada opción. Fijar el objetivo de
   turnos sin hueco antes de dimensionar.
2. **Ausencias fuera del modelo.** El sorteo supone bajas diarias
   independientes y deja fuera las largas y las de causa común
   ([ausencias](../docs/dimensionado-plantilla.md#ausencias-y-sustituciones-por-competencia)).
   El caudal tampoco recoge las de calidad, manutención y coordinación.
   Quiero ver si alguna de ellas cambia la reserva o el plazo.
3. **Mandos con bajas.** Simular las cesiones entre grupos junto con los
   relevistas de P02 y validar con bajas el cuadrante de mandos y sustitutos
   ([mandos por turno](../docs/mandos-turno.md)). Comprobar la atención entre
   zonas que condiciona la opción de seis mandos y si la coordinación común
   de logística, mantenimiento y calidad responde cuando coinciden incidencias.

## B · Parámetros heredados del calendario de oleadas

4. **Pausa de 20 minutos.** Sigue en `PAUSA_S` de
   [simular_cobertura_turno_u45.py](../scripts/plantilla/simular_cobertura_turno_u45.py).
   Además de descripciones y un reparto informativo, descuenta 705 h de
   pausas a los técnicos y ensaya el preventivo compartido con 20 minutos
   por técnico ([cobertura de mantenimiento](../docs/dimensionado-plantilla.md#cobertura-de-mantenimiento-por-turno)).
   Quiero pasar a 10+20+10, o a la cobertura de sus relevistas, y comprobar
   si cambian la disponibilidad y las opciones de refuerzo de mantenimiento.
5. **Resultados con oleadas.** Salvo las claves nuevas, los resultados de
   saturación, colas y plazo del
   [criterio de evaluación](../docs/criterio-modelado-evaluacion.md#cobertura-continua-y-alcance-de-la-comparación)
   corresponden a las ocho oleadas. Decidir cuáles se rehacen con cobertura
   continua y retirar los superados. La
   [campaña de 299 años](../docs/criterio-modelado-evaluacion.md#decisión-sobre-una-campaña-de-fiabilidad)
   queda aplazada por decisión del usuario; si se retoma, fijar antes la
   aceptación e incluir las bajas de relevistas y el suministro.

## C · Manutención y recorridos

6. **Relevista compartido entre almacenes.** Se presupuestan relevos
   independientes en ENT y PT hasta comprobar el recorrido
   ([costes de manutención](../docs/costes-manutencion.md)). Medir ese
   trayecto con la matriz de centroides que ya usa
   [dimensionar_relevistas_u45.py](../scripts/plantilla/dimensionar_relevistas_u45.py)
   y, si cabe, actualizar nómina, presencia en SUP-08 y cierre P08.
7. **Colas tripuladas.** El contraste 2+1 / 2+2 no incluye pausas, relevos,
   averías, prioridades ni buffers, y cuatro conductores son una dotación
   provisional ([servicio de manutención](../docs/servicio-manutencion.md)).
   Añadirlos al DES y buscar la dotación mínima que cumpla el umbral.
8. **Simultaneidad de tráfico.** Faltan tiempos y prioridades de paso en los
   cruces, el conflicto dinámico entre vehículos, el circuito de portapiezas
   y la integración de relevos y auxiliares
   ([encaje de la manutención](../docs/intralogistica-automatizada.md#encaje-de-la-manutención-en-u-45)).
   Ensayar primero el paso alterno en el troncal de 5 m.
9. **Reservas en planta.** Dibujar polígonos libres para apartaderos,
   estaciones de carga y rescate de P06, y comprobar barridos y puertas
   ([aparcamiento y recorridos](../docs/distribucion-planta.md#aparcamiento-y-continuidad-de-recorridos)).

## D · SUP-08 y aparcamiento sin ampliar

Con los relevistas desfasados caben vestuarios, tornos y el aparcamiento
minuto a minuto
([encaje de la plantilla ampliada](../docs/distribucion-planta.md#encaje-de-la-plantilla-ampliada)).
Quiero agotar los ajustes organizativos antes de proponer obra.

10. **Comedor.** Faltan 2 servicios en operación y 14 en arranque. Construir
    las tandas a partir de la secuencia de pausas y de `punta_sup08`, y ver
    si un reparto de pausas o un tercer servicio lo absorbe.
11. **Duchas y taquillas.** En la punta faltan 4 duchas sobre 16 y 127
    taquillas (72 ya faltaban). Asignar personas y competencias a los ocho
    grupos de cambio de turno y comprobar si un reparto distinto reduce la
    punta de duchas. Revisar qué personas necesitan taquilla propia.
12. **Aparcamiento por dos turnos completos.** Con esa regla y el reparto
    modal de 0,85 faltan 14 plazas en operación y 24 en arranque. Decidir si se mantiene como requisito
    o vale la comprobación minuto a minuto.
13. **Servicios diurnos.** Hacer el cuadrante de recepción y comprobar la
    disponibilidad de anfitriones para los cuatro grupos de visitas
    ([servicios de planta](../docs/servicios-planta.md)).

## E · Partidas sin tarifa

14. Falta el precio de las cinco autónomas, de los soportes y cunas de
    culata, de los consumos por ciclo y recarga, del mantenimiento
    diferencial, de las renovaciones y licencias de integración, y del
    catering de visitas ([costes de fabricación](../docs/costes-fabricacion.md)).
    Preguntar al usuario antes de buscar fuentes. Solo se suman con tarifa
    pública verificable.

## Fuera de estas intenciones

La ergonomía queda cerrada con la decisión de 40 minutos en 10+20+10; sin
datos de exposición no se aplica el método de evaluación. Tampoco se pueden
comprobar digitalmente los registros de portería y báscula, las frecuencias
físicas de `QT-*` y `W-03B`, los fallos reales por especialidad y los plazos
OEM, las ofertas de proveedores, la confirmación municipal del uso, el
levantamiento de limpieza ni las llegadas reales a tornos. Siguen como
límites en sus documentos.
