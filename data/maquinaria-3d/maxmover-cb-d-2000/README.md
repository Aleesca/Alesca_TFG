# Oceaneering MaxMover CB D 2000 · Carretilla contrapesada autónoma

Abrir [maxmover-cb-d-2000.f3d](fusion/maxmover-cb-d-2000.f3d) para editar la
carretilla, con el mástil de 2.000 mm de elevación. La
[vista general](fusion/conjunto.png) la muestra con las horquillas bajas.

No se ha encontrado CAD ni plano acotado público. Se ha modelado en Fusion con la
tabla del folleto (30-03-2026) y las imágenes de la
[página de Oceaneering](https://www.oceaneering.com/maxmover-cb-d-2000/).

| Geometría | Procedencia |
| --- | --- |
| 3.350 × 1.250 × 1.307 mm | Folleto, que no dice qué incluye cada cota. Por las proporciones de la vista lateral, el largo cuenta las horquillas de 1.024 mm y el alto llega al techo de la carrocería, sin mástil ni navegador láser. |
| Largo de 2.326 mm hasta la cara vertical de las horquillas | Derivado: 3.350 − 1.024 mm. |
| Horquillas de 1.200 mm | Elección propia para el carro del horno. La de serie es de 1.024 mm; el folleto ofrece otras longitudes sin decir cuáles. |
| Ancho exterior de horquillas de 610 mm; sección de 120 × 45 mm; caras a 45 y 90 mm del suelo con la horquilla baja | Supuestos propios. No hay cotas publicadas. |
| Mástil cerrado de 1.500 mm de alto y navegador láser a 1.626 mm | Estimados sobre las imágenes en perspectiva y lateral. |
| Perfil de la carrocería, ruedas motrices de unos 455 mm, paneles y respaldo | Medidos sobre la vista lateral, escalada con las cotas publicadas. |
| Anchos del mástil y del respaldo, cilindros, cadenas, ruedas traseras, escáneres, balizas, pantalla y setas | Reconstrucción visual. |

El origen está en el suelo, en el centro en planta de la carretilla sin contar las
horquillas. Estas apuntan hacia −X y su cara vertical queda a 1.163 mm del origen;
la punta, a 2.363 mm. No hay brazos ni ruedas bajo las horquillas.

El componente `09 Horquillas y carro · elevación` sube en Z. No hay solapes entre
sólidos con las horquillas bajas ni al subirlas hasta 900 mm, comprobado cada
50 mm. El tramo interior del mástil y las cadenas no se mueven, así que el modelo
no representa la elevación completa de 2.000 mm. Tampoco se ha modelado la
inclinación del mástil.

El folleto da 2.000 kg con el centro de carga a 500 mm. Faltan la capacidad con
horquillas de 1.200 mm o con la carga más adelantada, el plano del fabricante y la
resistencia a la temperatura del entorno del horno. El modelo no sirve para
acreditar holguras ni capacidad.
