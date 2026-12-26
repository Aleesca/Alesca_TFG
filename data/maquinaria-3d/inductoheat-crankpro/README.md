# Inductoheat CrankPro · Temple por inducción de cigüeñales

Abrir [inductoheat-crankpro.f3d](fusion/inductoheat-crankpro.f3d) para editar la
célula de dos estaciones. El [STEP](fusion/inductoheat-crankpro.step) sirve para
intercambio, la [vista general](fusion/conjunto.png) muestra el cuerpo cerrado y la
[vista interior](fusion/interior.png), las dos estaciones sin puertas.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en Fusion
a partir de la [página del producto](https://inductothermgroup.com/products/crankpro-stationary-induction-heat-treating-for-crankshafts/),
de un [artículo técnico de Inductoheat](https://inductothermgroup.com/wp-content/uploads/Taking-The-Crank-Out-of-Crankshaft-Hardening.pdf)
de diciembre de 2008 y de fotos del fabricante. Corresponde al temple de las nueve
pistas del cigüeñal (`OP-70` en las [rutas de fabricación](../../../docs/rutas-fabricacion.md)).

La CrankPro se usa como referencia porque es la única máquina para cigüeñal
encontrada con huella completa publicada que cabe en el puesto con accesos. La
[Alfing BAZ-2](https://www.alfing-corp.com/uploads/content_block/translation/download/246/AC_BAZ-2_Datasheet_2025.pdf)
mide 7.400 mm de largo y admite piezas de hasta 700 mm, menos que la preforma de
733 mm. La selección comercial sigue abierta: el
[inventario de equipos](../../../docs/inventario-equipos-comerciales.md) mantiene la
gama de EMA Indutec.

| Geometría | Procedencia |
| --- | --- |
| Cuerpo de 4.826 × 2.264 mm en planta | Tabla del fabricante para dos estaciones. Se incluyen dentro el pupitre y las patas; la tabla no aclara si lo hace. |
| Altura de 2.450 mm con las tuberías del techo y unos 2.050 mm sin ellas | Estimación propia. Se ha medido sobre la foto frontal de la versión de tres estaciones, con sus 6.731 mm de ancho como escala. La foto tiene perspectiva y no se conoce el error. |
| Puertas, ventanas, pupitre, tapas circulares, tuberías y rótulos | Proporciones de la misma foto. La tipografía es corriente. |
| Semibobina inferior fija y superior abatible, sin giro del cigüeñal | Principio publicado en el artículo (p. 43) y en el catálogo general de Inductoheat (pp. 14–15). Las cotas de los inductores son propias. |
| Preforma de cigüeñal en cada estación | [CAD del proyecto](../../cad/estudio/preforma-ciguenal-reservas-axiales.step). |
| Transformadores, embarrados, mangueras, bandejas y bomba de retorno | Reconstrucción esquemática. |
| Armario convertidor de 800 × 900 × 2.100 mm | Tamaño del Sinac 100/160 SM de EFD Induction, otro fabricante (ficha EFD 201027-002/11, p. 2). Da 100 kW continuos, menos que los 150, 300 o 450 kW publicados para la CrankPro, así que solo sirve de referencia de tamaño. |
| Enfriador, depósito de polímero con bomba y filtro, y extractor | Volúmenes esquemáticos, sin cotas de fabricante. |

El reparto de los inductores es una propuesta de presentación: las cuatro
muñequillas en la primera estación, dibujada abierta, y los cinco apoyos en la
segunda, dibujada cerrada. El catálogo muestra una estación con los cinco apoyos,
pero el reparto real lo fijaría el fabricante. La posición de cada inductor sale de
las pistas medidas en la preforma. La brida y la nariz quedan fuera del temple y
sirven de apoyo.

El fabricante publica además 11.000 kg, una frecuencia de 10–30 kHz y hasta 90
piezas por hora con dos estaciones. Son datos generales, no una oferta para esta
pieza.

Los periféricos van detrás, en componentes marcados «fuera de cuerpo», con un paso
de unos 800 mm hasta la máquina. El conjunto ocupa 4.826 × 3.970 mm.

Los sólidos no se solapan. En el F3D, las piezas repetidas, como la tornillería o
las letras, forman un solo cuerpo; el STEP las separa y muestra más sólidos. El giro de las semibobinas superiores se ha comprobado
cada 5° sin choques con la pieza ni con el útil dibujado. No llevan uniones
cinemáticas. No usar las partes reconstruidas para acreditar holguras.

Quedan pendientes la altura, los periféricos y las distancias de mantenimiento
reales, la carga de piezas y el inductor definitivo, que dependen de la oferta del
fabricante.
