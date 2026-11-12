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

La [criba en Fusion](../scripts/fusion_comprobar_cierre_ciguenal.py) evalúa
posiciones discretas del mango y la plaquita sobre estados intermedios ideales.
No demuestra que el filo genere esos estados ni comprueba la trayectoria completa
y la transferencia de amarre. La extensión del cono de ensayo no equivale por
sí sola a mecanizar la cara del labio.

En un ensayo exploratorio se restaron de la zona examinada quince poses de la
plaquita en doce posiciones angulares: quedaron aproximadamente 2.263,7 mm³
de 2.313,3 mm³ iniciales. Se usó el cuerpo completo de la plaquita con giro
muestreado, sin barrido continuo ni comprobación de colisiones durante el avance.
El resultado no valida ni descarta la trayectoria. La pose de montaje del modelo
de plaquita es una hipótesis; su solape aislado con el mango no demuestra
incompatibilidad comercial ni justifica rediseñar el asiento por sí solo.

## Trabajo previsto

1. Usar el MCP de Fusion para identificar el material que debe retirarse y el
   que debe conservarse, incluidos el objetivo y las reservas de los apoyos
   premecanizados. Comprobar las referencias y las unidades de los modelos.
2. Definir una secuencia con entrada, pasadas del cono, mecanizado de la cara
   del labio, enlaces y salida. Representar el giro de la pieza y el avance del
   filo de forma que se pueda comprobar la retirada, distinguiéndola de una
   envolvente ideal o de una colisión. Indicar el alcance y la precisión de la
   comprobación si se emplea un muestreo.
3. Comprobar el mango y la plaquita contra el material aún presente y contra un
   amarre representativo; proteger las superficies que deben quedar. Definir la
   transferencia entre tomas sobre apoyos premecanizados y los controles de
   referencia antes de retirar las cajeras y otras referencias iniciales.
4. Si falla, identificar el obstáculo y ensayar una alternativa proporcionada,
   como separar las pasadas, cambiar su orden o modificar la orientación de la
   herramienta o la posición del amarre. No dar por inviable el proceso por una
   criba insuficiente ni darlo por viable sin comprobar la retirada y el acceso.
5. Contrastar las decisiones operativas con fuentes técnicas. Determinar el
   recorrido y tiempo de estudio y su relación con los 180 mm equivalentes ya
   previstos en CIG-02E; evitar contar dos veces corte o auxiliares. Propagar
   cualquier cambio justificado a la ruta y al recuento de puestos.

## Criterio de terminación

Documentar una trayectoria y una transferencia de estudio verificables, o una
limitación concreta que impida adoptarlas, con sus hipótesis y consecuencias.
La comprobación debe ser proporcionada al TFG: no exige cualificación industrial
ni ensayo de taller para formular el estudio. Actualizar los documentos dueños,
comprobar el consumo único de tiempos y las verificaciones afectadas; retirar este
plan cuando deje de contener trabajo pendiente.
