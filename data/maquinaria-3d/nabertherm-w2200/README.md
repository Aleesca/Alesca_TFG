# Nabertherm W 2200/60 A · revenido de cigüeñales

Abrir [nabertherm-w2200.f3d](fusion/nabertherm-w2200.f3d) para editar el horno
de carro.
La [vista general](fusion/conjunto.png) lo muestra abierto y con el carro fuera, y
la [vista interior](fusion/interior.png), sin la pared izquierda ni el techo.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la [página del producto](https://nabertherm.com/en/products/industrie/faseroptikglas/forced-convection/forced-convection-bogie-hearth-furnaces)
y del [catálogo, pp. 44 y 45](https://nabertherm.com/sites/default/files/2023-05/thermalprocesstechnology_english.pdf#page=44).
Es la base común de los hornos de revenido (OP-80), con el carro vacío.

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 1.980 × 3.100 × 2.560 mm, con la puerta cerrada y el carro dentro | Catálogo, p. 45. El reparto entre pared, cuadro y equipos traseros es aproximado. |
| Espacio útil de 1.000 × 2.250 × 1.000 mm | Catálogo, p. 45. Se ha tomado entre deflectores y desde la chapa del carro. |
| Puerta batiente con bisagras a la derecha, doble pared ventilada, forro inoxidable, lana mineral, resistencias de acero al cromo, ventilador, ruedas con pestaña, chapa perforada y controlador P570 | Equipo de serie según el catálogo, p. 44. Forma y medidas aproximadas. |
| Aspecto del marco, la junta de fibra, los anclajes de puerta, el cuadro y el carro | Foto del W 3300/85 A, que lleva la puerta elevable opcional. |
| Carrera del carro de 2.580 mm, raíles exteriores y giro de puerta de 100° | Posición de presentación, sin cota de fabricante. |
| Espesores, resistencias, ventilador, trampillas, termopares y conductos | Reconstrucción visual sin cotas de fabricante. |

Los quince subconjuntos se pueden ocultar por separado. La puerta, el carro y
los raíles exteriores quedan fuera de la envolvente y su nombre lo indica. No
llevan uniones cinemáticas. El conjunto no presenta solapes entre sólidos, ni
abierto ni con la puerta cerrada y el carro dentro. Cada grupo de tornillos,
letras o piezas menudas es un solo cuerpo.

Con esta reconstrucción, el carro extraído llega a 2,42 m por delante del cuerpo
y la puerta abierta, a 1,40 m, además de sobresalir 0,42 m por la derecha. No
usar estas medidas ni las partes reconstruidas para acreditar holguras: el
fabricante debe confirmar la carrera, los raíles y el giro de la puerta.

La [cesta de 36 cigüeñales](../cesta-revenido/README.md) es una propuesta propia en un
modelo aparte. Cabe en el espacio útil. La deja en el carro una
[contrapesada autónoma](../../../docs/intralogistica-automatizada.md#carga-del-carro-de-op-80)
que entra por la izquierda.
