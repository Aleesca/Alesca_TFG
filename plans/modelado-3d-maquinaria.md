# Modelado 3D de las máquinas de fabricación

El objetivo es recorrer la planta U-45, acercarse a cualquier puesto y entender
cómo se carga, trabaja y mantiene cada máquina. Las máquinas principales y los
bancos ya están en la [biblioteca](../data/maquinaria-3d/README.md), cada uno
con sus fuentes y pendientes, y colocados en el
[plano de implantación](../data/maquinaria-3d/planta-maquinaria.dwg). El trabajo no cambia la selección de equipos.

## Trabajo pendiente

Se hace por este orden, de uno en uno.

1. **Auxiliares.** Modelar los de producción y control que figuran en el
   [inventario comercial](../docs/inventario-equipos-comerciales.md): metrología
   y limpieza, extracción, fluidos y virutas, y plumas. Buscar primero el CAD
   del fabricante, después sus planos y por último fichas y fotografías.
2. **Variantes de la Lagun L2000.** Separar los amarres de culata y de tapa
   sobre el cuerpo común, con el indexador y la cuna que pide cada operación.

La vista de la nave en Blender queda fuera por ahora.

## Criterios

- Conservar solo el conjunto de Fusion, en milímetros, y exportar a otros formatos
  cuando se necesiten.
- Distinguir la geometría documentada, el detalle visible sin cota y lo
  reconstruido. Solo la primera sirve para comprobar holguras.
- Las reservas de espacio se muestran como tales, sin equipamiento ficticio.
- Reabrir los intercambios, contrastar cotas y solapes y conciliar las unidades
  con el [parque de partida](../docs/distribucion-planta.md#parque-de-partida-para-el-inventario-comercial).

El alcance es digital y no acredita la instalación física.
