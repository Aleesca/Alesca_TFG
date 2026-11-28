# Ficha de requisitos de parcela

Cribado documental para la planta de mecanizado de culatas, tapas y cigüeñales.
La **configuración interior de referencia** es **`U-45` comercial (`193,0 × 125,2 m`, `24.163,60 m²` PB / `25.603,60 m²` construidos)** con parque validado `VDI 3423` / DES (`116` puestos base + `OP-95` + reserva interior `OP-20-RES` y bandas de flexibilidad, manteniendo la caja exterior), almacenes `5N/5N` a `3,60 m` bajo `10,0–10,5 m` libres y frente logístico único al oeste. **`I-45` comercial (`204,6 × 116,2 m`, `23.774,52 m²` PB / `25.214,52 m²` construidos)** queda como antecedente comparado y sus registros no se retiran ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)). Las secciones históricas siguientes conservan también el antecedente sin compactar (`29.250 m²` / `30.690 m²`); el encaje definitivo se debe comprobar sobre el contorno y las afecciones de cada finca. Tanto `U-45-COM` como `I-45-COM` ya están redibujadas y contrastadas de forma simétrica sobre las mismas hipótesis (`encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`).

## Implantación exterior

| Requisito | Distribución I | Distribución U |
| --- | --- | --- |
| Frentes de muelle | Recepción en Oeste y expedición en Este. Reservar y comprobar cada patio por separado. | Recepción y expedición en Oeste. Reservar una playa continua y comprobar ambos flujos en el frente común. |
| Fondo perpendicular libre | 32 m como umbral de cribado para semirremolque convencional en cada frente. | 32 m como umbral de cribado para semirremolque convencional en el frente común. |
| Espera interior | Una posición de cribado por flujo, fuera del barrido. | Dos posiciones de cribado en total, una por flujo, fuera del barrido compartido. |

Los 32 m son una recomendación de la [NTP 1076 del INSST](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/31-serie-ntp-numeros-1066-a-1101-ano-2016/ntp-1.076-muelles-de-carga-y-descarga-seguridad). El [diagnóstico previo](../docs/definicion-emplazamiento.md#accesos-preliminares) confirma que esa cota por sí sola no acredita el atraque. La aceptación exige comprobar con trayectoria barrida el acceso desde la calle, la aproximación, el retroceso, el atraque y la salida hacia delante, con los vehículos en muelle y las posiciones de espera ocupadas. Ampliar el fondo si la trayectoria lo necesita. Para la espera del conjunto convencional de estudio de 16,49 m se parte de dos rectángulos de 20 × 4 m cada uno, con accesos comprobados aparte. El número definitivo depende de los picos de llegada, el tiempo de servicio, el número de puertas y la política de citas. Comprobar por separado los escenarios EMS (25,25 m) y dúo-tráiler (31,99 m) si forman parte de la operación prevista, incluidos espera, posible desacople y acceso autorizado desde la red exterior. Geometrías en el registro `data/emplazamiento/vehiculos-preliminares.json#/vehiculos_estudio`.

En el dibujo, los 50 m de contacto de `OP-OUT` con `ALM-PT` son interiores. `OP-OUT` tiene 12 m de contacto con fachada en cada alternativa. `OP-IN` tiene 42 m de fachada en I y 12 m en U. En U hay 5 m de separación interior entre los dos bloques de muelle. El proyecto de muelles debe fijar puertas y comprobar los márgenes laterales y el uso simultáneo. Si la U exige alternar maniobras, la capacidad de muelles y espera debe verificarse con esa regla operativa. [Distribución preliminar](../docs/distribucion-planta.md#fachada-de-muelles-resuelta-sin-troncal-interpuesto-i-vs-u) y [geometría de los bloques](../scripts/calcular_encaje_espacial_iu.py).

Ensayar también una playa de 35 m y cuatro posiciones de espera de 20 × 4 m (320 m², más accesos) como sensibilidad. Para detectar si habrá que girar o alargar los bloques, dibujar tres puertas con módulo provisional de 4 m y 2 m de margen en cada extremo. El esquema exige 16 m de fachada y rebasa los tramos actuales de 12 m. El número de puertas depende de la operación, y los 35 m requieren igualmente verificar el barrido completo y el enderezamiento antes del retroceso.

Dimensionar la cola de cada flujo por el máximo de vehículos admitidos que aún no han pasado a muelle en los periodos de punta. La espera se resuelve dentro de la finca, incluida la de control de entrada si se forma cola en la portería. Si se comparte un acceso, comprobar su capacidad y el cruce con el vehículo saliente. En I debe existir una conexión operativa con ambos patios y en U una maniobra de un flujo debe dejar disponible la circulación del otro o quedar sujeta a la regla de alternancia verificada.

Si un vehículo descarga retornables y carga producto en la misma visita, comprobar la conexión entre ambas playas con esa secuencia. En I, ensayar el enlace por el Norte para separar el tráfico pesado del acceso de personal al Sur. Dibujar también la recogida de residuos y el acceso a los apoyos del Norte. Incluir esas trayectorias si comparten el vial de enlace o una playa.

En el informe de barridos, registrar por separado la distancia entre la trasera del vehículo y la cara del muelle al acabar el retroceso, las salidas de la zona de vehículos pesados y los conflictos entre trayectorias. Conservar una holgura de seguridad respecto de obstáculos y de otros vehículos. Si se reproduce el diagnóstico previo, identificar su tolerancia de atraque de 0,10 m como parámetro del cálculo. La ocupación de la cola de espera se calcula a partir de llegadas y servicio. Los movimientos medios de bastidores corresponden a logística interna y a calendarios distintos. Para traducirlos a camiones hacen falta la carga útil por viaje y el perfil horario de llegadas y salidas.

Reservar acceso de turismos y un itinerario peatonal protegido hasta la entrada a `SUP-08`, separados del tráfico pesado y del servicio de catering. El cuerpo de recepción queda hacia el interior de la caja y el office toca el borde Sur. Para cribar con relevo completo y una plaza por persona se conservan las **`2 × 108 + 42 + 20 = 278` plazas** (`8.340 m²` a `30 m²/plaza`, cubriendo la base de diseño conservadora `SUP-08` de `96` directos + `12` indirectos, holgada frente a los `86` puestos directos `dedicado_86` = `258` plazas con relevo completo). El escenario `H-RES-01` completo del parque `U-45` (`2 × (116 + 12) + 42 + 20 = 318` plazas) queda cubierto con holgura dentro de la banda de sensibilidad ya cribada de **`334` plazas (`10.020 m²`)**. Se usa el máximo entre esta demanda de estudio y la dotación local aplicable, calculada con la base que indique el planeamiento. La hipótesis se recalcula con el relevo, el reparto modal y la plantilla aprobados. Incorporar plazas accesibles, recorrido accesible y accesos del aparcamiento en el encaje. [Hipótesis de concurrencia](../docs/distribucion-planta.md#programa-e-implantación-de-tres-plantas-en-sup-08-240000-m²-construidos) y [dimensionado de plantilla](../docs/dimensionado-plantilla.md).

Como prueba de proporción para el dibujo de cribado, cuatro filas de 70 plazas de 2,5 × 5 m con dos calles de 6 m ocupan un núcleo de 175 × 32 m antes de cabeceras, plazas accesibles e itinerarios. Estas cotas son hipótesis de dibujo. Comprobar el número de plazas sobre el plano que incluya esas funciones.

Reservar un itinerario perimetral para bomberos y los espacios de intervención exigibles por fachada. Mantenerlos utilizables con los muelles y la espera ocupados. El retranqueo se mide por lindero con el planeamiento y las afecciones aplicables. Solo computar una banda de retranqueo para un uso exterior cuando ese uso esté permitido y su geometría y disponibilidad queden comprobadas. Dibujar las superficies exteriores como polígonos y medir su unión para contar una sola vez los usos compatibles.

El edificio supera 1.000 m² en planta. En el encaje ordinario, reservar 6 m de ancho libre en las fachadas de intervención, con altura libre igual a la del edificio, separación máxima de 15 m a fachada, recorrido máximo de 30 m hasta los accesos necesarios, pendiente de hasta el 10 % y resistencia al punzonamiento de 100 kN sobre 20 cm de diámetro. La fachada accesible cubre al menos el 15 % del perímetro: **`95,46 m` en la configuración interior de referencia `U-45` comercial** (`96,24 m` en el antecedente comparado `I-45` comercial; en el antecedente histórico sin compactar de `29.250 m²` eran `107,7 m` en `I` y `103,5 m` en `U`), con huecos y accesos según reglamento. En el vial de aproximación comprobar 5 m de ancho libre en recta, 4,5 m de gálibo y 20 kN/m² de capacidad portante. En curva comprobar radios interiores y exteriores de 5,3 y 12,5 m y 7,2 m de ancho libre. En fondos de saco de más de 20 m prever cambio de sentido. [RD 164/2025, anexo II, sección 4](https://www.boe.es/buscar/act.php?id=BOE-A-2025-7190#ai-2).

## Altura libre y ampliación

La altura libre se mide desde el pavimento terminado hasta el intradós más bajo de la estructura en cada zona de almacén. En el cribado se toma el suelo como primer nivel y una unidad cargada de 1,50 m. El valor de 1,50 m procede de la hipótesis de suministro de preformas y se adopta también para producto terminado hasta disponer de cotas de embalaje. El paso provisional de 1,80 m suma 1,50 m de unidad, 0,15 m de larguero y 0,15 m de holgura de colocación. Para obtener la cota bajo cercha se añade 1,00 m sobre la carga superior como reserva conjunta provisional para maniobra e instalaciones. La coronación de la carga queda a `1,50 + (N − 1) × 1,80 m` y se redondea la cota de cribado por exceso a 0,50 m.

| Caso | Niveles PT / ENT | Cota de carga superior PT / ENT | Altura libre bajo cercha PT / ENT |
| --- | --- | --- | --- |
| Referencia | 3N / 2N | 5,10 / 3,30 m | **6,50 / 4,50 m** |
| Sensibilidad intermedia | 4N / 2N | 6,90 / 3,30 m | **8,00 / 4,50 m** |
| Sensibilidad alta | 4N / 3N | 6,90 / 5,10 m | **8,00 / 6,50 m** |
| Sensibilidad máxima | 5N / 3N | 8,70 / 5,10 m | **10,00 / 6,50 m** |

Para una única altura en ambos almacenes se adopta la mayor de las dos. Comprobar la cota efectiva bajo cada obstáculo (rociadores, conductos, luminarias y otros servicios) con la carga elevada, la altura de mástil, la capacidad residual de la carretilla y las holguras de la estantería. Verificar la protección contra incendios con la configuración real de almacenamiento. La reserva de 1,00 m es geométrica y debe sustituirse por las cotas del sistema. En obra nueva, convertir el gálibo interior en altura a cornisa o cumbrera con una sección que incluya la cubierta y las cotas de rasante del planeamiento. Los escenarios altos requieren rehacer el encaje de bloques y muelles antes de usar su ahorro estimado de huella. [Sensibilidad de superficie y requisitos técnicos](../docs/distribucion-planta.md#consecuencias-sobre-emplazamiento-sensibilidad-en-altura-y-transporte-aéreo) y [RD 164/2025, anexos III y IV](https://www.boe.es/buscar/act.php?id=BOE-A-2025-7190#ai-3).

Para estimar el efecto de una mayor ocupación por instalaciones, ensayar también una reserva conjunta de 1,70 m sobre la última carga. Con la misma estantería, la altura común redondeada pasa a 7,00 m en 3N/2N, 9,00 m en 4N/3N y 10,50 m en 5N/3N. Sustituir este margen de sensibilidad por el resultado de la sección coordinada.

La elevación de horquillas debe cubrir la cota del apoyo superior más el sobrelevantamiento de depósito. Para comprobar obstáculos, usar la mayor cota entre la coronación de la carga elevada y el mástil en esa maniobra, con las holguras aplicables a cada elemento. La referencia de carretilla tiene 4,00 m de elevación nominal de horquillas y 4,642 m de mástil extendido. En 4N y 5N el apoyo superior se sitúa a 5,40 y 7,20 m antes del sobrelevantamiento, de modo que esas variantes requieren otro mástil o equipo. La configuración de mayor elevación del catálogo local de la EFG 320 alcanza 7,00 m, por debajo del apoyo de 5N. En todos los casos comprobar capacidad residual para el peso y el centro de gravedad de cada unidad. Registro `data/emplazamiento/almacenamiento-preliminar.json#/evidencia_operacion/carga_y_geometria/altura` y ficha técnica local `jungheinrich-efg-316-320-datos-tecnicos-2024-09.pdf`.

Incluir en la comprobación urbanística una sección independiente de `SUP-08` con sus tres plantas, estructura y cubierta. Dependiendo de cómo se resuelva ese cuerpo, su altura exterior puede gobernar la admisión de la parcela aunque los dos almacenes tengan gálibo suficiente.

La planta expide las piezas a la fábrica del cliente y no reserva una interfaz de montaje. Para crecimiento se buscará suelo contiguo y edificable como preferencia entre parcelas que cumplen el programa actual. Se anotarán la superficie y las dimensiones efectivamente aprovechables y el margen urbanístico residual. Si una futura ampliación requiere desplazar un patio, vial de bomberos o aparcamiento, se exigirá un encaje por fases que reponga su función antes de ocuparlo.

## Admisión del emplazamiento

### Superficie y forma de cribado

Para iniciar la búsqueda se adopta un rectángulo de referencia por alternativa. El ancho se mide de Oeste a Este y el fondo de Sur a Norte. Se pueden girar las cajas manteniendo la relación entre nave, muelles y acceso. Cada patio se reserva en toda la longitud de su lado en este dibujo simplificado para disponer de margen lateral al trazar las maniobras cerca de las esquinas.

| Componente del dibujo | I | U |
| --- | --- | --- |
| Nave | 234 × 125 m | 195 × 150 m |
| Bandas Oeste y Este | `32 + 4 + 6 m` a cada lado | `32 + 4 + 6 m` al Oeste y `6 m` al Este |
| Bandas Norte y Sur | 6 m al Norte y `6 + 2 + 43 m` al Sur | 6 m al Norte y `6 + 2 + 43 m` al Sur |
| Rectángulo de referencia | **318 × 182 m (57.876 m²)** | **243 × 207 m (50.301 m²)** |
| Reserva de aparcamiento al Sur, dentro de esa caja | 234 × 43 m (10.062 m²) | 195 × 43 m (8.385 m²) |

En cada lado de muelles, los 32 m se miden desde la fachada, con 4 m de banda exterior para ubicar espera en línea y otros 6 m libres para circulación perimetral. En los lados de muelle el vial perimetral queda al exterior del patio. Situar la fachada accesible de intervención en las franjas Norte o Sur junto a la nave, a distancia reglamentaria, y enlazarla con la aproximación. La banda Sur asigna 2 m al itinerario peatonal protegido, fuera de la franja de intervención y del aparcamiento. Comprobar los ensanches de curvas, accesos, portería, paso peatonal y la llegada a las plazas de espera sin pérdida de paso de bomberos. Si se reserva una banda de parada de servicio de 4 m al Norte, añadirla donde sea necesaria y comprobar los barridos de recogida de residuos y el vial libre con esa parada ocupada.

Las franjas se cuentan una sola vez. En cada lindero, si el retranqueo admite el uso previsto, tomar el mayor de su anchura y la de la franja funcional. Si el retranqueo excluye ese uso, sumar la anchura inutilizable donde afecte al encaje. Los rectángulos dan una referencia para buscar. Se puede admitir un contorno más ajustado cuando se dibuje la nave y se verifiquen todos los exteriores, retranqueos y accesos simultáneamente. Incluso antes de sumar patios y viales, la base de estudio exige `29.250 + 8.340 + 160 = 37.750 m²` para huella, aparcamiento y dos posiciones de espera, tres usos con polígonos independientes en este esquema. La cuantía final es el área de la unión de todos los usos necesarios, con sus márgenes y suelo inutilizable.

Si se ensayan 35 m ante cada frente y 334 plazas de turismos, la banda Sur de I conserva superficie suficiente para esa dotación bruta. En U se necesitan al menos `10.020 / 195 = 51,39 m` de aparcamiento. Con 52 m de aparcamiento, 2 m de paso peatonal y los mismos viales y bandas de espera, los rectángulos de sensibilidad son **324 × 182 m (58.968 m²)** en I y **246 × 216 m (53.136 m²)** en U. Las cuatro posiciones de espera de la sensibilidad deben poder dibujarse en sus bandas laterales y funcionar sin bloquear la circulación.

### Ocupación, edificabilidad y altura

Aplicar a la parcela la superficie computable que defina su ordenanza. Para la **referencia interior `U-45` comercial** (`193,0 × 125,2 m`), el techo de ocupación debe admitir **`24.163,60 m²` en planta baja** y el de edificabilidad **`25.603,60 m²` construidos** con las plantas elevadas de `SUP-08` (en el antecedente comparado `I-45` comercial, `23.774,52` y `25.214,52 m²`), cuyas exigencias completas figuran en [los requisitos impuestos por `U-45` comercial](#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial). Si la ordenanza expresa los techos como coeficientes sobre una misma superficie computable `A`, pedir `ocupación máxima >= 24.163,60 / A` y `edificabilidad máxima >= 25.603,60 / A` (`>= 54,73 %` y `>= 0,5799 m²/m²` sobre la caja orientativa base de `44.151,20 m²`, y `>= 51,79 %` y `>= 0,5488 m²/m²` sobre la de sensibilidad de `46.652,80 m²`). Añadir los elementos exteriores computables cuando los haya, como una garita o marquesina, y verificar por separado los límites absolutos, la altura, el número de plantas y el encaje de la huella dentro del polígono edificable de cada finca.

Como **antecedente histórico sin compactar** (`3N/2N` a `4,2 m`), los encajes previos exigían **29.250 m² en planta baja** y **30.690 m² construidos** (coeficientes sobre sus cajas previas de **50,54 % y 0,5303 m²/m² en `I`**, y **58,15 % y 0,6101 m²/m² en `U`**, o **68.200 m² computables** con `o = 0,45` y `e = 0,45 m²/m²`). Todo aumento de altura o compacidad de almacenaje requiere confirmar gálibo, estructura, carretillas y protección contra incendios.

### Cribado con almacenamiento en altura

Los encajes preliminares previos (`3N/2N` / `48–50` centros) partían de 29.250 m² brutos en PB. Aplicar
solo el ahorro de los almacenes, con pasillos de 4,2 m, da el siguiente
cribado por superficie. Los excesos son positivos al rebasar el techo.
[Sensibilidad de almacenes](../docs/distribucion-planta.md#consecuencias-sobre-emplazamiento-sensibilidad-en-altura-y-transporte-aéreo).

| Niveles PT / ENT | PB estimada (m²) | Construido con `SUP-08` (m²) | Exceso PB PLATEA LI-1.7 (m²) | Exceso PB PLAZA ALI-30 (m²) |
| --- | ---: | ---: | ---: | ---: |
| 4N / 3N | 26.681,88 | 28.121,88 | 2.041,63 | 1.352,13 |
| 5N / 3N | 25.746,66 | 27.186,66 | 1.106,41 | 416,91 |
| 5N / 3N, trasladando todo el ahorro neto de E1 a la huella como sensibilidad | 25.618,66 | 27.058,66 | 978,41 | 288,91 |

La tercera fila supone que los 128 m² netos liberados en `TAP-01` se
convierten íntegramente en reducción de huella. Aún hay que reubicar los
bloques, añadir el segundo torno si se confirma y sustituir las reservas
por las envolventes de máquina, periféricos y accesos. En las tres filas
se cumple el límite superficial de edificabilidad total y se supera el
de ocupación de PB. [Inventario comercial](../docs/inventario-equipos-comerciales.md).

En 5N/3N, sumar 8.340 m² de aparcamiento y 160 m² de espera a la PB
estimada da **34.246,66 m²** en usos independientes. PLAZA carece de
473,66 m² para ese programa parcial. En PLATEA quedan 953,70 m² antes de
reservar patios, viales y zonas afectadas. La altura exterior, el contorno
edificable, las maniobras y la autonomía del lote de PLATEA también
requieren comprobación.

Con aquel escenario intermedio sin compactar se abrió históricamente el cribado
a **parcelas de al menos 50.000 m²** como filtro previo de búsqueda (entonces
las cajas eran `57.876 m²` en `I` y `50.301 m²` en `U`), dejando a `PLATEA` y
`PLAZA` condicionadas a redibujo; las exigencias vigentes tras el redibujo
comercial compactado figuran al final de este apartado y en
[los requisitos de parcela de U-45 comercial](#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial),
siempre sujetas a comprobar el contorno útil, los coeficientes sobre superficie
computable, la altura y los exteriores de cada finca.

Como sensibilidad de geometría, se ensaya un pasillo de **3,60 m** en
ambos almacenes. Se conservan las 1.607 posiciones por familia de
terminado, las 1.251 de entrada y la misma regla de filas, usando
[`disponer`](../scripts/calcular_almacenamiento_preliminar.py).
En 4N/3N se obtienen 4.805,46 m² de terminado y 1.847,64 m² de entrada.
La PB estimada es 25.879,92 m² y excede ambas ocupaciones. En 5N/3N
el almacén terminado baja a 3.956,04 m² y la PB a **25.030,50 m²**.
Esa huella excede el techo de ocupación de PLATEA en 390,25 m² y
deja 299,25 m² de margen de ocupación en PLAZA. En PLAZA quedan
242,50 m² de parcela tras sumar
aparcamiento y espera a la huella, antes de reservar patios, viales y
afecciones. La banda de 32 × 12 m ante el frente de expedición de
referencia, por sí sola, ocuparía 384 m². Estas cifras parten de
la huella base y descuentan el ahorro de almacenes. Para aplicar 3,60 m
se requiere comprobar el pasillo con la unidad cargada, maniobras,
protecciones, cruces y régimen de
circulación. [Retráctiles y estanterías](../docs/inventario-equipos-comerciales.md#estanterías-y-manutención).

El redibujo comercial compactado en paridad de `I-45` y `U-45` sobre el parque común validado `VDI 3423` / DES (`116` puestos base + `OP-95` + reserva interior `OP-20-RES` y `422,53 m²` netos / `~536 m²` de reservas interiores de flexibilidad), almacenes `5N/5N` con pasillo de `3,60 m` (`10,0–10,5 m` bajo cercha), `WIP-CIG-1` de `4` plazas (`48` piezas) y `WIP-CIG-2B` de `3` cestas (`108` piezas) conserva las cajas exteriores de **`204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` construidos)** en `I-45` comercial y **`193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²` construidos)** en `U-45` comercial. Con estas envolventes ambas cumplen el techo de ocupación PB de `PLATEA LI-1.7` (`+865,73 m²` en `I` y `+476,65 m²` en `U`) y `PLAZA ALI-30` (`+1.555,23 m²` en `I` y `+1.166,15 m²` en `U`), así como su edificabilidad total, pero siguen sin admitir los exteriores en ninguna de las dos fincas: la suma parcial `PB + 8.340 m² + 160 m²` (`32.274,52 m²` en `I` y `32.663,60 m²` en `U`) deja solo `2.925,84 m²` (`PLATEA`) y `1.498,48 m²` (`PLAZA`) para `I` (`2.536,76` y `1.109,40 m²` para `U`) antes de patios `32 m`, vial PCI y retranqueos. Sus rectángulos exteriores de cribado aplican la regla de banda Sur `P_S = ceil(A_aparcamiento / L_nave)` (`41 m` base y `49 m` sensibilidad en `I`; `44 m` y `52 m` en `U`) y resultan en **`288,6 × 171,2 m` (`49.408,32 m²`; `o >= 48,12 %`, `e >= 0,5103`)** en `I-45` comercial (`52.792,32 m²` con `35 m` / `334` plazas; fachada accesible `15 %` = `96,24 m`; conservar fija la banda histórica de `43 m` daría `288,6 × 173,2 m = 49.985,52 m²`, todavía por debajo de `50.000 m²`) y **`241,0 × 183,2 m` (`44.151,20 m²`; `o >= 54,73 %`, `e >= 0,5799`)** en `U-45` comercial (`46.652,80 m²` en sensibilidad; fachada accesible `15 %` = `95,46 m`). En `I`, `OP-IN` cuenta con `42,0 m` en fachada Oeste y `OP-OUT` con `12,0 m` en Este; en `U`, ambos tramos quedan en `12,0 m` al Oeste y el ensayo de `3` puertas a `16 m` exigiría girar o alargar los bloques. El registro y los planos a escala residen en `data/distribucion-planta/resultados/encaje-comercial.json` y [encaje-comercial.html](../data/distribucion-planta/resultados/encaje-comercial.html), y el contraste dinámico simétrico de manutención figura en `data/fabricacion/resultados/contraste-manutencion-comercial-iu.json`.

### Requisitos de parcela impuestos por la referencia interior U-45 comercial

La selección de **`U-45` comercial** como configuración interior de referencia ([decisión `I` vs `U`](../docs/distribucion-planta.md#decisión-de-configuración-interior-de-referencia-i-45-comercial-frente-a-u-45-comercial)) impone al emplazamiento las siguientes condiciones mínimas de admisión geométrica y logística. `I-45` comercial permanece como antecedente comparado. La selección definitiva de finca sigue abierta. Tanto `U-45-COM` como `I-45-COM` cuentan con encaje completo y contraste dinámico de manutención simétrico en `encaje-comercial.json` y `contraste-manutencion-comercial-iu.json`; si el fondo de saco de `TRUNK-DIV-W` pasa a bolsa, hay que recalcular la caja antes de seguir citando `44.151,20 m²`.

| Parámetro de parcela impuesto | Requisito para `U-45` comercial (referencia) | Antecedente `I-45` comercial |
| --- | --- | --- |
| Caja edificada e impermeabilizada de nave | **`193,0 × 125,2 m`** (`24.163,60 m²` PB / `25.603,60 m²` construidos con `SUP-08` `P2+P3`; `+389,08 m²` PB respecto de la I) | `204,6 × 116,2 m` (`23.774,52 m²` PB / `25.214,52 m²` construidos; relación `1,761:1`) |
| Rectángulo exterior de cribado (base `32 m` / `8.340 m²` aparcamiento, `P_S = ceil(A/L)`) | **`241,0 × 183,2 m = 44.151,20 m²`** (`P_S = 44 m`; `-5.257,12 m²` respecto de la caja I) | **`288,6 × 171,2 m = 49.408,32 m²`** (`P_S = 41 m`; `49.985,52 m²` con banda fija `43 m`) |
| Sensibilidad exterior (`35 m` patio / `334` plazas = `10.020 m²`) | **`244,0 × 191,2 m = 46.652,80 m²`** (`P_S = 52 m`) | `294,6 × 179,2 m = 52.792,32 m²` (`P_S = 49 m`) |
| Techos urbanísticos mínimos sobre caja de cribado base (y sensibilidad) | Base: `o >= 54,73 %`, `e >= 0,5799 m²/m²`; sens.: `o >= 51,79 %`, `e >= 0,5488 m²/m²` (`>= 24.163,60 m²` PB y `>= 25.603,60 m²` constr.) | Base: `o >= 48,12 %`, `e >= 0,5103 m²/m²`; sens.: `o >= 45,03 %`, `e >= 0,4776 m²/m²` (`>= 23.774,52 m²` PB y `>= 25.214,52 m²` constr.) |
| Altura libre bajo cercha en nave (`5N/5N · 3,60 m`) | **`10,00–10,50 m`** libres en almacenes (más sección independiente de `SUP-08` de 3 plantas y cubierta) | Idéntica (`10,00–10,50 m` + sección independiente `SUP-08`) |
| Frentes de muelles y patios pesados | Frente único Oeste de `32 m` (`12,0 + 12,0 m`, `5,0 m` divisorio interior). Un solo patio. El divisor de `5,0 m` ha de prolongarse al patio para separar envolventes; el frente de `16 m` no prueba que la playa común ya supere a la I | Doble patio independiente de `32 m` (sens. `35 m`): recepción Oeste (`42,0 m` fachada) y expedición Este (`12,0 m` fachada), más enlace pesado por el Norte |
| Sensibilidad de puertas (`3 × 4 m` + `2 m` por extremo = `16 m`) | Ambos frentes limitados a `12,0 m`. Los `16 m` son sensibilidad, no un resultado de la playa común | Cumplida en recepción (`42,0 m`); en expedición (`12,0 m` al Este) exigiría girar o alargar `OP-OUT` si hacen falta `>= 3` puertas simultáneas |
| Accesibilidad PCI perimetral (`RD 164/2025`, anexo II, sec. 4) | Ancho `6,0 m` en intervención (`5,0 m` recta / `7,2 m` curva en aproximación) y **`>= 95,46 m`** de fachada accesible (`15 %` de `636,4 m`) | `>= 96,24 m` de fachada accesible (`15 %` de `641,6 m`) |
| Acceso social y aparcamiento (pendiente de `VDI 5200`) | Acceso independiente al Sur hasta `SUP-08-OFF` (`y = 0`), separado del tráfico pesado y de catering; reserva de cribado de `278` plazas (`8.340 m²`) hasta `334` (`10.020 m²`, cubriendo holgadamente `H-RES-01` = `318` plazas); banda fija `44–52 m` al Sur. El extremo de nave opuesto a `SUP-08` lleva un retrete con lavabo, sin segundo vestuario | Mismo esquema social Sur sobre su propia caja |
| Cabida en `PLATEA LI-1.7` (`35.200,36 m²`) y `PLAZA ALI-30` (`33.773,00 m²`) | **No aptas con exteriores completos** (cumplen PB `+476,65` / `+1.166,15 m²` y edificabilidad, pero dejan `2.536,76` y `1.109,40 m²` antes de patios, PCI y retranqueos) | Tampoco admiten exteriores (`2.925,84` y `1.498,48 m²` residuales; margen PB `+865,73` / `+1.555,23 m²`) |

Estos rectángulos exteriores orientan la búsqueda de suelo de la referencia
`U-45` comercial. La admisión definitiva de cualquier parcela exige comprobar
por separado el contorno útil edificable, los techos de ocupación y
edificabilidad sobre su superficie computable, los retranqueos, las alturas y
los barridos completos de vehículos. Siguen abiertos, hasta el ajuste y su
recálculo, el resguardo entre `OP-70` y `OP-90` (`6,00 m` frente a `34,56 m`
en la I), la envolvente común de maniobra en el frente oeste y el fondo de
saco de `42,4 m` dentro de `TRUNK-DIV-W` (`66,6 m` en X). No se añade un
segundo patio de `32 m` ni se vuelve a fachadas opuestas.

### Uso, acceso y agrupación

- Confirmar con planeamiento y documentación municipal la admisión del mecanizado como **uso industrial principal**, incluidos el tratamiento térmico local, lavado y almacenamiento asociados, y comprobar el régimen ambiental aplicable. Una calificación logística requiere comprobar si admite esa actividad como principal.
- Verificar el itinerario de los articulados desde la red principal hasta el portón y el permiso o compatibilidad del acceso, incluidos restricciones de masa y gálibo, radios, pendientes, cruces y posibilidad de espera dentro de la finca. Si se prevé usar EMS o dúo-tráiler, comprobar el itinerario habilitado, la excepción aplicable al enlace con el destino y las restricciones del último tramo. [DGT, condiciones de circulación de conjuntos euromodulares](https://www.dgt.es/nuestros-servicios/autorizaciones-obras-y-usos-excepcionales-de-la-via/autorizaciones-especiales-de-circulacion/autorizaciones-para-conjuntos-euromodulares-megacamiones/index.html) y [resolución de itinerarios](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-21711).
- Si se necesitan varias fincas, identificar los lotes con documentación catastral y registral, acreditar disponibilidad y continuidad física, y comprobar que el régimen permite agruparlos o implantarlos conjuntamente. Pedir el cálculo urbanístico sobre la configuración que pueda formalizarse. Comprobar que la rasante permite una implantación continua y qué servidumbres, alineaciones y retranqueos interiores mantienen efecto. Verificar los servicios sobre el conjunto y el punto real de conexión.

### Suministros y servicios

| Condición de admisión | Evidencia solicitada para la parcela |
| --- | --- |
| Electricidad de proceso y auxiliares | Punto de conexión, potencia y plazo de disponibilidad. Prever el espacio de transformación cuando proceda. Contrastar la capacidad con la carga simultánea de mecanizado, inducción, horno, lavado y auxiliares al cerrar equipos. |
| Agua para personal y proceso | Punto de conexión, caudales, presión y calidad disponibles. Confirmar el agua potable y cómo se suministra la requerida para lavado y otros usos de proceso. |
| Agua para protección contra incendios | Caudal, presión y autonomía que pueda acreditar la solución PCI, mediante red o reserva propia. La existencia de red de agua del parque no acredita esa prestación. |
| Saneamiento y gestión de efluentes | Identificar destino y conexiones de sanitarias, pluviales e industriales. Pedir condiciones de aceptación de caudal y composición de descarga industrial, y prever el pretratamiento necesario. Confirmar con el titular de la red o la autoridad de vertido, según el destino. [Texto refundido de la Ley de Aguas, arts. 100 y 101](https://www.boe.es/buscar/act.php?id=BOE-A-2001-14276). |
| Retirada de residuos industriales | Acreditar una vía de retirada mediante gestores habilitados y el acceso de sus vehículos. Prever almacenamiento y recogida por corrientes, con separación de viruta de aluminio, viruta férrea y lodos de rectificado CBN. |
| Servicios ligados a los equipos y a la operación | Confirmar cobertura de telecomunicaciones. Comprobar gas u otro suministro energético específico si lo exige el equipo seleccionado. Prever la generación interior de aire comprimido u otros auxiliares cuando corresponda. |

La confirmación de un servicio debe identificar el punto de acometida o la solución autónoma viable y sus condiciones. La potencia, el agua, los efluentes y los residuos totales quedan pendientes de dimensionado con las cargas y consumos de los equipos y sus simultaneidades. Registrar cada requisito como `cumple`, `inconcluso` o `incumple`, con evidencia y lote. Una incompatibilidad demostrada excluye la opción. La ausencia de datos conserva la condición inconclusa y se trata según la puerta de admisión de [SPEC-001](SPEC-001-evaluacion-emplazamientos-ahp.md). [Servicios y redes publicados](../docs/definicion-emplazamiento.md#servicios-y-redes-publicadas).
