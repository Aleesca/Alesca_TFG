# WIDMA Flex OH-900 · taladrado de galerías de aceite del cigüeñal

Abrir [widma-oh900.f3d](fusion/widma-oh900.f3d) para editar la taladradora. El
[STEP](fusion/widma-oh900.step) sirve para intercambio. La
[vista general](fusion/conjunto.png) la muestra con las puertas abiertas y la
[vista interior](fusion/interior.png), sin cerramientos.

Se usa como referencia geométrica del puesto (`OP-60/110`) porque publica las
tres dimensiones exteriores. No es la máquina elegida: el
[inventario](../../../docs/inventario-equipos-comerciales.md) mantiene como
primer comparador la Mollart DrillSprint, de 3,0 × 1,5 m, y la elección
comercial sigue abierta.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la
[página del producto](https://www.widma.com/product/flex-series-machines/flex-oh-series-flex-machine-for-crankshaft-oil-hole-drilling/)
y del [folleto](https://www.widma.com/wp-content/uploads/2022/03/Flex_OH_series.pdf).

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 2.800 × 4.500 × 2.400 mm (ancho × fondo × alto) | Página web y folleto, p. 2. No dicen si incluye el pupitre; en el modelo queda fuera, igual que el volante y la baliza. |
| Un husillo horizontal HSK A63 | Web y folleto, p. 2: 5,5/7,5 kW, 6.000 rpm y cono HSK A63 o BT40. Tamaño y altura aproximados. |
| Disco de 12 herramientas sobre el husillo | Número y toma directa, web y folleto, p. 2. Forma según la foto del folleto, p. 1. |
| Contrapunto hidráulico, plato de tres garras con eje A, luneta y mesa con eje B | Funciones según web y folleto. Forma y posición según las fotos. |
| Torres, puertas, manómetros, rótulos, pupitre y volante | Foto del folleto, p. 1. Proporciones aproximadas y tipografía corriente. |
| Columna, guías, husillos a bolas y motores | Reconstrucción visual. Las fuentes solo indican tres ejes lineales con guías lineales y husillo por correa. |
| Armario eléctrico, grupo hidráulico, unidad MQL, depósito, filtro y extractor de viruta | Disposición esquemática para completar el fondo publicado. El fabricante no da su posición. |
| Baliza | Supuesta: la foto de la OH-900 no la muestra. |
| Preforma del cigüeñal | [STEP del estudio](../../cad/estudio/preforma-ciguenal-reservas-axiales.step), con la brida en el plato y el extremo libre en el contrapunto. |

La web y el folleto discrepan en el recorrido X: 900 y 800 mm. Coinciden en
200 mm para Y y 600 mm para Z. También difieren en la separación máxima entre
galerías inclinadas: 800 mm a ±45° en la web, y 575 mm a ±45° o 475 mm a ±50°
en el folleto. Ambos admiten piezas de hasta 900 mm de longitud y Ø210 mm de
giro; la web fija el mínimo en 500 mm. La web indica MQL para la herramienta y
refrigerante para lavar la bancada.

Los subconjuntos se pueden ocultar por separado. Las puertas y los ejes están
en una posición de presentación, sin uniones cinemáticas. El conjunto no
presenta solapes entre sólidos en esa posición. La preforma no tiene puntos de
centrado, así que el contrapunto queda junto a su cara sin entrar en ella.
Tampoco se representa el recorrido entre el husillo y el disco. No usar las
partes reconstruidas para acreditar holguras, alcance ni accesos.

Quedan pendientes el plano de implantación del fabricante, con los accesos de
mantenimiento y la salida de viruta, y la comprobación del amarre y del alcance
a las galerías con la configuración ofertada.
