# Pall PCCL · Extracción de partículas

Abrir [pall-pccl.f3d](fusion/pall-pccl.f3d) para editar la cabina. La
[vista general](fusion/conjunto.png) la muestra cerrada y la
[vista interior](fusion/interior.png), sin carcasa, puertas ni pantalla.

No se ha encontrado CAD público del fabricante. Se ha modelado en Fusion a partir
de la [hoja técnica de la PCCL de Pall](https://pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/mepcclen.pdf),
que incluye planta, alzado y perfil. Se usa en el laboratorio (`SUP-03`) para
enjuagar la pieza a presión y recoger sus partículas en una membrana.

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 2.240 × 1.206 × 2.466 mm (ancho × fondo × alto) | Hoja técnica, p. 2. La altura llega al techo. |
| Zona de trabajo de 1.500 × 991 × 858 mm | Hoja técnica, p. 2. |
| Boca de extracción de 250 mm, a 274 mm del lado derecho y 939 mm del frente | Planta acotada, p. 2. |
| Paso de brazo de 330 × 394 mm y bocas de guante | Alzado, p. 2. El paso de brazo es opcional. |
| Rejilla de 510 × 620 mm, tres membranas en cascada y depósito de 50 l | Medidas y capacidad de la hoja técnica; forma propia. |
| Cabecera, puertas, mando, visor, ruedas, bandejas y pedal | Medidos sobre el alzado y el perfil, sin cota propia. |
| Filtros, ventiladores, bomba, tuberías y armario eléctrico | Reconstrucción visual. |

El prefiltro y la boca de extracción sobresalen del techo; medidos sobre el
dibujo, el conjunto llega a unos 2.530 mm sin contar el conducto. El pedal lleva
`fuera de cuerpo` en el nombre.

La [hoja general de la serie](https://www.pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/PCC-LEICA%20datasheet%20(2).pdf)
da 2.095 × 911 × 2.304 mm. Se ha seguido la hoja propia de la PCCL porque está
acotada y es la mayor. Falta confirmar que siga a la venta: la
[página de la PCCXL](https://shop.pall.com/us/en/products/zidgri78l6g), de la
misma serie, indicaba que ya no se vendían cabinas completas, solo consumibles y
repuestos.

La culata es la del [CAD del proyecto](../../cad/README.md), apoyada en la
rejilla sin útil. No hay uniones cinemáticas ni solapes entre sólidos en la
posición guardada. Quedan pendientes el útil de apoyo y la acometida de la
extracción.
