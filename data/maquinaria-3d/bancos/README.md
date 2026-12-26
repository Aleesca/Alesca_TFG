# Bancos manuales

Cuatro bancos con la misma base cubren los puestos manuales de recepción,
rebabado y control. Cada archivo de Fusion se abre para editar y el STEP sirve
para intercambio. No representan un producto comercial: el
[inventario](../../../docs/inventario-equipos-comerciales.md) solo pide bancos
con dotación según ruta.

| Banco | Puestos que cubre | Archivos |
| --- | --- | --- |
| Recepción de fundición de aluminio | 7 de recepción de culata y tapa (`REC-AL`) | [Fusion](../banco-recepcion/fusion/banco-recepcion.f3d) · [STEP](../banco-recepcion/fusion/banco-recepcion.step) · [conjunto](../banco-recepcion/fusion/conjunto.png) · [detalle](../banco-recepcion/fusion/interior.png) |
| Rebabado de culata y tapa | 6 de culata (`CUL-02`) y 4 de tapa (`TAP-02`) | [Fusion](../banco-rebabado/fusion/banco-rebabado.f3d) · [STEP](../banco-rebabado/fusion/banco-rebabado.step) · [conjunto](../banco-rebabado/fusion/conjunto.png) · [detalle](../banco-rebabado/fusion/interior.png) |
| Control final de culata y tapa | 12 de culata (`CUL-04`) y 3 de tapa (`TAP-04`) | [Fusion](../banco-control-final/fusion/banco-control-final.f3d) · [STEP](../banco-control-final/fusion/banco-control-final.step) · [conjunto](../banco-control-final/fusion/conjunto.png) · [detalle](../banco-control-final/fusion/interior.png) |
| Control de cigüeñales | 3 de recepción de forja (`OP-10`) y 2 de control final (`OP-140`) | [Fusion](../banco-ciguenal/fusion/banco-ciguenal.f3d) · [STEP](../banco-ciguenal/fusion/banco-ciguenal.step) · [conjunto](../banco-ciguenal/fusion/conjunto.png) · [detalle](../banco-ciguenal/fusion/interior.png) |

Cada banco muestra a la vez la dotación de sus dos usos. En planta, cada puesto
lleva solo la suya, así que hay que ocultar el componente y la pieza que no
correspondan.

## Qué viene de la ruta

La [ruta de fabricación](../../../docs/rutas-fabricacion.md) fija la tarea. El
aparato concreto con que se hace es una propuesta, salvo donde la ruta lo nombra.

| Tarea de la ruta | Dotación modelada |
| --- | --- |
| Recepción de culata: identidad, control documental de lote y durómetro | Lector, portadocumentos y durómetro portátil con bloque patrón |
| Recepción de tapa: lote, material y reserva mínima | Portadocumentos, mármol, altímetro y pie de rey |
| Rebabado: rascado de aristas y bocas, con referencias protegidas | Rascadores, limas, escobillas, rebabadoras neumáticas y útiles giratorios con regletas blandas |
| Control final de culata: identidad, registro de lavado, aspecto y ausencia de viruta y humedad, en banco asistido | Lector, lupa con luz, linterna, boroscopio, equilibrador y bolsa protectora |
| Control final de tapa: inspección visual, Ø10 H11 pasa/no pasa, planitud, rugosidad, identificación y protección | Lupa, calibre tampón, mármol y galgas, rugosímetro, impresora de etiquetas y bolsa protectora |
| Recepción de forja: certificado, dureza, reservas, partículas magnéticas y ultrasonidos | Portadocumentos, durómetro, plantilla, yugo magnético con lámpara UV-A y equipo de ultrasonidos |
| Control final del cigüeñal: paso de los agujeros de brida, control completo, marcaje y protección | Pasadores Ø10, reloj comparador, marcador por micropercusión, tapones y film anticorrosión |

La bandeja roja separa el rechazo junto al punto de detección. No sustituye a
las zonas de cuarentena de la
[distribución](../../../docs/distribucion-planta.md). No hay equipo de
estanqueidad, porque la [ficha de la culata](../../../docs/definicion-tecnica-piezas.md)
no presupone ese ensayo.

## Medidas y procedencia

| Geometría | Procedencia |
| --- | --- |
| Piezas | STEP vigentes del proyecto: [preforma de culata](../../cad/estudio/preforma-culata-juntas.step), [culata mecanizada](../../cad/estudio/culata-radios-estudio.step), [preforma de tapa](../../cad/estudio/preforma-tapa-culata-estudio.step), [tapa mecanizada](<../../cad/CAD - Piezas/Tapa Culata.step>) y [preforma de cigüeñal](../../cad/estudio/preforma-ciguenal-reservas-axiales.step). La tapa está girada 8° para apoyar la junta en horizontal. |
| Bancos de aluminio: 2.000 × 800 mm; 2.235 mm de alto y 2.250 mm el de rebabado | Propuesta sin fuente de fabricante. |
| Banco de cigüeñales: 2.400 × 800 mm; con la pluma, 2.875 × 800 × 2.900 mm | Propuesta sin fuente de fabricante. |
| Superficie de trabajo a 903 mm, alcances, altura de panel, monitor y lupa | Propuesta ergonómica para trabajo de pie, sin fuente de fabricante ni evaluación del puesto. |
| Apoyos en V sobre los dos muñones extremos del cigüeñal | Posición y diámetro medidos en el STEP. Forma y forro blando propuestos. |
| Campana, conducto, equilibrador, pluma, polipasto e instrumentos | Forma esquemática, sin modelo, capacidad ni caudal seleccionados. |

Los bancos caben en la parte de bloque que toca a cada puesto en la
[distribución en planta](../../../scripts/distribucion_planta/calcular_encaje_comercial.py).
La más pequeña es la de rebabado de tapa, de 3 × 3 m. No se han comprobado el
paso del operario, los bastidores ni el giro de la pluma.

El conjunto no presenta solapes entre sólidos en la posición dibujada. El
banco de cigüeñales muestra la preforma también en el control final.

Quedan pendientes el modelo y la capacidad de las ayudas de elevación, la masa
con útiles, el caudal de aspiración y la clasificación del polvo de aluminio, y
la oferta de los instrumentos.
