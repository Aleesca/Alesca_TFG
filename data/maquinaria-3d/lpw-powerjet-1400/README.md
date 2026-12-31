# LPW PowerJet 1400 T2 · Lavado de cigüeñales

Abrir [lpw-powerjet-1400.f3d](fusion/lpw-powerjet-1400.f3d) para editar la
lavadora.
La [vista general](fusion/conjunto.png) muestra la cabina con la carga automática
delante y la [vista interior](fusion/interior.png), la parte trasera
sin cerramientos.

No se ha encontrado CAD público del fabricante. Se ha modelado en Fusion a
partir de la
[ficha en PDF](https://www.lpw-reinigungssysteme.de/data/uploads/gebrauchtmaschinen/030/powerjet-1400-t2-cnp.pdf)
de una
[máquina usada](https://www.lpw-reinigungssysteme.de/markt/gebrauchtanlage-030-lpw-powerjet-1400-t2-cnp/),
fabricada en 2014 y revisada en 2023. No es un modelo de catálogo: una unidad
nueva exigiría oferta propia. Es la referencia geométrica del lavado de
cigüeñales (`OP-120` en las
[rutas de fabricación](../../../docs/rutas-fabricacion.md)).

| Geometría | Procedencia |
| --- | --- |
| Ancho de unos 6.000 mm y alto de unos 4.200 mm | Ficha, p. 2. El ancho se ha asignado a la cabina y el alto llega al cuerpo más alto del techo. |
| Contorno en planta de la cabina, los transportadores, la torre y el vallado | Plano de la ficha, p. 3, escalado con el ancho publicado. El vallado se ve también en la vista isométrica, p. 1. |
| Lote de 1.400 × 720 × 710 mm | Ficha, p. 2, con un máximo de 200 kg. |
| Carga y descarga automáticas con tres puestos de entrada, cámara y tres de salida | La ficha solo la denomina 3-1-3. El reparto se lee así y los mecanismos son propios. |
| Depósitos de 3.420 y 2.285 L y separador de aceite de 280 L | Volúmenes de la ficha, p. 2. Las formas son propias. |
| Alturas, paneles y equipos sobre el techo | Vista isométrica de la ficha, sin cotas. |
| Cámara, chorros, bombas, filtros, vacío, aire caliente y armario eléctrico | Reconstrucción visual de las funciones que cita la ficha. |
| Apertura y barrido de las puertas | Propios, dibujados en el suelo. |

La ficha publica unos 5.000 mm de fondo con plataforma, pero su plano, con esa
escala, da un conjunto de 7.464 × 5.720 mm. Se ha seguido el plano. Contando el
barrido de puertas, el modelo ocupa 8.164 × 7.462 mm, así que el plano de
instalación debe confirmar el fondo antes de fijar pasillos.

La [cuna](fusion/cuna.png) es de diseño propio y lleva un solo cigüeñal, que es el lote de
`OP-120`. La pieza es el [sólido con galerías rectas](../../cad/README.md), ya
rectificado. Apoya por los apoyos extremos en dos V de 90° de POM, así que no toca metal,
y queda centrada donde la toma el pórtico. El bastidor es de tubo inoxidable de
40 × 40 × 3 mm, cerrado por los extremos, y conserva el contorno de 700 × 1.380 mm que
rueda por las guías. Pesa unos 19 kg, que con la pieza quedan lejos de los 200 kg de la
ficha. No se han calculado la retención frente a los chorros ni el desgaste de las V.

La ficha no acredita lanzas dirigidas a las
galerías de aceite, el residuo admisible ni el tiempo de ciclo, que dice que
depende de la limpieza pedida.

Los componentes se pueden ocultar por separado. Los exteriores a la cabina
llevan `fuera de cuerpo` en el nombre. El origen está en el extremo izquierdo de
los transportadores y en el frente de la torre de carga. No hay uniones
cinemáticas ni solapes entre sólidos en la posición guardada. No usar las partes
reconstruidas para acreditar holguras.

Quedan pendientes el plano de instalación con acometidas y accesos de
mantenimiento y la prueba de limpieza de las galerías.
