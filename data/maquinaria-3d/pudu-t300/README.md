# PUDU T300 · robot de célula

Abrir [pudu-t300.f3d](fusion/pudu-t300.f3d) para editar el robot, versión con
elevación WTIDL1. La [vista general](fusion/conjunto.png) lo muestra con la
plataforma baja y el rack encima.

No se ha encontrado plano ni CAD con licencia de uso. Se ha modelado en Fusion
con la [guía de uso](https://files.homery.com/static/product_documents/10260000007-123962_31316.pdf),
pp. 4 a 6, el [catálogo industrial de Pudu](https://cdn.pudutech.com/Pudu_Robotics_Industrial_Product_Brochure_EN_20260420_compressed_0482ced18f.pdf),
p. 12 del PDF, y las fotos del [producto](https://www.pudurobotics.com/en/products/pudut300).

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 835 × 500 × 1.350 mm y chasis de 780 × 500 × 240 mm | Guía, p. 6. El catálogo da 241 mm de alto de chasis. |
| Holgura al suelo de 30 mm, elevación de 60 mm y tres setas de emergencia | Catálogo, p. 12 del PDF. |
| Pantalla de 10,1 pulgadas | Guía, p. 5. La inclinación es aproximada. |
| Mástil, cabeza, asas, plataforma octogonal, luces y LiDAR | Proporciones medidas sobre los dibujos de la guía, p. 4, escalados con la envolvente. El plano del LiDAR queda a unos 190 mm. |
| Muesca de la plataforma alrededor del mástil, soporte del mástil y columna de elevación | Foto de la versión con elevación. Medidas aproximadas. |
| Ruedas motrices y auxiliares | Fotos y dibujos, sin cotas. |
| Rack de 900 × 660 × 308 mm con hueco de 820 × 610 × 275 mm | Dato de distribuidor sin comprobar: el documento de Myers Robotics no se pudo abrir. Se ha interpretado que 820 × 610 × 275 mm es el hueco entre patas. Las ruedas del rack se han reducido para no salir de su envolvente. |

El origen está en el suelo, en el centro del chasis, sobre el eje de las ruedas
motrices. El frente, con la pantalla, es +X. El componente `06 Plataforma
elevable · elevación 60` sube 60 mm en Z. El `08 Rack de elevación · fuera de
cuerpo` descansa en el suelo, la plataforma lo toca tras los primeros 35 mm y lo
levanta 25 mm. No hay solapes entre sólidos en ninguna de las dos posiciones.

La posición del rack respecto al robot sale de una foto y sobresale por detrás.
Faltan el plano del fabricante, los puntos de fijación y el soporte de pieza de
cada célula. El modelo no sirve para acreditar holguras.
