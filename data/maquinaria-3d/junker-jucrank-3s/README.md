# JUNKER JUCRANK 3S · Rectificado de apoyos y muñequillas del cigüeñal

Abrir [junker-jucrank-3s.f3d](fusion/junker-jucrank-3s.f3d) para editar la
rectificadora.
La [vista general](fusion/conjunto.png) la muestra con la puerta abierta y la
[vista interior](fusion/interior.png), sin cerramientos.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de los datos y fotos de la
[página de JUCRANK](https://www.junker-group.com/grinding-machines/products/jucrank/)
y de la [hoja de Plataforma 3, p. 3](https://www.junker-group.com/fileadmin/user_upload/Prospekte/Plattform_3_en.pdf#page=3).
Es la base común de las cuatro rectificadoras (`OP-90`, en
[rutas de fabricación](../../../docs/rutas-fabricacion.md)).

Se ha elegido la 3S porque es la menor de la gama actual que admite la preforma
de 733 mm: la 1S sujeta hasta 150 mm y la 3S hasta 800 mm. El
[inventario](../../../docs/inventario-equipos-comerciales.md) solo fija la
plataforma JUCRANK, sin variante. La configuración comercial sigue abierta.

| Geometría | Procedencia |
| --- | --- |
| Cuerpo de 3.250 × 2.250 × 2.200 mm | Hoja de Plataforma 3, «sin periféricos». |
| Muela de 500 mm de diámetro | Mayor de los dos diámetros publicados, 400 y 500 mm. El ancho es supuesto. |
| Eje de la pieza a 230 mm sobre la mesa | Altura de puntos máxima de la hoja de Plataforma 3. La altura desde el suelo, 1.080 mm, es supuesta. |
| Módulo amarillo, puerta, panel negro, pupitre, base y cajas del techo | Proporciones medidas sobre la foto de la 3S, sin cotas de fabricante. |
| Eje C, luneta de tres puntos, medición en proceso, bancada mineral y guías redondas del eje X | Funciones descritas en el [folleto JUCRANK, p. 4](https://www.junker-group.com/fileadmin/user_upload/Prospekte/JUNKER_JUCRANK_en.pdf#page=4). Formas basadas en fotos de la gama, no de la 3S. |
| Contrapunto, reavivador, toberas, guarda y protecciones telescópicas | Reconstrucción visual. |
| Armario eléctrico, filtro de aceite con depósito y enfriador, extractor de neblina y extinción por CO₂ | Esquemáticos. Ni su tamaño ni su sitio son del fabricante. |
| Preforma del cigüeñal | [STEP de estudio](../../cad/estudio/preforma-ciguenal-reservas-axiales.step). |

El electrohusillo sale de la muela hacia el contrapunto porque hacia el plato no
cabe junto al cabezal con una muela de 500 mm. La muela baja 20 mm por debajo de
la mesa, así que su canto lleva un rebaje. El reavivador va detrás del cabezal
portapieza. Las tres disposiciones son de esta reconstrucción.

La puerta corre por detrás del cuerpo derecho, como sugiere la foto, y no
sobresale del ancho publicado. No lleva uniones cinemáticas. La preforma está
en posición de presentación, con la muela y la medición retiradas. Los puntos
tocan sus caras extremas porque la preforma no tiene centros mecanizados.

Los periféricos quedan detrás, a 800 mm del cuerpo, dentro del ancho de la
máquina. Los componentes que no cuentan en la envolvente publicada acaban en
`fuera de cuerpo`. El conjunto no presenta solapes entre sólidos en esta
posición. No usar las partes reconstruidas para acreditar holguras.

El fabricante publica un máximo de 80 kg por pieza y 290 mm de diámetro de
volteo. No publica el peso de la 3S. Quedan pendientes de una oferta la
variante de cabezal, el amarre y el arrastre de la pieza, la altura de carga,
el peso y los periféricos reales.
