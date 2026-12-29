# Komatsu NTC GPM320 · Fresado de apoyos y muñequillas del cigüeñal

Abrir [komatsu-gpm320.f3d](fusion/komatsu-gpm320.f3d) para editar la
fresadora.
Hay una [vista general](fusion/conjunto.png) con la puerta abierta y otra del
[interior](fusion/interior.png) sin cerramiento.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la [página de la GPM320](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm320)
y de la [página de la serie GPM](https://ntc.komatsu/en/product/crankshaft/gpm_in).
Es la base común de las cuatro fresadoras (`OP-30/40/50` en
[distribución](../../../docs/distribucion-planta.md)).

| Geometría | Procedencia |
| --- | --- |
| Cuerpo de 6.800 × 4.680 × 3.050 mm | Tabla de la serie. La página de la GPM320 da las mismas cifras, pero rotuladas en pulgadas. |
| Dos husillos y corona de fresado de Ø330 mm interior | Tabla de la serie. Los 330 mm se miden entre filos de plaquita. |
| Plato fijo y brazo oscilante en cada unidad de fresado | El fabricante cita los dos, sin planos. Su forma y su montaje sobre carros son esquemáticos. |
| Frente achaflanado, puerta, ventanas, techo, armario eléctrico, neumática y grupo hidráulico | Imágenes de la página de la serie. Por el nombre de sus archivos corresponden a la GPM170: dan la forma, no las cotas de la GPM320. |
| Transportador de virutas, con un saliente de unos 1.000 mm por la izquierda | Imágenes de la GPM170. No se sabe si los 6.800 mm lo incluyen; se ha dejado fuera del cuerpo, en un componente aparte. |
| Pantalla de mando, pistola de soplado y caja de botones | Imágenes de la GPM170. Sobresalen unos 250 mm por delante y van en un componente aparte. |
| Bancada inclinada, cabezales, guías, luneta, protecciones, motores y aspiración | Reconstrucción visual sin cotas de fabricante. |
| Rótulos, baliza, pantalla y contenido del armario | Presentación. |

La pieza es la [preforma del cigüeñal](../../cad/README.md), sujeta por sus
extremos y pasando por las dos coronas. Las garras y la luneta están ajustadas
a ella solo para presentarla; no son un diseño de amarre. La corona mide 28 mm
de ancho para caber entre los contrapesos, y el motor de cada unidad va encima
del aro para que este pase por delante del plato. Son decisiones de esta
reconstrucción, no datos del fabricante. La máquina admite
piezas de hasta 1.500 mm de largo y Ø320 mm de volteo, según la tabla.

El eje de los husillos está a 1.300 mm del suelo y a 1.400 mm del frente. Es
una posición supuesta y no sirve para comprobar el alcance de la pluma. El
fabricante excluye a la GPM320 del cambio de fresa sin grúa, pero no publica
por dónde entra la grúa: el capó corredero del techo es una interpretación de
las imágenes.

Los 16 componentes se pueden ocultar por separado. La puerta está abierta,
corrida a la izquierda, y no hay uniones cinemáticas. No hay solapes entre
sólidos en esa posición. No usar las partes reconstruidas para acreditar
holguras.

Quedan pendientes el plano de instalación del fabricante, con la posición de
los husillos, el transportador y los accesos, y el peso de la fresa con su
soporte.
