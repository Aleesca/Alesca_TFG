# Intenciones para resolver la trayectoria CIG-02E

## Problema y objetivo

Determinar si la herramienta puede retirar la reserva y el labio de la
transición del quinto apoyo sin dañar la pieza ni perder las referencias de
amarre. Si la trayectoria ensayada falla, ajustar la secuencia, herramienta
o amarre y repetir la comprobación hasta disponer de una solución de estudio
viable o identificar una limitación concreta.

Los antecedentes geométricos están en el [diseño de estudio](../docs/diseno-fabricacion-estudio.md)
y la secuencia y los tiempos en la [ruta de fabricación](../docs/rutas-fabricacion.md).
Este documento recoge intenciones; no cambia por sí mismo la definición vigente
ni autoriza a desarrollar la memoria.

## Qué se sabe

Fusion identifica la cara objetivo en X=−76 mm y la cara exterior de H4 en
X=−75 mm. La [franja del labio medida](../scripts/fusion_medir_labio_cig_02e.py),
entre esas caras y fuera del cilindro R17, contiene 2.209,587 mm³. La
prolongación ideal del cono no mecaniza por sí sola la cara.

El [conjunto detallado de Tool Library](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/SDJCR-DCMT08-conjunto-detallado.stp)
identifica en su modelo CAD la pose a 87° de la DCMT R0,8 en el SDJCR. El
solape nominal de 0,163 mm³ entre sus sólidos no demuestra incompatibilidad
comercial. La arista de punta incluye las direcciones normales a la cara y al
cono, sin que ello demuestre la generación de la pieza.

El [ensayo secuencial local](../scripts/fusion_secuencia_cara_cig_02e.py)
examina cuatro capas de refrentado con retirada ideal de toros de nariz y giro
muestreado. En las posiciones comprobadas no detecta intersección del mango con
el material previo, de la plaquita con el objetivo ni del conjunto con el anillo
de apoyo próximo. La plaquita queda axialmente separada al menos 4,5 mm de las
caras cilíndricas Ø64,6 de H4 en ese ensayo. La intersección de la plaquita con
el material previo mezcla posible corte y contacto de zonas no cortantes. Los
toros incluyen zonas que no son filo y el muestreo deja huecos: no demuestran
retirada efectiva, enlaces, perfilado del cono ni transferencia.

En ese ensayo ideal a paso radial 0,2 mm quedan 4,860 mm³ en la franja R>17 y
39,729 mm³ en toda la región local R>16. De estos últimos, 34,869 mm³ son la
corona 16<R≤17 del cilindro aún sin terminar. Esos residuos no son una cota
del material sin cortar por el filo real. El cilindro R17 se invade en la alternativa ideal que acerca el
centro de nariz hasta R17, por lo que debe resolverse el orden respecto al amarre.
Un ensayo anterior de quince poses de la plaquita completa en doce ángulos, sin
traza reproducible, es solo antecedente exploratorio y no valida ni descarta
la trayectoria. Los detalles y límites vigentes están en el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md#reserva-local-de-la-transición-del-quinto-apoyo).

La [propuesta de transferencia](../docs/rutas-fabricacion.md#cigüeñal) usa
dos apoyos Ø64,6 y plantea liberar primero el extremo opuesto a la brida. Se
propone como referencia axial sustituta la cara terminada de nariz, cuya relación
con el tope preparado de brida debe medirse antes de liberar este último. Falta
comprobar el contacto, la maniobra y el arrastre al retirar las cajeras. El presupuesto A/C
trata excentricidad y fase; no fija una tolerancia axial para esta transferencia.
Los anillos cribados no acreditan transmisión de par, resistencia del amarre ni
la maniobra completa.

## Trabajo previsto

1. Completar en Fusion la definición del material que debe retirarse y del que
   debe conservarse durante cada toma, incluidas las reservas de rectificado y
   las superficies que se usan como apoyo o referencia.
2. Comprobar una secuencia con entrada, pasadas del cono, mecanizado de la cara,
   enlaces y salida. Representar el giro y el avance del filo activo para
   distinguir la retirada del contacto de las zonas no cortantes, y actualizar
   el material entre pasadas. Indicar el alcance y la precisión del muestreo.
3. Comprobar mango y plaquita contra el material presente y un amarre
   representativo, incluida la protección de reservas. Definir la referencia
   axial sustituta, su criterio de control y la transferencia entre tomas antes
   de retirar las cajeras. Justificar también la sujeción y el par de corte.
4. Si falla, identificar el obstáculo y ensayar una alternativa proporcionada,
   como separar las pasadas, cambiar su orden o modificar la orientación de la
   herramienta o la posición del amarre. No dar por inviable el proceso por una
   criba insuficiente ni darlo por viable sin comprobar la retirada y el acceso.
5. Contrastar las decisiones operativas con fuentes técnicas. Determinar el
   recorrido y tiempo de estudio y desglosar su relación con los 180 mm
   equivalentes de CIG-02E, que también incluyen los extremos y las cajeras;
   evitar contar dos veces corte, auxiliares o preparación. Propagar cualquier
   cambio justificado a la ruta y al recuento de puestos.

## Criterio de terminación

Documentar una trayectoria y una transferencia de estudio verificables, o una
limitación concreta que impida adoptarlas, con sus hipótesis y consecuencias.
La comprobación debe ser proporcionada al TFG: no exige cualificación industrial
ni ensayo de taller para formular el estudio. Actualizar los documentos dueños,
comprobar el consumo único de tiempos y las verificaciones afectadas; retirar este
plan cuando deje de contener trabajo pendiente.
