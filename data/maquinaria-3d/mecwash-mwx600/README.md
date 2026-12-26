# MecWash MWX600 · Lavado de culatas

Abrir [mecwash-mwx600.f3d](fusion/mecwash-mwx600.f3d) para editar la lavadora.
El [STEP](fusion/mecwash-mwx600.step) sirve para intercambio. Hay una
[vista general](fusion/conjunto.png) con la puerta cerrada y otra del
[interior](fusion/interior.png) sin paneles, puerta ni los marcos frontal y
derecho.

No se ha encontrado CAD público del fabricante. El cuerpo se ha modelado en
Fusion a partir de la [página de la gama](https://www.mecwash.com/industrial-parts-washers/mwx/)
y del [catálogo de 2025](https://www.mecwash.com/downloads/Mecwash-2025-MWX300-400-4pp-brochure-WEB.pdf?v=131125).
Es la base común de las cuatro cámaras de lavado de culatas (`CUL-03` en
[distribución](../../../docs/distribucion-planta.md)).

| Geometría | Procedencia |
| --- | --- |
| Envolvente de 4.254 × 2.780 × 2.500 mm | Catálogo, p. 4. La consola, la baliza, la mesa y el motor del techo quedan fuera y van en componentes aparte. |
| Volumen de carga de 600 × 600 × 800 mm y altura de carga de 900 mm | Catálogo, p. 4. La tabla añade «- 2000» al largo sin explicarlo; se ha modelado el de 800 mm. |
| Puerta con mirilla | Equipo de serie según el catálogo, p. 4. El diámetro y la altura del centro salen de la foto y de la altura de carga. |
| Paneles, rótulo, consola y mesa de rodillos | Fotos de la página web y de la portada del catálogo. Sin cotas de fabricante. |
| Disposición interior: cámara sobre los depósitos, motor de giro detrás, filtros, bombas, soplante, calentador, vacío, separador de aceite y condensador | Basada en el dibujo del MWX400, p. 3. El MWX600 no tiene esquema publicado, así que lugar y tamaño de cada equipo son aproximados. |
| Tambor, rodillos, colectores y toberas | Reconstrucción a partir de la foto de la cámara, p. 2, y de los esquemas de proceso, p. 3. |
| Dos depósitos aislados | El catálogo da 1.480 L a cada uno. Se han dibujado para que quepa ese volumen; sus medidas son propias. |
| Cestillos de retorno y filtros de cartucho | Equipo de serie, p. 4. El catálogo no cita filtros de bolsa. |

Los ultrasonidos, el secado por vacío, el chorro dedicado, la dosificación
automática y la mesa de carga son opciones del catálogo y habría que pedirlas
en la oferta. Se han modelado todas.

La culata es la [pieza del proyecto](../../cad/README.md), apoyada a 15° en una
cuna que solo sirve para presentarla: no está diseñada y no lleva el colector
de guías. Los 17 componentes se pueden ocultar por separado. No hay uniones
cinemáticas ni solapes entre sólidos en la posición guardada. No usar las
partes reconstruidas para acreditar holguras.

El fabricante no explica cómo se abre la puerta del MWX600, y no se ha
modelado ningún mecanismo. El dibujo del MWX400 muestra una guía horizontal
encima de la puerta. Quedan pendientes el recorrido de apertura, el paso de la
cesta entre la mesa y la cámara, el diseño de la cuna con su colector y el
plano de instalación con acometidas y accesos de mantenimiento.
