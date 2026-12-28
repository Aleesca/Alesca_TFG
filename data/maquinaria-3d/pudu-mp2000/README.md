# PUDU MP2000 · AGV de taller y de horno

Abrir [pudu-mp2000.f3d](fusion/pudu-mp2000.f3d) para editar la transpaleta
autónoma, versión MPID01-M. La [vista general](fusion/conjunto.png) la muestra
con las horquillas bajas.

No se ha encontrado CAD ni plano público. Se ha modelado en Fusion con las cotas
publicadas y las fotos de [Pudu](https://www.pudurobotics.com/en/products/mp2000)
y de [Beewatec](https://www.beewatec.com/en/amr/pudu-mp2000).

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 1.585 × 910 × 1.870 mm | Pudu y Beewatec. |
| Ancho exterior de horquillas de 620 mm y altura de 80 mm abajo y 200 mm arriba | Beewatec, ambas alturas con ± 5 mm. |
| Horquillas de 1.130 × 160 × 60 mm | Dato de distribuidor sin comprobar: las fichas de [Brimerx](https://brimerx.com/products/mp2000-al-native-pallet-handling-robot) y HowToRobot no se pudieron abrir al modelar. |
| Cuerpo motriz de 455 × 910 mm | Derivado: largo total menos largo de horquillas. |
| Carrocería, banda negra, luces, mástil doble, panel, timón, cabezal de sensores y dos setas | Proporciones medidas sobre la foto frontal de Pudu, escalada con el ancho y el alto publicados. Las profundidades salen de fotos en perspectiva y son aproximadas. |
| Ruedas, rodillos de carga, LiDAR 2D inferiores y parte trasera | Reconstrucción visual sin cotas de fabricante. |

El origen está en el suelo, en el centro de la envolvente en planta. El frente es
+X y las horquillas apuntan hacia −X. El componente `09 Horquillas · elevación
120` sube 120 mm en Z. Los rodillos se quedan en el suelo y no se ha dibujado la
biela que los une a la horquilla. No hay solapes entre sólidos con las horquillas
bajas ni altas. El panel del mástil lleva la cara que aparece en las fotos. No
representa una pantalla de mando.

Faltan el plano del fabricante, el centro de carga, el eje de giro y la
resistencia a la temperatura del entorno del horno. El modelo no sirve para
acreditar holguras.
