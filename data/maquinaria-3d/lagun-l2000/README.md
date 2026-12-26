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
| [Laterales y cierres](fusion/amarre-culata-laterales.f3d) · [vista](fusion/amarre-culata-laterales.png) | Cierres superiores, huellas laterales y caras de distribución | Sobre el plano inferior, en un puente que gira con el divisor; se muestra a +90° |
| [Guías y cajas de asiento](fusion/amarre-culata-guias.f3d) · [vista](fusion/amarre-culata-guias.png) | Ocho guías y sus cajas, a 8° | Invertida sobre los cierres terminados, en una mesa que bascula a ±8° |
| [Tapa](fusion/amarre-tapa.f3d) · [vista](fusion/amarre-tapa.png) | Mandrinado y planeado de la junta | Con la junta arriba, girada 8°; se muestra con los brazos de mandrinado cerrados |

| Geometría | Procedencia |
| --- | --- |
| Puntos de contacto y zapatas de 12 mm (8 mm en el tope longitudinal de la tapa y su empujador) | [Diseño de estudio](../../../docs/diseno-fabricacion-estudio.md#referencias-y-amarres-de-estudio). |
| Puente de 700 × 304,8 mm, eje a 292,1 mm, travesaños, pilares y placas de unión | [Montaje indexado](../../../docs/rutas-fabricacion.md) de la ruta de culata. |
| Divisor Haas HRT450: plato de 450 mm y envolvente de 286 × 725 × 568 mm | Plano de Haas citado en la ruta. La forma de la carcasa y su posición transversal son propias. |
| Brazos, guías, contrapuntos y carreras del amarre de tapa | [Cierre de compatibilidad](../../../docs/diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación). |
| Placas, columnas, soportes, cilindros, mesa basculante y apoyo exterior | Diseño propio, sin cálculo de resistencia. |

Límites de los amarres:

- **Planeado de la base.** El estudio pide las bridas enfrentadas a los apoyos,
  pero junto al apoyo del extremo no hay orejeta donde apretar. Una brida se ha
  llevado a la orejeta central y el equilibrio no se ha recalculado.
- **Laterales y cierres.** El divisor con puente sigue
  [fuera de la inversión base](../../../docs/diseno-fabricacion-estudio.md#cierre-de-compatibilidad-de-fabricación).
  El segundo lateral exige retirar los topes del lado trabajado, que no se
  muestran en esa posición.
- **Guías y cajas.** La ruta pide reorientar la pieza a 8° sin fijar el medio. La
  mesa basculante es una propuesta.
- **Tapa.** La fresa pasa sobre el tope longitudinal y su empujador con poca
  holgura. Sus soportes son una propuesta sin cálculo de rigidez.

La culata de los dos amarres posteriores al planeado es la pieza terminada, porque
no hay sólidos de los estados intermedios. No se ha comprobado el recorrido de las
herramientas con estos útiles.
