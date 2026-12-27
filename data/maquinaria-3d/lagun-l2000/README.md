# Lagun L2000 · Mecanizado de culatas y tapas

Abrir [lagun-l2000.f3d](fusion/lagun-l2000.f3d) para editar el centro de
mecanizado.
La [vista general](fusion/conjunto.png) lo muestra con las puertas abiertas.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la [ficha](https://www.lagunmachinery.com/en/l-2000/ficha-producto)
y de las vistas del catálogo. Es la base común de los 45 puestos de culata
(`CUL-01`) y los cinco de tapa (`TAP-01`). Los amarres están en archivos aparte.

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 4.800 × 3.190 × 3.385 mm | Ficha. El dibujo del catálogo rotula 3.324 mm de altura. |
| Mesa de 2.100 × 800 mm a 1.120 mm del suelo, con cinco ranuras en T de 18 mm cada 150 mm | Ficha. El perfil inferior de la ranura es aproximado. |
| Nariz del husillo a 820 mm de la mesa | Posición de presentación dentro de los 200–1.020 mm publicados. |
| Abertura frontal de 2.050 mm | Dibujo del catálogo. |
| Almacén de 30 posiciones | Número según la ficha. La forma y el lugar son esquemáticos. |
| Paneles, armarios, consola, rejillas, conductos y soportes | Reconstrucción visual sin cotas de fabricante. |

Los once subconjuntos se pueden ocultar por separado. Las puertas están en
posición abierta y no llevan uniones cinemáticas. El conjunto no presenta
solapes entre sólidos en esa posición. No usar las partes reconstruidas para
acreditar holguras.

## Amarres

Cada amarre es un archivo de Fusion con su pieza montada. Todos usan el mismo
origen que la máquina: al insertarlos en `lagun-l2000.f3d` quedan
[colocados sobre la mesa](fusion/amarre-en-maquina.png). Ninguno presenta solapes
propios, con la pieza ni con la máquina en la posición guardada.

| Amarre | Operación | Colocación de la pieza |
| --- | --- | --- |
| [Planeado de la base](fusion/amarre-culata-base.f3d) · [vista](fusion/amarre-culata-base.png) | Plano inferior de la culata en bruto | Invertida sobre tres apoyos regulables, con dos topes laterales y uno de extremo |
| [Planeado de los cierres](fusion/amarre-culata-cierres.f3d) · [vista](fusion/amarre-culata-cierres.png) | Cierres superiores | Sobre el plano inferior, en el puente a 0°, con tres bridas bajas en el ala inferior y topes y empujadores en montantes |
| [Laterales y distribución](fusion/amarre-culata-laterales.f3d) · [vista](fusion/amarre-culata-laterales.png) | Huellas laterales y caras de distribución | En el mismo puente, con el marco superior sobre los cierres terminados y las sujeciones bajas abatidas; se muestra a +90° |
| [Guías y cajas de asiento](fusion/amarre-culata-guias.f3d) · [vista](fusion/amarre-culata-guias.png) | Ocho guías y sus cajas, a 8° | Invertida sobre los cierres terminados, en una mesa que bascula a ±8° |
| [Tapa](fusion/amarre-tapa.f3d) · [vista](fusion/amarre-tapa.png) | Mandrinado y planeado de la junta | Con la junta arriba, girada 8°; se muestra con los brazos de mandrinado cerrados |

| Geometría | Procedencia |
| --- | --- |
| Puntos de contacto y zapatas de 12 mm (8 mm en el tope longitudinal de la tapa y su empujador) | [Diseño de estudio](../../../docs/diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio). |
| Puente de 700 × 304,8 mm, eje a 292,1 mm, y placas de unión | [Montaje indexado](../../../docs/rutas-fabricacion.md) de la ruta de culata. |
| Divisor Haas HRT450: plato de 450 mm y envolvente de 286 × 725 × 568 mm | Plano de Haas citado en la ruta. La forma de la carcasa y su posición transversal son propias. |
| Brazos, guías, contrapuntos y carreras del amarre de tapa | [Cierre de compatibilidad](../../../docs/diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación). |
| Marco superior, montantes abatibles, bisagras, tornillería y placas de extremo | Diseño propio, con [cálculo nominal](../../../docs/diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio) de largueros, montantes, bulones, placas y bases; cilindros seleccionados de catálogo Roemheld (`1431001`, `1430101`, `B1.827`). |
| Mesa basculante, apoyo exterior y recorrido hidráulico de detalle | Diseño propio, pendiente de oferta constructiva. |

Límites de los amarres:

- **Planeado de la base.** Las bridas aprietan en los resaltes más próximos a los
  apoyos, no enfrente de ellos. La raíz de los resaltes se ha comprobado como
  voladizo nominal, sin concentración de tensión; el espesor local de 4 mm en la
  tercera brida se limita al borde exterior y las huellas apoyan sobre la zona de 7 mm.
- **Planeado de los cierres.** El marco superior se monta después de planear, porque
  sobresale del corte. El plato y la carcasa del divisor quedan más altos que el
  corte y limitan la salida de la fresa por ese extremo. Los ejes `Ø16` de los
  montantes abatibles quedan en `Z = −19 mm` y cada placa de extremo lleva cuatro
  tornillos `M10` en `Y = ±65 mm`.
- **Laterales y distribución.** Los topes superiores y los pies de palanca se
  elevan hasta `Z = 73 mm` (centro de palanca en `Z = 76,75 mm`, cilindro lateral en
  `Z = 110 mm`) y los montantes abatidos bajan `2 mm` hasta `Z = 1 mm`, cumpliendo la
  holgura mínima de `4,0 mm` frente al plato `Ø63` en pasada, entrada, retirada y
  giro `±90°`. Las mangueras flexibles (`DN 6`, radio mínimo `50 mm`), el brazo de
  carga del marco, la adaptación del alojamiento del empujador longitudinal al
  collarín `Ø29 mm` del `1430101` y los amarres rápidos de alta capacidad del marco
  (el 3D conserva la referencia `4 × M10`) no están modelados en 3D y quedan
  pendientes de oferta constructiva.
- **Guías y cajas.** La ruta pide reorientar la pieza a 8° sin fijar el medio. La
  mesa basculante es una propuesta.
- **Tapa.** La fresa pasa sobre el tope longitudinal y su empujador con poca
  holgura. Sus soportes son una propuesta sin cálculo de rigidez.

En el planeado de los cierres, la culata es la preforma con el plano inferior
cortado. En los laterales y en las guías es la pieza terminada, porque no hay
sólidos de esos estados intermedios. Solo se ha comprobado el recorrido de las
herramientas en los dos laterales y en la distribución.
