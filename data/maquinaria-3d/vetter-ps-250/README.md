# Vetter PRAKTIKUS PS de 250 kg y 5 m · Cambio de fresa en las fresadoras de cigüeñales

Abrir [vetter-ps-250.f3d](fusion/vetter-ps-250.f3d) para editar la pluma. La
[vista general](fusion/conjunto.png) la muestra con el gancho a media altura y la
[vista del alcance](fusion/interior.png), con el giro marcado en el suelo.

No se ha encontrado CAD público del fabricante. Se ha modelado en Fusion a partir
de la [página de un distribuidor](https://www.ttools-shop.de/produkt/vetter-krantechnik-250kg-50m-saeulenschwenkkran-ps-verbundanker-system-elektrokettenzug/)
con las cotas del modelo y sus fotos. Se instalan dos, una por cada pareja de
fresadoras.

| Geometría | Procedencia |
| --- | --- |
| Alcance de 5.000 mm, altura de 3.290 mm y borde inferior del brazo a 2.500 mm | Página del distribuidor. |
| Base de Ø630 mm con anclaje químico | Página del distribuidor. El número de anclajes es propio. |
| Giro de unos 270° | Página del distribuidor. La orientación del sector y los topes son propios. |
| Recorrido del gancho de 2.067 mm, polipasto SiXX2F-HF y carro manual | Página del distribuidor. El gancho está dibujado a una altura intermedia. |
| Columna, brazo, tirante, cable, interruptor y botonera | Fotos del producto, sin cotas. Los perfiles no son del fabricante. |

El origen está en el suelo, en el eje de la columna, y el brazo apunta hacia +X.
La marca del suelo lleva `fuera de cuerpo` en el nombre. No hay uniones
cinemáticas ni solapes entre sólidos en la posición guardada.

El brazo queda por debajo del techo de la fresadora, así que esta altura no
permite pasar por encima. El requisito y las opciones están en la
[distribución en planta](../../../docs/distribucion-planta.md). El anclaje exige
hormigón C20/25 de al menos 170 mm. Quedan pendientes el peso de la fresa, el
alcance real a los dos husillos y el plano del fabricante.
