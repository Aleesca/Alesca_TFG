# NOYEN Compact 800 · Lavado de tapas de culata

Abrir [noyen-compact-800.f3d](fusion/noyen-compact-800.f3d) para editar la
lavadora. El [STEP](fusion/noyen-compact-800.step) sirve para intercambio. La
[vista general](fusion/conjunto.png) la muestra cerrada con el carro de carga
delante y la [vista interior](fusion/interior.png), sin cerramientos.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la
[página del producto](https://www.noyen.com/machines/compact-800/) y de las
fotos de un
[caso de aplicación](https://www.noyen.com/case-study/industrial-cleaning-of-aircraft-engine-covers-and-components/).
Es la referencia de cámara del lavado de tapas (`TAP-03` en las
[rutas de fabricación](../../../docs/rutas-fabricacion.md)), sin validar el ciclo
ni los chorros.

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 2.600 × 3.800 × 2.950 mm (ancho × fondo × alto) | Página del producto, que la da como 3.800 × 2.600 × 2.950 mm sin decir cuál es el frente. Se ha deducido de las proporciones de la foto frontal, que también indican que los 2.950 mm llegan a la baliza. |
| Cesta de 800 × 800 × 600 mm | Página del producto, con carga máxima de 200 kg. |
| Dos depósitos aislados | La página publica 2 × 1.500 L más 200 L y aislamiento Armaflex. Las medidas de los depósitos son propias. |
| Ultrasonidos, separador de aceite, relleno de agua y dosificación | Los cita la página del producto. Forma y posición aproximadas. |
| Paneles, rótulos, panel de mando, puerta con mirilla, baliza y puertas laterales | Fotos del producto y del caso, sin cotas. |
| Cámara cilíndrica, filtros, escalera, bombas, tuberías y neumática | Fotos traseras del producto y del caso. Posición y tamaño aproximados. |
| Rotor, rampas de boquillas, secado por aire caliente y cuadro eléctrico | Reconstrucción visual. |
| Carro de carga de tijera | La página ofrece la integración con una mesa de tijera. Su forma es propia. |

El caso de aplicación describe otra máquina hecha a medida, de
4.900 × 2.500 × 3.250 mm. Solo se ha usado para detalles constructivos, no para
las cotas.

Las cuatro tapas son la pieza del [CAD del proyecto](../../cad/README.md). La
cuna que las sujeta en dos niveles es una propuesta: falta comprobar su drenaje,
la llegada de los chorros y la sujeción durante el giro.

El secado al vacío es opcional según el fabricante y no se ha modelado. No
publica el peso, la altura de carga, los caudales ni la potencia total.

Los componentes se pueden ocultar por separado. El carro no forma parte de la
envolvente y lleva `fuera de cuerpo` en el nombre; con él, el conjunto alcanza
5.062 mm de fondo. No hay uniones cinemáticas ni solapes entre sólidos en la
posición guardada. No usar las partes reconstruidas para acreditar holguras.

Quedan pendientes el plano de instalación con acometidas y accesos de
mantenimiento, la apertura real de la puerta y el paso de la cesta entre el
carro y la cámara.
